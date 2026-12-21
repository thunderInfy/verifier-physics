"""Replay compact verdict agreement through 1,027,000 step-three indices."""

from fractions import Fraction as F
from pathlib import Path
import runpy
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
PRIMARY = runpy.run_path(str(HERE.parent / "rational-seven-next/replay.py"))
PARENT = PRIMARY["PARENT"]
EXTENSION = PRIMARY["EXTENSION"]
FAMILY = PRIMARY["FAMILY"]
ROUNDING = PRIMARY["ROUNDING"]
compact = PRIMARY["compact"]
assemble = PRIMARY["assemble"]
check_inventory = PRIMARY["check_inventory"]
check_prefix = PRIMARY["check_prefix"]
checked_stage = PRIMARY["checked_stage"]
verify = PRIMARY["verify"]
branch = EXTENSION["PRIMARY"]["PRIMARY"]["PRIMARY"]["PRIMARY"]["branch"]

SIBLINGS = (
    (
        "rational-three-range-obstruction", "ThreeRangeObstruction.lean",
        7, 10, 15187,
        "0c2915f9222c7a3c3f94ef199e6fb7d4f61047929b07841053c000f1ebb0c30b",
        793, "9aece91b1eeb447c84608d949f7140b31ece3819c2ff2e5bdde7edea92a50de3",
    ),
    (
        "rational-three-range-size", "ThreeRangeSize.lean",
        7, 25, 27096,
        "a2b15f79a2f8a26ab7171bac543019adea1aea90ef0d45380cd783390f8930c5",
        889, "52f0c5ce822328cf0f5fb50eaba5d019ce8b6adaee099942276a2e64f84cf184",
    ),
    (
        "rational-three-range-endpoint", "ThreeRangeEndpoint.lean",
        4, 16, 20289,
        "4db02fe6474ccfe53294e2cec2295e24821426e55a4b314380e14e28267ddc85",
        595, "316ed492ecc5d43207c26b0ff293da0eea0495d56478664d86e835230a5f731a",
    ),
    (
        "rational-three-range-gap", "ThreeRangeGap.lean",
        7, 22, 58751,
        "5c95c45069eaa7651a3b2311124d0dd6de9dc0ad725b6b286552920b5ed50e8c",
        800, "ac88a4d9c014f8619c19a2934c3a790ac4111fcfa7dccd7e345c072bbcab8fab",
    ),
    (
        "rational-three-range-geometry", "ThreeRangeGeometry.lean",
        9, 62, 110680,
        "f9b15d1bbca889ad8074dab74e4fa164c61c46ed6a3c22e5a23ec0a615e114ff",
        1308, "d61200467427c65c8a4a17cc828153b3509db97abf96a22fd3c76e32519bbd32",
    ),
    (
        "rational-three-range-motion", "ThreeRangeMotion.lean",
        10, 31, 62401,
        "2294e1a77cb3b82d43eba4f14366447ec3062daee97d5c46f1b7e630a3968736",
        1290, "6c49d890adf03439558a868039b81ef5a2cccda30c033444933e5ca661d8364a",
    ),
)


def parents():
    primary = PRIMARY["replay"]()
    check_prefix(
        primary, 1519, 3546, 7084026,
        "0d3d2ff14ec7b158ea579276deb36e122e8bc8783219817611c3889e58532ed8",
        175044, "6d079c0e64540b3692d3a35251852e30b63b9d8040df2b0505db08229d8cbcac",
    )
    prefix = primary[0][:6883645], primary[1][:171295]
    check_prefix(
        prefix, 1486, 3493, 6883645,
        "a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a",
        171295, "47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a",
    )
    loader = branch.__globals__["load_driver"]

    def obstruction(directory, dependency):
        # Only this sibling names its direct parent PRIMARY. Preserve the identity check.
        driver = loader(directory, dependency)
        if driver["PRIMARY"] is not dependency or "PARENT" in driver:
            raise ValueError("Unexpected obstruction dependency.")
        return dict(driver, PARENT=driver["PRIMARY"])

    suffixes = []
    for directory, name, *pins in SIBLINGS:
        if name == "ThreeRangeObstruction.lean":
            with patch.dict(branch.__globals__, load_driver=obstruction):
                _, suffix = branch(directory, name, PARENT, prefix)
        else:
            _, suffix = branch(directory, name, PARENT, prefix)
        if branch.__globals__["load_driver"] is not loader:
            raise ValueError(f"Unrestored sibling loader after {name}.")
        check_prefix(suffix, *pins)
        suffixes.append(suffix)
    joint = assemble(primary, *suffixes)
    check_prefix(
        joint, 1563, 3712, 7378430,
        "d9f6cdb44facf8c57e72ac03038af61ca7d7ee7712c4e8cc71f4496495f79534",
        180719, "c6f61ac659c53d9941dc63e16991c073b622522c840124fbf55084b81927cfe3",
    )
    return joint


PRIVATE = ("threeRVUnit", "threeRVGap", "threeRVPos", "threeRVDrop")
PUBLIC = ("compactDyadic_three_range_signed", "First428.range_lower", "compactDyadic_428_through_range")
REPORTS = PRIMARY["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

B, Q, S, CELL = PRIMARY["B"], PRIMARY["Q"], PRIMARY["S"], PRIMARY["CELL"]
K, R = 1027000, F(3, 8*B)
T = S+K
AT, LIMIT = R*T, R*(T+1)


def compare(p, u, v, gap, exterior):
    if not (compact(R, 33) and all(compact(z, 32) for z in u+v)
            and all(x <= y for x, y in zip(u, v, strict=True)) and u[1] < v[1]):
        raise ValueError("Unexpected compactness or order.")
    lo, hi = (FAMILY["update"](R, z) for z in (u, v))
    a, b = (ROUNDING["update"](ROUNDING["Trace"](p).rn, R, z)[-1] for z in (u, v))
    guards = tuple(R*max(map(abs, z)) for z in (u, v))
    at = max(guards)
    miss = exterior and p == 428
    if (hi-lo != gap*Q or max(abs(a-lo), abs(b-hi)) > Q or
            (b < a) != (gap < 0 and not miss) or (miss and a != b)):
        raise ValueError(f"Unexpected gap at {p} bits for {u}, {v}.")
    tests = []
    for c in sorted({at-CELL, at, AT-CELL, AT, LIMIT-CELL, LIMIT}):
        left, right = (g <= c for g in guards)
        exact = left and right and hi < lo
        rounded = left and right and b < a
        if exact != (at <= c and gap < 0) or rounded != (exact and not miss):
            raise ValueError("Unexpected guard or strict verdict.")
        tests.append(f"probe ({c}) {left} {right} {exact} {rounded}".lower())
    return (
        f"let threeRVP := {p}\n  let p := threeRVP\n  let r := first428Step\n"
        f"  let u : Triple ℚ := {EXTENSION['triple'](u)}\n"
        f"  let v : Triple ℚ := {EXTENSION['triple'](v)}\n"
        "  let w : Witness := ⟨r,u,v⟩\n  let f := Paper.localFlux\n"
        "  let fits := fun (n : ℕ) (z : ℚ) => decide\n"
        "    (z.num.natAbs < n ∧ z.den < n ∧ z.den = 2^z.den.log2)\n"
        "  let fields := [u.1,u.2.1,u.2.2,v.1,v.2.1,v.2.2]\n"
        "  let h := H f r\n  let t := HRounded p f r\n"
        "  let threshold := fun (z : Triple ℚ) => r*max |z.1| (max |z.2.1| |z.2.2|)\n"
        "  let probe := fun (c : ℚ) (l d x y : Bool) => decide (\n"
        "    decide (inBox r c u) = l ∧ decide (inBox r c v) = d ∧\n"
        "    check ⟨f,c⟩ w = x ∧ checkRounded p ⟨f,c⟩ w = y)\n"
        f"  let g : Claim := ⟨f,{at}⟩\n"
        "  let reject := fun (z : Witness) => decide (check g z = false ∧ checkRounded p g z = false)\n"
        "  fits (10^33) r && fields.all (fits (10^32)) &&\n"
        f"  decide (r = {R} ∧ threshold u = {guards[0]} ∧ threshold v = {guards[1]} ∧\n"
        f"    decide (g.bound < r*((first428Lower : ℚ)+1027001)) = {str(at < LIMIT).lower()} ∧\n"
        "    0 < r ∧ ordered u v ∧ ¬ordered v u) &&\n"
        f"  decide (h u = {lo} ∧ h v = {hi} ∧ t u = {a} ∧ t v = {b} ∧\n"
        f"    (h v-h u)*2^323 = {gap} ∧ (t v-t u)*2^323 = {(b-a)/Q}) &&\n"
        "  reject ⟨r,v,u⟩ && reject ⟨r,u,u⟩ && reject ⟨r,v,v⟩ &&\n  "
        + " &&\n  ".join(tests),
        "true",
    )


def examples():
    x = -54086425609737787797192670096048
    yield (F(x, B), S, 1-S), (F(x+5, B), S+1, 1-S), -85
    yield (2-S, S-2, F(-3, 2)), (3-S, S+1, F(-3, 2)), 0
    for b in (2, K, K+1):
        a = b-max(1, 7*b//10)
        for left in (True, False):
            for x in (0, 1):
                if b > K and (x or not left):
                    continue

                def state(i, j, z):
                    center, far = S+i, j-S
                    small = F(z, B)
                    triple = tuple(map(F, (small, center, far) if left else (far, center, small)))
                    # Independent integer calculation with both speeds equal to the center.
                    c, y = center*B, far*B
                    units = 32*B**2*c - 3*((-1 if left else 1)*(z*z-y*y) + 2*c*(2*c-z-y))
                    if not (abs(far) <= center and FAMILY["update"](R, triple) == units*Q):
                        raise ValueError("Unexpected speed or scaled update.")
                    return triple, units

                u, lo = state(a, -a, x)
                v, hi = state(b, -a+(0 if left else max(1, b//8)), x+1)
                if hi-lo >= -2 or max(map(abs, u+v)) != S+b:
                    raise ValueError("Expected a strict drop at the selected guard.")
                yield u, v, hi-lo
    # The exterior pairOne misses a one-unit drop at 428 bits.
    far = -86538278959466910531444358821120
    yield ((F(-72682791502051716876094171542330, B), 86538281479608847961524266048705, far),
           (F(-72682791502051716876093938113803, B), 86538281479608847961524266048709, far), -1)


def controls():
    for low, high, gap in examples():
        lo, hi = tuple(map(F, low)), tuple(map(F, high))
        exterior = gap == -1
        if exterior != (max(map(abs, lo+hi)) > T+1):
            raise ValueError("Unexpected exterior witness.")
        for u, v in ((lo, hi), (EXTENSION["reflect"](hi), EXTENSION["reflect"](lo))):
            for p in (428, 429):
                yield compare(p, u, v, gap, exterior)


CASES = tuple(controls())


def stage():
    source = (HERE / "ThreeRangeVerdict.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 7, 48, 167735,
        "3890d838f38095f0766bc70a6211f0be7fdcdc82d87f1b3d560104b3b42bee60",
        962, "c1da6ab7e09cd40b77050ea529660ef0470b129bd2ef58f0eb8eb48fd002a6d6",
    )
    return suffix


def replay():
    joint = parents()
    suffix = stage()
    result = assemble(joint, suffix)
    check_prefix(
        result, 1570, 3760, 7546165,
        "f56fe16e2683a907e5431f4e3053091dcf299c1f5337486ab8d6546809e92422",
        181681, "cc4a743bd2e8fe996ad6621bc1cca0176759b8f79a575b0befa7c4de53eeb86e",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "ThreeRangeVerdict.lean", *joint) != suffix:
        raise ValueError("Inconsistent step-three verdict stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=5400)
