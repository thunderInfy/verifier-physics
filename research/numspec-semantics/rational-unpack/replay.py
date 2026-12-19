"""Extend canonical replay with exact decoding proofs and spelling controls."""

from pathlib import Path
import runpy
import sys

HERE = Path(__file__).resolve().parent
CANONICAL = runpy.run_path(str(HERE.parent / "rational-canonical/replay.py"))
EXPORT = CANONICAL["EXPORT"]
FIXTURE = CANONICAL["FIXTURE"]
PURE = CANONICAL["PURE"]
STANDARD = CANONICAL["STANDARD"]
PRIVATE = (
    ("scanNat", PURE),
    ("scanNat_digits", STANDARD),
    ("scanInt", PURE),
    ("scanInt_digits", STANDARD),
    ("scanRat", STANDARD),
    ("scanRat_chars", STANDARD),
    ("scanTriple", STANDARD),
    ("scanTriple_chars", STANDARD),
    ("scanFields", STANDARD),
    ("scanFields_certificateBytes", STANDARD),
)
PUBLIC = (
    ("unpackCertificate", STANDARD),
    ("unpackCertificate_certificateBytes", STANDARD),
    ("unpackCertificate_iff", STANDARD),
    ("certificateBytes_injective", STANDARD),
    ("halfFile_unpacked", STANDARD),
)
REPORTS = CANONICAL["CENTER"]["PRODUCER"]["reports"](
    ((f"NumSpec.Edge.{name}", result) for name, result in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name, _ in PRIVATE},
)

# Positions 5 and 7 are the numerator and denominator of the fixture's lambda.
CASES = (
    ("(unpackCertificate halfFileBytes).map fun (n, w) => (n, w.lam.num, check Paper.spec w)",
     "some (12, 1, true)"),
    ("(unpackCertificate (halfFileBytes.set 3 ']'.toNat)).isNone", "true"),
    ("(unpackCertificate halfFileBytes.dropLast).isNone", "true"),
    ("(unpackCertificate ((halfFileBytes.set 5 '2'.toNat).set 7 '2'.toNat)).isNone", "true"),
    ("(unpackCertificate ((halfFileBytes.set 5 '0'.toNat).set 7 '2'.toNat)).isNone", "true"),
    ("(unpackCertificate (halfFileBytes.take 5 ++ ['-', '0'].map Char.toNat ++ "
     "halfFileBytes.drop 6)).isNone", "true"),
    ("(unpackCertificate (halfFileBytes.set 5 '0'.toNat)).map fun (n, w) => "
     "(n, w.lam.num, check Paper.spec w)", "some (12, 0, false)"),
    ("(unpackCertificate (certificateBytes (10^30+1) ⟨-7/11, (0,1,2), (3,4,5)⟩)).map "
     "fun (n, w) => (n, w.lam.num, w.lam.den)", "some (1000000000000000000000000000001, -7, 11)"),
)


def main():
    module, expected = CANONICAL["replay"](FIXTURE.read_bytes())
    additions = [(HERE / "Unpack.lean").read_text(encoding="utf-8")]
    additions.extend(f"#print axioms {name}" for name, _ in REPORTS)
    additions.extend(f"#eval {expr}" for expr, _ in CASES)
    expected += "".join(line + "\n" for _, line in REPORTS + CASES).encode("utf-8")
    try:
        output = EXPORT["run_lean"]("\n".join([module.decode("utf-8"), *additions]))
    except EXPORT["ExportError"] as exc:
        sys.exit(str(exc))
    sys.stdout.buffer.write(output)
    if output != expected:
        sys.exit("Unexpected output from Lean.")


if __name__ == "__main__":
    main()
