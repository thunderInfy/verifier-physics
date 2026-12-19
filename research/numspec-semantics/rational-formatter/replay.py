"""Check the exporter source and exact recovery in the shared Lean module."""

from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
BUDGET = runpy.run_path(str(BASE / "rational-byte-budget/replay.py"))
UNPACK = runpy.run_path(str(BASE / "rational-unpack/replay.py"))
EXPORT = runpy.run_path(str(BASE / "rational-export/export.py"))
PURE = UNPACK["PURE"]
STANDARD = UNPACK["STANDARD"]
FORMATTERS = (
    ("exportRat", "depends on axioms: [propext]"),
    ("exportTriple", "depends on axioms: [propext]"),
    ("exportCenter", STANDARD),
)
PRIVATE = (
    ("NumSpec.Edge.intString_chars", STANDARD),
    ("NumSpec.Edge.exportRat_chars", STANDARD),
    ("NumSpec.Edge.string_toString", PURE),
    ("NumSpec.Edge.exportTriple_chars", STANDARD),
)
PUBLIC = (
    ("NumSpec.Edge.exportCodes", STANDARD),
    ("NumSpec.Edge.exportCodes_eq", STANDARD),
    ("NumSpec.Edge.exportCodes_ascii", STANDARD),
    ("NumSpec.Edge.unpackCertificate_exportCodes", STANDARD),
    ("NumSpec.Edge.checkCanonical_exportCodes", STANDARD),
)
REPORTS = BUDGET["CENTER"]["PRODUCER"]["reports"](
    FORMATTERS + PRIVATE + PUBLIC, {name for name, _ in FORMATTERS + PRIVATE}
)
CASES = (
    ("exportCodes (1/2) == halfFileBytes", "true"),
    ("let codes := exportCodes (1/2)\n"
     "      (unpackCertificate codes).map fun (n, w) =>\n"
     "        (n, w.u.2.1.num, w.u.2.1.den, w.v.2.1.num, w.v.2.1.den, "
     "checkCanonical (1/2) codes n w)", "some (12, -1, 2, -1, 3, true)"),
)


def replay() -> tuple[bytes, bytes]:
    module, expected = BUDGET["replay"]()
    formatter = EXPORT["LEAN_FORMAT"]
    if "#eval" in formatter:
        sys.exit("Unexpected evaluation in the exporter formatter.")
    stages = (
        ((BASE / "rational-unpack/Unpack.lean").read_text(encoding="utf-8"),
         UNPACK["REPORTS"], UNPACK["CASES"]),
        (formatter + "\n" + (HERE / "Formatter.lean").read_text(encoding="utf-8"),
         REPORTS, CASES),
    )
    for source, reports, cases in stages:
        additions = [source]
        additions.extend(f"#print axioms {name}" for name, _ in reports)
        additions.extend(f"#eval {expr}" for expr, _ in cases)
        module += ("\n" + "\n".join(additions)).encode("utf-8")
        expected += "".join(line + "\n" for _, line in reports + cases).encode("utf-8")

    lines = module.splitlines()
    reports = [line for line in lines if line.startswith(b"#print axioms ")]
    if not (module.count(formatter.encode("utf-8")) == 1
            and len(reports) == len(set(reports)) == 317
            and sum(line.startswith(b"example ") for line in lines) == 62
            and sum(line.startswith(b"#eval ") for line in lines) == 127):
        sys.exit("Unexpected formatter replay inventory.")
    return module, expected


def main():
    module, expected = replay()
    try:
        env = EXPORT["lean_env"]()
    except EXPORT["ExportError"] as exc:
        sys.exit(str(exc))
    run = subprocess.run(
        ["lean", "-j1", "-DwarningAsError=true", "--stdin"], cwd=EXPORT["LEAN"], env=env,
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
