"""Check one literal file against every decoded local Rusanov proposal."""

from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
HEIGHT = runpy.run_path(str(HERE.parent / "rational-probe-height/replay.py"))
FILES = HEIGHT["FILES"]
PRODUCER = HEIGHT["DISTINGUISH"]["PRODUCER"]
NO_AXIOMS = "does not depend on any axioms"
REPORTS = PRODUCER["reports"](
    (f"NumSpec.Edge.{name}", NO_AXIOMS if name in ("fixedFileBytes", "fixedFile_length")
     else PRODUCER["STANDARD"])
    for name in (
        "fixedFileBytes",
        "fixedWitness",
        "fixedWitness_levels",
        "fixedWitness_ratio",
        "fixedWitness_drop",
        "fixedWitness_check",
        "fixedWitness_check_iff",
        "fixedWitness_fields",
        "fixedFile_bytes",
        "fixedFile_length",
        "replayPair_fixedFile",
        "diagnosePair_fixedFile",
    )
)


def fixture():
    data = (HERE / "fixed.json").read_bytes()
    if len(data) != 297 or sha256(data).hexdigest() != (
        "4695c940d9ebc94e4842cf9984a0420b9d34a8825b5bf4e9046905820992a05a"
    ):
        raise ValueError("Unexpected fixed witness bytes.")
    # Change only the declared depth, leaving a well-formed file of the same length.
    changed = data.replace(b"[64,", b"[63,", 1)
    if changed == data or len(changed) != len(data):
        raise ValueError("Missing same-length control.")
    return (
        f"def NumSpec.Edge.fixedFileBytes : List ℕ := {list(data)}\n",
        f"example : {list(changed)} ≠ certificateBytes 64 fixedWitness := by decide +kernel\n",
    )


def controls():
    limit = 10**32 - 1
    n = 8164965809277261
    x, y = Fraction(n - 1, n), Fraction(n, n + 1)
    low, high = 1 / (y + 2*x), (1 + Fraction(1, limit)) / (3*y)
    r = ((low + high) / 2).limit_denominator(limit)
    u, v = (-x, x, -x), (-x, y, -x)

    def flux(a, b):
        return (a*a + b*b) / 4 + max(abs(a), abs(b)) * (a - b) / 2

    def update(a, b, d):
        return b - r * (flux(b, d) - flux(a, b))

    drop = update(*u) - update(*v)
    if (not low < r < high or not all(a <= b for a, b in zip(u, v))
            or set(u + v) != {-x, x, y} or not 0 < drop == (y-x)*(r*(y+2*x)-1)):
        raise ValueError("Unexpected step ratio, states or physical drop.")
    yield (f"decide (fixedWitness.lam = {r} ∧ {low} < fixedWitness.lam ∧ "
           f"fixedWitness.lam < {high})", "true")
    yield ("let w := fixedWitness\n"
           f"  decide (H Paper.localFlux w.lam w.u - H Paper.localFlux w.lam w.v = {drop})", "true")

    for arg, tag in (
        ("1/3", "invalidWitness"),
        ("8/23", "wrongDepth"),
        ("1/2", "wrongDepth"),
        (HEIGHT["PROBE"]["NEAR"], "wrongDepth"),
        ("01/2", None),
    ):
        data = list(arg.encode("ascii"))
        diagnosis = f"some ({arg}, 64, .{tag}, 1)" if tag else "none"
        compact = f"some ({arg}, 64, false, 1)" if tag else "none"
        yield (f"decide (diagnosePair {data} fixedFileBytes = {diagnosis})", "true")
        yield (f"decide (replayPair {data} fixedFileBytes = {compact})", "true")


def replay() -> tuple[bytes, bytes]:
    module, expected = HEIGHT["replay"]()
    literal, negative = fixture()
    source = literal + (HERE / "FixedWitness.lean").read_text(encoding="utf-8") + negative
    suffix, results = FILES["ROUNDTRIP"]["stage"](source, REPORTS, tuple(controls()))
    module += suffix
    FILES["OUTCOMES"]["check_inventory"](module, 464, 235)
    return module, expected + results


if __name__ == "__main__":
    HEIGHT["DISTINGUISH"]["DIAGNOSIS"]["verify"](*replay())
