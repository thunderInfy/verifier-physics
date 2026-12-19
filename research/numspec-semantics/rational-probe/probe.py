"""Kernel-check the local Rusanov verdict for one raw proposal."""

import os
from pathlib import Path
import runpy
import subprocess
import sys

BASE = Path(__file__).resolve().parent.parent
MAX_ARGUMENT = 65
REPORTS = (
    "NumSpec.sound", "NumSpec.Paper.accepted", "NumSpec.Paper.refuted",
    "NumSpec.Edge.probeProposal", "NumSpec.Edge.probeProposal_true_iff",
    "NumSpec.Edge.probeProposal_false_iff",
)
STANDARD = "depends on axioms: [propext, Classical.choice, Quot.sound]"


def fragment(name, *ranges):
    """Keep half-open declaration ranges, including any leading doc comment."""
    source = (BASE / f"rational-{name.lower()}" / f"{name}.lean").read_text(encoding="utf-8")
    start, end = "namespace NumSpec.Edge\n\n", "end NumSpec.Edge\n"
    if (not source.startswith(start) or not source.endswith(end)
            or source.count("namespace ") != 1 or source.count("\nend ") != 1):
        raise ValueError(f"unexpected namespace in {name}.lean")

    def boundary(decl):
        marker = f"\n{decl} "
        if source.count(marker) != 1:
            raise ValueError(f"unexpected declaration in {name}.lean")
        pos = source.index(marker) + 1
        offset = source.rindex("\n\n", 0, pos) + 2
        prefix = source[offset:pos]
        if prefix and not (prefix.startswith(("-- ", "/-- ")) and prefix.count("\n") == 1):
            raise ValueError(f"unexpected boundary in {name}.lean")
        return offset

    parts = [start]
    previous = len(start)
    for first, stop in ranges:
        left, right = boundary(first), boundary(stop)
        if not previous <= left < right:
            raise ValueError(f"unexpected declaration order in {name}.lean")
        parts.append(source[left:right])
        previous = right
    return "".join(parts) + end


def reports(names):
    return "".join(f"'{name}' {STANDARD}\n" for name in names).encode("ascii")


def proof_context():
    gap = runpy.run_path(str(BASE / "rational-gap/replay.py"))
    paths = [BASE / f"rational-{name.lower()}" / f"{name}.lean" for name in gap["FRAGMENTS"]]
    source = "\n".join([
        "import Mathlib.Topology.Instances.Real.Lemmas",
        "import Mathlib.Data.Rat.Encodable",
        (BASE / "Checker.lean").read_text(encoding="utf-8"),
        *(path.read_text(encoding="utf-8") for path in paths),
        fragment("Unpack", ("private def scanNat", "private def scanInt")),
        fragment("Proposal", ("def proposalBytes", "theorem halfProposal_unpacked")),
        fragment("Refutation", ("def refutationLimit", "def refutationBytes"),
                 ("theorem refutation_gap", "theorem refutationWitness_fields")),
        fragment("Probe", ("theorem refutationWitness_check_iff", "theorem probeLevels_captures"),
                 ("def probeProposal", "theorem probeProposal_none_iff")),
        # Checker.lean prints the first three reports.
        *(f"#print axioms {name}" for name in REPORTS[3:]),
        "open NumSpec NumSpec.Edge\n",
    ])
    if "#eval" in source or source.count("#print axioms ") != len(REPORTS):
        raise ValueError("unexpected Lean commands")
    return source, reports(REPORTS)


def theorem(raw, p, q, refuted):
    data = list(raw)
    c = f"({p:d}/{q:d})"
    flag, negation = ("true", "¬ ") if refuted else ("false", "")
    return f"""
theorem proposalVerdict :
    unpackProposal {data} = some {c} ∧
      {negation}(⟨Paper.localFlux, {c}⟩ : Claim).holds := by
  have h : probeProposal {data} = some ({c}, {flag}) := by decide +kernel
  exact (probeProposal_{flag}_iff _ _).mp h

#print axioms proposalVerdict
"""


def verify(source, expected, checker):
    result = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"],
        cwd=checker["LEAN"], env=checker["lean_env"](), input=source.encode("utf-8"),
        capture_output=True, timeout=180, check=True,
    )
    if result.stderr or result.stdout != expected:
        raise ValueError("unexpected Lean diagnostics or axiom reports")


def main(args):
    if len(args) != 1:
        print("usage  probe.py p/q", file=sys.stderr)
        return 2
    try:
        raw = os.fsencode(args[0])
        if len(raw) > MAX_ARGUMENT:
            raise ValueError("proposal exceeds 65 bytes")
        checker = runpy.run_path(str(BASE / "rational-check/check.py"))
        p, q = checker["parse_bound"](raw.decode("ascii"))
        refuted = 3 * p > q
        source, expected = proof_context()
        verify(source + theorem(raw, p, q, refuted),
               expected + reports(["proposalVerdict"]), checker)
    except (ValueError, OSError, subprocess.SubprocessError, SystemExit) as exc:
        print(f"probe error  {exc}", file=sys.stderr)
        return 2
    verdict = "refuted" if refuted else "holds"
    print(f"monotonicity={verdict} c={p}/{q}")
    return 1 if refuted else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
