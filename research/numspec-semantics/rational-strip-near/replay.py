"""Check the conditional near-center reduction at the compact CFL limit."""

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

PRIVATE = ("stripNear_large", "stripNear_budget")
PUBLIC = ("strip214_near",)
REPORTS = VERDICT["SHARP"]["MINIMUM"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

N = 10**32
C = F(N, 3*N - 2)
U = F(1, 2**214)


def control(p, ratio, a, s, t, c, *, small):
    a, s, t, c = states = tuple(map(F, (a, s, t, c)))
    if not all(FAMILY["fits"](x, 32) and x.denominator.bit_count() == 1 for x in states):
        raise ValueError("Expected compact dyadic states.")
    b = max(abs(s), abs(t))
    m = max(b, abs(a), abs(c))
    h = t - s
    r = ratio / m
    if not (p >= 214 and s < t and m/2 < b and s+t >= 0 and F(1, 3) < r*m <= C):
        raise ValueError("Expected a near-center step in the extended interval.")

    rn = ROUNDING["Trace"](p).rn
    flux = FAMILY["flux"]

    def trace(x):
        z = (a, x, c)
        delta = flux(x, c) - flux(a, x)
        return (delta, FAMILY["update"](r, z), *ROUNDING["update"](rn, r, z))

    lo, hi = trace(s), trace(t)
    loss = 3*m*h - (hi[0] - lo[0])
    if (loss < 100*U*m*m) != small:
        raise ValueError("Unexpected margin regime.")
    if not (lo[1] <= hi[1] and hi[-2]-lo[-2] <= h and lo[-1] <= hi[-1]):
        raise ValueError("Unexpected exact, correction or rounded order.")

    if small:
        d = max(x.denominator for x in states)
        x, y, z, w = scaled = tuple(d*v for v in states)
        if not (m == t and all(v.denominator == 1 for v in scaled)
                and 10**28 < z <= F(102, 100)*N and F(99, 100)*z < y < z
                and max(x, w) < -F(99, 100)*z and max(abs(x), abs(w)) <= y
                and 0 < r/d and r/d*z <= C and z <= N*(z-y)):
            raise ValueError("Invalid scaled grid data.")

        def grid(v):
            return rn(r/d * rn(rn(flux(v, w)) - rn(flux(x, v))))

        if (grid(y), grid(z)) != (d*lo[-2], d*hi[-2]):
            raise ValueError("Unexpected scaled correction.")
        branch = (
            f"  let d : ℚ := {d}\n"
            "  let j := fun v => center214GridStep p (r/d) (d*a) (d*v) (d*c)\n"
            f"  decide (M = t ∧ d*t = {z} ∧ d*t-d*s = {z-y} ∧ d*t ≤ 10^32*(d*t-d*s)) &&\n"
            "  decide (j s = d*center214J p r a s c ∧ j t = d*center214J p r a t c ∧\n"
            "    j t - j s ≤ d*t-d*s) &&\n"
        )
    else:
        if not (h*h/2 <= loss and 39*U*m*m <= loss - 2*m*h/N):
            raise ValueError("Insufficient large margin.")
        branch = (
            "  decide ((t-s)^2/2 ≤ L ∧ 39*(1/2^214)*M^2 ≤ L - 2*M*(t-s)/10^32) &&\n"
        )

    row = VERDICT["row"]
    return (
        f"let stripNearData : ℚ × ℚ × ℚ × ℚ := ({a}, {s}, {t}, {c})\n"
        "  let (a,s,t,c) := stripNearData\n"
        f"  let p := {p}\n  let r : ℚ := {r}\n"
        "  let B := max |s| |t|\n  let M := max B (max |a| |c|)\n"
        "  let L := 3*M*(t-s) - (center214Delta a t c - center214Delta a s c)\n"
        "  let trace : ℚ → List ℚ := fun v =>\n"
        "    [center214Delta a v c, H Paper.localFlux r (a,v,c),\n"
        "      evalRounded p v c Paper.localFlux, evalRounded p a v Paper.localFlux,\n"
        "      center214D p a v c, center214J p r a v c, HRounded p Paper.localFlux r (a,v,c)]\n"
        "  decide (s < t ∧ 0 ≤ s+t ∧ M/2 < B ∧ 0 < r ∧ 1/3 < r*M ∧\n"
        f"    r*M ≤ 10^32/(3*10^32-2) ∧ r*M = {ratio} ∧ M = {m} ∧ L = {loss}) &&\n"
        f"  decide (decide (L < 100*(1/2^214)*M^2) = {str(small).lower()}) &&\n"
        f"  decide (trace s = {row(lo)} ∧ trace t = {row(hi)}) &&\n"
        + branch +
        "  decide (H Paper.localFlux r (a,s,c) ≤ H Paper.localFlux r (a,t,c) ∧\n"
        "    center214J p r a t c - center214J p r a s c ≤ t-s ∧\n"
        "    HRounded p Paper.localFlux r (a,s,c) ≤ HRounded p Paper.localFlux r (a,t,c))",
        "true",
    )


def controls():
    third = F(1, 3)
    for p in (214, 215, 239):
        for ratio in (third + F(5, 13)*(C-third), C):
            # Equality in scaled spacing, with a compact unscaled upper center.
            s, t = F(N-1, 2), F(N, 2)
            yield control(p, ratio, -s, s, t, -s, small=True)
            # One neighbor moves by one unit across the new cutoff.
            s, t = N-2, N-1
            yield control(p, ratio, -s+71, s, t, -s, small=True)
            yield control(p, ratio, -s+72, s, t, -s, small=False)
            yield control(p, ratio, -7, -4, 4, 2, small=False)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "StripNear.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 3, 24, 67903,
        "44624097e703d4ced5c0b7930d0c33c3ac2715b46a9c8ea28da889d759aba048",
        425, "47942c276cbdc8e4c6e4b0861537abcd020dab66bede6021d7287b5ae26a5372",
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
        result, 925, 1076, 1749128,
        "b4b1aacbd0e6312c1053d82f1248f716fd57f76b92dabdb05d7808d12a213f98",
        101064, "bc94b0fc6213f586895dffc2fb33145fd3646543bbc6af5913011e807de35257",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
