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
    "compact_reversal_data",
)
PUBLIC = (
    "compactPair", "compactPair_fields", "compactPair_exact", "compactPair_inputs",
    "compactPair_rounded", "compactPair_check", "compactPair_checkRounded_iff",
    "compactPair_false_refutation", "compactPair_boundary",
    "compactOne", "compactTwo", "compactHigh", "compactHigh_trace",
    "compactDyadic_false_refutation", "compactDyadic_verdict_lower",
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


def exception_controls():
    quarter = Fraction(1, 4)
    q = Fraction(1, 2**106)
    s = Fraction(19 * 2**106, 16)
    for p in (1, 2, 210, 211, 212, 213):
        if p == 1:
            name, step, limit = "compactOne", quarter, quarter
            a, b, x, y = Fraction(-1), Fraction(-1, 2), quarter, Fraction(1, 2)
            gap, outputs = Fraction(13, 64), (Fraction(1, 8), Fraction(0))
        elif p == 2:
            name, step, limit = "compactTwo", quarter, quarter
            a, b, x, y = Fraction(-1), Fraction(-1), Fraction(-3, 16), Fraction(-1, 8)
            gap, outputs = Fraction(3, 64), (Fraction(-1, 4), Fraction(-3, 8))
        else:
            name, step, limit = "compactHigh", q/4, Fraction(19, 64)
            a, b, x, y = s, -s, 90*q, 91*q
            gap = 45*q/64
            outputs = {210: (66*q, 67*q), 213: (63*q, 64*q)}.get(p, (64*q, 63*q))

        u, v = (a, x, b), (a, y, b)
        rn = ROUNDING["Trace"](p).rn
        if not (FAMILY["fits"](step, 33) and all(FAMILY["fits"](z, 32) for z in u+v)
                and all(z.denominator.bit_count() == 1 and rn(z) == z for z in (step,) + u + v)
                and 0 < step and max(step*abs(z) for z in u+v) == limit
                and all(i <= j for i, j in zip(u, v, strict=True))):
            raise ValueError(f"Invalid {name} inputs or guards at {p} bits.")
        exact = tuple(FAMILY["update"](step, t) for t in (u, v))
        rows = tuple(ROUNDING["update"](rn, step, t) for t in (u, v))
        hit = p in (1, 2, 211, 212)
        if not (exact[1] - exact[0] == gap > 0 and tuple(row[-1] for row in rows) == outputs
                and (outputs[1] < outputs[0]) == hit):
            raise ValueError(f"Unexpected {name} updates at {p} bits.")

        for field, t, h, row in zip(("u", "v"), (u, v), exact, rows, strict=True):
            right, left, diff, change, result = row
            yield (
                f"let w := {name}\n"
                f"  let t := w.{field}\n"
                f"  let R := RN {p}\n"
                f"  let f := evalRounded {p}\n"
                "  let r := f t.2.1 t.2.2 Paper.localFlux\n"
                "  let l := f t.1 t.2.1 Paper.localFlux\n"
                f"  decide (w.lam = {step} ∧ t = ({a}, {t[1]}, {b}) ∧\n"
                "    R w.lam = w.lam ∧ Prod.map R (Prod.map R R) t = t ∧\n"
                f"    r = {right} ∧ l = {left} ∧ R (r-l) = {diff} ∧\n"
                f"    R (w.lam * R (r-l)) = {change} ∧ H Paper.localFlux w.lam t = {h} ∧\n"
                f"    HRounded {p} Paper.localFlux w.lam t = {result})",
                "true",
            )
        quarter_hit = str(hit and limit <= quarter).lower()
        verdict = str(hit).lower()
        yield (
            f"let w := {name}\n"
            "  let h := H Paper.localFlux w.lam\n"
            f"  let hit := fun c => checkRounded {p} ⟨Paper.localFlux, c⟩ w\n"
            f"  (decide (0 < w.lam ∧ inBox w.lam ({limit}) w.u ∧ inBox w.lam ({limit}) w.v ∧\n"
            f"    ordered w.u w.v ∧ h w.v - h w.u = {gap}),\n"
            "    check ⟨Paper.localFlux, 1/3⟩ w, hit (1/4), hit (19/64), hit (1/3))",
            f"(true, false, {quarter_hit}, {verdict}, {verdict})",
        )


CASES = tuple(controls()) + tuple(exception_controls())


def replay() -> tuple[bytes, bytes]:
    prefix = SHARP["replay"]()
    check_inventory(prefix[0], 763, 595)
    if sha256(prefix[0]).hexdigest() != PARENT_SOURCE:
        raise ValueError("Unexpected sharp source.")
    if len(prefix[1]) != 81511 or sha256(prefix[1]).hexdigest() != PARENT_TRANSCRIPT:
        raise ValueError("Unexpected sharp transcript.")
    source = (HERE / "CompactReversal.lean").read_text(encoding="utf-8")
    suffix = SHARP["REVERSAL"]["FAMILY"]["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 22, 43)
    module, expected = SHARP["assemble"](prefix, suffix)
    check_inventory(module, 785, 638)
    return module, expected


if __name__ == "__main__":
    verify(*replay(), timeout=1800)
