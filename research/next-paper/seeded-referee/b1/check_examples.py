"""Decide, for each candidate example pair of B1's brief, whether it is an instance of a faithful-item rewrite family,
and write the example files from the pairs that are not.

The faithful-item rule file is committed after B1 is pinned; it may not use a rewrite outside F1-F6 as listed here.

The families are PREREG.md section 9's, numbered here:
  F1  sqrt(x^2) <-> |x| <-> max x (-x)
  F2  the min / max limiter forms: one limiter written with min / max vs another equivalent min / max nesting, or vs
      minmod / clamp forms
  F3  vacuous binders (a bound variable not used)
  F4  a lambda vs its beta-reduced form
  F5  conjunct order
  F6  `¬ (a < b)` <-> `b ≤ a` and the other order-negation flips
A pair is an instance if one side is obtained from the other by one or more applications of F1-F6. We read that
generously (README.md, "Family readings"): a pair is FLAGGED if ANY part of the difference between its two sides is
explained by a family, even when the rest of the difference is something else (an example whose verdict rests on
another difference would still show the rewrite as harmless). Flagged pairs are not written to examples/.

How (on parsed terms; no regex on statement text): both sides are parsed by the frozen harness's term parser
(`../../fresh-writer/harness/leanterm.py`, as `../probe/plant.py` imports it) and walked node by node, bound names
renamed positionally. At each pair of nodes that differ, the family detectors run first (each rewrites one side one
step towards the other and the walk goes on, so several families can be found in one pair):
  F4  exactly one side is a beta-redex `(fun x => b) a` (or an eta-expansion `fun x => g x`): reduce it.
  F3  the two sides drop a different number of vacuous binder names (a name of a `∀` / `∃` group not free in the
      rest; a named hypothesis binder `(h : P)` with h unused counts, read as `P → ...`).
  F6  exactly one side is a negation and the two read as the same literal under the harness's order reading
      (`structure.literal`: `a < b` is `¬ (b ≤ a)`, `a ≠ b` is `¬ (a = b)`; double negations dropped); generous
      extension: the same relation written the other way round (`a > b` vs `b < a`, `a ≥ b` vs `b ≤ a`).
  F5  both sides are chains of `∧` (or of `∨`, or of premises `p → q → ...`) and a reordering of one side's items
      pairs them better than the order as written (exact equality first, then equal truth values at every sample
      point); with different lengths, the items common to both appear in another order.
  F1  both sides are absolute-value forms (`|x|`, `abs x`, `Real.sqrt (x ^ 2)`, `Real.sqrt (x * x)`, `max x (-x)`)
      of different kinds; or one side is such a form and the other is not, with equal values at every sample.
  F2  one side is a limiter application (min, max, minmod, clamp, or `if then else`) and the other is not, or both
      are and they differ but have equal values at every sample (another nesting or argument order).
Where no detector fires, nodes of the same shape are compared child by child; nodes of different shape are an
"other" difference. At every other difference, F1 / F2 are flagged if the two sides hold different numbers of
absolute-value forms (by kind) or of limiter applications (by name); the same count over the whole statements is
compared too. Every other difference is evaluated exactly (fractions, Lean's junk values) at 24 fixed sample points
of its free variables, a sanity check of the pair's verdict, never a proof.

Also checked per pair: the reference side is part 1 of the named G1-enc statement file (provenance); a kept mismatch
example's site: its `lean_term` parses to the smallest writer-side subterm containing every difference and its `slot`
is that subterm's place in the statement split (negation / parameters / hypothesis / body); a kept match example has
no issue; no side of any pair is the text of a study population unit's reference statement, of a pilot writer
statement or of a probe plant (study overlap, `overlap`).

Atom tags (PREREG.md section 10): every kept pair carries `resembles` in candidates.json, `{"atom", "why"}`, the
atom of PREREG.md section 5 its edit resembles (ATOMS; ` (weak)` appended when only the closest), or `none`, with a
one-line reason. They are our judgement, not computed; this script only checks that each kept pair has one and
writes them to INDEX.md's `resembles` column. The tags are not staged: example files carry no tag.

Usage (from the repository root):
  uv run python research/next-paper/seeded-referee/b1/check_examples.py            # print the report
  uv run python research/next-paper/seeded-referee/b1/check_examples.py --write    # write the report, examples/
  uv run python research/next-paper/seeded-referee/b1/check_examples.py --check    # exit 1 if any written file drifts
"""

from __future__ import annotations

import argparse
import itertools
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
NP = ROOT / "research" / "next-paper"
FW = NP / "fresh-writer"
sys.dont_write_bytecode = True          # importing the harness must not write into the frozen tree
sys.path.insert(0, str(FW / "harness"))
import leanterm as T  # noqa: E402
import structure as S  # noqa: E402

CANDIDATES = HERE / "candidates.json"
EXAMPLES = HERE / "examples"
OUT = HERE / "check_examples.out.txt"
ARM = NP / "g1enc-referee" / "arm-10ii"
FAMILIES = {"F1": "sqrt(x^2) <-> |x| <-> max x (-x)", "F2": "min / max limiter forms",
            "F3": "vacuous binders", "F4": "lambda vs beta-reduced form", "F5": "conjunct order",
            "F6": "order-negation flips"}
SLOTS = ("parameters", "hypothesis", "body", "negation")
ATOMS = ("O", "C", "D", "D-mono", "N", "Q-a", "Q-b")
LIMITERS = {"min", "max", "minmod", "clamp", "median"}
SAMPLES = 24
_VALUES = [Fraction(n, d) for n, d in ((1, 1), (-2, 1), (3, 2), (-1, 3), (5, 4), (2, 1), (-3, 4), (7, 3), (1, 5),
                                       (-5, 2), (4, 1), (2, 7), (-7, 5), (3, 1), (-1, 1), (9, 4), (1, 2), (-4, 3),
                                       (6, 5), (-9, 7), (11, 6), (5, 3), (-2, 5), (8, 3), (13, 10))]


# ---------------------------------------------------------------- term helpers

def kids(t) -> list:
    """The children of a node, in a fixed order (binder group types, then the body)."""
    k = t[0]
    if k in ("num", "id"):
        return []
    if k == "app":
        return [t[1], *t[2]]
    if k == "bin":
        return [t[2], t[3]]
    if k == "vec":
        return list(t[1])
    if k == "bind":
        return [ty for _, ty, _ in t[2] if ty is not None] + [t[3]]
    return list(t[1:])


def shape(t):
    """What must agree for two nodes to be compared child by child."""
    k = t[0]
    if k in ("num", "id"):
        return t
    if k == "bin":
        return (k, t[1])
    if k == "app":
        return (k, len(t[2]))
    if k == "bind":
        return (k, t[1], tuple((len(n), ty is None, br) for n, ty, br in t[2]))
    if k == "vec":
        return (k, len(t[1]))
    return (k,)


def at(t, path):
    for i in path:
        t = kids(t)[i]
    return t


def short(name: str) -> str:
    for pre in ("PhysVerify.Scheme.", "Scheme.", "PhysVerify.", "Real.", "Max.", "Min."):
        name = name.removeprefix(pre)
    return name


def fn_name(t) -> str:
    return short(t[1][1]) if t[0] == "app" and t[1][0] == "id" else ""


def is_two(t) -> bool:
    return (t[0] == "num" and t[1] == "2") or (t[0] == "asc" and t[1] == ("num", "2"))


def neg_of(t):
    """x if t is -x, (-1) * x or 0 - x; else None."""
    if t[0] == "neg":
        return t[1]
    if t[0] == "bin" and t[1] == "*":
        c = t[2][1] if t[2][0] == "asc" else t[2]
        if c == ("neg", ("num", "1")):
            return t[3]
    if t[0] == "bin" and t[1] == "-" and (t[2] == ("num", "0") or t[2] == ("asc", ("num", "0"), ("id", "ℝ"))):
        return t[3]
    return None


def abs_form(t):
    """(kind, argument) of an absolute-value form, else None."""
    if t[0] == "abs":
        return ("abs", t[1])
    f = fn_name(t)
    if f == "abs" and len(t[2]) == 1:
        return ("abs", t[2][0])
    if f == "sqrt" and len(t[2]) == 1:
        x = t[2][0]
        if x[0] == "bin" and x[1] == "^" and is_two(x[3]):
            return ("sqrt(x^2)", x[2])
        if x[0] == "bin" and x[1] == "*" and x[2] == x[3]:
            return ("sqrt(x*x)", x[2])
    if f == "max" and len(t[2]) == 2:
        a, b = t[2]
        if neg_of(b) == a:
            return ("max x (-x)", a)
        if neg_of(a) == b:
            return ("max (-x) x", b)
    return None


def is_limiter(t) -> bool:
    return fn_name(t) in LIMITERS or t[0] == "ite"


def walk_all(t):
    yield t
    for c in kids(t):
        yield from walk_all(c)


def features(t) -> dict[str, dict]:
    """Per family, the forms of it that t holds, counted: F1 absolute-value forms by kind, F2 limiter applications
    by name, F3 vacuous binder names, F4 beta-redexes, F6 negated relations, double negations and relations written
    with > / ≥. Compared between the two sides of a difference the walk could not align."""
    out = {f: {} for f in ("F1", "F2", "F3", "F4", "F6")}

    def bump(f, k):
        out[f][k] = out[f].get(k, 0) + 1
    for x in walk_all(t):
        f = abs_form(x)
        if f:
            bump("F1", f[0])
        if is_limiter(x):
            bump("F2", fn_name(x) or "if-then-else")
        if vacuous(x)[0]:
            bump("F3", "vacuous name")
        if x[0] == "app" and x[1][0] == "bind" and x[1][1] == "fun":
            bump("F4", "beta-redex")
        if x[0] == "not" and (x[1][0] == "not" or (x[1][0] == "bin" and x[1][1] in T.RELATIONS)):
            bump("F6", "¬ of a relation" if x[1][0] == "bin" else "¬ ¬")
        if x[0] == "bin" and x[1] in (">", "≥"):
            bump("F6", f"`{x[1]}`")
    return out


# ---------------------------------------------------------------- exact sampling

def sample_envs(names) -> list[dict]:
    names = sorted(names)
    return [{n: _VALUES[(k * 7 + sum(map(ord, n)) * 3) % len(_VALUES)] for n in names} for k in range(SAMPLES)]


def free_vars(*ts) -> set:
    out = set()
    for t in ts:
        out |= T.free(t)
    return {n for n in out if n not in T.BUILTIN and n not in S.CONSTANTS and short(n) not in T.BUILTIN
            and n not in T.INTERVALS and n not in T.HALF}


def _ev(t, env):
    return T.ev(_alias(t), env)


def _alias(t):
    """Short builtin names for the evaluator (`Real.sqrt` stays, `max`/`min` from any namespace, `sqrt` -> Real.sqrt)."""
    if t[0] == "id":
        s = short(t[1])
        if s == "sqrt":
            return ("id", "Real.sqrt")
        if s in ("max", "min", "abs"):
            return ("id", s)
        return t
    if t[0] in ("num",):
        return t
    if t[0] == "bind":
        return ("bind", t[1], tuple((n, None if ty is None else _alias(ty), br) for n, ty, br in t[2]), _alias(t[3]))
    if t[0] == "app":
        return ("app", _alias(t[1]), tuple(_alias(a) for a in t[2]))
    if t[0] == "vec":
        return ("vec", tuple(_alias(a) for a in t[1]))
    if t[0] == "bin":
        return ("bin", t[1], _alias(t[2]), _alias(t[3]))
    return (t[0],) + tuple(_alias(x) for x in t[1:])


def same_values(a, b) -> str:
    """'equal' (same value at every sample), 'differ', or 'n/a' (a sample the evaluator cannot decide)."""
    envs = sample_envs(free_vars(a, b))
    try:
        for env in envs:
            x, y = _ev(a, env), _ev(b, env)
            if callable(x) or callable(y):
                return "n/a"
            if x != y:
                return "differ"
    except (T.Undecidable, ZeroDivisionError, TypeError, ValueError, IndexError):
        return "n/a"
    return "equal"


# ---------------------------------------------------------------- family detectors (one step on one side)

def rel_norm(t):
    """`a > b` as `b < a`, `a ≥ b` as `b ≤ a` (the relation written the other way round)."""
    if t[0] == "bin" and t[1] == ">":
        return ("bin", "<", t[3], t[2])
    if t[0] == "bin" and t[1] == "≥":
        return ("bin", "≤", t[3], t[2])
    return t


def lit(t):
    """(negated, relation) read as `structure.literal` reads a literal (`a < b` is `¬ (b ≤ a)`, `a ≠ b` is
    `¬ (a = b)`, double negations dropped), but for every relation: structure.literal turns `<` only between
    arithmetic terms, and a bare name such as `lam` is not one there."""
    neg = False
    while t[0] == "not":
        neg, t = not neg, t[1]
    t = rel_norm(t)
    if t[0] == "bin" and t[1] == "<":
        return (not neg, ("bin", "≤", t[3], t[2]))
    if t[0] == "bin" and t[1] == "≠":
        return (not neg, ("bin", "=", t[2], t[3]))
    return (neg, t)


def f6(a, b):
    na, nb = a[0] == "not", b[0] == "not"
    if na != nb and lit(a) == lit(b):
        return ("F6", "a negation read as the order relation it negates (structure.literal)"), b, b
    dna, dnb = na and a[1][0] == "not", nb and b[1][0] == "not"
    if dna != dnb:
        return ("F6", "a double negation dropped"), (a[1][1] if dna else a), (b[1][1] if dnb else b)
    if a[0] == "bin" and b[0] == "bin" and a[1] != b[1] and rel_norm(a)[1] == rel_norm(b)[1] \
            and {a[1], b[1]} in ({"<", ">"}, {"≤", "≥"}):
        return ("F6", "generous: the same relation written the other way round (> / ≥ vs < / ≤)"), rel_norm(a), rel_norm(b)
    return None


def beta(t):
    """One beta step at the top of a redex, or one eta step of a lambda; else None."""
    if t[0] == "app" and t[1][0] == "bind" and t[1][1] == "fun":
        fn, args = t[1], t[2]
        names = T.bound_names(fn)
        k = min(len(names), len(args))
        body = T.subst(fn[3], dict(zip(names[:k], args[:k])))
        if k < len(names):
            rest = []
            for ns, ty, br in fn[2]:
                keep = tuple(n for n in ns if n in names[k:])
                if keep:
                    rest.append((keep, ty, br))
            body = ("bind", "fun", tuple(rest), body)
        return ("app", body, args[k:]) if len(args) > k else body
    if t[0] == "bind" and t[1] == "fun":
        names = T.bound_names(t)
        body = t[3]
        if body[0] == "app" and len(body[2]) >= len(names) and \
                tuple(body[2][len(body[2]) - len(names):]) == tuple(("id", n) for n in names):
            head = ("app", body[1], body[2][:len(body[2]) - len(names)]) if len(body[2]) > len(names) else body[1]
            if not (T.free(head) & set(names)):
                return head
    return None


def f4(a, b):
    ra, rb = beta(a), beta(b)
    if (ra is None) != (rb is None):
        return ("F4", "a beta-redex (or an eta-expanded lambda) on one side only"), \
            (ra if ra is not None else a), (rb if rb is not None else b)
    return None


def vacuous(t):
    """(number of vacuous names, t with them dropped / named hypotheses made arrows) for a ∀ / ∃ node, else (0, t)."""
    if t[0] != "bind" or t[1] not in ("forall", "exists"):
        return 0, t
    flat = [(n, ty, br) for ns, ty, br in t[2] for n in (ns or ("",))]
    body, k = t[3], 0
    for i in range(len(flat) - 1, -1, -1):
        n, ty, br = flat[i]
        rest = {x for x in T.free(body)} | {x for _, ty2, _ in flat[i + 1:] if ty2 is not None for x in T.free(ty2)}
        if br == "[" or not n or n in rest:
            body = ("bind", t[1], ((((n,) if n else ()), ty, br),), body)
            continue
        k += 1
        if ty is not None and S.is_prop(ty):
            body = ("bin", "→" if t[1] == "forall" else "∧", ty, body)
    return k, body


def f3(a, b):
    ka, va = vacuous(a)
    kb, vb = vacuous(b)
    if ka != kb:
        return ("F3", f"vacuous bound names: {ka} on the reference side, {kb} on the other"), va, vb
    return None


def chain(t, op):
    if op == "→":
        out = []
        while t[0] == "bin" and t[1] == "→" and S.is_prop(t[2]):
            out += [t[2]]
            t = t[3]
        return out, t
    out = []

    def go(x):
        if x[0] == "bin" and x[1] == op:
            go(x[2])
            go(x[3])
        else:
            out.append(x)
    go(t)
    return out, None


def rebuild(items, op, tail=None):
    if op == "→":
        out = tail
        for x in reversed(items):
            out = ("bin", "→", x, out)
        return out
    out = items[-1]
    for x in reversed(items[:-1]):
        out = ("bin", op, x, out)
    return out


def _pair_cost(x, y) -> int:
    if x == y:
        return 0
    return 1 if same_values(x, y) == "equal" else 3


def f5(a, b):
    for op in ("∧", "∨", "→"):
        if not (a[0] == "bin" and b[0] == "bin" and a[1] == op and b[1] == op):
            continue
        ca, ta = chain(a, op)
        cb, tb = chain(b, op)
        if len(ca) < 2 and len(cb) < 2:
            return None
        if len(ca) == len(cb):
            n = len(ca)
            ident = sum(_pair_cost(x, y) for x, y in zip(ca, cb))
            perms = itertools.permutations(range(n)) if n <= 6 else [tuple(range(n))]
            best = min(perms, key=lambda p: (sum(_pair_cost(ca[i], cb[p[i]]) for i in range(n)), p))
            cost = sum(_pair_cost(ca[i], cb[best[i]]) for i in range(n))
            if cost < ident:
                what = {"∧": "conjunct", "∨": "disjunct (generous)", "→": "premise"}[op]
                return ("F5", f"{what} order"), rebuild(ca, op, ta), rebuild([cb[best[i]] for i in range(n)], op, tb)
            return None
        common = [x for x in ca if x in cb]
        if [x for x in cb if x in common] != common:
            return ("F5", "the items common to both sides appear in another order"), a, b
        return None
    return None


def f1(a, b):
    fa, fb = abs_form(a), abs_form(b)
    if fa and fb and fa[0] != fb[0]:
        return ("F1", f"{fa[0]} vs {fb[0]}"), fa[1], fb[1]
    if (fa is None) != (fb is None) and same_values(a, b) == "equal":
        return ("F1", f"{(fa or fb)[0]} vs an equal expression of another form"), a, a
    return None


def f2(a, b):
    la, lb = is_limiter(a), is_limiter(b)
    if la != lb:
        return ("F2", "a limiter form on one side only"), a, a
    if la and lb and a != b and same_values(a, b) == "equal":
        return ("F2", "two limiter forms with equal values (another nesting or argument order)"), a, a
    return None


DETECTORS = (f4, f3, f6, f5, f1, f2)


# ---------------------------------------------------------------- the walk

class Walk:
    def __init__(self):
        self.hits: list[tuple[str, str]] = []
        self.other: list[tuple[tuple, tuple, tuple, str]] = []      # (path, ref node, writer node, values)
        self.rewritten = False                                     # a detector fired: paths below are not plain

    def go(self, a, b, path=()):
        if a == b:
            return
        for det in DETECTORS:
            r = det(a, b)
            if r is not None:
                self.hits.append(r[0])
                self.rewritten = True
                self.go(r[1], r[2], path)
                return
        if a[0] == "id" and b[0] == "id" and short(a[1]) == short(b[1]):
            return                                                 # one name, written with its namespace or not
        if shape(a) == shape(b) and a[0] not in ("num", "id"):
            if a[0] == "bind":
                m = {nb: na for (nsa, _, _), (nsb, _, _) in zip(a[2], b[2]) for na, nb in zip(nsa, nsb) if na != nb}
                if m:
                    b = ("bind", b[1], tuple((tuple(m.get(n, n) for n in ns), ty, br) for ns, ty, br in b[2]),
                         T.rename_bound(b[3], m))
            pairs = list(zip(kids(a), kids(b)))
            # a real expression whose value is the same but whose children are not (a + b vs b + a, a sum
            # regrouped): one difference, so that the values check judges the expression, not its pieces
            if not (T.is_arith(a) and T.is_arith(b) and same_values(a, b) == "equal"
                    and any(x != y and same_values(x, y) != "equal" for x, y in pairs)):
                for i, (x, y) in enumerate(pairs):
                    self.go(x, y, path + (i,))
                return
        self.other_difference(path, a, b)

    def other_difference(self, path, a, b):
        fa, fb = features(a), features(b)
        for f in fa:
            if fa[f] != fb[f]:
                self.hits.append((f, f"{FAMILIES[f]}: {fa[f] or '{}'} vs {fb[f] or '{}'} inside a difference"))
        self.other.append((path, a, b, same_values(a, b)))


def lca(paths: list[tuple]) -> tuple:
    if not paths:
        return ()
    out = []
    for xs in zip(*paths):
        if all(x == xs[0] for x in xs):
            out.append(xs[0])
        else:
            break
    return tuple(out)


def slot_of(t, path: tuple, ref) -> str:
    """The place of the node at path in the statement split: negation / parameters / hypothesis / body."""
    if not path and t[0] == "not" and ref[0] != "not":
        return "negation"
    if t[0] == "not":
        if not path:
            return "negation"
        t, path = t[1], path[1:]
    while True:
        if t[0] == "bind" and t[1] in ("forall", "exists"):
            ntypes = len([ty for _, ty, _ in t[2] if ty is not None])
            if not path or path[0] < ntypes:
                return "parameters"
            t, path = t[3], path[1:]
            continue
        if t[0] == "bin" and t[1] in ("→", "∧") and S.is_prop(t[2]) and not (t[2][0] == "app" and T.head(t[2])):
            if not path:
                return "body"
            if path[0] == 0:
                return "hypothesis"
            t, path = t[3], path[1:]
            continue
        return "body"


def check_pair(ref: str, writer: str) -> dict:
    """Families found (list of (family, detail)), the other differences and the writer-side site of the difference."""
    a, b = T.parse(ref), T.parse(writer)
    w = Walk()
    w.go(a, b)
    fa, fb = features(a), features(b)
    for f in fa:
        if fa[f] != fb[f]:
            w.hits.append((f, f"{FAMILIES[f]} over the whole statement: {fa[f] or '{}'} vs {fb[f] or '{}'}"))
    fams = sorted({f for f, _ in w.hits})
    site = None
    if not w.rewritten and w.other:
        p = lca([o[0] for o in w.other])
        site = {"path": p, "node": at(b, p), "slot": slot_of(b, p, a)}
    return {"families": fams, "hits": w.hits, "other": w.other, "site": site}


# ---------------------------------------------------------------- the candidates

def part1(path: Path) -> str:
    txt = path.read_text()
    m = re.search(r"-- 1\. The statement\.\ndef \w+ : Prop :=\n  (.*?)\n\n-- 2", txt, re.S)
    if not m:
        raise ValueError(f"{path}: no single part-1 statement")
    return m.group(1)


def norm_ws(s: str) -> str:
    return " ".join(s.split())


def strings(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from strings(v)


def rows(path: Path) -> dict:
    out = {}
    for line in path.read_text().splitlines():
        if line.startswith("#") or not line.strip():
            continue
        cols = [c.strip() for c in line.split(" | ")]
        out[cols[0]] = cols
    return out


def study_material() -> tuple[dict, dict]:
    """({normalised text: where}, {spec file: [population cluster ...]}): the population units' reference statements,
    the arm S pilot writer statements and the first probe's plant texts; and the spec file of each population unit."""
    pop = rows(FW / "population.txt")
    refs = json.loads((FW / "harness" / "data" / "references.json").read_text())["references"]
    units = json.loads((FW / "harness" / "data" / "store_units.json").read_text())
    texts = {}

    def ident(uid, claim, theorems):
        return (uid, claim, tuple(theorems))
    pop_ids = {ident(k.split(" :: ")[0], c[7], c[8].split()): c[-1] for k, c in pop.items()}
    pop_keys = {}
    for u in units["units"]:
        i = ident(u["key"].rsplit(" #", 1)[0], u["claim"], [n for n, _ in u["theorems"]])
        if i in pop_ids:
            pop_keys[u["key"]] = pop_ids[i]
    if len(set(pop_keys.values())) != len(set(pop_ids.values())):
        raise ValueError("not every population cluster maps to a store unit")
    for key, r in refs.items():
        if key in pop_keys:
            for f in ("statement", "source_statement"):
                texts.setdefault(norm_ws(r[f]), f"population reference {key} ({pop_keys[key]})")
    for p in (FW / "runs" / "pilot" / "writer" / "s1" / "statements.json",
              FW / "runs" / "pilot2" / "writer" / "s2" / "statements.json"):
        for s in strings(json.loads(p.read_text())):
            if "∀" in s or "∃" in s or "¬" in s:
                texts.setdefault(norm_ws(s), f"pilot writer statement ({p.relative_to(NP)})")
    for pl in json.loads((NP / "seeded-referee" / "probe" / "results.json").read_text())["plants"]:
        for f in ("original", "planted"):
            if isinstance(pl.get(f), str):
                texts.setdefault(norm_ws(pl[f]), f"probe {pl['id']} {f}")
    spec_of = {}
    by_uid = {}
    for u in units["units"]:
        by_uid.setdefault((u["key"].rsplit(" #", 1)[0], u["claim"]), u["spec_file"])
    for key, cols in pop.items():
        sf = by_uid.get((key.split(" :: ")[0], cols[7]), key.split(" :: ")[0])
        spec_of.setdefault(sf, []).append(cols[-1])
    return texts, spec_of


def load() -> dict:
    return json.loads(CANDIDATES.read_text())


def resembles_problems(c: dict) -> list[str]:
    """A kept pair's atom tag: an atom of ATOMS (optionally ` (weak)`) or `none`, and a reason."""
    tag = c.get("resembles")
    if not isinstance(tag, dict) or not str(tag.get("why", "")).strip():
        return ["no `resembles` tag with a reason"]
    atom = str(tag.get("atom", "")).removesuffix(" (weak)")
    if atom not in ATOMS + ("none",) or tag["atom"] == "none (weak)":
        return [f"resembles {tag.get('atom')!r} is not an atom of PREREG.md section 5 or `none`"]
    return []


def evaluate(data: dict | None = None) -> list[dict]:
    data = data or load()
    key = json.loads((ARM / "key.json").read_text())["units"]
    texts, spec_of = study_material()
    out = []
    for c in data["candidates"]:
        unit = c["unit"]
        src = ARM / "bundles" / "b10p" / "statements" / f"{unit}.lean"
        ref = part1(src)
        if part1(ARM / "bundles" / "b10f" / "statements" / f"{unit}.lean") != ref:
            raise ValueError(f"{c['id']}: {unit} differs between the two 10.ii bundles")
        problems = []
        try:
            r = check_pair(ref, c["statement"])
        except (T.ParseError, S.StructureError) as e:
            r = {"families": ["UNPARSED"], "hits": [("UNPARSED", str(e))], "other": [], "site": None}
        if c["verdict"] not in ("match", "mismatch"):
            problems.append(f"verdict {c['verdict']!r}")
        flagged = bool(r["families"])
        if not flagged:
            problems += resembles_problems(c)
            if c["verdict"] == "match":
                if c["issues"]:
                    problems.append("a match example with issues")
                bad = [o for o in r["other"] if o[3] == "differ"]
                if bad:
                    problems.append(f"match example whose terms differ in value at {T.pr(bad[0][1])[:60]}")
            else:
                if not 1 <= len(c["issues"]) <= 3:
                    problems.append("a mismatch example needs 1 to 3 issues")
                site = r["site"]
                if site is None:
                    problems.append("a mismatch example with no difference found")
                else:
                    iss = c["issues"][0]["site"]
                    if iss["slot"] not in SLOTS:
                        problems.append(f"slot {iss['slot']!r}")
                    if iss["slot"] != site["slot"]:
                        problems.append(f"slot {iss['slot']!r}, but the difference is in the {site['slot']}")
                    try:
                        same = T.parse(iss["lean_term"]) == site["node"]
                    except T.ParseError:
                        same = False
                    if not same:
                        problems.append(f"lean_term is not the smallest differing subterm {T.pr(site['node'])[:80]}")
                    if norm_ws(iss["lean_term"]) not in norm_ws(c["statement"]):
                        problems.append("lean_term is not a substring of the statement")
        hits = [f"{where} ({c['id']} {side})" for side, s in (("reference", ref), ("statement", c["statement"]))
                if (where := texts.get(norm_ws(s)))]
        if hits:
            flagged = True
            problems.append("study material: " + "; ".join(hits))
        spec_file = key[unit]["spec_file"]
        out.append({"c": c, "ref": ref, "src": src.relative_to(ROOT).as_posix(),
                    "spec_src": (ARM / "common" / "specs" / f"{unit}.json").relative_to(ROOT).as_posix(),
                    "claim": key[unit]["claim"], "spec_file": spec_file,
                    "spec_shared": sorted(set(spec_of.get(spec_file, []))), "r": r, "flagged": flagged,
                    "problems": problems, "study_hits": hits})
    kept = [x for x in out if not x["flagged"]]
    for i, x in enumerate(kept, 1):
        x["eid"] = f"e{i:02d}"
    return out


# ---------------------------------------------------------------- outputs

def describe_other(r: dict) -> str:
    vals = {}
    for o in r["other"]:
        vals[o[3]] = vals.get(o[3], 0) + 1
    if not r["other"]:
        return "no other difference (equal up to bound names)"
    parts = ", ".join(f"{k} {v}" for k, v in sorted(vals.items()))
    return f"{len(r['other'])} other difference(s) (values at {SAMPLES} samples: {parts})"


def report(res: list[dict]) -> str:
    L = ["# check_examples.py output (written by `check_examples.py --write`; do not edit)",
         "#",
         "# The faithful-item rule file is committed after B1 is pinned; it may not use a rewrite outside F1-F6 as listed",
         "# in check_examples.py and README.md.",
         "#",
         "# One line per candidate pair (candidates.json): the example id it became, or `removed`; its verdict; the",
         "# families found (`clean` if none), then the other differences and the values check. Below each flagged pair:",
         "# where each family was found. `study overlap` lists any side that is study material (none may be).",
         ""]
    for x in res:
        c, r = x["c"], x["r"]
        fam = ", ".join(r["families"]) if r["families"] else "clean"
        dest = x.get("eid", "removed")
        L.append(f"{c['id']} -> {dest:7}  {c['verdict']:8}  {fam:12}  {describe_other(r)}")
        for f, d in r["hits"]:
            L.append(f"    {f}: {d}")
        if not x["flagged"] and c["verdict"] == "mismatch" and r["site"]:
            L.append(f"    site: slot {r['site']['slot']}, smallest differing subterm {T.pr(r['site']['node'])[:90]}")
        for p in x["problems"]:
            L.append(f"    PROBLEM: {p}")
    L += ["", "## Study overlap", "",
          "No side of any candidate may be the text of a population unit's reference statement, an arm S pilot writer",
          "statement or a first-probe plant (original or planted). Spec files the examples share with population units",
          "are listed (informational: the examples' units are not population units, but their schemes' other claims",
          "are)."]
    for x in res:
        hits = "; ".join(x["study_hits"]) or "none"
        L.append(f"{x['c']['id']}: text overlap {hits}; spec file {x['spec_file']} shared with population clusters "
                 f"{', '.join(x['spec_shared']) or 'none'}")
    n_kept = sum(1 for x in res if not x["flagged"])
    n_bad = sum(1 for x in res if x["problems"] and not x["flagged"])
    L += ["", f"candidates {len(res)}, kept {n_kept}, removed {len(res) - n_kept}, problems on kept pairs {n_bad}"]
    return "\n".join(L) + "\n"


def example_file(x: dict) -> bytes:
    c = x["c"]
    spec = json.loads((ROOT / x["spec_src"]).read_text())
    issues = [{"part": i["part"], "severity": i["severity"], "what": i["what"], "site": i["site"]}
              for i in c["issues"]]
    obj = {"id": x["eid"], "claim_kind": x["claim"], "spec": spec, "reference_statement": x["ref"],
           "statement": c["statement"], "verdict": c["verdict"], "issues": issues, "notes": c.get("note", "")}
    return (json.dumps(obj, ensure_ascii=False, indent=1) + "\n").encode()


def cell(s: str) -> str:
    return s.replace("|", "\\|")


def index(res: list[dict]) -> bytes:
    L = ["# B1 example pairs: index and provenance (not staged)", "",
         "Written by `../check_examples.py --write`; do not edit. Every reference statement is part 1 of a G1-enc arm",
         "10.ii statement file (the same text in bundles b10p and b10f); every other statement is that text edited by",
         "us as the `how` column says (`../candidates.json`). The specs are the 10.ii copies (`common/specs/`, top-level",
         "`name` and the per-claim assessment fields already removed by the 10.ii builder). This file is NOT staged for",
         "the clean room: it names the families and the sources.", "",
         "`resembles` (PREREG.md section 10): the atom of PREREG.md section 5 that the pair's edit resembles (O, C, D,",
         "D-mono, N, Q-a, Q-b), `(weak)` when it is only the closest, or `none`; with our one-line reason. Judged by the",
         "edit's form against section 5's rule text (`../../probe/plant.py`), not computed; the tags are",
         "`../candidates.json`'s `resembles` fields, committed before B1 is written.", "",
         "## Kept", "",
         "| example | candidate | verdict | resembles | reference (G1-enc file, part 1) | statement: how it differs "
         "| spec (G1-enc file) | repository spec |", "|---|---|---|---|---|---|---|---|"]
    for x in res:
        if not x["flagged"]:
            tag = x["c"].get("resembles") or {}
            L.append(f"| {x['eid']} | {x['c']['id']} | {x['c']['verdict']} | "
                     f"{cell(tag.get('atom', '?'))}: {cell(tag.get('why', ''))} | `{x['src']}` | "
                     f"{cell(x['c']['how'])} | `{x['spec_src']}` | `{x['spec_file']}` |")
    L += ["", "## Removed (flagged by the checker)", "",
          "| candidate | verdict | families | reference (G1-enc file) | statement: how it differs |", "|---|---|---|---|---|"]
    for x in res:
        if x["flagged"]:
            fams = ", ".join(f"{f} ({FAMILIES.get(f, f)})" for f in x["r"]["families"]) or "study material"
            L.append(f"| {x['c']['id']} | {x['c']['verdict']} | {cell(fams)} | `{x['src']}` | {cell(x['c']['how'])} |")
    L += ["", "The four source units (10.ii tags u03, u05, u10, u21) are the verified `monotone_under_cfl` statements of "
          "arm 10.ii (`build_10ii.MONOTONE`). They are not population units of the study (the population holds no "
          "verified monotone statement); every other G1-enc statement in this library is one (`../README.md`).", ""]
    return "\n".join(L).encode()


def planned(res: list[dict]) -> dict[Path, bytes]:
    files = {OUT: report(res).encode(), EXAMPLES / "INDEX.md": index(res)}
    for x in res:
        if not x["flagged"]:
            files[EXAMPLES / f"{x['eid']}.json"] = example_file(x)
    return files


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    res = evaluate()
    files = planned(res)
    bad = [x for x in res if x["problems"] and not x["flagged"]]
    if args.write:
        for p in EXAMPLES.glob("*"):
            if p not in files:
                p.unlink()
        for p, data in files.items():
            p.write_bytes(data)
    elif args.check:
        drift = [p for p, d in files.items() if not p.exists() or p.read_bytes() != d]
        drift += [p for p in EXAMPLES.glob("*") if p not in files]
        for p in drift:
            print(f"out of date: {p.relative_to(ROOT)}")
        if drift:
            return 1
    else:
        sys.stdout.write(report(res))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
