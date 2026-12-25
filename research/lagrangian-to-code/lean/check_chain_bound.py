"""The energy bound of the chain for every n: compile the proofs, print the statements and the axioms, compare with measurements.

    uv run python research/lagrangian-to-code/lean/check_chain_bound.py [--write]

1. PROOFS. Like check_chain_program.py, whose parts it uses: `lake build` of the imported modules, then the files of HEADERS
   in a temporary directory, with these `import` lines in front and warnings as errors. Every theorem of the ChainBound
   files may have only the axioms propext, Classical.choice and Quot.sound.
2. THE CERTIFICATES ARE THOSE OF THE GENERATOR: ChainBoundGen.py writes ChainBoundS.lean and ChainBoundS1.lean again, and the
   text must be the same. Lean does not need this. It says where the numbers come from.
3. MEASURED. Both bounds (E = 1/2 and E = 1) must be above every |change of H| in one step that coupled_chain.json has for the
   sextic, for every n there. These are tests in doubles from starts with H = 1 up to rounding, h = 1/8: inside the hypotheses
   of both instances, but not near H = 2, and with another J than the instances have.

Exit 0 only if all of that holds. `--write` records the run in check_chain_bound.json.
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
sys.path.insert(0, str(HERE))
import ChainBoundGen as gen  # noqa: E402

spec = importlib.util.spec_from_file_location("check_step_bound_for_chain_bound", HERE / "check_step_bound.py")
step = importlib.util.module_from_spec(spec)
spec.loader.exec_module(step)

RECORD = HERE / "check_chain_bound.json"
MEASURED = HERE.parent / "coupled_chain.json"
COUPLED = ["Mathlib.Data.Matrix.Mul", "Mathlib.LinearAlgebra.Matrix.Notation", "Mathlib.Analysis.Normed.Group.Constructions",
           "Mathlib.Data.Real.Sqrt", "Mathlib.Algebra.Order.Chebyshev", "Mathlib.Topology.MetricSpace.Contracting"]
FIELD = "Mathlib.Algebra.BigOperators.Field"
HEADERS = {
    "StepBoundEval": step.HEADERS["StepBoundEval"],
    "StepBoundIterate": step.HEADERS["StepBoundIterate"],
    "ChainProgram": "import StepBoundIterate\n",
    "CoupledExact": "import StepBoundIterate\n" + "".join(f"import {m}\n" for m in COUPLED),
    "ChainBoundExact": f"import CoupledExact\nimport ChainProgram\nimport {FIELD}\n",
    "ChainBoundWindow": "import ChainBoundExact\n",
    "ChainBoundRound": "import ChainBoundWindow\n",
    "ChainBoundSound": "import ChainBoundRound\n",
    "ChainBoundIterate": "import ChainBoundSound\n",
    "ChainBoundEnergy": "import ChainBoundRound\n",
    "ChainBound": "import ChainBoundIterate\nimport ChainBoundEnergy\n",
    "ChainBoundS": "import ChainBound\n",
    "ChainBoundS1": "import ChainBoundS\n",
}
OURS = [m for m in HEADERS if m.startswith("ChainBound")]


def hashes() -> dict:
    files = [*step.closure(), *(HERE / f"{m}.lean" for m in HEADERS), HERE / "ChainBoundGen.py", MEASURED]
    return {str(p.relative_to(step.ROOT)): step.sha256(p) for p in files}


def compare() -> list[dict]:
    """The bound |H' - H| <= c(n) E u of the instances against the largest measured change, for each n."""
    largest: dict[int, float] = {}
    for row in json.loads(MEASURED.read_text())["rows"]:
        if row["potential"] == "sextic":
            seen = max(row["rounding"], row["at_needed"], row["searched"])
            largest[row["n"]] = max(largest.get(row["n"], 0), seen)
    out = []
    for energy, _ in gen.INSTANCES.values():
        cert = gen.propose(gen.SEXTIC, energy, gen.F(1, 8), 32)
        for n, seen in sorted(largest.items()):
            bound = gen.bound(cert, n) * float(energy)
            out.append({"E": str(energy), "J": cert["J"], "n": n, "measured_in_u": round(seen, 3), "bound_in_u": round(bound, 1),
                        "ratio": round(bound / seen, 1)})
            print("MEASURED", out[-1])
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--write", action="store_true", help="record the run in check_chain_bound.json")
    a = ap.parse_args()
    before = hashes()
    for path in before:
        if path.endswith(".lean") and step.FORBIDDEN.search((step.ROOT / path).read_text()):
            return step.refuse(f"{path} has a forbidden word")
    for module in gen.INSTANCES:
        if gen.lean_file(module) != (HERE / f"{module}.lean").read_text():
            return step.refuse(f"{module}.lean is not what ChainBoundGen.py writes")
    rows = compare()
    if not rows or any(r["bound_in_u"] <= r["measured_in_u"] for r in rows):
        return step.refuse("MEASURED: a measured change is above the bound")
    built = subprocess.run(["lake", "build", "PhysVerify.MidpointRounding", *COUPLED, FIELD], cwd=step.LEAN,
                           capture_output=True, text=True)
    if built.returncode:
        return step.refuse("lake build", built.stdout + built.stderr)
    names = [t for m in OURS for t in re.findall(r"^theorem ([^\s:({]+)", step.text_of(m), re.M)]
    runs = {}
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        libs = [tmp, str(step.LEAN / ".lake/build/lib/lean"),
                *map(str, sorted((step.LEAN / ".lake/packages").resolve().glob("*/.lake/build/lib/lean")))]
        env = os.environ | {"LEAN_PATH": os.pathsep.join(libs)}
        for module, header in HEADERS.items():
            done = step.lean(folder, module, header + step.text_of(module), env)
            if done["exit"]:
                return step.refuse(module, done["output"])
            runs[module] = {k: done[k] for k in ("exit", "wall_s", "peak_kb")}
            print(module, runs[module], flush=True)
        shown = step.lean(folder, "Shown", f"import ChainBoundS1\nopen {step.SPACE} PhysVerify\n"
                          + "".join(f"#check @{t}\n#print axioms {t}\n" for t in names), env)
    found = re.findall(rf"'{re.escape(step.SPACE)}\.([^']+)' (?:depends on axioms: \[(.*?)\]|does not depend)",
                       shown["output"], re.S)
    axioms = {t: sorted(re.split(r",\s*", ax)) if ax else [] for t, ax in found}
    print(shown["output"])
    if shown["exit"] or list(axioms) != names or not all(set(ax) <= step.AXIOMS for ax in axioms.values()):
        return step.refuse("the statements or the axioms are not the expected ones")
    print(f"{len(axioms)} theorems, axioms: {sorted(set().union(*axioms.values()))}")
    if before != hashes():
        return step.refuse("a source changed during the run")
    if a.write:
        RECORD.write_text(json.dumps({
            "sources": before, "check_py_sha256": step.sha256(Path(__file__)),
            "toolchain": (step.LEAN / "lean-toolchain").read_text().strip(),
            "lake_manifest_sha256": step.sha256(step.LEAN / "lake-manifest.json"), "headers": HEADERS, "runs": runs,
            "axioms": axioms,
            "measured": {"what": "largest |change of H| in one step, TESTS in doubles (coupled_chain.json, sextic, H = 1), "
                                 "against the proved bound", "rows": rows}}, indent=1, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
