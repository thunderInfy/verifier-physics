"""Extend certificate decoding replay with the independent proposal argument."""

from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
UNPACK = runpy.run_path(str(HERE.parent / "rational-unpack/replay.py"))
CANONICAL = UNPACK["CANONICAL"]
EXPORT = UNPACK["EXPORT"]
STANDARD = UNPACK["STANDARD"]
REPORTS = CANONICAL["CENTER"]["PRODUCER"]["reports"]((
    ("NumSpec.Edge.proposalBytes", UNPACK["PURE"]),
    ("NumSpec.Edge.proposalBytes_length", STANDARD),
    ("NumSpec.Edge.proposalBytes_ascii", "depends on axioms: [propext, Quot.sound]"),
    ("NumSpec.Edge.scanProposal", STANDARD),
    ("NumSpec.Edge.scanProposal_proposalBytes", STANDARD),
    ("NumSpec.Edge.unpackProposal", STANDARD),
    ("NumSpec.Edge.unpackProposal_proposalBytes", STANDARD),
    ("NumSpec.Edge.unpackProposal_iff", STANDARD),
    ("NumSpec.Edge.halfProposal_unpacked", STANDARD),
), {"NumSpec.Edge.scanProposal", "NumSpec.Edge.scanProposal_proposalBytes"})


def accepted(spelling, comparison):
    data = list(spelling.encode("ascii"))
    return (
        f"(unpackProposal {data}).map fun c => decide (c = {spelling} ∧ {comparison})",
        "some true",
    )


CASES = (
    accepted("1/1", "c = 1"),
    accepted("1/2", "8/23 < c"),
    accepted("8/23", "c = 8/23"),
    accepted("34782608695652173913043478260863/99999999999999999999999999999981", "8/23 < c"),
    accepted("34782608695652173913043478260865/99999999999999999999999999999987", "c < 8/23"),
    *((f"(unpackProposal {list(data)}).isNone", "true") for data in (
        b"0/1", b"1/0", b"2/4", b"01/2", b"1/02", b"+1/2", b"-1/2", b"1/-2",
        b"1:2", b"1/2\n", b" 1/2", b"1/2 ", b"1/2/3", b"1", b"", b"1\xff2",
        b"1" + b"0" * 32 + b"/1", b"1/1" + b"0" * 32, b"1/" + b"9" * 64,
    )),
    ("(unpackProposal [49, 1114112, 50]).isNone", "true"),
)


def main():
    module, expected = CANONICAL["replay"](UNPACK["FIXTURE"].read_bytes())
    parts = [module.decode("utf-8")]
    for path, reports, cases in (
        (UNPACK["HERE"] / "Unpack.lean", UNPACK["REPORTS"], UNPACK["CASES"]),
        (HERE / "Proposal.lean", REPORTS, CASES),
    ):
        parts.append(path.read_text(encoding="utf-8"))
        parts.extend(f"#print axioms {name}" for name, _ in reports)
        parts.extend(f"#eval {expr}" for expr, _ in cases)
        expected += "".join(line + "\n" for _, line in reports + cases).encode("utf-8")
    try:
        output = EXPORT["run_lean"]("\n".join(parts))
    except EXPORT["ExportError"] as exc:
        sys.exit(str(exc))
    sys.stdout.buffer.write(output)
    if output != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
