"""Check the Low witness and least individual precision at movingOneB."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-precision-brackets/replay.py"))
PRIMARY = PARENT["PRIMARY"]
FAMILY = PRIMARY["FAMILY"]
PRODUCER = PRIMARY["PRODUCER"]
assemble = PARENT["assemble"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

NAMES = (
    "movingLow", "movingLowB", "movingLow_offset", "compactDyadic_low_guard_order",
    "movingLow_strict", "movingLow_compact", "movingLow_exact", "movingLow_admission",
    "movingLow_gaps", "compactDyadic_low_miss", "compactDyadic_low_lower",
    "compactDyadic_low_one_lower", "compactDyadic_low_iff", "compactDyadic_low_least",
)
REPORTS = PRODUCER["standard"](f"NumSpec.Edge.{name}" for name in NAMES)
PARENT_PINS = (
    1762, 4827, 10340291,
    "acea747fbaba61d209d4248343ae7e85b052b4be74f96a04c788b46bbea08aee",
    206577, "9a204756f0ca44e60f683932c20fd2e7793006a63c6403c8b3dc8a0693228c38",
)

B, R, Q, CELL = 2**106, F(3, 2**109), F(1, 2**323), F(1, 2**215)
S = (16*B+11)//15
LIMIT, LOW, ONE = (R*(S+n) for n in (1027001, 25087150853441, 305989458170013))
GUARDS = (LOW-CELL, LOW, ONE-CELL, ONE, F(1, 2))
PAIRS = (
    ((F(-86538280975580460468607468558802), F(86538280975580460483199810821579),
      F(-70629869532533626804374231666304, B)),
     (F(-86538280975580460445242344631128), F(86538280975580460500595423007110),
      F(-70629869532523626804374231654401, B))),
    ((F(-86538280975580460512767117458156), F(86538280975580460672395784503787),
      F(-80530723506228779023188906519077, B)),
     (F(-86538280975580460233952866437412), F(86538280975580460781497730323682),
      F(-80530723406228779023188906363646, B))),
)


def traces(pair, p):
    op = PRIMARY["exact"] if p is None else lambda x: PRIMARY["rn"](p, x)
    return tuple(PRIMARY["trace"](R, z, op) for z in pair)


def diagnostic():
    pair = PAIRS[0]
    u, v = traces(pair, None)
    loss = F(1, 4*B**2)
    for p in range(320, 427):
        a, b = traces(pair, p)
        if a[-1] != b[-1]:
            raise ValueError(f"Expected a Low tie at {p} bits.")
        if p in (425, 426):
            # Left flux, right flux, difference, correction, updated center.
            errors = tuple(x-y for x, y in zip(b, v, strict=True))
            if a != u or errors != (0, -loss if p == 425 else 0, -loss, -3*Q, 3*Q):
                raise ValueError(f"Unexpected Low operation errors at {p} bits.")


def boxes(pair, c):
    return tuple(all(R*abs(x) <= c for x in z) for z in pair)


def controls():
    diagnostic()
    u, v = PAIRS[0]
    fits = PRIMARY["fits"]
    if not (fits(R, 33) and all(fits(x, 32) for x in u+v)
            and (u[2].denominator, v[2].denominator) == (2**99, B)
            and LIMIT < LOW-CELL < LOW < ONE-CELL < ONE < F(1, 2)):
        raise ValueError("Unexpected Low bounds.")
    for pair, guard in zip(PAIRS, (LOW, ONE), strict=True):
        if not (all(x < y for x, y in zip(*pair, strict=True))
                and max(map(abs, pair[0]+pair[1]))*R == R*pair[1][1] == guard
                and all(all(boxes(pair, c)) == (guard <= c) for c in GUARDS)):
            raise ValueError("Unexpected order or admission.")

    def triple(z):
        return "(" + ", ".join(map(str, z)) + ")"

    yield (
        "let w := movingLow\n  let u := w.u\n  let v := w.v\n"
        "  let fits := fun (n : ℕ) (x : ℚ) => decide\n"
        "    (x.num.natAbs < n ∧ x.den < n ∧ x.den = 2^x.den.log2)\n"
        "  fits (10^33) w.lam && [u.1,u.2.1,u.2.2,v.1,v.2.1,v.2.2].all (fits (10^32)) &&\n"
        f"  decide (w.lam = {R} ∧ u = {triple(u)} ∧ v = {triple(v)} ∧\n"
        "    u.2.2.den = 2^99 ∧ v.2.2.den = 2^106 ∧\n"
        "    u.1 < v.1 ∧ u.2.1 < v.2.1 ∧ u.2.2 < v.2.2 ∧\n"
        f"    {PARENT['CAP']} = {LIMIT} ∧ first428E + 25087150853441 * first428Step = {LOW} ∧\n"
        f"    w.lam * |v.2.1| = movingLowB ∧ movingLowB = {LOW} ∧ movingOneB = {ONE})", "true")

    start = (
        "let ws := [movingLow, movingOne]\n"
        "  let cs := [movingLowB-1/2^215, movingLowB, movingOneB-1/2^215, movingOneB, 1/2]\n")
    admission = [[boxes(pair, c) for pair in PAIRS] for c in GUARDS]
    yield (
        start + "  let boxes := cs.map fun c => ws.map fun w =>\n"
        "    (decide (inBox w.lam c w.u), decide (inBox w.lam c w.v))\n"
        f"  decide (cs = [{', '.join(map(str, GUARDS))}] ∧ boxes = {str(admission).lower()})",
        "true")

    for p, gaps in zip((None, *range(424, 430)),
                       ((3, 1), (0, 0), (0, 16), (0, 8), (4, 0), (4, 0), (3, 1)), strict=True):
        endpoints = []
        for pair, gap in zip(PAIRS, gaps, strict=True):
            a, b = traces(pair, p)
            x, y = a[-1], b[-1]
            if x-y != gap*Q or (p == 429 and (a, b) != traces(pair, None)):
                raise ValueError(f"Unexpected endpoints at {p}.")
            endpoints.append((x, y))
        answers = [[all(boxes(pair, c)) and x > y
                    for pair, (x, y) in zip(PAIRS, endpoints, strict=True)] for c in GUARDS]
        if all(answers[3]) != (p in (None, 429)):
            raise ValueError("Unexpected joint verdict at movingOneB.")
        update, check = ("H", "check") if p is None else (f"HRounded {p}", f"checkRounded {p}")
        values = ", ".join(f"({x}, {y}, {g})" for (x, y), g in zip(endpoints, gaps, strict=True))
        yield (
            start + "  let f := Paper.localFlux\n  let results : List (Triple ℚ) := ws.map fun w =>\n"
            f"    let h := {update} f w.lam\n"
            "    (h w.u, h w.v, (h w.u - h w.v)*2^323)\n"
            f"  let answers : List (List Bool) := cs.map fun c => ws.map ({check} ⟨f,c⟩)\n"
            f"  decide (results = [{values}] ∧ answers = {str(answers).lower()})", "true")


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "MovingLow.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 14, 9, 15963,
        "e170290dcd84dcc020c067b3aabb6b15d1ae7a39e322449beeef3eefbeb60afc",
        1356, "b1b5fb4499c1ff344a555402c69b23b576a8d524b994ef000182f2561fab2ebb",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = PARENT["replay"]()
    check_prefix(parent, *PARENT_PINS)
    suffix = stage()
    result = assemble(parent, suffix)
    check_prefix(
        result, 1776, 4836, 10356254,
        "e3ba6a4f2a0afaeed650953033188cb5119819f3573aeaccbe78f98e61409031",
        207933, "af3627443f007cb57924e3e8351bfb69f1d79efcf8d01fb10d8daba756ce565d",
    )
    driver = dict(HERE=HERE, REPORTS=REPORTS, CASES=CASES, replay=lambda: result)
    if checked_stage(driver, "MovingLow.lean", *parent) != suffix:
        raise ValueError("Inconsistent Low stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=5400)
