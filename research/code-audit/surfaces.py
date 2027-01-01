"""Exact reasoning about the conditions of paths: can they hold together, and do two formulas agree where paths meet.

A fact is (polynomial, relation), relation one of > >= = !=, meaning "polynomial relation 0". Polynomials are the
normal forms of algebra.Ring. `infeasible` treats every monomial as an unknown of its own and looks for a contradiction
by Fourier-Motzkin elimination over the rationals. A contradiction found is a proof; none found means nothing.
"""
from __future__ import annotations

from fractions import Fraction
from itertools import product
from math import gcd, lcm

from algebra import Ring, Unsupported

NOT = {"<": ">=", "<=": ">", ">": "<=", ">=": "<", "==": "!=", "!=": "=="}
CLOSED = {"<": "<=", ">": ">=", "<=": "<=", ">=": ">=", "==": "==", "!=": None}
ONE = {(): Fraction(1)}


def value(ring: Ring, table, node):
    return ring.of(table, [node])[0]


def nonzero(ring, p) -> bool:
    return ring.positive(p) or ring.positive(ring.scale(p, -1))


def defined(ring, table, nodes) -> bool:
    """Every denominator is nonzero, every radicand not negative and every base of a power positive, from the signs of
    the inputs alone."""
    for i in table.reach(nodes):
        op, *a = table.nodes[i]
        if op == "/" and not nonzero(ring, value(ring, table, a[1])[0]):
            return False
        if op == "sqrt" and not ring.nonneg(ring.plain(value(ring, table, a[0]))):
            return False
        if op == "pow" and not ring.positive(ring.plain(value(ring, table, a[0]))):
            return False
    return True


def _cleared(ring, table, c, p):
    """p times a monomial M that removes every negative power, or None if an operand has a root or a kink.

    M has the least powers that do this, but an odd power of an atom of unknown sign is raised by one. So every factor of
    M is an atom that is not negative or an even power: M >= 0 for all inputs, whatever the divisors looked like before
    they were cancelled. Hence p >= 0 gives p M >= 0 and p = 0 gives p M = 0 wherever c can be evaluated. p M has no
    divisor and only variables as atoms, so it is continuous, and both statements also hold at every limit."""
    if any(table.nodes[i][0] in ("sqrt", "pow", "fmin", "fmax", "fabs") for i in table.reach([c.left, c.right])):
        return None
    low: dict = {}
    for m in p:
        for a, e in m:
            low[a] = min(low.get(a, 0), e)
    M = tuple(sorted((a, -e + (e % 2 if ring.sign[a] == "real" else 0)) for a, e in low.items() if e))
    return ring.mul(p, {M: Fraction(1)}) if ring._msign(M, 1) else None


def fact(ring, table, comparison, taken: bool, closed=False):
    """The outcome of a comparison as a fact, or None if it gives none. closed: a fact that also holds at every limit
    of states with this outcome."""
    c = comparison
    op = c.op if taken else NOT[c.op]
    try:
        num, den = ring.fadd(value(ring, table, c.left), value(ring, table, c.right), -1)
        if closed:
            op = CLOSED[op]
            if op is not None and not defined(ring, table, [c.left, c.right]):
                num = _cleared(ring, table, c, num) if den == ONE else None
            if op is None or num is None:
                return None
    except Unsupported:
        return None
    if op in ("==", "!="):
        return num, "=" if op == "==" else "!="
    if not nonzero(ring, den):
        return None
    if ring.positive(den) != (op[0] == ">"):
        num = ring.scale(num, -1)
    return num, ">=" if op.endswith("=") else ">"


# contradictions --------------------------------------------------------------------------------------------------
def _parts(p, t):
    out: dict = {}
    for m, c in p.items():
        out.setdefault(dict(m).get(t, 0), {})[tuple(x for x in m if x[0] != t)] = c
    return out


def _solve(ring, eq, t):
    """The value of atom t from eq = A t + B = 0, if A is one monomial that is never zero. Otherwise None."""
    part = _parts(eq, t)
    if not set(part) <= {0, 1} or len(part.get(1, {})) != 1 or not nonzero(ring, part[1]):
        return None
    return ring.mul(ring.scale(part.get(0, {}), -1), ring.power(part[1], -1))


def _put(ring, p, t, v):
    """p with the atom t replaced by its value v, also in the bases of powers."""
    out: dict = {}
    for a in {a for m in p for a, _ in m if ring.atoms[a][0] == "pow"}:
        _, base, e = ring.atoms[a]
        base = dict(base)
        if any(b == t for m in base for b, _ in m):
            p = _put(ring, p, a, ring.pow((_put(ring, base, t, v), ONE), e)[0])
    for e, rest in _parts(p, t).items():
        out = ring.add(out, ring.mul(rest, ring.power(v, e)) if e else rest)
    return out


def _atoms(ring, polys):
    """Atoms of the polynomials, and those inside their minima."""
    seen, todo = set(), [a for p in polys for m in p for a, _ in m]
    while todo:
        a = todo.pop()
        if a not in seen:
            seen.add(a)
            if ring.atoms[a][0] == "min":
                todo += [b for side in ring.atoms[a][1:] for m, _ in side for b, _ in m]
    return sorted(seen)


def _linear(ring, rows) -> bool:
    """True if the rows (polynomial, strict) contradict each other as linear statements about monomials.

    A row may be multiplied by any positive number. We keep each one as {number of the monomial: integer} with no common
    factor: two rows are multiples of each other exactly if these are equal, and integers are much faster than fractions.
    The monomials are numbered in their order, so the choice of the next one to eliminate does not depend on this. The constant
    term has the number -1."""
    monos = sorted({m for p, _ in rows for m in p if m})
    at = {(): -1, **{m: k for k, m in enumerate(monos)}}
    todo = []
    for p, strict in rows:
        d = lcm(*(c.denominator for c in p.values()))
        todo.append(({at[m]: c.numerator * (d // c.denominator) for m, c in p.items()}, strict))
    todo += [({at[m]: 1}, ring._msign(m, 1) == 2) for m in monos if ring._msign(m, 1)]
    while True:
        best: dict = {}
        for p, strict in todo:
            if not p or (len(p) == 1 and -1 in p):
                if p.get(-1, 0) < 0 or (strict and not p):
                    return True
                continue
            d = gcd(*p.values())
            key = frozenset(p.items() if d == 1 else [(m, c // d) for m, c in p.items()])
            best[key] = best.get(key, False) or strict
        if not best or len(best) > 400:
            return False
        todo = [(dict(k), s) for k, s in best.items()]
        count: dict = {}
        for p, _ in todo:
            for m, c in p.items():
                if m >= 0:
                    count.setdefault(m, [0, 0])[c > 0] += 1
        m = min(count, key=lambda m: (count[m][0] * count[m][1], m))
        up, down = [r for r in todo if r[0].get(m, 0) > 0], [r for r in todo if r[0].get(m, 0) < 0]
        todo = [r for r in todo if m not in r[0]]
        for p, s in up:
            for q, u in down:
                j, k = -q[m], p[m]
                new = {n: c * j for n, c in p.items()}
                for n, c in q.items():
                    if total := new.get(n, 0) + c * k:
                        new[n] = total
                    else:
                        new.pop(n, None)
                todo.append((new, s or u))


def _square_zero(ring, p):
    """An equality that follows from p >= 0, if -p = A t^2 + B t + C with A > 0 and 4AC - B^2 >= 0: 2 A t + B = 0."""
    q = ring.scale(p, -1)
    for t in sorted({a for m in q for a, _ in m} - set(ring.rad)):
        part = _parts(q, t)
        if set(part) <= {0, 1, 2} and 2 in part and ring.positive(part[2], 0):
            B = part.get(1, {})
            disc = ring.add(ring.scale(ring.mul(part[2], part.get(0, {})), 4), ring.mul(B, B), -1)
            if ring.nonneg(disc):
                return ring.add(ring.mul(ring.scale(part[2], 2), {((t, 1),): Fraction(1)}), B)
    return None


def _case(ring, facts) -> bool:
    for _ in range(4):
        facts = _use_equalities(ring, [(p, rel) for p, rel in facts if p or rel == ">"])
        more = [(q, "=") for p, rel in facts if (q := _square_zero(ring, p)) and (q, "=") not in facts]
        if not more:
            break
        facts = facts + more
    rows = [(p, rel == ">") for p, rel in facts]
    rows += [(ring.scale(p, -1), False) for p, rel in facts if rel == "="]
    return _linear(ring, rows)


def _use_equalities(ring, facts) -> list:
    """Replace atoms by their values, as long as an equality gives one."""
    k = 0
    while k < len(facts):
        eq, rel = facts[k]
        if rel == "=":
            for t in sorted({a for m in eq for a, _ in m}):
                try:
                    v = _solve(ring, eq, t)
                    if v is None:
                        continue
                    facts = [(_put(ring, p, t, v), r) for i, (p, r) in enumerate(facts) if i != k]
                except Unsupported:
                    continue
                k = -1
                break
        k += 1
    return facts


def infeasible(ring, facts) -> bool:
    """True only if no real inputs with the given signs satisfy all facts."""
    choices = []
    for p, rel in facts:
        choices.append([[(p, ">")], [(ring.scale(p, -1), ">")]] if rel == "!=" else [[(p, rel)]])
    for a in _atoms(ring, [p for p, _ in facts]):
        t = {((a, 1),): Fraction(1)}
        if ring.sign[a] != "real":
            choices.append([[(t, ">" if ring.sign[a] == "pos" else ">=")]])
        if ring.atoms[a][0] == "min":  # t is one of the two, and that one is not the larger
            x, y = map(dict, ring.atoms[a][1:])
            choices.append([[(ring.add(t, u, -1), "="), (ring.add(w, u, -1), ">=")] for u, w in ((x, y), (y, x))])
    cases = 1
    for c in choices:
        cases *= len(c)
    return cases <= 64 and all(_case(ring, [f for part in case for f in part]) for case in product(*choices))


def contradiction(ring, named) -> list | None:
    """named: (name, fact or None). Names of a smallest set, by leaving out one after another, that cannot hold."""
    keep = [(n, f) for n, f in named if f is not None]
    if not infeasible(ring, [f for _, f in keep]):
        return None
    for x in list(keep):
        rest = [y for y in keep if y is not x]
        if infeasible(ring, [f for _, f in rest]):
            keep = rest
    return [n for n, _ in keep]


# formulas on a surface -------------------------------------------------------------------------------------------
def zero_sets(table, left, right) -> list:
    """left = right as a list of simpler equations, one of which holds: a product is 0 if a factor is."""
    zero = ("num", Fraction(0))
    if table.nodes[left] == zero:
        left, right = right, left
    if table.nodes[right] == zero:
        op, *a = table.nodes[left]
        if op == "*":
            return zero_sets(table, a[0], right) + zero_sets(table, a[1], right)
        if op in ("/", "neg"):
            return zero_sets(table, a[0], right)
    return [(left, right)]


def surface(ring, table, left, right) -> list:
    """The states where left and right are defined and equal, as a union: one list of (name, fact) per simpler equation."""
    inside = []
    for i in table.reach([left, right]):
        op, *a = table.nodes[i]
        if op == "/":
            inside.append(("a divisor is not 0", (value(ring, table, a[1])[0], "!=")))
        elif op == "sqrt":
            inside.append(("a radicand is not negative", (ring.plain(value(ring, table, a[0])), ">=")))
        elif op == "pow":
            inside.append(("a base is positive", (ring.plain(value(ring, table, a[0])), ">")))
    return [[("the two sides are equal", (ring.fadd(value(ring, table, x), value(ring, table, y), -1)[0], "="))] + inside
            for x, y in zero_sets(table, left, right)]


def vanishes(ring, d, facts, depth=3) -> bool:
    """True only if the polynomial d is 0 wherever the facts hold."""
    if not d or (infeasible(ring, facts + [(d, ">")]) and infeasible(ring, facts + [(ring.scale(d, -1), ">")])):
        return True
    if not depth:
        return False
    guess = [p for p, rel in facts if rel == ">="]
    for a in _atoms(ring, [d] + [p for p, _ in facts]):
        if ring.atoms[a][0] == "min":
            guess += [dict(ring.atoms[a][1]), dict(ring.atoms[a][2])]
    found = [(p, "=") for p in guess if p and (p, "=") not in facts and infeasible(ring, facts + [(p, ">")])
             and infeasible(ring, facts + [(ring.scale(p, -1), ">")])]
    facts = facts + found
    for eq in [p for p, rel in facts if rel == "="]:
        for t in sorted({a for m in eq for a, _ in m}):
            try:
                v = _solve(ring, eq, t)
                if v is not None and vanishes(ring, _put(ring, d, t, v),
                                              [(_put(ring, p, t, v), r) for p, r in facts if p is not eq], depth - 1):
                    return True
            except Unsupported:
                continue
    return False


def agree(ring, table, parts, facts, outs) -> str:
    """'' if every pair of outputs is shown defined and equal where one of parts and all facts hold, else the reason."""
    reach = table.reach([n for pair in outs for n in pair])
    needs = [table.nodes[i] for i in reach if table.nodes[i][0] in ("/", "sqrt", "pow")]
    try:
        for part in parts:
            here = facts + [f for _, f in part]
            for op, *args in needs:
                num, den = value(ring, table, args[0] if op == "pow" else args[-1])
                if op == "/":
                    if not nonzero(ring, num) and not infeasible(ring, here + [(num, "=")]):
                        return f"the denominator {ring.show(num)} is not shown to be nonzero there"
                elif op == "pow":
                    if den != ONE or not (ring.positive(num) or infeasible(ring, here + [(ring.scale(num, -1), ">=")])):
                        return f"the base {ring.show(num)} is not shown to be positive there"
                elif den != ONE or not (ring.nonneg(num) or infeasible(ring, here + [(ring.scale(num, -1), ">")])):
                    return f"the radicand {ring.show(num)} is not shown to be non-negative there"
            for a, b in outs:
                d = {} if a == b else ring.fadd(value(ring, table, a), value(ring, table, b), -1)[0]
                if not vanishes(ring, d, here):
                    return "the difference of the outputs was not reduced to 0"
    except Unsupported as e:
        return f"outside the algebra: {e}"
    return ""
