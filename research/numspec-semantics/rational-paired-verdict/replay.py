"""Replay the paired compact dyadic verdict thresholds and precision minima."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-moving-low/replay.py"))
FAMILY = PARENT["FAMILY"]
PRODUCER = PARENT["PRODUCER"]
assemble = PARENT["assemble"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

PARENT_PINS = (
    1776, 4836, 10356254,
    "e3ba6a4f2a0afaeed650953033188cb5119819f3573aeaccbe78f98e61409031",
    207933, "af3627443f007cb57924e3e8351bfb69f1d79efcf8d01fb10d8daba756ce565d",
)

NAMES = {
    "Endpoint": ("pairedEndRound", "compactDyadic_paired_endpoint"),
    "Geometry": (
        "pairedGeom_near", "compactDyadic_paired_sign", "pairedGeom_inside",
        "pairedGeom_pos", "compactDyadic_paired_centers",
    ),
    "Arithmetic": (
        "pairedArithFace", "compactDyadic_paired_faces", "compactDyadic_paired_arith",
        "compactDyadic_paired_reflect",
    ),
    "Comparison": (
        "pairedCmp_field", "pairedCmp_end", "pairedCmp_forward", "pairedCmp_frozen",
        "compactDyadic_paired_gap", "compactDyadic_paired_check",
    ),
    "Transfer": (
        "First428.paired_missed", "First428.paired_missed_iff", "compactDyadic_427_implies_428",
        "compactDyadic_paired_tail", "compactDyadic_paired_cutoffs",
    ),
    "Grid": (
        "pairedGridWide", "compactDyadic_427_steps", "pairedGridMove", "pairedGridCoord",
        "compactDyadic_427_grid",
    ),
    "First": (
        "First427", "pairedFirstMono", "pairedFirstScale", "pairedFirstBad",
        "compactDyadic_first427", "First427.bounds", "pairedFirstGuard", "First427.witness",
        "First427.agree_iff", "First427.earlier", "compactDyadic_paired_sets",
        "compactDyadic_paired_least",
    ),
}

B, R, Q, CELL = 2**106, F(3, 2**109), F(1, 2**323), F(1, 2**215)
S = (16*B+11)//15
T = S+305989458170013
LOW = R*(S+25087150853441)
UNIT = F(1, 2**110)
reflect = PARENT["PRIMARY"]["reflect"]
fits = PARENT["PRIMARY"]["fits"]


def triple(z):
    return "(" + ", ".join(map(str, z)) + ")"


def compare(pair, at, *, name=None, flipped=False, different=False):
    u, v = pair
    if flipped:
        u, v = reflect(v), reflect(u)
    if not (all(fits(x, 32) for x in u+v) and all(x <= y for x, y in zip(u, v, strict=True))
            and u[1] < v[1] and R*max(map(abs, u+v)) == at):
        raise ValueError("Unexpected state or admission guard.")
    # The Fraction traces round each operation independently of the Lean implementation.
    exact, low, high = (PARENT["traces"]((u, v), p) for p in (None, 427, 428))
    gaps = tuple((x[-1]-y[-1])/Q for x, y in (exact, low, high))
    if (any(a[-1] != b[-1] for a, b in zip(low, high, strict=True)) != different
            or (gaps[1] > 0) != (gaps[2] > 0)):
        raise ValueError("Unexpected endpoint or verdict comparison.")
    if name:
        if gaps != {"movingOne": (1, 0, 0), "movingThree": (3, 4, 4)}[name]:
            raise ValueError("Unexpected moving gaps.")
    elif different:
        if gaps[0] >= -64:
            raise ValueError("Expected a rise beyond the gap bound.")
    else:
        for e, h in zip(exact, high, strict=True):
            if not (gaps[0] > 64 and B//2 < abs(e[3]) < B
                    and abs(e[3]-h[3]) == Q and h[3] % (4*Q) == 0):
                raise ValueError("Expected a halfway correction and a large drop.")

    guards = (at-CELL, at, at+CELL, F(1, 2))
    tests = []
    if name:
        tests.append(f"{name}B = {at} ∧ {name}.lam = r")
        if flipped:
            tests.append(f"u = flip {name}.v ∧ v = flip {name}.u")
        else:
            tests.append(f"u = {name}.u ∧ v = {name}.v")
    for z, e, a, b in zip("uv", exact, low, high, strict=True):
        tests.append(f"H f r {z} = {e[-1]} ∧ HRounded 427 f r {z} = {a[-1]} ∧ "
                     f"HRounded 428 f r {z} = {b[-1]}")
        tests.append(f"RN 428 ({e[3]}) = {b[3]}")
    for check, gap in zip(("check", "checkRounded 427", "checkRounded 428"), gaps, strict=True):
        hits = [c >= at and gap > 0 for c in guards]
        tests.append(f"(cs.map fun c => {check} ⟨f,c⟩ w) = {str(hits).lower()}")
    flip = ("  let flip := fun z : Triple ℚ => (-z.2.2,-z.2.1,-z.1)\n"
            if name and flipped else "")
    return (
        "let r := first428Step\n  let f := Paper.localFlux\n"
        f"  let u : Triple ℚ := {triple(u)}\n  let v : Triple ℚ := {triple(v)}\n"
        f"  let w : Witness := ⟨r,u,v⟩\n  let cs : List ℚ := [{', '.join(map(str, guards))}]\n"
        + flip + "  decide (" + " ∧\n    ".join(tests) + ")", "true",
    )


def comparisons():
    x = F(1, B)
    for key, a, d in (("Endpoint", x, 1-T), ("Geometry", 1-T, x)):
        pair = ((a, F(T-1), d), (a, F(T), d))
        for flip in (False, True):
            yield key, compare(pair, R*T, flipped=flip)
    wide = ((x, F(T//2), F(T)), (x, F(T//2+1), F(T)))
    yield "Arithmetic", compare(wide, R*T, different=True)
    three = (
        (F(-86538280975580460546253128768675), F(86538280975580462498964080854524),
         F(-49538102733819547732451957352220, B)),
        (F(-86538280975580459897487497572203), F(86538280975580462686194860278545),
         F(-49538102633819547732451957329815, B)),
    )
    for flip in (False, True):
        yield "Comparison", compare(PARENT["PAIRS"][1], R*T, name="movingOne", flipped=flip)
        yield "Transfer", compare(three, R*(S+2210686588124876), name="movingThree", flipped=flip)


def grids():
    cap = 10**32
    for k, scale, divisor in ((3, 1, 6), (5, 1, 10), (7, 2, 7)):
        r = F(k, 2**109)
        j = int(LOW/(divisor*UNIT)) | 1
        x = F(j, scale)
        at = divisor*j*UNIT
        edge = F(cap-1, 2*scale)
        if not (fits(x, 32) and fits(edge, 32) and not fits(F(cap), 32)
                and not fits(F(cap+1, 2*scale), 32) and edge < x
                and r*x == at and (at-CELL)//(divisor*UNIT) == j-1):
            raise ValueError("Unexpected coordinate cap or grid.")
        yield (
            f"let r : ℚ := {k}/2^109\n  let x : ℚ := {x}\n"
            f"  let unit : ℚ := {divisor}/2^110\n  let c := r*x\n"
            "  let fits := fun z : ℚ => decide (z.num.natAbs < 10^32)\n"
            f"  fits x && fits ({edge}) && !fits (10^32) && !fits ({F(cap+1, 2*scale)}) &&\n"
            f"  decide (x.den = {scale} ∧ c = unit*{j} ∧ c = {at} ∧\n"
            f"    unit*{j-1} ≤ c-1/2^215 ∧ c-1/2^215 < unit*{j} ∧\n"
            f"    inBox r c (x, -x, {edge}) ∧ ¬inBox r (c-1/2^215) (x, -x, {edge}))",
            "true",
        )


def thresholds():
    # Hypothetical indices only. Vary both thresholds around Low, including coincident ones.
    l = S+25087150853441
    overlap = 210*(6*l//210)
    for m, n in ((6*l-10, l-1), (6*l-10, l), (overlap-210, l+1), (6*l, l),
                 (6*l, l+1), (6*l+10, l+2), (6*l+6, l+1)):
        a, b = m*UNIT, n*R
        if not (R*(S+1027001) <= a <= b <= R*T and b == 6*n*UNIT
                and (a == b or m % 10 == 0 or m % 7 == 0)):
            raise ValueError("Unexpected hypothetical thresholds.")
        guards = (a-CELL, a, b-CELL, b, LOW, F(1, 2))
        expected = []
        for c in guards:
            good = [c/UNIT < m, c/UNIT < 6*n, True]
            cuts = [all(good[i:]) for i in range(3)]
            if good != cuts or good[:2] != [c < a, c < b]:
                raise ValueError("Unexpected strict threshold test.")
            expected.append((good[0], good[1], 427+cuts.index(True) if LOW <= c else 0))
        divisors = [d for d in (6, 10, 7) if m % d == 0]
        yield (
            f"let m : ℕ := {m}\n  let a : ℚ := m/2^110\n  let b := first428Step*{n}\n"
            "  let cs := [a-1/2^215, a, b-1/2^215, b, movingLowB, 1/2]\n"
            "  let rows := cs.map fun c => (decide (c < a), decide (c < b),\n"
            "    if c < movingLowB then 0 else if c < a then 427 else if c < b then 428 else 429)\n"
            f"  decide (a = {a} ∧ b = {b} ∧ ([6,10,7].filter fun d => m % d == 0) = {divisors} ∧\n"
            f"    rows = {str(expected).lower()})", "true",
        )


CASES = {key: [] for key in NAMES}
for key, case in comparisons():
    CASES[key].append(case)
CASES["Grid"].extend(grids())
CASES["First"].extend(thresholds())


def fragment(key):
    name = f"Paired{key}.lean"
    reports = PRODUCER["reports"](
        ((f"NumSpec.Edge.{n}", PRODUCER["STANDARD"]) for n in NAMES[key]),
        {f"NumSpec.Edge.{n}" for n in NAMES[key] if n.startswith("paired")},
    )
    cases = tuple(CASES[key])
    source = (HERE / name).read_text(encoding="utf-8")
    return name, reports, cases, FAMILY["stage"](source, reports, cases)


PINS = {
    "Endpoint": (
        2, 2, 10510,
        "005c8c2cb888dd37e068a02566fa8a9108b1bb49218a08b61ac075de98b20241",
        221, "b55d0ca57b9800db99b1f57aca053004fe69ab0d131220574202073de3e253a3",
    ),
    "Geometry": (
        5, 2, 13435,
        "f936f41bcde8ed90a902fd57c83b48b39548481ac0a5fd734c51e8c1c4f8929a",
        538, "5714066f818590adc37bbe246a2ff9aba05daf55967ab213c208543c027c69f3",
    ),
    "Arithmetic": (
        4, 1, 9583,
        "28be5b3077eec522948c0bda11f2bc3767d55192753cb68c48dd88a801290c97",
        418, "e373f09c4d095e1c4e0e90488f748ad3cb0b7469b8871561f70c72bad7928c38",
    ),
    "Comparison": (
        6, 2, 17375,
        "78f1e73d84f5767b6d3126a7d99d241f7a83063e85f54f52dc216aebbd2be875",
        643, "aaa96ce4115585a63cbef838596663f45949e96704601c048deeba58ca96f326",
    ),
    "Transfer": (
        5, 2, 10795,
        "98d73c06f8a9ca46c5e6aeca41511d7bf9297a18b0155a23dc65a5bfd1fe5945",
        515, "37b29c7613ac94bf09164ab6f587bdef9c4c6d809a8336b1eb9f3d74b2d7c564",
    ),
    "Grid": (
        5, 3, 10395,
        "0910c8687efd9e0d5732752ea993bdaf69b66729dc334ad66a7de510d8f3c536",
        532, "f22af7973da57f74201c19421af2448180956f98280918547fd5830d762c489f",
    ),
    "First": (
        12, 7, 10818,
        "f5a225fb05e32e65e62e656dff6c7bd6f2a215ed74663207ba387dad35749ea1",
        1214, "18ff517e797b498e0449447223f183384841001667d0e81b790d7e2571daddd3",
    ),
}

FINAL_PINS = (
    1815, 4855, 10439165,
    "e2e760eec05c2cfad44a68a4497cec941fadcc0279a5afe2f00e294c65b1dd03",
    212014, "5cd211c779e5c1adc9aac8cb2f3fa8c96b9bf3c789b9288125e68b4d93b8ad62",
)


def append(prefix, key):
    name, reports, cases, suffix = fragment(key)
    check_prefix(suffix, *PINS[key])
    result = assemble(prefix, suffix)
    driver = dict(HERE=HERE, REPORTS=reports, CASES=cases, replay=lambda: result)
    if checked_stage(driver, name, *prefix) != suffix:
        raise ValueError(f"Inconsistent paired stage for {name}.")
    return result


def replay() -> tuple[bytes, bytes]:
    result = PARENT["replay"]()
    check_prefix(result, *PARENT_PINS)
    for key in NAMES:
        result = append(result, key)
    check_prefix(result, *FINAL_PINS)
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=5400)
