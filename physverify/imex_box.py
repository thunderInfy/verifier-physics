"""IMEX (additive Runge-Kutta) order of a PRINTED pair under box semantics: reading (a) of the IMEX stage 2 entry.

THE QUESTION. A pair (A_E, b_E) explicit, (A_I, b_I) harvested from code is printed to some number of decimal
digits. Reading (a) of benchmark/prereg/20261209T105719Z-imex-stage2.md (d) asks whether SOME exact pair within
its printed half-ulp box has IMEX order p on the coloured trees. Entries follow rk_box's typed-entry convention
(rk_box.entry): a decimal literal with d digits after the point is the closed interval of half-width 5*10^-(d+1)
around its exact decimal value; an integer or a fraction "a/b" (or an int / Fraction) is exact; a binary float is
refused. Every printed decimal entry is its own box variable, even when two entries print the same digits.

STRUCTURE. On and above the diagonal of A_E every entry must read as 0 (A_E strictly lower triangular, as
irk_imex.imex_order requires; anything else is refused) and is an exact structural zero, whether printed "0" or
"0.000". On and above the diagonal of A_I a printed zero ("0", "0.000") is an exact structural zero (rk_box's rule
for implicit tables); any other entry there is read like every other entry. Below the diagonal and in b_E, b_I a
printed "0.000" is a box entry. Box variables are numbered A_E row-major (below the diagonal), then b_E, then A_I
row-major (all of it), then b_I; this order fixes the witness tie order (rk_box) and so points_tried.

THE CONDITIONS. One per coloured tree of irk_imex.coloured_trees(p) (2, 4, 14 trees up to p = 1, 2, 3): the
residual sum_i b^{col(root)}_i Phi_i(t) - 1/gamma(t), Phi_i(leaf) = 1, a child of colour C contributing
sum_j A^C_ij Phi_j(child), expanded as a polynomial with rational coefficients in the box variables. This is the
AUTONOMOUS form, the default of irk_imex.imex_order (check_c=False): no row-sum condition c_E = c_I, no given c,
and nothing else is added. Order p > IMEX_MAX_ORDER = 3 (the stage-1 cap) is refused.

n AND m (top-level integers of every certificate and of the returned dict):
  n = the number of box variables, i.e. the decimal entries of A_E, b_E, A_I, b_I that are not structural zeros
      (exact entries, integers and fractions, are not variables);
  m = the number of coloured-tree conditions whose EXPANDED polynomial still contains a box variable. A condition
      that holds identically, involves only exact entries, or whose box variables cancel in the expansion is
      checked exactly (it is a number) and is NOT counted in m; a nonzero one is a box-wide REFUTED.
  benchmark/imex_s2/NM_CONVENTION.md sets this rule beside the predictions entry's (c) convention.

THE VERDICTS (rk_box's semantics, its search reused unchanged: rk_box.Problem / rk_box._Search):
* route "box_wide", REFUTED: some condition's enclosure over the WHOLE printed box (natural, then mean-value form)
  excludes 0. Never a refutation from a sub-box or a point.
* route "exact": n = 0 (every entry exact; the pair is a point): the verdict is irk_imex.imex_order's on the same
  pair (check_c=False), cross-checked against our own constant conditions. Or n > 0 with m = 0: every condition is a
  number, each holds exactly, so every pair in the printed box has order p.
* route "exact_witness" (a1), VERIFIED: rk_box's exact-witness search (the simplest rationals of each half-ulp
  box, then the written decimal, points in order of increasing rank sum); at the witness every condition is 0
  exactly.
* route "krawczyk" (a2), VERIFIED: rk_box's LP start, Gauss-Newton, free sets of complete pivoting and Krawczyk
  test: uniqueness is certified only in the free entries' sub-box X, the other n - m box entries fixed at the
  Newton point's values (inside their boxes); the system is square (m free entries for the m conditions) and holds
  every condition that involves a box entry (all equalities of the claim in one system).
* UNKNOWN otherwise, with the reason; with n < m and no witness the reason says "fewer decimal entries (n) than
  conditions that involve them (m): no square system" (rk_box's words). When the search reached Gauss-Newton, the
  verdict carries "jacobian_rank": the numerical rank of the system's Jacobian at the Newton point (at the printed
  values if Newton failed; float64 SVD after scaling rows and columns to unit max-norm, cut at RANK_RTOL = 1e-9
  of the largest singular value; a diagnostic, nothing certified rests on it). With n >= m and that rank below m
  the reason says "coloured conditions dependent: Jacobian rank r < m = M at the Newton point (numerical rank), no
  square regular system". Reason text and that key only; no verdict depends on them.

LITERAL VARIABLES (imex_order_box_lit; prereg addendum (c) item 3 of the IMEX stage 2 entry). The box variables
are the source's decimal literals, not the entries: `literals` lists the named ones in order ({name: "d.ddd"}; a
name is one variable wherever it is used), and every decimal literal written inside an entry is one more variable
per occurrence (identical strings at different positions are NOT tied), named by its entry ("A_E[3][1]") or
"A_E[3][1]#k" (k-th from the left) when the entry holds several; a minus written directly before a literal belongs
to it. Every entry is an expression over those, integers and exact rationals ("11/18" is exact), with + - * / ^ **
and parentheses, read as an exact polynomial in the literal variables: a divisor or exponent must be constant
(division by a literal, rational-function entries, is refused, not implemented) and a function (sqrt, ...) is
refused (closed-form irrationals are class S and take the exact field path). The structure rule is the entry-wise
one applied to an entry's value at the printed literals: on or above the diagonal of A_E it must be 0, and on or
above the diagonal of A_I a value 0 is a structural zero (recorded in "assumptions" when it involves a literal).
The search variables are the listed literals used in some non-structural entry (listed order), then the unnamed
ones (A_E row-major, b_E, A_I, b_I); everything else (enclosures, witness, Krawczyk, texts, routes, m) is as above
over these variables, so "the listed entries fixed" of the (a2) text are listed literal variables. Counts:
  n = the number of literal variables (addendum (c) item 3): one per listed literal used in a non-structural
      entry, plus one per unnamed decimal literal occurrence in a non-structural entry; = the box variables
      searched over (counted also when the order is refused);
  n_in_conditions = the literal variables that appear in some coloured-tree condition after expansion (a literal
      used only in entries that drop out of every expanded condition is not counted; None when the order is
      refused);
  n_named = every literal listed in `literals` (unnamed occurrences not included);
  m = as above. With n < m and no witness the UNKNOWN reason is rk_box's "fewer decimal entries (n) than
      conditions that involve them (m)", or, when n >= m > n_in_conditions, "fewer literal variables in the
      conditions (n_in_conditions = k) than conditions that involve them (m = M): no square system". The rank
      reason fires with n_in_conditions >= m. Reasons end "(n = N, n_in_conditions = K, m = M)".
With every entry its own unnamed literal the search, verdict, route, n, m and certificate are the entry-wise
reader's; the reason differs only by the n_in_conditions in its counts.
Not read here (refused, not a verdict on the claim): an entry with a literal in a divisor or exponent (a rational
function of the literals, which addendum (c) item 3 allows). A name bound to an expression rather than a decimal
literal is not a literal variable; the input builder inlines it into the entries.
A VERIFIED never says the decimal pair has the property: the texts are, for (a2), the entry's (d)(a2) sentence
verbatim, "an exact order-p tableau x* in the box, the root certified unique in sub-box X with the listed entries
fixed at the listed values, has the property", and for (a1) the same with the exact witness in place of the root.

THE RE-CHECK. Every VERIFIED and REFUTED, and the n and m (literal input: also n_in_conditions and n_named) of
every verdict that counted them, are re-derived by
physverify/imex_box_recheck.py, which shares no code with this module or rk_box.py (its own coloured trees by
grafting, its own polynomial expansion for n, m and the exact checks, rk_box_recheck's interval forward-mode
arithmetic for enclosures and the Krawczyk image). A failure there is UNKNOWN('certificate failed re-check: ...').

LIMITS (policy limits, not claims about any input; a hit is UNKNOWN('limit: ...') with n and m counted):
  IMEX_MAX_STAGES = 8 stages per side (rk_box.MAX_STAGES and irk.MAX_STAGES; NOT rk_box.MAX_STAGES_IMPLICIT = 4,
      which bounds the Leibniz determinant of the R(inf) row, and no determinant is formed here);
  IMEX_MAX_SECONDS = 60 s of wall time per verdict;
  IMEX_MAX_WITNESS_POINTS = 512 is rk_box's MAX_WITNESS_POINTS: the reused witness search reads rk_box's constant,
      so this name records the value in force (checked at import) rather than sets it (rk_box.py is unchanged);
  IMEX_MAX_FREE_SETS = 4: the first 4 of rk_box's free sets (its list holds up to 20) are tried.
  And one search change against rk_box: Gauss-Newton starts at the printed values (u = 0, so the first point is the
  least 2-norm change) instead of rk_box's LP start (least max-norm change, exact simplex). Both are search only
  (nothing certified rests on the point). Why: on stage-1-sized pairs the exact simplex took 16 s of a 5-stage
  order-3 verdict, and each Krawczyk attempt on a 20 x 20 system 1-3 s. Cost: rk_box's LP-based UNKNOWN ("the
  conditions linearized at the printed values need max |u| > 1") does not occur here; such a box ends in "the
  least-change point leaves the box" or a failed Krawczyk test instead, UNKNOWN either way.
  Measured on the 2-CPU VM (tests/test_imex_box.py): non-degenerate synthetic order-2 pairs of 4..8 stages
  (24..80 box entries) certify on the first free set in under 1 s; the slow path, a 6-stage order-3 pair with
  42 box entries whose system is singular (every free set fails), ends in about 16 s.
  A NOTE ON REGULARITY (not a limit, a property of the conditions): n >= m is necessary for (a2), not sufficient.
  The coloured conditions can be dependent at the exact pair: with c_E = c_I the order-3 coupling conditions are
  (ARS443's exact Jacobian has rank 14 of 20), and with b_E = b_I and c_E = c_I already order 2 is (E[E] - E[I] -
  I[E] + I[I] is stationary there). Then no square regular system exists and (a2) is UNKNOWN; only (a1) decides.
"""

from __future__ import annotations

import keyword
import re
import time
import unicodedata
from fractions import Fraction

from . import irk_imex, rk_box
from .rk_box import Unsupported, _ivstr, _padd, _pconst, _pmul, _pvars, _shown, _widths
from .schemes.checks import REFUTED, UNKNOWN, VERIFIED

IMEX_MAX_ORDER = irk_imex.IMEX_MAX_ORDER     # 3: the stage-1 cap of IMEX order conditions
IMEX_MAX_STAGES = 8                          # stages per side
IMEX_MAX_SECONDS = 60.0                      # wall time of one verdict
IMEX_MAX_WITNESS_POINTS = 512                # = rk_box.MAX_WITNESS_POINTS (the reused search reads rk_box's)
IMEX_MAX_FREE_SETS = 4                       # free sets tried (the first 4 of rk_box's list)
assert IMEX_MAX_WITNESS_POINTS == rk_box.MAX_WITNESS_POINTS and IMEX_MAX_FREE_SETS <= rk_box.MAX_FREE_SETS
LIT_MAX_POWER = 16                           # largest integer exponent read in a literal-variable entry
RANK_RTOL = 1e-9                             # relative singular-value cut of the numerical Jacobian rank

C_CONVENTION = ("autonomous form, as irk_imex.imex_order(check_c=False): coloured-tree conditions only; "
                "no c_E = c_I row-sum condition and no given c")
ROUTE_BOX = {"exact": "printed", "box_wide": "printed", "exact_witness": "witness", "krawczyk": "krawczyk_X"}


class ImexProblem(rk_box.Problem):
    """rk_box.Problem's interface (names, center, half, conditions) for an IMEX pair: the box variables of
    A_E, b_E, A_I, b_I and one condition per coloured tree. Raises Unsupported on a malformed pair."""

    def __init__(self, AE, bE, AI, bI, p: int):
        self.p = p
        self.names, self.center, self.half = [], [], []
        self.extra, self.assumptions = [], []
        self.implicit, self.claim_extra, self.detA = False, None, None
        self.form = "imex"
        if not isinstance(bE, list) or not isinstance(bI, list) or not isinstance(AE, list) \
                or not isinstance(AI, list):
            raise Unsupported("an IMEX pair: A_E, A_I (s rows of s) and b_E, b_I (s entries) as lists")
        s = len(bE)
        if s < 1 or len(bI) != s:
            raise Unsupported(f"b_E has {s} entries and b_I {len(bI)}: both need the same s >= 1")
        for nm, A in (("A_E", AE), ("A_I", AI)):
            if len(A) != s or any(not isinstance(r, list) or len(r) != s for r in A):
                raise Unsupported(f"{nm} must be {s} x {s}")
        self.s, self.raw = s, (AE, bE, AI, bI)
        self._read_tables(AE, bE, AI, bI)
        self.A, self.b = self.tabs["I"]
        if isinstance(p, int) and not isinstance(p, bool) and 1 <= p <= IMEX_MAX_ORDER:
            self.conditions = self._coloured_conditions()
        else:
            self.conditions = None          # n is counted; the order is refused by the caller

    def _read_tables(self, AE, bE, AI, bI):
        """Sets self.tabs = {"E": (A_E, b_E), "I": (A_I, b_I)} as polynomials and the box variables (entry-wise)."""
        s = self.s
        upper = [(i + 1, j + 1) for i in range(s) for j in range(i, s) if rk_box.entry(AE[i][j])[0] != 0]
        if upper:
            raise Unsupported(f"A_E is not strictly lower triangular (nonzero at {upper})")
        zI = [[j >= i and rk_box.entry(AI[i][j])[0] == 0 for j in range(s)] for i in range(s)]
        for nm, A, z in (("A_E", AE, [[j >= i for j in range(s)] for i in range(s)]), ("A_I", AI, zI)):
            self.assumptions += [{"entry": f"{nm}[{i + 1}][{j + 1}]", "printed": str(A[i][j]), "value": "0"}
                                 for i in range(s) for j in range(i, s)
                                 if z[i][j] and rk_box.entry(A[i][j])[1] != 0]
        AEp = [[{} if j >= i else self._poly(f"A_E[{i + 1}][{j + 1}]", AE[i][j]) for j in range(s)]
               for i in range(s)]
        bEp = [self._poly(f"b_E[{i + 1}]", x) for i, x in enumerate(bE)]
        AIp = [[{} if zI[i][j] else self._poly(f"A_I[{i + 1}][{j + 1}]", AI[i][j]) for j in range(s)]
               for i in range(s)]
        bIp = [self._poly(f"b_I[{i + 1}]", x) for i, x in enumerate(bI)]
        self.tabs = {"E": (AEp, bEp), "I": (AIp, bIp)}

    def n_count(self):
        """n: every box variable (entry-wise convention)."""
        return len(self.names)

    def exact_tables(self):
        """The four tables as exact text (only when there is no box variable)."""
        return [_exact_text(x) for x in self.raw]

    def _coloured_conditions(self):
        s, phi, rows = self.s, {}, {}

        def row(col, i, label):
            key = (col, i, label)
            if key not in rows:
                acc, A, w = {}, self.tabs[col][0], weights(label)
                for j in range(s):
                    if A[i][j]:
                        acc = _padd(acc, _pmul(A[i][j], w[j]))
                rows[key] = acc
            return rows[key]

        def weights(label):
            if label not in phi:
                vec = [_pconst(1)] * s
                for ch in irk_imex._cchildren(label):
                    vec = [_pmul(vec[i], row(ch[0], i, ch)) for i in range(s)]
                phi[label] = vec
            return phi[label]

        out = []
        for label, _n, gamma in irk_imex.coloured_trees(self.p):
            w, b = weights(label), self.tabs[label[0]][1]
            g = _pconst(Fraction(-1, gamma))
            for i in range(s):
                g = _padd(g, _pmul(b[i], w[i]))
            out.append((label, g, Fraction(1, gamma)))
        return out

    def m(self) -> int:
        """Conditions whose expanded polynomial contains a box variable."""
        return sum(1 for _lab, g, _r in self.conditions if _pvars(g))


# ---------------------------------------------------------------- literal-variable input (addendum (c) item 3)

_TOKEN = re.compile(r"\s*(?:(?P<dec>\d+\.\d+)|(?P<int>\d+)|(?P<name>[^\W\d]\w*)|(?P<op>\*\*|[-+*/^()]))")


class _Parser:
    """Recursive descent over integers, decimal literals d.ddd, names, + - * / ^ ** and parentheses into a tree:
    ("num", Fraction) | ("lit", text) | ("var", name) | (op, a, b) with op in add sub mul div pow | ("neg", a).
    A unary minus written directly before a decimal literal (not followed by a power) is part of that literal
    ("-0.25" is the literal -0.25, the same set of tables as minus the literal 0.25). Refused: function calls
    (sqrt and every other: closed-form irrationals are class S, decided by the exact field path), implicit
    multiplication ("2γ"), exponent notation, names not listed."""

    def __init__(self, src: str, names, where: str):
        self.src, self.names, self.where = src, names, where
        self.t, pos, src = [], 0, src.rstrip()
        while pos < len(src):
            mt = _TOKEN.match(src, pos)
            if not mt:
                self.fail(f"cannot read from {src[pos:]!r} (integers, decimals d.ddd, listed names, + - * / ^ ** "
                          "and parentheses)")
            self.t.append((mt.lastgroup, mt[mt.lastgroup]))
            pos = mt.end()
        self.i = 0

    def fail(self, why):
        raise Unsupported(f"{self.where} = {self.src!r}: {why}")

    def peek(self, k=0):
        return self.t[self.i + k] if self.i + k < len(self.t) else (None, None)

    def take(self):
        tok = self.peek()
        self.i += 1
        return tok

    def parse(self):
        if not self.t:
            self.fail("empty expression")
        e = self.expr()
        if self.i < len(self.t):
            kind, v = self.peek()
            self.fail("implicit multiplication (write the *)" if kind in ("dec", "int", "name") or v == "("
                      else f"unexpected {v!r}")
        return e

    def expr(self):
        a = self.term()
        while self.peek() in (("op", "+"), ("op", "-")):
            op = self.take()[1]
            a = ("add" if op == "+" else "sub", a, self.term())
        return a

    def term(self):
        a = self.unary()
        while self.peek() in (("op", "*"), ("op", "/")):
            op = self.take()[1]
            a = ("mul" if op == "*" else "div", a, self.unary())
        return a

    def unary(self):
        tok = self.peek()
        if tok == ("op", "-"):
            self.take()
            if self.peek()[0] == "dec" and self.peek(1) not in (("op", "^"), ("op", "**")):
                return ("lit", "-" + self.take()[1])
            return ("neg", self.unary())
        if tok == ("op", "+"):
            self.take()
            return self.unary()
        return self.power()

    def power(self):
        a = self.atom()
        if self.peek() in (("op", "^"), ("op", "**")):
            self.take()
            return ("pow", a, self.unary())
        return a

    def atom(self):
        kind, v = self.take()
        if kind == "dec":
            return ("lit", v)
        if kind == "int":
            return ("num", Fraction(int(v)))
        if kind == "name":
            if self.peek() == ("op", "("):
                self.fail(f"function {v}(...) refused: entries here are polynomials in the literals (a closed "
                          "form such as sqrt is class S and goes to the exact field path)")
            if v not in self.names:
                self.fail(f"name {v!r} is not a listed literal")
            return ("var", v)
        if (kind, v) == ("op", "("):
            e = self.expr()
            if self.take() != ("op", ")"):
                self.fail("unbalanced parentheses")
            return e
        self.fail("unexpected end" if kind is None else f"unexpected {v!r}")


def _lits_in(t):
    """The unnamed literal leaves of a tree, left to right."""
    if t[0] == "lit":
        return [t]
    return [x for c in t[1:] if isinstance(c, tuple) for x in _lits_in(c)]


def _names_in(t):
    if t[0] == "var":
        return {t[1]}
    return set().union(*[_names_in(c) for c in t[1:] if isinstance(c, tuple)])


class LitProblem(ImexProblem):
    """The box variables are the source's decimal literals (module docstring, LITERAL VARIABLES): `literals`, an
    ordered {name: decimal text}, plus one variable per unnamed decimal literal occurrence in an entry; every entry
    is an expression over those, integers and exact rationals, read as a polynomial in the literal variables."""

    def __init__(self, literals, AE, bE, AI, bI, p: int):
        if not isinstance(literals, dict):
            raise Unsupported("literals: an ordered {name: decimal literal text}")
        self.literals = {}
        for nm, txt in literals.items():
            if not isinstance(nm, str) or not nm.isidentifier() or keyword.iskeyword(nm) \
                    or unicodedata.normalize("NFKC", nm) != nm:
                raise Unsupported(f"literal name {nm!r}: an identifier in NFKC form, not a keyword")
            if rk_box.entry(txt)[1] == 0:
                raise Unsupported(f"literal {nm} = {txt!r}: not a decimal literal d.ddd (write exact constants "
                                  "into the entries)")
            self.literals[nm] = str(txt).strip()
        super().__init__(AE, bE, AI, bI, p)

    def _tree(self, where, x):
        if isinstance(x, bool) or isinstance(x, float):
            raise Unsupported(f"{where} = {x!r}: a binary float is not a printed decimal; give the entry as text")
        if isinstance(x, (int, Fraction)):
            return ("num", Fraction(x))
        if not isinstance(x, str):
            raise Unsupported(f"{where} = {x!r}: expected an expression (text), an int or a Fraction")
        return _Parser(x, self.literals, where).parse()

    def _value(self, t, where):
        """The exact value of a tree at the printed literals; a divisor must be a constant (no literal)."""
        op = t[0]
        if op == "num":
            return t[1]
        if op == "lit":
            return rk_box.entry(t[1])[0]
        if op == "var":
            return rk_box.entry(self.literals[t[1]])[0]
        if op == "neg":
            return -self._value(t[1], where)
        a = self._value(t[1], where)
        if op == "div" or op == "pow":
            if _lits_in(t[2]) or _names_in(t[2]):
                raise Unsupported(f"{where}: {'division by' if op == 'div' else 'an exponent with'} a decimal "
                                  "literal: this reader takes polynomial entries in the literal variables "
                                  "(rational-function entries are not implemented)")
            b = self._value(t[2], where)
            if op == "div":
                if b == 0:
                    raise Unsupported(f"{where}: division by zero")
                return a / b
            if b.denominator != 1 or not 0 <= b <= LIT_MAX_POWER:
                raise Unsupported(f"{where}: exponent {b} (an integer 0..{LIT_MAX_POWER} is read)")
            return a ** int(b)
        b = self._value(t[2], where)
        return a + b if op == "add" else a - b if op == "sub" else a * b

    def _expand(self, t, idx):
        """The tree as a polynomial in the box variables (idx: variable name -> index; leaves carry names)."""
        op = t[0]
        if op == "num":
            return _pconst(t[1])
        if op == "var":
            return rk_box._pvar(idx[t[1]])
        if op == "neg":
            return {k: -v for k, v in self._expand(t[1], idx).items()}
        a = self._expand(t[1], idx)
        if op == "div":
            return {k: v / self._value(t[2], "") for k, v in a.items()}
        if op == "pow":
            out = _pconst(1)
            for _ in range(int(self._value(t[2], ""))):
                out = _pmul(out, a)
            return out
        b = self._expand(t[2], idx)
        if op == "sub":
            b = {k: -v for k, v in b.items()}
        return _padd(a, b) if op in ("add", "sub") else _pmul(a, b)

    def _read_tables(self, AE, bE, AI, bI):
        s = self.s
        cells = []                       # (table, i, j or None, where, tree, value)
        for nm, A in (("A_E", AE), ("A_I", AI)):
            for i in range(s):
                for j in range(s):
                    w = f"{nm}[{i + 1}][{j + 1}]"
                    t = self._tree(w, A[i][j])
                    cells.append((nm, i, j, w, t, self._value(t, w)))
        for nm, b in (("b_E", bE), ("b_I", bI)):
            for i in range(s):
                w = f"{nm}[{i + 1}]"
                t = self._tree(w, b[i])
                cells.append((nm, i, None, w, t, self._value(t, w)))
        upper = [(i + 1, j + 1) for nm, i, j, _w, _t, v in cells if nm == "A_E" and j >= i and v != 0]
        if upper:
            raise Unsupported(f"A_E is not strictly lower triangular (nonzero at {upper})")
        order = {"A_E": 0, "b_E": 1, "A_I": 2, "b_I": 3}
        cells.sort(key=lambda c: order[c[0]])                 # the variable order: A_E, b_E, A_I, b_I
        live, self.variables = [], {}
        for nm, i, j, w, t, v in cells:
            if nm.startswith("A") and j >= i and v == 0:        # on or above the diagonal, value 0: structural
                if _lits_in(t) or _names_in(t):
                    self.assumptions.append({"entry": w, "printed": self._show(nm, i, j, AE, AI), "value": "0"})
                continue
            lits = _lits_in(t)
            for k, leaf in enumerate(lits):
                vn = w if len(lits) == 1 else f"{w}#{k + 1}"
                self.variables[vn] = {"literal": leaf[1], "named": False, "in": [w]}
            live.append((nm, i, j, w, t))
        used = {}
        for nm, i, j, w, t in live:
            for name in sorted(_names_in(t), key=list(self.literals).index):
                used.setdefault(name, []).append(w)
        named = {name: {"literal": self.literals[name], "named": True, "in": used[name]}
                 for name in self.literals if name in used}
        self.variables = {**named, **self.variables}
        for vn, d in self.variables.items():
            c, h = rk_box.entry(d["literal"])
            self.names.append(vn)
            self.center.append(c)
            self.half.append(h)
        idx = {vn: k for k, vn in enumerate(self.names)}
        tabs = {"A_E": [[{} for _ in range(s)] for _ in range(s)], "A_I": [[{} for _ in range(s)] for _ in range(s)],
                "b_E": [{} for _ in range(s)], "b_I": [{} for _ in range(s)]}
        for nm, i, j, w, t in live:
            lits = _lits_in(t)
            ren = {id(leaf): (w if len(lits) == 1 else f"{w}#{k + 1}") for k, leaf in enumerate(lits)}
            P = self._expand(_rename(t, ren), idx)
            if j is None:
                tabs[nm][i] = P
            else:
                tabs[nm][i][j] = P
        self.cell_values = {c[3]: c[5] for c in cells}
        self.tabs = {"E": (tabs["A_E"], tabs["b_E"]), "I": (tabs["A_I"], tabs["b_I"])}

    @staticmethod
    def _show(nm, i, j, AE, AI):
        return str((AE if nm == "A_E" else AI)[i][j])

    def n_count(self):
        """n (addendum (c) item 3): the literal variables, named and unnamed occurrences = the box variables."""
        return len(self.names)

    def n_in_conditions(self):
        """The literal variables that appear in some condition after expansion (None if not counted)."""
        if self.conditions is None:
            return None
        return len({i for _lab, g, _r in self.conditions for i in _pvars(g)})

    def exact_tables(self):
        s, v = self.s, self.cell_values
        A = lambda nm: [[str(v[f"{nm}[{i + 1}][{j + 1}]"]) for j in range(s)] for i in range(s)]   # noqa: E731
        return [A("A_E"), [str(v[f"b_E[{i + 1}]"]) for i in range(s)], A("A_I"),
                [str(v[f"b_I[{i + 1}]"]) for i in range(s)]]


def _rename(t, ren):
    """The tree with each unnamed literal leaf replaced by ("var", its variable name)."""
    if t[0] == "lit":
        return ("var", ren[id(t)])
    if t[0] in ("num", "var"):
        return t
    return (t[0],) + tuple(_rename(c, ren) for c in t[1:])


class _ImexSearch(rk_box._Search):
    """rk_box's search with this module's limits: the wall time named in the reason, at most IMEX_MAX_FREE_SETS
    free sets, and Gauss-Newton started at the printed values (no LP start; module docstring, LIMITS)."""

    def __init__(self, prob, deadline, seconds):
        super().__init__(prob, deadline)
        self.seconds = seconds
        self.rows, self.point = None, None          # the system and Newton point of the last newton_point call

    def newton_point(self, rows):
        x, why = super().newton_point(rows)
        self.rows, self.point = rows, x
        return x, why

    def jacobian_rank(self):
        """(numerical rank, where) of the Jacobian of the system at the Newton point (the printed values if Newton
        failed), or (None, None) if the search never reached Newton. A diagnostic for the UNKNOWN reason only:
        float64 SVD of the Jacobian with rows and columns scaled to unit max-norm (zero columns dropped), rank =
        singular values above RANK_RTOL times the largest. Nothing certified rests on it."""
        import numpy as np
        if self.rows is None:
            return None, None
        P = self.P
        x, at = (self.point, "the Newton point") if self.point is not None else (P.center, "the printed values")
        J = np.array([[float(v) for v in r] for r in self.jac(self.rows, list(range(len(P.names))), x)])
        J = J[:, np.abs(J).max(axis=0) > 0] if J.size else J
        if not J.size:
            return 0, at
        J = J / np.abs(J).max(axis=0, keepdims=True)
        nz = np.abs(J).max(axis=1) > 0
        J = J[nz] / np.abs(J[nz]).max(axis=1, keepdims=True) if nz.any() else J[nz]
        if not J.size:
            return 0, at
        sv = np.linalg.svd(J, compute_uv=False)
        return int((sv > RANK_RTOL * sv[0]).sum()), at

    def tick(self, what):
        if time.monotonic() > self.deadline:
            raise rk_box._Limit(f"limit: more than {self.seconds} s ({what}; physverify/imex_box.py "
                                "IMEX_MAX_SECONDS)")

    def lp_start(self, rows):
        return None, None               # rk_box.newton_point then starts at u = 0, the printed values

    def free_sets(self, rows, x):
        return super().free_sets(rows, x)[:IMEX_MAX_FREE_SETS]


def _claim(p) -> str:
    return f"IMEX order {p} on the coloured trees (autonomous form)"


def text(verdict: str, route: str | None, p: int, cert: dict | None, reason: str | None = None) -> str:
    """The printed sentence, generated from the verdict, its route and certificate (never 'the decimal pair')."""
    if verdict == VERIFIED:
        if route == "exact":
            if not cert["printed_box"]:
                return f"VERIFIED: this pair has {_claim(p)}"
            return (f"VERIFIED: every pair in the box has {_claim(p)} (no condition involves a box entry; each "
                    "holds exactly)")
        if route == "exact_witness":
            return (f"VERIFIED: an exact order-{p} tableau x* in the box, the exact witness (simplest rationals of "
                    f"the half-ulp boxes; witness: {_shown(cert['search'])}), has the property ({_claim(p)})")
        S = cert["search"]
        return (f"VERIFIED: an exact order-{p} tableau x* in the box, the root certified unique in sub-box X with "
                f"the listed entries fixed at the listed values, has the property ({_claim(p)}; X: sub-box of "
                f"{', '.join(S['free'])}; listed fixed entries: {len(S['fixed'])}, the certificate's 'fixed')")
    if verdict == REFUTED:
        if route == "exact":
            return f"REFUTED: this pair does not have {_claim(p)} (coloured tree {cert['failing']} fails)"
        return (f"REFUTED: no pair in the box has {_claim(p)} (coloured tree {cert['search']['condition']} "
                f"excluded over the box; box per entry: {_widths(cert['printed_box'])})")
    return f"UNKNOWN: {reason}"


def imex_order_box(AE, bE, AI, bI, p: int, *, free_sets: list | None = None, seconds: float | None = None,
                   witness: bool = True) -> dict:
    """The verdict on "a pair in the printed box of (A_E, b_E, A_I, b_I) has IMEX order p" (reading (a); module
    docstring). Never raises on an input: a malformed one is UNKNOWN with "refused": True. Returns {"claim",
    "verdict", "text", "reason", "route", "n", "m", "jacobian_rank", "refused", "certificate", "witness_search",
    "seconds"}; n and m are integers whenever the input got as far as counting them (None before). free_sets,
    seconds and witness are rk_box.order's (free-set names such as "A_I[2][2]", "b_E[1]")."""
    return _run("imex_order_box", lambda: ImexProblem(AE, bE, AI, bI, p),
                {"A_E": AE, "b_E": bE, "A_I": AI, "b_I": bI}, p, free_sets, seconds, witness)


def imex_order_box_lit(literals: dict, AE, bE, AI, bI, p: int, *, free_sets: list | None = None,
                       seconds: float | None = None, witness: bool = True) -> dict:
    """imex_order_box with the box variables the source's decimal literals (module docstring, LITERAL VARIABLES):
    `literals` = an ordered {name: decimal literal text}; each entry an expression (text) over those names,
    unnamed decimal literals, integers and exact rationals ("11/18" is exact), with + - * / ^ ** and parentheses,
    a polynomial in the literal variables (a divisor or exponent must be constant). The same keys as
    imex_order_box plus "n_in_conditions" (literal variables in some expanded condition) and "n_named" (every
    literal listed); n counts all literal variables, the box variables searched over. Free-set names are
    variable names ("γ", or "A_E[2][1]" for an unnamed literal)."""
    out = _run("imex_order_box_lit", lambda: LitProblem(literals, AE, bE, AI, bI, p),
               {"literals": literals, "A_E": AE, "b_E": bE, "A_I": AI, "b_I": bI}, p, free_sets, seconds, witness)
    out["n_in_conditions"] = (out["certificate"] or {}).get("n_in_conditions")
    out["n_named"] = len(literals) if isinstance(literals, dict) else None
    return out


def _run(kind, build, inp, p, free_sets, seconds, witness) -> dict:
    from . import imex_box_recheck
    t0 = time.monotonic()
    limit = IMEX_MAX_SECONDS if seconds is None else seconds
    out = {"claim": kind, "p": p, "route": None, "n": None, "m": None, "jacobian_rank": None, "refused": False,
           "certificate": None, "witness_search": None}
    cert: dict = {}

    def done(verdict, route=None, reason=None, refused=False):
        if cert:
            cert.update(route=route, box=ROUTE_BOX.get(route))
            ok, why = imex_box_recheck.recheck({"verdict": verdict, "certificate": cert})
            if not ok:
                verdict, reason, route = UNKNOWN, f"certificate failed re-check: {why}", None
                cert.update(route=None, box=None)
        out.update(verdict=verdict, route=route, reason=reason, refused=refused,
                   certificate=cert or None, n=cert.get("n"), m=cert.get("m"),
                   text=text(verdict, route, p, cert, reason), seconds=time.monotonic() - t0)
        return out

    try:
        prob = build()
    except Unsupported as e:
        return done(UNKNOWN, reason=f"refused: {e}", refused=True)
    n = prob.n_count()
    lit = isinstance(prob, LitProblem)
    k = prob.n_in_conditions() if lit else n      # the variables in some condition (entry-wise: n itself)
    cert.update(kind=kind, p=p, input=inp, n=n, m=None, route=None, box=None, c_convention=C_CONVENTION,
                assumptions=prob.assumptions,
                printed_box={nm: _ivstr(iv) for nm, iv in zip(prob.names, prob.box())})
    if lit:
        cert.update(n_in_conditions=k, n_named=len(prob.literals), variables=prob.variables)
    nk = f"n = {n}, n_in_conditions = {k}" if lit else f"n = {n}"
    if prob.conditions is None:
        return done(UNKNOWN, reason=f"refused: order {p!r}: IMEX order is decided for 1..{IMEX_MAX_ORDER} (the "
                                    f"stage-1 cap IMEX_MAX_ORDER = {IMEX_MAX_ORDER}); m not counted", refused=True)
    m = prob.m()
    cert.update(m=m, conditions_exact=[lab for lab, g, _ in prob.conditions if not _pvars(g)])
    if prob.s > IMEX_MAX_STAGES:
        return done(UNKNOWN, reason=f"limit: {prob.s} stages per side (physverify/imex_box.py IMEX_MAX_STAGES = "
                                    f"{IMEX_MAX_STAGES}); {nk}, m = {m}")

    if not prob.names:
        # the pair is a point: stage 1's exact decision, cross-checked against our constant conditions
        ex = irk_imex.imex_order(*prob.exact_tables(), p)
        ours = [lab for lab, g, _ in prob.conditions if g]
        cert.update(exact_verdict=ex, failing=(ex.get("certificate") or {}).get("failing"))
        if ex["verdict"] not in (VERIFIED, REFUTED):
            return done(UNKNOWN, reason=f"irk_imex.imex_order: {ex['reason']}")
        if (ex["verdict"] == VERIFIED) != (not ours) or (ours and cert["failing"] != ours[0]):
            return done(UNKNOWN, reason="internal: irk_imex.imex_order and the expanded conditions disagree")
        return done(ex["verdict"], "exact")

    search = _ImexSearch(prob, t0 + limit, limit)
    try:
        ref = search.refute()
        if ref is not None:
            cert["search"] = {"kind": "refuted", **ref}
            out["witness_search"] = search.witness_stats
            return done(REFUTED, "box_wide")
        sc, why = search.verify(free_sets, witness)
    except rk_box._Limit as e:
        out["witness_search"] = search.witness_stats
        return done(UNKNOWN, reason=f"{e}; {nk}, m = {m}")
    out["witness_search"] = search.witness_stats
    if sc is None:
        rank, at = search.jacobian_rank()
        out["jacobian_rank"] = rank
        pre = ""
        if k < m <= n:                   # literal variables in no condition: rk_box's own n < m check missed it
            pre = (f"fewer literal variables in the conditions (n_in_conditions = {k}) than conditions that "
                   f"involve them (m = {m}): no square system; ")
        elif rank is not None and k >= m and rank < m:
            pre = (f"coloured conditions dependent: Jacobian rank {rank} < m = {m} at {at} (numerical rank), no "
                   "square regular system; ")
        return done(UNKNOWN, reason=f"no condition excluded over the box; {pre}{why} ({nk}, m = {m})")
    cert["search"] = {"kind": "verified", **sc}
    if sc.get("method") == "exact witness":
        return done(VERIFIED, "exact_witness")
    if not sc["conditions"]:
        return done(VERIFIED, "exact")
    return done(VERIFIED, "krawczyk")


def _exact_text(x):
    """An exact entry (or a nested list of them) as the text irk reads (a Fraction or int as 'a/b')."""
    if isinstance(x, list):
        return [_exact_text(v) for v in x]
    return str(rk_box.entry(x)[0])
