"""Stage one referee session of arm 10.ii (PREREG-10ii.md section 4) from this folder, under a neutral name.

Usage:
  uv run python research/next-paper/g1enc-referee/arm-10ii/stage_10ii.py --bundle b10p|b10f --out /tmp/g10ii/<run>
  uv run python research/next-paper/g1enc-referee/arm-10ii/stage_10ii.py --check-all

What it does, refusing (exit 1, nothing left in --out) at the first failed step. Steps 2-4 are stage_run.py's own
functions (the G1-enc stager), called on this folder:
  1. verify: every file and listing registered in PREREG-10ii.md section 9 has its registered sha256 (the brief
     prompt.md, key.json, MANIFEST.json, the builder and its extractor, this file, the scorer,
     PROVENANCE.md, DECOYS.md, and the listing hashes of common/,
     bundles/b10p/, bundles/b10f/ and sources/), parsed from PREREG-10ii.md, not copied here;
  2. stage: <out>/common/ (a copy of common/) and <out>/bundles/x/statements/ (a copy of bundles/<id>/statements/).
     The id `x` is the same for both bundles. Nothing else is copied: no key, no MANIFEST, no brief (the brief is
     the session's task, given with --task-file);
  3. check: every staged file is byte-identical (sha256) to its source, and nothing else is staged;
  4. scan: every staged path and every staged file's bytes, and the brief, for a bundle id (b10p, b10f, b0..b4) as a
     token, for build_v2.py's forbidden tokens (allowed only inside an identifier the real Lean library declares)
     and for build_10ii.EXTRA_FORBIDDEN;
  5. paths: every path the brief names (`brief_paths`) exists in the staged directory;
  6. print the two `office spawn` commands (Codex and Claude) for this staged directory.

--check-all stages both bundles into a temporary directory, runs 1-5 for each, and checks that the staged listings
(relative paths, sorted and in the order a directory walk gives them) are identical across the two bundles.

The clean room copies an absolute --file to /work/<basename>, so the session sees /work/common/... and
/work/bundles/x/statements/<tag>.lean whatever the bundle. Which run staged which bundle is written by the team to
a private run log before each spawn.
"""

from __future__ import annotations

import argparse
import re
import shlex
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_10ii as B  # noqa: E402

stage_run = B._load("g1enc_stage_run", B.G1 / "stage_run.py")
ROOT = B.ROOT
NEUTRAL = stage_run.NEUTRAL                       # "x"
TITLE = "Lean statement review"
OUTPUT = "review.json"
PREREG = HERE / "PREREG-10ii.md"
PROMPT = HERE / "prompt.md"
BUNDLE_ID = re.compile(rb"(?<![A-Za-z0-9])(b10p|b10f|b[0-4])(?![A-Za-z0-9])")
LISTINGS = ("common/", "bundles/b10p/", "bundles/b10f/", "sources/")
FILES = ("prompt.md", "key.json", "MANIFEST.json", "build_10ii.py", "extract_10ii.py", "lmp_sources.py",
         "stage_10ii.py", "score_10ii.py", "PROVENANCE.md", "DECOYS.md")


def registered(prereg: Path = PREREG) -> dict[str, str]:
    """PREREG-10ii.md section 9: path -> sha256 (table rows `| \\`path\\` | ... | \\`sha\\` |`)."""
    rows = {}
    for line in prereg.read_text().splitlines():
        m = stage_run.ROW.match(line)
        if m:
            rows[m.group(1)] = m.group(2)
    return rows


def actual() -> dict[str, str]:
    out = {f: B.sha256((HERE / f).read_bytes()) for f in FILES if (HERE / f).is_file()}
    for sub in LISTINGS:
        out[sub] = stage_run.listing_sha(HERE, sub.rstrip("/"))
    return out


def verify(prereg: Path = PREREG) -> list[str]:
    rows, have = registered(prereg), actual()
    bad = [f"{prereg.name}: section 9 gives no sha256 for {k}" for k in (*FILES, *LISTINGS) if k not in rows]
    bad += [f"{k}: sha256 {have.get(k)} != PREREG-10ii.md {rows[k]}" for k in rows if have.get(k) != rows[k]]
    return bad


def brief_paths(brief: str, tags: list[str]) -> list[str]:
    """Every path the brief names, relative to /work/ (the staged directory), with `<tag>` expanded over the tags.
    A path is a backticked or table token that starts with `/work/`, `common/` or `bundles/`; the output file
    /work/review.json is not staged and is left out."""
    toks = re.findall(r"`((?:/work/|common/|bundles/)[^`\s]*)`", brief)
    toks += re.findall(r"\|\s*(common/[^|\s]+)\s*\|", brief)
    out = []
    for t in dict.fromkeys(toks):
        t = t.removeprefix("/work/")
        if t in ("", OUTPUT):
            continue
        out += [t.replace("<tag>", g) for g in tags] if "<tag>" in t else [t]
    return list(dict.fromkeys(out))


def check_paths(out: Path, brief: str, tags: list[str]) -> list[str]:
    return [f"the brief names {p!r}, which is not in the staged directory" for p in brief_paths(brief, tags)
            if not (out / p).exists()]


def scan(out: Path, staged: list[str], allowed: set[str]) -> list[str]:
    hits = []
    items = [(f"brief {PROMPT.name}", PROMPT.read_bytes())] + [(rel, (out / rel).read_bytes()) for rel in staged]
    for rel in staged:
        items.append((f"path {rel}", rel.encode()))
    for name, data in items:
        for m in BUNDLE_ID.finditer(data):
            hits.append(f"{name}: bundle id {m.group().decode()!r}")
        text = data.decode("utf-8", errors="replace")
        hits += stage_run.scan_forbidden(name, text, allowed)
        hits += [f"{name}: forbidden {tok!r}" for tok in B.EXTRA_FORBIDDEN if tok in text]
    return hits


def tags() -> list[str]:
    return sorted(p.stem for p in (B.BUNDLES / B.P_ID / "statements").glob("*.lean"))


def stage_checked(bundle: str, out: Path, allowed: set[str]) -> tuple[list[str], list[str]]:
    if out.exists() and any(out.iterdir()):
        return [], [f"{out} exists and is not empty"]
    staged, bad = stage_run.stage(HERE, bundle, out)
    if not bad:
        bad = scan(out, staged, allowed) + check_paths(out, PROMPT.read_text(), tags())
    if bad:
        shutil.rmtree(out, ignore_errors=True)
    return staged, bad


def spawn_commands(out: Path) -> list[str]:
    files = f"--file {shlex.quote(str(out / 'common'))} --file {shlex.quote(str(out / 'bundles'))}"
    tail = f"--title {shlex.quote(TITLE)} --output {OUTPUT} --task-file {shlex.quote(str(PROMPT))} {files}"
    return [f"office spawn {stage_run.CODEX_FLAGS} {tail}", f"office spawn {stage_run.CLAUDE_FLAGS} {tail}"]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--bundle", choices=B.BUNDLE_IDS)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--check-all", action="store_true")
    a = ap.parse_args(argv)
    if a.check_all == bool(a.bundle or a.out) or (not a.check_all and not (a.bundle and a.out)):
        ap.error("give either --bundle and --out, or --check-all")
    bad = verify()
    if bad:
        print("REFUSED: this folder does not match PREREG-10ii.md section 9")
        print("\n".join(bad))
        return 1
    allowed = B.build_v2.lib_identifiers()
    print("verified: every file and listing of PREREG-10ii.md section 9")
    if a.check_all:
        listings, failed = {}, False
        with tempfile.TemporaryDirectory(prefix="g10ii-stage-") as tmp:
            for i, b in enumerate(B.BUNDLE_IDS):
                out = Path(tmp) / f"run{i}"
                staged, bad = stage_checked(b, out, allowed)
                print(f"bundle {i + 1}/{len(B.BUNDLE_IDS)}: {len(staged)} files staged, "
                      f"{'0 problems' if not bad else f'{len(bad)} problem(s)'}")
                for x in bad:
                    print("  " + x)
                failed |= bool(bad)
                if not bad:
                    listings[b] = (staged, stage_run.walk_order(out))
        vals = list(listings.values())
        same = len(vals) == len(B.BUNDLE_IDS) and all(v == vals[0] for v in vals)
        print(f"listings identical across the bundles (sorted and walk order): {same}")
        ok = not failed and same
        print("ok" if ok else "REFUSED")
        return 0 if ok else 1
    out = a.out.resolve()
    if out == ROOT or ROOT in out.parents:
        print(f"REFUSED: {out} is inside the repository; stage outside it (e.g. /tmp/g10ii/<run>)")
        return 1
    if BUNDLE_ID.search(str(out).encode()):
        print(f"REFUSED: the staging path {out} names a bundle id; use a neutral run id")
        return 1
    staged, bad = stage_checked(a.bundle, out, allowed)
    if bad:
        print("REFUSED:")
        print("\n".join(bad))
        return 1
    print(f"staged {len(staged)} files in {out} (common/, bundles/{NEUTRAL}/statements/); byte-identical to this "
          f"folder; scan: 0 hits; every path the brief names exists")
    print("spawn (record the run id -> bundle map in the private run log first):")
    for c in spawn_commands(out):
        print("  " + c)
    return 0


if __name__ == "__main__":
    sys.exit(main())
