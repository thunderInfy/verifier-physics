"""Check in Lean that the `godunov` row of specs/burgers.json has H2 to H6 (theorem spec_godunov_H2_to_H6).

    uv run python research/milestone-burgers/check_godunov.py [--spec FILE] [--write]

Reads the bytes of the spec once, puts them in hexadecimal into GodunovSpec.lean.in, and gives Lean the text
Godunov.lean + SpecReader.lean + GodunovSpec.lean.in on stdin. Lean reads the flux out of those bytes itself. Exit 0
only if Lean accepts everything without a warning and prints exactly the expected axioms. `--write` records the run
in GodunovSpec.check.json, with the sha256 of the spec and of each source; the convergence report reads the record.

Needs lean/.lake (`lake exe cache get` in lean/). Trusted here: this file's choice of spec and its copy of the bytes.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LEAN = ROOT / "lean"
SPEC = ROOT / "specs/burgers.json"
SOURCES = ("Godunov.lean", "SpecReader.lean", "GodunovSpec.lean.in")
RECORD = HERE / "GodunovSpec.check.json"
THEOREM = "BurgersGodunov.Spec.spec_godunov_H2_to_H6"
STANDARD = "[propext, Classical.choice, Quot.sound]"
AXIOMS = {"BurgersGodunov.F_eq_max": STANDARD, "BurgersGodunov.godunov_H2_to_H6": STANDARD,
          "BurgersGodunov.Spec.reads_fluxes": STANDARD,
          "BurgersGodunov.Spec.tree_flux": STANDARD, THEOREM: STANDARD}


def source(raw: bytes) -> bytes:
    rows = [raw[i:i + 64] for i in range(0, len(raw), 64)]
    literal = b",\n".join(b"  (%d, 0x%s)" % (len(r), r.hex().encode()) for r in rows)
    *fixed, template = [(HERE / name).read_bytes() for name in SOURCES]
    return b"\n".join([*fixed, template % (literal, len(raw))])


def run(raw: bytes) -> tuple[int, str]:
    """Lean's exit code and output on the assembled text."""
    env = os.environ.copy()
    if not env.get("LEAN_PATH"):
        paths = sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))
    p = subprocess.run(["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env, input=source(raw),
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return p.returncode, p.stdout.decode()


def expected() -> str:
    return "".join(f"'{name}' depends on axioms: {ax}\n" for name, ax in AXIOMS.items())


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--spec", type=Path, default=SPEC)
    ap.add_argument("--write", action="store_true", help="record the run (specs/burgers.json only)")
    a = ap.parse_args()
    raw = a.spec.read_bytes()
    code, out = run(raw)
    print(out, end="")
    if code or out != expected():
        print(f"NOT CHECKED: lean exit {code}" + ("" if code else ", but not the expected output"), file=sys.stderr)
        return 1
    print(f"checked: {THEOREM}, spec sha256 {sha256(raw)}")
    if a.write:
        if a.spec.resolve() != SPEC:
            ap.error("--write records specs/burgers.json only")
        RECORD.write_text(json.dumps({
            "theorem": THEOREM, "scheme": "godunov", "spec": "specs/burgers.json", "spec_sha256": sha256(raw),
            "sources": {n: sha256((HERE / n).read_bytes()) for n in SOURCES},
            "toolchain": (LEAN / "lean-toolchain").read_text().strip(),
            "lake_manifest_sha256": sha256((LEAN / "lake-manifest.json").read_bytes()),
            "command": "lean -j1 -DwarningAsError=true --stdin", "exit": code,
            "axioms": AXIOMS}, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
