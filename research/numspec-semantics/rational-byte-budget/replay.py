"""Extend the canonical file replay with the fit proofs and byte bounds."""

from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
CANONICAL = runpy.run_path(str(BASE / "rational-canonical/replay.py"))
FIT = runpy.run_path(str(BASE / "rational-fit/replay.py"))
CENTER = CANONICAL["CENTER"]
EXPORT = CANONICAL["EXPORT"]
FIXTURE = CANONICAL["FIXTURE"]
STANDARD = CENTER["STANDARD"]
REPORTS = CENTER["PRODUCER"]["reports"]((
    ("NumSpec.Edge.certificateBytes_ascii", "depends on axioms: [propext, Quot.sound]"),
    ("NumSpec.Edge.tripleChars_length", STANDARD),
    ("NumSpec.Edge.certificateBytes_length", STANDARD),
    ("NumSpec.Edge.localDirectCenter_byte_budget", STANDARD),
    ("NumSpec.Edge.localDirectCenter_canonical_iff", STANDARD),
), {"NumSpec.Edge.tripleChars_length"})
CASES = (
    (
        "(halfFileBytes.length, halfFileBytes.all (· < 128), "
        "checkCanonical (1/2) halfFileBytes 12 halfWitness)",
        "(53, true, true)",
    ),
    (
        "let c : ℚ := 34782608695652173913043478260871 / 99999999999999999999999999999999\n"
        "      (localDirectCenter c).map fun (n, _, w) =>\n"
        "        let bytes := certificateBytes n w\n"
        "        (n, bytes.length, bytes.all (· < 128), checkCanonical c bytes n w)",
        "some (62, 117, true, true)",
    ),
)


def replay():
    module, expected = CANONICAL["replay"](FIXTURE.read_bytes())
    shared = CENTER["sources"]()
    paths = FIT["sources"]()
    extra = paths[len(shared):]
    if paths[:len(shared)] != shared or extra != (
        BASE / "rational-width/Width.lean",
        BASE / "rational-cap/Cap.lean",
        BASE / "rational-fit/Fit.lean",
    ):
        sys.exit("Unexpected shared or additional sources.")

    common = CENTER["checks"]()
    fit = FIT["checks"]()
    if fit[:len(common)] != common:
        sys.exit("Inconsistent shared center checks.")
    stages = fit[len(common):] + ((REPORTS, CASES),)
    checks = common + ((CANONICAL["REPORTS"], ()),) + stages
    names = [name for reports, _ in checks for name, _ in reports]
    expressions = [" ".join(expr.split()) for _, cases in checks for expr, _ in cases]
    if not (len(names) == len(set(names)) == 290
            and len(expressions) == len(set(expressions)) == 117):
        sys.exit("Unexpected or duplicate replay check.")

    suffix = [path.read_text(encoding="utf-8") for path in extra + (HERE / "ByteBudget.lean",)]
    results = []
    for reports, cases in stages:
        suffix.extend(f"#print axioms {name}" for name, _ in reports)
        suffix.extend(f"#eval {expr}" for expr, _ in cases)
        results.extend(result for _, result in reports + cases)
    module += ("\n" + "\n".join(suffix)).encode("utf-8")
    if sum(line.startswith(b"example ") for line in module.splitlines()) != 62:
        sys.exit("Unexpected kernel example inventory.")
    return module, expected + "".join(line + "\n" for line in results).encode("utf-8")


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
