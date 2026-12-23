"""Check ShockRate.lean in Lean: the L1 rate of the window run from a jump a > b towards the exact shock.

    uv run python research/milestone-burgers/check_shock_rate.py [--packages DIR] [--write]

Compiles Godunov.lean, VariableDt.lean, NotebookRuns.lean, NotebookCfl.lean and FanRate.lean, unchanged, to modules in a
temporary directory, then ShockRate.lean, which imports them. Exit 0 only if Lean accepts all six without a warning and
prints exactly the expected axioms. `--write` records the run in ShockRate.check.json: the sha256 of each source, the
toolchain, the Mathlib pin, the axioms as printed, the wall time and the peak memory. tests/test_shock_rate_theorem.py
compares the record with the files, without Lean. `--packages DIR` is as in check_variable_dt.py, whose compile step is
used here.
"""
import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_fan_rate as fan_check  # noqa: E402
import check_notebook_cfl as cfl_check  # noqa: E402

base = fan_check.base
HERE, LEAN, sha256 = base.HERE, base.LEAN, base.sha256
SOURCES = (*cfl_check.SOURCES, "FanRate.lean", "ShockRate.lean")
RECORD = HERE / "ShockRate.check.json"
AXIOMS = cfl_check.AXIOMS | fan_check.AXIOMS | {
    "ShockRate.lean": {f"BurgersGodunov.{n}": base.STANDARD for n in (
        "shock_energy_step", "shock_cell_area", "shock_area_le", "l1Error_eq_l1Dist", "shock_integrable", "shock_rate",
        "shock_rate_between", "shock_limit", "jumpSolution_integrable", "jump_rate", "shock_rate_example")}}


def expected(name: str) -> str:
    return "".join(f"'{thm}' depends on axioms: {ax}\n" for thm, ax in AXIOMS[name].items())


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--packages", type=Path, default=LEAN / ".lake/packages")
    ap.add_argument("--write", action="store_true", help="record the run in ShockRate.check.json")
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
