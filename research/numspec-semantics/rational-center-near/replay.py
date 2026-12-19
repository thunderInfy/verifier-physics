"""Check the near-center comparison and the transport to an integer grid."""

from fractions import Fraction
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
BOUNDS = run_path(str(HERE.parent / "rational-center-bounds/replay.py"))
FAMILY = BOUNDS["FAMILY"]
ROUNDING = BOUNDS["ROUNDING"]
assemble = BOUNDS["assemble"]
check_prefix = BOUNDS["check_prefix"]
verify = BOUNDS["verify"]

PRIVATE = ("centerNear_exact", "centerNear_grid", "centerNear_lower", "centerNear_scale")
PUBLIC = ("center214_near",)
REPORTS = BOUNDS["SHARP"]["MINIMUM"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)


def control(p, d, a, s, t, c, *, large=False, small_step=False):
    states = tuple(Fraction(n, d) for n in (a, s, t, c))
    a, s, t, c = states
    bmax = max(abs(s), abs(t))
    m = max(bmax, abs(a), abs(c))
    r = Fraction(1, 10**60+3) if small_step else 1/(3*m)
    if not (p >= 214 and s < t and 0 <= s+t and m < 2*bmax and 0 < 3*r*m <= 1
            and d == max(x.denominator for x in states)
            and all(FAMILY["fits"](x, 32) and x.denominator.bit_count() == 1 for x in states)):
        raise ValueError("Invalid near-center comparison.")
    rn = ROUNDING["Trace"](p).rn
    flux = FAMILY["flux"]

    def endpoint(b):
        right, left = flux(b, c), flux(a, b)
        delta = right-left
        trace = ROUNDING["update"](rn, r, (a, b, c))
        scaled = ROUNDING["update"](rn, r/d, (d*a, d*b, d*c))
        grid = rn((r/d)*rn(rn(flux(d*b, d*c))-rn(flux(d*a, d*b))))
        if not (trace[:2] == (rn(right), rn(left)) and grid == d*trace[3]
                and scaled == tuple(d*d*x for x in trace[:3]) + (grid, d*trace[4])):
            raise ValueError("Unexpected transport of rounded updates.")
        return (right, left, delta, *trace, d*d*delta, grid, scaled[4])

    lo, hi = endpoint(s), endpoint(t)
    gap = 3*m*(t-s) - (hi[2]-lo[2])
    if ((40*m*m/2**214 <= gap) != large or hi[6]-lo[6] > t-s or lo[7] > hi[7]):
        raise ValueError("Unexpected gap or update order.")
    if not large and not (m == t and 10**28 < d*t <= 102*10**30
                          and gap == 2*(t-s)**2 + (a+c+2*s)*(t-s)/2):
        raise ValueError("Unexpected localization or slack.")

    def row(values):
        return "[" + ", ".join(map(str, values)) + "]"

    return (
        f"let p := {p}\n  let d : ℚ := {d}\n  let r : ℚ := {r}\n"
        f"  let a : ℚ := {a}\n  let s : ℚ := {s}\n  let t : ℚ := {t}\n  let c : ℚ := {c}\n"
        "  let M := max (max |s| |t|) (max |a| |c|)\n"
        "  let L := 3*M*(t-s) - (center214Delta a t c - center214Delta a s c)\n"
        "  let values := fun b : ℚ => [verdictFluxPre p b c, verdictFluxPre p a b,\n"
        "    center214Delta a b c, evalRounded p b c Paper.localFlux,\n"
        "    evalRounded p a b Paper.localFlux, center214D p a b c, center214J p r a b c,\n"
        "    HRounded p Paper.localFlux r (a,b,c), center214Delta (d*a) (d*b) (d*c),\n"
        "    center214GridStep p (r/d) (d*a) (d*b) (d*c),\n"
        "    HRounded p Paper.localFlux (r/d) (d*a,d*b,d*c)]\n"
        f"  decide (values s = {row(lo)} ∧ values t = {row(hi)} ∧ L = {gap} ∧\n"
        f"    decide (40*(1/(2 : ℚ)^214)*M^2 ≤ L) = {str(large).lower()} ∧\n"
        "    center214J p r a t c - center214J p r a s c ≤ t-s ∧\n"
        "    HRounded p Paper.localFlux r (a,s,c) ≤ HRounded p Paper.localFlux r (a,t,c))",
        "true",
    )


def controls():
    top = 10**32
    cutoff = 7*10**31
    for p in (214, 215, 233):
        for d, t in ((1, top-1), (2**47, cutoff), (2**106, top)):
            s = t-1
            yield control(p, d, -s, s, t, -s)
            yield control(p, d, -s, s, t, 1-s, small_step=True)
        yield control(p, 2**47, 1-cutoff, cutoff, cutoff+1, -cutoff)
        for k in (26, 27):
            yield control(p, 2**106, 1-top, top-1, top, k+1-top, large=(k == 27))
        yield control(p, 1, 9, -3, 5, 1, large=True)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "CenterNear.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 5, 30, 108034,
        "8c8456075794d4517aae752b7f7bc00431abcfff3e1b530f8f63627f7d7d0765",
        674, "482fc6afcb701d979e077f7915420d03b429b6181ffd4bb4cb84f364672adc47",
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
        result, 899, 947, 1434820,
        "30baa5d81248f056169de7840ba428a13b1bb8dbf60cac40c783daabcd2d7828",
        97737, "49294e3170eb144b39d78d5db7c1c695d2619ab261a507edcd08b4482bca1dfc",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
