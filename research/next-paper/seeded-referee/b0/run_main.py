"""Run B0 on the 9 main bundles, twice, with provenance (README.md, B0-6), or refuse.

Usage (from the repository root):
  python3 -I research/next-paper/seeded-referee/b0/run_main.py                  # stage, check, run twice, compare
  python3 -I research/next-paper/seeded-referee/b0/run_main.py --write          # ... and write runs/main/
  python3 -I research/next-paper/seeded-referee/b0/run_main.py --bundles DIR --refs DIR [--write]

Inputs, all reproduced from the repository:
  - bundles: `key/build_key.py --stage DIR` (key/KEY.md, "Staging"); only the 9 main bundles are run, and every staged
    file of each is checked against that bundle's `staged_sha256` in key/key.json (the same file set, the same bytes);
  - references: `b1/stage_refs.py --out DIR` (b1/REFS.md); the sha256 of DIR/REFS.SHA256SUMS must be REFS_SUMS_SHA
    and every reference file must have the sha256 that file gives;
  - b0.py: its sha256 must be B0_SHA.
Any mismatch stops the run before b0.py runs. Then, per bundle, b0.py runs as a separate process into run 1's folder,
then again into run 2's; a non-zero exit or two outputs that differ by a byte stop the run and nothing is written.

With --write, run 1's outputs go to runs/main/<bundle id>.json and runs/main/PROVENANCE.json records the commit, the
python version, the pins, per bundle the digests of its inputs and outputs, both runs' output shas and one structural
count (one_sided_side_definition_units). This script reads no verdict, issue or other unit content of the outputs
beyond that count (the units' `notes` are searched for B0's one-sided side-definition notes, nothing is printed).

Standard library only. Nothing here runs b1.py, touches the pilot bundles' outputs or scores anything.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
SR = HERE.parent
ROOT = HERE.parents[3]
B0_PY = HERE / "b0.py"
KEY_JSON = SR / "key" / "key.json"
OUT_DIR = HERE / "runs" / "main"

B0_SHA = "52ea1450c8d4a85447e93f0d7fbaf58fe4c11ffd3b8979567058d4b3faab143b"
REFS_SUMS_SHA = "d84e6660373227955af2f66f0c752d1e35928d42dc21005e10e6f9fb85f938ee"
REFS_SUMS = "REFS.SHA256SUMS"
MAIN = ("r496990", "r681579", "r305801", "r602703", "r827362", "r326891", "r337196", "r976563", "r394155")
PILOT = ("r523051", "r727260")
STATEMENTS = "bundles/x/statements"
DIGEST_RULE = ("sha256 of the sha256sum-style listing: one line '<sha256>  <path>' per file, paths relative to the "
               "folder named, sorted by path (bytes), each line ending in a newline")


class Stop(Exception):
    """A pin does not hold, b0.py failed, or the two runs differ: nothing is written."""


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def files_under(d: Path) -> dict[str, str]:
    """{path relative to d: sha256} of every file under d."""
    return {p.relative_to(d).as_posix(): sha(p.read_bytes()) for p in sorted(d.rglob("*")) if p.is_file()}


def listing_digest(shas: dict[str, str]) -> str:
    return sha("".join(f"{s}  {p}\n" for p, s in sorted(shas.items(), key=lambda kv: kv[0].encode())).encode())


def _b0():
    """b0.py as a module, for its note template and definition regex (it runs nothing on import)."""
    spec = importlib.util.spec_from_file_location("sr_b0_run_main_b0", B0_PY)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def one_sided_notes(b0) -> list[str]:
    """B0's one-sided side-definition notes, exactly as compare_roles words them (the side definition is role 2)."""
    r = b0.ROLE_NAME[2]
    return [f"The statement has a {r} definition the reference lacks.",
            f"The reference has a {r} definition the statement lacks."]


def has_side_definition(b0, path: Path) -> bool:
    """Whether part 1 of a statement or reference file has a `_statement_2` definition (b0.read_roles' section and
    regex, without reading the file through b1's reader)."""
    _h, _s, rest = path.read_text(encoding="utf-8").partition("-/")
    section = re.split(r"(?m)^\s*--\s*2\.", rest, maxsplit=1)[0]
    return any(m[1] for m in b0.DEF_RE.finditer(section))


def stage(tmp: Path) -> tuple[Path, Path]:
    bundles, refs = tmp / "bundles", tmp / "refs"
    for cmd in ([str(SR / "key" / "build_key.py"), "--stage", str(bundles)],
                [str(SR / "b1" / "stage_refs.py"), "--out", str(refs)]):
        p = subprocess.run([sys.executable, "-I", *cmd], cwd=ROOT, capture_output=True, text=True)
        if p.returncode:
            raise Stop(f"{Path(cmd[0]).name} exited {p.returncode}: {p.stderr.strip()[-500:]}")
    return bundles, refs


def check_pins(bundles: Path, refs: Path) -> dict:
    """Every pin, or Stop. Returns the per-bundle input digests."""
    b0_sha = sha(B0_PY.read_bytes())
    if b0_sha != B0_SHA:
        raise Stop(f"b0.py sha256 {b0_sha} is not B0_SHA")
    sums = (refs / REFS_SUMS).read_bytes()
    if sha(sums) != REFS_SUMS_SHA:
        raise Stop(f"{REFS_SUMS} sha256 {sha(sums)} is not the pinned one")
    listed = dict(reversed(ln.split("  ", 1)) for ln in sums.decode().splitlines() if ln)
    on_disk = {p: s for p, s in files_under(refs).items() if p != REFS_SUMS}
    if on_disk != listed:
        raise Stop(f"the reference files are not the ones {REFS_SUMS} lists")
    if sorted({p.split("/")[0] for p in listed}) != sorted(MAIN):
        raise Stop("the reference dirs are not the 9 main bundles'")
    key = json.loads(KEY_JSON.read_text(encoding="utf-8"))
    kb = {b["id"]: b for b in key["bundles"]}
    if sorted(b for b, x in kb.items() if x["run"] == "main") != sorted(MAIN):
        raise Stop("key.json's main bundles are not the 9 expected")
    if sorted(b for b, x in kb.items() if x["run"] == "pilot") != sorted(PILOT):
        raise Stop("key.json's pilot bundles are not the 2 expected")
    out = {}
    for bid in MAIN:
        staged = files_under(bundles / bid)
        if staged != kb[bid]["staged_sha256"]:
            raise Stop(f"{bid}: the staged files are not key.json's staged_sha256")
        ref = {p.split("/", 2)[2]: s for p, s in listed.items() if p.startswith(f"{bid}/ref/")}
        stmts = sorted(p for p in staged if p.startswith(STATEMENTS + "/") and p.endswith(".lean"))
        if sorted(f"{STATEMENTS}/{p}" for p in ref) != stmts:
            raise Stop(f"{bid}: the reference files are not one per statement file")
        out[bid] = {"staged_files": len(staged), "staged_digest": listing_digest(staged),
                    "ref_files": len(ref), "ref_digest": listing_digest(ref)}
    return out


def run_b0(bundles: Path, refs: Path, out: Path, bid: str) -> bytes:
    f = out / f"{bid}.json"
    p = subprocess.run([sys.executable, "-I", str(B0_PY), str(bundles / bid), "--reference", str(refs / bid / "ref"),
                        "--out", str(f)], cwd=ROOT, capture_output=True, text=True)
    if p.returncode:
        raise Stop(f"{bid}: b0.py exited {p.returncode}: {p.stderr.strip()[-500:]}")
    return f.read_bytes()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--bundles", type=Path, help="a folder build_key.py --stage wrote (default: stage one)")
    ap.add_argument("--refs", type=Path, help="a folder stage_refs.py --out wrote (default: stage one)")
    ap.add_argument("--write", action="store_true", help="write runs/main/ (run 1's outputs and PROVENANCE.json)")
    a = ap.parse_args(argv)
    if (a.bundles is None) != (a.refs is None):
        ap.error("give both --bundles and --refs, or neither")
    try:
        # a neutral name: build_key.py refuses a path naming a bundle id (b0-b4 among them) or a role
        with tempfile.TemporaryDirectory(prefix="floorrun") as t:
            tmp = Path(t)
            bundles, refs = (a.bundles.resolve(), a.refs.resolve()) if a.bundles else stage(tmp)
            inputs = check_pins(bundles, refs)
            b0 = _b0()
            side_refs = sum(has_side_definition(b0, p) for bid in MAIN for p in (refs / bid / "ref").glob("*.lean"))
            side_stmts = sum(has_side_definition(b0, p) for bid in MAIN
                             for p in (bundles / bid / STATEMENTS).glob("*.lean"))
            runs = {1: tmp / "run1", 2: tmp / "run2"}
            outs: dict[int, dict[str, bytes]] = {1: {}, 2: {}}
            for n, d in runs.items():
                d.mkdir()
                for bid in MAIN:
                    outs[n][bid] = run_b0(bundles, refs, d, bid)
            differ = [bid for bid in MAIN if outs[1][bid] != outs[2][bid]]
            if differ:
                raise Stop(f"run 1 and run 2 differ for {', '.join(differ)}")
            notes = one_sided_notes(b0)
            one_sided = sum(any(s in (u.get("notes") or "") for s in notes)
                            for bid in MAIN for u in json.loads(outs[1][bid])["units"])
            print(f"b0.py sha256 {B0_SHA}")
            print(f"{REFS_SUMS} sha256 {REFS_SUMS_SHA}")
            for bid in MAIN:
                print(f"{bid}: {sha(outs[1][bid])} (run 2 {sha(outs[2][bid])})")
            print("determinism: two runs byte-identical")
            print(f"side definitions in the inputs: reference files {side_refs}, statement files {side_stmts}")
            print(f"one_sided_side_definition_units: {one_sided}")
            if one_sided or side_refs or side_stmts:
                raise Stop("a side definition is present; not writing")
            if a.write:
                head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True,
                                      check=True).stdout.strip()
                OUT_DIR.mkdir(parents=True, exist_ok=True)
                for bid in MAIN:
                    (OUT_DIR / f"{bid}.json").write_bytes(outs[1][bid])
                prov = {
                    "what": "B0 (b0.py) on the 9 main bundles, run twice per bundle as separate processes "
                            "(README.md, B0-6); the files beside this one are run 1's outputs",
                    "commit": head,
                    "python": sys.version,
                    "b0_sha256": B0_SHA,
                    "refs_sha256sums_sha256": REFS_SUMS_SHA,
                    "digest_rule": DIGEST_RULE,
                    "bundles": {bid: {**inputs[bid], "output": f"{bid}.json", "output_sha256": sha(outs[1][bid]),
                                      "run1_sha256": sha(outs[1][bid]), "run2_sha256": sha(outs[2][bid])}
                                for bid in MAIN},
                    "determinism": "two runs byte-identical",
                    "one_sided_side_definition_note": notes,
                    "one_sided_side_definition_units": one_sided,
                    "side_definition_files": {"reference": side_refs, "statement": side_stmts},
                }
                (OUT_DIR / "PROVENANCE.json").write_text(json.dumps(prov, ensure_ascii=False, indent=1) + "\n",
                                                         encoding="utf-8")
                print(f"wrote {OUT_DIR.relative_to(ROOT)}/ (9 outputs, PROVENANCE.json)")
    except Stop as ex:
        print(f"STOP: {ex}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
