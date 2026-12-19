"""Replay exact center geometry with the complete verdict upper prefix."""

from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
UPPER = run_path(str(HERE.parent / "rational-verdict-upper/replay.py"))
FAMILY = UPPER["FAMILY"]
assemble = UPPER["assemble"]
check_inventory = UPPER["check_inventory"]
verify = UPPER["verify"]
PARENT_SOURCE = "101247bf8f0256da16c466b37a11e910ff506d9f4c787906abbc243546cf911c"
PARENT_TRANSCRIPT = "4fa55b71bcc67056ec11fd384bdd40223ce8603d603ffba38507a6bf117d921c"

PRIVATE = ("center214_change", "center214_fixed", "center214_budget", "center214_cutoff",
           "center214_neighbor", "center214_gap")
PUBLIC = ("center214Delta", "center214_far_change", "center214_localize")
REPORTS = UPPER["SHARP"]["MINIMUM"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)


def control(a, s, t, c, zone, *, tight=False):
    a, s, t, c = map(Fraction, (a, s, t, c))
    if not s < t or not all(FAMILY["fits"](x, 32) and x.denominator.bit_count() == 1
                            for x in (a, s, t, c)):
        raise ValueError("Expected ordered compact dyadic centers and compact dyadic neighbors.")
    flux = FAMILY["flux"]
    ds, dt = (flux(b, c) - flux(a, b) for b in (s, t))
    h = t - s
    b = max(abs(s), abs(t))
    m = max(b, abs(a), abs(c))
    change = dt - ds
    gap = 3*m*h - change
    small = gap < 40*m**2 / 2**214
    if 2*b <= m:
        region = "third" if 3*b <= m else "half"
        valid = change <= 5*m*h/4 and (3*b > m or change <= m*h)
    else:
        region = "small" if small else "large"
        valid = s+t >= 0 and (not small or (
            m == t and 99*m/100 < min(s, -a, -c) and max(abs(a), abs(c)) <= s
            and 2*h**2 <= gap and h < m/10**28))
    if region != zone or not valid or (gap == 2*h**2) != tight:
        raise ValueError(f"Unexpected geometry for {a}, {s}, {t}, {c}.")

    return (
        f"let a : ℚ := {a}\n  let s : ℚ := {s}\n  let t : ℚ := {t}\n  let c : ℚ := {c}\n"
        "  let B := max |s| |t|\n  let M := max B (max |a| |c|)\n"
        "  let h := t-s\n  let ds := center214Delta a s c\n  let dt := center214Delta a t c\n"
        "  let L := 3*M*h - (dt-ds)\n"
        f"  decide (s < t ∧ B = {b} ∧ M = {m} ∧ ds = {ds} ∧ dt = {dt} ∧ L = {gap} ∧\n"
        f"    decide (L = 2*h^2) = {str(tight).lower()} ∧\n"
        f"    decide (L < 40 * (1/(2:ℚ)^214) * M^2) = {str(small).lower()} ∧\n"
        "    (B ≤ M/2 → dt-ds ≤ 5/4*M*h ∧ (3*B ≤ M → dt-ds ≤ M*h)) ∧\n"
        "    (M/2 < B → L < 40 * (1/(2:ℚ)^214) * M^2 →\n"
        "      M = t ∧ 99/100*M < s ∧ a < -(99/100)*M ∧ c < -(99/100)*M ∧\n"
        "      |a| ≤ s ∧ |c| ≤ s ∧ 2*h^2 ≤ L ∧ h < M/10^28))",
        "true",
    )


def controls():
    s = Fraction(10**32 - 2)
    t = s + 1
    yield control(-s, s, t, -s, "small", tight=True)
    q = Fraction(1, 2**106)
    yield control(-s*q, s*q, t*q, -s*q, "small", tight=True)
    for left in (True, False):
        # Cross the speed cutoff, then straddle the small-margin threshold from inside.
        for y, zone in ((-t, "large"), (26-s, "small"), (27-s, "large")):
            a, c = (y, -s) if left else (-s, y)
            yield control(a, s, t, c, zone)
    yield control(-1, -1, 1, 1, "large")
    # Switch speeds in both directions at each far boundary.
    for m, zone in ((6, "half"), (9, "third")):
        yield control(m, 1, 3, -2, zone)
        yield control(2, -3, -1, -m, zone)
        yield control(-m, -3, 3, m, zone, tight=(m == 6))
    yield control(27, 9, 10, -9, "half")
    yield control(-12, -1, 0, 1, "third")


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "CenterGeometry.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 9, 17)
    return suffix


def replay() -> tuple[bytes, bytes]:
    source, transcript = UPPER["replay"]()
    check_inventory(source, 803, 649)
    if len(source) != 940904 or sha256(source).hexdigest() != PARENT_SOURCE:
        raise ValueError("Unexpected verdict upper source.")
    if len(transcript) != 85885 or sha256(transcript).hexdigest() != PARENT_TRANSCRIPT:
        raise ValueError("Unexpected verdict upper transcript.")
    module, expected = assemble((source, transcript), stage())
    check_inventory(module, 812, 666)
    return module, expected


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
