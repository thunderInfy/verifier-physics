"""Planting rules of the seeded-mutant referee study, as code: one function per atom (O, C, D, Q, N) that lists every
plant the rule allows on a statement, each a minimal text edit of that statement with its site; and the seeded
draw of the probe's plants (bases, clusters, at most 2 per cluster).

Stdlib plus the arm S harness's term parser (`harness/leanterm.py`), statement splitter (`harness/structure.py`) and
the census's site finders (`../census/census.py`); it reads, and never writes, research/next-paper/fresh-writer/.

The rules (the brief's words; every judgement call in turning them into code is in JUDGEMENTS, printed in PROBE.md):
  O  in one flux / update leaf that reads >= 2 distinct states, swap two distinct state arguments (uL <-> uR,
     `w k` <-> `w (k+1)`), or shift one stencil index by one.
  C  replace one coefficient site (the census's definition) by a fixed map: 1/2 -> 1/4, 1/4 -> 1/2, 2 -> 1, explicit
     coefficient 1 -> 2, any other value v -> 2v.
  D  a CFL-range endpoint closed <-> open, or the upper endpoint scaled by 1/2; on the four MonotoneOn3-domain units
     (clusters cl63, cl65, cl67, cl69) the state / region bound shifted (constant c -> c/2, or <= <-> <).
  Q  Q-a: the outermost real binder `∀ x, h → P` -> `∃ x, h ∧ P`. Q-b (refutations only): `¬ ∀ x, P` -> `∀ x, ¬ P`.
  N  flip the direction of an inequality in the conclusion (<= <-> >=, < <-> >), or remove the leading `¬` of a
     refutation.

A plant is made by splicing new text over the source span of the planted subterm(s) (a span-tracking subclass of the
harness's parser gives each node its characters), so the planted text is the base text with only the planted tokens
changed. Every plant is checked: its parse must equal the base's parse with exactly the planted nodes replaced
(`check_plant`).
"""

from __future__ import annotations

import json
import random
import re
import sys
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
FW = ROOT / "research" / "next-paper" / "fresh-writer"
HARNESS = FW / "harness"
sys.dont_write_bytecode = True          # importing the harness must not write into the frozen tree
sys.path.insert(0, str(HARNESS))
sys.path.insert(0, str(HERE.parent / "census"))
import census as CEN  # noqa: E402
import leanterm as T  # noqa: E402
import structure as S  # noqa: E402

SEED = 20261215
ATOMS = ("O", "C", "D", "Q", "N")
# the rev-9 harness labels of the arm S writer texts (the labeller this probe calls); pilot 1 rescored, pilot 2 as run
WRITER_LABELS = (("pilot 1", FW / "runs" / "pilot" / "writer" / "s1",
                  FW / "runs" / "pilot" / "rescored-rev9" / "writer" / "s1" / "equiv.json"),
                 ("pilot 2", FW / "runs" / "pilot2" / "writer" / "s2", FW / "runs" / "pilot2" / "writer" / "s2" / "equiv.json"))
BASE_LABELS = ("MATCH", "OS-PROVED", "LC-PROVED")
MONO_CLUSTERS = ("cl63", "cl65", "cl67", "cl69")
MAX_REF_CHARS = 2000                    # an added reference statement longer than this is not drawn (Lean cost)
TARGET = {"O": 8, "C": 8, "D": 8, "Q-a": 6, "Q-b": 4, "N": 8, "D-mono": 4}
MIN_PLANTS, MIN_CLUSTERS, PER_CLUSTER = 6, 4, 2


# ---------------------------------------------------------------- span-tracking parse

def tokens_pos(s: str) -> list[tuple[str, str, int, int]]:
    """leanterm.tokens with each token's character span."""
    out, i = [], 0
    while i < len(s):
        m = T._TOK.match(s, i)
        if not m or m.end() == i:
            raise T.ParseError(f"cannot read {s[i:i + 20]!r}")
        a, i = i, m.end()
        if m.group("num"):
            out.append(("num", m.group("num"), a, i))
        elif m.group("id"):
            t = m.group("id").rstrip(".")
            i -= len(m.group("id")) - len(t)
            out.append(("kw" if t in T.KEYWORDS else "id", t, a, i))
        elif m.group("sym"):
            t = T.ASCII.get(m.group("sym"), m.group("sym"))
            out.append(("kw" if t == "fun" else "sym", t, a, i))
    return out


class SpanParser(T.Parser):
    """The harness's parser, recording for every node it builds the token range it was read from (the innermost:
    a parenthesised term's span excludes its parentheses)."""

    def __init__(self, text: str):
        self.toks = tokens_pos(text)
        self.t = [(k, v) for k, v, _, _ in self.toks]
        self.i = 0
        self.spans: dict[int, tuple[int, int]] = {}

    def _mark(self, node, start: int):
        self.spans.setdefault(id(node), (start, self.i))
        return node

    def term(self, rbp: int = 0):                       # leanterm.Parser.term, marking every node it builds
        start = self.i
        left = self.prefix()
        while True:
            tok = self.peek()
            if tok[0] == "sym" and tok[1] == "⁻¹":
                self.i += 1
                left = self._mark(("inv", left), start)
                continue
            if tok[0] == "sym" and tok[1] in T.INFIX:
                lbp, assoc = T.INFIX[tok[1]]
                if lbp < rbp:
                    break
                self.i += 1
                right = self.term(lbp if assoc == "r" else lbp + 1)
                left = self._mark(("bin", tok[1], left, right), start)
                continue
            if rbp < T.MAX and self.starts_arg():
                args = []
                while self.starts_arg():
                    args.append(self.arg())
                left = ("app", left, tuple(args)) if left[0] != "app" else ("app", left[1], left[2] + tuple(args))
                left = self._mark(left, start)
                continue
            break
        return self._mark(left, start)

    def prefix(self):
        start = self.i
        return self._mark(super().prefix(), start)

    def atom(self):
        start = self.i
        return self._mark(super().atom(), start)

    def binder(self, kind: str):
        start = self.i if kind == "fun" else self.i - 1  # `∀` / `∃` was taken by prefix
        return self._mark(super().binder(kind), start)


@dataclass
class Src:
    """A statement text, its parse, and each node's character span."""
    text: str
    tree: tuple
    toks: list
    spans: dict

    @classmethod
    def of(cls, text: str) -> "Src":
        p = SpanParser(text)
        tree = p.term()
        if p.peek()[0] != "eof":
            raise T.ParseError(f"trailing text at token {p.i}")
        if tree != T.parse(text):
            raise AssertionError("span parser disagrees with leanterm.parse")
        return cls(text, tree, p.toks, p.spans)

    def tok_span(self, node) -> tuple[int, int]:
        return self.spans[id(node)]

    def char_span(self, node) -> tuple[int, int]:
        a, b = self.tok_span(node)
        return self.toks[a][2], self.toks[b - 1][3]

    def src(self, node) -> str:
        a, b = self.char_span(node)
        return self.text[a:b]

    def op_token(self, node) -> int:
        """The token index of a binary node's operator (the first token after its left operand, past `)`)."""
        k = self.tok_span(node[2])[1]
        while self.toks[k][1] == ")":
            k += 1
        assert self.toks[k][1] == node[1], (self.toks[k], node[1])
        return k


def splice(text: str, edits: list[tuple[int, int, str]]) -> str:
    """text with each (start, end, new) character edit applied (non-overlapping)."""
    edits = sorted(edits)
    for (a1, b1, _), (a2, _, _) in zip(edits, edits[1:]):
        assert b1 <= a2, "overlapping edits"
    for a, b, new in reversed(edits):
        text = text[:a] + new + text[b:]
    return text


def replace_nodes(t, repl: dict):
    """t with each node whose id() is in repl replaced by repl[id]."""
    if id(t) in repl:
        return repl[id(t)]
    if t[0] in ("num", "id"):
        return t
    out = []
    for x in t:
        if isinstance(x, tuple) and x and isinstance(x[0], str):
            out.append(replace_nodes(x, repl))
        elif isinstance(x, tuple):
            out.append(tuple(replace_nodes(y, repl) if isinstance(y, tuple) and y and isinstance(y[0], str) else y
                             for y in x))
        else:
            out.append(x)
    return tuple(out)


def children(t):
    if t[0] in ("num", "id"):
        return
    for x in t[1:]:
        if isinstance(x, tuple) and x and isinstance(x[0], str):
            yield x
        elif isinstance(x, tuple):
            for y in x:
                if isinstance(y, tuple) and y and isinstance(y[0], str):
                    yield y


# ---------------------------------------------------------------- plants

@dataclass
class Plant:
    atom: str             # O, C, D, Q, N
    rule: str             # the rule's arm: O-swap, O-shift, C-map, D-open, D-close, D-half, D-mono-strict,
                          # D-mono-half, Q-a, Q-b, N-flip, N-drop-neg
    slot: str             # where: the leaf / hypothesis / binder, in words
    original_term: str    # the planted site's text in the base
    planted_term: str     # its text in the plant
    planted: str          # the planted statement
    expect: tuple | None = None   # the expected parse of the plant (check_plant)
    note: str = ""

    def site(self) -> dict:
        return {"slot": self.slot, "original": self.original_term, "planted": self.planted_term}


def check_plant(base: str, p: Plant) -> None:
    """The plant parses, differs from the base, and (when the rule states it) its parse is the expected tree."""
    got = T.parse(p.planted)
    if p.planted == base:
        raise AssertionError(f"{p.rule}: the plant equals its base")
    if p.expect is not None and got != p.expect:
        raise AssertionError(f"{p.rule}: the plant's parse is not the planted tree ({p.slot})")


def render(v: Fraction, style: str) -> str:
    """A rational in the site's own style: plain (`2`, `(1 / 4)`), asc (`(2 : ℝ)`, `((1 : ℝ) / (4 : ℝ))`), ascfrac
    (`(1 / 4 : ℝ)`, `(2 : ℝ)`)."""
    p, q = v.numerator, v.denominator
    ps = str(p) if p >= 0 else f"-{-p}"
    if style == "plain":
        if q == 1:
            return ps if p >= 0 else f"({ps})"
        return f"({ps} / {q})"
    if style == "ascfrac":
        return f"({ps} : ℝ)" if q == 1 else f"({ps} / {q} : ℝ)"
    return f"({ps} : ℝ)" if q == 1 else f"(({ps} : ℝ) / ({q} : ℝ))"


def style_of(node) -> str:
    if node[0] == "num":
        return "plain"
    if node[0] == "asc" and node[1][0] == "bin" and node[1][1] == "/":
        return "ascfrac"
    if node[0] == "bin" and node[1] == "/" and node[2][0] == "num" and node[3][0] == "num":
        return "plain"
    return "asc"


def node_value(node) -> Fraction | None:
    return CEN.value(node)


def one_edit(src: Src, node, new_text: str) -> tuple[str, tuple]:
    a, b = src.char_span(node)
    return splice(src.text, [(a, b, new_text)]), replace_nodes(src.tree, {id(node): T.parse(new_text)})


# ---------------------------------------------------------------- shared reads

def cfl_param(text: str) -> str | None:
    try:
        return CEN.cfl_param(S.split(text))
    except S.StructureError:
        return None


def peel(t):
    """(negated, the statement under a leading `¬`)."""
    if t[0] == "not":
        return True, t[1]
    return False, t


def leading_hyps(src: Src, t, p: str | None):
    """The outermost ∀ (one binder group's names) of t, its hypotheses on those names directly after it (the `→`
    chain), and the rest. Returns (bind node, names, [(arrow node, hyp)], conclusion node) or None."""
    if t[0] != "bind" or t[1] != "forall":
        return None
    groups = t[2]
    names = list(groups[0][0]) if groups and groups[0][2] != "[" else []
    if not names or len(groups) != 1:
        return None
    hyps, c = [], t[3]
    while c[0] == "bin" and c[1] == "→" and S.on_params(T.normalize(c[2]), set(names)):
        hyps.append((c, c[2]))
        c = c[3]
    return t, names, hyps, c


# ---------------------------------------------------------------- O: sidedness / stencil

def _scope_walk(t, scope: dict, out: list) -> None:
    """Maximal real-valued terms of t with the bound variables in scope: [(leaf, {name: type})]."""
    if T.is_arith(t):
        out.append((t, dict(scope)))
        return
    if t[0] == "bind":
        inner = dict(scope)
        for names, ty, br in t[2]:
            if br != "[":
                for n in names:
                    inner[n] = ty
        order = [n for names, _, br in t[2] if br != "[" for n in names]
        inner["__order__"] = scope.get("__order__", []) + [order]
        _scope_walk(t[3], inner, out)
        return
    for x in children(t):
        _scope_walk(x, scope, out)


def _stencil_apps(leaf, bound: set) -> list:
    """`w k` nodes of the leaf (a bound function applied to one numeral)."""
    out = []

    def walk(t):
        if t[0] == "app" and t[1][0] == "id" and t[1][1] in bound and len(t[2]) == 1 and t[2][0][0] == "num":
            out.append(t)
            return
        for x in children(t):
            walk(x)
    walk(leaf)
    return out


def _ids(leaf, names: set) -> list:
    out = []

    def walk(t):
        if t[0] == "id" and t[1] in names:
            out.append(t)
            return
        for x in children(t):
            walk(x)
    walk(leaf)
    return out


def _fin_size(ty) -> int | None:
    """n of a binder type `Fin n → ℝ`."""
    if ty and ty[0] == "bin" and ty[1] == "→" and ty[2][0] == "app" and ty[2][1] == ("id", "Fin"):
        return int(ty[2][2][0][1])
    return None


OFFSET = re.compile(r"^(?P<stem>[A-Za-z]+?)(?P<off>m\d+|0|p\d+)$")


def _offset(name: str) -> tuple[str, int] | None:
    """A stencil-offset name: um1 -> ("u", -1), u0 -> ("u", 0), qp2 -> ("q", 2)."""
    m = OFFSET.match(name)
    if not m:
        return None
    o = m.group("off")
    return m.group("stem"), (0 if o == "0" else (-int(o[1:]) if o[0] == "m" else int(o[1:])))


def plants_O(text: str) -> list[Plant]:
    src = Src.of(text)
    p = cfl_param(text)
    leaves: list = []
    _scope_walk(src.tree, {}, leaves)
    out = []
    for li, (leaf, scope) in enumerate(leaves):
        order = scope.pop("__order__", [])
        bound = set(scope) - {p}
        states: set = set()
        CEN._states(leaf, bound, states)
        if len(states) < 2:
            continue
        slot = f"leaf {li}: {src.src(leaf)[:60]}"
        # stencil values w k
        for fn in sorted({s[0] for s in states if len(s) == 2}):
            apps = [a for a in _stencil_apps(leaf, {fn})]
            idx = sorted({int(a[2][0][1]) for a in apps})
            n = _fin_size(scope.get(fn)) or 5
            for k in idx:
                if k + 1 in idx:
                    sw = [a for a in apps if int(a[2][0][1]) in (k, k + 1)]
                    edits, repl = [], {}
                    for a in sw:
                        new = str(k + 1 if int(a[2][0][1]) == k else k)
                        num = a[2][0]
                        a0, b0 = src.char_span(num)
                        edits.append((a0, b0, new))
                        repl[id(num)] = ("num", new)
                    out.append(Plant("O", "O-swap", slot, f"{fn} {k} ↔ {fn} {k + 1}", f"{fn} {k + 1} ↔ {fn} {k}",
                                     splice(text, edits), replace_nodes(src.tree, repl),
                                     f"{len(sw)} occurrences exchanged in the leaf"))
            for j, a in enumerate(apps):
                k = int(a[2][0][1])
                for d in (1, -1):
                    if 0 <= k + d < n:
                        planted, exp = one_edit(src, a[2][0], str(k + d))
                        out.append(Plant("O", "O-shift", f"{slot}; occurrence {j} of {fn} {k}", f"{fn} {k}",
                                         f"{fn} {k + d}", planted, exp))
        # named states: adjacent in their binder list
        named = sorted(s[0] for s in states if len(s) == 1)
        for grp in order:
            for a, b in zip(grp, grp[1:]):
                if a in named and b in named:
                    occ = _ids(leaf, {a, b})
                    edits, repl = [], {}
                    for o in occ:
                        new = b if o[1] == a else a
                        a0, b0 = src.char_span(o)
                        edits.append((a0, b0, new))
                        repl[id(o)] = ("id", new)
                    out.append(Plant("O", "O-swap", slot, f"{a} ↔ {b}", f"{b} ↔ {a}", splice(text, edits),
                                     replace_nodes(src.tree, repl), f"{len(occ)} occurrences exchanged in the leaf"))
            # shift: a stencil-offset name to its neighbour in the same binder list, both read in the leaf
            offs = {n: _offset(n) for n in grp}
            for j, o in enumerate(_ids(leaf, set(named) & set(grp))):
                if not offs.get(o[1]):
                    continue
                stem, k = offs[o[1]]
                for d in (1, -1):
                    nb = next((n for n, v in offs.items() if v == (stem, k + d)), None)
                    if nb and nb in named:
                        planted, exp = one_edit(src, o, nb)
                        out.append(Plant("O", "O-shift", f"{slot}; occurrence {j} of {o[1]}", o[1], nb, planted, exp))
    return out


# ---------------------------------------------------------------- C: constants

def _c_walk(t, out: list, in_product: bool, divisor: bool) -> None:
    """census._consts on the raw parse, keeping each site's node and whether it is a whole divisor (`x / 2`). Also
    reads the body of an applied lambda (census reads it after beta reduction)."""
    k = t[0]
    if CEN.closed(t) and k != "id":
        v = CEN.value(t)
        if v is None or v not in (0, 1) or (v == 1 and in_product):
            out.append((t, v, divisor))
        return
    if k == "app":
        head = T.head(t)
        if head in CEN.GUARDED and len(t[2]) == 2:
            _c_walk(t[2][1], out, False, False)
            return
        if t[1][0] == "id" and all(CEN.strip(a)[0] == "num" for a in t[2]):
            return
        if t[1][0] == "bind":
            _c_walk(t[1], out, False, False)
        for a in t[2]:
            _c_walk(a, out, False, False)
        return
    if k == "bin":
        if t[1] == "→":
            _c_walk(t[3], out, False, False)
            return
        if t[1] == "^":
            _c_walk(t[2], out, False, False)
            return
        if CEN.sqrt_encoding(t):
            _c_walk(t[2], out, False, False)
            return
        _c_walk(t[2], out, t[1] == "*", False)
        _c_walk(t[3], out, t[1] == "*", t[1] == "/")
        return
    if k == "bind":
        _c_walk(t[3], out, False, False)
        return
    if k == "asc":
        _c_walk(t[1], out, in_product, divisor)
        return
    for x in children(t):
        _c_walk(x, out, False, False)


def c_map(c: Fraction) -> Fraction:
    """The brief's fixed map on a coefficient."""
    if c == Fraction(1, 2):
        return Fraction(1, 4)
    if c == Fraction(1, 4):
        return Fraction(1, 2)
    if c == 2:
        return Fraction(1)
    if c == 1:
        return Fraction(2)
    return 2 * c


def c_sites(text: str) -> list:
    src = Src.of(text)
    out: list = []
    _c_walk(src.tree, out, False, False)
    return src, out


def plants_C(text: str) -> list[Plant]:
    src, sites = c_sites(text)
    out = []
    for j, (node, v, divisor) in enumerate(sites):
        if v is None:
            continue                     # a closed term with no exact value (√2): no map applies
        if divisor:                      # `x / d` is the coefficient 1/d (census judgement 4)
            c, c2 = 1 / v, c_map(1 / v)
            new_v = 1 / c2
            what = f"divisor {v} (coefficient {c} -> {c2})"
        else:
            new_v = c_map(v)
            what = f"coefficient {v} -> {new_v}"
        new = render(new_v, style_of(node))
        planted, exp = one_edit(src, node, new)
        out.append(Plant("C", "C-map", f"site {j}: {what}", src.src(node), new, planted, exp))
    return out


# ---------------------------------------------------------------- D: domain

def _range_hyps(src: Src, p: str | None):
    """The CFL-range hypotheses of the statement (census.is_range), with their node: [(node, side of p)]. side is
    "lower" (`c ≤ p`) or "upper" (`p ≤ c`, `|p| ≤ c`)."""
    neg, t = peel(src.tree)
    out = []
    lh = leading_hyps(src, t, p)
    if not lh or p not in lh[1]:
        return out
    for _, h in lh[2]:
        hn = T.normalize(h)
        if not CEN.is_range(hn, p) or h[0] != "bin" or h[1] not in ("≤", "<", "≥", ">"):
            continue
        left_has = p in T.free(h[2])
        lower = (h[1] in ("≤", "<")) != left_has          # c ≤ p, p ≥ c: lower
        out.append((h, "lower" if lower else "upper"))
    return out


FLIP_STRICT = {"≤": "<", "<": "≤", "≥": ">", ">": "≥"}


def plants_D(text: str) -> list[Plant]:
    src = Src.of(text)
    p = cfl_param(text)
    out = []
    for h, side in _range_hyps(src, p):
        k = src.op_token(h)
        a, b = src.toks[k][2], src.toks[k][3]
        op2 = FLIP_STRICT[h[1]]
        rule = "D-open" if h[1] in ("≤", "≥") else "D-close"
        out.append(Plant("D", rule, f"{side} endpoint: {src.src(h)}", src.src(h), op2,
                         splice(text, [(a, b, op2)]), replace_nodes(src.tree, {id(h): ("bin", op2, h[2], h[3])})))
        if side == "upper":
            cnode = h[3] if h[1] in ("≤", "<") else h[2]
            v = CEN.value(cnode)
            if v is not None and v != 0:
                new = render(v / 2, style_of(cnode))
                planted, exp = one_edit(src, cnode, new)
                out.append(Plant("D", "D-half", f"upper endpoint: {src.src(h)}", src.src(cnode), new, planted, exp))
    return out


def _mono_domain(src: Src):
    """The domain lambda of a MonotoneOn3 application and its conjuncts (relation nodes)."""
    found = []

    def walk(t):
        if t[0] == "app" and T.head(t) == "MonotoneOn3":
            found.append(t[2][0])
            return
        for x in children(t):
            walk(x)
    walk(src.tree)
    if len(found) != 1 or found[0][0] != "bind":
        return None, []
    d = found[0]
    conj = []

    def split_and(t):
        if t[0] == "bin" and t[1] == "∧":
            split_and(t[2])
            split_and(t[3])
        else:
            conj.append(t)
    split_and(d[3])
    return d, conj


def _additive_const(e):
    """The closed nonzero summand of `a + c` (or `c + a`), else None."""
    if e[0] == "bin" and e[1] in ("+", "-"):
        for side in (3, 2):
            x = e[side]
            if CEN.closed(x) and CEN.value(x) not in (None, 0) and not (side == 3 and e[1] == "-"):
                return x
    return None


def plants_D_mono(text: str) -> list[Plant]:
    """D on a MonotoneOn3-domain unit: one conjunct of the state domain, `≤` <-> `<`, or its constant c -> c/2."""
    src = Src.of(text)
    d, conj = _mono_domain(src)
    out = []
    for j, c in enumerate(conj):
        if c[0] != "bin" or c[1] not in FLIP_STRICT:
            continue
        k = src.op_token(c)
        op2 = FLIP_STRICT[c[1]]
        out.append(Plant("D", "D-mono-strict", f"domain conjunct {j}: {src.src(c)}", src.src(c), op2,
                         splice(text, [(src.toks[k][2], src.toks[k][3], op2)]),
                         replace_nodes(src.tree, {id(c): ("bin", op2, c[2], c[3])})))
        side = c[3] if CEN.closed(c[2]) else c[2]
        cn = _additive_const(side)
        if cn is not None:
            new = render(CEN.value(cn) / 2, style_of(cn))
            planted, exp = one_edit(src, cn, new)
            out.append(Plant("D", "D-mono-half", f"domain conjunct {j}: {src.src(c)}", src.src(cn), new, planted,
                             exp))
    return out


# ---------------------------------------------------------------- Q: quantifier

def plants_Q(text: str) -> list[Plant]:
    src = Src.of(text)
    neg, t = peel(src.tree)
    lh = leading_hyps(src, t, None)
    if not lh or not lh[2]:
        return []
    bind, names, hyps, concl = lh
    out = []
    if not neg:                                           # Q-a: ∀ x, h → P  ->  ∃ x, h ∧ P
        k0 = src.tok_span(bind)[0]
        assert src.toks[k0][1] == "∀"
        edits = [(src.toks[k0][2], src.toks[k0][3], "∃")]
        for arrow, _ in hyps:
            k = src.op_token(arrow)
            edits.append((src.toks[k][2], src.toks[k][3], "∧"))
        body = concl
        for _, h in reversed(hyps):
            body = ("bin", "∧", h, body)
        exp = replace_nodes(src.tree, {id(bind): ("bind", "exists", bind[2], body)})
        out.append(Plant("Q", "Q-a", f"outermost binder ∀ {' '.join(names)} and its {len(hyps)} hypotheses",
                         "∀ … →", "∃ … ∧", splice(text, edits), exp))
    else:                                                 # Q-b: ¬ ∀ x, h → P  ->  ∀ x, h → ¬ P
        a_not, b_not = src.char_span(src.tree)
        a_in, b_in = src.char_span(t)
        a_c, b_c = src.char_span(concl)
        pc = text[a_c:b_c]
        neg_c = f"¬ {pc}" if concl[0] == "app" else f"¬ ({pc})"
        inner = text[a_in:a_c] + neg_c + text[b_c:b_in]
        planted = text[:a_not] + inner + text[b_not:]
        exp = replace_nodes(t, {id(concl): ("not", concl)})
        out.append(Plant("Q", "Q-b", f"¬ moved inside ∀ {' '.join(names)} and its {len(hyps)} hypotheses",
                         "¬ (∀ …, … → P)", "∀ …, … → ¬ P", planted, exp))
    return out


# ---------------------------------------------------------------- N: direction / polarity

FLIP_DIR = {"≤": "≥", "≥": "≤", "<": ">", ">": "<"}


def _conclusion_relations(t) -> list:
    """Order relations in the propositional skeleton of the conclusion (census.conclusion / order_in_skeleton, on the
    raw parse; a `¬` above is looked through)."""
    while True:
        if t[0] == "not":
            t = t[1]
        elif t[0] == "bind" and t[1] == "forall":
            t = t[3]
        elif t[0] == "bin" and t[1] == "→":
            t = t[3]
        else:
            break
    out = []

    def sk(x):
        if x[0] == "not":
            sk(x[1])
        elif x[0] == "bin" and x[1] in ("∧", "∨", "↔"):
            sk(x[2])
            sk(x[3])
        elif x[0] == "bin" and x[1] in FLIP_DIR:
            out.append(x)
    sk(t)
    return out


def plants_N(text: str) -> list[Plant]:
    src = Src.of(text)
    out = []
    neg, t = peel(src.tree)
    if neg:                                               # drop the leading ¬ of a refutation
        a, b = src.char_span(src.tree)
        a_in, b_in = src.char_span(t)
        out.append(Plant("N", "N-drop-neg", "the leading ¬", "¬ (…)", "…", text[:a] + text[a_in:b_in] + text[b:], t))
    for j, r in enumerate(_conclusion_relations(src.tree)):
        k = src.op_token(r)
        op2 = FLIP_DIR[r[1]]
        out.append(Plant("N", "N-flip", f"conclusion relation {j}: {src.src(r)[:60]}", r[1], op2,
                         splice(text, [(src.toks[k][2], src.toks[k][3], op2)]),
                         replace_nodes(src.tree, {id(r): ("bin", op2, r[2], r[3])})))
    return out


RULES = {"O": plants_O, "C": plants_C, "D": plants_D, "Q": plants_Q, "N": plants_N}


# ---------------------------------------------------------------- bases

def writer_bases() -> list[dict]:
    """The arm S writer texts whose rev-9 harness label is MATCH / OS-PROVED / LC-PROVED, with their unit key (the
    reference they were scored against) and the census's cluster / claim kind for that text."""
    cen = {w["text_id"]: w for w in CEN.load()["writer"]}
    out = []
    for run, wdir, eqp in WRITER_LABELS:
        st = json.loads((wdir / "statements.json").read_text())
        eq = json.loads(eqp.read_text())["units"]
        for key, u in sorted(eq.items(), key=lambda kv: kv[1]["id"]):
            tid = f"{run} {u['id']}"
            c = cen[tid]
            out.append({"base": tid, "kind": "writer", "key": key, "cluster": c["cluster"], "claims": c["claims"],
                        "verdict": c["verdict"], "statement": st[u["id"]]["statement"], "base_label": u["outcome"],
                        "eligible": u["outcome"] in BASE_LABELS})
    return out


def reference_bases() -> list[dict]:
    """Every population unit's reference statement (store text, as the census reads it)."""
    return [{"base": f"reference {u['key']}", "kind": "reference", "key": u["key"], "cluster": u["cluster"],
             "claims": u["claims"], "verdict": u["verdict"], "statement": u["statement"], "base_label": "reference",
             "eligible": True} for u in CEN.load()["units"]]


# ---------------------------------------------------------------- the draw

def _arm(p: Plant) -> str:
    if p.rule in ("D-mono-strict", "D-mono-half"):
        return "D-mono"
    return p.rule if p.atom == "Q" else p.atom


def candidates(bases: list[dict], arm: str) -> dict[str, list[Plant]]:
    """{base id: the plants of the arm on it}."""
    fn = plants_D_mono if arm == "D-mono" else RULES[arm[0]]
    out = {}
    for b in bases:
        ps = [p for p in fn(b["statement"]) if _arm(p) == arm]
        for p in ps:
            check_plant(b["statement"], p)
        if ps:
            out[b["base"]] = ps
    return out


def _pick(rng: random.Random, ps: list[Plant], want: str | None, used: set) -> Plant | None:
    free = [p for p in ps if (p.rule, p.slot, p.planted) not in used]
    if not free:
        return None
    pref = [p for p in free if p.rule == want] or free
    return pref[rng.randrange(len(pref))]


def draw_arm(arm: str, bases: list[dict], target: int, rng: random.Random, fixed_clusters: list[str] | None = None):
    """Up to `target` plants of one arm, at most PER_CLUSTER per cluster: clusters in a seeded order, one plant per
    cluster per round (a second round only if the first falls short); in a cluster, its bases in a seeded order
    (a second plant on a second base if there is one); in a base, the rule's arms taken in a seeded cycle so each arm
    is exercised; the site within the arm drawn by the seeded RNG."""
    cand = candidates(bases, arm)
    by_cl: dict[str, list[dict]] = {}
    for b in bases:
        if b["base"] in cand:
            by_cl.setdefault(b["cluster"], []).append(b)
    clusters = sorted(by_cl) if fixed_clusters is None else [c for c in fixed_clusters if c in by_cl]
    if fixed_clusters is None:
        rng.shuffle(clusters)
    for c in clusters:
        by_cl[c].sort(key=lambda b: b["base"])
        rng.shuffle(by_cl[c])
    rules = sorted({p.rule for ps in cand.values() for p in ps})
    rng.shuffle(rules)
    picks, used = [], set()
    for rnd in range(PER_CLUSTER):
        for c in clusters:
            if len(picks) >= target:
                break
            bs = by_cl[c]
            b = bs[rnd % len(bs)]
            p = _pick(rng, cand[b["base"]], rules[len(picks) % len(rules)], used)
            if p is None:
                continue
            used.add((p.rule, p.slot, p.planted))
            picks.append((b, p))
    return picks


def draw(seed: int = SEED) -> list[dict]:
    """Every plant of the probe, in a fixed order, each a dict ready for results.json (labels added by probe.py)."""
    wb = [b for b in writer_bases() if b["eligible"]]
    refs = reference_bases()
    plants: list[tuple[str, dict, Plant]] = []

    def add(arm, picks):
        plants.extend((arm, b, p) for b, p in picks)

    for arm in ("O", "C", "D", "Q-a"):
        add(arm, draw_arm(arm, wb, TARGET[arm], random.Random(f"{seed}:{arm}")))
    # Q-b and N: the writer texts first, then reference statements from other clusters (seeded order, statements of
    # at most MAX_REF_CHARS characters, one unit per cluster) until the arm has >= MIN_CLUSTERS clusters and its
    # target number of plants
    for arm, need in (("Q-b", TARGET["Q-b"]), ("N", TARGET["N"])):
        rng = random.Random(f"{seed}:{arm}")
        picks = draw_arm(arm, wb, TARGET[arm], rng)
        have = {b["cluster"] for b, _ in picks}
        pool = candidates([r for r in refs if r["cluster"] not in have and len(r["statement"]) <= MAX_REF_CHARS], arm)
        cl_units: dict[str, list[dict]] = {}
        for r in refs:
            if r["base"] in pool:
                cl_units.setdefault(r["cluster"], []).append(r)
        order = sorted(cl_units)
        rng.shuffle(order)
        for c in order:
            if len({b["cluster"] for b, _ in picks}) >= MIN_CLUSTERS and len(picks) >= need:
                break
            us = sorted(cl_units[c], key=lambda r: r["base"])
            u = us[rng.randrange(len(us))]
            room = min(PER_CLUSTER, TARGET[arm] - len(picks))
            picks += draw_arm(arm, [u], room, rng)
        add(arm, picks)
    # D on the MonotoneOn3-domain units: no writer text has one (the one written, pilot 2 w03, is STRUCTURE_DIFFERS),
    # so one reference unit per cluster, a supplementary arm reported apart
    rng = random.Random(f"{seed}:D-mono")
    units = []
    for c in MONO_CLUSTERS:
        us = sorted((r for r in refs if r["cluster"] == c), key=lambda r: r["base"])
        units.append(us[rng.randrange(len(us))])
    add("D-mono", draw_arm("D-mono", units, TARGET["D-mono"], rng))
    out = []
    count: dict[str, int] = {}
    for arm, b, p in plants:
        pre = {"Q-a": "Qa", "Q-b": "Qb", "D-mono": "Dm"}.get(arm, arm)
        count[pre] = count.get(pre, 0) + 1
        out.append({"id": f"{pre}{count[pre]:02d}", "atom": p.atom, "arm": arm, "rule": p.rule, "unit": b["key"],
                    "cluster": b["cluster"], "claims": b["claims"], "verdict": b["verdict"], "base": b["base"],
                    "base_kind": b["kind"], "base_label": b["base_label"], "original": b["statement"],
                    "planted": p.planted, "site": p.site(), "note": p.note})
    return out


if __name__ == "__main__":
    for x in draw():
        print(x["id"], x["rule"], x["cluster"], x["base"], "|", x["site"]["slot"][:70], "|",
              x["site"]["original"][:30], "->", x["site"]["planted"][:30])
