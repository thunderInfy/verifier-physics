"""Check the two byte layouts in the full Pipeline core, offline."""

import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "pipeline"))
from check import CORE, replay  # noqa: E402

# The core already requests these reports, in source order.
INHERITED = """
sound Paper.accepted Paper.refuted
Rays.sound
Sectors.sound Sectors.Local.accepted Sectors.Local.acceptedRev Sectors.Local.bounds
Sectors.glue Sectors.lower_sound Sectors.monotone_zero Sectors.sharp Sectors.step_iff
Center.sound Center.glue Center.lower_sound Center.step_iff Center.sharp
Transfer.selectMax_subst Transfer.linear_subst Transfer.quadratic_subst
Transfer.endpointDelta_eq Transfer.sideQuad_subst Transfer.endpoint_gap Transfer.endpoint_transfer
Join.positive_ternary Join.positive_delta Join.positive_check Join.positive_certify Join.positive_sharp
Join.zero_ternary Join.stationary Join.zero_delta Join.zero_check Join.zero_certify Join.zero_sharp
Pick.best_valid Pick.best_slope Pick.coefficient_bounds Pick.check Pick.select_vertex
Pick.select_valid Pick.select_slope Pick.dominates Pick.lower Pick.diagonal Pick.one_le_M Pick.positive
Classify.lower_of_nonpos Classify.monotone_of_nonpos Classify.spec Classify.spec_of_eq
Classify.unsupported_iff Classify.negative_iff Classify.positive_iff Classify.unlimited_iff
Classify.positive_or_negative
Language.Resolved.diagonal Language.Resolved.consistency_iff Language.signedSquare_samples
Language.AtomLine.comparable Language.Atom.lines Language.Linear.lines
Language.Quadratic.forms Language.Quadratic.resolved
Discover.spec Discover.spec_of_eq Discover.unsupported_iff Discover.unlimited
Discover.finite_of_eq Discover.resolved_of_finite Discover.step_iff Discover.counterexample
Discover.radius_unique Discover.samples_iff Discover.of_samples Discover.of_consistent
Discover.of_quadratic Discover.burgers_unsupported_iff Discover.accepted_iff
Discover.accepts_iff Discover.burgers_invalid_iff Discover.burgers_spec
Text.Tree.correct Text.parse_spell Text.sound File.sound
Decode.layout_true Decode.disjoint Decode.extract_layout Decode.decode_iff
Decode.delete_layout Decode.decode_delete
Pipeline.certified_iff Pipeline.success_iff Pipeline.malformed_iff Pipeline.unsupported_iff
Pipeline.inconsistent_iff Pipeline.sound Pipeline.delete Pipeline.delete_layout
""".split()
RESULTS = [
    "Text.parse_complete", "Text.parse_iff", "Text.spell_injective", "Text.translate_spell",
    "Decode.spell_safe", "Decode.decode_spell", "Decode.decode_spell_iff",
]


def check_reports(output):
    expected = INHERITED + RESULTS
    lines = output.splitlines()
    if len(expected) != 108 or len(set(expected)) != len(expected):
        sys.exit("Unexpected theorem inventory.")
    if len(lines) != len(expected):
        sys.exit(f"Expected {len(expected)} axiom reports, got {len(lines)} lines.")
    for name, line in zip(expected, lines):
        match = replay.REPORT.fullmatch(line)
        if not match or match[1] != f"NumSpec.{name}":
            sys.exit(f"Expected axiom report for NumSpec.{name}, got {line}")
        if match[2] and not set(match[2].split(", ")) <= replay.AXIOMS:
            sys.exit(f"Unexpected axioms: {line}")


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (replay.LEAN / "lean-toolchain").read_text().strip()
    if env.get("LEAN_PATH"):
        if not all(Path(p).is_absolute() for p in env["LEAN_PATH"].split(os.pathsep)):
            sys.exit("Supply only absolute library directories in LEAN_PATH.")
    else:
        paths = sorted((replay.LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Supply LEAN_PATH with the pinned Lean dependencies.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))

    module = "\n".join([
        replay.source(CORE + ("text-complete/Complete", "byte-roundtrip/Roundtrip")),
        *(f"#print axioms NumSpec.{name}" for name in RESULTS),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=replay.LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    check_reports(run.stdout)


if __name__ == "__main__":
    main()
