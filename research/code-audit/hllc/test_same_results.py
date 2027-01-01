"""The faster ways to follow paths and to combine linear rows give what the plain ones give, result for result.

Below are the plain versions, as they were: every entry checked at every call, every comparison made for every path, every
constant read again, and rows of fractions. They are compared with the product on random states of several solvers, with inf,
NaN, zeros, subnormals and exact ties among them. "The same" covers the paths, the bits, the order of the known values,
NotFinite, and the text of every other error.
"""
import math
import os
import random
import struct
import sys
from fractions import Fraction as Q

import pytest

pytest.importorskip("pycparser")
pytest.importorskip("sympy")
HERE = os.path.dirname(os.path.abspath(__file__))
before = list(sys.path)
sys.path[:0] = [HERE, os.path.dirname(HERE)]
import branches as b  # noqa: E402
import cvalues  # noqa: E402
import gcds  # noqa: E402
import judge_join as jj  # noqa: E402
import mapping  # noqa: E402
import reals  # noqa: E402, F401  (puts the faster gcd in place)
import own_estimates as own  # noqa: E402
import scan  # noqa: E402
import surfaces  # noqa: E402
import symbolic  # noqa: E402
import textbook  # noqa: E402
import wiring as w  # noqa: E402
from cvalues import Table  # noqa: E402
from test_scan_constants import FLOOR, guard, in_double  # noqa: E402
sys.path[:] = before


# the plain versions ----------------------------------------------------------------------------------------------------
def plain_numbers(table, roots, env, memo):
    try:
        out = cvalues._run(table, roots, env, True, val=memo)
    except (ZeroDivisionError, ValueError, OverflowError):
        raise b.NotFinite from None
    if not all(map(math.isfinite, memo.values())):
        raise b.NotFinite
    return out


def plain_side(table, c, env, memo):
    x, y = plain_numbers(table, [c.left, c.right], env, memo)
    return 0 if x < y else 1 if x == y else 2


def plain_follow(table, path, env, memo):
    sides = []
    for c, taken in path.conditions:
        sides.append(plain_side(table, c, env, memo))
        if (sides[-1] in b.TRUE[c.op]) != taken:
            return sides, False
    return sides, True


def plain_classify(table, paths, env):
    memo = {}
    hit = [k for k, p in enumerate(paths) if plain_follow(table, p, env, memo)[1]]
    for k in hit:
        plain_numbers(table, [n for _, n in paths[k].needs] + paths[k].out, env, memo)
    return hit, memo


def plain_linear(ring, rows):
    monos = {m for p, _ in rows for m in p if m}
    rows = rows + [({m: Q(1)}, ring._msign(m, 1) == 2) for m in monos if ring._msign(m, 1)]
    while True:
        best = {}
        for p, strict in rows:
            lead = [abs(c) for m, c in sorted(p.items()) if m]
            if not lead:
                if p.get((), 0) < 0 or (strict and not p):
                    return True
                continue
            key = frozenset((m, c / lead[0]) for m, c in p.items())
            best[key] = best.get(key, False) or strict
        if not best or len(best) > 400:
            return False
        rows = [(dict(k), s) for k, s in best.items()]
        count = {}
        for p, _ in rows:
            for m, c in p.items():
                if m:
                    count.setdefault(m, [0, 0])[c > 0] += 1
        m = min(sorted(count), key=lambda m: count[m][0] * count[m][1])
        up, down = [r for r in rows if r[0].get(m, 0) > 0], [r for r in rows if r[0].get(m, 0) < 0]
        rows = [r for r in rows if m not in r[0]] + [
            (ring.add(ring.scale(p, -q[m]), ring.scale(q, p[m])), s or u) for p, s in up for q, u in down]


# comparing ---------------------------------------------------------------------------------------------------------------
def bits(x):
    """Floats by their bits, in whatever holds them, with the order of a dict."""
    if isinstance(x, float):
        return struct.pack(">d", x) if x == x else "nan"
    if isinstance(x, dict):
        return [(bits(k), bits(v)) for k, v in x.items()]
    return [bits(y) for y in x] if isinstance(x, (list, tuple)) else x


def outcome(f, *args):
    """What f gives, or its error with the text."""
    try:
        return "gives", bits(f(*args))
    except Exception as e:
        return type(e).__name__, str(e)


def plainly(monkeypatch, f, *args, **more):
    """f with the plain versions in place of the product's."""
    with monkeypatch.context() as m:
        m.setattr(b, "Known", dict)
        for name, g in ("numbers", plain_numbers), ("side", plain_side), ("follow", plain_follow), ("classify", plain_classify):
            m.setattr(b, name, g)
        return outcome(lambda: f(*args, **more))


ODD = [math.inf, -math.inf, math.nan, 0.0, -0.0, 5e-324, 1e-40, 1e38, 3.4028234663852886e38, 1e300, -1.0]


def states(rng, names, given, n):
    """Ordinary states, equal ones, states with entries exchanged, and states with one or two odd numbers."""
    for k in range(n):
        env = dict(rng.choice(given))
        for _ in range(k % 4):
            x, y = rng.choice(names), rng.choice(names)
            env[x] = rng.choice([env[y], env[x] * 2, math.nextafter(env[x], 9.0), float(rng.randint(-2, 3)), rng.choice(ODD)])
        yield env


SOLVERS = {
    "two sided floor": ("min/max", FLOOR.format("0.00003f"), dict(face=guard("0.00001f")), False),
    "in double": ("min/max", FLOOR.format("0.0000002"), dict(face=guard("0.0000001")), True),
    "adaptive": ("pressure, adaptive", "", {}, False),
    "overflows early": ("min/max", "  if (pl * 1e30f * pl > pr) left = left - al;\n  if (rl > rr) right = right + 1.0f / (rl - rr);\n",
                        {}, False),
}


@pytest.fixture(scope="module", params=SOLVERS)
def read(request, tmp_path_factory):
    folder = tmp_path_factory.mktemp("solver")
    name, branch, more, double = SOLVERS[request.param]
    path = str(own.solver(folder, own.c_file(name, ("/* before S* */", branch)), more.get("face", ())))
    if double:
        in_double(folder)
    J = w.reading_of(mapping.load(path), 0, str(folder))
    return J, [env for env, *_ in jj.states_for(J, 60)]


def test_whole_solver(read, monkeypatch):
    """`joined`: the same numbers, paths, values handed over and list of pieces seen, or the same error."""
    J, given = read
    rng, kinds = random.Random(5), {}
    for env in states(rng, sorted(given[0]), given, 1500):
        new, old = [], []
        x = outcome(lambda: w.joined(J, env, seen=new))
        assert x == plainly(monkeypatch, w.joined, J, env, seen=old) and bits(new) == bits(old), env
        kinds[x[0]] = kinds.get(x[0], 0) + 1
    assert kinds["gives"] > 200 and kinds["NotFinite"] > 200, kinds


def test_paths_of_the_pieces(read):
    """`classify`, `follow` and `side` on every piece, at inputs made for its paths and at odd ones."""
    J, _ = read
    t, rng, kinds = J["table"], random.Random(6), {}
    for piece, rs in J["pieces"].items():
        r = rs[0]
        names = sorted(t.variables([x for p in r["paths"] for c, _ in p.conditions for x in (c.left, c.right)] +
                                   [x for p in r["paths"] for x in p.out + [n for _, n in p.needs]]))
        if not names:
            continue
        made = [{x: rng.choice([1.0, 0.5, 2.0, rng.uniform(0.01, 3)]) for x in names} for _ in range(50)]
        for env in states(rng, names, made, 600):
            x = outcome(b.classify, t, r["paths"], env)
            assert x == outcome(plain_classify, t, r["paths"], env), (piece, env)
            kinds[x[0]] = kinds.get(x[0], 0) + 1
            ours, plain = b.Known(), {}         # one memory for all paths, which goes on after an error
            for p in rng.sample(r["paths"], min(6, len(r["paths"]))):
                assert outcome(b.follow, t, p, env, ours) == outcome(plain_follow, t, p, env, plain)
                for c, _ in p.conditions:
                    assert outcome(b.side, t, c, env, ours) == outcome(plain_side, t, c, env, plain)
                assert bits(ours) == bits(plain)
    assert kinds["gives"] > 100 and kinds["NotFinite"] > 100, kinds


def test_scan_runs(read, monkeypatch):
    """A scan takes the same states in the same order, and as many."""
    J, _ = read
    r = w._at(J, "estimator", 0)

    def run():
        s = scan.Scan(J, r)
        s.last = 4000
        return [s.run(range(len(r["paths"])), seconds=600), s.runs, s.lines]
    monkeypatch.setattr(scan, "QUIET", 2)
    assert outcome(run) == plainly(monkeypatch, run)


def random_table(rng):
    """Any expressions over the operations of a table, with constants that overflow in it."""
    t = Table()
    nodes = [t.add("var", x) for x in "abc"] + [t.add("num", Q(k, 3)) for k in (-3, 0, 1, 6)]
    nodes += [t.add("num", Q(10)**400), t.add("num", Q(10)**39)]
    two = ["+", "-", "*", "/", "fmin", "fmax", "pow"]
    one = ["neg", "sqrt", "fabs", "float"]
    single = {v: k for k, v in cvalues.SINGLE.items()}
    for _ in range(40):
        op = rng.choice(two + one)
        args = [rng.choice(nodes) for _ in range(1 + (op in two))]
        nodes.append(t.add(single[op] if op in single and rng.random() < 0.5 else op, *args))
    return t, nodes


def test_any_expression():
    """`numbers`, asked again and again with one memory: after a bad value, and after an error that left some nodes entered."""
    rng, kinds, again = random.Random(7), {}, 0
    for _ in range(400):
        t, nodes = random_table(rng)
        for _ in range(6):
            env = {x: rng.choice([1.0, -2.0, 0.5, rng.uniform(-3, 3), rng.choice(ODD)]) for x in "abc"}
            if rng.random() < 0.1:
                del env["b"]
            ours, plain, bad = b.Known(), {}, False
            for _ in range(8):
                roots = rng.sample(nodes, rng.randint(1, 3))
                x = outcome(b.numbers, t, roots, env, ours)
                assert x == outcome(plain_numbers, t, roots, env, plain) and bits(ours) == bits(plain)
                kinds[x[0]] = kinds.get(x[0], 0) + 1
                again += bad and x[0] == "gives"        # a failed operation leaves no bad value: what follows may be fine
                bad = bad or x[0] == "NotFinite"
    assert min(kinds[k] for k in ("gives", "NotFinite", "KeyError")) > 100 and again > 20, (kinds, again)


def test_a_bad_value_is_met_again():
    """NaN in one comparison stops each later one, also those made before, and a path that stops before it never sees it."""
    t = Table()
    x, y, one = t.add("var", "x"), t.add("var", "y"), t.add("num", Q(1))
    good, bad = (cvalues.Comparison("<", n, one, 1, 1, "") for n in (x, y))
    env = {"x": 0.5, "y": math.nan}
    memo = b.Known()
    assert b.side(t, good, env, memo) == b.side(t, good, env, memo) == 0
    for c in (bad, good, good):
        with pytest.raises(b.NotFinite):
            b.side(t, c, env, memo)


class Signs:
    """As much of a ring as the elimination uses."""
    sign = {0: "pos", 1: "nonneg", 2: "real", 3: "pos", 4: "real"}
    add, scale, _msign = surfaces.Ring.add, surfaces.Ring.scale, surfaces.Ring._msign


def test_linear_rows():
    """The elimination with integers finds a contradiction exactly where the one with fractions does."""
    rng, ring, found = random.Random(8), Signs(), {True: 0, False: 0}
    monos = [(), ((0, 1),), ((1, 1),), ((2, 1),), ((2, 2),), ((0, 1), (4, 1)), ((3, 2),), ((1, 1), (2, 1))]
    for k in range(4000):
        rows = []
        for _ in range(rng.randint(1, 7)):
            some = rng.sample(monos, rng.randint(0, 4))
            rows.append(({m: Q(rng.choice([-7, -3, -2, -1, 1, 2, 3, 5]), rng.choice([1, 1, 2, 3, 35])) for m in some}, rng.random() < 0.5))
        if k % 3 == 0:                                                  # multiples of a row, and a sum of rows turned round
            p = rng.choice(rows)[0]
            rows += [(ring.scale(p, Q(3, 7)), True), (ring.scale(p, -2), rng.random() < 0.5)]
        given = [(dict(p), s) for p, s in rows]
        out = surfaces._linear(ring, rows)
        assert out is plain_linear(ring, rows) and rows == given
        found[out] += 1
    assert min(found.values()) > 500, found


def test_linear_rows_that_grow():
    """Many rows, so that the limit of 400 is reached in some: then the answer depends on the order of the elimination, and
    both take the same one."""
    rng, ring, found = random.Random(9), Signs(), {True: 0, False: 0}
    monos = [((2, 1),), ((4, 1),), ((2, 1), (4, 1)), ((2, 3),), ((4, 3),), ((2, 1), (4, 3))]
    for _ in range(40):
        rows = [({**{m: Q(rng.choice([-5, -3, -2, 2, 3, 4]), rng.choice([1, 7])) for m in rng.sample(monos, 2)},
                  (): Q(rng.randint(-3, 9) or 1)}, False) for _ in range(26)]
        out = surfaces._linear(ring, rows)
        assert out is plain_linear(ring, rows)
        found[out] += 1
    assert min(found.values()) > 5, found


# the gcds of the field -------------------------------------------------------------------------------------------------
def integers(n):
    from sympy import ZZ, ring
    return ring([f"x{i}" for i in range(n)], ZZ)


def polynomial(rng, R, letters, terms, most=3):
    out = R.zero
    while not out:
        for _ in range(terms):
            m = [0] * R.ngens
            for i in rng.sample(letters, rng.randint(0, len(letters))):
                m[i] = rng.randint(1, most)
            out += R.from_dict({tuple(m): rng.choice([-12, -5, -3, -1, 1, 2, 4, 9])})
    return out


def same_gcd(f, g):
    """Our factor and quotients are sympy's. In the quotients, which alone the field keeps, the order of the terms is too."""
    from sympy.polys.heuristicgcd import heugcd
    a, c = heugcd(f, g), gcds.cofactors(f, g)
    assert a == c and [list(x.items()) for x in a[1:]] == [list(x.items()) for x in c[1:]], (f, g)
    return c[0]


def test_gcds():
    """Common factors with all letters, with some of them, and none; letters that only one side has; common numbers."""
    rng, (R, *_) = random.Random(10), integers(7)
    found = {"a number": 0, "a polynomial": 0}
    for k in range(600):
        shared = rng.sample(range(7), rng.randint(1, 4))
        h = polynomial(rng, R, shared, rng.randint(1, 3), 2) if k % 3 else R.one
        f, g = (h * polynomial(rng, R, rng.sample(range(7), 3), rng.randint(1, 5), 2) * rng.choice([1, 6, -4]) for _ in range(2))
        found["a number" if same_gcd(f, g).is_ground else "a polynomial"] += 1
    assert min(found.values()) > 100, found


def test_gcds_where_a_number_for_a_letter_hides_the_factor():
    """The common factor (y - n) x + 1 loses x at y = n, and we take n for y: then nothing may be said about x."""
    R, x, y, z = integers(3)
    n = gcds.powers(1, 1)[0][1]
    h = (y - n) * x + 1
    f, g = h * (x + z + 2), h * (x * z + 3)
    assert 0 not in gcds.not_in(f, g, gcds.degrees(f), gcds.degrees(g)) and same_gcd(f, g) == h


def test_the_field_uses_our_gcds(monkeypatch):
    """Sums, products and quotients of formulas with roots are the elements that sympy's own gcd gives."""
    from sympy.polys.heuristicgcd import heugcd
    from sympy.polys.rings import PolyElement
    assert PolyElement._gcd_ZZ is gcds.cofactors
    G, rng = reals.G, random.Random(11)

    def formulas():
        rng.seed(11)
        xs = [G["rL"], G["aL"], G["uL"] - G["uR"], G["t0"] + 1, G["rR"] * G["aR"], G["kk"] + 1, 1 / (G["rL"] * G["t0"] + G["rR"])]
        for _ in range(60):
            x, y = rng.choice(xs[-9:]), rng.choice(xs)
            xs.append(x / y if rng.random() < 0.4 and y else x * y if len(x.numer) * len(y.numer) < 12 and rng.random() < 0.4 else x - y)
            if len(xs[-1].numer) + len(xs[-1].denom) > 60:
                xs[-1] = G["t0"] - G["aR"]
        return [(list(x.numer.items()), list(x.denom.items())) for x in xs]
    ours = formulas()
    monkeypatch.setattr(PolyElement, "_gcd_ZZ", lambda f, g: heugcd(f, g))
    assert formulas() == ours


def textbook_states():
    """Two states with a known heat ratio, as letters, and two sets of facts: no vacuum, and also gas that moves apart."""
    G, g, X = reals.G, reals.num(Q(7, 5)), symbolic.X
    L, R = [(G["r" + s], G["u" + s], G["r" + s] * G["a" + s]**2 / g, G["a" + s]) for s in "LR"]
    novac = [(2 * (G["aL"] + G["aR"]) / (g - 1) - (G["uR"] - G["uL"]), ">")]
    return tuple(map(X, L)), tuple(map(X, R)), Q(7, 5), [novac, [*novac, (G["uR"] - G["uL"], ">")]]


def shown(x):
    """A formula with the order of its terms; everything else as it is."""
    x = x.v if isinstance(x, symbolic.X) else x
    return (list(x.numer.terms()), list(x.denom.terms())) if hasattr(x, "numer") else x


@pytest.mark.parametrize("which", range(len(textbook.ACCEPTED)))
def test_remembered_roots_and_comparisons(which, monkeypatch):
    """All parts of a path, with their values, facts, letters and answers, as they are when nothing is remembered."""
    L, R, g, given = textbook_states()
    pair, asked = textbook.ACCEPTED[which].outer, [0, 0]

    def parts():
        out = []
        with symbolic.across(symbolic.X(reals.G["vR"] - reals.G["vL"])):
            for facts in given[pair.__self__.name == "pressure, adaptive":]:      # the one with many parts: once
                try:
                    got = symbolic.leaves(reals.context(), facts, lambda: pair(L, R, g))
                except reals.Unproved as e:
                    out.append(str(e))
                    continue
                out.append([([shown(x) for x in r], now["answers"], now["made"], [(k, shown(x)) for k, x in now["open"]],
                             [(shown(x), rel) for x, rel in now["facts"]], list(now["ctx"]["relation"]),
                             [(shown(B), q) for B, q in now["ctx"]["relation"].values()], now["ctx"]["used"],
                             {n: [shown(x) for x in xs] for n, xs in now["ctx"]["scale"].items()}) for r, now in got])
        return out

    def count(what, f, *k):
        asked[0] += 1
        asked[1] += (what, *k) in symbolic.MEMO
        return once(what, f, *k)
    once = symbolic.once
    monkeypatch.setattr(symbolic, "once", count)
    symbolic.MEMO.clear()
    ours, again = parts(), parts()
    assert ours == again
    monkeypatch.setattr(symbolic, "once", lambda what, f, *k: f())
    reals.MEMO.clear()
    assert parts() == ours
    assert not asked[0] or asked[1] * 2 >= asked[0]


def test_what_is_remembered_belongs_to_its_facts():
    """The same comparison with other facts, and the same root with other letters at hand, are asked again."""
    G = reals.G
    x, c = G["uR"] - G["uL"], reals.context()
    assert [symbolic.holds(c, f, x, ">") for f in ([], [(x, ">")], [(-x, ">=")], [(x, ">=")])] == [None, True, False, None]
    assert symbolic.holds(c, [(x, ">=")], x, ">=") is True
    B = G["rL"] + G["rR"]
    assert symbolic.same_root(c, B, 2) is None
    t = reals.power(c, B, Q(1, 2))
    assert symbolic.same_root(c, B, 2) == t and symbolic.same_root(c, B, 3) is None
    assert symbolic.same_root(reals.context(), B, 2) is None
