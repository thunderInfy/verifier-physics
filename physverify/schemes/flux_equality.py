"""The flux_equality form of a stated identity: an expression of the spec (by default the scheme's numerical flux
F(uL, uR)) equals a target on the stated domain, branch by branch (scalar 1D laws).

The block (claims.stated_identity with "form": "flux_equality"):
  lhs       optional expression in uL, uR (lam, the params, the block's lets); default scheme.numerical_flux.
  target    an expression, or "godunov": the exact Riemann (Godunov) flux of pde.flux, generated as branches
            (`godunov_branches`; only for a quadratic flux a*u^2 + b*u + c with rational a != 0, whose sonic point
            -b/(2a) is exact and whose f'' = 2a has a fixed sign; any other flux is refused: UNKNOWN).
  branches  instead of target: [{"when": [conditions], "target": expression}], a piecewise target.
  domain    as for the other forms: conditions "p > q" / "p >= q".
  let       as for the other forms; also put into lhs, the targets and the when conditions.

Decision, in exact rationals:
 1. Each branch on the domain. The conditions (domain and when) become a disjunction of conjunctions of affine
    inequalities (identity._cases), and every |x| = sqrt(x^(2k)) of LHS - target is split into the closed cells
    x >= 0, x <= 0 (an x that is not affine is split through affine factors found by exact division, `_sign`); a
    cell whose conditions have no point over Q (identity._fm) is dropped, so the cells kept cover the branch. On
    each kept piece, a polyhedron, LHS - target = N/Dn. Its affine hull is found exactly (implicit equalities by
    Fourier-Motzkin, `_hull`). If a written denominator vanishes on the whole hull, the expressions have a value
    nowhere on the piece and it is passed over; if N vanishes on the hull, the identity holds on the piece
    wherever the denominators are non-zero. Otherwise a grid with deg + 1 values per free coordinate, in a box
    inside the relative interior, has a point where N, Dn and every written denominator are non-zero (a non-zero
    polynomial does not vanish on such a grid: the combinatorial Nullstellensatz); replay.compare evaluates LHS
    and the target as written there, inside the domain and the branch, before REFUTED.
 2. Cover: the domain minus the union of the whens, split the same way, must hold no state where LHS has a value.
    Such a state, replayed (in the domain, LHS defined, every branch failing one of its conditions), is a gap:
    MALFORMED, since the claim says nothing there; never REFUTED.
 3. VERIFIED when every branch holds on every piece and there is no gap, through identity._verified (the stated
    domain has a point). A branch that meets the domain in no state is listed as empty, with its conflicting
    conditions.
A condition that is not affine, an |x| with no affine factorisation, or a passed cap gives UNKNOWN.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product

from .. import limits
from ..defined import as_written, denominator_nodes
from ..expr import E, lit, substitute, to_str, var, variables
from . import checks, identity as I, poly as P, replay
from .checks import REFUTED, UNKNOWN, result

GODUNOV = "godunov"
PIECE_CAP = 4096        # conjunctions of affine conditions in one split (sign cases, cover choices)
GRID_CAP = 20000        # points of one grid
REFUSE = ('target "godunov" is generated only for a quadratic flux a*u^2 + b*u + c with rational a != 0 (the sonic '
          "point -b/(2a) exact, f'' = 2a of fixed sign); pde.flux = {f} is not one")
CELLS = "|x| = sqrt(x^2) is split into the cases x >= 0 and x <= 0"
COVER = "the branches cover the stated domain (decided exactly: no state of the domain outside every branch)"


class _Split(Exception):
    """A cell needs the sign of the affine form x."""

    def __init__(self, x):
        self.x = x


# ---------------------------------------------------------------- the Godunov flux as branches (data)

def _quadratic(f: E) -> tuple[Fraction, Fraction] | None:
    """(a, b) with f = a*u^2 + b*u + c, a != 0, all rational; None for any other flux, and for one written with a
    denominator in u (u^3/u normalises to u^2 but has no value at u = 0, perhaps the sonic point)."""
    if denominator_nodes(f) or "sqrt" in to_str(f):
        return None
    co = {}
    for m, c in P.from_expr(f).items():
        if m == ():
            co[0] = c
        elif len(m) == 1 and m[0][0] == ("v", "u") and m[0][1] in (1, 2):
            co[m[0][1]] = c
        else:
            return None
    return (co[2], co.get(1, Fraction(0))) if co.get(2) else None


def godunov_branches(f: E) -> list[tuple[list[str], E]]:
    """The exact Riemann flux F(uL, uR) of u_t + f(u)_x = 0 as (conditions, target) rows, for a quadratic f with
    sonic point s = -b/(2a) (f'(s) = 0). Convex (a > 0): uL <= uR gives min of f over [uL, uR]: f(uL) if uL >= s,
    f(uR) if uR <= s, f(s) if uL < s < uR; uL > uR gives max(f(uL), f(uR)), f(uL) iff (uL + uR)/2 >= s, since
    f(uL) - f(uR) = (uL - uR)(a(uL + uR) + b). Concave (a < 0): the mirror image (min of the two values for
    uL <= uR, the sonic value for uR < s < uL). Refuses (P.Undecided) any other flux: no sonic point is guessed."""
    q = _quadratic(f)
    if q is None:
        raise P.Undecided(REFUSE.format(f=to_str(f)))
    a, b = q
    s = -b / (2 * a)
    fL, fR = substitute(f, {"u": var("uL")}), substitute(f, {"u": var("uR")})
    fs = lit(P.evaluate(P.from_expr(f), {"u": s}))
    S, S2 = str(s), str(2 * s)
    if a > 0:
        return [(["uR >= uL", f"uL >= {S}"], fL), (["uR >= uL", f"{S} >= uR"], fR), ([f"{S} > uL", f"uR > {S}"], fs),
                (["uL > uR", f"uL + uR >= {S2}"], fL), (["uL > uR", f"{S2} > uL + uR"], fR)]
    return [(["uR >= uL", f"{S2} >= uL + uR"], fL), (["uR >= uL", f"uL + uR > {S2}"], fR),
            (["uL > uR", f"{S} >= uL"], fL), (["uL > uR", f"uR >= {S}"], fR), ([f"uL > {S}", f"{S} > uR"], fs)]


# ---------------------------------------------------------------- the block

RESERVED = ("u", "uL", "uR", "lam", "nu")     # a let may not rename a variable (nor the generated branches')


def _text(spec: dict, s) -> E:
    """The expression s with the spec's params and the block's lets put in (as identity._stated). A let named
    like a variable or a param is refused: it would rewrite the generated Godunov conditions and not their
    targets (review, 2026-12-16)."""
    if not isinstance(s, str):
        raise P.Undecided(f"{s!r} is not an expression")
    e = checks._expr(spec, s)
    names = list(I._block(spec).get("let", {}))
    bad = [n for n in names if n in RESERVED or n in spec.get("params", {})]
    if bad:
        raise P.Undecided(f"let {bad}: a let may not be named like a variable or a param")
    lets = [(n, checks._expr(spec, d)) for n, d in I._block(spec).get("let", {}).items()]
    for n, d in reversed(lets):
        e = substitute(e, {n: d})
    return I._defined(e)


def _sides_of(spec: dict, s) -> tuple[str, E, E, bool]:
    """(the condition as written, p, q, strict) for "p > q" (strict) or "p >= q"."""
    if not isinstance(s, str):
        raise P.Undecided(f"condition {s!r} is not a string")
    op = ">=" if ">=" in s else ">"
    parts = s.split(op)
    if len(parts) != 2:
        raise P.Undecided(f"condition {s!r} is not 'p > q' or 'p >= q'")
    return s.strip(), _text(spec, parts[0]), _text(spec, parts[1]), op == ">"


def _condition(spec: dict, s) -> tuple[str, E, bool]:
    text, p, q, strict = _sides_of(spec, s)
    return text, I._sub(p, q), strict


def _as_written(spec: dict, texts: list) -> list:
    """The conditions for replay.py: (text, q, "<" or "<=", p) for each "p > q" / "p >= q", lets put in."""
    out = []
    for s in texts:
        text, p, q, strict = _sides_of(spec, s)
        out.append((text, q, "<" if strict else "<=", p))
    return out


def _lhs(spec: dict) -> tuple[E, str]:
    block = I._block(spec)
    if "lhs" in block:
        return _text(spec, block["lhs"]), f"LHS = {block['lhs']}"
    F = checks.numerical_flux(spec)
    if F is None:
        raise P.Undecided("no lhs stated and no numerical flux declared (scheme.numerical_flux)")
    return I._defined(F), "the numerical flux F(uL, uR)"


def _branches(spec: dict) -> tuple[list[tuple[list[str], E]], str]:
    """[(the when conditions as written, target)] and how the target was given."""
    block = I._block(spec)
    if ("target" in block) == ("branches" in block):
        raise P.Undecided("flux_equality needs exactly one of target and branches")
    if block.get("target") == GODUNOV:
        return godunov_branches(I._defined(checks.pde_flux(spec))), "the Godunov flux of pde.flux (generated branches)"
    if "target" in block:
        return [([], _text(spec, block["target"]))], f"the target {block['target']}"
    rows = []
    for b in block["branches"] if isinstance(block["branches"], list) else [None]:
        if not isinstance(b, dict) or set(b) != {"when", "target"} or not isinstance(b["when"], list):
            raise P.Undecided(f"branch {b!r}: expected {{'when': [conditions], 'target': expression}}")
        rows.append((list(b["when"]), _text(spec, b["target"])))
    if not rows:
        raise P.Undecided("branches is empty")
    return rows, "the stated branches"


# ---------------------------------------------------------------- affine pieces

def _vars(conds) -> list[str]:
    return sorted({k for lin, _ in conds for k in lin if k != ()})


def _poly(lin: dict) -> P.Poly:
    out = P.const(lin.get((), 0))
    for k, c in lin.items():
        if k != ():
            out = P.add(out, P.scale(P.var(k), c))
    return out


def _split(conds: list[tuple[str, E, bool]]) -> list[list[tuple[dict, bool]]]:
    """The conjunction of the conditions as a disjunction of conjunctions of affine inequalities (lin, strict)."""
    out = [[]]
    for text, e, strict in conds:
        cases = I._cases("cond", (*I.rational(e), strict))
        if cases is None:
            raise P.Undecided(f"condition {text}: not affine in the variables")
        out = [o + c for o in out for c in cases]
        if len(out) > PIECE_CAP:
            raise I._Cap(f"more than {PIECE_CAP} conjunctions of affine conditions")
    return out


def _negation(when: list[tuple[str, E, bool]]) -> list[tuple[dict, bool]]:
    """NOT(the conjunction of the when conditions) as a list of affine inequalities, one of which holds."""
    out = []
    for text, e, strict in when:
        cases = I._cases("cond", (*I.rational(e), strict))
        if cases is None or len(cases) != 1 or len(cases[0]) != 1:
            raise P.Undecided(f"when condition {text}: not affine with a constant denominator")
        lin, st = cases[0][0]
        out.append((I._neg(lin), not st))
    return out


# ---------------------------------------------------------------- |x| on a sign cell

def _primitive(x: P.Poly) -> P.Poly:
    """x divided by a positive constant (the first coefficient made +-1): 2x and x share one sign."""
    return P.scale(x, 1 / abs(min(x.items(), key=lambda mc: P._key(mc[0]))[1]))


def _known(y: P.Poly, assign: dict) -> int | None:
    for key, s in ((checks._key(y), 1), (checks._key(P.scale(y, -1)), -1)):
        if key in assign:
            return s * assign[key][1]
    return None


def _quotient(x: P.Poly, L: P.Poly, lin: dict) -> P.Poly | None:
    """x / L if the affine L divides x (checked: L * q = x), else None: synthetic division by y - root in the
    first variable y of L."""
    y = min(k for k in lin if k != ())
    c = lin[y]
    root = P.scale(P.add(L, P.scale(P.var(y), c), -1), -1 / c)          # L = c*(y - root)
    by: dict = {}
    for m, coef in x.items():
        d = dict(m)
        k = d.pop(("v", y), 0)
        by.setdefault(k, {})[P._mono(d)] = coef
    b, q = {}, {}
    for k in range(max(by), 0, -1):
        b = P.add(by.get(k, {}), P.mul(root, b))                         # coefficient of y^(k-1) in the quotient
        q = P.add(q, P.mul(b, P.power(P.var(y), k - 1)))
    q = P.scale(q, 1 / c)
    return q if P.add(P.mul(L, q), x, -1) == {} else None


def _factor(x: P.Poly, extra: list) -> tuple[P.Poly, P.Poly] | None:
    """(L, x / L) for an affine L among the cell's forms, the variables and their sums and differences, or None."""
    vs = [P.var(v) for v in sorted(P.variables(x))]
    pairs = [P.add(a, b, s) for i, a in enumerate(vs) for b in vs[i + 1:] for s in (1, -1)]
    for L in [*extra, *vs, *pairs]:
        lin = I._linear(L)
        if lin is None or not set(lin) - {()}:
            continue
        q = _quotient(x, L, lin)
        if q is not None:
            return L, q
    return None


def _sign(x: P.Poly, assign: dict, extra: list) -> int:
    """+1 if x >= 0 on the cell, -1 if x <= 0: from the signs the cell gives its affine forms (`assign`), through
    exact affine factors when x is not affine. _Split(y) asks for the sign of an affine y first; P.Undecided when
    no affine factorisation is found."""
    if set(x) <= {()}:
        return -1 if x.get((), 0) < 0 else 1
    if I._linear(x) is not None:
        y = _primitive(x)
        s = _known(y, assign)
        if s is None:
            raise _Split(y)
        return s
    got = _factor(x, [a for a, _ in assign.values()] + extra)
    if got is None:
        raise P.Undecided(f"|{P.show(x)}|: the argument is not affine and no affine factor was found")
    return _sign(got[0], assign, extra) * _sign(got[1], assign, extra)


def _hook(assign: dict, extra: list):
    """identity.rational's sqrt hook: sqrt(x^(2k)) = |x^k| = sign(n^k d^k) * n^k / d^k for x = n/d on the cell."""
    def h(node):
        if not variables(node):
            return P.from_expr(node), P.const(1)
        a = node.args[0]
        if a.kind != "powi" or a.q % 2 or a.q < 0:
            raise P.Undecided("square root of something other than an even power")
        n, d = I.rational(a.args[0], h)
        n, d = P.power(n, a.q // 2), P.power(d, a.q // 2)
        return P.scale(n, _sign(P.mul(n, d), assign, extra)), d
    return h


def _cells(exprs: list[E], base: list) -> list[tuple[list, list]]:
    """[(conditions, [(N, Dn) for each expression])] for the closed sign cells of every |x| in exprs inside the
    conjunction `base`, those with a point over Q; together they cover base, except the cells on which a
    denominator normalises to 0 (identity.ZeroDenominator): the expressions have a value nowhere on those."""
    extra = [_poly(lin) for lin, _ in base]
    todo, out = [{}], []
    while todo:
        assign = todo.pop()
        conds = base + [(I._linear(P.scale(x, s)), False) for x, s in assign.values()]
        if I._fm(conds, _vars(conds)) is None:
            continue
        try:
            h = _hook(assign, extra)
            vals = [I.rational(e, h) for e in exprs]
        except _Split as sp:
            todo += [{**assign, checks._key(sp.x): (sp.x, s)} for s in (1, -1)]
            if len(todo) + len(out) > limits.MAX_SIGN_CELLS:
                raise P.Undecided(f"more than {limits.MAX_SIGN_CELLS} sign cells (limits.MAX_SIGN_CELLS)")
            continue
        except I.ZeroDenominator:
            continue
        out.append((conds, vals))
    return out


# ---------------------------------------------------------------- one piece: its affine hull and a grid

def _subst_lin(lin: dict, piv: dict) -> dict:
    out: dict = {}
    for k, c in lin.items():
        for k2, c2 in (piv[k].items() if k in piv else ((k, Fraction(1)),)):
            out[k2] = out.get(k2, 0) + c * c2
    return {k: v for k, v in out.items() if v}


def _value(lin: dict, pt: dict) -> Fraction:
    return lin.get((), Fraction(0)) + sum(c * pt[k] for k, c in lin.items() if k != ())


def _hull(conds) -> tuple[dict, dict, list] | None:
    """(p0, piv, inner) for the polyhedron {lin > 0 / >= 0}: p0 a point of its relative interior, piv its implicit
    equalities solved (variable -> affine form in the others), inner the inequalities strict on the relative
    interior; None if it is empty. An inequality lin >= 0 is an implicit equality iff lin > 0 has no point with
    the others (Fourier-Motzkin, exact)."""
    names = _vars(conds)
    if I._fm(conds, names) is None:
        return None
    eqs = [lin for lin, strict in conds if not strict and I._fm(conds + [(lin, True)], names) is None]
    inner = [lin for lin, _ in conds if lin not in eqs]
    p0 = I._fm([(lin, True) for lin in inner] + [(e, False) for e in eqs] + [(I._neg(e), False) for e in eqs], names)
    if p0 is None:
        raise I._Cap("no point of the relative interior found")
    piv: dict = {}
    for e in eqs:
        r = _subst_lin(e, piv)
        vs = [k for k in r if k != ()]
        if not vs:
            continue
        y = min(vs)
        expr = {k: -v / r[y] for k, v in r.items() if k != y}
        piv = {k: _subst_lin(v, {y: expr}) for k, v in piv.items()}
        piv[y] = expr
    return p0, piv, inner


def _on_hull(hull, p: P.Poly) -> P.Poly:
    return P.subst(p, {y: _poly(e) for y, e in hull[1].items()})


def _degree(p: P.Poly, v: str) -> int:
    return max((dict(m).get(("v", v), 0) for m in p), default=0)


def _grid_point(hull, polys: list) -> dict | None:
    """A point of the relative interior where every poly is non-zero, or None if one of them vanishes on the
    affine hull. The grid has deg + 1 values per free coordinate (deg: of the product, in that coordinate) in a
    box inside the relative interior, so it holds such a point whenever none vanishes on the hull."""
    p0, piv, inner = hull
    red = [_on_hull(hull, p) for p in polys]
    if any(not r for r in red):
        return None
    free = sorted((set(p0) | set().union(*(P.variables(r) for r in red))) - set(piv))
    radius = Fraction(1)
    for lin in inner:
        slack, l2 = _value(lin, {**{v: Fraction(0) for v in free}, **p0}), _subst_lin(lin, piv)
        total = sum(abs(c) for k, c in l2.items() if k != ())
        if slack <= 0:
            raise I._Cap("the point of the relative interior is not interior")
        if total:
            radius = min(radius, slack / (2 * total))
    axes = []
    for v in free:
        deg = sum(_degree(r, v) for r in red)
        axes.append([p0.get(v, Fraction(0)) + radius * t / (deg + 1) for t in range(deg + 1)])
    count = 1
    for ax in axes:
        count *= len(ax)
    if count > GRID_CAP:
        raise I._Cap(f"a grid of {count} points, more than {GRID_CAP}")
    for vals in product(*axes):
        pt = dict(zip(free, vals))
        pt.update({y: _value(e, pt) for y, e in piv.items()})
        if all(P.evaluate(p, pt) for p in polys):
            return pt
    raise I._Cap("no grid point off the zeros (cannot happen when none vanishes on the hull)")


# ---------------------------------------------------------------- decisions

def _written(exprs: list[E]) -> list[E]:
    """Every denominator the expressions write (identity.WRITTEN), each once: LHS, all targets, the domain and the
    when conditions. A witness has all of them non-zero, so it is a state of the claim whichever branch holds there,
    and a piece where one of them vanishes everywhere has no such state."""
    out: dict = {}
    for e in exprs:
        for d in denominator_nodes(e):
            out.setdefault(as_written(d), d)
    return list(out.values())


def _decide_branch(lhs: E, target: E, conds: list, lam: list, written: list[E]) -> tuple | None:
    """None if LHS = target wherever every written denominator is non-zero on the branch (conds: domain and when,
    as (text, p - q, strict)); else (point, LHS - target there by the normal form)."""
    exprs = [I._sub(lhs, target), *written]
    for base in _split(conds):
        for cell, vals in _cells(exprs, base + lam):
            (N, Dn), dens = vals[0], [p for nd in vals[1:] for p in nd]
            if not N:
                continue
            hull = _hull(cell)
            if hull is None or _grid_point(hull, [Dn, *dens]) is None or not _on_hull(hull, N):
                continue                       # empty, no state with a value, or N = 0 on the piece
            pt = _grid_point(hull, [N, Dn, *dens])
            return pt, P.evaluate(N, pt) / P.evaluate(Dn, pt)
    return None


def _gap(lhs: E, whens: list, dom: list, lam: list, written: list[E]) -> dict | None:
    """A state of the domain, outside every branch, where LHS and every written denominator have a non-zero
    value; None if there is none."""
    negs = [_negation(w) for w in whens]
    if any(not n for n in negs):
        return None                            # a branch with no condition covers everything
    exprs = [lhs, *written]
    for base in _split(dom):
        for pick in product(*negs):
            conds = base + list(pick) + lam
            if I._fm(conds, _vars(conds)) is None:
                continue
            for cell, vals in _cells(exprs, conds):
                hull = _hull(cell)
                pt = None if hull is None else _grid_point(hull, [vals[0][1], *(p for nd in vals[1:] for p in nd)])
                if pt is not None:
                    return pt
    return None


def _replay_written(written: list[E], full: dict) -> None:
    for d in written:
        replay.require(f"{as_written(d)} (a denominator the spec writes)", replay.value(d, full), "!=", 0)


def _replay_gap(spec: dict, lhs: E, rows: list, pt: dict, written: list[E]) -> tuple[dict, Fraction]:
    """The gap point, replayed: in the stated domain, LHS and every written denominator have a value (non-zero),
    and every branch has a condition that is false there (evaluated, not a failed evaluation)."""
    full = checks._completed(pt, lhs, *written)
    if "lam" in full:
        replay.require(I.LAM, 0, "<", full["lam"])
    replay.inside(I._domain_as_written(spec), full)
    _replay_written(written, full)
    v = replay.value(lhs, full)
    for when, _ in rows:
        conds = _as_written(spec, when)
        if all(replay.RELS[rel](replay.value(q, full), replay.value(p, full)) for _, q, rel, p in conds):
            raise replay.Failed(f"the point lies in the branch {when}")
    return full, v


def check(spec: dict) -> dict:
    """The stated_identity row of a flux_equality block."""
    claim = "stated identity (flux_equality): LHS = target on each branch, for all states in the stated domain"
    try:
        lhs, lhs_words = _lhs(spec)
        rows, how = _branches(spec)
        claim = (f"stated identity (flux_equality): {lhs_words} equals {how} on each branch, for all states in the "
                 "stated domain where every denominator is non-zero")
        dom = I._domain_exprs(spec)
        whens = [[_condition(spec, c) for c in w] for w, _ in rows]
    except P.Undecided as ex:
        return result("stated_identity", UNKNOWN, claim, str(ex))
    every = [lhs, *(t for _, t in rows), *(e for _, e, _ in dom), *(e for w in whens for _, e, _ in w)]
    written = _written(every)
    lam = [({"lam": Fraction(1)}, True)] if "lam" in set().union(*(variables(e) for e in every)) else []
    block = I._block(spec)
    wit = {"lhs": to_str(lhs), "target": block.get("target", "branches"), "branches": []}
    assumptions = _assumptions(spec, lhs, rows, written)
    hit, undecided = None, []
    for (when, target), conds in zip(rows, whens):
        entry = {"when": when, "target": to_str(target)}
        wit["branches"].append(entry)
        try:
            kind, got = I._domain_point([(t, "cond", (*I.rational(e), s)) for t, e, s in dom + conds])
            if kind == "empty":
                entry["result"] = "empty: no state satisfies all of: " + "; ".join(got)
                continue
            found = _decide_branch(lhs, target, dom + conds, lam, written)
        except (P.Undecided, I._Cap) as ex:
            entry["result"] = f"undecided: {ex}"
            undecided.append(str(ex))
            continue
        entry["result"] = "holds" if found is None else "refuted"
        if found is not None and hit is None:
            hit = (when, target, *found)
    if hit is not None:
        return _refuted(spec, claim, lhs, hit, wit, assumptions, written)
    try:
        gap = _gap(lhs, whens, dom, lam, written)
    except (P.Undecided, I._Cap) as ex:
        gap, undecided = None, undecided + [f"cover: {ex}"]
    if gap is not None:
        return _gap_row(spec, claim, lhs, rows, gap, wit, assumptions, written)
    if undecided:
        return result("stated_identity", UNKNOWN, claim, "not decided: " + "; ".join(undecided), wit, assumptions)
    try:
        conds = I._conditions(spec, [lhs, *(t for _, t in rows), *(e for w in whens for _, e, _ in w)], lam=True)
    except P.Undecided as ex:
        return result("stated_identity", UNKNOWN, claim, f"every branch holds, but the stated domain was not "
                      f"decided ({ex})", wit, assumptions)
    live = sum(1 for b in wit["branches"] if b["result"] == "holds")
    return I._verified(claim, f"LHS - target vanishes on every piece of the {live} non-empty branches (of "
                       f"{len(rows)}), and {COVER}", wit, assumptions + [COVER], conds)


def _assumptions(spec: dict, lhs: E, rows: list, written: list[E]) -> list[str]:
    exprs = [lhs, *(t for _, t in rows)]
    out = [I.DENOMINATORS] if written else []
    if I._block(spec).get("domain"):
        out.append("states in the domain " + ", ".join(I._block(spec)["domain"]))
    if any("sqrt" in to_str(e) for e in exprs):
        out.append(CELLS)
    return out


def _refuted(spec: dict, claim: str, lhs: E, hit: tuple, wit: dict, assumptions: list, written: list[E]) -> dict:
    when, target, pt, val = hit
    try:
        full = checks._completed(pt, lhs, target, *written)
        region = I._domain_as_written(spec) + _as_written(spec, when)
        region += [(I.LAM, 0, "<", var("lam"))] if "lam" in full else []
        _replay_written(written, full)
        a, b = replay.compare(lhs, "!=", target, full, region)
        replay.agree("LHS - target", val, a - b)
    except checks.NOT_CONFIRMED as ex:
        return checks.unconfirmed("stated_identity", ex, claim, wit, assumptions)
    wit["counterexample"] = {"branch": when, "target": to_str(target), "point": checks._fmt(pt), "LHS": str(a),
                             "target value": str(b), "LHS - target": str(a - b)}
    where = f" on the branch {', '.join(when)}" if when else ""
    return result("stated_identity", REFUTED, claim,
                  f"LHS - target = {a - b} != 0 at {checks._fmt(pt)}{where} (LHS = {a}, target = {b})", wit,
                  assumptions)


def _gap_row(spec: dict, claim: str, lhs: E, rows: list, pt: dict, wit: dict, assumptions: list,
             written: list[E]) -> dict:
    try:
        full, v = _replay_gap(spec, lhs, rows, pt, written)
    except checks.NOT_CONFIRMED as ex:
        return checks.unconfirmed("stated_identity", ex, claim, wit, assumptions)
    wit["gap"] = {"point": checks._fmt(pt), "LHS": str(v)}
    return checks.ill_posed("stated_identity", claim,
                            f"the branches do not cover the stated domain: at {checks._fmt(pt)} (in the domain, "
                            f"LHS = {v}) no branch's conditions hold, so the claim states no target there (a gap, "
                            "not a counterexample)", wit, assumptions)
