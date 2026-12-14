"""Stage one referee session of the G1-enc review (PREREG.md section 3) from the held files, under a neutral name.

Usage:
  uv run python research/next-paper/g1enc-referee/stage_run.py --held <dir> --bundle bN --out /tmp/g1enc-stage/<run>
  uv run python research/next-paper/g1enc-referee/stage_run.py --held <dir> --check-all

<dir> is a directory holding research/next-paper/g1enc-referee/v2 (the held commit, or the unpacked held tar).

What it does, refusing (exit 1, nothing left in --out) at the first failed step:
  1. verify: the sha256 of v2/MANIFEST.json and the listing hash of v2/ equal the values in PREREG.md section 9
     (parsed from PREREG.md, not copied here), and the brief (prompt-v2.md) has the registered sha256 and equals the
     held v2/prompt.md byte for byte;
  2. stage: <out>/common/ (a copy of v2/common/) and <out>/bundles/x/statements/ (a copy of
     v2/bundles/bN/statements/). The id `x` is the same for every bundle. Nothing else is copied: no files.txt, no
     MANIFEST, no brief (the brief is the session's task, given with --task-file);
  3. check: every staged file is byte-identical (sha256) to its held source, and nothing else is staged;
  4. scan: every staged path and every staged file's bytes, and the brief, for a bundle id b0..b4 as a token
     (BUNDLE_ID below) and for build_v2.py's forbidden tokens (a forbidden token is allowed only inside an identifier
     the real Lean library declares, as in build_v2.py's own scan). Any hit is printed and refused;
  5. print the two `office spawn` commands (Codex and Claude) for this staged directory.

--check-all stages every held bundle into a temporary directory, runs 1-4 for each, and checks that the staged
listings (relative paths, both sorted and in the order a directory walk gives them) are identical across bundles.

The clean room copies an absolute --file to /work/<basename>, so the session sees /work/common/... and
/work/bundles/x/statements/<tag>.lean whatever the bundle. Which run staged which bundle is not recorded here: the
team writes the run-id -> bundle map to a private run log before each spawn.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import os
import re
import shlex
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REL = "research/next-paper/g1enc-referee"
NEUTRAL = "x"
TITLE = "G1-enc statement review"
OUTPUT = "review.json"
CODEX_FLAGS = "--clean --codex --codex-model gpt-6.3-astra --codex-effort high"
CLAUDE_FLAGS = "--clean"

BUNDLE_ID = re.compile(rb"(?<![A-Za-z0-9])b[0-4](?![A-Za-z0-9])")
ROW = re.compile(r"^\| `([^`]+)`[^|]*\| `([0-9a-f]{64})` \|$")
BRIEF = re.compile(r"`prompt-v2\.md` on main, byte-identical to the held `v2/prompt\.md`, sha256\s+`([0-9a-f]{64})`")


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


build_v2 = _load("g1enc_build_v2", HERE / "build_v2.py")


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def files_under(d: Path) -> list[str]:
    """Relative paths of the files under d, sorted by bytes (as `LC_ALL=C sort`)."""
    return sorted((p.relative_to(d).as_posix() for p in d.rglob("*") if p.is_file() or p.is_symlink()),
                  key=lambda s: s.encode())


def walk_order(d: Path) -> list[str]:
    """Relative paths in the order os.walk gives them: the order the clean room lists staged files in."""
    out = []
    for root, _, names in os.walk(d):
        out += [Path(root, n).relative_to(d).as_posix() for n in names]
    return out


def listing_sha(folder: Path, sub: str) -> str:
    """`find <sub> -type f | LC_ALL=C sort | xargs sha256sum | sha256sum`, run in folder."""
    paths = [f"{sub}/{p}" for p in files_under(folder / sub)]
    return sha256("".join(f"{sha256((folder / p).read_bytes())}  {p}\n" for p in paths).encode())


def registered(prereg: Path) -> tuple[dict[str, str], str | None]:
    """PREREG.md section 9: held path -> sha256 (table rows), and the brief's sha256."""
    text = prereg.read_text()
    rows = {}
    for line in text.splitlines():
        m = ROW.match(line)
        if m:
            rows[m.group(1)] = m.group(2)
    m = BRIEF.search(text)
    return rows, (m.group(1) if m else None)


def verify(v2: Path, prereg: Path, prompt: Path) -> list[str]:
    """Step 1. The held v2/ and the brief against PREREG.md section 9."""
    rows, brief = registered(prereg)
    bad = []
    for key in ("v2/", "v2/MANIFEST.json"):
        if key not in rows:
            bad.append(f"{prereg}: section 9 gives no sha256 for {key}")
    if brief is None:
        bad.append(f"{prereg}: section 9 gives no sha256 for the brief")
    if bad:
        return bad
    if not v2.is_dir():
        return [f"no held v2/ at {v2}"]
    links = [p for p in v2.rglob("*") if p.is_symlink()]
    if links:
        return [f"symlink in held v2/: {p}" for p in links]
    got = listing_sha(v2.parent, "v2")
    if got != rows["v2/"]:
        bad.append(f"v2/ listing hash {got} != PREREG section 9 {rows['v2/']}")
    man = v2 / "MANIFEST.json"
    got = sha256(man.read_bytes()) if man.is_file() else "(missing)"
    if got != rows["v2/MANIFEST.json"]:
        bad.append(f"v2/MANIFEST.json sha256 {got} != PREREG section 9 {rows['v2/MANIFEST.json']}")
    pb = prompt.read_bytes() if prompt.is_file() else b""
    if sha256(pb) != brief:
        bad.append(f"{prompt}: sha256 {sha256(pb)} != PREREG section 9 brief {brief}")
    held_prompt = v2 / "prompt.md"
    if not held_prompt.is_file() or held_prompt.read_bytes() != pb:
        bad.append(f"{prompt} differs from the held v2/prompt.md")
    return bad


def stage(v2: Path, bundle: str, out: Path) -> tuple[list[str], list[str]]:
    """Steps 2 and 3. Returns (staged relative paths, problems). Files are written in sorted order."""
    plan = [(f"common/{p}", v2 / "common" / p) for p in files_under(v2 / "common")]
    src_st = v2 / "bundles" / bundle / "statements"
    plan += [(f"bundles/{NEUTRAL}/statements/{p}", src_st / p) for p in files_under(src_st)]
    for rel, src in plan:
        dst = out / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
    bad = []
    want = {rel: sha256(src.read_bytes()) for rel, src in plan}
    have = files_under(out)
    if have != sorted(want, key=lambda s: s.encode()):
        bad.append(f"staged files {have} are not the planned {sorted(want)}")
    for rel in have:
        if rel in want and sha256((out / rel).read_bytes()) != want[rel]:
            bad.append(f"staged {rel} is not byte-identical to its held source")
    return have, bad


def scan_ids(name: str, data: bytes) -> list[str]:
    """A bundle id b0..b4 as a token in data."""
    out = []
    for m in BUNDLE_ID.finditer(data):
        line = data.count(b"\n", 0, m.start()) + 1
        ctx = data[max(0, m.start() - 30):m.end() + 30]
        out.append(f"{name}:{line}: bundle id {m.group().decode()!r} in {ctx!r}")
    return out


def scan_forbidden(name: str, text: str, allowed_ids: set[str]) -> list[str]:
    """build_v2.py's forbidden tokens, allowed only inside a Lean library identifier (and inside its proofs note)."""
    text = text.replace(build_v2.PROOFS_NOTE, "")
    out = []
    for tok in build_v2.FORBIDDEN:
        for m in re.finditer(re.escape(tok), text):
            a, b = m.start(), m.end()
            while a > 0 and re.match(r"[A-Za-z0-9_'.]", text[a - 1]):
                a -= 1
            while b < len(text) and re.match(r"[A-Za-z0-9_'.]", text[b]):
                b += 1
            if text[a:b].strip(".").split(".")[-1] in allowed_ids:
                continue
            line = text.count("\n", 0, m.start()) + 1
            out.append(f"{name}:{line}: forbidden {tok!r} in {text[max(0, m.start() - 30):m.end() + 30]!r}")
    return out


def scan(out: Path, staged: list[str], prompt: Path, allowed_ids: set[str]) -> list[str]:
    """Step 4. Staged paths, staged bytes and the brief."""
    hits = []
    items = [(f"brief {prompt.name}", prompt.read_bytes())]
    for rel in staged:
        hits += scan_ids(f"path {rel}", rel.encode())
        hits += scan_forbidden(f"path {rel}", rel, allowed_ids)
        items.append((rel, (out / rel).read_bytes()))
    for name, data in items:
        hits += scan_ids(name, data)
        hits += scan_forbidden(name, data.decode("utf-8", errors="replace"), allowed_ids)
    return hits


def spawn_commands(out: Path, prompt: Path) -> list[str]:
    files = f"--file {shlex.quote(str(out / 'common'))} --file {shlex.quote(str(out / 'bundles'))}"
    tail = f"--title {shlex.quote(TITLE)} --output {OUTPUT} --task-file {shlex.quote(str(prompt))} {files}"
    return [f"office spawn {CODEX_FLAGS} {tail}", f"office spawn {CLAUDE_FLAGS} {tail}"]


def stage_checked(v2: Path, bundle: str, out: Path, prompt: Path, allowed_ids: set[str]) -> tuple[list[str], list[str]]:
    """Stage into out (which must not exist or be empty) and check it; on any problem out is removed."""
    if out.exists() and any(out.iterdir()):
        return [], [f"{out} exists and is not empty"]
    staged, bad = stage(v2, bundle, out)
    if not bad:
        bad = scan(out, staged, prompt, allowed_ids)
    if bad:
        shutil.rmtree(out, ignore_errors=True)
    return staged, bad


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--held", required=True, type=Path, help=f"directory holding {REL}/v2")
    ap.add_argument("--bundle", help="b0..b4")
    ap.add_argument("--out", type=Path, help="staging directory, outside the repository, e.g. /tmp/g1enc-stage/<run>")
    ap.add_argument("--check-all", action="store_true", help="stage every bundle to a temp dir and compare listings")
    ap.add_argument("--prereg", type=Path, default=HERE / "PREREG.md")
    ap.add_argument("--prompt", type=Path, default=HERE / "prompt-v2.md")
    a = ap.parse_args(argv)
    if a.check_all == bool(a.bundle or a.out):
        ap.error("give either --bundle and --out, or --check-all")
    if not a.check_all and not (a.bundle and a.out):
        ap.error("--bundle and --out go together")

    v2 = a.held.resolve() / REL / "v2"
    prompt = a.prompt.resolve()
    bad = verify(v2, a.prereg, prompt)
    if bad:
        print("REFUSED: held files do not match PREREG.md section 9")
        print("\n".join(bad))
        return 1
    bundles = sorted(d.name for d in (v2 / "bundles").iterdir() if d.is_dir())
    allowed_ids = build_v2.lib_identifiers()
    print(f"verified: v2/ listing hash and v2/MANIFEST.json match PREREG section 9; brief {prompt.name} matches")

    if a.check_all:
        listings, failed = {}, False
        with tempfile.TemporaryDirectory(prefix="g1enc-stage-") as tmp:
            for i, b in enumerate(bundles):
                out = Path(tmp) / f"run{i}"
                staged, bad = stage_checked(v2, b, out, prompt, allowed_ids)
                print(f"bundle {i + 1}/{len(bundles)}: {len(staged)} files staged, "
                      f"{'0 hits' if not bad else f'{len(bad)} problem(s)'}")
                for x in bad:
                    print("  " + x)
                failed |= bool(bad)
                if not bad:
                    listings[b] = (staged, walk_order(out))
        ref = next(iter(listings.values()), None)
        same_sorted = all(v[0] == ref[0] for v in listings.values()) if ref else False
        same_walk = all(v[1] == ref[1] for v in listings.values()) if ref else False
        print(f"listings identical across {len(listings)} bundles: sorted {same_sorted}, walk order {same_walk}")
        if ref:
            tops = {}
            for p in ref[0]:
                top = "/".join(p.split("/")[:2 if p.startswith("bundles/") else 1]) + "/"
                tops[top] = tops.get(top, 0) + 1
            print(f"staged listing: {len(ref[0])} files; " + ", ".join(f"{k} {n}" for k, n in sorted(tops.items())))
        ok = not failed and same_sorted and same_walk and len(listings) == len(bundles)
        print("ok" if ok else "REFUSED")
        return 0 if ok else 1

    if a.bundle not in bundles:
        print(f"REFUSED: no held bundle {a.bundle!r} (have {', '.join(bundles)})")
        return 1
    out = a.out.resolve()
    if out == ROOT or ROOT in out.parents:
        print(f"REFUSED: {out} is inside the repository; stage outside it (e.g. /tmp/g1enc-stage/<run>)")
        return 1
    if BUNDLE_ID.search(str(out).encode()):
        print(f"REFUSED: the staging path {out} names a bundle id; use a neutral run id")
        return 1
    staged, bad = stage_checked(v2, a.bundle, out, prompt, allowed_ids)
    if bad:
        print("REFUSED:")
        print("\n".join(bad))
        return 1
    print(f"staged {len(staged)} files in {out} (common/, bundles/{NEUTRAL}/statements/); byte-identical to the held "
          f"files; scan: 0 hits")
    print("spawn (record the run id -> bundle map in the private run log first):")
    for c in spawn_commands(out, prompt):
        print("  " + c)
    return 0


if __name__ == "__main__":
    sys.exit(main())
