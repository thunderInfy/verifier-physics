"""Replay the byte decision and the infinite prefix and suffix theorems offline."""

import os
from pathlib import Path
from runpy import run_path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
DECISION = run_path(str(HERE.parent / "decision/replay.py"))
LEAN = DECISION["LEAN"]
IMPORTS = (
    "Mathlib.Analysis.Normed.Group.InfiniteSum",
    "Mathlib.Topology.Algebra.InfiniteSum.Ring",
)
REPORTS = {
    "Prefix": (
        "Evolution", "Evolution.summable", "Evolution.box", "Evolution.interface",
        "Evolution.mass", "Evolution.primitive", "abs_decrement", "summable_g", "iterate",
        "lower_persists", "valley_data", "Invariant", "valley_witness", "corner_iff_prefix",
        "corner_iff_invariant", "homogeneous_iff_invariant",
    ),
    "Invariant": (
        "fourSite", "Gains", "Gains.summable", "Gains.box", "Gains.mass", "Gains.newPrefix",
        "Gains.oldPrefix", "Gains.newSuffix", "Gains.oldSuffix", "Guarantees",
        "Guarantees.invariant", "Guarantees.step", "Guarantees.evolution",
        "Guarantees.persists", "Guarantees.failure", "fourSite_gain", "sound",
        "rusanov", "endpoint",
    ),
    "Decision.Input": ("localBytes_eq",),
}


def module():
    raw = (LEAN.parent / "papers/sclit-2027/local.json").read_bytes()
    return "\n".join([
        *(f"import {name}" for name in IMPORTS),
        DECISION["module"](raw),
        "namespace NumSpec.Primitive.Decision.Input",
        "set_option maxRecDepth 4096 in",
        "theorem localBytes_eq : bytes = localBytes := by decide +kernel",
        "end NumSpec.Primitive.Decision.Input",
        (HERE.parent / "cumulative/Cumulative.lean").read_text(encoding="utf-8"),
        (HERE.parent / "prefix/Prefix.lean").read_text(encoding="utf-8"),
        (HERE / "Invariant.lean").read_text(encoding="utf-8"),
        *(f"#print axioms NumSpec.Primitive.{ns}.{name}"
          for ns, names in REPORTS.items() for name in names),
    ])


def expected_names(source):
    # The inherited fragments use short names in explicitly closed namespaces.
    namespaces = []
    for line in source.splitlines():
        if line.startswith("namespace "):
            namespaces.append(line.split()[1])
        elif namespaces and line == "end " + namespaces[-1]:
            namespaces.pop()
        elif line.startswith("#print axioms "):
            yield ".".join([*namespaces, line.removeprefix("#print axioms ").strip()])


def check(source, output):
    queries = list(expected_names(source))
    names = [m[1] for line in output.splitlines()
             if (m := DECISION["DISCOVER"]["REPORT"].fullmatch(line))]
    if len(queries) != len(names):
        sys.exit(f"Expected {len(queries)} axiom reports, received {len(names)}.")
    for query, name in zip(queries, names):
        if query != name:
            sys.exit(f"Expected a report for {query}, received {name}.")
    # Check uniqueness, the standard axiom allowlist and all five displayed results.
    DECISION["check"](source, output, True)


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    if not env.get("LEAN_PATH"):
        paths = sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Supply LEAN_PATH or prebuilt pinned Lean packages.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))
    source = module()
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=source, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    if run.returncode:
        print(run.stdout, end="", file=sys.stderr)
        sys.exit(run.returncode)
    check(source, run.stdout)


if __name__ == "__main__":
    main()
