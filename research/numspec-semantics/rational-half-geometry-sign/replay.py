"""Replay the exact geometry of a positive correction at indices three and seven."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-penultimate-verdict/replay.py"))
FAMILY = PARENT["FAMILY"]
CLASSIFICATION = PARENT["CLASSIFICATION"]
PRODUCER = PARENT["PRODUCER"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = ("halfSign_low", "halfSign_corner", "halfSign_far", "halfSign_strict",
           "halfSign_interval")
PUBLIC = ("compactDyadic_half_geometry_sign",)
REPORTS = PRODUCER["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B, N, L = 2**106, 10**32, 2**105
HALF, SMALL = F(1, 2), F(5, 4)


def limits(k):
    r = F(k, 8*B)
    T = min(F(N), HALF/r)
    low = r*(3*T**2+12*T)/4
    corner = r*(5*T**2+4*T+4)/4
    if not (CLASSIFICATION["compact"](r, 33) and low < L
            and (corner < L) == (k == 7) and T == (N if k == 3 else F(4*B, 7))):
        raise ValueError(f"Unexpected correction cap for {k}.")
    return (
        f"let r : ℚ := {k}/2^109\n  let T := min (10^32) ((1/2)/r)\n"
        f"  decide (r = {r} ∧ T = {T} ∧ r*(3*T^2+12*T)/4 = {low} ∧\n"
        f"    r*(5*T^2+4*T+4)/4 = {corner} ∧ ({low} : ℚ) < 2^105 ∧\n"
        f"    decide (r*(5*T^2+4*T+4)/4 < 2^105) = {str(k == 7).lower()})",
        "true",
    )


def triple(w):
    return "(" + ", ".join(map(str, w)) + ")"


def stencil(k, w, sides, *, large=False, compact=True, box=True):
    r = F(k, 8*B)
    a, t, d = v = tuple(map(F, w))
    T = min(F(N), HALF/r)
    h = FAMILY["update"](r, v)
    q = 4*(t-h)/r
    left, right = abs(a) < SMALL, abs(d) < SMALL
    inside = all(r*abs(x) <= HALF for x in v)
    fits = all(CLASSIFICATION["compact"](x, 32) for x in v)
    if (fits, inside, left, right, t-h > L) != (compact, box, *sides, large):
        raise ValueError(f"Unexpected stencil guards at {k}, {v}.")
    if fits and inside:
        if t <= 2 and (left or right) and not (q <= 3*T**2+12*T and t-h < L):
            raise ValueError("Low center exceeded the correction cap.")
        if t > 2 and right:
            m = t if a >= -t else T
            if q > 5*m**2+4*m+4 or (k == 7 and large):
                raise ValueError("High center exceeded the quadratic bound.")
    flags = (compact, box, left, right, t <= 2, large, t-h == L, L < h < B)
    return (
        f"let r : ℚ := {k}/2^109\n  let v : Triple ℚ := {triple(v)}\n"
        "  let fits := fun (x : ℚ) => decide (x.num.natAbs < 10^32 ∧ x.den < 10^32 ∧\n"
        "    x.den = 2^x.den.log2)\n"
        "  let h := H Paper.localFlux r v\n"
        "  let q := 4 * center214Delta v.1 v.2.1 v.2.2\n"
        f"  decide (q = {q} ∧ h = {h} ∧ v.2.1-h = {t-h} ∧ r*q/4 = v.2.1-h ∧\n"
        "    [fits v.1 && fits v.2.1 && fits v.2.2, decide (inBox r (1/2) v),\n"
        "     decide (|v.1| < 5/4), decide (|v.2.2| < 5/4), decide (v.2.1 ≤ 2),\n"
        "     decide (2^105 < v.2.1-h), decide (v.2.1-h = 2^105),\n"
        f"     decide (2^105 < h ∧ h < 2^106)] = {str(list(flags)).lower()})",
        "true",
    )


def secant(s, t, a, d):
    r = F(3, 8*B)
    a, s, t, d = map(F, (a, s, t, d))
    u, v = (a, s, d), (a, t, d)
    gap = FAMILY["update"](r, v) - FAMILY["update"](r, u)

    def jump(x, y):
        return max(abs(x), abs(y))*(x-y)

    l, m = (jump(t, y)-jump(s, y) for y in (a, d))
    if not (all(CLASSIFICATION["compact"](x, 32) and r*abs(x) <= HALF for x in u+v)
            and s < t and 2 < t <= -a and abs(d) < SMALL
            and l <= N*(t-s) and m <= (2*N+2)*(t-s) and r*(3*N+2) < 2
            and gap == t-s-r*(l+m)/2 and gap > 0):
        raise ValueError("Unexpected center comparison.")
    return (
        f"let r : ℚ := {r}\n  let u : Triple ℚ := {triple(u)}\n"
        f"  let v : Triple ℚ := {triple(v)}\n"
        "  let diff := fun y => threeG v.2.1 y - threeG u.2.1 y\n"
        f"  decide (diff v.1 = {l} ∧ diff v.2.2 = {m} ∧\n"
        "    diff v.1 ≤ 10^32*(v.2.1-u.2.1) ∧ diff v.2.2 ≤ (2*10^32+2)*(v.2.1-u.2.1) ∧\n"
        f"    r*(3*10^32+2) < 2 ∧ H Paper.localFlux r v - H Paper.localFlux r u = {gap} ∧\n"
        "    H Paper.localFlux r u < H Paper.localFlux r v)",
        "true",
    )


def quadratic(t):
    r, t = F(3, 8*B), F(t)

    def lower(x):
        return x-r*(5*x**2+4*x+4)/4

    chord = lower(N)+(N-t)*(r*(5*(N+B)+4)/4-1)
    if not (lower(B) > L and B <= t <= N and lower(t) >= chord >= lower(N) > L
            and N-L < B):
        raise ValueError("Unexpected chord or endpoint.")
    return (
        f"let r : ℚ := 3/2^109\n  let t : ℚ := {t}\n"
        "  let f := fun (x : ℚ) => x-r*(5*x^2+4*x+4)/4\n"
        "  let line := f (10^32)+(10^32-t)*(r*(5*(10^32+2^106)+4)/4-1)\n"
        f"  decide (f t = {lower(t)} ∧ line = {chord} ∧ f t ≥ line ∧ line ≥ f (10^32) ∧\n"
        "    f (10^32) > 2^105 ∧ f (2^106) > 2^105 ∧ (10^32 : ℚ)-2^105 < 2^106)",
        "true",
    )


def tie():
    r = F(3, 8*B)
    s = F(16*B-420, 13)
    u, v = (-s-24, s, F(0)), (-s, s+72, F(0))
    h, j = (FAMILY["update"](r, w) for w in (u, v))
    if not (all(CLASSIFICATION["compact"](x, 32) and r*abs(x) <= HALF for x in u+v)
            and h == j and v[1]-j > L and L < j < B):
        raise ValueError("Unexpected exact tie.")
    return (
        f"let r : ℚ := {r}\n  let u : Triple ℚ := {triple(u)}\n"
        f"  let v : Triple ℚ := {triple(v)}\n  let h := H Paper.localFlux r v\n"
        "  decide (inBox r (1/2) u ∧ inBox r (1/2) v ∧ ordered u v ∧ u.2.1 < v.2.1 ∧\n"
        f"    H Paper.localFlux r u = h ∧ h = {j} ∧ 2^105 < v.2.1-h ∧ |v.2.2| < 5/4 ∧\n"
        "    2^105 < |h| ∧ |h| < 2^106)",
        "true",
    )


def controls():
    left, right, neither = (True, False), (False, True), (False, False)
    for k in (3, 7):
        yield limits(k)
        m = min(N-1, 4*B//k)
        for t in (-m, 0, 2):
            yield stencil(k, (-1, t, -m), left)
            yield stencil(k, (-m, t, -1), right)
        yield stencil(k, (-m, 2, -SMALL), neither)
        yield stencil(k, (-m, m, -1), right, large=k == 3)
        yield stencil(k, (-m, m, -m), neither, large=True)
        yield stencil(k, (-m, m, 1), right, large=k == 3)
    yield stencil(7, (0, 4*B//7+1, -2), left, box=False)
    yield stencil(3, (-B, B, -1), right)
    yield stencil(3, (-B, B+1, -1), right)
    yield stencil(3, (N-1, N-2, -1), right)
    # Noncompact probes at the field limit and the exact rational box faces.
    yield stencil(3, (-N, N, -2), neither, large=True, compact=False)
    yield stencil(3, (0, 0, F(-4*B, 3)), left, compact=False)
    yield stencil(7, (F(-4*B, 7), F(4*B, 7), -2), neither, compact=False)
    for s in (1-N, -12, -11, -1, 0, 1, 9):
        yield secant(s, 10, -12, -1)
    yield secant(N-2, N-1, 1-N, 1)
    # The polynomial includes the noncompact endpoint N.
    for t in (B, (B+N)//2, N):
        yield quadratic(t)
    yield tie()


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "HalfGeometrySign.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 6, 41, 39679,
        "a376a81b36dc8daaf819f3f2c313bc111c462097fe8c74232da7d59fc9023397",
        848, "8304ba228bfc67b4e5f7f576f4a6a1176aac5cfbe5acb5ed79dc85a5f24617b7",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = PARENT["replay"]()
    check_prefix(
        parent, 1132, 2088, 3732746,
        "6ea66cf8a12c2da285afac3a4f6b410e75bf29429423b706faaf87d3df45b5d3",
        126799, "d57f8b7d65067950198ec883950ce18b379f80e8ec2fdef3a95360216d286db3",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    check_prefix(
        result, 1138, 2129, 3772425,
        "caea7ace90681b10bf6d4a1b1968b990270b6003bd1782b872b401effd5de515",
        127647, "e6937d3bccce21e43e3a46132f4636bf9832567e158e42d7c16b3d719034fef6",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "HalfGeometrySign.lean", *parent) != suffix:
        raise ValueError("Inconsistent half geometry suffix.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
