"""Replay compact local arithmetic through two fifths at 427 bits."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-penultimate-verdict/replay.py"))
FAMILY = PARENT["FAMILY"]
ROUNDING = PARENT["ROUNDING"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = tuple("arith427" + name for name in (
    "Box", "Flux", "Fixed", "Guard", "Exact", "Large", "Grid", "Steps",
))
PUBLIC = ("compactDyadic_427_faces", "compactDyadic_427_localize", "compactDyadic_427_error")
REPORTS = PARENT["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B, N = 2**106, 10**32
UNIT = F(1, 2**323)


def control(k, states, *, correction=0, final=0, outside=False):
    r = F(k, 8*B)
    a, b, d = u = tuple(map(F, states))
    compact = PARENT["CLASSIFICATION"]["compact"]
    if not compact(r, 33) or not all(compact(x, 32) for x in u):
        raise ValueError("Expected compact inputs.")
    inside = r * max(map(abs, u)) <= F(2, 5)
    if inside == outside:
        raise ValueError("Unexpected box membership.")

    right, left = FAMILY["flux"](b, d), FAMILY["flux"](a, b)
    diff = right - left
    prod = r * diff
    h = b - prod
    rn = ROUNDING["Trace"](427).rn
    change = rn(prod)
    result = rn(b - change)
    error = result - h
    if not (ROUNDING["update"](rn, r, u) == (right, left, diff, change, result)
            and change - prod == correction * UNIT
            and result - (b - change) == final * UNIT
            and error == (final - correction) * UNIT):
        raise ValueError(f"Unexpected rounding at step {k} for {u}.")
    if k > 2 and inside and error:
        limit = F(5, 2) if k == 3 else F(5, 4)
        if not (k in (3, 5, 6, 7, 9, 11) and min(map(abs, u)) < limit
                and abs(error) <= F(1, 2**300)):
            raise ValueError("Unexpected loss location or size.")

    return (
        f"let r : ℚ := {r}\n"
        f"  let u : Triple ℚ := ({a}, {b}, {d})\n"
        "  let f := Paper.localFlux\n"
        "  let x := evalRounded 427 u.2.1 u.2.2 f\n"
        "  let y := evalRounded 427 u.1 u.2.1 f\n"
        "  let z := RN 427 (x-y)\n"
        "  let h := H f r u\n"
        "  let t := HRounded 427 f r u\n"
        f"  decide (decide (2/2^109 < r) = {str(k > 2).lower()} ∧\n"
        f"    decide (inBox r (2/5) u) = {str(inside).lower()} ∧\n"
        f"    eval u.2.1 u.2.2 f = {right} ∧ eval u.1 u.2.1 f = {left} ∧\n"
        f"    x = {right} ∧ y = {left} ∧ x-y = {diff} ∧ z = {diff} ∧\n"
        f"    r*z = {prod} ∧ RN 427 (r*z) = {change} ∧\n"
        f"    h = {h} ∧ t = {result} ∧ t-h = {error})",
        "true",
    )


def largest(k):
    # Finest grid whose rounded-down box radius fits the numerator budget.
    den = 1
    while 16*B*(2*den) // (5*k) < N:
        den *= 2
    return F(16*B*den // (5*k), den)


def controls():
    e = F(1, B)
    losses = {3: -1, 5: 1, 7: -1, 9: 1, 11: -1}
    for k in range(3, 14):
        s = largest(k)
        yield control(k, (s, s, e), final=losses.get(k, 0))
        if k in losses:
            yield control(k, (-e, -s, -s), final=-losses[k])
    for k, delta in ((3, 1), (5, -1)):
        s = largest(k)
        yield control(k, (-s, s, e), correction=delta)
    s = largest(7)
    yield control(7, (e, s, -s), correction=-1)

    # Coarse triples, a fine center, both threshold equalities and signed powers.
    for k in (3, 6):
        s = largest(k)
        limit = F(5, 2) if k == 3 else F(5, 4)
        yield control(k, (-s, s, limit))
        yield control(k, (F(5, 4), e, -s))
        yield control(k, (-s, s, -s))
    for k, x in ((3, B), (6, B//2), (11, B//4)):
        yield control(k, (x, x, x))
        yield control(k, (-x, -x, -x))

    yield control(2, (0, 0, 0))
    yield control(4, (B, B, B), outside=True)
    yield control(3, (largest(3) + 1, 0, 0), outside=True)
    yield control(13, (0, 0, -largest(13) - 1), outside=True)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "Arithmetic427.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 11, 35, 79417,
        "29bc07643c881365fd9a65e9570d24815110ab1a7e9a929dbc22801304ff0016",
        1316, "ec2b2c2613b3bec164b0c70db7c7ae1134a5d83b9ecf3fe099cc98ce998c65c5",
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
        result, 1143, 2123, 3812163,
        "7f6a2f39a1e945dabbbaab7c6e953e2c34b999f54c8c328ee05d1b545572e578",
        128115, "e240fa4bdba122a2502341e18cbcaacf8943e85be2617bbdc6699c788716be26",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "Arithmetic427.lean", *parent) != suffix:
        raise ValueError("Inconsistent 427-bit arithmetic stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
