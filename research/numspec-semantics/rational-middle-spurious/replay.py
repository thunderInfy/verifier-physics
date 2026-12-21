"""Replay spurious local drops at every precision from 214 through 319."""

from fractions import Fraction as F
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
_loader = runpy.run_path
PARENT = runpy.run_path(str(HERE.parent / "rational-next-verdict/replay.py"))
if runpy.run_path is not _loader:
    raise ValueError("Parent load changed the replay loader.")
FAMILY = PARENT["FAMILY"]
PRODUCER = PARENT["EXTENSION"]["PRIMARY"]["PRODUCER"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

# Step numerator, product offset in units of 2^-109, exact gap in units of
# 2^-323, reduced lower and upper triples, and assigned precisions.
SAMPLES = (
    (
        3, F("-2162372867919"), 55804015833411282704437084160,
        (
            "-81693038681637137345502520191565/18446744073709551616",
            "86538280975580460474512603290752",
            "-86538280975580460474512603290752",
        ),
        (
            "-10211629835204642168187815023945/2305843009213693952",
            "86538280975580460474787481197696",
            "-86538280975580460474512603290752",
        ),
        (214, 215, 219, 223, 224, 226, 227, 228, 229, 234, 240, 245, 246, 251, 252, 257,
         258, 263, 264, 269, 270, 275, 276, 281, 282, 287, 288, 293, 294, 299, 300, 305,
         306, 311, 312, 317, 318),
    ),
    (
        3, F("-34597965887310"), 14285828053353288372335893544960,
        (
            "-81693038681391565065021261785677/1152921504606846976",
            "86538280975580460459577570346795",
            "-86538280975580460459577570346793",
        ),
        (
            "-10211629835173945633127657723209/144115188075855872",
            "86538280975580460463975616857899",
            "-86538280975580460459577570346793",
        ),
        (216, 218, 220, 221, 232, 237, 238, 243, 244, 249, 250, 255, 256, 261, 262, 267,
         268, 273, 274, 279, 280, 285, 286, 291, 292, 297, 298, 303, 304, 309, 310, 315,
         316),
    ),
    (
        11, F("-2745343095267/4"), 1956570881182551404938526720,
        (
            "-49841716782857951778016702448989/147573952589676412928",
            "94405397427905956882088724147883/4",
            "-94405397427905956882088724147881/4",
        ),
        (
            "-99683433565715903556033404897973/295147905179352825856",
            "94405397427905956882123083886251/4",
            "-94405397427905956882088724147881/4",
        ),
        (217, 319),
    ),
    (
        3, F("-6079383041742"), 1067336427621363805764588666880,
        (
            "-24314242762842845509234827023587/2305843009213693952",
            "86538280975580460473344372186283",
            "-86538280975580460473344372186281",
        ),
        (
            "-97256971051371382036939308094343/9223372036854775808",
            "86538280975580460473481811139755",
            "-86538280975580460473344372186281",
        ),
        (222, 231, 242, 248, 254, 260, 266, 272, 278, 284, 290, 296, 302, 308, 314),
    ),
    (
        9, F("-6798646898331/2"), 43497150989734357705928212480,
        (
            "-84885640193241746114280460240571/36893488147419103232",
            "57692187317053640315975231651243/2",
            "-57692187317053640315975231651241/2",
        ),
        (
            "-42442820096620873057140230120283/18446744073709551616",
            "57692187317053640316250109558187/2",
            "-57692187317053640315975231651241/2",
        ),
        (225, 236, 239),
    ),
    (
        3, F("-69782337976143"), 57539453025984475177311293931520,
        (
            "-82256438948151084161152167793911/576460752303423488",
            "86538280975580460443451399806080",
            "-86538280975580460443451399806080",
        ),
        (
            "-41128219474075542080576083896953/288230376151711744",
            "86538280975580460452247492828288",
            "-86538280975580460443451399806080",
        ),
        (230, 233, 235, 241, 247, 253, 259, 265, 271, 277, 283, 289, 295, 301, 307, 313),
    ),
)
UNIT, Q, CELL = F(1, 2**109), F(1, 2**323), F(1, 2**215)
E = 3*86538280975580460475508272153669*UNIT
MIDDLE = E-2745343095267*UNIT/4
LIMIT = E-25*UNIT/4
RECOVERY = (427, 428, 429)


def compact(x, digits):
    return (abs(x.numerator) < 10**digits and x.denominator < 10**digits
            and x.denominator.bit_count() == 1)


def update(r, triple, p=None):
    def rn(x):
        # The denominator is dyadic. Round excess numerator bits to even.
        if p is None:
            return x
        spacing = 1 << max(0, x.numerator.bit_length()-p)
        return F(round(F(x.numerator, spacing))*spacing, x.denominator)

    def flux(a, b):
        mean = rn(rn(F(1, 4))*rn(rn(a*a)+rn(b*b)))
        viscosity = rn(rn(F(1, 2))*rn(max(abs(a), abs(b))*rn(b-a)))
        return rn(mean-viscosity)

    a, b, d = triple
    return rn(b-rn(r*rn(flux(b, d)-flux(a, b))))


def sample(k, offset, gap, lower, upper, assigned):
    r = k*UNIT
    u, v = tuple(map(F, lower)), tuple(map(F, upper))
    if (r.numerator != k or r.denominator != 2**109 or not compact(r, 33)
            or not all(compact(x, 32) for x in u+v)
            or tuple(map(str, u+v)) != lower+upper or r <= 0
            or not all(a < 0 < b and d < 0 for a, b, d in (u, v))
            or not (u[0] < v[0] and u[1] < v[1] and u[2] == v[2])):
        raise ValueError("Unexpected compact fields, step or order.")
    left, right = (r*max(map(abs, z)) for z in (u, v))
    at = max(left, right)
    lo, hi = update(r, u), update(r, v)
    if not (max(left, r*abs(v[0]), r*abs(v[2])) < at == r*abs(v[1])
            == E+offset*UNIT <= MIDDLE and hi-lo == gap*Q > 0):
        raise ValueError("Unexpected product or exact gap.")

    # Check the entire assignment against the Lean selector, including the last case.
    name = f"middleAt{assigned[0]}"
    yield (
        f"let w := {name}\n"
        f"  let ps : List ℕ := {list(assigned)}\n"
        f"  decide (w.lam = {r} ∧ w.u = ({', '.join(lower)}) ∧ w.v = ({', '.join(upper)})) &&\n"
        "  ps.all fun p =>\n"
        "    let z := middleSpuriousSelect p\n"
        "    decide (z.lam = w.lam ∧ z.u = w.u ∧ z.v = w.v)",
        "true",
    )
    guards = {left-CELL, left, left+CELL, at-CELL, at, at+CELL,
              MIDDLE-CELL, MIDDLE, MIDDLE+CELL, LIMIT, F(2, 5), E}
    for p in assigned + RECOVERY:
        a, b = update(r, u, p), update(r, v, p)
        if not (b-a == gap*Q if p in RECOVERY else b-a < 0):
            raise ValueError(f"Unexpected rounded gap for {name} at {p} bits.")
        probes = []
        for c in sorted(guards):
            bu, bv = (all(r*abs(x) <= c for x in z) for z in (u, v))
            exact, rounded = bu and bv and hi < lo, bu and bv and b < a
            if ((bu, bv) != (left <= c, right <= c) or exact
                    or rounded != (c >= at and p in assigned)):
                raise ValueError(f"Unexpected verdict for {name} at {p} bits and guard {c}.")
            probes.append(f"probe ({c}) {bu} {bv} {exact} {rounded}".lower())

        # Compare individual outputs and both checkers at the endpoints and in recovery.
        if p in (assigned[0], assigned[-1], *RECOVERY):
            yield (
                f"let w := {name}\n  let p := {p}\n"
                "  let r := w.lam\n  let f := Paper.localFlux\n"
                "  let h := H f r\n  let t := HRounded p f r\n"
                "  let probe := fun (c : ℚ) (l d x y : Bool) => decide (\n"
                "    decide (inBox r c w.u) = l ∧ decide (inBox r c w.v) = d ∧\n"
                "    check ⟨f,c⟩ w = x ∧ checkRounded p ⟨f,c⟩ w = y)\n"
                "  decide (0 < r ∧ ordered w.u w.v ∧ ¬ordered w.v w.u ∧\n"
                f"    r*|w.u.2.1| = {left} ∧ r*|w.v.2.1| = {at} ∧\n"
                f"    h w.u = {lo} ∧ h w.v = {hi} ∧ t w.u = {a} ∧ t w.v = {b} ∧\n"
                f"    (h w.v-h w.u)*2^323 = {gap} ∧ (t w.v-t w.u)*2^323 = {(b-a)/Q}) &&\n  "
                + " &&\n  ".join(probes),
                "true",
            )


def controls():
    if sorted(p for *_, ps in SAMPLES for p in ps) != list(range(214, 320)):
        raise ValueError("The assigned precisions must partition 214 through 319.")
    if not (F(1, 4) <= max(E+offset*UNIT for _, offset, *_ in SAMPLES)
            == MIDDLE < LIMIT < F(2, 5) < E):
        raise ValueError("Unexpected guard order.")
    yield (
        f"decide (middleSpuriousGuard = {MIDDLE} ∧ first428E = {E} ∧\n"
        "  middleAt217.lam * |middleAt217.v.2.1| = middleSpuriousGuard ∧\n"
        "  1/4 ≤ middleSpuriousGuard ∧ middleSpuriousGuard < first428E - 25/2^111 ∧\n"
        "  first428E - 25/2^111 < 2/5 ∧ 2/5 < first428E)",
        "true",
    )
    for row in SAMPLES:
        yield from sample(*row)


CASES = tuple(controls())

PRIVATE = tuple(f"middleAt{ps[0]}" for *_, ps in SAMPLES) + (
    "middleSpuriousSelect", "middleSpuriousStates", "middleSpuriousTest", "middleSpuriousRange",
)
PUBLIC = (
    "middleSpuriousGuard", "middleSpurious_guard",
    "compactDyadic_middle_spurious", "compactDyadic_middle_lower",
)
REPORTS = PRODUCER["reports"](
    ((f"NumSpec.Edge.{name}", "depends on axioms: [propext]" if name == "middleSpuriousStates"
      else PRODUCER["STANDARD"]) for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "MiddleSpurious.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 14, 37, 96883,
        "76a1073c1eec280a47a22f03e3febefb410e3ee6b9e047c730cda56d5d20d5b4",
        1622, "6738158f515e30d5c83f227a7f623c38cc7c8462f9e20b575a2f87c91f2d3ee3",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    loader = runpy.run_path
    parent = PARENT["replay"]()
    if runpy.run_path is not loader:
        raise ValueError("Parent replay changed the replay loader.")
    check_prefix(
        parent, 1486, 3493, 6883645,
        "a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a",
        171295, "47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    check_prefix(
        result, 1500, 3530, 6980528,
        "e97eb0350eb276c26dbc71ff6a6d39f3df45ac0f8799b34a60ffe455e7c85c19",
        172917, "9285dc4aa20abe1075fd14542f1f3eacb52b256103587565c4ec033395d54548",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "MiddleSpurious.lean", *parent) != suffix:
        raise ValueError("Inconsistent middle spurious drop stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=5400)
