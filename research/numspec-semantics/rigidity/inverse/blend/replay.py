"""Check the real blend and all inherited axiom reports in one Lean process."""

import os
from pathlib import Path
from runpy import run_path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
INVERSE = run_path(str(HERE.parent / "replay.py"))
DISCOVER = INVERSE["DISCOVER"]
JOINT = INVERSE["JOINT"]
LEAN = INVERSE["LEAN"]
RESULTS = (
    "G_eq_joint",
    "same_sign",
    "mixed",
    "agreement",
    "consistent",
    "center_change",
    "step_iff",
    "underCFL_iff",
    "paper_inputs",
    "paper_box",
    "paper_values",
    "paper_transition",
    "optimizer_values",
    "paper_gap",
    "frozen_control",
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

    fragments = [
        ("", JOINT["BASE"]["HERE"] / "Rigidity.lean", JOINT["BASE"]["RESULTS"]),
        ("Sharp.", JOINT["SHARP"]["HERE"] / "Sharp.lean", JOINT["SHARP"]["RESULTS"]),
        ("Joint.", JOINT["HERE"] / "Joint.lean", JOINT["RESULTS"]),
        ("Inverse.", INVERSE["HERE"] / "Inverse.lean", INVERSE["RESULTS"]),
        ("Blend.", HERE / "Blend.lean", RESULTS),
    ]
    parts = [DISCOVER["source"](DISCOVER["CORE"])]
    names = []
    for prefix, path, results in fragments:
        parts.append(path.read_text(encoding="utf-8"))
        names.extend(f"NumSpec.Rigidity.{prefix}{name}" for name in results)
    parts.extend(f"#print axioms {name}" for name in names)
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=LEAN, env=env,
        input="\n".join(parts), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    print(run.stdout, end="")
    if run.returncode:
        sys.exit(run.returncode)

    expected = {f"{ns}.{name}" for ns, group in INVERSE["CORE_REPORTS"].items()
                for name in group.split()}
    expected.update(names)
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
