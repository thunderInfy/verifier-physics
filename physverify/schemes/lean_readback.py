"""Read-back of a Lean statement the judge wrote (trusted; an independent path).

The line printed for a claim takes its numbers from the spec. The statement Lean checks is built separately
(`lean_cert.py`), and before this module nothing compared the two: an error in the builder (say, the upper end
of the CFL range halved) left "[0, 1]" printed with "proven (Lean)" beside it, although Lean had proved the
claim on [0, 1/2] only. Here the claim is recovered from the statement TEXT alone, by a small parser of its own
that shares nothing with the builder (no call into `lean_cert`, none of its variables), and compared exactly, in
Fractions, with what the spec states. On a disagreement `lean_cert.certify` does not upgrade the guarantee.

Only the positivity family is read back so far (`positivity`): the statement

    ∀ lam : ℝ, 0 < lam → LO ≤ (A * lam) → (A * lam) ≤ HI → PhysVerify.Scheme.NonnegComb (fun w : Fin 5 → ℝ => H)

or its negation `¬ (...)` for a refuted claim. Recovered: the quantified parameter (lam) and its conditions
(lam > 0, LO <= A lam <= HI, that is nu = A lam in [LO, HI]), the conclusion's predicate and whether the whole
statement is negated. Not recovered: the update H inside the conclusion (that the function Lean was given is the
spec's update is still the builder's serialization, `lean_cert.real`).
"""

from __future__ import annotations

import re
from fractions import Fraction

DISAGREES = "statement read-back disagrees (a bug in lean_cert.py)"
_INT = re.compile(r"\((-?\d+) : ℝ\)")
_FRAC = re.compile(r"\(\((-?\d+) : ℝ\) / (\d+)\)")
_CONCLUSION = "PhysVerify.Scheme.NonnegComb (fun w : Fin 5 → ℝ => "


class Unreadable(ValueError):
    """The text is not a statement of the family's shape; the message says where it stops being one."""


def _rational(text: str) -> Fraction:
    """A real literal as Lean reads it: `(n : ℝ)` or `((n : ℝ) / d)`."""
    if m := _INT.fullmatch(text):
        return Fraction(int(m[1]))
    if (m := _FRAC.fullmatch(text)) and int(m[2]) != 0:
        return Fraction(int(m[1]), int(m[2]))
    raise Unreadable(f"not a rational literal: {text[:60]!r}")


def _balanced(text: str) -> bool:
    depth = 0
    for ch in text:
        depth += (ch == "(") - (ch == ")")
        if depth < 0:
            return False
    return depth == 0


def _implications(text: str) -> list[str]:
    """`A → B → C` split at the arrows outside every parenthesis."""
    parts, depth, start, i = [], 0, 0, 0
    while i < len(text):
        ch = text[i]
        depth += (ch == "(") - (ch == ")")
        if depth == 0 and text.startswith(" → ", i):
            parts.append(text[start:i])
            i = start = i + 3
            continue
        i += 1
    return parts + [text[start:]]


def _scaled_lam(text: str) -> Fraction:
    """A from `(A * lam)`."""
    if not (text.startswith("(") and text.endswith(" * lam)")):
        raise Unreadable(f"not a multiple of lam: {text[:60]!r}")
    return _rational(text[1:-len(" * lam)")])


def positivity(statement: str) -> dict:
    """What a positivity statement says, from its text: {"negated", "a", "lo", "hi"} with nu = a*lam in
    [lo, hi] for every lam > 0 (Fractions). Raises Unreadable if the text has another shape: another binder,
    a missing, extra or reordered hypothesis, another conclusion."""
    s = statement
    negated = s.startswith("¬ (") and s.endswith(")") and _balanced(s[3:-1])
    if negated:
        s = s[3:-1]
    binder = "∀ lam : ℝ, "
    if not s.startswith(binder):
        raise Unreadable("the statement does not quantify over lam alone")
    parts = _implications(s[len(binder):])
    if len(parts) != 4:
        raise Unreadable(f"{len(parts) - 1} hypotheses, not the three of a positivity statement")
    positive, lower, upper, conclusion = parts
    if positive != "0 < lam":
        raise Unreadable(f"first hypothesis is {positive[:60]!r}, not 0 < lam")
    lo_text, sep, nu_lo = lower.partition(" ≤ ")
    nu_hi, sep2, hi_text = upper.rpartition(" ≤ ")
    if not (sep and sep2):
        raise Unreadable("a bound on nu is not a non-strict inequality")
    a, a2 = _scaled_lam(nu_lo), _scaled_lam(nu_hi)
    if a != a2:
        raise Unreadable(f"the two bounds are on different multiples of lam ({a} and {a2})")
    if not (conclusion.startswith(_CONCLUSION) and conclusion.endswith(")") and _balanced(conclusion)):
        raise Unreadable("the conclusion is not NonnegComb of a five-point update")
    return {"negated": negated, "a": a, "lo": _rational(lo_text), "hi": _rational(hi_text)}


def positivity_claimed(spec: dict, refuted: bool) -> dict:
    """The same four things as the spec states them: the range is claims.positive_cfl; nu = a*dt/dx with a the
    speed of the PDE's linear flux, taken here as f(1) - f(0) by evaluating the flux (not through the check's
    polynomial normal form, which is what the statement's builder uses)."""
    from . import checks, limiters
    lo, hi = (Fraction(x) for x in spec["claims"]["positive_cfl"])
    f = checks.pde_flux(spec)
    f1, f0 = limiters.evaluate(f, {"u": Fraction(1)}), limiters.evaluate(f, {"u": Fraction(0)})
    if f1 is None or f0 is None:
        raise Unreadable("the flux has no rational value at u = 0 or u = 1")
    return {"negated": refuted, "a": f1 - f0, "lo": lo, "hi": hi}


def positivity_disagreement(spec: dict, refuted: bool, statement: str) -> tuple[dict | None, str]:
    """(what the statement says, "") if it is the spec's claim, else (None or the reading, what differs)."""
    try:
        said = positivity(statement)
        claimed = positivity_claimed(spec, refuted)
    except (Unreadable, KeyError, ValueError, ZeroDivisionError) as ex:
        return None, f"not readable: {ex}"
    names = {"negated": "negation", "a": "a in nu = a*lam", "lo": "lower end of the range", "hi": "upper end of the range"}
    diff = [f"{names[k]}: the statement has {said[k]}, the spec {claimed[k]}" for k in names if said[k] != claimed[k]]
    return said, "; ".join(diff)


def positivity_line(said: dict, theorem: str) -> str:
    """One line for the report: the quantified conditions as read back from the statement Lean checked."""
    body = (f"for all lam > 0 with nu = {said['a']}*lam in [{said['lo']}, {said['hi']}], the update is a "
            "non-negative combination of its stencil values")
    return f"Lean statement {theorem}, read back: " + (f"it is not the case that {body}" if said["negated"] else body)
