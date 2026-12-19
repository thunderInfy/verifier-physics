"""Replay adjacent rational search after the bounded search proof."""

import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LEAN = HERE.parents[2] / "lean"
INHERITED = ("NumSpec.sound", "NumSpec.Paper.accepted", "NumSpec.Paper.refuted")
COMPLETE = ("NumSpec.fixed_ratio_witness", "NumSpec.check_complete")
EDGE = ("NumSpec.Edge.boxes_iff", "NumSpec.Edge.compress_spec", "NumSpec.Edge.edge_complete")
SEARCH = (
    "NumSpec.Edge.searchList_sound",
    "NumSpec.Edge.searchList_iff",
    "NumSpec.Edge.search_sound",
    "NumSpec.Edge.search_eventually",
    "NumSpec.Edge.search_complete",
)
ADJACENT = (
    "NumSpec.Edge.searchAdjacent_sound",
    "NumSpec.Edge.searchAdjacent_iff",
    "NumSpec.Edge.searchAdjacent_eventually",
)


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    paths = env.get("LEAN_PATH", "").split(os.pathsep)
    if not all(Path(p).is_absolute() and Path(p).is_dir() for p in paths):
        sys.exit("Set LEAN_PATH to absolute directories of the pinned prebuilt packages.")

    module = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        (HERE.parent / "Checker.lean").read_text(encoding="utf-8"),
        (HERE.parent / "rational-complete" / "Complete.lean").read_text(encoding="utf-8"),
        *(f"#print axioms {name}" for name in COMPLETE),
        (HERE.parent / "rational-edge" / "Edge.lean").read_text(encoding="utf-8"),
        *(f"#print axioms {name}" for name in EDGE),
        (HERE.parent / "rational-search" / "Search.lean").read_text(encoding="utf-8"),
        *(f"#print axioms {name}" for name in SEARCH),
        (HERE / "Adjacent.lean").read_text(encoding="utf-8"),
        *(f"#print axioms {name}" for name in ADJACENT),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    expected = "".join(
        f"'{name}' depends on axioms: [propext, Classical.choice, Quot.sound]\n"
        for name in INHERITED + COMPLETE + EDGE + SEARCH + ADJACENT
    )
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
