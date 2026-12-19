"""Replay the conditional step bound and check the candidate intervals exactly."""

from fractions import Fraction
from math import floor
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
MINIMUM = run_path(str(HERE.parent / "rational-output-minimum/replay.py"))
FAMILY = MINIMUM["FAMILY"]
check_inventory = MINIMUM["check_inventory"]
PRIVATE = (
    "stepDen_candidates",
    "stepDen_reduce",
    "stepDen_boundaries",
    "stepDen_outputs",
    "stepDen_window",
    "stepDen_unique",
)
REPORTS = FAMILY["FIXED"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + ("denominator_obstruction",)),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

D = 10**32 - 2
HEIGHT = Fraction(D + 1, 3*D)
S = 2**108
BOUND = 3799999999999999999999999999999945
FLOORS = {
    10: 21634570243895115118877068038414,
    11: 19667791130813741017160970944012,
    12: 18028808536579262599064223365344,
}


def check_candidates():
    # Write t = n-k. Both t and k are positive and (3*t+2*k)*D < BOUND.
    cap = (BOUND - 1) // D
    candidates = []
    for k in range(1, cap // 2 + 1):
        for t in range(1, (cap - 2*k) // 3 + 1):
            lower = (3*t + 2*k)*D
            if lower < S*t:
                candidates.append((t+k, k))
    if candidates != [(10, 1), (11, 1), (12, 1), (13, 1)]:
        raise ValueError(f"Unexpected numerator and slack pairs {candidates}.")

    for n, k in candidates:
        lower = (3*n-k)*D
        first = lower + (k-lower) % (3*n)
        if first >= S*(n-k) or not (first == BOUND if n == 13 else first < BOUND):
            raise ValueError(f"Unexpected first denominator for {n}.")
        if n in FLOORS:
            c = Fraction(2, 9*n)
            left = 3*S*(c - (c+n-1)/lower)
            right = 3*S*c
            f = FLOORS[n]
            if not (floor(left) == f and f < left < right < f+4):
                raise ValueError(f"Unexpected scaled residuals for {n}.")


def index(p, z):
    return floor(2**(p+1)*z + Fraction(1, 2))


def controls():
    update = MINIMUM["DROP"]["update"]
    triple = MINIMUM["DROP"]["triple_term"]
    for n, expected in ((10, [106]), (11, [105]), (12, [105]), (13, [105, 106])):
        lower = (3*n-1)*D
        b = lower + (1-lower) % (3*n)
        x = Fraction(b-1, 3*n)
        r = Fraction(n, b)
        if not (x > 0 and x.denominator == 1 and r.denominator == b
                and 3*r*x < 1 and r*(x+1) <= HEIGHT and S*(r*(3*x+1)-1) > 1):
            raise ValueError(f"Invalid step guards for {n}.")
        c = Fraction(2, 9*n)
        top = x/3+c-c/b
        bottom = top-Fraction(n-1, b)
        for u, v, outputs in (
            ((-x, x, -x), (-x, x+1, -x), (top, bottom)),
            ((x, -x-1, x), (x, -x, x), (-bottom, -top)),
        ):
            a, z = update(r, u), update(r, v)
            hits = [p for p in range(107) if index(p, z) < index(p, a)]
            if (a, z) != outputs or hits != expected:
                raise ValueError(f"Unexpected flux or hits for {n} at {u}.")
            if n in (10, 13):
                yield (
                    f"let stepDenRatio : ℚ := {r}\n"
                    f"  let a := H Paper.localFlux stepDenRatio {triple(u)}\n"
                    f"  let z := H Paper.localFlux stepDenRatio {triple(v)}\n"
                    "  let hit := fun p => decide (proposalIndex p z < proposalIndex p a)\n"
                    f"  (decide (stepDenRatio.den = {b} ∧ a = {a} ∧ z = {z}), hit 105, hit 106)",
                    f"(true, {str(105 in hits).lower()}, {str(106 in hits).lower()})",
                )


CASES = tuple(controls())


def replay() -> tuple[bytes, bytes]:
    prefix = MINIMUM["replay"]()
    check_inventory(prefix[0], 601, 404)
    if len(prefix[1]) != 62173:
        raise ValueError("Unexpected minimum transcript length.")
    check_candidates()
    source = (HERE / "DenominatorObstruction.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 7, 4)
    module, expected = MINIMUM["assemble"](prefix, suffix)
    check_inventory(module, 608, 408)
    return module, expected


if __name__ == "__main__":
    FAMILY["FIXED"]["HEIGHT"]["DISTINGUISH"]["DIAGNOSIS"]["verify"](*replay())
