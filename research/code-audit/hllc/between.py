"""No state reaches a path of the estimator that puts the guessed pressure p* between the two pressures and needs speeds that cross.

A proof over the reals for one case left open by `empties`: the gases collide, uL - uR = N > 0, and the pressures differ. It is
for a p* whose formula has a root of its own, as in the estimate with two shocks. Each step is true for all states of the path:

1. The conditions put a number X above one pressure and below the other. With the lower pressure p and the higher one P,
   X = p + y and P = p + y + z, where y and z are positive letters, or one of them is 0. That X has the value of its formula is
   a fact like any other. So a root that depends on X has a short number under it: q^2 = 1 + c y / p on the side of p.
2. uL and N are eliminated (`certificates.without_letter`). This leaves, for instance, X's formula with N >= A + a q put in.
3. y is replaced by p (q^2 - 1) / c with q = 1 + x, x > 0, so that the root q is gone. c is read from the code. If the code has
   no such root, the rule says nothing.
4. Any other root w has w^2 = E / D. A term with a minus sign that has another root in it is left out, which only makes the
   left side larger. From T w - M > 0 and D w^2 <= E, with T, M, D and E positive, follows T^2 E - M^2 D > 0.
5. If no term of that has a plus sign, no state is left.

Nothing is searched for, and there is no list of formulas: a wrong factor in the code gives other polynomials, and the last step
fails or is right for that code. "Not shown" says nothing.
"""
from itertools import product

import certificates
import empties
import proofs
import reals as R

UP, REST = R.G["dL"], R.G["dR"]                    # X less the lower pressure, the higher pressure less X
PLACES = [(UP, UP + REST), (UP, UP), (R.num(0), REST)]    # (X, higher pressure), both less the lower pressure: between, at the higher, at the lower
CASES = 64                                         # of fmin, fmax and fabs
LONGEST = 10**5                                    # products of terms in step 4: a longer pair is not tried


def setting(S, dp, more):
    """Colliding gases: the pressure on one side is the lower one, on the other it is larger by `more`."""
    g, aL, aR, uL = R.num(S["g"]), R.G["aL"], R.G["aR"], R.G["uL"]
    pL, pR = empties.LOW + (more if dp < 0 else 0), empties.LOW + (more if dp > 0 else 0)
    return proofs.finish(S, {"kind": "case", "g": g, "WL": (g * pL / aL**2, uL, R.G["vL"], pL),
                             "WR": (g * pR / aR**2, uL - empties.GAP, R.G["vR"], pR), "aL": aL, "aR": aR,
                             "SL": uL, "SR": uL, "Ss": R.G["Ss"]})


def between(table, s, conds):
    """The nodes that the conditions put above one pressure and below the other."""
    at, seen = empties.Path(table, s), {}
    for op, left, right in conds:
        for a, b, o in ((left, right, op), (right, left, {">": "<", "<": ">", ">=": "<=", "<=": ">="}.get(op))):
            if o not in (">", ">=", "<", "<=") or table.nodes[b][0] != "var":
                continue
            for side in ("WL", "WR"):
                if at.evaluate(b) == s[side][3]:
                    seen.setdefault(a, set()).add((side, o[0]))
    return [x for x, is_ in seen.items() if {("WL", "<"), ("WR", ">")} <= is_ or {("WL", ">"), ("WR", "<")} <= is_]


def empty(S, conds, dp, states="novac"):
    """True if no state with colliding gases and this sign of pR - pL satisfies the conditions."""
    table = S["table"]
    try:
        return any(all(none_at(S, table, conds, x, dp, *place, states) for place in PLACES)
                   for x in between(table, setting(S, dp, REST), conds))
    except (R.Undefined, R.Unproved):
        return False                                    # a formula this rule cannot write down: it says nothing


def none_at(S, table, conds, x, dp, up, more, states):
    at = empties.Path(table, setting(S, dp, more), states)
    try:
        value = at.value(x)
    except R.Split:
        return False                                # the larger of two numbers, say: not tried
    at.facts.append((value - empties.LOW - up, "="))
    at.val[x] = empties.LOW + up
    done, todo = 0, [(at, 0)]
    while todo:
        p, k = todo.pop()
        try:
            for k in range(k, len(conds)):
                now = p.copy([])
                now.take(*conds[k])
                p = now
        except R.Split as split:
            todo += [(n, k) for n in (p.copy([f]) for f in split.facts) if not n.shown([])]
        else:
            if not (contradiction(p.facts, p.ctx["relation"]) or p.dead()):
                return False
            done += 1
        if done + len(todo) > CASES:
            return False
    return True


def contradiction(facts, relation):
    """facts and relation as in `certificates.contradiction`."""
    wide = [(n, c) for n, (B, q) in relation.items() if q == 2 and (c := constant((B - 1) * empties.LOW / UP))]
    if len(wide) != 1:
        return False
    (q, c), = wide
    others = [n for n, (B, k) in relation.items() if n != q]
    known = [(R.polynomial(f), rel) for f, rel in facts if rel in (">", ">=", "=")]
    known += [((R.G[n]**k - B).numer, "=") for n, (B, k) in relation.items() if n != q]
    for name in ("uL", "ss"):
        known = certificates.without_letter(known, name)
    rows = []
    for p, rel in known:
        if p and certificates.letters_positive(p):
            p = widened(p, q, c)
            rows += [(p, rel)] if rel != "=" else [(p, ">="), (-p, ">=")]
    rows = [(p, rel) for p, rel in dict.fromkeys(rows) if p]
    if any(R.one_sign(p) < 0 for p, _ in rows):
        return True
    return any(crossed(rows, w, [n for n in others if n != w]) for w in others if relation[w][1] == 2)


def constant(x):
    """The value of x if it is a positive number, else None."""
    return x if x and not R.letters(x.numer) | R.letters(x.denom) and R.one_sign(R.polynomial(x)) > 0 else None


def widened(p, q, c):
    """p with the root q = 1 + x and y = p (q^2 - 1) / c, times a positive number. The letter of y now stands for x."""
    x, i, j = UP.numer, R.INDEX["dL"], R.INDEX[q]
    y = (empties.LOW / c).numer * (x**2 + 2 * x)    # c is a number, so this is y times a positive number d
    d = (empties.LOW / c).denom
    top = max(m[i] for m in p.monoms())
    parts = {}
    for m, a in p.terms():
        rest = tuple(0 if k in (i, j) else e for k, e in enumerate(m))
        parts.setdefault((m[i], m[j]), {})[rest] = a
    out = p.ring.from_dict({})
    for (m, n), rest in parts.items():
        out += p.ring.from_dict(rest) * y**m * d**(top - m) * (1 + x)**n
    return R.polynomial(R.F(out)) if out else out


def crossed(rows, w, others):
    """Step 4 for the root w, and step 5."""
    i, drop = R.INDEX[w], [R.INDEX[n] for n in others]
    lower, upper = [], []
    for p, _ in rows:
        if any(a > 0 and any(m[k] for k in drop) for m, a in p.terms()):
            continue
        parts = {}
        for m, a in p.terms():
            if not any(m[k] for k in drop):
                parts.setdefault(m[i], {})[(*m[:i], 0, *m[i + 1:])] = a
        made = {e: p.ring.from_dict(x) for e, x in parts.items()}
        signs = {e: R.one_sign(x) for e, x in made.items()}
        if signs == {1: 1, 0: -1}:
            lower.append((made[1], -made[0]))      # T w > M
        elif signs == {2: -1, 0: 1}:
            upper.append((-made[2], made[0]))      # D w^2 <= E
    pairs = [(len(T)**2 * len(E) + len(M)**2 * len(D), k, T, M, D, E) for k, ((T, M), (D, E)) in enumerate(product(lower, upper))]
    return any(R.one_sign(T**2 * E - M**2 * D) < 0 for size, _, T, M, D, E in sorted(pairs, key=lambda x: x[:2]) if size <= LONGEST)
