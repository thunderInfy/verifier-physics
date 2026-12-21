"""Check the step-three integer residue bound and exact controls."""

from fractions import Fraction
from math import floor
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PARENT = runpy.run_path(str(HERE.parent / "rational-next-verdict/replay.py"))
FAMILY = PARENT["FAMILY"]
assemble = PARENT["assemble"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = tuple("NumSpec.Edge.threeRangeSize" + name for name in (
    "Mean", "Scale", "Cap", "Gap", "A", "R",
))
PUBLIC = ("NumSpec.Edge.compactDyadic_three_range_size",)
REPORTS = PARENT["EXTENSION"]["PRIMARY"]["PRODUCER"]["standard"](PRIVATE + PUBLIC, PRIVATE)
K, B = 1027000, 2**106
D = 5**5 * (1066*25*6)**2 * 14


def cap(k, passes):
    limit = Fraction(88*k+238, 5)**5 * Fraction(1000, 1066)**2 / (25**2*6**2*14)
    margin = (B-3*k*k-10*k-15*limit)*D
    ratio = Fraction(3*k*k, B)
    gap_limit = Fraction(10, B**2)+ratio*(22+30*k+15*ratio)+90*(1+ratio)
    room = (91-gap_limit)*B**2
    if (room.denominator != 1 or room <= 0 or margin.denominator != 1
            or margin == 0 or (margin > 0) != passes):
        raise ValueError("Unexpected cap margin.")
    return (
        f"""let threeRangeSizeK : ℤ := {k}
  let k := threeRangeSizeK
  let b : ℤ := 2^106
  let n := 3*k^2
  let r := 91*b^2-(10+2*n*(11+15*k)*b+15*n^2+90*(b+n)*b)
  let d : ℤ := 5^5*(1066*25*6)^2*14
  let m := d*(b-n) - (d*(10*k)+15*1000^2*(88*k+238)^5)
  decide (r = {room} ∧ 0 < r ∧ d = {D} ∧ m = ({margin}) ∧
    decide (0 < m) = {str(passes).lower()})""",
        "true",
    )


def scaling(h):
    budget = Fraction(1000, 1066)*h*(5*(K+1)-3*h)
    n = min(3*K*K-1, floor(budget))
    t = 2*K+11-h
    u, v, z = 25*h, 6*(5*K+7-3*h), 14*t
    total = 2*(u+v)+z
    slack = Fraction(total, 5)**5-u*u*v*v*z
    if not (0 < h < 2*K and 0 <= n <= budget < n+1 and total == 88*K+238
            and min(u, v, z, slack) >= 0 and 10*K+15*n*n*t < B-3*K*K):
        raise ValueError("Unexpected motion or product bound.")
    return (
        f"""let threeRangeSizeH : ℤ := {h}
  let h := threeRangeSizeH
  let k : ℤ := 1027000
  let n : ℤ := {n}
  let c := 1000*h*(5*k+5-3*h)
  let u := 25*h
  let v := 6*(5*k+7-3*h)
  let z := 14*(2*k+11-h)
  let s := 88*k+238
  let x := 5*(u+v)
  let m := 2*s
  decide (0 < h ∧ h < 2*k ∧ 0 ≤ n ∧ n < 3*k^2 ∧ 1066*n ≤ c ∧ c < 1066*(n+1) ∧
    1066*25*6*n ≤ 1000*u*v ∧ 2*u+2*v+z = s ∧ 4*x+10*z = 5*m ∧
    m^5-x^4*(10*z) = (m-x)^2*(m^3+2*m^2*x+3*m*x^2+4*x^3) ∧
    s^5-5^5*u^2*v^2*z = {slack*5**5} ∧
    {D}*(15*n^2*(2*k+11-h)) ≤ 15*1000^2*s^5 ∧
    10*k+15*n^2*(2*k+11-h) < 2^106-3*k^2)""",
        "true",
    )


def sample(h, n, e, b, a, coeff, x, gap):
    # Compute the gap at unit scale before converting back to integers.
    step, start = Fraction(n, B), Fraction(x, B)
    q = (h-e*step)*B
    delta = coeff+step*(22+30*b-15*e*step)+30*(h-e*step)*start
    r = 5*h*h+n*n*coeff+e*n*n*h*(22+15*a+15*b)
    if not (0 < h < 2*K and 0 <= n < 3*K*K and 1066*n <= 1000*h*(5*K+5-3*h)
            and abs(e) == 1 and abs(b) <= K and abs(a+b) <= 2*K-h and abs(start) <= 3
            and delta*B**2 == gap and abs(r) < q and abs(coeff) < 91*h):
        raise ValueError("Unexpected residue sample.")
    # The cancellation identity needs h = b-a. The size theorem does not.
    cancel = ""
    if h == b-a:
        factor, rem = divmod(h*h*(gap+5)-r, q)
        if rem:
            raise ValueError("Unexpected cancellation remainder.")
        cancel = f"""
    h^2*(g+5)-r = q*({factor}) ∧
    c*(h*d+e*n)+2*n*h*(11+15*b)+30*h^2*x = ({factor}) ∧"""
    return (
        f"""let threeRangeSizeSide : ℤ := {e}
  let e := threeRangeSizeSide
  let k : ℤ := 1027000
  let d : ℤ := 2^106
  let h : ℤ := {h}
  let n : ℤ := {n}
  let a : ℤ := {a}
  let b : ℤ := {b}
  let x : ℤ := {x}
  let c : ℤ := {coeff}
  let q := h*d-e*n
  let r := 5*h^2+n^2*(c+e*h*(22+15*(a+b)))
  let g := c*d^2+2*n*(11+15*b)*d-15*e*n^2+30*q*x
  decide (0 < h ∧ h < 2*k ∧ 0 ≤ n ∧ n < 3*k^2 ∧ 1066*n ≤ 1000*h*(5*k+5-3*h) ∧
    (e = -1 ∨ e = 1) ∧ |b| ≤ k ∧ |a+b| ≤ 2*k-h ∧ |x| ≤ 3*d ∧
    q = {q} ∧ r = ({r}) ∧ g = ({gap}) ∧ decide (|g| ≤ 10) = {str(abs(gap) <= 10).lower()} ∧{cancel}
    h*(d-3*k^2) ≤ q ∧ |q| ≤ h*(d+3*k^2) ∧ |c| < 91*h ∧
    |r| ≤ h*(10*k+15*n^2*(2*k+11-h)) ∧ |r| < q)""",
        "true",
    )


def controls():
    yield cap(K, True)
    yield cap(1028000, False)
    last = (5*K+5)//3
    for h in (1, 2, K//2, last//2, K, last-1, last):
        yield scaling(h)
    for e in (-1, 1):
        yield sample(1, 0, e, 0, 0, 0, 0, 0)
        yield sample(last, 0, e, K, K-last, -90*e*last, 3*e*B, 0)
    for h, n, e, b, coeff, gap in (
        (1, 2, -1, -1, -22, 4), (4, 2, -1, 0, -184, -8),
        (3, 1, 1, -1, 168, 1), (4, 1, 1, 0, 136, -1),
    ):
        q = h*B-e*n
        x, rem = divmod(gap-coeff*B**2-2*n*(11+15*b)*B+15*e*n*n, 30*q)
        if rem:
            raise ValueError("Nonintegral starting point.")
        for shift in (-1, 0, 1):
            yield sample(h, n, e, b, b-h, coeff, x+shift, gap+30*q*shift)


CASES = tuple(controls())


def check_streams(pair, reports, evaluations, *pins):
    PARENT["check_prefix"](pair, reports, evaluations, *pins)
    # Two long evaluations in the parent have indented continuation lines.
    records = [line for line in pair[1].splitlines() if not line.startswith(b" ")]
    count = sum(line.startswith(b"'") and b" axioms" in line for line in records)
    if (count, len(records)-count) != (reports, evaluations):
        raise ValueError("Unexpected transcript inventory.")


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "ThreeRangeSize.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_streams(
        suffix, 7, 25, 27096,
        "a2b15f79a2f8a26ab7171bac543019adea1aea90ef0d45380cd783390f8930c5",
        889, "52f0c5ce822328cf0f5fb50eaba5d019ce8b6adaee099942276a2e64f84cf184",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = PARENT["replay"]()
    check_streams(
        parent, 1486, 3493, 6883645,
        "a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a",
        171295, "47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    check_streams(
        result, 1493, 3518, 6910741,
        "f76f3391e8314a97e553db9218a3042824f02f236016c415c70e24a181fd08c2",
        172184, "671157935b9cd9b6d9a1d5a45b82d1fe8a1a121575710df28533194a0abf9e0d",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "ThreeRangeSize.lean", *parent) != suffix:
        raise ValueError("Inconsistent residue size stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=5400)
