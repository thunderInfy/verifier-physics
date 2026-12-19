"""Compare scaled integer center corrections at the closed compact CFL bound."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
VERDICT = run_path(str(HERE.parent / "rational-verdict-sharp/replay.py"))
assemble = VERDICT["assemble"]
check_inventory = VERDICT["check_inventory"]
check_prefix = VERDICT["check_prefix"]
verify = VERDICT["verify"]

PRIVATE = ("stripInt_increment", "stripInt_product", "stripInt_binade", "stripInt_compare")
PUBLIC = ("strip214_integer",)
REPORTS = VERDICT["SHARP"]["MINIMUM"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

N = 10**32
C = F(N, 3*N-2)


def control(p, t, h, i, k, *, step=None, edge=None):
    s = t-h
    a, c = i-s, k-s
    rn = VERDICT["ROUNDING"]["Trace"](p).rn

    def endpoint(b):
        right = F((b-c)**2 + 2*b*b, 4)
        left = F((a+b)**2 - 2*b*b, 4)
        return right, left, rn(right), rn(left), rn(rn(right)-rn(left))

    low, high = endpoint(s), endpoint(t)
    dx, dy = low[-1], high[-1]
    if edge is None:
        r = C/t if step is None else step
    else:
        # Place the lower product, midpoint or upper product on a binade boundary.
        power = 2**105
        r = power / (dx, (dx+dy)/2, dy)[edge]
        if not r*dx <= power <= r*dy or not dx < dy:
            raise ValueError("Missed the product boundary.")
    if not (p >= 214 and all(type(z) is int for z in (a, s, t, c))
            and 10**28 < t <= 102*N//100 and 99*t < 100*s < 100*t
            and max(abs(a), abs(c)) <= s and 100*max(a, c) < -99*t
            and 0 < r*t <= C and t <= N*h):
        raise ValueError("Invalid scaled integer example.")
    delta = high[0]-high[1] - (low[0]-low[1])
    if delta != 3*t*h - 2*h*h - F(h*(i+k), 2):
        raise ValueError("Incorrect exact increment.")
    if rn(r*dy)-rn(r*dx) > h:
        raise ValueError("Excess rounded rise.")

    def row(values):
        d = values[-1]
        return "[" + ", ".join(map(str, (*values, r*d, rn(r*d)))) + "]"

    return (
        f"let p := {p}\n  let r : ℚ := {r}\n"
        f"  let a : ℚ := {a}\n  let s : ℚ := {s}\n  let t : ℚ := {t}\n  let c : ℚ := {c}\n"
        "  let trace := fun b : ℚ =>\n"
        "    let R := eval b c Paper.localFlux\n"
        "    let L := eval a b Paper.localFlux\n"
        "    let D := RN p (RN p R - RN p L)\n"
        "    [R, L, RN p R, RN p L, D, r*D, center214GridStep p r a b c]\n"
        "  let flux := fun b : ℚ => eval b c Paper.localFlux - eval a b Paper.localFlux\n"
        f"  decide (t-s = {h} ∧ (a+s)+(c+s) = {i+k} ∧ flux t - flux s = {delta}) &&\n"
        f"  decide (0 < r ∧ r*t ≤ {C} ∧ t ≤ 10^32*(t-s)) &&\n"
        f"  decide (trace s = {row(low)} ∧ trace t = {row(high)}) &&\n"
        "  decide (center214GridStep p r a t c - center214GridStep p r a s c ≤ t-s)",
        "true",
    )


def controls():
    for p in (214, 215, 239):
        for i, k in ((0, 0), (1, 2), (3, 1), (6, 7)):
            yield control(p, N, 1, i, k)
        yield control(p, 102*N//100, 2, 0, 0)
        yield control(p, N+1, 3, 3, 5)
        yield control(p, 10**28+1, 1, 0, 1)
        for offset in (-1, 0, 1):
            yield control(p, 65*N//100+offset, 1, 2, 2)
        yield control(p, N, 1, 1, 0, step=F(33, 100*N))
        yield control(p, N, 1, 0, 2, step=F(1, 10**100+3))
        for edge in range(3):
            yield control(p, 64*N//100, 1, 4, 3, edge=edge)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "StripInteger.lean").read_text(encoding="utf-8")
    suffix = VERDICT["FAMILY"]["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 5, 45, 98920,
        "ca76f0fea9ff88c13a79c4a2ec54bbc4f0774653a142df83d2fb6d98d65ab2bc",
        753, "3f3d295ce17554cb5a5568c671fed5e2867f2306c9fce9c4b4e4293aa823492c",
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
        result, 927, 1097, 1780145,
        "dd228330c5b1aef8d38dde00e6c741f6dd24dd7cd9813fe0a68eb8059b8f5626",
        101392, "3adf48cfb25d7bcb8ebd80ce26de33641369e56b46571d898d9e6d84711c7131",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
