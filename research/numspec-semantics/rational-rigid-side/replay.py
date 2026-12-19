"""Replay single-interface rigidity and check its boundaries with exact rationals."""

from fractions import Fraction
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
MINIMUM = run_path(str(HERE.parent / "rational-output-minimum/replay.py"))
FAMILY = MINIMUM["FAMILY"]
check_inventory = MINIMUM["check_inventory"]
PRIVATE = (
    "rigidSide_num_bound",
    "rigidSide_integer",
    "rigidSide_unit",
    "rigidSide_distances",
    "rigidSide_lattice",
    "rigidSide_oriented",
)
REPORTS = FAMILY["FIXED"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + ("rigid_side",)),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)


def controls():
    limit = 10**32 - 1
    height = Fraction(limit, 3 * (limit - 1))
    x = Fraction(limit - 1)
    y = x + 1
    r = height / y
    # Scaling down by x keeps the box and positivity but loses the ratio cap.
    for rate, p, q, z, capped, expected, rigid in (
        (r, x, y, -x, True, r, True),
        (r, -y, -x, x, True, r, True),
        (r, x, y, 1 - x, True, 0, False),
        (r*x, x/x, y/x, -x/x, False, r/x, False),
    ):
        def value(t):
            return max(abs(t), abs(z)) * (t - z)

        contribution = rate * (value(q) - value(p)) - (q - p)
        shape = (0 < p and q == p + 1 and z == -p) or (q < 0 and p == q - 1 and z == -q)
        if not (rate > 0 and p <= q and (rate*limit <= Fraction(41, 100)) == capped
                and all(rate*abs(t) <= height and abs(t.numerator) <= limit for t in (p, q, z))
                and contribution == expected and shape == rigid):
            raise ValueError("Unexpected single-interface control.")
        yield (
            f"let r : ℚ := {rate}\n"
            f"  let p : ℚ := {p}\n"
            f"  let q : ℚ := {q}\n"
            f"  let z : ℚ := {z}\n"
            f"  let gain := r * (threeG q z - threeG p z) - (q - p)\n"
            f"  let shape := (0 < p ∧ q = p + 1 ∧ z = -p) ∨ (q < 0 ∧ p = q - 1 ∧ z = -q)\n"
            f"  decide (0 < r ∧ p ≤ q ∧ r * refutationLimit {'≤' if capped else '>'} 41/100 ∧ "
            f"r * |p| ≤ heightProposal ∧ r * |q| ≤ heightProposal ∧ r * |z| ≤ heightProposal ∧ "
            f"p.num.natAbs < 10^32 ∧ q.num.natAbs < 10^32 ∧ z.num.natAbs < 10^32 ∧ "
            f"gain = {expected} ∧ {'shape' if rigid else '¬shape'})",
            "true",
        )


CASES = tuple(controls())


def replay() -> tuple[bytes, bytes]:
    prefix = MINIMUM["replay"]()
    check_inventory(prefix[0], 601, 404)
    if len(prefix[1]) != 62173:
        raise ValueError("Unexpected minimum transcript length.")
    source = (HERE / "RigidSide.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 7, 4)
    module, expected = MINIMUM["assemble"](prefix, suffix)
    check_inventory(module, 608, 408)
    return module, expected


if __name__ == "__main__":
    FAMILY["FIXED"]["HEIGHT"]["DISTINGUISH"]["DIAGNOSIS"]["verify"](*replay())
