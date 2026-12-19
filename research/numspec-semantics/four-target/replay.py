"""Replay the raw four-observation statement with the normalized proofs."""

import hashlib
import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
FOUR = runpy.run_path(str(HERE.parent / "four-data/replay.py"))
FOURTH = FOUR["FOURTH"]
JOINT = FOUR["JOINT"]
BASE = FOUR["BASE"]
LEAN = FOUR["LEAN"]
HASHES = {
    "claim.tex": "a48a7d7908d767fdf65ae79fd5a47e1890ebf908d864ee11f8d7baa238530a35",
    "Target.lean": "290dcce4815900989b3efb6124fdb5a58f413a69161504ef34c77ab41268a6b5",
}
RESULTS = (
    "consistent_iff",
    "update_eq",
    "inBox_iff",
    "monotoneUpdates_iff",
    "scaledObservations_iff",
    "observations_iff",
    "attains_iff",
    "attainable_iff",
    "dataConditions_iff",
    "maximum_eq",
    "maximum_pos",
    "upper_eq",
    "positive_iff",
    "inadmissible",
    "attainable_interval",
    "simultaneous",
    "fourObservationClaim",
)


def main():
    inputs = {}
    for name, digest in HASHES.items():
        data = (HERE / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            sys.exit(f"Hash mismatch for {name}")
        inputs[name] = data.decode("utf-8")

    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    if not env.get("LEAN_PATH"):
        paths = sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Prebuild the pinned Lean dependencies or supply LEAN_PATH.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))
    if not all(Path(p).is_absolute() for p in env["LEAN_PATH"].split(os.pathsep)):
        sys.exit("Every LEAN_PATH entry must be absolute.")

    names = [f"NumSpec.Rigidity.{name}" for name in BASE["RESULTS"]]
    names.extend(f"NumSpec.Rigidity.Sharp.{name}" for name in JOINT["SHARP"]["RESULTS"])
    names.extend(f"NumSpec.Rigidity.Joint.{name}" for name in JOINT["RESULTS"])
    for group in ("RESULTS", "INTERVAL_RESULTS", "SLACK_RESULTS"):
        names.extend(f"NumSpec.Rigidity.Fourth.{name}" for name in FOURTH[group])
    names.extend(f"NumSpec.Rigidity.Four.{name}" for name in FOUR["RESULTS"])
    names.extend(f"IndependentFour.{name}" for name in RESULTS)
    # Checker prints the first three reports itself.
    expected = ["NumSpec.sound", "NumSpec.Paper.accepted", "NumSpec.Paper.refuted", *names]
    if len(expected) != 83 + len(RESULTS) or len(set(expected)) != len(expected):
        sys.exit("Unexpected theorem inventory.")

    checker = (HERE.parent / "Checker.lean").read_text(encoding="utf-8")
    imports, body = checker.split("\n\n", 1)
    fragments = [
        FOUR["RIGIDITY"] / "Rigidity.lean",
        FOUR["RIGIDITY"] / "sharp/Sharp.lean",
        FOUR["RIGIDITY"] / "joint/Joint.lean",
        FOUR["PARENT"] / "Fourth.lean",
        FOUR["PARENT"] / "Interval.lean",
        FOUR["PARENT"] / "Slack.lean",
        FOUR["HERE"] / "Four.lean",
        HERE / "Bridge.lean",
    ]
    module = "\n".join([
        imports,
        inputs["Target.lean"],
        body,
        *(path.read_text(encoding="utf-8") for path in fragments),
        *(f"#print axioms {name}" for name in names),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    lines = run.stdout.splitlines()
    if len(lines) != len(expected):
        sys.exit(f"Expected {len(expected)} axiom reports, got {len(lines)} lines.")
    for name, line in zip(expected, lines):
        match = BASE["REPORT"].fullmatch(line)
        if not match or match[1] != name:
            sys.exit(f"Expected axiom report for {name}, got {line}")
        if match[2] is not None and not set(match[2].split(", ")) <= BASE["ALLOWED"]:
            sys.exit(f"Unexpected axioms: {line}")
    print(f"Verified both inputs and {len(expected)} axiom reports.")


if __name__ == "__main__":
    main()
