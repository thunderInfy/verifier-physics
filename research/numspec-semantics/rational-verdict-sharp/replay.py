"""Check full-box verdict equivalence and compare exact and rounded local updates."""

from fractions import Fraction as F
from functools import cache
from pathlib import Path
from runpy import run_path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
BOUNDS = run_path(str(HERE.parent / "rational-center-bounds/replay.py"))
OUTER = BOUNDS["OUTER"]
SHARP = BOUNDS["SHARP"]
FAMILY = BOUNDS["FAMILY"]
ROUNDING = BOUNDS["ROUNDING"]
assemble = BOUNDS["assemble"]
check_inventory = BOUNDS["check_inventory"]
check_prefix = BOUNDS["check_prefix"]
verify = BOUNDS["verify"]

PRIVATE = ("verdict214_reflect", "verdict214_oriented", "verdict214_center")
PUBLIC = ("compactDyadic_rounded_mono_214", "compactDyadic_true_verdict_214",
          "compactDyadic_verdict_iff", "compactDyadic_states_verdict_iff")
REPORTS = SHARP["MINIMUM"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)


def parents():
    load = SHARP["load_driver"]
    checked = SHARP["MINIMUM"]["checked_stage"]
    with patch.dict(OUTER, replay=cache(OUTER["replay"])):
        bounds = BOUNDS["replay"]()
        outer = OUTER["replay"]()
        point = checked(load("rational-outer-pointwise", OUTER), "OuterPointwise.lean", *outer)
        check_prefix(
            point, 9, 20, 30072,
            "cd64e51560e269006b09cada6463f212437d3d54b47a49a89101337ce08eb27d",
            989, "8ad05190cac2b53e839509efdc5caa76bc790e392f46589a6d804097e9faa252",
        )
        if OUTER["replay"].cache_info().misses != 1:
            raise ValueError("Repeated outer replay.")

    cached = dict(BOUNDS, replay=lambda: bounds)
    near = checked(load("rational-center-near", cached), "CenterNear.lean", *bounds)
    far = checked(load("rational-center-far", cached), "CenterFar.lean", *bounds)
    check_inventory(near[0], 5, 30)
    check_inventory(far[0], 7, 36)
    prefix = assemble(bounds, point, near, far)
    check_prefix(
        prefix, 915, 1003, 1564579,
        "9c416ed19d8fc1d96ea93ffbdb657aefee968e98387a20ffee0ef662894f3879",
        99644, "4855cb7eaea38393f98c731a72d6a2d47d23c63cc11a5ce172669e849be6c5c1",
    )
    return prefix


def reflect(z):
    a, b, c = z
    return -c, -b, -a


def row(values):
    return "[" + ", ".join(map(str, values)) + "]"


def control(p, r, u, v, *, point=False):
    u, v = (tuple(map(F, z)) for z in (u, v))
    if not all(FAMILY["fits"](x, 32) and x.denominator.bit_count() == 1 for x in u+v):
        raise ValueError("Expected compact dyadic states.")
    rn = ROUNDING["Trace"](p).rn
    mid = u[0], v[1], u[2]
    states = u, mid, v

    def values(z):
        return (FAMILY["update"](r, z), *ROUNDING["update"](rn, r, z))

    traces = [values(z) for z in states]
    for z, (h, right, left, diff, j, g) in zip(states, traces, strict=True):
        if values(reflect(z)) != (-h, left, right, -diff, -j, -g):
            raise ValueError("Invalid reflected trace.")

    s, t = u[1], v[1]
    b = max(abs(s), abs(t))
    m = max(b, abs(u[0]), abs(u[2]))
    ordered = all(x <= y for x, y in zip(u, v, strict=True))
    low, center, high = traces
    checks = []
    for bound in (F(1, 5), F(1, 4), F(1, 3)):
        bu, bv = (all(r*abs(x) <= bound for x in z) for z in (u, v))
        valid = r > 0 and bu and bv and ordered
        exact = valid and high[0] < low[0]
        rounded = valid and high[-1] < low[-1]
        if exact or rounded != (point and p == 213):
            raise ValueError("Unexpected verdict.")
        if valid and p >= 214 and not (center[-2]-low[-2] <= t-s
                                       and low[-1] <= center[-1] <= high[-1]):
            raise ValueError("Unexpected center or outer change.")
        checks.append((bu, bv, exact, rounded))

    def triple(z):
        return "(" + ", ".join(map(str, z)) + ")"

    witness = "outerPoint 213" if point else f"⟨{r}, {triple(u)}, {triple(v)}⟩"
    return (
        f"let p := {p}\n  let w : Witness := {witness}\n"
        "  let r := w.lam\n  let u := w.u\n  let v := w.v\n"
        "  let mid := (u.1, v.2.1, u.2.2)\n"
        "  let B := max |u.2.1| |v.2.1|\n  let M := max B (max |u.1| |u.2.2|)\n"
        "  let trace : Triple ℚ → List ℚ := fun z =>\n"
        "    let (a,b,c) := z\n"
        "    [H Paper.localFlux r z, evalRounded p b c Paper.localFlux,\n"
        "      evalRounded p a b Paper.localFlux, center214D p a b c,\n"
        "      center214J p r a b c, HRounded p Paper.localFlux r z]\n"
        "  let checks := ([1/5, 1/4, 1/3] : List ℚ).map fun c =>\n"
        "    let claim : Claim := ⟨Paper.localFlux,c⟩\n"
        "    (decide (inBox r c u), decide (inBox r c v), check claim w, checkRounded p claim w)\n"
        f"  decide (r = {r} ∧ u = {triple(u)} ∧ v = {triple(v)}) &&\n"
        f"  decide (decide (0 < r) = {str(r > 0).lower()} ∧ decide (ordered u v) = {str(ordered).lower()}) &&\n"
        f"  decide (B = {b} ∧ M = {m} ∧ decide (B ≤ M/2) = {str(2*b <= m).lower()} ∧\n"
        f"    decide (0 ≤ u.2.1 + v.2.1) = {str(0 <= s+t).lower()}) &&\n"
        f"  decide ([u, mid, v].map trace = {row(map(row, traces))}) &&\n"
        f"  decide (checks = {str(checks).lower()})",
        "true",
    )


def controls():
    # Fix the very same lower witness on both sides of the precision threshold.
    x = F(9 * 2**103 - 1)
    for p in (213, 214):
        yield control(p, F(1, 2**109), (-x, x, 3), (1-x, x, 3), point=True)

    q = F(1, 2**104)
    top = 10**32 - 1
    for p in (214, 215, 239):
        # Straddle the split by one grid unit and include the exact boundary.
        for t in (2-q, 2, 2+q):
            u, v = (-4, -1, 3), (-4, t, 3)
            yield control(p, F(1, 12), u, v)
            yield control(p, F(1, 12), reflect(v), reflect(u))
        for r, u, v in (
            (F(1, 3*top), (2-top, top-1, 1-top), (2-top, top, 1-top)),
            (F(1, 3*top), (top, -F(1, 2**106), -top), (top, 0, -top)),
            (F(1, 10**45+3), (-5, -2, -1), (-3, 2, 4)),
        ):
            yield control(p, r, u, v)
            yield control(p, r, reflect(v), reflect(u))
        yield control(p, F(1, 16), (-4, 1, -2), (2, 1, 4))
        yield control(p, F(1, 7), (1, -1, 0), (1, -1, 0))

    # Isolate failed guards, including failures with a strict update drop.
    yield control(214, F(0), (-1, 0, 0), (1, 0, 0))
    yield control(214, F(-1, 3), (-1, 0, 0), (1, 0, 0))
    yield control(214, F(1, 5), (0, 1, 0), (0, 0, 0))
    yield control(214, F(1), (0, 0, 0), (0, 2, 0))
    yield control(214, F(1), (0, -2, 0), (0, 0, 0))


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "VerdictSharp.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 7, 49, 116646,
        "6084d3c7c8ff760553edd45d63e32c87e92ab3f3d3acff9a18297d2bc4354bb5",
        995, "890e1c8f316c49332354bc25096ac770592c0b9039e14f23dfa5c50d4d53f21d",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    result = assemble(parents(), stage())
    check_prefix(
        result, 922, 1052, 1681225,
        "6901b3ee36408be62040dfdbc5b67de66a1d544561058b3575e5ac2669e22239",
        100639, "f5e7fe2412f916190de925e0e8712394f3b2e3db45a697a7403efca62cbaa878",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
