"""Replay the fixed-neighbor geometry at steps five and seven."""

from fractions import Fraction as F
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
_loader = runpy.run_path
PARENT = runpy.run_path(str(HERE.parent / "rational-next-verdict/replay.py"))
if runpy.run_path is not _loader:
    raise ValueError("Parent load changed the replay loader.")
FAMILY = PARENT["FAMILY"]
PRODUCER = PARENT["EXTENSION"]["PRIMARY"]["PRODUCER"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = tuple("r57Geom_" + name for name in (
    "gap", "near", "speed", "half", "inside", "bounds", "pos",
))
PUBLIC = ("compactDyadic_57_sign", "compactDyadic_57_centers")
REPORTS = PRODUCER["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B, N, J, L = 2**106, 10**32, 3081006, 3090000
LIMIT, SMALL = F(1, 2**299), F(5, 4)
CAP = 3*((16*B+11)//15 + 1027001)  # in units of 2^-109


def compact(x):
    return (abs(x.numerator) < N and x.denominator < N
            and x.denominator.bit_count() == 1)


def flux(a, b):
    return (a*a+b*b)/4 + max(abs(a), abs(b))*(a-b)/2


def control(k, fields, expected):
    a, s, t, d = fields = tuple(map(F, fields))
    r, R = F(k, 2**109), F(16*B, 5*k)
    T = R + F(J, k)
    lo = s - r*(flux(s, d)-flux(a, s))
    hi = t - r*(flux(t, d)-flux(a, t))
    gap = hi-lo
    C = 2*(LIMIT-gap)/r
    fits = list(map(compact, fields))
    box = max(map(abs, fields)) <= T
    small = min(map(abs, fields)) < SMALL
    signed = gap <= LIMIT
    sign = fits[1] and fits[2] and box and s < t and small and signed
    centers = sign and all(fits) and s > 0
    if (sign, centers) != expected or (sign and not (s > 0 or t < 0)):
        raise ValueError(f"Unexpected hypotheses or sign at {k}, {fields}, {gap}.")

    def side(x, y):
        return abs(x) < SMALL and y < -T+8000000 and abs(y) <= s

    h = t-s
    geometry = (T-2000000 < s and max(abs(k*(s-R)), abs(k*(t-R))) <= L
                and 0 <= C < 10**12 and C <= h*(F(5*L, k)-3*h)
                and (side(a, d) or side(d, a)))
    if centers and not geometry:
        raise ValueError(f"Unexpected geometry at {k}, {fields}.")
    return (
        f"let r57GeomK : ℚ := {k}\n"
        "  let k := r57GeomK\n  let r := k/2^109\n  let R := 16*2^106/(5*k)\n"
        "  let T := R+3081006/k\n"
        f"  let a : ℚ := {a}\n  let s : ℚ := {s}\n  let t : ℚ := {t}\n  let d : ℚ := {d}\n"
        "  let xs := [a,s,t,d]\n"
        "  let fits := fun (z : ℚ) => decide (z.num.natAbs < 10^32 ∧\n"
        "    z.den < 10^32 ∧ z.den = 2^z.den.log2)\n"
        "  let box := xs.all fun z => decide (|z| ≤ T)\n"
        "  let small := xs.any fun z => decide (|z| < 5/4)\n"
        "  let f := fun b => H Paper.localFlux r (a,b,d)\n"
        "  let g := f t - f s\n  let C := 2*(f s - f t + 1/2^299)/r\n"
        "  let sign := fits s && fits t && box && small && decide (s < t ∧ g ≤ 1/2^299)\n"
        "  let side := fun (x y : ℚ) => |x| < 5/4 ∧ y < -T+8000000 ∧ |y| ≤ s\n"
        f"  decide (r = {r} ∧ R = {R} ∧ T = {T} ∧ xs.map fits = {str(fits).lower()} ∧\n"
        f"    box = {str(box).lower()} ∧ small = {str(small).lower()} ∧\n"
        f"    f s = {lo} ∧ f t = {hi} ∧ g = {gap} ∧ C = {C} ∧\n"
        f"    decide (g ≤ 1/2^299) = {str(signed).lower()} ∧ sign = {str(sign).lower()} ∧\n"
        f"    (sign && fits a && fits d && decide (0 < s)) = {str(centers).lower()} ∧\n"
        f"    decide (0 < s ∨ t < 0) = {str(s > 0 or t < 0).lower()} ∧\n"
        "    decide (T-2000000 < s ∧ |k*(s-R)| ≤ 3090000 ∧ |k*(t-R)| ≤ 3090000 ∧\n"
        "      0 ≤ C ∧ C < 10^12 ∧ C ≤ (t-s)*(5*3090000/k-3*(t-s)) ∧\n"
        f"      (side a d ∨ side d a)) = {str(geometry).lower()})",
        "true",
    )


# Each row fixes the neighbors at one endpoint. Flags give sign and center
# eligibility before reflection. The center theorem always needs positive s.
def samples(k, m):
    r, R, unit = F(k, 2**109), F(16*B, 5*k), F(1, m)
    T = R+F(J, k)
    last = F((CAP*m-1)//k, m)
    if not (k*last < CAP <= k*(last+unit) and last <= T < last+2*unit and (last+unit <= T) == (k == 5)
            and 2*LIMIT/r < F(1, N) and 5*R-1 > 4*T+2000000
            and 5*(T-R)+F(9, 4) < 4000000 < T/2000000
            and T-2000000 > F(N, 4) and 5*J+F(9*k, 4) < 5*L
            and F(25*L**2, 12*k*k) < 10**12):
        raise ValueError(f"Unexpected constants at step {k}.")
    yes, no, sign_only = (True, True), (False, False), (True, False)
    t, s = last-unit, last-4*unit
    for z in (s-unit, s, s+unit, t-unit, t, t+unit):
        yield 0, s, t, -z, yes if z <= s else no
    for z in (last, last+unit/2, last+unit, last+2*unit):
        yield 0, last-unit, z, unit-last, yes if z <= T and compact(z) else no
    for x in (SMALL, -SMALL, SMALL+unit/8, -SMALL-unit/8):
        yield x, s, t, -s, no
    for x in (SMALL-unit/8, -SMALL+unit/8, F(1, B), F(N-1, B)):
        yield x, s, t, -s, yes
    for x in (F(1, 2*B), F(N+1, B), F(1, 3)):
        yield x, s, t, -s, sign_only
    for u, v in ((s, s), (t, s), (-s, t), (0, t), (-s, 0)):
        yield 0, u, v, -s, no

    # Solve the fixed-neighbor gap for x, including equality at the allowance.
    t = ((m*R)//1+2)*unit
    s = t-unit
    y = -s + round(m*(5*(t-R)-3*unit))*unit
    root = 2*(s+t)-5*R-y
    for factor in (-1, 0, 1, 2):
        x = root + 2*factor*LIMIT/(r*unit)
        if (unit-r*(flux(t, y)-flux(x, t)-flux(s, y)+flux(x, s)) != factor*LIMIT
                or compact(x)):
            raise ValueError("Unexpected signed gap boundary.")
        yield x, s, t, y, sign_only if factor <= 1 else no
    for i in (0, 1):
        yield F((root*B)//1+i, B), s, t, y, yes if i == 0 else no


# Offsets of the upper center, center span, lower far offset, far motion,
# small numerator motion and lower small numerator. Freeze each end separately.
FROZEN = {
    5: ((5, 5, 3, 1, 0, B//2),
        (14, 20, 1, 2, 25, 97355566097528018034946806172862),
        (11, 15, 0, 4, 25, -32451855365842672678315602057643)),
    7: ((5, 7, 2, 1, 0, -B//4),
        (23, 35, 1, 4, 35, 68380695235168488857879304335690)),
}


def frozen(k, m):
    for offset, span, i, move, n, X in FROZEN[k]:
        t = F((16*m*B)//(5*k)+offset, m)
        s = t-F(span, m)
        yield F(X, B), s, t, F(i, m)-s, (True, True)
        yield F(X+n, B), s, t, F(i+move, m)-s, (True, True)


def controls():
    for k, m in ((5, 1), (7, 2)):
        for x, s, t, y, flags in (*samples(k, m), *frozen(k, m)):
            for a, d in ((x, y), (y, x)):
                yield control(k, (a, s, t, d), flags)
                yield control(k, (-d, -t, -s, -a), (flags[0], False))


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "Range57Geometry.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 9, 296, 576485,
        "f089730043a2875ec09e2b8bcb2b94f3c7471e539188abc02235ba423a6e6a67",
        2413, "9e1baae239ee6e77dbddaec73b50126b0a9ae31f2c40576e9d20677709cd1e3a",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    loader = runpy.run_path
    parent = PARENT["replay"]()
    if runpy.run_path is not loader:
        raise ValueError("Parent replay changed the replay loader.")
    check_prefix(
        parent, 1486, 3493, 6883645,
        "a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a",
        171295, "47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    check_prefix(
        result, 1495, 3789, 7460130,
        "62baec835454b8bb03cc3805ae03fbe26c52a30f411ffc63675bfb5e231fea17",
        173708, "4ae2a1797a92bb0b83e4cafa84d25e787ff5b4b08c4fb58ed36f2bac91661c4e",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "Range57Geometry.lean", *parent) != suffix:
        raise ValueError("Inconsistent fixed-neighbor geometry stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=5400)
