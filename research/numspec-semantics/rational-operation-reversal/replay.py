"""Replay the executable local reversal after the law and family proofs."""

from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
LAW = run_path(str(HERE.parent / "rational-operation-law/replay.py"))
ROUNDING = LAW["PARENT"]
MINIMUM = ROUNDING["PARENT"]
FAMILY = MINIMUM["SATURATION"]["load_driver"]("rational-operation-family", MINIMUM)
assemble = LAW["assemble"]
check_inventory = LAW["check_inventory"]
verify = LAW["verify"]
PARENT_MODULE_SHA256 = "668d600e6f59a1cec176d7d286e07f929d8a82ed917c13b56a04e7b4ed95d50d"
PARENT_SHA256 = "aa89b583678e20a251317c0bf277826a80fe8ce980592cef27ff04b9eadce227"


def parents():
    common = MINIMUM["replay"]()
    check_inventory(common[0], 679, 485)
    if len(common[1]) != 71212:
        raise ValueError("Unexpected denominator minimum transcript length.")
    with patch.dict(MINIMUM, replay=lambda: common):
        law = LAW["replay"]()
        check_inventory(law[0], 700, 508)
        if not all(full.startswith(prefix) for full, prefix in zip(law, common, strict=True)):
            raise ValueError("Inconsistent denominator minimum prefix in the law replay.")
        family = MINIMUM["checked_stage"](FAMILY, "OperationFamily.lean", *common)
    check_inventory(family[0], 12, 11)
    module, expected = assemble(law, family)
    check_inventory(module, 712, 519)
    if sha256(module).hexdigest() != PARENT_MODULE_SHA256:
        raise ValueError("Unexpected combined parent module.")
    if len(expected) != 74612 or sha256(expected).hexdigest() != PARENT_SHA256:
        raise ValueError("Unexpected combined parent transcript.")
    return module, expected


PRIVATE = ("reciprocal_den_le", "operationPair_step_antitone")
NAMES = (
    "RN_operationRoundLaw", "operationUpdate_eq_HRounded", "operationPair_inputs",
    "operationPair_gaps", "operationPair_checkRounded_iff", "operationPair_check",
    "operationPair_checkOutput", "reciprocal_den_le", "operationPair_eventually",
    "operationPair_step_antitone", "operationPair_decoded_bound", "operationPair_decoded",
    "operationPair_boundary", "operationPair_all_decoded_iff",
)
REPORTS = MINIMUM["PRODUCER"]["standard"](
    (f"NumSpec.Edge.{name}" for name in NAMES),
    {f"NumSpec.Edge.{name}" for name in PRIVATE},
)


def verdicts(p, r, u, v, exact, rounded):
    minimum = Fraction(1, 10**32 - 1)
    third = Fraction(1, 3)
    for c in (minimum, Fraction(1, 8), Fraction(1, 4), third, Fraction(1, 2)):
        arg = list(str(c).encode("ascii"))
        if not (0 < c and max(c.numerator, c.denominator) < 10**32 and len(arg) <= 65):
            raise ValueError(f"Invalid proposal {c}.")
        hu, hv = (all(r*abs(z) <= c for z in w) for w in (u, v))
        order = all(x <= y for x, y in zip(u, v, strict=True))
        guards = r > 0 and hu and hv and order
        hit = guards and rounded[1] < rounded[0]
        refuted = guards and exact[1] < exact[0]
        index = ROUNDING["FAMILY"]["index"]
        output = guards and index(p, exact[1]) < index(p, exact[0])
        if (hu != (r <= c) or hv != hu or not order or hit != hu or refuted or output
                or (c == minimum and hit != (p >= 108))):
            raise ValueError(f"Unexpected guards or verdicts at {p} bits for {c}.")
        results = [True, c <= third, r > 0, hu, hv, order, hit, refuted, output]
        yield (
            f"(unpackProposal {arg}).map fun c =>\n"
            f"  let w := operationPair {p}\n"
            "  let s : Claim := ⟨Paper.localFlux, c⟩\n"
            f"  [decide (c = {c}), decide (c ≤ 1/3), decide (0 < w.lam),\n"
            "   decide (inBox w.lam c w.u), decide (inBox w.lam c w.v), decide (ordered w.u w.v),\n"
            f"   checkRounded {p} s w, check s w, checkOutput {p} s w]",
            f"some {str(results).lower()}",
        )


def controls():
    one = Fraction(1)
    for p in (3, 53, 107, 108, 113):
        t = Fraction(1, 2**p)
        r = 2*t
        u, v = (one, -t-2*t*t, one), (one, -t, one)
        trace = ROUNDING["Trace"](p)
        rn = trace.rn
        if any(rn(z) != z for z in (r,) + u + v):
            raise ValueError(f"Inexact input at {p} bits.")
        exact = tuple(ROUNDING["FAMILY"]["update"](r, w) for w in (u, v))
        rows = tuple(ROUNDING["update"](rn, r, w) for w in (u, v))
        rounded = tuple(row[-1] for row in rows)
        if not (exact[1] - exact[0] == (1-r)*2*t*t > 0
                and rounded == (-u[1], -v[1]) and rounded[0] - rounded[1] == 2*t*t > 0):
            raise ValueError(f"Unexpected gaps at {p} bits.")
        yield trace.comparison()
        for field, w, s, h, row in zip(("u", "v"), (u, v), (t, 0), exact, rows, strict=True):
            right, left, diff, change, result = row
            b = w[1]
            jump = rn(one-b)
            square = rn(b*b)
            if not (square == (1+4*s)*t*t and rn(one+square) == 1 and jump == 1+2*s
                    and right == -one/4-s and left == 3*one/4+s and diff == -jump
                    and change == 2*b and h == b+r*(1-b)):
                raise ValueError(f"Unexpected trace for {field} at {p} bits.")
            yield (
                f"let w := operationPair {p}\n"
                f"  let z := w.{field}\n"
                f"  let rnd := RN {p}\n"
                f"  let f := evalRounded {p}\n"
                "  let a := f z.2.1 z.2.2 Paper.localFlux\n"
                "  let b := f z.1 z.2.1 Paper.localFlux\n"
                "  let d := rnd (a - b)\n"
                f"  decide (w.lam = {r} ∧ z = (1, {b}, 1) ∧ rnd w.lam = w.lam ∧\n"
                "    Prod.map rnd (Prod.map rnd rnd) z = z ∧\n"
                f"    rnd (z.2.1 * z.2.1) = {square} ∧ rnd (1 - z.2.1) = {jump} ∧\n"
                f"    a = {right} ∧ b = {left} ∧ d = {diff} ∧ rnd (w.lam * d) = {change} ∧\n"
                f"    H Paper.localFlux w.lam z = {h} ∧ HRounded {p} Paper.localFlux w.lam z = {result})",
                "true",
            )
        yield from verdicts(p, r, u, v, exact, rounded)


CASES = tuple(controls())


def replay() -> tuple[bytes, bytes]:
    prefix = parents()
    source = (HERE / "OperationReversal.lean").read_text(encoding="utf-8")
    suffix = FAMILY["stage"](source, REPORTS, CASES)
    check_inventory(suffix[0], 14, 40)
    module, expected = assemble(prefix, suffix)
    check_inventory(module, 726, 559)
    return module, expected


if __name__ == "__main__":
    verify(*replay())
