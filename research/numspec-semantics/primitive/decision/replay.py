"""Check the file decision and its examples in a single pinned Lean process."""

import argparse
import os
from pathlib import Path
from runpy import run_path
import subprocess
import sys

BASE = Path(__file__).resolve().parents[2]
DISCOVER = run_path(str(BASE / "discover/replay.py"))
LEAN = DISCOVER["LEAN"]
FILES = DISCOVER["CORE"] + (
    "fan/Compile", "fan/Represent", "reconstruct/Samples", "reconstruct/Normalize",
    "querylower/Kernel", "querylower/Reversal", "querylower/Lower",
    "text/Grammar", "text/Parser", "file/File", "decode/Decode", "pipeline/Pipeline",
    "rigidity/Rigidity", "primitive/Primitive", "primitive/converse/Converse",
    "primitive/corner/Corner", "primitive/decision/Decision", "primitive/decision/Examples",
)
IMPORTS = (
    "Lean.Elab.Deriving.ToExpr",
    "Mathlib.LinearAlgebra.Dimension.Constructions", "Mathlib.Algebra.Group.Support",
    "Mathlib.Data.Set.Finite.Basic", "Mathlib.Logic.Function.Iterate", "Mathlib.Tactic.FieldSimp",
)
REPORTS = {
    "Rigidity": run_path(str(BASE / "rigidity/replay.py"))["RESULTS"],
    "Primitive.Corner": (
        "peak_increments", "peak_upper", "peak_cost", "AdmissibleAt", "admissible_iff",
        "admissible_step", "admissible_iterate", "decrement_upper", "decrement_bounds",
        "scaled_cost", "lower_step", "lower_iterate", "minimum_fixed", "valley_in_box",
        "valley_center", "valley_far", "valley_outer", "valley_away", "valley_witness",
        "corner_iff_valley", "corner_iff_preserves", "corner_iff_iterates", "corner_iff_finite",
        "TwoHomogeneous", "unit_iff_corner", "homogeneous_iff_preserves",
        "homogeneous_iff_iterates", "diagonal_iff_all_ratios",
    ),
    "Primitive.Decision": (
        "run", "certified", "success_iff", "none_iff", "delete", "Guarantees",
        "Guarantees.step", "Guarantees.iterates", "Guarantees.failure", "sound",
        "localBytes", "endpointBytes", "zeroBytes", "malformedBytes",
        "rusanov", "endpoint", "radius_zero", "malformed", "render",
        "Input.bytes", "Input.displayed", "Input.checked",
    ),
}
REQUIRED = {
    f"NumSpec.{namespace}.{name}"
    for namespace, names in REPORTS.items()
    for name in names
}
DEMO = [
    "Local Rusanov | radius=1/3 corner=-1/2 valley gains a lower bound",
    "Endpoint | radius=1/2 corner=0 preserved",
    "Zero radius | no decision",
    "Malformed | no decision",
]


def module(raw: bytes):
    imports = dict.fromkeys(f"import {name}" for name in IMPORTS)
    body = []
    codes = ", ".join(map(str, raw))
    parts = [
        DISCOVER["source"](FILES),
        f"def NumSpec.Primitive.Decision.Input.bytes : List ℕ := [{codes}]",
        (BASE / "primitive/decision/Input.lean").read_text(encoding="utf-8"),
    ]
    for line in "\n".join(parts).splitlines():
        if line.startswith("import "):
            imports[line] = None
        else:
            body.append(line)
    queries = [f"#print axioms {name}" for name in sorted(REQUIRED)]
    return "\n".join([*imports, *body, *queries])


def check(source, output, regression):
    reports = set()
    demo = []
    for line in output.splitlines():
        match = DISCOVER["REPORT"].fullmatch(line)
        if not match:
            demo.append(line)
            continue
        name, used = match.groups()
        if name in reports:
            sys.exit(f"Duplicate axiom report for {name}")
        if used and not set(used.split(", ")) <= DISCOVER["AXIOMS"]:
            sys.exit(f"Unexpected axioms for {name}: {used}")
        reports.add(name)
    if len(reports) != source.count("#print axioms ") or not REQUIRED <= reports:
        sys.exit(f"Wrong axiom report count or missing declarations: {sorted(REQUIRED - reports)}")
    if len(demo) != len(DEMO) + 1 or demo[:-1] != DEMO or not demo[-1].startswith("File | "):
        sys.exit(f"Unexpected Lean output: {demo}")
    if regression:
        if demo[-1] != DEMO[0].replace("Local Rusanov", "File"):
            sys.exit(f"Unexpected local file decision: {demo[-1]}")
        print(*DEMO, sep="\n")
    else:
        print(demo[-1])
    print(f"Checked {len(reports)} axiom reports.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", type=Path, help="check this file instead of local.json")
    args = parser.parse_args()
    path = args.file or LEAN.parent / "papers/sclit-2027/local.json"
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    if not env.get("LEAN_PATH"):
        paths = sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Prebuild the pinned Lean dependencies or supply LEAN_PATH.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))
    source = module(path.read_bytes())
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=source, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    if run.returncode:
        print(run.stdout, end="", file=sys.stderr)
        sys.exit(run.returncode)
    check(source, run.stdout, args.file is None)


if __name__ == "__main__":
    main()
