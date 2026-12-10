"""The literal-variable entry language of the IMEX stage 2 entry (addendum (c) item 3): ONE parser, one variable-naming
rule and one structure rule, used by reading (a) (physverify/imex_box.py, LitProblem) and reading (b)
(physverify/identify.py, decide_imex_b) and by benchmark/imex_s2/rank_diag.py. The re-check modules
(imex_box_recheck.py, identify_recheck.py, ...) keep their own readers by design and do not use this module.

INPUT. `literals`: an ordered {name: decimal literal text}; a name is one variable wherever it is used. Each entry is
an int, a Fraction (exact) or a text: an expression over the listed names, unnamed decimal literals, integers, with
+ - * / // ^ ** and parentheses. Every unnamed decimal literal occurrence is its own variable (identical strings at
different positions are NOT tied).

GRAMMAR (Parser; the tree: ("num", Fraction) | ("lit", text) | ("var", name) | ("neg", a) | (op, a, b) with op in
add sub mul div pow; a pow's exponent is always ("num", k)).
  expr  = term (("+" | "-") term)*          term = unary (("*" | "/" | "//") unary)*
  unary = "-" unary | "+" unary | power     power = atom (("^" | "**") exponent)?   (so -x^2 = -(x^2))
  atom  = decimal | integer | name | "(" expr ")"
  A decimal is [0-9]+ "." [0-9]+, an integer [0-9]+ (ASCII digits only), a name an identifier matched EXACTLY
  against the listed names (no Unicode normalisation). Whitespace (newlines included) separates tokens only.

THE DECISIONS (tests/test_literal_expr_diff.py lists the differences D1-D12 between the two former parsers; the rule
here, per difference; "conservative" = refuse when in doubt):
  D1  naming. An unnamed literal is named by its entry ("A_E[3][1]") when the entry holds one, "A_E[3][1]#k" (k-th
      from the left) when it holds several: reading (a)'s rule, so the literal reader's names equal the entry-wise
      reader's (imex_box) and its re-check's. COMPATIBILITY: identify.py still names a lone one "entry#1"
      (always_index=True) because existing stage 2 tests pin that name (tests/test_identify.py; the runner's STOP
      test #6 in tests/test_imex_s2_runner.py); dropping the switch is one argument plus those assertions.
  D2  sign. A minus written directly before a decimal literal, not followed by a power, belongs to the literal
      ("-0.5", "2*-0.5", "- 0.5": the literal -0.5; "--0.5" is minus the literal -0.5); "-0.5^2" is minus the power
      of the literal 0.5. A binary minus ("1 - 0.5") is not folded. (Reading (a)'s documented rule; reading (b)
      now identifies the literal -0.5 rather than 0.5 and negating.)
  D3  order of the variables: the listed literals used in some non-structural entry, in listed order, then the
      unnamed ones in table order (A_E row-major, b_E, A_I row-major, b_I; left to right within an entry). Reading
      (a)'s order; reading (b) picks its field generator in this order.
  D4  structural zeros. On or above the diagonal of A_E or A_I an entry is an exact structural zero iff it is a
      single decimal literal (named or unnamed, a sign allowed) whose printed value is 0 (implementation notes
      (4)), or an expression with no literal whose exact value is 0 ("0", "0/3", "1 - 1"). An expression over
      literals is NOT a structural zero even when its value at the printed literals is 0 ("0.5 - 0.5", "x - x",
      "0*x"): its literals are independent variables (addendum (c) item 3), and the entry is read as written.
      (Reading (a) formerly used the value at the printed literals; reading (b) only a whole decimal zero.)
      COMPATIBILITY: identify.py still keeps a NAMED literal printed 0 as a variable (named_zero=False), pinned by
      the runner's STOP test #7 (tests/test_imex_s2_runner.py).
  D5  A_E on or above the diagonal must be a structural zero (D4); anything else refuses the table, for both
      readings (reading (b) formerly left it to irk_imex.imex_order).
  D6  exponents: a non-negative integer written as such (parentheses allowed: "x^(2)"), at most MAX_POWER = 16.
      Refused: "x^-1", "x^(1+1)", "x^(4/2)", "x^2^2", "x^0.5", "2^x", "x^17".
  D7  "//" is exact rational division, like "/" (addendum (c) item 1 reads `1 // 2` as the rational 1/2, as Julia's
      // is).
  D8  a divisor holding a literal ("1/x") parses; whether it is read is the reader's: reading (a) expands
      polynomials and refuses it (rational-function entries not implemented), reading (b) divides exactly in the
      field. A divisor without literals whose value is 0 ("1/0", "x/(1-1)") is refused here.
  D9  number syntax: ASCII decimals d.ddd and integers only. Refused: exponent notation ("1e-3", "1.5e2"),
      ".5", "5.", "1.", "1_000", "0x10", and an integer with a leading zero ("007": octal in some languages).
      A decimal's integer part may have leading zeros ("00.5").
  D10 a newline inside an entry is whitespace.
  D11 non-ASCII digits ("٣", "٠.٥") are refused.
  D12 the literals dict is checked for both readings: names are identifiers in NFKC form and not keywords, texts are
      decimal literals d.ddd (text; surrounding spaces are stripped and the stripped text is the printed literal).
Also refused: function calls (sqrt and every other: closed-form irrationals are class S and take the exact field
path), implicit multiplication ("2x", "2 x", "0.5 0.5"), names not listed, binary floats and bools as entries.

TIE MODE (stage 3 only; benchmark/prereg/*-imex-s3-addendum-t.md item (1)). Off by default: with tie=None nothing
above changes. tie_text(literals, A_E, b_E, A_I, b_I, unnamed=...) (or Tables(..., tie="text", unnamed=...)) applies
the tie rule by REWRITING the input into a stage 2 input (the "view") in which each tie class is one listed name;
the readers, unchanged, then read the view, and so does the unchanged re-check of reading (a), which reads the
certificate's input. The decisions:
  T1 occurrences. The unnamed decimal literals of a key are (i) every unnamed literal leaf of a non-structural cell
     (D4; a leaf's structural status does not depend on the named_zero switch), and (ii) every occurrence of a
     listed name in `unnamed`: names the caller says stand for an UNNAMED literal of the source (the stage 2 inputs
     bind each unnamed source literal to a listed name and flag it named: false). Every other listed name is a
     named literal: outside the tie, as in addendum (c) item 3. Ties never cross keys (one call = one key).
  T2 the text. normalised_text(): the literal string with a leading '+' or '-' removed (the sign is kept apart),
     digit-group underscores stripped, an exponent written out (Decimal, fixed notation) and trailing zeros after the
     point removed (a point left bare is dropped): "0.50" and "0.5" are equal, "0.5" and "0.49999999999999999" are
     not. Nothing else is normalised ("00.5" and "0.5" differ: the rule names no leading-zero clause). Text alone;
     no value is computed. A Float32 literal ("1f0", "0.5f0") is refused. The entry language still refuses exponent
     and underscore forms (D9, D12), in tie mode too: normalised_text implements their clause, but no such literal
     reaches it through tie_text (the stage 2 inputs hold none). Reading them would need a printed box for "5.0e-1"
     (its half-ulp), which no prereg entry fixes.
  T3 sign. The tie is on UNSIGNED text. A leaf "-0.5" (D2) becomes MINUS the variable of "0.5"; a listed literal
     whose text is "-0.5" likewise (every use of its name becomes the negated variable). So "-0.5" and "0.5" in one
     key are ONE variable, read as v and -v: one variable, not two plus an equality. The sign recorded for an
     occurrence (the tie classes) is the literal's own sign: a leaf's text sign; for a listed name, its text sign
     times a unary minus written directly before the name and not followed by a power (the D2 rule, which is how
     the stage 2 inputs write a negative unnamed source literal: "-A_E_3_1").
  T4 naming and order. One variable per class, named after its first occurrence in the D3 order (listed names in
     listed order, each in table order; then leaves in table order): a listed name keeps its name; a class whose
     first occurrence is a leaf gets the identifier spelled from the leaf's D1 position ("A_E[3][1]" -> "A_E_3_1",
     "A_E[3][1]#2" -> "A_E_3_1_k2"; "_t" appended while it collides with a listed name). In the view, classes headed
     by a listed name stay in its place; every non-structural leaf (tied or not) becomes a listed literal appended
     after the listed ones, in D3 order, so the variable order of the view is the D3 order of the original.
  T5 the printed text of a class: the member with the most digits after the point (the intersection of the members'
     half-ulp boxes, which share a centre), the first such in D3 order. Only differs from the first member when the
     members print the same number with different trailing zeros (none in the stage 2 inputs).
  T6 cells. A cell holding no rewritten name and no non-structural leaf keeps its original text; any other is
     printed from its rewritten tree (fully parenthesised; same value and polynomial). A structural leaf cell
     ("0.0" on the diagonal) stays as written, so both readers still see a structural zero.
  T7 record. tie_text returns the view and "classes": {variable: [{"position", "literal", "text", "sign"}]} for
     every class (singletons included; "literal" is the listed name or None for a leaf), plus the tag TIE_TAG.
"""

from __future__ import annotations

import keyword
import re
import unicodedata
from decimal import Decimal
from fractions import Fraction

from .rk_box import Unsupported

MAX_POWER = 16                       # largest integer exponent read

_TOKEN = re.compile(r"\s*(?:(?P<dec>[0-9]+\.[0-9]+)|(?P<int>[0-9]+)|(?P<name>[^\W\d]\w*)|(?P<op>\*\*|//|[-+*/^()]))")
_DECIMAL = re.compile(r"[+-]?[0-9]+\.[0-9]+")


class Refused(Unsupported):
    """The input is outside the entry language (a refusal, not a verdict)."""


# ---------------------------------------------------------------- literals

def check_literals(literals) -> dict:
    """{name: stripped decimal text} after the D12 checks; raises Refused."""
    if not isinstance(literals, dict):
        raise Refused("literals: an ordered {name: decimal literal text}")
    out = {}
    for nm, txt in literals.items():
        if not isinstance(nm, str) or not nm.isidentifier() or keyword.iskeyword(nm) \
                or unicodedata.normalize("NFKC", nm) != nm:
            raise Refused(f"literal name {nm!r}: an identifier in NFKC form, not a keyword")
        if not isinstance(txt, str) or not _DECIMAL.fullmatch(txt.strip()):
            raise Refused(f"literal {nm} = {txt!r}: not a decimal literal d.ddd (write exact constants into the "
                          "entries)")
        out[nm] = txt.strip()
    return out


def printed(text: str) -> Fraction:
    return Fraction(text.strip())


# ---------------------------------------------------------------- the parser

class Parser:
    """Recursive descent over the grammar of the module docstring. Parser(src, names, where).parse() -> tree;
    raises Refused with the entry's position and text."""

    def __init__(self, src: str, names, where: str):
        self.src, self.names, self.where = src, names, where
        self.t, pos, src = [], 0, src.rstrip()
        while pos < len(src):
            mt = _TOKEN.match(src, pos)
            if not mt:
                self.fail(f"cannot read from {src[pos:]!r} (integers, decimals d.ddd, listed names, + - * / // ^ "
                          "** and parentheses)")
            kind, v = mt.lastgroup, mt[mt.lastgroup]
            if kind == "int" and len(v) > 1 and v[0] == "0":
                self.fail(f"integer {v!r} with a leading zero (write it without)")
            self.t.append((kind, v))
            pos = mt.end()
        self.i = 0

    def fail(self, why):
        raise Refused(f"{self.where} = {self.src!r}: {why}")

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
        while self.peek() in (("op", "*"), ("op", "/"), ("op", "//")):
            op = self.take()[1]
            b = self.unary()
            if op != "*" and not leaves(b) and not names_in(b) and value(b, {}) == 0:
                self.fail("division by zero")
            a = ("mul" if op == "*" else "div", a, b)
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
            e = self.unary()
            if leaves(e) or names_in(e):
                self.fail("an exponent with a decimal literal: entries here are polynomials or rational functions "
                          "in the literals with integer exponents")
            if e[0] != "num" or e[1].denominator != 1 or not 0 <= e[1] <= MAX_POWER:
                self.fail(f"exponent {_show(e)} (an integer 0..{MAX_POWER} written as such is read)")
            return ("pow", a, e)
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


def _show(t) -> str:
    if t[0] == "num":
        return str(t[1])
    if t[0] == "neg":
        return "-" + _show(t[1])
    sym = {"add": "+", "sub": "-", "mul": "*", "div": "/", "pow": "^"}
    return f"({_show(t[1])} {sym[t[0]]} {_show(t[2])})"


def read_entry(x, names, where: str):
    """One entry (text, int or Fraction) -> tree; raises Refused."""
    if isinstance(x, bool) or isinstance(x, float):
        raise Refused(f"{where} = {x!r}: a binary float is not a printed decimal; give the entry as text")
    if isinstance(x, (int, Fraction)):
        return ("num", Fraction(x))
    if not isinstance(x, str):
        raise Refused(f"{where} = {x!r}: expected an expression (text), an int or a Fraction")
    return Parser(x, names, where).parse()


# ---------------------------------------------------------------- trees

def leaves(t) -> list:
    """The unnamed literal leaves of a tree, left to right."""
    if t[0] == "lit":
        return [t]
    return [x for c in t[1:] if isinstance(c, tuple) for x in leaves(c)]


def names_in(t) -> set:
    if t[0] == "var":
        return {t[1]}
    return set().union(*[names_in(c) for c in t[1:] if isinstance(c, tuple)])


def value(t, literals: dict) -> Fraction:
    """The exact value at the printed literals; raises ZeroDivisionError on a zero divisor."""
    op = t[0]
    if op == "num":
        return t[1]
    if op == "lit":
        return printed(t[1])
    if op == "var":
        return printed(literals[t[1]])
    if op == "neg":
        return -value(t[1], literals)
    a, b = value(t[1], literals), value(t[2], literals)
    if op == "div":
        return a / b
    if op == "pow":
        return a ** int(b)
    return a + b if op == "add" else a - b if op == "sub" else a * b


def structural_zero(t, literals: dict, *, named_zero: bool = True) -> bool:
    """D4: a tree on or above the diagonal that is an exact structural zero."""
    if not leaves(t) and not names_in(t):
        return value(t, literals) == 0
    while t[0] == "neg":
        t = t[1]
    if t[0] == "lit":
        return printed(t[1]) == 0
    return named_zero and t[0] == "var" and printed(literals[t[1]]) == 0


def unnamed_names(where: str, count: int, *, always_index: bool = False) -> list[str]:
    """D1: the variable names of an entry's unnamed literals, left to right."""
    if count == 1 and not always_index:
        return [where]
    return [f"{where}#{k + 1}" for k in range(count)]


def rename(t, ren: dict):
    """The tree with each unnamed literal leaf replaced by ("var", ren[id(leaf)])."""
    if t[0] == "lit":
        return ("var", ren[id(t)])
    if t[0] in ("num", "var"):
        return t
    return (t[0],) + tuple(rename(c, ren) for c in t[1:])


# ---------------------------------------------------------------- the four tables

class Tables:
    """A pair read in the entry language. Attributes:
    literals   {name: stripped printed text} (check_literals);
    cells      [(table, i, j or None, where, entry, tree, structural)] in the order A_E row-major, b_E, A_I
               row-major, b_I (tree: as parsed, unnamed literals as ("lit", text) leaves);
    variables  {name: {"literal", "named", "in"}} in the D3 order ("in": the non-structural entries using it);
    trees      {where: tree with every literal a ("var", name)} for the non-structural cells."""

    def __init__(self, literals, AE, bE, AI, bI, *, always_index: bool = False, named_zero: bool = True,
                 tie: str | None = None, unnamed=()):
        self.tie = None
        if tie is not None:              # TIE MODE: read the view (module docstring); self.tie = tie_text's record
            self.tie = tie_text(literals, AE, bE, AI, bI, unnamed=unnamed, mode=tie)
            literals, AE, bE, AI, bI = (self.tie[k] for k in ("literals", "A_E", "b_E", "A_I", "b_I"))
        self.literals = check_literals(literals)
        s = len(bE)
        parsed = {}
        for nm, A in (("A_E", AE), ("A_I", AI)):            # refusal order: A_E, A_I, b_E, b_I
            for i in range(s):
                for j in range(s):
                    w = f"{nm}[{i + 1}][{j + 1}]"
                    parsed[w] = (nm, i, j, A[i][j], read_entry(A[i][j], self.literals, w))
        for nm, b in (("b_E", bE), ("b_I", bI)):
            for i in range(s):
                w = f"{nm}[{i + 1}]"
                parsed[w] = (nm, i, None, b[i], read_entry(b[i], self.literals, w))
        order = {"A_E": 0, "b_E": 1, "A_I": 2, "b_I": 3}
        self.cells = []
        for w, (nm, i, j, x, t) in sorted(parsed.items(), key=lambda kv: order[kv[1][0]]):
            st = j is not None and j >= i and structural_zero(t, self.literals, named_zero=named_zero)
            self.cells.append((nm, i, j, w, x, t, st))
        upper = [(i + 1, j + 1) for nm, i, j, _w, _x, _t, st in self.cells if nm == "A_E" and j >= i and not st]
        if upper:
            raise Refused(f"A_E is not strictly lower triangular (not a written zero at {upper})")
        unnamed, used, self.trees = {}, {}, {}
        for nm, i, j, w, x, t, st in self.cells:
            if st:
                continue
            lits = leaves(t)
            names = unnamed_names(w, len(lits), always_index=always_index)
            for vn, leaf in zip(names, lits):
                unnamed[vn] = {"literal": leaf[1], "named": False, "in": [w]}
            for name in names_in(t):
                used.setdefault(name, []).append(w)
            self.trees[w] = rename(t, {id(leaf): vn for vn, leaf in zip(names, lits)})
        named = {name: {"literal": self.literals[name], "named": True, "in": used[name]}
                 for name in self.literals if name in used}
        self.variables = {**named, **unnamed}


# ---------------------------------------------------------------- the tie rule (stage 3; module docstring, TIE MODE)

TIE_MODES = ("text",)
TIE_TAG = "[tie:text]"
_TIE_NUMBER = re.compile(r"[0-9]+(?:_[0-9]+)*(?:\.[0-9]+(?:_[0-9]+)*)?(?:[eE][+-]?[0-9]+)?")
_FLOAT32 = re.compile(r"[0-9.]f[+-]?[0-9]", re.IGNORECASE)


def normalised_text(text: str) -> tuple[int, str]:
    """T2: (sign, normalised unsigned text) of a decimal literal; raises Refused (a Float32 literal, an integer, or
    anything else that is not a decimal literal). From the text alone: no value is computed."""
    s = text.strip() if isinstance(text, str) else None
    if not s:
        raise Refused(f"{text!r}: not a decimal literal")
    if _FLOAT32.search(s):
        raise Refused(f"{text!r}: a Float32 literal (its value is a binary32 number): refused, never tied")
    sign = -1 if s[0] == "-" else 1
    if s[0] in "+-":
        s = s[1:]
    if not _TIE_NUMBER.fullmatch(s) or ("." not in s and "e" not in s.lower()):
        raise Refused(f"{text!r}: not a decimal literal")
    s = s.replace("_", "")
    if "e" in s.lower():
        s = format(Decimal(s), "f")      # the exponent written out (exact: Decimal keeps every digit)
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return sign, s


def _alias(position: str) -> str:
    """T4: the identifier spelled from a leaf's D1 position: "A_E[3][1]" -> "A_E_3_1", "A_E[3][1]#2" ->
    "A_E_3_1_k2"."""
    base, _, k = position.partition("#")
    out = base.replace("][", "_").replace("[", "_").replace("]", "")
    return out + (f"_k{k}" if k else "")


def _signs_of(t, name, parent=None) -> list[int]:
    """T3: per occurrence of ("var", name) in t, left to right, -1 if a unary minus is written directly before it
    (its parent is a "neg": the D2 rule; "-x^2" is a power under the minus), else 1."""
    if t[0] == "var":
        return [-1 if parent == "neg" else 1] if t[1] == name else []
    return [x for c in t[1:] if isinstance(c, tuple) for x in _signs_of(c, name, t[0])]


def _print(t) -> str:
    """T6: a tree as entry-language text, fully parenthesised (read back to the same values and polynomial)."""
    op = t[0]
    if op == "num":
        q = t[1]
        s = str(abs(q.numerator)) if q.denominator == 1 else f"({abs(q.numerator)}/{q.denominator})"
        return f"(-{s})" if q < 0 else s
    if op == "var":
        return t[1]
    if op == "lit":
        return t[1] if t[1][0] != "-" else f"({t[1]})"
    if op == "neg":
        return f"(-{_print(t[1])})"
    if op == "pow":
        return f"({_print(t[1])})^{t[2][1]}"
    sym = {"add": "+", "sub": "-", "mul": "*", "div": "/"}[op]
    return f"({_print(t[1])} {sym} {_print(t[2])})"


def _frac_digits(unsigned: str) -> int:
    return len(unsigned.partition(".")[2])


def _check_shapes(AE, bE, AI, bI) -> int:
    """imex_box.ImexProblem's shape checks and messages (tie_text runs before any reader)."""
    if not all(isinstance(x, list) for x in (AE, bE, AI, bI)):
        raise Refused("an IMEX pair: A_E, A_I (s rows of s) and b_E, b_I (s entries) as lists")
    s = len(bE)
    if s < 1 or len(bI) != s:
        raise Refused(f"b_E has {s} entries and b_I {len(bI)}: both need the same s >= 1")
    for nm, A in (("A_E", AE), ("A_I", AI)):
        if len(A) != s or any(not isinstance(r, list) or len(r) != s for r in A):
            raise Refused(f"{nm} must be {s} x {s}")
    return s


def tie_text(literals, AE, bE, AI, bI, *, unnamed=(), mode: str = "text") -> dict:
    """The tie rule of stage 3 (module docstring, TIE MODE, T1-T7). Returns the view {"literals", "A_E", "b_E",
    "A_I", "b_I"} (a stage 2 input) and {"mode", "tag", "unnamed", "classes"}. Raises Refused."""
    if mode not in TIE_MODES:
        raise Refused(f"tie mode {mode!r}: the modes are {TIE_MODES}")
    lits = check_literals(literals)
    if isinstance(unnamed, (str, bytes)) or not all(isinstance(x, str) for x in unnamed):
        raise Refused("unnamed: a list of listed literal names")
    unnamed = list(unnamed)
    for nm in unnamed:
        if nm not in lits:
            raise Refused(f"unnamed literal {nm!r} is not a listed literal")
    s = _check_shapes(AE, bE, AI, bI)
    parsed = {}
    for nm, A in (("A_E", AE), ("A_I", AI)):                # Tables' refusal order
        for i in range(s):
            for j in range(s):
                w = f"{nm}[{i + 1}][{j + 1}]"
                parsed[w] = (nm, i, j, read_entry(A[i][j], lits, w))
    for nm, b in (("b_E", bE), ("b_I", bI)):
        for i in range(s):
            w = f"{nm}[{i + 1}]"
            parsed[w] = (nm, i, None, read_entry(b[i], lits, w))
    order = {"A_E": 0, "b_E": 1, "A_I": 2, "b_I": 3}
    cells = [(w, *v) for w, v in sorted(parsed.items(), key=lambda kv: order[kv[1][0]])]
    # T1, T3: the occurrences in the D3 order: (normalised text, position, listed name or None, printed, sign, leaf)
    occ = []
    for nm in lits:
        if nm in unnamed:
            tsign, key = normalised_text(lits[nm])
            occ += [(key, w, nm, lits[nm], tsign * u, None) for w, _tab, _i, _j, t in cells
                    for u in _signs_of(t, nm)]
    for w, _tab, i, j, t in cells:
        if j is not None and j >= i and structural_zero(t, lits, named_zero=True):
            continue                                           # a structural cell's literal is no variable (D4)
        ls = leaves(t)
        for pos, leaf in zip(unnamed_names(w, len(ls)), ls):
            tsign, key = normalised_text(leaf[1])
            occ.append((key, pos, None, leaf[1], tsign, leaf))
    # T4: one variable per class, named after its first occurrence
    classes, var_of = {}, {}
    taken = set(lits)
    for key, pos, nm, printed_text, sign, _leaf in occ:
        if key not in var_of:
            var = nm
            if var is None:
                var = _alias(pos)
                while var in taken:
                    var += "_t"
            taken.add(var)
            var_of[key], classes[var] = var, []
        classes[var_of[key]].append({"position": pos, "literal": nm, "text": printed_text,
                                     "sign": "-" if sign < 0 else "+"})
    # T5: the printed text of each class (max keeps the first of the longest)
    text_of = {var: max((m["text"].lstrip("+-") for m in ms), key=_frac_digits) for var, ms in classes.items()}
    # the rewrite: each listed member and each non-structural leaf -> its class variable, negated if printed '-'
    name_map = {nm: (var_of[key], txt.startswith("-")) for key, _p, nm, txt, _s, _l in occ if nm is not None}
    leaf_map = {id(lf): (var_of[key], txt.startswith("-")) for key, _p, _n, txt, _s, lf in occ if lf is not None}

    def sub(t):
        hit = leaf_map.get(id(t)) if t[0] == "lit" else name_map.get(t[1]) if t[0] == "var" else None
        if hit is not None:
            return ("neg", ("var", hit[0])) if hit[1] else ("var", hit[0])
        if t[0] in ("num", "var", "lit"):
            return t
        return (t[0],) + tuple(sub(c) for c in t[1:])

    view = {"A_E": [list(r) for r in AE], "b_E": list(bE), "A_I": [list(r) for r in AI], "b_I": list(bI)}
    for w, tab, i, j, t in cells:                              # T6
        if any(id(lf) in leaf_map for lf in leaves(t)) or \
                any(name_map.get(n, (n, False)) != (n, False) for n in names_in(t)):
            if j is None:
                view[tab][i] = _print(sub(t))
            else:
                view[tab][i][j] = _print(sub(t))
    vlits = {}
    for nm, txt in lits.items():
        if nm not in name_map:
            vlits[nm] = txt                                    # a named literal, or an unnamed one never used
        elif name_map[nm][0] == nm:
            vlits[nm] = text_of[nm]                            # the variable of its class (members dropped)
    for var in classes:
        if var not in vlits and var not in name_map:
            vlits[var] = text_of[var]                          # a class headed by a leaf, appended in D3 order
    return {**view, "literals": vlits, "mode": mode, "tag": TIE_TAG, "unnamed": unnamed, "classes": classes}
