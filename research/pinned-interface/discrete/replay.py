"""Replay the periodic LF results with the repository's pinned, prebuilt packages."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LEAN = HERE.parents[2] / "lean"
REPORTS = {
    "lfThreshold", "lfStep_eq", "lfStep_scaled", "lfStep_one", "lfStep_two",
    "lfStep_sum", "lfConvexDecay", "lfFourGrowth",
    "lfDiscreteThreshold", "lfQuadraticThreshold", "lfComparison",
}


def replay():
    packages = Path(os.environ.get("PINNED_INTERFACE_PACKAGES", LEAN / ".lake/packages"))
    if not packages.is_absolute() or not packages.is_dir():
        sys.exit("Set PINNED_INTERFACE_PACKAGES to an absolute prebuilt packages directory.")
    libs = []
    for dep in json.loads((LEAN / "lake-manifest.json").read_text())["packages"]:
        repo = packages / dep["name"]
        head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True)
        if head.strip() != dep["rev"]:
            sys.exit(f"Expected {dep['name']} at {dep['rev']}, found {head.strip()}")
        libs.append(str(repo / ".lake/build/lib/lean"))

    files = [HERE.parent / "Interface.lean", HERE.parent / "LF.lean", HERE / "Discrete.lean"]
    source = "\n".join(path.read_text() for path in files)
    env = dict(os.environ, LEAN_PATH=os.pathsep.join(libs),
               ELAN_TOOLCHAIN=(LEAN / "lean-toolchain").read_text().strip())
    result = subprocess.run(["lean", "-j1", "-DwarningAsError=true", "--stdin"],
                            cwd=LEAN, env=env, text=True, input=source, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT)
    print(result.stdout, end="")
    if result.returncode:
        sys.exit(result.returncode)
    found = set()
    pattern = r"'PinnedInterface\.(\w+)' depends on axioms: \[([^\]]*)\]"
    for name, deps in re.findall(pattern, result.stdout):
        if not set(deps.split(", ")) <= {"propext", "Classical.choice", "Quot.sound"}:
            sys.exit(f"Unexpected axioms for {name}")
        found.add(name)
    if REPORTS - found:
        sys.exit(f"Missing axiom reports for {sorted(REPORTS - found)}")


if __name__ == "__main__":
    replay()
