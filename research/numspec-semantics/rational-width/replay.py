"""Replay the center producer and the rational field bounds in one offline run."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
CENTER = runpy.run_path(str(HERE.parent / "rational-center-producer/replay.py"))
LEAN = CENTER["LEAN"]
STANDARD = CENTER["STANDARD"]
REPORTS = CENTER["PRODUCER"]["reports"]((
    ("NumSpec.Edge.TripleWidth", "does not depend on any axioms"),
    ("NumSpec.Edge.searchQuadratic_lam", STANDARD),
    ("NumSpec.Edge.magnitude_mem", STANDARD),
    ("NumSpec.Edge.div_abs_width", STANDARD),
    ("NumSpec.Edge.localDirectCenter_width", STANDARD),
    ("NumSpec.Edge.localDirectCenter_digits", STANDARD),
), {"NumSpec.Edge.searchQuadratic_lam", "NumSpec.Edge.magnitude_mem", "NumSpec.Edge.div_abs_width"})
CASES = ((
    "(localDirectCenter (34782608695652173913043478260871 / 99999999999999999999999999999999)).map "
    "fun (n, _, w) => (n, w.lam.num.natAbs, w.lam.den)",
    "some (62, 173913043478260869565217391304355, 399999999999999999999999999999996)",
),)


def sources():
    paths = CENTER["sources"]() + (HERE / "Width.lean",)
    if len(paths) != len(set(paths)) or len(paths) != 50:
        sys.exit("Unexpected source inventory.")
    return paths


def checks():
    stages = CENTER["checks"]() + ((REPORTS, CASES),)
    names = [name for reports, _ in stages for name, _ in reports]
    expressions = [" ".join(expr.split()) for _, cases in stages for expr, _ in cases]
    if not (len(names) == len(set(names)) == 259
            and len(expressions) == len(set(expressions)) == 109):
        sys.exit("Unexpected or duplicate replay check.")
    return stages


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    fragments = [path.read_text(encoding="utf-8") for path in sources()]
    if sum(line.startswith("example ") for src in fragments for line in src.splitlines()) != 62:
        sys.exit("Unexpected kernel example inventory.")
    module = [
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *fragments,
        "open NumSpec NumSpec.Edge",
    ]
    expected = []
    for index, (reports, cases) in enumerate(checks()):
        # Checker.lean prints the first three reports.
        start = 3 if index == 0 else 0
        module.extend(f"#print axioms {name}" for name, _ in reports[start:])
        module.extend(f"#eval {expr}" for expr, _ in cases)
        expected.extend(result for _, result in reports + cases)

    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input="\n".join(module), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    if run.stdout != "".join(f"{result}\n" for result in expected):
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
