"""Check one file with Lean, or replay the paper and controls with no argument."""

import argparse
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "discover"))
import replay  # noqa: E402

PAPER = replay.LEAN.parent / "papers/sclit-2027/local.json"
CORE = replay.CORE + ("text/Grammar", "text/Parser", "file/File", "decode/Decode",
                      "pipeline/Pipeline")
GENERIC = (
    "certified_iff", "success_iff", "malformed_iff", "unsupported_iff", "inconsistent_iff",
    "sound", "delete", "delete_layout", "Input.checked",
)
REGRESSION = (
    "submitted", "stripped", "compilation", "paper", "target_i", "target_ii",
    "asymmetric", "endpoint", "controls",
)


def source(raw: bytes, regression: bool):
    if type(raw) is not bytes:
        raise TypeError("expected a binary snapshot")
    codes = ", ".join(map(str, raw))
    parts = [
        "import Lean.Elab.Deriving.ToExpr", replay.source(CORE),
        "namespace NumSpec.Pipeline.Input", f"def bytes : List ℕ := [{codes}]",
        "end NumSpec.Pipeline.Input", (HERE / "Display.lean").read_text(encoding="utf-8"),
    ]
    if regression:
        target = HERE.parents[1] / "next-paper/independent-target/full/target.lean"
        parts.extend([
            "noncomputable section", target.read_text(encoding="utf-8"),
            (HERE.parent / "Bridge.lean").read_text(encoding="utf-8"), "end",
            (HERE / "Regression.lean").read_text(encoding="utf-8"),
        ])
    return "\n".join(parts)


def checked_output(module, output, regression):
    required = {"NumSpec.Pipeline." + name for name in GENERIC}
    if regression:
        required.update("NumSpec.Pipeline.Input." + name for name in REGRESSION)
    reports = set()
    results = []
    for line in output.splitlines():
        match = replay.REPORT.fullmatch(line)
        if match:
            name, used = match.groups()
            if used and not set(used.split(", ")) <= replay.AXIOMS:
                sys.exit(f"Unexpected axioms for {name}: {used}")
            if name in reports:
                sys.exit(f"Duplicate axiom report for {name}")
            reports.add(name)
        elif line.startswith("certified ") or line in {"malformed", "unsupported", "inconsistent"}:
            results.append(line)
        else:
            sys.exit("Unexpected output from Lean.")
    if len(reports) != module.count("#print axioms ") or not required <= reports:
        sys.exit("Missing Lean axiom reports.")
    if len(results) != 1:
        sys.exit("Expected one Lean result.")
    return results[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", type=Path, help="check just this file")
    args = parser.parse_args()
    regression = args.file is None
    module = source((args.file or PAPER).read_bytes(), regression)
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (replay.LEAN / "lean-toolchain").read_text().strip()
    if not env.get("LEAN_PATH"):
        paths = sorted((replay.LEAN / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Prebuild the pinned Lean dependencies or supply LEAN_PATH.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=replay.LEAN, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    if run.returncode:
        for line in run.stdout.splitlines():
            if not replay.REPORT.fullmatch(line) and not line.startswith(
                ("certified ", "malformed", "unsupported", "inconsistent")
            ):
                print(line, file=sys.stderr)
        sys.exit(run.returncode)
    print(checked_output(module, run.stdout, regression))
    if regression:
        print("Paper, proposal deletion, independent targets and controls passed.")


if __name__ == "__main__":
    main()
