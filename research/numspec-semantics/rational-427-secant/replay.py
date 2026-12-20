"""Replay the six exact center gaps through two fifths."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-penultimate-verdict/replay.py"))
FAMILY = PARENT["FAMILY"]
PRODUCER = PARENT["PRODUCER"]
CLASSIFICATION = PARENT["CLASSIFICATION"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = (
    "sec427_limits", "sec427_grid", "sec427_neighbor", "sec427_fixed",
    "sec427_sum", "sec427_center",
)
PUBLIC = ("compactDyadic_427_gap",)
REPORTS = PRODUCER["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

N, C, GAP = 10**32, F(2, 5), F(1, 2**219)
ROWS = (
    (3, 1, 86538280975580460475508272153668, F(11, 6)),
    (5, 1, 51922968585348276285304963292200, F(131, 20)),
    (6, 2, 86538280975580460475508272153668, F(11, 12)),
    (7, 2, 74175669407640394693292804703144, F(23, 28)),
    (9, 2, 57692187317053640317005514769112, F(25, 36)),
    (11, 4, 94405397427905956882372660531274, F(1, 11)),
)


def constants(k, q, n, margin, r, limit, top, h):
    radius = C/r
    cap = 5*radius - F(1, 11)
    if not (CLASSIFICATION["compact"](r, 33) and q.bit_count() == 1
            and q*radius // 1 == n and F(N, 2*q) < top-h < top <= radius < top+h
            and 5*(radius-top) + 3*h - limit == margin >= F(1, 11)
            and max(4*top+2*limit, 2*top, 5*top-3*h+limit) <= cap
            and 1-r*cap/2 == r/22 and r/(22*N) > GAP):
        raise ValueError(f"Unexpected floor or margin at step {k}.")
    return (
        f"let r : ℚ := {k}/2^109\n  let R := (2/5)/r\n  let q : ℚ := {q}\n"
        f"  let S : ℚ := {n}/q\n  let h := 1/q\n  let L : ℚ := {limit}\n"
        "  let K := 2/r - 1/11\n"
        f"  decide (r = {r} ∧ R = {radius} ∧ S = {top} ∧ h = {h} ∧ K = {cap} ∧\n"
        f"    {n} ≤ q*R ∧ q*R < {n}+1 ∧ 10^32/(2*q) < S-h ∧\n"
        f"    5*(R-S)+3*h-L = {margin} ∧ 4*S+2*L ≤ K ∧ 2*S ≤ K ∧ 5*S-3*h+L ≤ K ∧\n"
        f"    1-r*K/2 = r/22 ∧ r/(22*10^32) > 1/2^219 ∧ (1/2^219 : ℚ) = {GAP})",
        "true",
    )


def field(r, top, h, x, expected):
    flags = (CLASSIFICATION["compact"](x, 32), r*abs(x) <= C,
             abs(x) == top or abs(x) <= top-h)
    if flags != expected:
        raise ValueError(f"Unexpected field boundary at {x}.")
    return (
        f"let x : ℚ := {x}\n  let S : ℚ := {top}\n  let h : ℚ := {h}\n"
        "  let fits := decide (x.num.natAbs < 10^32 ∧ x.den < 10^32 ∧ x.den = 2^x.den.log2)\n"
        f"  decide ((fits, decide ({r}*|x| ≤ 2/5), decide (|x| = S ∨ |x| ≤ S-h)) = "
        f"{str(flags).lower()})",
        "true",
    )


def comparison(r, limit, top, u, v, index):
    small = [abs(x) < limit for x in u+v]
    s, t = u[1], v[1]
    if not (all(CLASSIFICATION["compact"](x, 32) and r*abs(x) <= C for x in u+v)
            and all(x <= y for x, y in zip(u, v, strict=True)) and s < t
            and small == [i == index for i in range(6)]):
        raise ValueError(f"Unexpected hypotheses at {u}, {v}.")
    a, _, d = u if index < 3 else v
    delta = t-s
    m = min(abs(s), abs(t))

    def increment(y):
        x0, x1 = max(abs(s), abs(y)), max(abs(t), abs(y))
        value = x1*(t-y) - x0*(s-y)
        if value > delta*(top+m+abs(y)):
            raise ValueError("Neighbor bound failed.")
        if (abs(y) == top or m == top) and not (x0 == x1 == top and value == delta*top):
            raise ValueError("Expected constant speed.")
        return value

    left, right = increment(a), increment(d)
    fixed = delta - r*(left+right)/2
    gap = FAMILY["update"](r, v) - FAMILY["update"](r, u)
    if not gap >= fixed >= delta*r/22 > GAP:
        raise ValueError(f"Unexpected update gap at {u}, {v}.")

    def triple(w):
        return "(" + ", ".join(map(str, w)) + ")"

    return (
        f"let r : ℚ := {r}\n  let L : ℚ := {limit}\n"
        f"  let u : Triple ℚ := {triple(u)}\n  let v : Triple ℚ := {triple(v)}\n"
        f"  let a : ℚ := {a}\n  let d : ℚ := {d}\n"
        "  let s := u.2.1\n  let t := v.2.1\n"
        "  let xs := [u.1, s, u.2.2, v.1, t, v.2.2]\n"
        "  let compact := xs.all fun x =>\n"
        "    decide (x.num.natAbs < 10^32 ∧ x.den < 10^32 ∧ x.den = 2^x.den.log2)\n"
        "  let inc := fun y => threeG t y - threeG s y\n"
        "  let update := H Paper.localFlux r\n"
        "  compact && decide (inBox r (2/5) u ∧ inBox r (2/5) v ∧ ordered u v ∧ s < t ∧\n"
        f"    xs.map (fun x => decide (|x| < L)) = {str(small).lower()} ∧\n"
        f"    t-s = {delta} ∧ inc a = {left} ∧ inc d = {right} ∧\n"
        f"    update (a,t,d) - update (a,s,d) = {fixed} ∧ update v - update u = {gap} ∧\n"
        "    1/2^219 ≤ update v - update u)",
        "true",
    )


def controls():
    for k, q, n, margin in ROWS:
        r, limit = F(k, 2**109), F(5, 2 if k == 3 else 4)
        top, h = F(n, q), F(1, q)
        yield constants(k, q, n, margin, r, limit, top, h)
        yield field(r, top, h, top-h/2, (False, True, False))
        yield field(r, top, h, top-3*h/2, (False, True, True))
        yield field(r, top, h, top+h, (True, False, False))

        low = top-h
        near = -limit + F(1, 2**104)
        for u, v, index in (
            ((near, low, -low), (limit, top, -low), 0),
            ((-top, low, near), (-top, top, limit), 2),
            ((-top, limit-h, low), (-low, limit, top), 1),
            ((near, -top, -low), (limit, top, -low), 0),
        ):
            yield comparison(r, limit, top, u, v, index)
            yield comparison(r, limit, top, tuple(-x for x in v), tuple(-x for x in u), index+3)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "Secant427.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 7, 72, 89305,
        "eaf5a712a67c1528880c334edf60dcf9e2590beca8fde71ef9dc6b305346ccf7",
        1088, "115a6ae0442ec4e18114681d045eab052452372a7358e44e5af30a257d27998f",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    prefix = PARENT["replay"]()
    check_prefix(
        prefix, 1132, 2088, 3732746,
        "6ea66cf8a12c2da285afac3a4f6b410e75bf29429423b706faaf87d3df45b5d3",
        126799, "d57f8b7d65067950198ec883950ce18b379f80e8ec2fdef3a95360216d286db3",
    )
    suffix = stage()
    result = assemble(prefix, suffix)
    check_prefix(
        result, 1139, 2160, 3822051,
        "870015b70384c2ad81bec7ff01ab33dedc4490608a9039af89f283ad20864cff",
        127887, "42c8e8b6ad2ffb3ed4e207d315a2cab076116ba1be35bba310d4d4063530074f",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "Secant427.lean", *prefix) != suffix:
        raise ValueError("Inconsistent exact center gap stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
