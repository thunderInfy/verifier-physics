"""Check NotebookCfl.lean in Lean: the CFL bound of Burgers runs from one jump under an idealised step control.

    uv run python research/milestone-burgers/check_notebook_cfl.py [--packages DIR] [--write]

Compiles Godunov.lean, VariableDt.lean and NotebookRuns.lean, unchanged, to modules in a temporary directory, then
NotebookCfl.lean, which imports them. Exit 0 only if Lean accepts all four without a warning and prints exactly the
expected axioms. `--write` records the run in NotebookCfl.check.json: the sha256 of each source, the toolchain, the
Mathlib pin, the axioms as printed, the wall time and the peak memory. tests/test_notebook_cfl_theorem.py compares the
record with the files, without Lean. `--packages DIR` is as in check_variable_dt.py, whose compile step is used here.
"""
import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_notebook_runs as runs_check  # noqa: E402

base = runs_check.base
HERE, LEAN, sha256 = base.HERE, base.LEAN, base.sha256
SOURCES = (*runs_check.SOURCES, "NotebookCfl.lean")
RECORD = HERE / "NotebookCfl.check.json"
AXIOMS = runs_check.AXIOMS | {
    "NotebookCfl.lean": {f"BurgersGodunov.{n}": base.STANDARD for n in (
        "shock_cfl", "upwind_tail", "upwind_tail_chernoff", "rarefaction_cfl", "rarefaction_cfl_mirror",
        "rarefaction_cfl_fine", "shock_window", "rarefaction_window", "rarefaction_window_mirror",
        "rarefaction_window_fine", "rarefaction_cfl_fine_false", "control_const", "shock_example",
        "rarefaction_fine_example")}}


def expected(name: str) -> str:
    return "".join(f"'{thm}' depends on axioms: {ax}\n" for thm, ax in AXIOMS[name].items())


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--packages", type=Path, default=LEAN / ".lake/packages")
    ap.add_argument("--write", action="store_true", help="record the run in NotebookCfl.check.json")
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
