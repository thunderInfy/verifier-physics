"""Paths that need a product, a quotient or a power to be 0: PROPERTIES.md, "The same through underflow or overflow".

`factors` and `split` are for the proof that no state over the reals takes such a path; `states` looks for one in floats, where
a product of positive numbers can be 0. Nothing here knows what a formula means. A state that is found is no result by
itself: `wiring.as_joined` compares it with the C like any other."""
import math
from fractions import Fraction as Q

RUNS = 20000                                        # runs of the pieces in one search
STEPS = 8                                           # sizes between 1 and the smallest number of the type
SMALLEST = {"float": 149, "double": 1074}
APART = (Q(100), Q(4), Q(0), Q(-4))                 # uR - uL
PLACES = [Q(s * n, 2) for n in (0, 1, 2, 4, 8, 16) for s in ((1, -1) if n else (1,))]       # in sound speeds from uL and uR


def factors(t, i):
    """(the factors of a product that are not constants, each as often as it occurs, True if the constants are positive).
    A minus inside a power passes through an odd whole power only. Under any other power or a root, ([], False): refused."""
    out, todo, sign = [], [i], True
    while todo:
        n = t.nodes[i := todo.pop()]
        if n[0] in ("*", "/"):
            todo += n[1:]
        elif n[0] in ("sqrt", "pow"):
            some, positive = factors(t, n[1])
            if not positive:
                e = t.nodes[n[2]] if n[0] == "pow" else None
                if not some or e is None or e[0] != "num" or Q(e[1]).denominator != 1 or e[1] % 2 == 0:
                    return [], False
                sign = not sign
            out += [i, *some] if n[0] == "pow" else some        # a power counts twice: it can be 0 where its base is not
        elif n[0] == "neg":
            sign = not sign
            todo.append(n[1])
        elif n[0] == "num":
            if n[1] == 0:
                return [], False
            sign = sign == (n[1] > 0)
        else:
            out.append(i)
    return out, sign


def product(t, c):
    """The side of an exact condition that is compared with 0, if floats could make the condition true by underflow: a
    product of at least two factors that must be <= 0 or = 0. None for any other condition."""
    op, left, right = c[:3]
    if t.nodes[left] == ("num", 0):
        left, right, op = right, left, {"<=": ">=", ">=": "<=", "==": "=="}.get(op)
    if t.nodes[right] != ("num", 0) or op not in ("<=", ">=", "=="):
        return None
    some, positive = factors(t, left)
    return left if len(some) > 1 and (op == "==" or (op == "<=") == positive) else None


def split(t, conds):
    """For each condition that needs a product P to be 0 or less: [the conditions with f <= 0 instead, for each factor f of P].
    If none of these can hold, all factors are positive, so P is, and the conditions contradict each other."""
    out = []
    for k, c in enumerate(conds):
        x = product(t, c)
        if x is None or not factors(t, x)[1]:
            continue
        some = [i for i in dict.fromkeys(factors(t, x)[0]) if t.nodes[i][0] != "pow"]
        zero = c[2] if t.nodes[c[2]] == ("num", 0) else c[1]
        out.append([[*conds[:k], *conds[k + 1:], ("<=", f, zero, f"a factor of ({c[3]}) is not positive")] for f in some])
    return out


def pairs(kind, g):
    """((rho, u, v, p) left, the same right): ordinary states with one or two of their numbers made small."""
    for apart in APART:
        for step in range(1, STEPS + 1):
            size = Q(1, 2 ** (SMALLEST[kind] * step // (STEPS + 1)))
            for of in ((size, size), (size, 1), (1, size)):
                for left, right in ((of, (1, 1)), ((1, 1), of), (of, of)):
                    yield ((left[0], Q(0), Q(0), left[1] * Q(5, 4)), (right[0] * Q(3, 4), apart, Q(0), Q(right[1])))


def between(low, high, middle, taken, budget):
    """Bisects between two numbers at which other paths are taken, down to neighbours. middle(a, b): a number of the C type
    strictly between, or None. taken(x): what is taken at x, and it is remembered there."""
    todo = [(low, high)]
    while todo and budget():
        a, z = todo.pop()
        if taken(a) != taken(z) and (x := middle(a, z)) is not None:
            todo += [(a, x), (x, z)]


def states(wanted, kind, g, build, run, runs=RUNS):
    """({path: state that takes it}, {path: state of rule 5 that takes it}, number of runs). wanted: paths. build(WL, WR, x):
    the inputs of the C at the position x, or None. run(inputs): (the paths taken, False if a number was inf or NaN)."""
    from cvalues import nearest
    found, left_out, count = {}, {}, 0

    def middle(a, z):
        x = nearest((Q(a) + Q(z)) / 2, kind)
        return x if a < x < z else None
    for WL, WR in pairs(kind, g):
        if count >= runs or wanted <= set(found):
            break
        known = {}

        def taken(x):
            nonlocal count
            if x not in known:
                count += 1
                env = build(WL, WR, Q(x))
                got, finite = run(env) if env is not None else (frozenset(), False)
                for k in wanted & got:
                    (found if finite else left_out).setdefault(k, env)
                known[x] = got, finite
            return known[x]
        marks = {W[1] + n * Q(math.sqrt(g * W[3] / W[0])) for W in (WL, WR) for n in PLACES}
        grid = []
        for x in sorted(marks):
            try:
                grid.append(nearest(x, kind))
            except OverflowError:
                continue
        grid = sorted(set(grid))
        for a, z in zip(grid, grid[1:]):
            if count >= runs or wanted <= set(found):
                break
            between(a, z, middle, taken, lambda: count < runs and not wanted <= set(found))
    return found, {k: x for k, x in left_out.items() if k not in found}, count
