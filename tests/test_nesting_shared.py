"""Nested abs/min/max/minmod: the walks share repeated subtrees and give what the tree walks gave.

`expr.piecewise` writes each argument of minmod several times as the SAME object, so a nested limiter is a small
DAG and a tree of about 8^d nodes. The walks of the checker now visit a shared subexpression once (expr,
schemes/poly, defined, units, tools/eulerlagrange); the sort key of the normal form keeps repr's order without
writing repr out; `poly.show` names the atoms past SHOW_MAX characters; a Lean term past
limits.MAX_LEAN_TERM_CHARS is refused and a sign-cell split past checks.MAX_SIGN_CELLS is undecided. Measured in
benchmark/differential/fix1/nesting_after.json. These tests pin that the answers did not move: each shared walk
against the plain tree walk it replaced, on inputs small enough for the tree."""

from __future__ import annotations

import random
from fractions import Fraction

import pytest

from physverify import expr, limits
from physverify.schemes import checks
from physverify.schemes import poly as P

NESTED = ["minmod(minmod(uL,1),uR)", "minmod(minmod(minmod(uL,uR),1),minmod(uR,2))", "max(min(uL,1),abs(uR-uL))",
          "minmod(uL-uLL,uR-uL)*(uR-uL)/2 + uL", "abs(abs(abs(uL)-1)-uR)"]


# ---------------------------------------------------------------- the walks as they were (plain tree walks)

def _tree_substitute(e, env):
    if e.kind == "var":
        return env.get(e.name, e)
    return e if not e.args else expr.E(e.kind, tuple(_tree_substitute(x, env) for x in e.args), e.name, e.q)


def _tree_variables(e):
    return {e.name} if e.kind == "var" else set().union(*(_tree_variables(a) for a in e.args))


def _tree_to_lean(e, index):
    k, a = e.kind, e.args
    if k == "var": return f"(.var {index[e.name]})"
    if k == "lit": return f"(.lit {expr._lean_rat(e.q)})"
    if k == "pi": return ".pi"
    if k == "neg": return f"(.neg {_tree_to_lean(a[0], index)})"
    if k in ("add", "sub", "mul", "div"): return f"(.{k} {_tree_to_lean(a[0], index)} {_tree_to_lean(a[1], index)})"
    if k == "powi": return f"(.powi {_tree_to_lean(a[0], index)} ({e.q}))"
    if k == "rpow": return f"(.rpow {_tree_to_lean(a[0], index)} {expr._lean_rat(e.q)})"
    if k == "sqrt": return f"(.sqrt {_tree_to_lean(a[0], index)})"
    return f"(.app .{e.name} {_tree_to_lean(a[0], index)})"


def _tree_show(p):
    if not p:
        return "0"
    terms = []
    for m, c in sorted(p.items(), key=lambda mc: repr(mc[0])):
        factors = [(a[1] if a[0] == "v" else f"sqrt({_tree_show(dict(a[1]))})") + (f"^{k}" if k != 1 else "") for a, k in m]
        head = [] if c == 1 and factors else ["-"] if c == -1 and factors else [limits.printable(c)]
        terms.append("".join(head) + ("*" if head != ["-"] and head and factors else "") + "*".join(factors))
    return " + ".join(terms).replace("+ -", "- ")


@pytest.mark.parametrize("text", NESTED)
def test_each_shared_walk_gives_what_the_tree_walk_gave(text):
    e = expr.parse(text)
    env = {"uL": expr.parse("u - 1"), "uR": expr.lit(Fraction(1, 3))}
    assert expr.substitute(e, env) == _tree_substitute(e, env)
    assert expr.variables(e) == _tree_variables(e)
    idx = {"uLL": 0, "uL": 1, "uR": 2}
    assert expr.to_lean(e, idx) == _tree_to_lean(e, idx)
    assert expr.to_str(e) == expr.to_str(expr.parse(expr.to_str(e)))
    nf = P.from_expr(e)
    tree = _tree_show(nf)                                # written out whenever that is at most SHOW_MAX long
    assert P.show(nf) == tree if len(tree) <= P.SHOW_MAX else P.show(nf).count(" where @1 = sqrt(") == 1
    for m in nf:                                         # every monomial is sorted in repr's order
        assert list(m) == sorted(m, key=repr)


def test_the_sort_key_orders_as_repr_does():
    """The values a normal form is made of, random, compared both ways (the proof is in _repr_cmp's docstring)."""
    rng = random.Random(7)
    names = ["u", "uL", "uR", "uLL", "lam", "_h", "a", "a1"]

    def poly(depth):
        out = {}
        for _ in range(rng.randint(0, 3)):
            pairs = {}
            for _ in range(rng.randint(0, 3)):
                at = (P._atom(tuple(sorted(poly(depth - 1).items(), key=P._key))) if depth and rng.random() < 0.3
                      else ("v", rng.choice(names)))
                pairs[at] = rng.choice([1, 2, -1, 3, 10, 12, -12])
            out[P._mono(pairs)] = Fraction(rng.choice([1, -1, 2, 10, 3]), rng.choice([1, 2, 3, 10]))
        return out

    vals = [(), ((("v", "u"), 1),), ((("v", "u"), 1), (("v", "uL"), 1))]
    for _ in range(150):
        p = poly(3)
        vals += list(p.items()) + list(p) + [a for m in p for a in m]
    for _ in range(30000):
        x, y = rng.choice(vals), rng.choice(vals)
        assert P._repr_cmp(x, y) == (repr(x) > repr(y)) - (repr(x) < repr(y)), (x, y)


def test_a_long_normal_form_is_shown_with_named_atoms():
    nf = P.from_expr(expr.parse("minmod(" * 5 + "u" + ",1)" * 5))
    s = P.show(nf)
    assert " where @1 = sqrt(" in s and len(s) < P.SHOW_MAX
    short = P.from_expr(expr.parse("minmod(minmod(u,1),1)"))
    assert "@" not in P.show(short) and P.show(short) == _tree_show(short)


def test_a_lean_term_past_its_bound_is_refused():
    e = expr.parse("minmod(" * 5 + "u" + ",1)" * 5)              # about 2.9 million characters as a Lean term
    with pytest.raises(limits.OutsideBounds, match="MAX_LEAN_TERM_CHARS"):
        expr.to_lean(e, {"u": 0})
    assert len(expr.to_lean(expr.parse("minmod(" * 4 + "u" + ",1)" * 4), {"u": 0})) < limits.MAX_LEAN_TERM_CHARS


def test_a_sign_cell_split_past_its_budget_is_undecided():
    e = expr.parse("abs(uL-1)+abs(uL-2)+abs(uL-3)+abs(uL-4)+abs(uL-5)+abs(uL-6)+abs(uL-7)+abs(uL-8)+abs(uL-9)")
    with pytest.raises(P.Undecided, match="MAX_SIGN_CELLS"):
        checks.sign_cells(e)
    assert len(checks.sign_cells(expr.parse("abs(uL-1)+abs(uL-2)+abs(uL-3)"))) == 8
