"""Check VariableDt.lean in Lean: the weighted comparison of two runs and the CFL condition (4.5).

    uv run python research/milestone-burgers/check_variable_dt.py [--packages DIR] [--write]

Compiles Godunov.lean, unchanged, to a module in a temporary directory, then VariableDt.lean, which imports it. Exit 0
only if Lean accepts both without a warning and prints exactly the expected axioms. `--write` records the run in
VariableDt.check.json: the sha256 of each source, the toolchain, the Mathlib pin, the axioms as printed, the wall time
and the peak memory. tests/test_variable_dt_theorem.py compares the record with the files, without Lean.

`--packages DIR` is a `.lake/packages` with a built Mathlib (default: lean/.lake/packages). It is only read; that it was
built from our manifest and toolchain is checked against the two files beside its `.lake`.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEAN = HERE.parents[1] / "lean"
PINS = ("lean-toolchain", "lake-manifest.json")
SOURCES = ("Godunov.lean", "VariableDt.lean")
RECORD = HERE / "VariableDt.check.json"
STANDARD = "[propext, Classical.choice, Quot.sound]"
AXIOMS = {
    "Godunov.lean": {f"BurgersGodunov.{n}": STANDARD for n in ("F_eq_max", "godunov_H2_to_H6")},
    "VariableDt.lean": {f"BurgersGodunov.{n}": STANDARD for n in (
        "summable_weight", "summable_weighted", "summable_weighted_step", "weighted_step_le", "abs_run_le",
        "summable_weighted_run", "weighted_run_le", "cfl45", "cfl45_cells")}}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def expected(name: str) -> str:
    return "".join(f"'{thm}' depends on axioms: {ax}\n" for thm, ax in AXIOMS[name].items())


def compile_(name: str, scratch: Path, env: dict) -> tuple[int, str, float, float]:
    """Lean's exit code and output on one source, wall seconds and peak resident memory in GB."""
    log, start = scratch / f"{name}.log", time.monotonic()
    with log.open("wb") as f:
        p = subprocess.Popen(["lean", "-j1", "-DwarningAsError=true", f"--root={HERE}", "-o",
                              str((scratch / name).with_suffix(".olean")), str(HERE / name)], cwd=LEAN, env=env, stdout=f, stderr=subprocess.STDOUT)
        _, status, usage = os.wait4(p.pid, 0)
    p.returncode = os.waitstatus_to_exitcode(status)
    return p.returncode, log.read_text(), time.monotonic() - start, usage.ru_maxrss / 2**20


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--packages", type=Path, default=LEAN / ".lake/packages")
    ap.add_argument("--write", action="store_true", help="record the run in VariableDt.check.json")
    a = ap.parse_args()
    for pin in PINS:
        if (a.packages.parents[1] / pin).read_bytes() != (LEAN / pin).read_bytes():
            ap.error(f"{pin} beside --packages is not ours")
    sources = {n: sha256(HERE / n) for n in SOURCES}
    runs = {}
    with tempfile.TemporaryDirectory() as tmp:
        libs = [tmp, *map(str, sorted(a.packages.glob("*/.lake/build/lib/lean")))]
        env = os.environ | {"LEAN_PATH": os.pathsep.join(libs)}
        for name in SOURCES:
            code, out, seconds, gb = compile_(name, Path(tmp), env)
            print(out, end="")
            print(f"{name}: exit {code}, {seconds:.0f} s, {gb:.1f} GB peak")
            if code or out != expected(name):
                print(f"NOT CHECKED: {name}" + ("" if code else ", not the expected output"), file=sys.stderr)
                return 1
            runs[name] = {"exit": code, "seconds": round(seconds), "peak_gb": round(gb, 1), "axioms": AXIOMS[name]}
    if a.write:
        if sources != {n: sha256(HERE / n) for n in SOURCES}:
            ap.error("a source changed during the run")
        RECORD.write_text(json.dumps({
            "sources": sources, "toolchain": (LEAN / "lean-toolchain").read_text().strip(),
            "lake_manifest_sha256": sha256(LEAN / "lake-manifest.json"),
            "command": "lean -j1 -DwarningAsError=true --root=DIR -o OLEAN SOURCE", "runs": runs}, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
