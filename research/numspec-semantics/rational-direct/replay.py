"""Replay direct bisection and require the complete ordered Lean transcript."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
BRACKET = runpy.run_path(str(BASE / "rational-bracket/replay.py"))
INVERSE = BRACKET["INVERSE"]
HALVING = runpy.run_path(str(BASE / "rational-halving/replay.py"))
BISECT = runpy.run_path(str(BASE / "rational-bisect/replay.py"))
LEAN = INVERSE["LEAN"]
STANDARD = INVERSE["STANDARD"]
DIRECT = (
    "NumSpec.Edge.localDirect",
    "NumSpec.Edge.localDirect_bound",
    "NumSpec.Edge.localDirect_fst",
    "NumSpec.Edge.localDirect_fst_eq_localBisect",
    "NumSpec.Edge.localBracket_exists_plan_iff",
)
CASES = (
    ("localDirect (1/3)", "none"),
    ("localDirect (1/2)", "some (12, [20, 12, 8, 10, 11])"),
    ("localDirect 2", "some (4, [8, 4, 2, 3])"),
    ("localDirect (3/8)", "some (35, [40, 28, 34, 37, 35])"),
)


def sources():
    paths = BRACKET["sources"]() + (
        BASE / "rational-halving/Halving.lean",
        BASE / "rational-bisect/Bisect.lean",
        HERE / "Direct.lean",
    )
    if len(paths) != len(set(paths)):
        sys.exit("Duplicate source fragment.")
    return paths


def reports():
    inverse = INVERSE["report_names"]()
    bracket = BRACKET["BRACKET"]
    halving = tuple((f"{HALVING['PREFIX']}.{name}", result)
                    for name, result in HALVING["REPORTS"])
    bisect = BISECT["report_names"]()[110:]
    names = inverse + bracket + tuple(name for name, _ in halving) + bisect
    if (len(inverse) != 138 or len(bracket) != 6 or len(halving) != 11 or len(bisect) != 5
            or len(DIRECT) != 5 or len(set(names + DIRECT)) != 165):
        sys.exit("Unexpected axiom inventory.")

    expected = "".join(INVERSE["report"](name) for name in inverse)
    expected += "".join(
        f"'{name}' {BRACKET['SMALLER'].get(name, STANDARD)}\n" for name in bracket
    )
    expected += "".join(f"'{name}' {result}\n" for name, result in halving)
    for name in bisect:
        prefix = "_private._stdin.0." if name in BISECT["PRIVATE"] else ""
        expected += f"'{prefix}{name}' {BISECT['SMALLER'].get(name, STANDARD)}\n"
    return names, expected


def evaluations():
    inverse = INVERSE["evaluations"]()
    bracket = tuple((f"localBracketIndex ({c})", result) for c, result in BRACKET["CASES"])
    halving = tuple(
        (f"{HALVING['PREFIX']}.bisect (fun B => decide ({n} ≤ B)) {lo} {hi}", result)
        for lo, hi, n, result in HALVING["CASES"]
    )
    bisect = BISECT["CASES"]
    cases = inverse + bracket + halving + bisect
    if (len(inverse) != 24 or len(bracket) != 8 or len(halving) != 6 or len(bisect) != 5
            or len(CASES) != 4 or len(dict(cases + CASES)) != 47):
        sys.exit("Unexpected evaluation inventory.")
    return cases


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    names, expected = reports()
    cases = evaluations()
    # Checker prints the first three reports.
    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        *(path.read_text(encoding="utf-8") for path in sources()),
        *(f"#print axioms {name}" for name in names[3:]),
        "open NumSpec NumSpec.Edge",
        *(f"#eval {expr}" for expr, _ in cases),
        *(f"#print axioms {name}" for name in DIRECT),
        *(f"#eval {expr}" for expr, _ in CASES),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    expected += "".join(f"{result}\n" for _, result in cases)
    expected += "".join(f"'{name}' {STANDARD}\n" for name in DIRECT)
    expected += "".join(f"{result}\n" for _, result in CASES)
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
