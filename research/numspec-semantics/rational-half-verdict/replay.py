"""Replay the sharp compact local Rusanov verdict threshold near one half."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PRIMARY = run_path(str(HERE.parent / "rational-high-verdict/replay.py"))
PARENT = PRIMARY["PARENT"]
FAMILY = PARENT["FAMILY"]
ROUNDING = PARENT["ROUNDING"]
CLASSIFICATION = PARENT["CLASSIFICATION"]
PRODUCER = PARENT["PRODUCER"]
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
check_prefix = PARENT["check_prefix"]
checked_stage = PARENT["checked_stage"]
verify = PRIMARY["verify"]

PUBLIC = (
    "compactDyadic_guard_order", "compactDyadic_macro_lower", "compactDyadic_macro_iff",
    "compactDyadic_macro_least", "compactDyadic_half_least",
)
REPORTS = PRODUCER["standard"](f"NumSpec.Edge.{name}" for name in PUBLIC)


def parents():
    primary = PRIMARY["replay"]()
    check_prefix(
        primary, 1034, 1557, 2737383,
        "1db2c46bdce49f3f0e364c665359c80cc48fb5a7cc5181a82cb4ee43193fb0ff",
        114607, "8cdd424119424e087821a3b6f39a52dbb012e290d60f8b88962bccb38107b160",
    )
    prefix = primary[0][:2613118], primary[1][:111642]
    check_prefix(
        prefix, 1010, 1474, 2613118,
        "0e1be62de753051308f0bc57e276166dfa97a9f6b287e1472c8048ba5bb54aa5",
        111642, "b538bf6ec24f7883b3ee27bba1c44aac1dd20578a78aedd702921c024379fb38",
    )
    cached = dict(PARENT, replay=lambda: prefix)
    suffixes = []
    for directory, name in (
        ("rational-asymmetric-miss", "AsymmetricMiss.lean"),
        ("rational-quadratic-miss", "QuadraticMiss.lean"),
        ("rational-unit-miss", "UnitMiss.lean"),
        ("rational-right-miss", "RightMiss.lean"),
        ("rational-macro-miss", "MacroMiss.lean"),
    ):
        driver = PARENT["SHARP"]["load_driver"](directory, cached)
        if driver["PARENT"] is not cached:
            raise ValueError(f"Unexpected parent for {directory}.")
        suffixes.append(checked_stage(driver, name, *prefix))

    check_prefix(
        assemble(prefix, *suffixes), 1077, 1877, 3416338,
        "0cff812197279cbc17a853afd63f54b9b835ae82548b3c1dd029fba5b3473cef",
        119833, "19d4daededb9a3064c986648af025f31f36ec80d827d2a93d5c46ddb22cb4669",
    )
    joint = assemble(primary, *suffixes)
    check_prefix(
        joint, 1101, 1960, 3540603,
        "33bc17cd94022a93971c241fb375dd0184cc04536e54484144dd5c82a23dd04a",
        122798, "8ceaf8d7a3e6620d64faf0b2f781a82521c861103fa4028cff470c7381ac91d8",
    )
    return joint


T = 2**106
E, HALF, GRID = F(1, T), F(1, 2), F(1, 8*T)
A = F(2, 5) + F(4, 5*2**107)
G = 289443854261878612834538734617945 * GRID
ONE_BOUND = 3 * 94679542947864866473235408207840 * GRID


def examples():
    # Step, states, box threshold, gap unit, exact and operation-rounded gaps in that unit.
    a = (4*T-1)//5
    yield ("asymmetricWitness", E/2, (-E, a, 1-a), (-E, a+1, 1-a),
           A, E**2/4, 1, {319: 0, 320: 1})
    yield ("quadraticMissWitness", E/2, (-4*E, 3*T//4, -T//2), (-3*E, T, -T//2),
           HALF, E**3/8, 7, {421: 0, 422: 16})
    yield ("unitMissWitness", E/2, (-1-E, T-1, -2+2*E), (-1, T, -2+2*E),
           HALF, E**3/8, 1, {422: 0, 423: 0, 424: -4, 425: 0, 426: 1})
    yield ("rightMissWitness", E/2, (-3, T-1, 0), (-3, T, E),
           HALF, E**3/8, 1, {426: 0, 427: 1})
    yield ("macroMissThree", 3*GRID,
           (-27043212804868893898596335048023*E, 93187212867506401471946581571083,
            -85829058080376738538676689173176),
           (-27043212804868893898596335048020*E, 96481284753959537611512911539315,
            -85241343037519155903530272057233),
           G, E**3/32, 3, {427: 0, 428: 4, 429: 3})
    yield ("macroMissOne", 3*GRID,
           (18028808536579262599064223365346*E, 91727480895040276315528489483147,
            -69877988860569053123975268667603),
           (18028808536579262599064223365349*E, 94679542947864866473235408207840,
            -69698485706752376362165112199481),
           ONE_BOUND, E**3/32, 1, {427: 4, 428: 0, 429: 1})


def controls():
    if not A < ONE_BOUND < G < HALF:
        raise ValueError("Unexpected guard order.")
    yield (f"decide (asymmetricGuard = {A} ∧ macroMissB = {G} ∧ macroMissOneB = {ONE_BOUND})",
           "true")
    for name, r, lower, upper, bound, unit, drop, gaps in examples():
        u, v = (tuple(map(F, z)) for z in (lower, upper))
        compact = CLASSIFICATION["compact"]
        if not compact(r, 33) or not all(compact(x, 32) for x in u+v):
            raise ValueError(f"Noncompact example {name}.")
        x, y = (FAMILY["update"](r, z) for z in (u, v))
        if x-y != drop*unit or max(r*abs(t) for t in u+v) != bound:
            raise ValueError(f"Unexpected exact gap or threshold for {name}.")
        for p, count in {**gaps, 430: drop}.items():
            rn = ROUNDING["Trace"](p).rn
            a, b = (ROUNDING["update"](rn, r, z)[-1] for z in (u, v))
            if a-b != count*unit or (p == 430 and (a, b) != (x, y)):
                raise ValueError(f"Unexpected rounded result for {name} at {p} bits.")
            if name == "asymmetricWitness" and p == 320 and (x-a, y-b) != (E**3/8, E**3/8):
                raise ValueError("Expected equal endpoint errors at 320 bits.")

            checks = [f"exact w.u = {x}", f"exact w.v = {y}", f"approx w.u = {a}",
                      f"approx w.v = {b}", f"exact w.u - exact w.v = {x-y}",
                      f"approx w.u - approx w.v = {a-b}"]
            bounds = [bound-GRID, bound]
            if bound == ONE_BOUND:
                bounds.append(G)
            if bound != HALF:
                bounds.append(HALF)
            for c in bounds:
                guards = (r > 0, all(r*abs(t) <= c for t in u), all(r*abs(t) <= c for t in v),
                          all(s <= t for s, t in zip(u, v, strict=True)))
                if guards != (True, True, c >= bound, True):
                    raise ValueError(f"Unexpected guards for {name}.")
                verdicts = all(guards) and x > y, all(guards) and a > b
                checks.append(f"probe ({c}) = {str((guards, verdicts)).lower()}")
            yield (
                f"let w := {name}\n  let f := Paper.localFlux\n  let p := {p}\n"
                "  let exact := H f w.lam\n  let approx := HRounded p f w.lam\n"
                "  let probe := fun c : ℚ =>\n"
                "    let claim : Claim := ⟨f,c⟩\n"
                "    ((decide (0 < w.lam), decide (inBox w.lam c w.u),\n"
                "      decide (inBox w.lam c w.v), decide (ordered w.u w.v)),\n"
                "      (check claim w, checkRounded p claim w))\n"
                "  decide (" + " ∧\n    ".join(checks) + ")",
                "true",
            )


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "HalfVerdict.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 5, 24, 42906,
        "47ca75a744cf997fa1a3988f2e132738b3dc8564b5e5ae784e51a11e66e2e100",
        617, "e427f56bc210ccb1f65b1e30225eebffa123929e06728756d4ebf7baccc5f2a9",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    joint = parents()
    suffix = stage()
    result = assemble(joint, suffix)
    check_prefix(
        result, 1106, 1984, 3583509,
        "c311d3e325a44890b92a57d049393842b5787c21f72794b00a5b31c92284f1be",
        123415, "2670ee4d11af7a336937ef39d8d0753ff97dee76e66715d6d343f60f965c27d6",
    )
    # Reconstruct the final stage against the assembled parents without rerunning them.
    if checked_stage(dict(globals(), replay=lambda: result), "HalfVerdict.lean", *joint) != suffix:
        raise ValueError("Inconsistent half verdict stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=3600)
