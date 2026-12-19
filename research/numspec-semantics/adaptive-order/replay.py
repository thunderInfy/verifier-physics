"""Replay adaptive order comparisons on checked Burgers files."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
FINITE = runpy.run_path(str(BASE / "finite-order/replay.py"))
FAMILY = FINITE["FAMILY"]
LEAN = FINITE["LEAN"]
PROTOCOL = ["NumSpec.Adaptive.RunFrom.replay", "NumSpec.Adaptive.RunFrom.unique"]
RESULTS = [
    "NumSpec.Adaptive.Order.Query",
    "NumSpec.Adaptive.Order.answer",
    "NumSpec.Adaptive.Order.answer_true_iff",
    "NumSpec.Adaptive.Order.false_refutes",
    "NumSpec.Adaptive.Order.matching_run",
    "NumSpec.Adaptive.Order.SoundYes",
    "NumSpec.Adaptive.Order.no_sound_yes",
    "NumSpec.Adaptive.Order.half_file",
    "NumSpec.Adaptive.Order.no_decider",
]


def inventory():
    printed, requested = FINITE["inventory"]()
    inherited = printed + requested
    if (len(printed) != 101 or len(inherited) != 261 or len(PROTOCOL) != 2
            or len(RESULTS) != 9 or len(set(inherited + PROTOCOL + RESULTS)) != 272):
        sys.exit("Unexpected theorem inventory.")
    return printed, requested + RESULTS


def report(name):
    # Pin even the smaller axiom lists in the inherited reports.
    axioms = {
        "NumSpec.Language.AtomLine.comparable": "propext, Quot.sound",
        "NumSpec.Text.parse_spell": "propext",
        "NumSpec.Decode.spell_safe": "propext",
    }.get(name, "propext, Classical.choice, Quot.sound")
    return f"'{name}' depends on axioms: [{axioms}]"


def check_output(output, printed, requested):
    evaluations = FAMILY["SPELLING"]["GUIDE"]["SYNTHESIS"]["EVALUATIONS"]
    # Protocol prints its own two reports after the synthesis evaluations.
    expected = [
        *(report(name) for name in printed),
        *evaluations,
        *(f"'{name}' does not depend on any axioms" for name in PROTOCOL),
        *(report(name) for name in requested),
    ]
    lines = output.splitlines()
    if len(evaluations) != 9 or len(lines) != 281:
        sys.exit("Unexpected evaluation or output count.")
    for want, got in zip(expected, lines, strict=True):
        if want != got:
            sys.exit(f"Expected {want!r}, got {got!r}")


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    if env.get("LEAN_PATH"):
        if not all(Path(p).is_absolute() for p in env["LEAN_PATH"].split(os.pathsep)):
            sys.exit("Supply absolute library directories in LEAN_PATH.")
    else:
        paths = sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Supply the pinned, prebuilt libraries in LEAN_PATH.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))

    printed, requested = inventory()
    sources = (
        *FAMILY["SPELLING"]["COMPLETE"]["SOURCES"][3:],
        BASE / "rigidity/inverse/Inverse.lean",
        BASE / "four-synthesis/Synthesis.lean",
        BASE / "four-synthesis/Examples.lean",
        BASE / "four-guide/Link.lean",
        BASE / "checked-spelling/Spelling.lean",
        BASE / "byte-roundtrip/Roundtrip.lean",
        BASE / "four-file/File.lean",
        BASE / "order-file/Family.lean",
        BASE / "order-grid/Grid.lean",
        BASE / "finite-order/Finite.lean",
        BASE / "adaptive/Protocol.lean",
        HERE / "Boolean.lean",
    )
    module = "\n".join([
        "import Mathlib.Data.Set.Finite.Basic",
        "import Mathlib.Data.Int.ModEq",
        FAMILY["DISCOVER"].source(FAMILY["FILE"]["BYTE"]["CORE"]),
        *(path.read_text(encoding="utf-8") for path in sources),
        *(f"#print axioms {name}" for name in requested),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    check_output(run.stdout, printed, requested)


if __name__ == "__main__":
    main()
