"""Replay the probe and its inherited proofs in one pinned Lean process."""

import os
from pathlib import Path
from runpy import run_path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BLEND = run_path(str(HERE.parent / "replay.py"))
INVERSE = BLEND["INVERSE"]
JOINT = BLEND["JOINT"]
DISCOVER = BLEND["DISCOVER"]
LEAN = BLEND["LEAN"]
RESULTS = (
    "S_eq",
    "inverse",
    "separation_le",
    "separation_eq",
    "maximal",
    "radius_stability",
    "endpoint_jumps",
    "eval_flux",
    "identify",
    "recover_complete",
)


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    if env.get("LEAN_PATH"):
        if not all(Path(p).is_absolute() for p in env["LEAN_PATH"].split(os.pathsep)):
            sys.exit("Use absolute library directories in LEAN_PATH.")
    else:
        paths = sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Prebuild the pinned Lean dependencies or supply LEAN_PATH.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))

    parts = [DISCOVER["source"](DISCOVER["CORE"])]
    expected = {f"{ns}.{name}" for ns, group in INVERSE["CORE_REPORTS"].items()
                for name in group.split()}
    names = []
    for prefix, parent, filename in [
        ("", JOINT["BASE"], "Rigidity.lean"),
        ("Sharp.", JOINT["SHARP"], "Sharp.lean"),
        ("Joint.", JOINT, "Joint.lean"),
        ("Inverse.", INVERSE, "Inverse.lean"),
        ("Blend.", BLEND, "Blend.lean"),
    ]:
        parts.append((parent["HERE"] / filename).read_text(encoding="utf-8"))
        names.extend(f"NumSpec.Rigidity.{prefix}{name}" for name in parent["RESULTS"])
    expected.update(names)
    if len(expected) != 155:
        sys.exit("Expected 155 inherited theorem names.")
    parts.append((HERE / "Probe.lean").read_text(encoding="utf-8"))
    names.extend(f"NumSpec.Rigidity.Blend.Probe.{name}" for name in RESULTS)
    expected.update(names)
    parts.extend(f"#print axioms {name}" for name in names)
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input="\n".join(parts), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)
    for line in run.stdout.splitlines():
        match = DISCOVER["REPORT"].fullmatch(line)
        if not match or match[1] not in expected:
            sys.exit(f"Unexpected Lean output: {line}")
        expected.remove(match[1])
        if match[2] and not set(match[2].split(", ")) <= DISCOVER["AXIOMS"]:
            sys.exit(f"Unexpected axioms: {line}")
    if expected:
        sys.exit(f"Missing axiom reports: {sorted(expected)}")


if __name__ == "__main__":
    main()
