"""Check the integer obstruction for a one-unit step-three drop."""

from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
PRIMARY = runpy.run_path(str(HERE.parent / "rational-next-verdict/replay.py"))
assemble = PRIMARY["assemble"]
checked_stage = PRIMARY["checked_stage"]
verify = PRIMARY["verify"]

PRIVATE = tuple("NumSpec.Edge.threeRangeObs" + name for name in (
    "Zero", "Scale", "Factor", "Right", "Divisor", "Left",
))
PUBLIC = ("NumSpec.Edge.compactDyadic_three_range_obstruction",)
PRODUCER = PRIMARY["EXTENSION"]["PRIMARY"]["PRODUCER"]
REPORTS = PRODUCER["reports"](
    ((name, "depends on axioms: [propext, Quot.sound]"
      if name.endswith(("ObsZero", "ObsRight")) else PRODUCER["STANDARD"])
     for name in PRIVATE + PUBLIC),
    PRIVATE,
)

B = 2**106
S = (16*B+11)//15


def values(a, b, c, d, n, e, X):
    h, m = b-a, d-c
    Q = h*B-e*n
    A = 30*h*(c-2*(a+b))-110*h+15*m*(2*b+c+d)+32*n
    R = 5*h*h+n*n*(A+e*h*(22+15*(a+b)))
    total = A*B*B+2*n*(11+15*b)*B-15*e*n*n+30*Q*X
    if h <= 0 or n <= 0 or Q <= 0 or e not in (-1, 1) or (e == -1 and m):
        raise ValueError("Invalid orientation or spacing.")
    if total % 5 or h*h*(total+5)-R != Q*(A*(h*B+e*n)+2*n*h*(11+15*b)+30*h*h*X):
        raise ValueError("Unexpected gap or remainder identity.")
    return Q, A, R, total//5


def probe(a, b, c, d, n, e, X, *, inside=True):
    Q, A, R, G = values(a, b, c, d, n, e, X)
    if (abs(R) < Q) != inside or (G == -1) == inside:
        raise ValueError("Unexpected size or drop.")
    k, r = divmod(R, Q)
    j, s = divmod(G+1, 6*Q)
    return (
        "let threeRangeObsB : ℤ := 2^106\n"
        "  let B := threeRangeObsB\n"
        f"  let a : ℤ := {a}\n  let b : ℤ := {b}\n"
        f"  let c : ℤ := {c}\n  let d : ℤ := {d}\n"
        f"  let n : ℤ := {n}\n  let e : ℤ := {e}\n  let X : ℤ := {X}\n"
        "  let h := b-a\n  let m := d-c\n  let Q := h*B-e*n\n"
        "  let A := 30*h*(c-2*(a+b))-110*h+15*m*(2*b+c+d)+32*n\n"
        "  let R := 5*h^2+n^2*(A+e*h*(22+15*(a+b)))\n"
        "  let T := A*B^2+2*n*(11+15*b)*B-15*e*n^2+30*Q*X\n"
        "  let G := T/5\n"
        "  decide (0 < h ∧ 0 < n ∧ (e = -1 ∨ e = 1) ∧ (e = -1 → m = 0) ∧\n"
        f"    Q = {Q} ∧ A = {A} ∧ R = {R} ∧ G = {G} ∧ T = 5*G ∧\n"
        f"    R/Q = {k} ∧ R%Q = {r} ∧ (G+1)/(6*Q) = {j} ∧ (G+1)%(6*Q) = {s} ∧\n"
        f"    h%3 = {(b-a)%3} ∧ A%5 = {A%5} ∧ decide (|R| < Q) = {str(inside).lower()} ∧\n"
        f"    decide (T = -5) = {str(G == -1).lower()})",
        "true",
    )


def controls():
    if 15*S != 16*B+11:
        raise ValueError("Unexpected center.")
    early = 0, 1, 1, 1, 5, -1, -54086425609737787797192670096048
    if values(*early)[2:] != (-420, -85):
        raise ValueError("Unexpected early left gap.")
    yield probe(*early)
    # Bracket the forbidden target on each lattice, including two exact zeros of R.
    for row, residue in (
        ((-20, 20, 4, 4, 5, -1), 0),
        ((-1, 3, 2, 4, 1, 1), 0),
        ((-3, 1, 2, -1, 5, 1), 6905),
        ((2, 7, -3, -3, 3, -1), -39376),
    ):
        Q, _, R, G = values(*row, 0)
        X, rem = divmod(-1-G, 6*Q)
        if R != residue or not 0 < rem < 6*Q:
            raise ValueError("Unexpected residue or bracketing.")
        for x in (X, X+1):
            yield probe(*row, x)
    b = 86538281479608847961524266048709-S
    c = S-86538278959466910531444358821120
    pairOne = b-4, b, c, c, 233428527, -1, -72682791502051716876094171542330
    Q, _, R, G = values(*pairOne)
    if G != -1 or divmod(R, Q) != (-10155576232, 0):
        raise ValueError("Unexpected exterior quotient.")
    yield probe(*pairOne, inside=False)


CASES = tuple(controls())
SUFFIX = (
    7, 10, 15187,
    "0c2915f9222c7a3c3f94ef199e6fb7d4f61047929b07841053c000f1ebb0c30b",
    793, "9aece91b1eeb447c84608d949f7140b31ece3819c2ff2e5bdde7edea92a50de3",
)
FULL = (
    1493, 3503, 6898832,
    "8d34b6c521c2feb843a515b00299b48800e55808ca65672254148ed5384deb97",
    172088, "4fb74feda31742dda8e752754e3ed48e265e22a7f155e0d325baca555945a5ee",
)


def check(pair, reports, evaluations, *pins):
    PRIMARY["check_prefix"](pair, reports, evaluations, *pins)
    # Two parent tuples wrap onto indented continuation lines.
    lines = [line for line in pair[1].splitlines() if not line.startswith(b" ")]
    count = sum(b" depends on axioms: " in line or line.endswith(b" does not depend on any axioms")
                for line in lines)
    if (count, len(lines)-count) != (reports, evaluations):
        raise ValueError("Unexpected output inventory.")


def stage():
    source = (HERE / "ThreeRangeObstruction.lean").read_text(encoding="utf-8")
    suffix = PRIMARY["FAMILY"]["stage"](source, REPORTS, CASES)
    check(suffix, *SUFFIX)
    return suffix


def extend(parent):
    check(
        parent, 1486, 3493, 6883645,
        "a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a",
        171295, "47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a",
    )
    suffix = stage()
    result = assemble(parent, suffix)
    check(result, *FULL)
    driver = dict(globals(), replay=lambda: result)
    if checked_stage(driver, "ThreeRangeObstruction.lean", *parent) != suffix:
        raise ValueError("Inconsistent integer obstruction stage.")
    return result


def replay():
    return extend(PRIMARY["replay"]())


if __name__ == "__main__":
    verify(*replay(), timeout=5400)
