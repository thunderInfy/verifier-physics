"""Replay the unchanged inverse CFL target against the existing Burgers proofs."""

import hashlib
import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
JOINT = runpy.run_path(str(HERE.parent / "rigidity/joint/replay.py"))
RIGIDITY = JOINT["RIGIDITY"]
BASE = JOINT["BASE"]
LEAN = JOINT["LEAN"]
HASHES = {
    "claim.tex": "4f8f8a7430fabf3140c9d333148a0c7fc340c4819a12f5c5cefa11ae03927648",
    "Target.lean": "708a16340a2d63b949f87fac0e828b313bd234b97d535bf582c5702420714ef5",
}
RESULTS = (
    "isConsistent_iff",
    "update_eq",
    "inBox_iff",
    "supportsCFL_iff",
    "fitsObservations_iff",
    "attainable_iff",
    "jointBounds_iff",
    "feasibilityEquivalence",
    "attainedOptimalValue",
    "flux_piecewiseQuadratic",
    "simultaneousAttainment",
    "inverseCFL",
)


def main():
    inputs = {}
    for name, expected in HASHES.items():
        data = (HERE / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != expected:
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
    names.extend(f"IndependentInverse.{name}" for name in RESULTS)
    # Checker prints its own three reports. Keep both import blocks before all declarations.
    expected = {"NumSpec.sound", "NumSpec.Paper.accepted", "NumSpec.Paper.refuted", *names}
    if len(expected) != 47 + len(RESULTS):
        sys.exit("Unexpected theorem inventory.")
    checker = (HERE.parent / "Checker.lean").read_text(encoding="utf-8")
    imports, body = checker.split("\n\n", 1)
    module = "\n".join([
        imports,
        inputs["Target.lean"],
        body,
        (RIGIDITY / "Rigidity.lean").read_text(encoding="utf-8"),
        (RIGIDITY / "sharp/Sharp.lean").read_text(encoding="utf-8"),
        (RIGIDITY / "joint/Joint.lean").read_text(encoding="utf-8"),
        (HERE / "Bridge.lean").read_text(encoding="utf-8"),
        *(f"#print axioms {name}" for name in names),
    ])
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    for line in run.stdout.splitlines():
        match = BASE["REPORT"].fullmatch(line)
        if not match or match[1] not in expected:
            sys.exit(f"Unexpected Lean output: {line}")
        expected.remove(match[1])
        if match[2] and not set(match[2].split(", ")) <= BASE["ALLOWED"]:
            sys.exit(f"Unexpected axioms: {line}")
    if expected:
        sys.exit(f"Missing axiom reports: {sorted(expected)}")
    print(f"Verified both inputs and {47 + len(RESULTS)} axiom reports.")


if __name__ == "__main__":
    main()
