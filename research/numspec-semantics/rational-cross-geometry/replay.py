"""Replay the common magnitude bound for mixed rational corrections."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-penultimate-verdict/replay.py"))
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PRIVATE = (
    "crossGeom_secant", "crossGeom_sharp", "crossGeom_center",
    "crossGeom_correction", "crossGeom_positive",
)
PUBLIC = ("compactDyadic_cross_geometry",)
REPORTS = PARENT["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B, R = F(2**106), F(3, 2**109)
M = 28*B/25


def correction(r, w):
    a, b, d = w
    left = max(abs(a), abs(b)) * (b-a)
    right = max(abs(b), abs(d)) * (b-d)
    return r * (d*d - a*a + 2*(left + right)) / 4


def control(u, v, *, r=R, failed=()):
    u, v = (tuple(map(F, w)) for w in (u, v))
    c, f = correction(r, u), correction(r, v)
    h, k = u[1]-c, v[1]-f
    low, high = abs(c) <= B/2, abs(f) <= B/2
    guards = {
        "step": r == R,
        "bu": all(r*abs(x) <= F(21, 50) for x in u),
        "bv": all(r*abs(x) <= F(21, 50) for x in v),
        "ord": all(x <= y for x, y in zip(u, v, strict=True)),
        "lt": u[1] < v[1],
        "small": min(map(abs, (u[0], u[2], v[0], v[2]))) < F(5, 4),
        "eq": h == k,
        "mixed": low != high,
    }
    if tuple(name for name, passed in guards.items() if not passed) != failed:
        raise ValueError(f"Unexpected guards for {u}, {v} at {r}: {guards}")
    bounds = B/2 < abs(h), abs(h) < B
    if not failed:
        cu, cv, out = F(49923, 100000), F(175769, 300000), F(53277, 100000)
        target = (cu, cv, out) if h > 0 else (-cv, -cu, -out)
        if (c/B, f/B, h/B) != target or not all(bounds):
            raise ValueError("Unexpected crossing or common output.")

    flags = tuple(guards.values())

    def triple(w):
        return "(" + ", ".join(map(str, w)) + ")"

    return (
        f"let r : ℚ := {r}\n  let u : Triple ℚ := {triple(u)}\n"
        f"  let v : Triple ℚ := {triple(v)}\n"
        "  let h := H Paper.localFlux r u\n  let k := H Paper.localFlux r v\n"
        "  let c := u.2.1 - h\n  let f := v.2.1 - k\n"
        "  let guards := (decide (r = 3/2^109), decide (inBox r (21/50) u),\n"
        "    decide (inBox r (21/50) v), decide (ordered u v))\n"
        "  let geometry := (decide (u.2.1 < v.2.1),\n"
        "    decide ((|u.1| < 5/4 ∨ |u.2.2| < 5/4) ∨ (|v.1| < 5/4 ∨ |v.2.2| < 5/4)),\n"
        "    decide (h = k), decide ((|c| ≤ 2^105) ↔ ¬ (|f| ≤ 2^105)))\n"
        f"  decide (guards = {str(flags[:4]).lower()}) &&\n"
        f"    decide (geometry = {str(flags[4:]).lower()}) &&\n"
        f"    decide (h = {h} ∧ k = {k} ∧ c = {c} ∧ f = {f}) &&\n"
        f"    decide ((decide (|c| ≤ 2^105), decide (|f| ≤ 2^105)) = {str((low, high)).lower()}) &&\n"
        f"    decide ((decide (2^105 < |h|), decide (|h| < 2^106)) = {str(bounds).lower()})",
        "true",
    )


def controls():
    s, t = 129*B/125, 839*B/750
    u, v = (-s, s, 0), (-s, t, 0)
    yield control(u, v)
    yield control((0, -t, s), (0, -s, s))
    yield control(u, v, r=R/2, failed=("step", "eq", "mixed"))
    yield control(u, u, failed=("lt", "mixed"))
    yield control(u, (-s, t-1, 0), failed=("eq",))
    yield control((-s, s, 1), v, failed=("ord", "eq"))
    for d in (1, F(5, 4)):
        yield control((-s, s, d), (-s, t, d), failed=("eq",) if d == 1 else ("small", "eq"))
    for b in (M, M+1):
        yield control(u, (-s, b, 0), failed=("eq",) if b == M else ("bv", "eq"))
        yield control((0, -b, s), (0, -s, s), failed=("eq",) if b == M else ("bu", "eq"))

    # A second exact tie has both corrections above the threshold.
    x = 26*B/25
    yield control((-x, x, 0), (-x, 83*B/75, 0), failed=("mixed",))

    # At center B these neighbors give exactly B/2 for both correction and output.
    def around(b):
        return (-B/3, b, -B/3)

    yield control(around(B-1), around(B), failed=("small", "eq", "mixed"))
    yield control(around(B), around(B+1), failed=("small", "eq"))
    for b in (B-1, B, B+1):
        yield control((b, b, b), (b, b, b), failed=("lt", "small", "mixed"))


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "CrossGeometry.lean").read_text(encoding="utf-8")
    suffix = PARENT["FAMILY"]["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 6, 18, 31377,
        "b27f2382e4daad1b63702b693abf93a68f9a0503905341c61a8156ee1f448733",
        743, "8a27bedb0eb11dc2bb84f354000fe9d2dcabb97da6fb3fcbc3d12fb7c7165248",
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
        result, 1138, 2106, 3764123,
        "1161377688bb737432cb49b7f286dcec2381070e8735855cf6a997fef81be133",
        127542, "def4c6c4fbbbea4e85e8a1fba02825d4ddc31f93752ddf0e1159fc9aae0d3475",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "CrossGeometry.lean", *parent) != suffix:
        raise ValueError("Inconsistent cross geometry stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
