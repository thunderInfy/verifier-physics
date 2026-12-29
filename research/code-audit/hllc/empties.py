"""Proofs over the reals that no state reaches a path of the estimator, for paths the shorter proof (`proofs.view`) leaves open.

The admissible states are split into nine cases: pL <, =, > pR and uL <, =, > uR. In each case the larger number is the smaller
one plus a positive letter, and rho = g p / a^2. Most terms of the conditions then have a known sign, and what is left is a
linear contradiction between monomials (`surfaces.infeasible`). Three kinds of facts are added, each true for all states:

- y = B^e with B > 0 and e > 0 gets a letter of its own, and y > W is the same as B > W^(1/e) for W > 0;
- of two roots of the same order the one of the larger number is larger, and a root is above 1 if its number is;
- a fact times a positive letter.

Everything here is about real numbers: a rounded computation may still take such a path. "Not shown" says nothing.
"""
from fractions import Fraction as Q
from itertools import combinations

import proofs
import reals as R
import surfaces

LONG = 2                                           # terms of a number whose power gets a letter
LOW, MORE, GAP = R.G["rL"], R.G["kk"], R.G["ss"]   # the lower pressure, the pressure difference, the velocity difference


def settings(S):
    """The nine cases, as settings of `proofs`."""
    if "nine" not in S:
        g, out = R.num(S["g"]), []
        for dp in (1, 0, -1):
            for du in (1, 0, -1):
                pL, pR = LOW + (MORE if dp < 0 else 0), LOW + (MORE if dp > 0 else 0)
                aL, aR, uL = R.G["aL"], R.G["aR"], R.G["uL"]
                WL, WR = (g * pL / aL**2, uL, R.G["vL"], pL), (g * pR / aR**2, uL + du * GAP, R.G["vR"], pR)
                out.append(proofs.finish(S, {"kind": "case", "g": g, "WL": WL, "WR": WR, "aL": aL, "aR": aR,
                                             "SL": uL - R.G["dL"], "SR": WR[1] + R.G["dR"], "Ss": R.G["Ss"]}))
        S["nine"] = out
    return S["nine"]


class Path:
    """One case of one path: its facts so far, and the letters given to powers."""

    def __init__(self, table, s, states="novac"):
        self.t, self.s, self.ctx, self.val, self.states = table, s, R.context(), {}, states
        self.facts, self.powers = list(s[states]), {}

    def copy(self, more):
        n = Path(self.t, self.s, self.states)
        n.ctx = {k: dict(x) if isinstance(x, dict) else x for k, x in self.ctx.items()}
        n.val, n.facts, n.powers = dict(self.val), [*self.facts, *more], dict(self.powers)
        return n

    def value(self, node):
        """The value of a node. Powers of sums get letters, the inner ones first."""
        for i in self.inner(node):
            base, e = self.power_of(i)
            x = self.evaluate(base)
            if e > 1 and len(x.numer) + len(x.denom) > LONG and self.shown([(-x, ">=")]):
                y = R.G[R.fresh(self.ctx, "t")]
                self.val[i], self.powers[y] = y, (x, e)
        return self.evaluate(node)

    def inner(self, node):
        seen, out, stack = set(), [], [(node, False)]
        while stack:
            i, ready = stack.pop()
            if ready:
                out.append(i)
                continue
            if i in seen or i in self.val:
                continue
            seen.add(i)
            op, *a = self.t.nodes[i]
            base, e = self.power_of(i)
            if e != 1:
                stack += [(i, True), (base, False)]
            elif op not in ("num", "var"):
                stack += [(j, False) for j in a]
        return out

    def power_of(self, i):
        """(base, exponent) of a node; a whole power is a product of the same number here."""
        op, *a = self.t.nodes[i]
        if op == "pow":
            return a[0], Q(self.t.nodes[a[1]][1])
        if op == "*":
            (x, m), (y, n) = map(self.power_of, a)
            if x == y:
                return x, m + n
        return i, Q(1)

    def evaluate(self, node):
        self.val = R.evaluate(self.ctx, self.t, [node], self.s["env"], (), self.val)
        return self.val[node]

    def take(self, op, left, right):
        """Add the condition, and what it says of the base of a power."""
        x, y = self.value(left), self.value(right)
        self.facts.append(R.compare(op, x - y))
        for a, b, o in ((x, y, op), (y, x, {">": "<", "<": ">", ">=": "<=", "<=": ">="}.get(op, op))):
            if a in self.powers and self.shown([(-b, ">=")]):
                B, e = self.powers[a]
                self.facts.append(R.compare(o, B - R.power(self.ctx, b, 1 / e)))

    def shown(self, extra):
        """The facts and the extra ones contradict each other."""
        return contradiction([*self.facts, *extra])

    def dead(self):
        if self.shown([]):
            return True
        more = self.roots()
        if more and contradiction(self.facts + more):
            return True
        return contradiction(self.facts + more, True)

    def roots(self):
        """The order of the roots, and of each root and 1."""
        out, rel = [], list(self.ctx["relation"].items())
        pairs = [(R.G[n] - 1, B - 1) for n, (B, q) in rel]
        pairs += [(R.G[n] - R.G[m], B - C) for (n, (B, q)), (m, (C, r)) in combinations(rel, 2) if q == r]
        for x, y in pairs:
            for s in (1, -1):
                if self.shown([(-s * y, ">")]):    # s y >= 0
                    out.append((s * x, ">=" if not self.shown([(-s * y, ">=")]) else ">"))
        return out


def contradiction(facts, products=False):
    """One fact alone, two together, all, and at last all with their products by positive letters."""
    ps = list(dict.fromkeys((R.polynomial(x), rel) for x, rel in facts))
    rows = [(R.to_ring(p), rel) for p, rel in ps]
    if not products:
        return (any(surfaces.infeasible(R.RING, [r]) for r in rows)
                or any(surfaces.infeasible(R.RING, list(two)) for two in combinations(rows, 2))
                or len(rows) > 2 and surfaces.infeasible(R.RING, rows))
    names = sorted(n for n in set().union(*(R.letters(p) for p, _ in ps)) if R.SIGNS[n] == "pos")
    short = [(p, rel) for p, rel in ps if len(p) <= 4 and rel != "!="]
    more = [(R.to_ring(p * R.G[n].numer), rel) for p, rel in short for n in names]
    return surfaces.infeasible(R.RING, rows + more)


def no_state(S, e, k, states="novac"):
    """True if the conditions of path k of the reading e of the estimator contradict each other in the real numbers. states:
    "novac" for the states without vacuum, "vac" for those that form it."""
    conds = [tuple(c[:3]) for c in e["pre"] + e["paths"][k]["conds"]]
    return not any(alive(S["table"], s, conds, states=states) for s in settings(S))


def alive(table, s, conds, limit=64, states="novac"):
    """The cases of fmin, fmax and fabs that are not shown empty. Paths that begin with the same conditions share the work."""
    start, known = Path(table, s, states), s["cache"].setdefault(("empties", states), {})
    states = known.setdefault((), [] if start.shown([]) else [start])
    for k, cond in enumerate(conds):
        key = tuple(conds[:k + 1])
        if key not in known:
            known[key] = after(states, cond, limit)
        states = known[key]
        if not states:
            break
    return states


def after(states, cond, limit):
    out, todo = [], list(states)
    while todo:
        at = todo.pop()
        now = at.copy([])
        try:
            now.take(*cond)
        except R.Split as split:
            todo += [n for n in (at.copy([x]) for x in split.facts) if not n.shown([])]
        else:
            if not now.dead():
                out.append(now)
        if len(todo) + len(out) > limit:
            raise R.Unproved(f"more than {limit} cases of fmin, fmax and fabs")
    return out
