"""Replay the compact precision brackets and the two 429-bit results."""

from fractions import Fraction as F
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PRIMARY = runpy.run_path(str(HERE.parent / "rational-57-verdict/replay.py"))
THREE = PRIMARY["PRIMARY"]
NEXT = PRIMARY["PARENT"]
branch = PRIMARY["branch"]
check_prefix = PRIMARY["check_prefix"]
assemble = PRIMARY["assemble"]
checked_stage = PRIMARY["checked_stage"]
verify = PRIMARY["verify"]

PARENTS = (
    (THREE, 1614, 4130, 8647718,
     "499d8cc5bb2924f69df67b70c2e8f6c3bd7c1ade22096ae419adc8f90effd301",
     188232, "0335dd4fb0c5593a637b4c6c2dbc2ee5bba7bd28c82a4abd02c086fc8a8cbdb4"),
    (NEXT, 1486, 3493, 6883645,
     "a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a",
     171295, "47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a"),
)
STAGES = (
    ("three-exclusions", "ThreeExclusions", THREE, 12, 6, 34774,
     "3864583df01fa0e70fd8d75059fd2a7105b14580dd97d806f4837a96ef117150",
     1225, "ecd27c512ac0ee1e47a8e9c3f14f7c43d7501b05edbffa3b3c36964eccecb493"),
    ("early-spurious", "EarlySpurious", NEXT, 16, 47, 98414,
     "4b482b9c91cd8ff5de3b2a8749f696045cf8a90ac5f75e899d0e0ee053a2633c",
     1864, "9abb1cf94b7cc90da49b75eeb03e347ed09c8e12e004bda26240092298ee5a38"),
    ("middle-spurious", "MiddleSpurious", NEXT, 14, 37, 96883,
     "76a1073c1eec280a47a22f03e3febefb410e3ee6b9e047c730cda56d5d20d5b4",
     1622, "6738158f515e30d5c83f227a7f623c38cc7c8462f9e20b575a2f87c91f2d3ee3"),
    ("moving-pair", "MovingPair", THREE, 20, 48, 313681,
     "b652c0c93675aa06fd1d3b69616b78ef65c48ed130084a3418cfc4dc4e8f6db8",
     2100, "6a940bcc19645b00678932710c10ac68389b69659fbfb71b9275452c952a38e3"),
)


def parents():
    primary = PRIMARY["replay"]()
    check_prefix(
        primary, 1683, 4679, 9784105,
        "879a00ea428cad9e111e45883d5bb4a95831ca51b766be346af9d355c3988124",
        197978, "8d243fecea6ce829a1e767550f768ed47813df1092155d2489061e42de400f3c",
    )
    streams = {}
    for parent, reports, evaluations, size, src, length, out in PARENTS:
        pair = primary[0][:size], primary[1][:length]
        check_prefix(pair, reports, evaluations, size, src, length, out)
        streams[parent["HERE"]] = pair

    parts = [primary]
    for directory, name, parent, *pins in STAGES:
        # branch checks reconstruction, one cached call and loader restoration.
        _, suffix = branch(f"rational-{directory}", f"{name}.lean", parent, streams[parent["HERE"]])
        check_prefix(suffix, *pins)
        parts.append(suffix)
    joint = assemble(*parts)
    check_prefix(
        joint, 1745, 4817, 10327857,
        "f4de49f0f2bac8e3486413ae707843f8762efadecc3d633ca59217b6c9c3501a",
        204789, "9e357d35d2c060051db95dae8ebd5bdf2a3691b6b673780e39ba42fc5b51e141",
    )
    return joint


U, CELL = F(1, 2**109), F(1, 2**215)
S = (2**110 + 11)//15
R = 3*U
E = R*S
J, G = E - 2745343095267*U/4, E - 25*U/4
L, ONE, THREE_B = (R*(S+i) for i in (1027001, 305989458170013, 2210686588124876))
CAP = "first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ)"


def boundaries():
    m = 10**32-613518
    b = m*(2**215//(3*m-2)+1)*CELL
    guards = (b, J, G, F(2, 5), E, F(2**108//5+1, 2**107), E+R, E+2*R, L, ONE,
              THREE_B, R*86538281479608847961524266048709, F(1, 2))
    if tuple(sorted(set(guards))) != guards:
        raise ValueError("Unexpected guard order.")
    yield (
        "let guards : List ℚ := [compactMissB, middleSpuriousGuard, earlySpuriousGuard,\n"
        "    2/5, first428E, asymmetricGuard, first428E + first428Step, first428E + 2*first428Step,\n"
        f"    {CAP}, movingOneB, movingThreeB, pairOneB, 1/2]\n"
        f"  decide (guards = [{', '.join(map(str, guards))}])", "true")

    # Count applicable brackets. All four stop just before the same grid point.
    limits = (J, G, E+R, E+2*R, L)
    counts = [sum(t <= c < L for t in limits[:-1]) for t in limits for c in (t-CELL, t)]
    if counts != [0, 1, 1, 2, 2, 3, 3, 4, 4, 0]:
        raise ValueError("Unexpected open or closed endpoint.")
    yield (
        "let starts := [middleSpuriousGuard, earlySpuriousGuard, first428E + first428Step,\n"
        "    first428E + 2*first428Step]\n"
        f"  let stop := {CAP}\n"
        "  let count := fun c => (starts.filter fun t => decide (t ≤ c ∧ c < stop)).length\n"
        "  decide (((starts ++ [stop]).flatMap fun c => [count (c-1/2^215), count c])\n"
        f"    = {counts})", "true")

    for name, at, offset in (("movingOneB", ONE, 305989458170013),
                             ("movingThreeB", THREE_B, 2210686588124876)):
        n = at//R
        if (n-S, (at-CELL)//R, at-n*R) != (offset, n-1, 0):
            raise ValueError("Unexpected conversion to the step-three grid.")
        yield (
            f"let n := first428Lower + {offset}\n  let b := {name}\n"
            f"  decide (n = {n} ∧ first428Step * n = b ∧ b = {at} ∧\n"
            "    ⌊(b-1/2^215)/first428Step⌋₊ = n-1 ∧ ⌊b/first428Step⌋₊ = n)", "true")


def moving_controls():
    # Express the large fields relative to S. Compare the two witnesses together.
    def state(a, b, d):
        return F(-S-a), F(S+b), F(-d, 2**106)

    pairs = (
        (state(37258845304487, 196887512350118, 80530723506228779023188906519077),
         state(-241555405716257, 305989458170013, 80530723406228779023188906363646)),
        (state(70744856615006, 2023455808700855, 49538102733819547732451957352220),
         state(-578020774581466, 2210686588124876, 49538102633819547732451957329815)),
    )
    thresholds = tuple(R*max(map(abs, u+v)) for u, v in pairs)
    if thresholds != (ONE, THREE_B) or not all(
            all(x < y for x, y in zip(u, v, strict=True)) for u, v in pairs):
        raise ValueError("Unexpected moving witness.")

    def gap(pair, rounded):
        x, y = (PRIMARY["trace"](R, z, rounded)[-1] for z in pair)
        return (x-y)*2**323

    exact = [gap(pair, PRIMARY["exact"]) for pair in pairs]
    if exact != [1, 3]:
        raise ValueError("Unexpected exact drops.")
    for p in range(424, 430):
        gaps = [gap(pair, lambda x: PRIMARY["rn"](p, x)) for pair in pairs]
        if any(x.denominator != 1 for x in gaps) or (gaps == exact) != (p == 429):
            raise ValueError("Unexpected gap recovery.")
        # First admitted miss among these two at this precision, if any.
        def misses(c):
            return any(t <= c and d <= 0 for t, d in zip(thresholds, gaps, strict=True))

        profile = [misses(c) for c in (ONE-CELL, ONE, THREE_B-CELL, THREE_B, F(1, 2))]
        if profile != [False, p in (424, 427, 428), p in (424, 427, 428), p < 429, p < 429]:
            raise ValueError("Unexpected combined moving misses.")
        yield (
            f"let p := {p}\n  let ws := [movingOne, movingThree]\n"
            "  let delta := fun w : Witness =>\n"
            "    let h := HRounded p Paper.localFlux w.lam\n"
            "    (h w.u - h w.v)*2^323\n"
            "  let misses := fun (c : ℚ) =>\n"
            "    let g : Claim := ⟨Paper.localFlux,c⟩\n"
            "    ws.any fun w => check g w && !(checkRounded p g w)\n"
            "  let cs := [movingOneB-1/2^215, movingOneB, movingThreeB-1/2^215, movingThreeB, 1/2]\n"
            f"  decide (ws.map delta = {list(map(int, gaps))} ∧ cs.map misses = {str(profile).lower()})",
            "true")


CASES = (*boundaries(), *moving_controls())
NAMES = (
    "compactDyadic_bracket_guard_order", "compactDyadic_spurious_lower",
    "compactDyadic_three_lower", "compactDyadic_three_two_lower", "bracket_of_lower",
    "compactDyadic_middle_bracket", "compactDyadic_spurious_bracket",
    "compactDyadic_three_bracket", "compactDyadic_three_two_bracket",
    "First428.moving_guard", "First428.moving_upper", "First428.moving_bounds",
    "compactDyadic_moving_cutoff", "compactDyadic_moving_candidates",
    "compactDyadic_moving_lower", "compactDyadic_moving_iff", "compactDyadic_moving_least",
)
REPORTS = PRIMARY["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in NAMES), {"NumSpec.Edge.bracket_of_lower"},
)


def stage():
    source = (HERE / "PrecisionBrackets.lean").read_text(encoding="utf-8")
    return PRIMARY["FAMILY"]["stage"](source, REPORTS, CASES)


def replay():
    prefix = parents()
    suffix = stage()
    check_prefix(
        suffix, 17, 10, 12434,
        "c8426bb12dd0f28fbcf9b62de8b8b66924884f3524709ce929aa8d15003b9f47",
        1788, "ad3e77e8b304292f67e77eea1b561e1d042080f9925b1a928289a9148e8d9004",
    )
    result = assemble(prefix, suffix)
    driver = dict(HERE=HERE, REPORTS=REPORTS, CASES=CASES, replay=lambda: result)
    if checked_stage(driver, "PrecisionBrackets.lean", *prefix) != suffix:
        raise ValueError("Inconsistent precision bracket stage.")
    check_prefix(
        result, 1762, 4827, 10340291,
        "acea747fbaba61d209d4248343ae7e85b052b4be74f96a04c788b46bbea08aee",
        206577, "9a204756f0ca44e60f683932c20fd2e7793006a63c6403c8b3dc8a0693228c38",
    )
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=5400)
