"""The checker's size bounds: inputs past them are refused, never left without an answer.

docs/FAULTS.md (2026-11-30, inputs without a verdict; tools/no_answer_sweep.py) found short inputs on which the
checker computes without a bound of time or size: a decimal literal with a huge exponent, an integer power with a
huge exponent, an exact expansion that explodes, min/max nested deep, a number too long to print, an overflow of
the numeric library. The bounds below were fixed by the team, far above anything the repository's own inputs use
(largest decimal exponent 18, largest integer exponent 4, deepest nesting of abs/min/max/minmod 3).

Each is a POLICY LIMIT OF THE CHECKER, not a mathematical claim about the input: an input past a bound may well
be meaningful, and the checker says only that it does not compute with it. A refusal is `OutsideBounds`, a
ValueError (the class of every refusal of the parser), raised where the bound is met; its message names the
bound, the value met, and where the bound is defined (this module and the constant's name). It is never a
verdict. One bound is not a refusal: past MAX_SIGN_CELLS a claim is UNKNOWN (see its comment). This module
imports nothing of the package.
"""

from __future__ import annotations

import re
from fractions import Fraction

MAX_DECIMAL_EXPONENT = 300        # |e| of a decimal literal 1.5e<e> (the parser, and schemes' params)
MAX_POWER_EXPONENT = 32           # |k| of an integer power x^k carried out exactly
MAX_EXPANSION_TERMS = 20_000      # terms of an exact expansion (a product of polynomials)
MAX_COEFFICIENT_BITS = 20_000     # bits of a numerator or denominator of an exact coefficient
MAX_PIECEWISE_DEPTH = 7           # nesting of abs, min, max, minmod, counted at parse. A resource limit: measured in
# benchmark/differential/fix1/nesting_after.json (the walks share repeated subtrees), every probe of depths 2 to 7
# and the balanced minmod tree of depth 3 gets an answer or a refusal within the sweep's 10 s. Depth 8 is measured
# in benchmark/differential/fix1/nesting_after2.json (`minmod_as_numerical_flux_seconds`, 10 s and 2 GiB a probe):
# minmod 8 deep as a numerical flux had no answer on physverify/ of 75a37a8 (its probe records "exception: the
# process ended with code -11") and answers in 4.1 s after; minmod 7 deep there took 6.81 s before, 2.7 s after.
# The observation that set the bound to 7 at commit 45dc512e (no answer in 10 s at depth 8) was never saved as data.
# Before the walks shared subtrees (nesting_bound.json) minmod had no answer from depth 4 and the bound was 8.
MAX_NESTING = 64                  # brackets open at once, plus the signs in a row before one operand, in a formula of a
# scheme spec. Counted in the text before anything parses it (schemes.read_spec): the parser is recursive, and a
# text with 3,000 brackets ran out of the language's stack. The repository's specs reach 24.
MAX_TREE_DEPTH = 200              # height of the parsed tree of such a formula: a sum of n terms has height n, and
# the walks over a tree are recursive too. The repository's specs reach 104.
MAX_LEAN_TERM_CHARS = 1_000_000   # characters of one expression written as a Lean `Expr` term (expr.to_lean). The
# term is a tree: a subexpression written several times is written out each time (minmod nested d deep: about
# 45,000 characters at d = 3, 370,000 at 4, 2.9 million at 5, 23 million at 6).
MAX_SIGN_CELLS = 256              # sign cells of one split of |.| into cases (schemes.checks.sign_cells). The one
# bound here that is not a refusal: past it the claim is UNKNOWN (poly.Undecided, "not decided"), not "input
# refused", because the input itself is within every bound and well formed; only the way the checker decides
# it (sign cells, not pruned, so |.| on independent arguments multiplies them) runs out of budget, and another
# method could still decide it. The repository's specs reach at most 32 cells (burgers-rusanov), the balanced
# minmod tree of depth 2 in a numerical flux 169, of depth 3 far more.
# the language's own limit on printing an integer (sys.get_int_max_str_digits, 4300 by default): a ValueError
# from it that reaches a caller is turned into a refusal by `printable`
PRINT_LIMIT_MESSAGE = "Exceeds the limit ("

HERE = "physverify/limits.py"


class OutsideBounds(ValueError):
    """A refusal: the input is outside the checker's bounds. Not a verdict, and not a statement about the
    input's mathematics."""


def refuse(what: str, value, constant: str) -> OutsideBounds:
    """The refusal for `what` = `value`, past the bound named `constant` of this module."""
    bound = globals()[constant]
    return OutsideBounds(f"outside the checker's bounds: {what}, {value}, bound {bound} ({HERE} {constant} = "
                         f"{bound}; a policy limit of the checker, not a mathematical claim about the input)")


_EXP = re.compile(r"[eE]([-+]?)(\d+)$")


def decimal_exponent_ok(text: str) -> None:
    """Refuse a decimal literal whose exponent exceeds MAX_DECIMAL_EXPONENT in size, from its text, before
    anything converts it (Fraction('1e999999999') computes 10^999999999 exactly)."""
    m = _EXP.search(text.strip())
    if not m:
        return
    digits = m.group(2).lstrip("0") or "0"
    if len(digits) > len(str(MAX_DECIMAL_EXPONENT)) or int(digits) > MAX_DECIMAL_EXPONENT:
        shown = m.group(1) + (digits if len(digits) <= 20 else digits[:20] + "...")
        raise refuse("the exponent of the decimal literal " + (text if len(text) <= 40 else text[:40] + "..."),
                     shown, "MAX_DECIMAL_EXPONENT")


def fraction(value) -> Fraction:
    """Fraction(value), with a decimal text first checked against MAX_DECIMAL_EXPONENT."""
    if isinstance(value, str):
        decimal_exponent_ok(value)
    return Fraction(value)


def power_ok(k: int, where: str) -> None:
    if abs(k) > MAX_POWER_EXPONENT:
        raise refuse(f"the integer exponent of a power ({where})", k, "MAX_POWER_EXPONENT")


def terms_ok(n: int, where: str) -> None:
    if n > MAX_EXPANSION_TERMS:
        raise refuse(f"the number of terms of an exact expansion ({where})", f"more than {n - 1}", "MAX_EXPANSION_TERMS")


def coefficient_ok(c: Fraction, where: str) -> None:
    bits = max(c.numerator.bit_length(), c.denominator.bit_length())
    if bits > MAX_COEFFICIENT_BITS:
        raise refuse(f"the size of an exact coefficient ({where})", f"{bits} bits", "MAX_COEFFICIENT_BITS")


def depth_ok(depth: int, name: str) -> None:
    if depth > MAX_PIECEWISE_DEPTH:
        raise refuse(f"the nesting depth of abs, min, max and minmod (at {name})", depth, "MAX_PIECEWISE_DEPTH")


def nesting_ok(text: str, where: str) -> None:
    """Refuse a formula with more than MAX_NESTING brackets open at once (signs in a row count as brackets), from
    its text."""
    opened = signs = 0
    for c in text:
        opened += (c == "(") - (c == ")")
        signs = signs + 1 if c in "+-" else signs if c.isspace() or c == "(" else 0
        if opened + signs > MAX_NESTING:
            raise refuse(f"the nesting of brackets and signs in {where}", f"more than {MAX_NESTING}", "MAX_NESTING")


def tree_ok(tree, where: str) -> None:
    """Refuse a parsed formula (nodes with `args`) higher than MAX_TREE_DEPTH, without recursion. A node met again at
    no greater depth is not walked again."""
    deepest, stack = {}, [(tree, 1)]
    while stack:
        node, depth = stack.pop()
        if depth > MAX_TREE_DEPTH:
            raise refuse(f"the height of the tree of {where}", f"more than {MAX_TREE_DEPTH}", "MAX_TREE_DEPTH")
        if deepest.get(id(node), 0) < depth:
            deepest[id(node)] = depth
            stack.extend((a, depth + 1) for a in node.args)


def lean_term_ok(n: int) -> None:
    if n > MAX_LEAN_TERM_CHARS:
        raise refuse("the length of an expression written as a Lean term (expr.to_lean)", f"more than {n - 1} characters",
                     "MAX_LEAN_TERM_CHARS")


def printable(x) -> str:
    """str(x), refusing (not raising the language's ValueError) for a number too long to print."""
    try:
        return str(x)
    except ValueError as ex:
        if PRINT_LIMIT_MESSAGE not in str(ex):
            raise
        raise OutsideBounds(f"outside the checker's bounds: printing a number of more than the language's "
                            f"{_digits()} digits ({HERE} PRINT_LIMIT_MESSAGE, the language's limit "
                            "sys.get_int_max_str_digits; a policy limit of the checker, not a mathematical claim "
                            "about the input)") from None


def _digits() -> int:
    import sys
    return sys.get_int_max_str_digits()


def refuse_unprintable(ex: Exception) -> None:
    """Re-raise the language's ValueError on printing a long integer as a refusal; anything else unchanged."""
    if isinstance(ex, ValueError) and not isinstance(ex, OutsideBounds) and PRINT_LIMIT_MESSAGE in str(ex):
        raise OutsideBounds(f"outside the checker's bounds: printing a number of more than the language's "
                            f"{_digits()} digits ({HERE} PRINT_LIMIT_MESSAGE; a policy limit of the checker, not a "
                            "mathematical claim about the input)") from None
