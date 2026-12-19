"""Check the byte budget, decoder and compact replay in one offline Lean transcript."""

from pathlib import Path
import re
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BUDGET = runpy.run_path(str(HERE.parent / "rational-byte-budget/replay.py"))
UNPACK = runpy.run_path(str(HERE.parent / "rational-unpack/replay.py"))
CENTER = BUDGET["CENTER"]
EXPORT = BUDGET["EXPORT"]
STANDARD = CENTER["STANDARD"]
REPORTS = CENTER["PRODUCER"]["reports"]((
    ("NumSpec.Edge.CompactStates", "depends on axioms: [propext]"),
    ("NumSpec.Edge.replayCompact", STANDARD),
    ("NumSpec.Edge.replayCompact_iff", STANDARD),
    ("NumSpec.Edge.replayCompact_sound", STANDARD),
    ("NumSpec.Edge.replayCompact_exists_iff", STANDARD),
    ("NumSpec.Edge.halfFile_replayCompact", STANDARD),
    ("NumSpec.Edge.halfFile_compact_refutation", STANDARD),
))
CASES = (
    ("replayCompact (1/2) halfFileBytes", "some (12, true, 31)"),
    ("replayCompact (1/2) halfFileBytes.dropLast", "none"),
    ("replayCompact (1/2) ((halfFileBytes.set 5 '2'.toNat).set 7 '2'.toNat)", "none"),
    ("replayCompact (1/2) (halfFileBytes.set 5 '0'.toNat)", "some (12, false, 1)"),
    ("replayCompact (1/3) halfFileBytes", "some (12, false, 1)"),
    ("replayCompact (1/2) (List.replicate 4097 48)", "none"),
    ("replayCompact (1/2) (certificateBytes 0 halfWitness)", "none"),
    ("replayCompact (1/2) (certificateBytes 65 halfWitness)", "none"),
    ("replayCompact (1/2) (certificateBytes (10^1000) halfWitness)", "none"),
    ("replayCompact 0 halfFileBytes", "none"),
    ("replayCompact (10^32) halfFileBytes", "none"),
    ("replayCompact (1/10^32) halfFileBytes", "none"),
    ("replayCompact (1/2) (certificateBytes 12 { halfWitness with u := (-10^32,0,0) })", "none"),
    ("replayCompact (1/2) (certificateBytes 12 { halfWitness with v := (0,0,1/10^32) })", "none"),
    ("replayCompact (1/2) (certificateBytes 12 { halfWitness with lam := -10^33 })", "none"),
    ("replayCompact (1/2) (certificateBytes 12 { halfWitness with lam := 1/10^33 })", "none"),
    ("replayCompact (1/2) (certificateBytes 64 ⟨-10^32, (0,1/10^31,0), (0,0,-10^31)⟩)",
     "some (64, false, 1)"),
    ("(localDirectCenter (15/43)).bind fun (n, _, w) =>\n"
     "      replayCompact (15/43) (certificateBytes n w)", "some (62, true, 1191)"),
)


def replay():
    module, expected = BUDGET["replay"]()
    for source, reports, cases in (
        (UNPACK["HERE"] / "Unpack.lean", UNPACK["REPORTS"], UNPACK["CASES"]),
        (HERE / "Compact.lean", REPORTS, CASES),
    ):
        suffix = [source.read_text(encoding="utf-8")]
        suffix.extend(f"#print axioms {name}" for name, _ in reports)
        suffix.extend(f"#eval {expr}" for expr, _ in cases)
        module += ("\n" + "\n".join(suffix)).encode("utf-8")
        expected += "".join(line + "\n" for _, line in reports + cases).encode("utf-8")

    if sum(line.startswith(b"example ") for line in module.splitlines()) != 62:
        sys.exit("Unexpected kernel example inventory.")
    # Include indented continuation lines when comparing multiline evaluations.
    for prefix, count in ((b"#print axioms ", 312), (b"#eval ", 143)):
        commands = re.findall(rb"^" + prefix + rb".*(?:\n[ \t]+.*)*", module, re.MULTILINE)
        if len(commands) != count or len({b" ".join(cmd.split()) for cmd in commands}) != count:
            sys.exit("Unexpected or duplicate replay check.")
    return module, expected


def main():
    module, expected = replay()
    try:
        env = EXPORT["lean_env"]()
    except EXPORT["ExportError"] as exc:
        sys.exit(str(exc))
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=CENTER["LEAN"], env=env,
        input=module, capture_output=True, timeout=EXPORT["TIMEOUT"],
    )
    sys.stdout.buffer.write(run.stdout)
    sys.stderr.buffer.write(run.stderr)
    if run.returncode:
        sys.exit(run.returncode)
    if run.stderr or run.stdout != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
