"""When does a witness count on C code that computes in float? Rule 6 of the dated section of PROPERTIES.md.

At a state whose inputs are exact floats, per output row:

    D = |formula - textbook|          exact: the mistake in the formula
    R = max(|C - formula|, 2^-24 S)   the rounding of the compiled code, with a floor in case it is 0 by luck
    counts  if  D > 0 and D >= 100 R

S is the size of the terms the row is made of. It counts only if the compiled code shows the difference: D >= 100 R gives
|C - textbook| >= D - R >= 0.99 D.

An exact value may be irrational. Then pass a pair (low, high) of fractions that enclose it: D is rounded down and R up.
A row that does not count is UNKNOWN for the C, never VERIFIED.
"""
from bisect import insort
from fractions import Fraction as Q
from math import isfinite, isqrt
from typing import NamedTuple

ULP, FACTOR = Q(1, 2**24), 100          # half the gap between floats, over the value

OVERLOOKED = "an overlooked term lost to rounding in double is not excluded"       # every REFUTED and every FAULT says it
KEEP = 20                       # witnesses kept for one path and one property


GAP, ORDINARY, NOT_COMPARED = "textbook gap", "ordinary", "not compared"      # the class of an undefined witness
ORDER = [None, ORDINARY, NOT_COMPARED, GAP]                                    # None: the formula has a value at every state of it


def place(x):
    """Where a witness stands in its list. Smaller is shown first."""
    return ORDER.index(x.get("class") if isinstance(x, dict) else None)


def finite_first(rows):
    """The rows {path: row} in the order in which the paths are named: by the first witness of each, else as they were."""
    return {k: rows[k] for k in sorted(rows, key=lambda k: place(rows[k].get("witness")))}


class Found:
    """The witnesses of one search on one path: the first KEEP of them in the order of `place`, and how many there were in all."""
    def __init__(self):
        self.kept, self.seen, self.cut = [], 0, None        # cut: why the search stopped before its end

    def add(self, x):
        self.seen += 1
        insort(self.kept, x, key=place)                     # after its equals: the order found stays
        del self.kept[KEEP:]

    def row(self):
        """What the report gets. `witness` is the one that decides, and the first of `witnesses`."""
        out = {"witness": self.kept[0], "witnesses": self.kept, "witnesses seen": self.seen}
        return out | ({"witnesses seen is a lower bound": self.cut} if self.cut else {})


def how_many(row):
    """The witnesses of a row in one line."""
    cut = row.get("witnesses seen is a lower bound")
    return f"{len(row['witnesses'])} kept of {'at least ' if cut else ''}{row['witnesses seen']} seen" + (f" ({cut})" if cut else "")


class Row(NamedTuple):
    D: Q
    R: Q | None                         # None: the C gave inf or NaN, so there is no rounding error to measure
    counts: bool


def ends(x):
    return (Q(x[0]), Q(x[1])) if isinstance(x, tuple) else (Q(x), Q(x))


def gap(x, y):
    """Lower bound of |x - y|."""
    (a, b), (c, d) = ends(x), ends(y)
    return max(a - d, c - b, Q(0))


def spread(x, y):
    """Upper bound of |x - y|."""
    (a, b), (c, d) = ends(x), ends(y)
    return max(b - c, d - a)


def sqrt_ends(x, bits=80):
    """Fractions around sqrt(x), equal if the root is found exactly."""
    x, k = Q(x), 4**bits
    n = x.numerator * x.denominator * k
    low, scale = isqrt(n), x.denominator * 2**bits
    return Q(low, scale), Q(low + (low * low != n), scale)


def row(C, formula, textbook, S):
    """One output row. C is the float the compiled code returned.

    inf or NaN from a formula that has a value is not a witness against the formula: it is rounding, a remark.
    """
    D = gap(formula, textbook)
    if not isfinite(C):
        return Row(D, None, False)
    R = max(spread(Q(float(C)), formula), ULP * ends(S)[1])
    return Row(D, R, D > 0 and D >= FACTOR * R)


def rows(C, formula, textbook, S):
    return [row(*x) for x in zip(C, formula, textbook, S, strict=True)]


def counts(C, formula, textbook, S):
    """A flux witness counts if one of its rows does."""
    return any(r.counts for r in rows(C, formula, textbook, S))


# ---------------------------------------------------------------- S for a flux

def sizes(WL, WR, g, speeds):
    """|FL| + |FR| + max|speed| (|UL| + |UR|) per row. A side with rho = 0 adds nothing, whatever its u and p say."""
    from textbook import T  # here, so that the rule itself needs nothing but the standard library

    top = max((abs(Q(s)) for s in speeds), default=Q(0))
    out = [Q(0)] * 4
    for W in (WL, WR):
        if W[0] != 0:
            out = [s + abs(f) + top * abs(q) for s, f, q in zip(out, T.flux(W, g), T.cons(W, g))]
    return out


def vacuum_speeds(WL, WR, g, aL, aR):
    """The exact wave speeds of the vacuum solution, for `sizes`. Only the gas sides have any."""
    out = []
    if WL[0] != 0:
        out += [WL[1] - aL, WL[1] + 2 * aL / (g - 1)]
    if WR[0] != 0:
        out += [WR[1] - 2 * aR / (g - 1), WR[1] + aR]
    return out


# ---------------------------------------------------------------- the other kinds of witness

def inequality(C_margin, terms):
    """For an inequality sum(terms) >= 0 (H8, H9, H14). C_margin: the same sum from the values the C computed.

    The amount of the violation replaces D. A strict inequality that fails with equality (sum = 0) never counts.
    """
    total = sum(map(Q, terms))
    return row(C_margin, total, max(total, Q(0)), sum(abs(Q(x)) for x in terms))


def undefined(C, textbook, S):
    """H13, one row: the formula divides by an exact zero, so it has no value to compare the C with.

    Counts if the C gives inf or NaN, or a value off the textbook by the rule with R = 2^-24 S. If not: "formula only".
    textbook=None: the textbook has no value at this state either. Then only inf or NaN counts, and S is not used.
    """
    if not isfinite(C):
        return True
    if textbook is None:
        return False
    D = gap(Q(float(C)), textbook)
    return D > 0 and D >= FACTOR * ULP * ends(S)[1]


def jump(C0, C1, A0, A1, B0, B1, S0, S1):
    """H5, one row: formula A is used at x0, formula B at x1, two neighbouring floats on the two sides of a tie.

    A0 = A(x0), A1 = A(x1), B0 = B(x0), B1 = B(x1) exact; C0, C1 from the compiled code. Counts if |B1 - A0| is more
    than 100 R plus the change of each formula over the step. Then A and B differ at x0 and at x1 by more than 100 R.
    The caller checks that the exact path and the path of the C agree at x0 and at x1.
    """
    if not (isfinite(C0) and isfinite(C1)):
        return False
    R = max(spread(Q(float(C0)), A0), spread(Q(float(C1)), B1), ULP * ends(S0)[1], ULP * ends(S1)[1])
    return gap(B1, A0) > FACTOR * R + spread(A1, A0) + spread(B1, B0)
