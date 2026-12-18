"""Replay discovery in one Lean module using prebuilt packages."""

import os
import re
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
LEAN = BASE.parents[1] / "lean"
CORE = (
    "Checker", "rays/Evaluate", "rays/Certificate",
    "sectors/Common", "sectors/Check", "sectors/Glue", "sectors/Sharp",
    "center/Check", "center/Glue", "center/Sharp",
    "transfer/Substitution", "transfer/Endpoints", "join/Positive", "join/Zero",
    "pick/Select", "pick/Positive", "classify/Classify",
    "language/Consistency", "language/Grammar", "discover/Solve", "discover/Burgers",
)
EXAMPLES = ("center/Challenge", "language/Examples", "discover/Examples")
EVALUATIONS = [
    "Positive center | forward (0, 2), reverse (1, 0)",
    "Negative center | forward (0, 0), reverse (0, 1)",
    "Local | radius=1/3 z=(1, (-1, 1)) l=(0, (-1, 0)) r=(0, (0, 0))",
    "Challenge | radius=1/2 z=(-1, (1, -1)) l=(-1, (0, -1)) r=(-1, (1, -1))",
]
AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
REPORT = re.compile(r"'([^']+)' (?:depends on axioms: \[(.*)\]|does not depend on any axioms)")


def source(files=CORE):
    parts = ["import Mathlib.Data.Real.Archimedean", "import Mathlib.Tactic.Linarith"]
    for name in files:
        code = (BASE / f"{name}.lean").read_text(encoding="utf-8")
        if name == "sectors/Common":
            code = f"noncomputable section\n{code}\nend"
        parts.append(code)
    return "\n".join(parts)


def check_reports(module, output):
    reports = set()
    evaluations = []
    for line in output.splitlines():
        match = REPORT.fullmatch(line)
        if match:
            name, used = match.groups()
            if used and not set(used.split(", ")) <= AXIOMS:
                sys.exit(f"Unexpected axioms for {name}: {used}")
            reports.add(name)
        else:
            evaluations.append(line)
    if evaluations != EVALUATIONS:
        sys.exit(f"Unexpected Lean evaluations: {evaluations}")
    if len(reports) != module.count("#print axioms "):
        sys.exit("Missing or duplicate Lean axiom reports.")


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    if not env.get("LEAN_PATH"):
        paths = sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Prebuild the pinned Lean dependencies or supply LEAN_PATH.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))
    module = source(CORE + EXAMPLES)
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    check_reports(module, run.stdout)


if __name__ == "__main__":
    main()
