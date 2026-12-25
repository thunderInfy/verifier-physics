"""Check JumpRun.lean in Lean: Statement N for PyClaw's step and acceptance test, over the real numbers.

    uv run python research/milestone-burgers/check_jump_run.py [--packages DIR] [--write]

Compiles the six files of check_shock_rate.py, unchanged, to modules in a temporary directory, then JumpRun.lean, which
imports them. Exit 0 only if Lean accepts all seven without a warning and prints exactly the expected axioms. `--write`
records the run in JumpRun.check.json: the sha256 of each source, the toolchain, the Mathlib pin, the axioms as printed,
the wall time and the peak memory. tests/test_jump_run_theorem.py compares the record with the files, without Lean.
`--packages DIR` is as in check_variable_dt.py, whose compile step is used here.
"""
import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_shock_rate as shock_check  # noqa: E402

base = shock_check.base
HERE, LEAN, sha256 = base.HERE, base.LEAN, base.sha256
SOURCES = (*shock_check.SOURCES, "JumpRun.lean")
RECORD = HERE / "JumpRun.check.json"
AXIOMS = shock_check.AXIOMS | {
    "JumpRun.lean": {f"BurgersGodunov.{n}": base.STANDARD for n in (
        "amdq_eq", "apdq_eq", "pyRun_eq_windowRun", "accepted_of_pyAccepted", "pyAccepted_iff", "pyAccepted_of_fixed",
        "jumpSolution_shift", "step_at_time", "JumpDataNear.face", "pyclaw_jump_bound_near",
        "pyclaw_jump_bound", "pyclaw_jump_example")}}


def expected(name: str) -> str:
    return "".join(f"'{thm}' depends on axioms: {ax}\n" for thm, ax in AXIOMS[name].items())


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--packages", type=Path, default=LEAN / ".lake/packages")
    ap.add_argument("--write", action="store_true", help="record the run in JumpRun.check.json")
    a = ap.parse_args()
    for pin in base.PINS:
        if (a.packages.parents[1] / pin).read_bytes() != (LEAN / pin).read_bytes():
            ap.error(f"{pin} beside --packages is not ours")
    sources = {n: sha256(HERE / n) for n in SOURCES}
    runs = {}
    with tempfile.TemporaryDirectory() as tmp:
        libs = [tmp, *map(str, sorted(a.packages.glob("*/.lake/build/lib/lean")))]
        env = os.environ | {"LEAN_PATH": os.pathsep.join(libs)}
        for name in SOURCES:
            code, out, seconds, gb = base.compile_(name, Path(tmp), env)
            print(out, end="")
            print(f"{name}: exit {code}, {seconds:.0f} s, {gb:.1f} GB peak", flush=True)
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
