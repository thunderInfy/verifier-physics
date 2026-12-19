"""Replay the absolute error, dyadic scaling and even-grid gap proofs."""

from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
PARENT = run_path(str(HERE.parent / "rational-verdict-upper/replay.py"))
assemble = PARENT["assemble"]
check_inventory = PARENT["check_inventory"]
verify = PARENT["verify"]
PARENT_SOURCE = "101247bf8f0256da16c466b37a11e910ff506d9f4c787906abbc243546cf911c"
PARENT_TRANSCRIPT = "4fa55b71bcc67056ec11fd384bdd40223ce8603d603ffba38507a6bf117d921c"

PRIVATE = ("nearestEvenInt_add_even",)
PUBLIC = ("RN_mul_zpow", "RN_abs_pow", "RN_binade_gap", "RN_binade_gap_105")
REPORTS = PARENT["SHARP"]["MINIMUM"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)


def controls(p, k):
    rn = PARENT["ROUNDING"]["Trace"](p).rn
    lo = Fraction(2)**k
    hi = 2*lo
    w = Fraction(2)**(k + 1 - p)
    scale = Fraction(2)**(-k)
    positive = (lo, lo + w/2, lo + 2*w/3, lo + 3*w/2, hi - w/2, hi)
    expected = (lo, lo, lo + w, lo + 2*w, hi, hi)

    def signed(values):
        return tuple(-x for x in reversed(values)) + (Fraction(0),) + values

    xs = signed(positive)
    ys = tuple(map(rn, xs))
    if (ys != signed(expected)
            or any(abs(x) > hi or abs(y - x) > w/2 or rn(scale*x) != scale*y
                   for x, y in zip(xs, ys, strict=True))):
        raise ValueError(f"Unexpected error or scaling at {p} bits and exponent {k}.")
    yield (
        f"let xs : List ℚ := [{', '.join(map(str, xs))}]\n"
        f"  let ys := xs.map (RN {p})\n"
        f"  let s := (2 : ℚ)^({-k} : ℤ)\n"
        f"  decide (ys = [{', '.join(map(str, ys))}] ∧\n"
        f"    (xs.zip ys).all (fun (x, y) => decide (|x| ≤ {hi} ∧\n"
        f"      |y - x| ≤ (2 : ℚ)^({k - p} : ℤ) ∧ RN {p} (s*x) = s*y)) = true)",
        "true",
    )

    # For the specialization take a whole unit, including the reverse shift.
    h = Fraction(1) if k == 105 and p >= 214 else 2*w
    a = lo + w/2
    b = a + h
    c = hi - 3*w/2
    d = hi - w/2
    if (not lo <= a < a+w < b < hi or not lo <= c < d < hi < c+h
            or (h/(2*w)).denominator != 1 or rn(b) - rn(a) != h
            or rn(d) - rn(c) > h or rn(a+w) - rn(a) != 2*w):
        raise ValueError(f"Unexpected grid gap at {p} bits and exponent {k}.")
    yield (
        f"let r := RN {p}\n"
        f"  let w : ℚ := {w}\n"
        f"  let h : ℚ := {h}\n"
        f"  let a : ℚ := {a}\n"
        f"  let b : ℚ := {b}\n"
        f"  let c : ℚ := {c}\n"
        f"  let d : ℚ := {d}\n"
        f"  decide ({lo} ≤ a ∧ a+w < b ∧ b < {hi} ∧ b-a = h ∧ h = 2*{h/(2*w)}*w ∧\n"
        f"    r b - r a ≤ h ∧ r a - r b ≤ -h ∧ r a - r a ≤ 0 ∧\n"
        f"    {lo} ≤ c ∧ c < d ∧ d < {hi} ∧ {hi} < c+h ∧ d-c ≤ h ∧ r d - r c ≤ h ∧\n"
        f"    r (a+w) - r a = 2*w ∧ w < r (a+w) - r a)",
        "true",
    )


CASES = tuple(case for p in (3, 214, 215, 219) for k in (-7, 105) for case in controls(p, k))


def stage() -> tuple[bytes, bytes]:
    source = (HERE / "RoundBinade.lean").read_text(encoding="utf-8")
    suffix = PARENT["FAMILY"]["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 5, 16)
    return suffix


def replay() -> tuple[bytes, bytes]:
    prefix = PARENT["replay"]()
    source, expected = prefix
    check_inventory(source, 803, 649)
    if len(source) != 940904 or sha256(source).hexdigest() != PARENT_SOURCE:
        raise ValueError("Unexpected parent source.")
    if len(expected) != 85885 or sha256(expected).hexdigest() != PARENT_TRANSCRIPT:
        raise ValueError("Unexpected parent transcript.")
    module, expected = assemble(prefix, stage())
    check_inventory(module, 808, 665)
    return module, expected


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
