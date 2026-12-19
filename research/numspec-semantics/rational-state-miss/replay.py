"""Replay missed reversals for compact dyadic states and arbitrary rational steps."""

from fractions import Fraction as F
from math import floor
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
VERDICT = run_path(str(HERE.parent / "rational-verdict-sharp/replay.py"))
assemble = VERDICT["assemble"]
check_inventory = VERDICT["check_inventory"]
check_prefix = VERDICT["check_prefix"]
verify = VERDICT["verify"]
PRODUCER = VERDICT["SHARP"]["MINIMUM"]["PRODUCER"]

PRIVATE = ("stateMissS", "stateMissT", "stateMissDs", "stateMissDt", "stateMissR",
           "stateMissFields", "stateMissDiff", "stateMissCell", "stateMissShift", "stateMissStep")
PUBLIC = ("compactDyadic_missed_drop", "compactDyadic_states_disagree")
REPORTS = PRODUCER["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

N = 10**32
S, T = F(N-1, 2), F(N, 2)
C = F(N, 3*N-2)
SWITCH = 1 / (T + 2*S)


def rounded(p, x):
    if x == 0:
        return F(0)
    e = abs(x.numerator).bit_length() - x.denominator.bit_length()
    if F(2)**e > abs(x):
        e -= 1
    unit = F(2)**(e+1-p)
    return round(x / unit) * unit


def trace(p, r, b):
    def rn(x):
        return rounded(p, x)

    def face(x, y):
        avg = rn(rn(F(1, 4)) * rn(rn(x*x) + rn(y*y)))
        jump = rn(max(abs(x), abs(y)) * rn(y-x))
        return rn(avg - rn(rn(F(1, 2)) * jump))

    d = b*(b+S)
    mid = (b*b+S*S)/4
    right, left = face(b, -S), face(-S, b)
    diff = rn(right-left)
    error = F(0)
    if b == T and p in (214, 215):
        error = -F(1, 16)
    if b == S and p == 214:
        error = F(1, 8)
    if (right, left, diff) != (mid+d/2+error, mid-d/2, d):
        raise ValueError("Unexpected face rounding or difference.")
    corr = rn(r*diff)
    return [b-r*d, right, left, diff, r*diff, corr, rn(b-corr)]


def control(p, r, c):
    low, high = trace(p, r, S), trace(p, r, T)
    at_switch = r == SWITCH
    if not (0 < r and r*S <= C and r*T <= c and (r*T == C) == at_switch):
        raise ValueError("Unexpected guard.")
    if at_switch:
        if low[0] != high[0] or c != C:
            raise ValueError("Expected equality at the switch.")
    elif not (SWITCH < r and r*T < c and high[0] < low[0] and r.denominator >= 10**33):
        raise ValueError("Expected an interior reversal with a noncompact step.")
    if not (2**104 < low[4] < high[4] < 2**105 and high[5]-low[5] == T-S
            and high[-1] == low[-1]):
        raise ValueError("Unexpected rounded correction or update.")

    def row(values):
        return "[" + ", ".join(map(str, values)) + "]"

    flag = str(at_switch).lower()
    hit = str(not at_switch).lower()
    return (
        f"let p := {p}\n  let r : ℚ := {r}\n  let c : ℚ := {c}\n"
        "  let C : ℚ := 10^32/(3*10^32-2)\n"
        "  let s := stateMissS\n  let t := stateMissT\n"
        "  let w : Witness := ⟨r, (-s,s,-s), (-s,t,-s)⟩\n"
        "  let g : Claim := ⟨Paper.localFlux,c⟩\n"
        "  let trace := fun (b : ℚ) =>\n"
        "    let d := center214D p (-s) b (-s)\n"
        "    [H g.flux r (-s,b,-s), evalRounded p b (-s) g.flux,\n"
        "      evalRounded p (-s) b g.flux, d, r*d, center214J p r (-s) b (-s),\n"
        "      HRounded p g.flux r (-s,b,-s)]\n"
        f"  decide (s = {S} ∧ t = {T} ∧ stateMissR = {SWITCH} ∧ C = {C}) &&\n"
        "  decide (0 < r ∧ ordered w.u w.v ∧ inBox r c w.u ∧ inBox r c w.v ∧\n"
        f"    inBox r C w.u ∧ decide (inBox r C w.v) = {flag} ∧ decide (r*t = C) = {flag}) &&\n"
        f"  decide (trace s = {row(low)} ∧ trace t = {row(high)}) &&\n"
        f"  decide (decide (H g.flux r w.v < H g.flux r w.u) = {hit} ∧\n"
        "    HRounded p g.flux r w.u = HRounded p g.flux r w.v ∧\n"
        f"    check g w = {hit} ∧ checkRounded p g w = false ∧\n"
        "    check ⟨g.flux,C⟩ w = false ∧ checkRounded p ⟨g.flux,C⟩ w = false)",
        "true",
    )


def controls():
    if not all(abs(x.numerator) < N and x.denominator < N and x.denominator.bit_count() == 1
               for x in (-S, S, T)):
        raise ValueError("Expected compact dyadic states.")
    for p in (214, 215, 216, 430):
        yield control(p, SWITCH, C)
        unit = F(2)**(105-p)
        x = SWITCH * 2*S*S
        edge = (floor(x/unit + F(1, 2)) + F(1, 2)) * unit
        for c in (F(1, 2), C + F(1, 10**100)):
            r = SWITCH + min((c-C)/T, (edge-x)/(T*(T+S))) / 2
            yield control(p, r, c)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "StateMiss.lean").read_text(encoding="utf-8")
    suffix = VERDICT["FAMILY"]["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 12, 12)
    return suffix


def replay() -> tuple[bytes, bytes]:
    prefix = VERDICT["replay"]()
    check_prefix(
        prefix, 922, 1052, 1681225,
        "6901b3ee36408be62040dfdbc5b67de66a1d544561058b3575e5ac2669e22239",
        100639, "f5e7fe2412f916190de925e0e8712394f3b2e3db45a697a7403efca62cbaa878",
    )
    result = assemble(prefix, stage())
    check_inventory(result[0], 934, 1064)
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
