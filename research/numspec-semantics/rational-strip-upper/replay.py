"""Join the closed-box correction bounds and check rounded verdicts."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
VERDICT = run_path(str(HERE.parent / "rational-verdict-sharp/replay.py"))
SHARP = VERDICT["SHARP"]
FAMILY = VERDICT["FAMILY"]
ROUNDING = VERDICT["ROUNDING"]
assemble = VERDICT["assemble"]
check_inventory = VERDICT["check_inventory"]
check_prefix = VERDICT["check_prefix"]
verify = VERDICT["verify"]

PRIVATE = ("stripUpper_oriented", "stripUpper_center")
PUBLIC = ("compactDyadic_strip_rounded_mono", "compactDyadic_strip_rounded_false")
REPORTS = SHARP["MINIMUM"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

N = 10**32
C = F(N, 3*N - 2)
THIRD = F(1, 3)
INTERIOR = (THIRD + C) / 2


def parents():
    prefix = VERDICT["replay"]()
    check_prefix(
        prefix, 922, 1052, 1681225,
        "6901b3ee36408be62040dfdbc5b67de66a1d544561058b3575e5ac2669e22239",
        100639, "f5e7fe2412f916190de925e0e8712394f3b2e3db45a697a7403efca62cbaa878",
    )
    cached = dict(VERDICT, replay=lambda: prefix)
    parts = [prefix]
    for directory, name in (
        ("rational-strip-far", "StripFar.lean"),
        ("rational-strip-quarters", "StripQuarters.lean"),
        ("rational-strip-integer", "StripInteger.lean"),
        ("rational-strip-near", "StripNear.lean"),
    ):
        driver = SHARP["load_driver"](directory, cached)
        parts.append(SHARP["MINIMUM"]["checked_stage"](driver, name, *prefix))
    joint = assemble(*parts)
    check_prefix(
        joint, 943, 1207, 2007447,
        "70f20ceeb8081a09aad3266b2d19ca77cc5eb73e164052ecb7cf165fcdb18cfe",
        103482, "d28d3e7f40dba2e8b845bed5e42739e1caf96c0eb9a5177ba5b0584363398450",
    )
    return joint


def trace(p, r, z):
    # Keep repeated operands and zeroes in evaluation order.
    rn = ROUNDING["Trace"](p).rn
    values = []

    def record(x):
        values.append(rn(x))
        return values[-1]

    update = ROUNDING["update"](record, r, z)
    if len(values) != 23 or (values[9], *values[19:]) != update:
        raise ValueError("Unexpected operation sequence.")
    return values


def control(p, r, u, v):
    u, v = (tuple(map(F, z)) for z in (u, v))
    if not all(FAMILY["fits"](x, 32) and x.denominator.bit_count() == 1 for x in u+v):
        raise ValueError("Expected compact dyadic states.")
    s, t = u[1], v[1]
    mid = u[0], t, u[2]
    b = max(abs(s), abs(t))
    m = max(b, abs(u[0]), abs(u[2]))
    low, center, high = traces = [trace(p, r, z) for z in (u, mid, v)]
    ordered = all(x <= y for x, y in zip(u, v, strict=True))
    drop = high[-1] < low[-1]
    checks = []
    for bound in (THIRD, INTERIOR, C):
        bu, bv = (all(r*abs(x) <= bound for x in z) for z in (u, v))
        valid = r > 0 and bu and bv and ordered
        if valid and not (center[-2]-low[-2] <= t-s and low[-1] <= center[-1] <= high[-1]):
            raise ValueError("Unexpected correction or update order.")
        checks.append((bu, bv, valid and drop))

    def triple(z):
        return "(" + ", ".join(map(str, z)) + ")"

    row = VERDICT["row"]
    flags = (r > 0, ordered, drop, 2*b <= m, 0 <= s+t)
    return (
        f"let p := {p}\n  let w : Witness := ⟨{r}, {triple(u)}, {triple(v)}⟩\n"
        "  let r := w.lam\n  let u := w.u\n  let v := w.v\n"
        "  let mid := (u.1, v.2.1, u.2.2)\n"
        "  let B := max |u.2.1| |v.2.1|\n  let M := max B (max |u.1| |u.2.2|)\n"
        "  let C : ℚ := 10^32/(3*10^32-2)\n"
        "  let face := fun (x y : ℚ) =>\n"
        "    let xx := RN p (x*x)\n    let yy := RN p (y*y)\n"
        "    let total := RN p (xx+yy)\n    let jump := RN p (y-x)\n"
        "    let prod := RN p (max |x| |y| * jump)\n"
        "    [xx, yy, total, RN p (1/4), RN p (RN p (1/4)*total), jump, prod,\n"
        "      RN p (1/2), RN p (RN p (1/2)*prod), evalRounded p x y Paper.localFlux]\n"
        "  let trace : Triple ℚ → List ℚ := fun z =>\n"
        "    let (a,b,c) := z\n"
        "    face b c ++ face a b ++ [center214D p a b c, center214J p r a b c,\n"
        "      HRounded p Paper.localFlux r z]\n"
        "  let flags := (decide (0 < r), decide (ordered u v),\n"
        "    decide (HRounded p Paper.localFlux r v < HRounded p Paper.localFlux r u),\n"
        "    decide (B ≤ M/2), decide (0 ≤ u.2.1 + v.2.1))\n"
        "  let checks := [1/3, (1/3+C)/2, C].map fun c =>\n"
        "    (decide (inBox r c u), decide (inBox r c v), checkRounded p ⟨Paper.localFlux,c⟩ w)\n"
        f"  decide (C = {C} ∧ 1/3 < C ∧ B = {b} ∧ M = {m} ∧ r*M = {r*m}) &&\n"
        f"  decide (flags = {str(flags).lower()}) &&\n"
        f"  decide ([u, mid, v].map trace = {row(map(row, traces))}) &&\n"
        f"  decide (checks = {str(checks).lower()})",
        "true",
    )


def controls():
    reflect = VERDICT["reflect"]
    s, t = F(N-1, 2), F(N, 2)
    for p in (214, 215, 239):
        for ratio in (INTERIOR, C):
            for m, u, v in (
                (t, (-s, s, -s), (-s, t, -s)),
                (4, (-4, -1, 3), (-4, 2, 3)),
                (8, (-8, -1, -3), (-8, 2, -3)),
                (5, (-5, -2, -1), (-3, 2, 5)),
            ):
                yield control(p, ratio/m, u, v)
                yield control(p, ratio/m, reflect(v), reflect(u))
        yield control(p, C/4, (-4, 1, -2), (2, 1, 4))
        yield control(p, C, (1, -1, 0), (1, -1, 0))
        yield control(p, F(1, 10**45+3), (-5, -2, -1), (-3, 2, 4))

    # Isolate the step, order and two box guards.
    yield control(214, F(0), (-1, 0, 0), (1, 0, 0))
    yield control(214, F(-1, 3), (-1, 0, 0), (1, 0, 0))
    yield control(214, F(1, 5), (0, 1, 0), (0, 0, 0))
    yield control(214, F(1), (0, -2, 0), (0, 0, 0))
    yield control(214, F(1), (0, 0, 0), (0, 2, 0))


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "StripUpper.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 4, 62, 201621,
        "778d4cfd01ed9d7c2b46326810009929ff1e779855f141b57def24fba1d58985",
        747, "032156f55a17fbe738c7f22148011abb6e5bc4019f407d188649d3c9e5c2ffb3",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    result = assemble(parents(), stage())
    check_prefix(
        result, 947, 1269, 2209068,
        "dcaab791e306cf3a2025e491043aa820fb8bd91cf14ac409b34602dc8d904591",
        104229, "d186b85f9159cd8721e4e4bdb7604e47add05e1e73dce691dc33c01688a3d4a6",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
