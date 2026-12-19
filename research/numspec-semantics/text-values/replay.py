"""Check the four observation theorems and all inherited axiom reports."""

import os
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LEAN = HERE.parents[2] / "lean"
SOURCES = (
    HERE.parent / "Checker.lean",
    HERE.parent / "text/Grammar.lean",
    HERE.parent / "text/Parser.lean",
    HERE / "Values.lean",
)
INHERITED = {
    "NumSpec.sound",
    "NumSpec.Paper.accepted",
    "NumSpec.Paper.refuted",
    "NumSpec.Text.Tree.correct",
    "NumSpec.Text.parse_spell",
    "NumSpec.Text.sound",
}
RESULTS = (
    "meaning_allowed",
    "translated_allowed",
    "not_allowed_seventeen_elevenths",
    "translated_fourth_ne",
    "flux_example",
    "scale_exists",
    "four_iff",
)
ALLOWED = {"propext", "Classical.choice", "Quot.sound"}
REPORT = re.compile(r"'([^']+)' (?:depends on axioms: \[([^\]]+)\]|does not depend on any axioms)")


def main():
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (LEAN / "lean-toolchain").read_text().strip()
    if env.get("LEAN_PATH"):
        if not all(Path(p).is_absolute() for p in env["LEAN_PATH"].split(os.pathsep)):
            sys.exit("Supply only absolute library directories in LEAN_PATH.")
    else:
        paths = sorted((LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Prebuild the pinned Lean dependencies or supply LEAN_PATH.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))

    names = [f"NumSpec.Text.Values.{name}" for name in RESULTS]
    expected = INHERITED.union(names)
    if len(expected) != 13:
        sys.exit("Unexpected theorem inventory.")
    module = "\n".join([
        "import Mathlib.Data.Int.ModEq",
        *(path.read_text(encoding="utf-8") for path in SOURCES),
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
        match = REPORT.fullmatch(line)
        if not match or match[1] not in expected:
            sys.exit(f"Unexpected Lean output: {line}")
        expected.remove(match[1])
        if match[2] and not set(match[2].split(", ")) <= ALLOWED:
            sys.exit(f"Unexpected axioms: {line}")
    if expected:
        sys.exit(f"Missing axiom reports: {sorted(expected)}")


if __name__ == "__main__":
    main()
