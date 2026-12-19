"""Check far-center order with exact operation traces and the full bounds prefix."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
BOUNDS = run_path(str(HERE.parent / "rational-center-bounds/replay.py"))
FAMILY = BOUNDS["FAMILY"]
ROUNDING = BOUNDS["ROUNDING"]
assemble = BOUNDS["assemble"]
check_prefix = BOUNDS["check_prefix"]
verify = BOUNDS["verify"]

PRIVATE = ("centerFar_grid", "centerFar_scale", "centerFar_face", "centerFar_sums",
           "centerFar_product", "centerFar_endpoint")
REPORTS = BOUNDS["SHARP"]["MINIMUM"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + ("center214_far",)),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)
T = 2**106
ROWS = (
    (380, F(1, 16), F(3, 16)),
    (700, F(1, 8), F(3, 8)),
    (990, F(1, 4), F(3, 4)),
    (1140, F(1, 2), F(7, 8)),
    (1234, F(1, 2), F(9, 8)),
)


def control(p, r, a, s, t, c, *, large=False):
    a, s, t, c = map(F, (a, s, t, c))
    bmax = max(abs(s), abs(t))
    m = max(bmax, abs(a), abs(c))
    if not (p >= 214 and s < t and 0 < 3*r*m <= 1 and 2*bmax <= m and all(
            FAMILY["fits"](x, 32) and x.denominator.bit_count() == 1 for x in (a, s, t, c))):
        raise ValueError("Outside the far-center hypotheses.")
    rn = ROUNDING["Trace"](p).rn
    flux = FAMILY["flux"]
    h = t-s
    d = t*t-s*s
    if not large:
        u, budget = next((u, v) for cut, u, v in ROWS if 1000*m <= cut*T)
        if not (F(".17") <= m/T <= F("1.234") and 1 <= T*h < 8 and bmax < 10
                and abs(d)/4 <= F(".001") and 5*u/4 + budget + F(".001") <= 13*m/(8*T)):
            raise ValueError("Unexpected small-gap scale or budget.")

    def face(x, y):
        z = x*x+y*y
        w = max(abs(x), abs(y))*(y-x)
        pre = rn(z)/4 - rn(w)/2
        if not large and not (
                max(z, abs(w)) <= F("1.001")*m*m
                and max(abs(rn(z)-z), abs(rn(w)-w)) <= u/2
                and -F(".251")*m*m <= pre <= F(".751")*m*m):
            raise ValueError("Face exceeds its width.")
        return rn(z), pre

    def endpoint(b):
        rs, right = face(b, c)
        ls, left = face(a, b)
        delta = flux(b, c) - flux(a, b)
        trace = ROUNDING["update"](rn, r, (a, b, c))
        gr, gl, diff, change, _ = trace
        if (gr, gl) != (rn(right), rn(left)):
            raise ValueError("Pre-flux disagrees with operation trace.")
        if not large and not (abs(diff-(right-left)) <= budget/2
                              and abs(change-r*diff) <= F(1, 16*T)):
            raise ValueError("Difference or product exceeds its budget.")
        return (rs, ls, right, left, delta, *trace)

    low, high = endpoint(s), endpoint(t)
    dr, dl, _, _, exact, _, _, diff, change, result = (
        y-x for x, y in zip(low, high, strict=True)
    )
    gap = 3*m*h-exact
    if large != (40*m*m/2**214 <= gap) or change > h or result < 0:
        raise ValueError("Unexpected gap or order.")
    if not large and not (dr*d >= 0 and dl*d >= 0 and abs(dr-dl) <= abs(d)+u
                          and exact <= m*h and diff <= m*h + 13*m/(8*T)):
        raise ValueError("Unexpected rounded increments.")

    def row(values):
        return "[" + ", ".join(map(str, values)) + "]"

    return (
        f"let p := {p}\n  let r : ℚ := {r}\n  let a : ℚ := {a}\n"
        f"  let s : ℚ := {s}\n  let t : ℚ := {t}\n  let c : ℚ := {c}\n"
        "  let M := max (max |s| |t|) (max |a| |c|)\n"
        "  let update := fun b : ℚ => HRounded p Paper.localFlux r (a,b,c)\n"
        "  let values := fun b : ℚ => [RN p (b*b+c*c), RN p (a*a+b*b),\n"
        "    verdictFluxPre p b c, verdictFluxPre p a b, center214Delta a b c,\n"
        "    evalRounded p b c Paper.localFlux, evalRounded p a b Paper.localFlux,\n"
        "    center214D p a b c, center214J p r a b c, update b]\n"
        "  let L := 3*M*(t-s) - (center214Delta a t c - center214Delta a s c)\n"
        f"  decide (values s = {row(low)} ∧ values t = {row(high)} ∧ L = {gap} ∧\n"
        f"    decide (40*(1/(2 : ℚ)^214)*M^2 ≤ L) = {str(large).lower()} ∧\n"
        "    r*M ≤ 1/3 ∧ max |s| |t| ≤ M/2 ∧\n"
        "    center214J p r a t c - center214J p r a s c ≤ t-s ∧ update s ≤ update t)",
        "true",
    )


def controls():
    q = F(1, T)
    for p in (214, 215, 227):
        # With equal speeds and one grid step the exact gap switches at T/5.
        for m in (T//5, T//5+1):
            yield control(p, F(1, 3*m), m, -q, 0, -m, large=(m == T//5))
        for cut, _, _ in ROWS[:-1]:
            m = cut*T//1000
            yield control(p, F(1, 3*m), 1-m//2, F(1, 4), F(1, 4)+q, m)
            m += 1
            yield control(p, F(1, 3*m+1), m, -F(1, 4)-q, -F(1, 4), 1-m//2)
        yield control(p, F(1, 3*10**32+7), 10**32-1, -q, q, q)
        yield control(p, F(1, 42), -5, -7, 3, 14, large=True)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "CenterFar.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 7, 36, 99687,
        "6b342b858c421b395b6155998ec82f13f3da834b1b514a69fe5187fe432e7c3b",
        918, "b33fadd117cbac04b29a35d60b4c30902885e0cce99dc35e176ffe7543563709",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    prefix = BOUNDS["replay"]()
    check_prefix(
        prefix, 894, 917, 1326786,
        "9a538c36e8b17b19945712c6926f210110802ad26e3859ba7d8864fcfd93c522",
        97063, "7d6081e1c8ebdcb4e1feddb61fb401d9ac6f7d547d8d94c1aabe70903e2f00af",
    )
    result = assemble(prefix, stage())
    check_prefix(
        result, 901, 953, 1426473,
        "474830d381f1e51e7b506db58f25585e594cfdbd8cb9ca3a978e5fd4fd3a66b7",
        97981, "ee1214823ee1f900d491d11a740e29ea382cb097602bd126bedc5d489b00a7f6",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
