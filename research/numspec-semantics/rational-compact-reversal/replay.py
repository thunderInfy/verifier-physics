"""Check compact dyadic false refutations and compare exact rational traces."""

from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from runpy import run_path

HERE = Path(__file__).resolve().parent
SHARP = run_path(str(HERE.parent / "rational-dyadic-sharp/replay.py"))
ROUNDING = SHARP["ROUNDING"]
FAMILY = SHARP["FAMILY"]
check_inventory = SHARP["check_inventory"]
verify = SHARP["verify"]
PARENT_SOURCE = "b90748489c458664eb786837406d1528b322db92966cfbbd5a51d6a6bb31fe64"
PARENT_TRANSCRIPT = "5f330a00e6d446d5a28e661eb1babb057586251e4c1478db60a3be1cf6234f4d"
PRIVATE = (
    "compact_center", "compact_square_bound", "compact_trace",
    "compact_index", "compact_sum", "compact_finish",
)
PUBLIC = (
    "compactPair", "compactPair_fields", "compactPair_exact", "compactPair_inputs",
    "compactPair_rounded", "compactPair_check", "compactPair_checkRounded_iff",
    "compactPair_false_refutation", "compactPair_boundary",
)
REPORTS = SHARP["MINIMUM"]["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in PRIVATE + PUBLIC),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)


def controls():
    scale = Fraction(2**106)
    step = 1 / (4*scale)
    if not (step.denominator == 2**108 and FAMILY["fits"](step, 33)
            and not FAMILY["fits"](step, 32)):
        raise ValueError("Unexpected step budget.")
    for p in range(3, 211):
        t = scale / 2**p
        u = (scale, -5*t/4, scale)
        v = (scale, -t, scale)
        rn = ROUNDING["Trace"](p).rn
        if not (all(FAMILY["fits"](q, 32) and q.denominator.bit_count() == 1 for q in u+v)
                and all(rn(q) == q for q in (step,) + u + v)
                and all(x <= y for x, y in zip(u, v, strict=True))
                and step > 0 and max(step*abs(q) for q in u+v) == Fraction(1, 4)):
            raise ValueError(f"Invalid inputs or guards at {p} bits.")

        exact = tuple(FAMILY["update"](step, w) for w in (u, v))
        rows = tuple(ROUNDING["update"](rn, step, w) for w in (u, v))
        if not (exact[1] - exact[0] == 3*t/16 > 0 and rows[0][-1] - rows[1][-1] == t/4 > 0):
            raise ValueError(f"Incorrect gaps at {p} bits.")
        focused = p in (3, 4, 53, 104, 105, 106, 113, 210)
        for field, w, h, row, s in zip(("u", "v"), (u, v), exact, rows, (t, Fraction(0)), strict=True):
            a, b, _ = w
            total = rn(rn(a*a) + rn(b*b))
            jump = rn(a-b)
            right, left, diff, change, result = row
            if not (total == a*a and jump == a+2*s
                    and right == -a*a/4-a*s and left == 3*a*a/4+a*s
                    and diff == right-left and change == step*diff
                    and result == b-change == a/4-t+s/4):
                raise ValueError(f"Unexpected {field} trace at {p} bits.")
            if focused:
                yield (
                    f"let w := compactPair {p}\n"
                    f"  let u := w.{field}\n"
                    "  let a := u.1\n"
                    "  let b := u.2.1\n"
                    f"  let R := RN {p}\n"
                    f"  let f := evalRounded {p}\n"
                    "  let x := f b u.2.2 Paper.localFlux\n"
                    "  let y := f a b Paper.localFlux\n"
                    f"  decide (u = ({a}, {b}, {a}) ∧ w.lam = {step} ∧\n"
                    "    R a = a ∧ R b = b ∧ R w.lam = w.lam ∧\n"
                    f"    R (R (a*a) + R (b*b)) = {total} ∧ R (a-b) = {jump} ∧\n"
                    f"    x = {right} ∧ y = {left} ∧ R (x-y) = {diff} ∧\n"
                    f"    R (w.lam * R (x-y)) = {change} ∧ H Paper.localFlux w.lam u = {h} ∧\n"
                    f"    HRounded {p} Paper.localFlux w.lam u = {result})",
                    "true",
                )
        if focused:
            yield (
                f"let w := compactPair {p}\n"
                f"  let hit := fun c => checkRounded {p} ⟨Paper.localFlux, c⟩ w\n"
                f"  (check operationClaim w, hit (1/8), checkRounded {p} operationClaim w, hit (1/3))",
                "(false, false, true, true)",
            )

    x = -5 * (scale / 2**211) / 4
    if not (x.denominator == 2**107 > 10**32 and not FAMILY["fits"](x, 32)):
        raise ValueError("Expected the first center to exceed the budget at 211 bits.")
    yield "(compactPair 211).u.2.1.den", str(x.denominator)


CASES = tuple(controls())


def replay() -> tuple[bytes, bytes]:
    prefix = SHARP["replay"]()
    check_inventory(prefix[0], 763, 595)
    if sha256(prefix[0]).hexdigest() != PARENT_SOURCE:
        raise ValueError("Unexpected sharp source.")
    if len(prefix[1]) != 81511 or sha256(prefix[1]).hexdigest() != PARENT_TRANSCRIPT:
        raise ValueError("Unexpected sharp transcript.")
    source = (HERE / "CompactReversal.lean").read_text(encoding="utf-8")
    suffix = SHARP["REVERSAL"]["FAMILY"]["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 15, 25)
    module, expected = SHARP["assemble"](prefix, suffix)
    check_inventory(module, 778, 620)
    return module, expected


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
