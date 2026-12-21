"""Replay spurious local drops at every precision from 320 through 404."""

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
        3, F("-15"), 12206080,
        (
            "-87890441615823905170438088906047/633825300114114700748351602688",
            "86538280975580460475508272153632",
            "-86538280975580460475508272153632",
        ),
        (
            "-43945220807911952585219044453021/316912650057057350374175801344",
            "86538280975580460475508272153664",
            "-86538280975580460475508272153632",
        ),
        (320, 321, 326, 327, 332, 333, 338, 339, 344, 345, 350, 351, 356, 357, 362, 363,
         368, 369, 374, 375, 380, 381, 386, 387, 392, 393, 398, 399, 403),
    ),
    (
        3, F("-462"), 3025141760,
        (
            "-82846248602415742343649124067917/79228162514264337593543950336",
            "86538280975580460475508272153451",
            "-86538280975580460475508272153449",
        ),
        (
            "-10355781075301967792956140508489/9903520314283042199192993792",
            "86538280975580460475508272153515",
            "-86538280975580460475508272153449",
        ),
        (322, 328, 334, 340, 346, 352, 358, 364, 370, 376, 382, 388, 396),
    ),
    (
        3, F("-2511"), 58971914240,
        (
            "-12465230902244255781384248186183/2475880078570760549798248448",
            "86538280975580460475508272152576",
            "-86538280975580460475508272152576",
        ),
        (
            "-99721847217954046251073985489459/19807040628566084398385987584",
            "86538280975580460475508272152832",
            "-86538280975580460475508272152576",
        ),
        (323, 324, 329, 330, 335, 336, 341, 342, 347, 348, 353, 354, 359, 360, 365, 366,
         371, 372, 377, 378, 383, 384, 389, 390),
    ),
    (
        3, F("-4431"), 211057377280,
        (
            "-89158092216052134571934792111343/9903520314283042199192993792",
            "86538280975580460475508272151680",
            "-86538280975580460475508272151680",
        ),
        (
            "-44579046108026067285967396055669/4951760157141521099596496896",
            "86538280975580460475508272152192",
            "-86538280975580460475508272151680",
        ),
        (325, 331, 337, 343, 349, 355, 361, 367, 373, 379, 385),
    ),
    (
        9, F("-411/2"), 169410560,
        (
            "-24802816431548863463312231119069/79228162514264337593543950336",
            "57692187317053640317005514768939/2",
            "-57692187317053640317005514768937/2",
        ),
        (
            "-99211265726195453853248924476271/316912650057057350374175801344",
            "57692187317053640317005514769067/2",
            "-57692187317053640317005514768937/2",
        ),
        (391, 394, 395, 397),
    ),
    (
        59, F("-101/4"), 1091008,
        (
            "-70404025200472239030921984124985/16",
            "4400251575029514939432624007812",
            "-83553214477415906721023380085899/10141204801825835211973625643008",
        ),
        (
            "-70404025200472239030921984124981/16",
            "17601006300118059757730496031253/4",
            "-41776607238707953360511690042947/5070602400912917605986812821504",
        ),
        (400, 401),
    ),
    (
        3, F("-21"), 47595520,
        (
            "-91693393416508593374928198522103/633825300114114700748351602688",
            "86538280975580460475508272153654",
            "-86538280975580460475508272153650",
        ),
        (
            "-45846696708254296687464099261049/316912650057057350374175801344",
            "86538280975580460475508272153662",
            "-86538280975580460475508272153650",
        ),
        (402,),
    ),
    (
        11, F("-25/4"), 2065408,
        (
            "-94405397427905956882372660531227/4",
            "47202698713952978441186330265619/2",
            "-46689876425678831092399027605291/1267650600228229401496703205376",
        ),
        (
            "-94405397427905956882372660531225/4",
            "94405397427905956882372660531273/4",
            "-93379752851357662184798055210577/2535301200456458802993406410752",
        ),
        (404,),
    ),
)
UNIT, Q, CELL = F(1, 2**109), F(1, 2**323), F(1, 2**215)
E = 3*86538280975580460475508272153669*UNIT
EARLY, ASYMMETRIC = E-25*UNIT/4, E+UNIT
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
    if (not compact(r, 33) or not all(compact(x, 32) for x in u+v)
            or tuple(map(str, u+v)) != lower+upper or r <= 0 or u == v
            or not all(x <= y for x, y in zip(u, v, strict=True))):
        raise ValueError("Unexpected compact fields, step or order.")
    left, right = (r*max(map(abs, z)) for z in (u, v))
    at = max(left, right)
    lo, hi = update(r, u), update(r, v)
    if not (at == r*abs(v[1]) == E+offset*UNIT <= EARLY and hi-lo == gap*Q > 0):
        raise ValueError("Unexpected product or exact gap.")

    # Check the entire assignment against the Lean selector, including the last case.
    name = f"earlyAt{assigned[0]}"
    yield (
        f"let w := {name}\n"
        f"  let ps : List ℕ := {list(assigned)}\n"
        f"  decide (w.lam = {r} ∧ w.u = ({', '.join(lower)}) ∧ w.v = ({', '.join(upper)})) &&\n"
        "  ps.all fun p =>\n"
        "    let z := earlySpuriousSelect p\n"
        "    decide (z.lam = w.lam ∧ z.u = w.u ∧ z.v = w.v)",
        "true",
    )
    for p in assigned + RECOVERY:
        a, b = update(r, u, p), update(r, v, p)
        if not (b-a == gap*Q if p in RECOVERY else b-a < 0):
            raise ValueError(f"Unexpected rounded gap for {name} at {p} bits.")
        probes = []
        for c in sorted({at-CELL, at, at+CELL, EARLY-CELL, EARLY, F(2, 5), ASYMMETRIC}):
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
                f"  decide (0 < r ∧ ordered w.u w.v ∧ ¬ordered w.v w.u ∧ r*|w.v.2.1| = {at} ∧\n"
                f"    h w.u = {lo} ∧ h w.v = {hi} ∧ t w.u = {a} ∧ t w.v = {b} ∧\n"
                f"    (h w.v-h w.u)*2^323 = {gap} ∧ (t w.v-t w.u)*2^323 = {(b-a)/Q}) &&\n  "
                + " &&\n  ".join(probes),
                "true",
            )


def controls():
    if sorted(p for *_, ps in SAMPLES for p in ps) != list(range(320, 405)):
        raise ValueError("The assigned precisions must partition 320 through 404.")
    if not (max(E+offset*UNIT for _, offset, *_ in SAMPLES) == EARLY < F(2, 5) < E < ASYMMETRIC):
        raise ValueError("Unexpected guard order.")
    yield (
        f"decide (earlySpuriousGuard = {EARLY} ∧ first428E = {E} ∧ asymmetricGuard = {ASYMMETRIC} ∧\n"
        "  earlyAt404.lam * |earlyAt404.v.2.1| = earlySpuriousGuard ∧\n"
        "  earlySpuriousGuard < 2/5 ∧ 2/5 < first428E ∧ first428E < asymmetricGuard)",
        "true",
    )
    for row in SAMPLES:
        yield from sample(*row)


CASES = tuple(controls())

PRIVATE = tuple(f"earlyAt{ps[0]}" for *_, ps in SAMPLES) + (
    "earlySpuriousSelect", "earlySpuriousStates", "earlySpuriousTest", "earlySpuriousRange",
)
PUBLIC = (
    "earlySpuriousGuard", "earlySpurious_guard",
    "compactDyadic_early_spurious", "compactDyadic_early_lower",
)
REPORTS = PRODUCER["reports"](
    ((f"NumSpec.Edge.{name}", "depends on axioms: [propext]" if name == "earlySpuriousStates"
      else PRODUCER["STANDARD"]) for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "EarlySpurious.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 16, 47, 98414,
        "4b482b9c91cd8ff5de3b2a8749f696045cf8a90ac5f75e899d0e0ee053a2633c",
        1864, "9abb1cf94b7cc90da49b75eeb03e347ed09c8e12e004bda26240092298ee5a38",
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
        result, 1502, 3540, 6982059,
        "c571738f3f101511b75ef3c294a607ea09dc38292cbb46adeca60b7ad86547a2",
        173159, "1a7e5653243dedc34d7922b50ff6233b73a0231697218119f4caf8b360803943",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "EarlySpurious.lean", *parent) != suffix:
        raise ValueError("Inconsistent early spurious drop stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=5400)
