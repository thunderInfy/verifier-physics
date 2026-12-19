"""Replay the rectangular bounds after the rational encoding proofs."""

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

ENCODING = (
    "NumSpec.Edge.mem_levels_iff_encode_lt",
    "NumSpec.Edge.mem_levels_of_height",
    "NumSpec.Edge.height_of_mem_levels",
)

WINDOW = (
    "NumSpec.Edge.rectangle_of_mem_levels",
    "NumSpec.Edge.mem_levels_of_rectangle",
    "NumSpec.Edge.windowX",
    "NumSpec.Edge.windowY",
    "NumSpec.Edge.windowX_pos",
    "NumSpec.Edge.windowX_lt_windowY",
    "NumSpec.Edge.window_ratio",
    "NumSpec.Edge.window_subset_levels",
    "NumSpec.Edge.windowIndex",
    "NumSpec.Edge.windowIndex_spec",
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
        (HERE.parent / "rational-encoding" / "Encoding.lean").read_text(encoding="utf-8"),
        *(f"#print axioms {name}" for name in ENCODING),
        (HERE / "Window.lean").read_text(encoding="utf-8"),
        *(f"#print axioms {name}" for name in WINDOW),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    expected = "".join(
        f"'{name}' does not depend on any axioms\n"
        if name == "NumSpec.Edge.windowIndex"
        else f"'{name}' depends on axioms: [propext, Classical.choice, Quot.sound]\n"
        for name in INHERITED + COMPLETE + EDGE + SEARCH + ENCODING + WINDOW
    )
    if run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
