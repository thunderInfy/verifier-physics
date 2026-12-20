"""Replay compact 427-bit update arithmetic through thirteen thirty-seconds."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-427-verdict/replay.py"))
FAMILY = PARENT["FAMILY"]
CLASSIFICATION = PARENT["CLASSIFICATION"]
ROUNDING = CLASSIFICATION["ROUNDING"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = tuple("wideArith427" + name for name in ("Box", "Faces", "Update", "Exact"))
PUBLIC = tuple("compactDyadic_427_wide_" + name for name in ("localize", "error", "eleven"))
REPORTS = PARENT["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B, N = 2**106, 10**32
BASE, CAP, UNIT = F(2, 5), F(13, 32), F(1, 2**323)


def largest(k):
    den = 1
    while 13*B*(2*den) // (4*k) < N:
        den *= 2
    return F(13*B*den // (4*k), den)


def control(k, states, *, correction=0, final=0, region="band"):
    r = F(k, 8*B)
    a, b, d = u = tuple(map(F, states))
    compact = CLASSIFICATION["compact"]
    if not compact(r, 33) or not all(compact(x, 32) for x in u):
        raise ValueError("Expected compact dyadic inputs.")
    radius = r * max(map(abs, u))
    if region != ("outside" if radius > CAP else "band" if radius > BASE else "inner"):
        raise ValueError("Unexpected guard region.")
    if region == "band" and (radius == CAP) != (k in (4, 8, 13)):
        raise ValueError("Unexpected boundary equality.")

    right, left = FAMILY["flux"](b, d), FAMILY["flux"](a, b)
    diff = right - left
    prod = r * diff
    h = FAMILY["update"](r, u)
    fr, fl, z, change, result = ROUNDING["update"](ROUNDING["Trace"](427).rn, r, u)
    error = result - h
    if not ((fr, fl, z) == (right, left, diff)
            and change - prod == correction * UNIT
            and result - (b - change) == final * UNIT
            and error == (final - correction) * UNIT):
        raise ValueError(f"Unexpected rounded operations at step {k} for {u}.")
    small = min(map(abs, u)) < F(5, 4)
    if k >= 4 and radius <= CAP:
        if abs(error) > F(1, 2**300) or (error and (k not in (5, 6, 7, 9, 11) or not small)):
            raise ValueError("Unexpected loss location or size.")
        if k == 11 and (change != prod or abs(prod) >= B//4 or (error and abs(h) <= B//4)):
            raise ValueError("Unexpected correction or update at step eleven.")

    return (
        f"let wideArith427Step : ℚ := {r}\n"
        "  let r := wideArith427Step\n"
        f"  let u : Triple ℚ := ({a}, {b}, {d})\n"
        "  let f := Paper.localFlux\n"
        "  let x := evalRounded 427 u.2.1 u.2.2 f\n"
        "  let y := evalRounded 427 u.1 u.2.1 f\n"
        "  let z := RN 427 (x-y)\n"
        "  let c := RN 427 (r*z)\n"
        "  let h := H f r u\n"
        "  let t := HRounded 427 f r u\n"
        f"  decide (decide (4/2^109 ≤ r) = {str(k >= 4).lower()} ∧\n"
        f"    decide (inBox r (2/5) u) = {str(radius <= BASE).lower()} ∧\n"
        f"    decide (inBox r (13/32) u) = {str(radius <= CAP).lower()} ∧\n"
        f"    r * max |u.1| (max |u.2.1| |u.2.2|) = {radius} ∧\n"
        "    decide (|u.1| < 5/4 ∨ |u.2.1| < 5/4 ∨ |u.2.2| < 5/4) = "
        f"{str(small).lower()} ∧\n"
        f"    eval u.2.1 u.2.2 f = {right} ∧ eval u.1 u.2.1 f = {left} ∧\n"
        f"    x = {fr} ∧ y = {fl} ∧ x-y = {diff} ∧ z = {z} ∧\n"
        f"    r*z = {prod} ∧ c = {change} ∧ c-r*z = {correction * UNIT} ∧\n"
        f"    h = {h} ∧ t = {result} ∧ t-(u.2.1-c) = {final * UNIT} ∧ t-h = {error} ∧\n"
        f"    decide (2^104 < |h|) = {str(abs(h) > B//4).lower()} ∧\n"
        "    (4/2^109 ≤ r ∧ inBox r (13/32) u → |t-h| ≤ 1/2^300) ∧\n"
        "    (r = 11/2^109 ∧ inBox r (13/32) u →\n"
        "      c = r*z ∧ |c| < 2^104 ∧ (t ≠ h → 2^104 < |h|)))",
        "true",
    )


def controls():
    e = F(1, B)
    losses = {5: 1, 7: -1, 9: 1, 11: -1}
    for k in range(4, 15):
        s = largest(k)
        yield control(k, (s, s, e), final=losses.get(k, 0))
        if k in losses:
            yield control(k, (-e, -s, -s), final=-losses[k])
    s = largest(5)
    yield control(5, (-s, s, e), correction=-1)
    for k, delta in ((7, -1), (9, 1)):
        s = largest(k)
        yield control(k, (e, s, -s), correction=delta)

    for k in (5, 6, 7, 9, 11):
        s = largest(k)
        yield control(k, (-s, s, -s))
    s = largest(6)
    for x in (F(5, 4) - 2*e, F(5, 4), F(5, 4) + 2*e):
        yield control(6, (x, s, -s))
        yield control(6, (-s, -x, s))
        yield control(6, (-s, s, x))

    if largest(11) != F(95880481762716987458659733352075, 4):
        raise ValueError("Unexpected compact endpoint at step eleven.")
    for x in (B//4, -B//4):
        yield control(11, (x, x, x), region="inner")
        yield control(13, (x, x, x))
    for k in (4, 8, 13):
        yield control(k, (0, 0, -largest(k)-1), region="outside")
    s = largest(3)
    yield control(3, (s, s, e), final=-1)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "WideArithmetic427.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 7, 40, 109482,
        "2c14698c3f2a06b8880b16a8ddfcaaa19130570fe00075e83c397bb8494f048b",
        952, "07e717833aba6f8f35fe641e2a118cff98311034d4bf33b9c4feca01316d188d",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = PARENT["replay"]()
    check_prefix(
        parent, 1244, 2388, 4323123,
        "2f441083a49f7a26cc7b692ca7630916708a168460fc37ea88f5dba168fb4d3c",
        139459, "49c98a965086ec072532bcccfbf5fc46004e30dac7a6eab422c97713f16708bb",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    check_prefix(
        result, 1251, 2428, 4432605,
        "cdd35f0a281bac096e271ad0655e6cbde3e71cca7057eb892ef7831600c25604",
        140411, "719bdfbd7af870812e5432892eeb5b68efc1507b3d26de26b1b126593d7fe060",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "WideArithmetic427.lean", *parent) != suffix:
        raise ValueError("Inconsistent wide arithmetic stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
