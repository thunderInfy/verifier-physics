"""Replay exact spacing, outer flux and center update margins offline."""

from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-dyadic-sharp/replay.py"))
PARENT_SOURCE = "b90748489c458664eb786837406d1528b322db92966cfbbd5a51d6a6bb31fe64"
PARENT_TRANSCRIPT = "5f330a00e6d446d5a28e661eb1babb057586251e4c1478db60a3be1cf6234f4d"
PRODUCER = PARENT["MINIMUM"]["PRODUCER"]
FAMILY = PARENT["FAMILY"]
check_inventory = PARENT["check_inventory"]
assemble = PARENT["assemble"]
verify = PARENT["verify"]

PRIVATE = (
    "margin_size", "margin_grid", "margin_weight", "margin_residual",
    "margin_signed_square", "margin_neighbor", "margin_center_bound",
)
PUBLIC = ("margin_spacing", "margin_outer", "margin_center")
REPORTS = PRODUCER["reports"](
    (("NumSpec.Edge.MarginState", "depends on axioms: [propext]"),)
) + PRODUCER["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)

N = 10**32


def sample(s, t, y, a, c, factor=1):
    if not all(FAMILY["fits"](x, 32) and x.denominator.bit_count() == 1
               for x in (s, t, y, a, c)):
        raise ValueError("Expected compact dyadic states.")
    h = t - s
    b = max(abs(s), abs(t))
    d = max(s.denominator, t.denominator)
    if not (h >= Fraction(1, d) > Fraction(1, N) and b <= N*h):
        raise ValueError("Unexpected spacing.")

    outer = max(b, abs(y))
    center = max(b, abs(a), abs(c))
    r = 1 / (3 * factor * center)
    f, g = (FAMILY["flux"](x, y) for x in (s, t))
    u, v = (FAMILY["update"](r, (a, x, c)) for x in (s, t))
    if not (0 < r*center <= Fraction(1, 3) and g-f >= outer**2 / (8*N**2)
            and v-u >= center / (6*N**2)):
        raise ValueError("Unexpected exact margin.")

    return (
        f"let s : ℚ := {s}\n"
        f"  let t : ℚ := {t}\n"
        f"  let y : ℚ := {y}\n"
        f"  let a : ℚ := {a}\n"
        f"  let c : ℚ := {c}\n"
        f"  let r : ℚ := {r}\n"
        "  let b := max |s| |t|\n"
        "  let m := max b |y|\n"
        "  let w := max b (max |a| |c|)\n"
        "  let flux := fun x => eval x y Paper.localFlux\n"
        "  let update := fun x => H Paper.localFlux r (a,x,c)\n"
        f"  decide (max s.den t.den = {d} ∧ t-s = {h} ∧ 1/10^32 < t-s ∧\n"
        f"    b ≤ 10^32 * (t-s) ∧ m = {outer} ∧ w = {center} ∧ 0 < r ∧ r*w ≤ 1/3 ∧\n"
        f"    flux s = {f} ∧ flux t = {g} ∧ update s = {u} ∧ update t = {v} ∧\n"
        "    m^2 / (8 * 10^64) ≤ flux t - flux s ∧\n"
        "    w / (6 * 10^64) ≤ update t - update s)",
        "true",
    )


def controls():
    z, one = Fraction(0), Fraction(1)
    h = Fraction(1, 2**106)
    top = Fraction(N - 1)
    # Touch and cross the sonic points at the finest allowed spacing.
    for y in (-one, one):
        for s, t in ((-one-h, -one), (-one, -one+h), (-one-h, -one+h),
                     (one-h, one), (one, one+h), (-one-h, one+h)):
            yield sample(s, t, y, y, y)
    yield sample(-h, h, z, z, z)
    yield sample(z, h, top, -top, one)
    yield sample(-h, z, -top, one, top, 2)
    yield sample(-top, top, one, z, -h)
    # Attain B = N h with either endpoint on the finer grid.
    yield sample(top*h, N*h, -top*h, -top*h, -top*h)
    yield sample(-N*h, -top*h, -N*h, top*h, top*h)


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "VerdictMargins.lean").read_text(encoding="utf-8")
    suffix = PARENT["REVERSAL"]["FAMILY"]["stage"](source, REPORTS, tuple(controls()))
    check_inventory(suffix[0], 11, 18)
    return suffix


def replay() -> tuple[bytes, bytes]:
    prefix = PARENT["replay"]()
    check_inventory(prefix[0], 763, 595)
    if sha256(prefix[0]).hexdigest() != PARENT_SOURCE:
        raise ValueError("Unexpected parent source.")
    if len(prefix[1]) != 81511 or sha256(prefix[1]).hexdigest() != PARENT_TRANSCRIPT:
        raise ValueError("Unexpected parent transcript.")
    module, expected = assemble(prefix, stage())
    check_inventory(module, 774, 613)
    return module, expected


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
