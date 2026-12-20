"""Check the rounded far-center comparison on the extended CFL interval."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
VERDICT = run_path(str(HERE.parent / "rational-verdict-sharp/replay.py"))
FAMILY = VERDICT["FAMILY"]
ROUNDING = VERDICT["ROUNDING"]
assemble = VERDICT["assemble"]
check_inventory = VERDICT["check_inventory"]
check_prefix = VERDICT["check_prefix"]
verify = VERDICT["verify"]

PRIVATE = ("stripFar_square",)
PUBLIC = ("strip214_far",)
REPORTS = VERDICT["SHARP"]["MINIMUM"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)
N = 10**32
T = 2**106
C = F(N, 3*N-2)
BOX = F(33335, 100000)


def control(p, limit, a, s, t, c, large):
    a, s, t, c = map(F, (a, s, t, c))
    b = max(abs(s), abs(t))
    m = max(b, abs(a), abs(c))
    r = limit/m
    if not (p >= 214 and s < t and F(1, 3) < r*m <= BOX and 2*b <= m and all(
            FAMILY["fits"](x, 32) and x.denominator.bit_count() == 1 for x in (a, s, t, c))):
        raise ValueError("Unexpected far-center input.")

    rn = ROUNDING["Trace"](p).rn
    flux = FAMILY["flux"]

    def endpoint(x):
        delta = flux(x, c) - flux(a, x)
        right, left, diff, j, _ = ROUNDING["update"](rn, r, (a, x, c))
        if large:
            if abs(j-r*delta) > 18*r*m*m/2**214:
                raise ValueError("Unexpected correction error.")
        elif abs(diff) > F("1.003")*m*m or abs(r*diff) > T//2 or abs(j-r*diff) > F(1, 16*T):
            raise ValueError("Unexpected product size or error.")
        return rn(x*x+c*c), rn(a*a+x*x), delta, right, left, diff, j

    low, high = endpoint(s), endpoint(t)
    dr, dl, exact, _, _, diff, change = (y-x for x, y in zip(low, high, strict=True))
    h, square = t-s, t*t-s*s
    gap = 3*m*h-exact
    if large != (40*m*m/2**214 <= gap) or change > h or 4*gap < 7*m*h:
        raise ValueError("Unexpected gap or correction order.")
    if large:
        if exact + 36*m*m/2**214 > F(113, 40)*m*h:
            raise ValueError("Unexpected large-gap estimate.")
    elif not (1 <= T*h < 8 and b <= 10 and abs(square)/4 <= F(1, 2000)
              and dr*square >= 0 and dl*square >= 0 and exact <= m*h
              and diff <= m*h + F(16247, 10000)*m/T):
        raise ValueError("Unexpected small-gap estimate.")

    row = VERDICT["row"]
    bound = "N/(3*N-2)" if limit == C else "33335/100000"
    return (
        f"let p := {p}\n  let N : ℚ := 10^32\n  let T : ℚ := 2^106\n"
        f"  let r : ℚ := {r}\n  let a : ℚ := {a}\n  let s : ℚ := {s}\n"
        f"  let t : ℚ := {t}\n  let c : ℚ := {c}\n"
        "  let B := max |s| |t|\n  let M := max B (max |a| |c|)\n"
        "  let h := t-s\n  let d := t*t-s*s\n"
        "  let values := fun x : ℚ => [RN p (x*x+c*c), RN p (a*a+x*x), center214Delta a x c,\n"
        "    evalRounded p x c Paper.localFlux, evalRounded p a x Paper.localFlux,\n"
        "    center214D p a x c, center214J p r a x c]\n"
        "  let E := center214Delta a t c - center214Delta a s c\n"
        "  let L := 3*M*h-E\n  let big := decide (40*M^2/2^214 ≤ L)\n"
        f"  decide (N/(3*N-2) ≤ r*M ∧ 1/3 < r*M ∧ r*M = {bound} ∧ r*M ≤ 33335/100000 ∧ 0 < h ∧ B ≤ M/2 ∧\n"
        f"    decide (B = M/2) = {str(2*b == m).lower()} ∧ d = {square} ∧ L = {gap} ∧\n"
        f"    big = {str(large).lower()} ∧ values s = {row(low)} ∧ values t = {row(high)}) &&\n"
        "  (if big then decide (E + 36*M^2/2^214 ≤ 113/40*M*h) else\n"
        "    decide (1/T ≤ h ∧ h < 8/T ∧ |d|/4 ≤ 1/2000 ∧\n"
        "      center214D p a t c - center214D p a s c ≤ M*h + 16247/10000*(M/T))) &&\n"
        "  decide (center214J p r a t c - center214J p r a s c ≤ h)",
        "true",
    )


def controls():
    q = F(1, T)
    k = T//5
    for p in (214, 227):
        for limit in (C, BOX):
            # Equal outer speeds place the gap cutoff at M = T/5 for h = 1/T.
            for a, s, t, c, large in (
                (-5, -7, 3, 14, True),
                (k, -q, 0, -k, True),
                (k+1, -q, 0, -k-1, False),
                (N-1, F(1, 4), F(1, 4)+q, 3-N//2, False),
            ):
                yield control(p, limit, a, s, t, c, large)
                yield control(p, limit, -c, -t, -s, -a, large)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "StripFar.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 2, 32, 70732,
        "c5cb47f68fb963ec0e35cb5e8015c510cfa1475857740f84e4417c2abfd4e3fd",
        355, "a06be4e50a58b116ff2f5819e85d27cbf28f588bdd0f1e4e6aa4030b167dd199",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    prefix = VERDICT["replay"]()
    check_prefix(
        prefix, 922, 1052, 1681225,
        "6901b3ee36408be62040dfdbc5b67de66a1d544561058b3575e5ac2669e22239",
        100639, "f5e7fe2412f916190de925e0e8712394f3b2e3db45a697a7403efca62cbaa878",
    )
    result = assemble(prefix, stage())
    check_prefix(
        result, 924, 1084, 1751957,
        "6a7e5963fa82d3649b0e42a907a6ea7be8846e324d24300387d5eeb303e4ed49",
        100994, "a57bf6b8ab35a3f5a0891eac9dc7430a617960d04ace3f0a8c7c938c0e66b22d",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
