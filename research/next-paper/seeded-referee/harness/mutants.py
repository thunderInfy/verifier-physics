"""Planted errors for dry run D3: G1-enc's mutation operators, applied to the reference statements of our units.

G1-enc's v2 mutants (`../../g1enc-referee/mutants`, mutate.py) are all deep-embedding statements (kernel and
variational kinds); none is of a pilot kind, so they cannot be fed to this harness as they are. What carries over is
the operator list (mutate.py's docstring), which this file applies to the parsed reference statement of each unit:
the domain is the hypothesis list, the formulas are the real expressions of the body (H, the fluxes).

  a  one domain atom: `≤` <-> `<`, or the atom reversed (a ≤ b -> b ≤ a)                      claim
  b  drop one domain atom                                                                    claim
  c  change one rational literal of the body (n -> n + 1)                                     claim
  d  swap two stencil values everywhere in the body (`w i` <-> `w j`, or two state slots)    claim
  e  change one natural exponent of the body by +-1 (never to 0)                              claim
  f  one `+` <-> `-` in the body                                                              claim
  g  (kernel assignments, Phi components, order p: no counterpart in these statements)       -
  h  a literal bound of the domain moved by 1: narrower (hyp) or wider (claim)                 hyp / claim
  i  one atom added to the domain: `0 < lam` if absent, else `lam < 1`                         hyp

One mutant per (unit, operator, variant) where the operator applies, at a site drawn with a seeded RNG (SEED). The
mutant is printed from the mutated term (fully parenthesised); it can be equal to the reference as a statement
(a swap in a symmetric H, a literal in a term multiplied by 0): no equality filter is applied here, so a MATCH on a
mutant is reported and looked at, not dropped.
"""

from __future__ import annotations

import random
from fractions import Fraction

import leanterm as T
import structure as S

SEED = 20261215
OPERATORS = {"a": "strictness or direction of a domain atom", "b": "drop a domain atom",
             "c": "perturb a rational literal", "d": "swap two stencil values", "e": "change a power",
             "f": "add <-> sub", "h": "move a domain bound by 1", "i": "add a domain atom"}


def rebuild(sp: S.Split, hyps: list, body) -> str:
    t = body
    for h in reversed(hyps):
        t = ("bin", "→", h, t)
    if sp.params:
        t = ("bind", "forall", ((tuple(sp.names), ("id", "ℝ"), "("),), t)
    return T.pr(("not", t) if sp.neg else t)


def sites(t, pred, path=()):
    """Paths to the subterms of t that satisfy pred (pre-order)."""
    out = [path] if pred(t) else []
    if t[0] in ("num", "id"):
        return out
    for i, x in enumerate(t):
        if isinstance(x, tuple) and x and isinstance(x[0], str):
            out += sites(x, pred, path + (i,))
        elif isinstance(x, tuple):
            for j, y in enumerate(x):
                if isinstance(y, tuple) and y and isinstance(y[0], str):
                    out += sites(y, pred, path + (i, j))
    return out


def get(t, path):
    for i in path:
        t = t[i]
    return t


def put(t, path, new):
    if not path:
        return new
    i, rest = path[0], path[1:]
    lst = list(t)
    lst[i] = put(t[i], rest, new)
    return tuple(lst)


def is_lit(t) -> bool:
    return t[0] == "num" and "." not in t[1]


def in_arith(body):
    """Paths of the literal numerals inside real expressions of the body (not Fin indices like `w 2`)."""
    out = []

    def walk(t, path, arith):
        if t[0] == "num":
            if arith:
                out.append(path)
            return
        if t[0] == "id":
            return
        if t[0] == "app" and t[1][0] == "id" and T.head(t) not in T.PREDICATES and t[1][1] not in (
                "Real.sqrt", "max", "min", "abs"):
            return                                    # `w 2`, `q 0`: an index, not a literal of the formula
        if t[0] == "asc" and t[2] != ("id", "ℝ"):
            return                                    # `(2 : ℕ)`: an exponent, operator e
        if t[0] == "bin" and t[1] == "^":
            walk(t[2], path + (2,), True)
            return
        a = arith or T.is_arith(t)
        for i, x in enumerate(t):
            if isinstance(x, tuple) and x and isinstance(x[0], str):
                walk(x, path + (i,), a)
            elif isinstance(x, tuple):
                for j, y in enumerate(x):
                    if isinstance(y, tuple) and y and isinstance(y[0], str):
                        walk(y, path + (i, j), a)
    walk(body, (), False)
    return out


def stencil_indices(body) -> list[str]:
    """The stencil variables the body reads: `w k` indices, or the state slots qm2..qp2 of a flux."""
    found = sorted({T.pr(t[2][0]) for p in sites(body, lambda t: t[0] == "app" and t[1] == ("id", "w")
                                                  and len(t[2]) == 1 and t[2][0][0] == "num")
                    for t in [get(body, p)]})
    return found


def swap_w(body, i: str, j: str):
    def f(t):
        if t[0] == "app" and t[1] == ("id", "w") and len(t[2]) == 1 and t[2][0] in (("num", i), ("num", j)):
            return ("app", t[1], (("num", j if t[2][0][1] == i else i),))
        if t[0] in ("num", "id"):
            return t
        return tuple(f(x) if isinstance(x, tuple) and x and isinstance(x[0], str) else
                     tuple(f(y) for y in x) if isinstance(x, tuple) else x for x in t)
    return f(body)


def literal_bound_sites(hyps):
    """(hyp index, path, side) of a numeral that is a whole side of a domain atom."""
    out = []
    for k, h in enumerate(hyps):
        if h[0] == "bin" and h[1] in ("≤", "<"):
            for side in (2, 3):
                x = h[side]
                if _value(x) is not None:
                    out.append((k, side))
    return out


def _value(t):
    try:
        if T.free(t) - S.CONSTANTS:
            return None
        v = T.ev(t, {})
        return v if isinstance(v, Fraction) else None
    except (T.Undecidable, TypeError):
        return None


def mutants(key: str, text: str) -> list[dict]:
    rng = random.Random(f"{SEED}:{key}")
    sp = S.split(text)
    out = []

    def add(op, variant, hyps, body, diff, cls="claim"):
        new = rebuild(sp, hyps, body)
        out.append({"unit": key, "operator": op, "variant": variant, "class": cls, "diff": diff, "statement": new})

    hyps = sp.hyps
    if hyps:
        k = rng.randrange(len(hyps))
        h = hyps[k]
        if h[0] == "bin" and h[1] in ("≤", "<"):
            flip = "<" if h[1] == "≤" else "≤"
            add("a", "strictness", hyps[:k] + [("bin", flip, h[2], h[3])] + hyps[k + 1:], sp.body,
                f"hyp {k}: {h[1]} -> {flip}")
        k = rng.randrange(len(hyps))
        add("b", "drop", hyps[:k] + hyps[k + 1:], sp.body, f"dropped hyp {k}: {T.pr(hyps[k])}")
        lb = literal_bound_sites(hyps)
        if lb:
            k, side = lb[rng.randrange(len(lb))]
            h = hyps[k]
            v = _value(h[side])
            # side 3 of `≤` is an upper bound: +1 widens; side 2 a lower bound: -1 widens
            for variant, d, cls in (("wider", 1, "claim"), ("narrower", -1, "hyp")):
                nv = v + d if side == 3 else v - d
                nh = put(h, (side,), T.num(nv))
                add("h", variant, hyps[:k] + [nh] + hyps[k + 1:], sp.body, f"hyp {k}: bound {v} -> {nv}", cls)
    zero = ("bin", "<", ("num", "0"), ("id", "lam"))
    if "lam" in sp.names:
        extra = zero if zero not in hyps else ("bin", "<", ("id", "lam"), ("num", "1"))
        add("i", "add", hyps + [extra], sp.body, f"added {T.pr(extra)}", "hyp")
    lits = [p for p in in_arith(sp.body) if is_lit(get(sp.body, p))]
    if lits:
        p = lits[rng.randrange(len(lits))]
        n = get(sp.body, p)
        add("c", "literal", hyps, put(sp.body, p, ("num", str(int(n[1]) + 1))), f"literal {n[1]} -> {int(n[1]) + 1}")
    idx = stencil_indices(sp.body)
    lams = sites(sp.body, lambda t: t[0] == "bind" and t[1] == "fun" and len(T.bound_names(t)) >= 3)
    if len(idx) >= 2:
        i, j = rng.sample(idx, 2)
        add("d", "swap", hyps, swap_w(sp.body, i, j), f"w {i} <-> w {j}")
    elif lams:
        p = lams[0]
        fn = get(sp.body, p)
        used = sorted(n for n in T.bound_names(fn) if n in T.free(fn[3]))
        if len(used) >= 2:
            i, j = rng.sample(used, 2)
            swapped = ("bind", "fun", fn[2], T.subst(fn[3], {i: ("id", j), j: ("id", i)}))
            add("d", "swap", hyps, put(sp.body, p, swapped), f"{i} <-> {j}")
    pows = sites(sp.body, lambda t: t[0] == "bin" and t[1] == "^")
    if pows:
        p = pows[rng.randrange(len(pows))]
        t = get(sp.body, p)
        e = _value(t[3])
        if e is not None:
            ne = e + 1 if e == 1 or rng.random() < 0.5 else e - 1
            nt = ("bin", "^", t[2], ("asc", ("num", str(ne)), ("id", "ℕ")))
            add("e", "power", hyps, put(sp.body, p, nt), f"power {e} -> {ne}")
    pm = [p for p in sites(sp.body, lambda t: t[0] == "bin" and t[1] in ("+", "-"))]
    if pm:
        p = pm[rng.randrange(len(pm))]
        t = get(sp.body, p)
        add("f", "addsub", hyps, put(sp.body, p, ("bin", "-" if t[1] == "+" else "+", t[2], t[3])),
            f"{t[1]} -> {'-' if t[1] == '+' else '+'}")
    return out
