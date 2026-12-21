"""Replay compact local Rusanov misses with two moving neighbours."""

from fractions import Fraction as F
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-three-427-verdict/replay.py"))
FAMILY = PARENT["FAMILY"]
ROUNDING = PARENT["ROUNDING"]
assemble = PARENT["assemble"]
check_prefix = PARENT["check_prefix"]
check_inventory = PARENT["check_inventory"]
checked_stage = PARENT["checked_stage"]
verify = PARENT["verify"]

NAMES = (
    "movingOne", "movingThree", "movingOneB", "movingThreeB",
    "movingOne_offset", "movingThree_offset", "compactDyadic_moving_guard_order",
    "moving_strict", "moving_states", "movingOne_compact", "movingThree_compact",
    "movingOne_exact", "movingThree_exact", "moving_admission", "movingOne_admission",
    "movingThree_admission", "movingOne_gaps", "movingThree_gaps",
    "compactDyadic_moving_one_miss", "compactDyadic_moving_tail",
)
PRODUCER = PARENT["PRIMARY"]["PRIMARY"]["PRODUCER"]
REPORTS = PRODUCER["reports"](
    ((f"NumSpec.Edge.{name}", "depends on axioms: [propext, Quot.sound]"
      if name == "moving_states" else PRODUCER["STANDARD"]) for name in NAMES),
    {"NumSpec.Edge.moving_states", "NumSpec.Edge.moving_admission"},
)

B, U, Q, CELL = 2**106, F(1, 2**109), F(1, 2**323), F(1, 2**215)
R = 3*U
E = R*86538280975580460475508272153669
ONE = 259614842926741382344493190971046*U
THREE = 259614842926741388058584580835635*U
PAIR = 259614844438826543884572798146127*U
BOUNDS = (E+1027001*R, ONE-CELL, ONE, THREE-CELL, THREE, PAIR)
SAMPLES = (
    ("movingOne", ONE, 305989458170013, (106, 105), 1, (0, 16, 8, 0, 0, 1),
     (F(-86538280975580460512767117458156), F(86538280975580460672395784503787),
      F(-80530723506228779023188906519077, B)),
     (F(-86538280975580460233952866437412), F(86538280975580460781497730323682),
      F(-80530723406228779023188906363646, B))),
    ("movingThree", THREE, 2210686588124876, (104, 106), 3, (0, 0, 0, 4, 4, 3),
     (F(-86538280975580460546253128768675), F(86538280975580462498964080854524),
      F(-49538102733819547732451957352220, B)),
     (F(-86538280975580459897487497572203), F(86538280975580462686194860278545),
      F(-49538102633819547732451957329815, B))),
)


def verdicts(c, x, y):
    u, h, a = x
    v, k, b = y
    left, right = (all(R*abs(t) <= c for t in z) for z in (u, v))
    valid = R > 0 and left and right and all(s <= t for s, t in zip(u, v, strict=True))
    return left, right, valid and h > k, valid and a > b


def probes(x, y, at, delta):
    u, v = x[0], y[0]
    for c in BOUNDS:
        left, right, hit, rounded = verdicts(c, x, y)
        if (hit != (at <= c) or rounded != (at <= c and delta > 0)
                or (left, right) != (R*abs(u[1]) <= c, R*abs(v[1]) <= c)):
            raise ValueError("Unexpected box or verdict.")
        for s, t in ((y, x), (x, x), (y, y)):
            if any(verdicts(c, s, t)[2:]):
                raise ValueError("Reversed or repeated endpoints passed.")
        yield f"probe ({c}) {left} {right} {hit} {rounded}".lower()


def compare(name, at, offset, gap, tail, u, v, flip):
    if flip:
        reflect = PARENT["EXTENSION"]["reflect"]
        u, v = reflect(v), reflect(u)
    compact = PARENT["compact"]
    if not (compact(R, 33) and all(compact(x, 32) for x in u+v)
            and all(x < y for x, y in zip(u, v, strict=True))):
        raise ValueError("Unexpected compactness or order.")
    guards = tuple(R*max(map(abs, z)) for z in (u, v))
    h, k = (FAMILY["update"](R, z) for z in (u, v))
    attained = guards[0] if flip else guards[1]
    if not (h-k == gap*Q > 0 and max(guards) == attained == at == E+offset*R):
        raise ValueError("Unexpected exact drop or admission.")

    triple = PARENT["EXTENSION"]["triple"]
    witness = "⟨base.lam, mirror base.v, mirror base.u⟩" if flip else "base"
    mirror = "  let mirror := fun z : Triple ℚ => (-z.2.2, -z.2.1, -z.1)\n" if flip else ""
    for p, delta in zip(range(424, 430), tail, strict=True):
        trace = ROUNDING["Trace"](p)
        a, b = (ROUNDING["update"](trace.rn, R, z)[-1] for z in (u, v))
        if a-b != delta*Q:
            raise ValueError(f"Unexpected rounded gap for {name} at {p} bits.")
        yield trace.comparison()
        yield (
            f"let base := {name}\n{mirror}"
            f"  let w : Witness := {witness}\n  let p := {p}\n"
            "  let r := w.lam\n  let u := w.u\n  let v := w.v\n  let f := Paper.localFlux\n"
            "  let fits := fun (n : ℕ) (x : ℚ) => decide\n"
            "    (x.num.natAbs < n ∧ x.den < n ∧ x.den = 2^x.den.log2)\n"
            "  let size := fun (z : Triple ℚ) => r*max |z.1| (max |z.2.1| |z.2.2|)\n"
            "  let exact := H f r\n  let rounded := HRounded p f r\n"
            "  let probe := fun (c : ℚ) (l d hit drop : Bool) =>\n"
            "    let g : Claim := ⟨f,c⟩\n"
            "    let reject := fun (z : Witness) => decide (check g z = false ∧ checkRounded p g z = false)\n"
            "    decide (decide (inBox r c u) = l ∧ decide (inBox r c v) = d ∧\n"
            "      check g w = hit ∧ checkRounded p g w = drop) &&\n"
            "    reject ⟨r,v,u⟩ && reject ⟨r,u,u⟩ && reject ⟨r,v,v⟩\n"
            "  fits (10^33) r && [u.1,u.2.1,u.2.2,v.1,v.2.1,v.2.2].all (fits (10^32)) &&\n"
            f"  decide (r = {R} ∧ u = {triple(u)} ∧ v = {triple(v)} ∧\n"
            f"    size u = {guards[0]} ∧ size v = {guards[1]} ∧ {name}B = {at} ∧\n"
            f"    first428E + {offset} * first428Step = {at} ∧ pairOneB = {PAIR} ∧\n"
            "    0 < r ∧ ordered u v ∧ ¬ordered v u) &&\n"
            f"  decide (exact u = {h} ∧ exact v = {k} ∧ rounded u = {a} ∧ rounded v = {b} ∧\n"
            f"    (exact u - exact v)*2^323 = {gap} ∧ (rounded u - rounded v)*2^323 = {delta}) &&\n  "
            + " &&\n  ".join(probes((u, h, a), (v, k, b), at, delta)),
            "true",
        )


def controls():
    if tuple(sorted(set(BOUNDS))) != BOUNDS:
        raise ValueError("Unexpected guard order.")
    for name, at, offset, powers, gap, tail, u, v in SAMPLES:
        if tuple(z[2].denominator for z in (u, v)) != tuple(2**k for k in powers):
            raise ValueError("Unexpected reduced denominator.")
        for flip in (False, True):
            yield from compare(name, at, offset, gap, tail, u, v, flip)


CASES = tuple(controls())


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "MovingPair.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_prefix(
        suffix, 20, 48, 313681,
        "b652c0c93675aa06fd1d3b69616b78ef65c48ed130084a3418cfc4dc4e8f6db8",
        2100, "6a940bcc19645b00678932710c10ac68389b69659fbfb71b9275452c952a38e3",
    )
    return suffix


def replay() -> tuple[bytes, bytes]:
    parent = PARENT["replay"]()
    check_prefix(
        parent, 1614, 4130, 8647718,
        "499d8cc5bb2924f69df67b70c2e8f6c3bd7c1ade22096ae419adc8f90effd301",
        188232, "0335dd4fb0c5593a637b4c6c2dbc2ee5bba7bd28c82a4abd02c086fc8a8cbdb4",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    check_prefix(
        result, 1634, 4178, 8961399,
        "cbb3d41ea77de5e701d758e4ef5f90ef488b5be5ae688bb39822b244caedf863",
        190332, "5c75a2763646d76567c642e9bd9cf98e9ba7544b881f0e1c8dc40df9fef91c9c",
    )
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "MovingPair.lean", *parent) != suffix:
        raise ValueError("Inconsistent moving pair stage.")
    return result


if __name__ == "__main__":
    verify(*replay(), timeout=5400)
