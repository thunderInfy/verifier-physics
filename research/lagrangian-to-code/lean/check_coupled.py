"""The exact arithmetic of the coupled chain: compile CoupledExact.lean, print the statements and the axioms, record the run.

    uv run python research/lagrangian-to-code/lean/check_coupled.py [--write]

Like check_step_bound.py, whose functions it uses: `lake build` of the imported modules, then StepBoundEval, StepBoundIterate
and CoupledExact in a temporary directory, with the `import` lines of HEADERS in front and warnings as errors. Exit 0 only
if all of it compiles and every theorem has only the axioms propext, Classical.choice and Quot.sound. `--write` records the
run in check_coupled.json.
"""
import argparse
import importlib.util
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("check_step_bound_for_coupled", HERE / "check_step_bound.py")
step = importlib.util.module_from_spec(spec)
spec.loader.exec_module(step)

RECORD = HERE / "check_coupled.json"
HEADERS = {
    "StepBoundEval": step.HEADERS["StepBoundEval"],
    "StepBoundIterate": step.HEADERS["StepBoundIterate"],
    "CoupledExact": "import StepBoundIterate\nimport Mathlib.Data.Matrix.Mul\nimport Mathlib.LinearAlgebra.Matrix.Notation\n"
                    "import Mathlib.Analysis.Normed.Group.Constructions\nimport Mathlib.Data.Real.Sqrt\n"
                    "import Mathlib.Algebra.Order.Chebyshev\nimport Mathlib.Topology.MetricSpace.Contracting\n",
}


def hashes() -> dict:
    files = [*step.closure(), *(HERE / f"{m}.lean" for m in HEADERS)]
    return {str(p.relative_to(step.ROOT)): step.sha256(p) for p in files}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--write", action="store_true", help="record the run in check_coupled.json")
    a = ap.parse_args()
    before = hashes()
    for path in before:
        if step.FORBIDDEN.search((step.ROOT / path).read_text()):
            return step.refuse(f"{path} has a forbidden word")
    built = subprocess.run(["lake", "build", "PhysVerify.MidpointRounding"], cwd=step.LEAN, capture_output=True, text=True)
    if built.returncode:
        return step.refuse("lake build", built.stdout + built.stderr)
    names = re.findall(r"^theorem ([^\s:({]+)", step.text_of("CoupledExact"), re.M)
    runs = {}
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        libs = [tmp, str(step.LEAN / ".lake/build/lib/lean"),
                *map(str, sorted((step.LEAN / ".lake/packages").resolve().glob("*/.lake/build/lib/lean")))]
        env = os.environ | {"LEAN_PATH": os.pathsep.join(libs)}
        for module, header in HEADERS.items():
            run = step.lean(folder, module, header + step.text_of(module), env)
            if run["exit"]:
                return step.refuse(module, run["output"])
            runs[module] = {k: run[k] for k in ("exit", "wall_s", "peak_kb")}
        asks = "".join(f"#check @{t}\n#print axioms {t}\n" for t in names)
        shown = step.lean(folder, "Shown", f"import CoupledExact\nopen {step.SPACE}\n{asks}", env)
    found = re.findall(rf"'{re.escape(step.SPACE)}\.([^']+)' (?:depends on axioms: \[(.*?)\]|does not depend)",
                       shown["output"], re.S)
    axioms = {t: sorted(re.split(r",\s*", ax)) if ax else [] for t, ax in found}
    print(shown["output"])
    if shown["exit"] or list(axioms) != names or not all(set(ax) <= step.AXIOMS for ax in axioms.values()):
        return step.refuse("the statements or the axioms are not the expected ones")
    if before != hashes():
        return step.refuse("a source changed during the run")
    print(f"{len(axioms)} theorems, axioms: {sorted(set().union(*axioms.values()))}")
    if a.write:
        RECORD.write_text(json.dumps({
            "sources": before, "toolchain": (step.LEAN / "lean-toolchain").read_text().strip(),
            "lake_manifest_sha256": step.sha256(step.LEAN / "lake-manifest.json"), "headers": HEADERS, "runs": runs,
            "axioms": axioms}, indent=1, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
