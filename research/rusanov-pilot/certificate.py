"""Replay the frozen Rusanov goals with the paper pipeline and supplied witness."""

import os
import subprocess
import sys
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "numspec-semantics/pipeline"))
import check as pipeline  # noqa: E402

PAPER = "abdf710d493657843aeadc17f3ed9444ed29369ab8841bc7516fb0069ff19ccd"
TARGET = "80420e329504c5fef901461154433707f0f5ea4a362bf1651c41e3d495c57a66"
GOALS = "f39f2e53585232418204c44e2295a40fb6fb2b589e1b2c1be40b5c314da4427a"
FRAGMENT = "f352a202546259e6976a7851f72c52e7125a321da76993b908cf43a55fb30958"
RESULT = "certified radius=1/3 z=(1, (-1, 1)) l=(0, (-1, 0)) r=(0, (0, 0)) proposal=1/2 refuted"
REPORTS = {"RusanovPilot.Certificate." + name for name in ("sharp", "positive", "pair")}


def verify(data, digest, name):
    if sha256(data).hexdigest() != digest:
        sys.exit(f"SHA256 mismatch for {name}")


def source():
    raw = pipeline.PAPER.read_bytes()
    target = (HERE.parent / "next-paper/independent-target/full/target.lean").read_bytes()
    goals = (HERE / "Goals.lean").read_bytes()
    verify(raw, PAPER, "local.json")
    verify(target, TARGET, "target.lean")
    verify(goals, GOALS, "Goals.lean")
    prefix = b"import Mathlib.Data.Real.Basic\n\nnoncomputable section\n\n" + target + b"\nend\n\n"
    if not goals.startswith(prefix):
        sys.exit("Unexpected Goals.lean prelude, target or section end.")
    fragment = goals[len(prefix):]
    verify(fragment, FRAGMENT, "pilot fragment")

    base = pipeline.source(raw, True)
    if base.count(target.decode("utf-8")) != 1:
        sys.exit("Expected exactly one frozen target in the pipeline.")
    proof = (HERE / "Certificate.lean").read_text(encoding="utf-8")
    return "\n".join((base, fragment.decode("utf-8"), proof))


def inherited_reports(module):
    # The pipeline uses named namespaces and relative #print names. Check
    # identities as well as the count enforced by pipeline.checked_output.
    namespaces = []
    names = set()
    base, _, _ = module.partition("namespace RusanovPilot")
    for line in base.splitlines():
        if line.startswith("namespace "):
            namespaces.append(line.removeprefix("namespace "))
        elif namespaces and line == "end " + namespaces[-1]:
            namespaces.pop()
        elif line.startswith("#print axioms "):
            names.add(".".join([*namespaces, line.removeprefix("#print axioms ")]))
    return names


def checked_output(module, output):
    result = pipeline.checked_output(module, output, True)
    if result != RESULT:
        sys.exit("Unexpected paper result.")
    reports = {}
    for line in output.splitlines():
        match = pipeline.replay.REPORT.fullmatch(line)
        if match:
            reports[match[1]] = line
    if reports.keys() != inherited_reports(module) | REPORTS:
        sys.exit("Missing or unexpected Lean axiom reports.")
    return "\n".join([result] + [reports[name] for name in sorted(REPORTS)])


def main():
    module = source()
    lean = pipeline.replay.LEAN
    env = os.environ.copy()
    env["ELAN_TOOLCHAIN"] = (lean / "lean-toolchain").read_text().strip()
    if not env.get("LEAN_PATH"):
        paths = sorted((lean / ".lake/packages").glob("*/.lake/build/lib/lean"))
        if not paths:
            sys.exit("Prebuild the pinned Lean dependencies or supply LEAN_PATH.")
        env["LEAN_PATH"] = os.pathsep.join(map(str, paths))
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=lean, env=env,
        input=module, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8",
    )
    if run.returncode:
        print(run.stdout, file=sys.stderr, end="")
        sys.exit(run.returncode)
    print(checked_output(module, run.stdout))


if __name__ == "__main__":
    main()
