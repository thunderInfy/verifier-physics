"""Candidates for states that the code sends to the wrong route: to its vacuum solution although no vacuum forms, or to the ordinary
solver although one does. PROPERTIES.md, "States on the wrong route".

Everything here is ordinary double arithmetic and only selects. `hunts.py` takes the selected states to the same exact check as its
own pools, so nothing here gives a verdict. The seed and the counts are fixed.
"""
from math import frexp, ldexp
from random import Random

from cvalues import exact_view
from reading import inputs
from textbook import good

DRAWS = 100_000              # pairs of states for each of the two questions and each direction
FIRST = 20_000               # if none of the first ones is on the wrong route, the search ends here
FAR, NEAR = 200, 40          # how many selected states are checked exactly: off the border of vacuum, and at it
EDGE = 2.0**-20              # relative distance to that border under which a state is at it
OPS = {"<": "<", "<=": "<=", ">": ">", ">=": ">=", "==": "==", "!=": "!="}


# ---------------------------------------------------------------- formulas in double

def program(t, conds, out):
    """A Python function of the inputs {name: float}: the values of `out` if all conditions hold, else None. The formulas are those
    of the exact view, in double. ZeroDivisionError, ValueError or OverflowError where a value is missing."""
    lines, have = [], {}

    def need(roots):
        for i in t.reach(exact_view(t, roots)):
            if i in have:
                continue
            op, *a = t.nodes[i]
            x = [have[j] for j in a] if op not in ("num", "var") else a
            have[i] = f"x{i}"
            text = (repr(float(x[0])) if op == "num" else f"env[{x[0]!r}]" if op == "var" else f"{x[0]} {op} {x[1]}" if op in "+-*/" else
                    f"-{x[0]}" if op == "neg" else f"sqrt({x[0]})" if op == "sqrt" else f"pow({x[0]}, {x[1]})" if op == "pow" else
                    f"abs({x[0]})" if op == "fabs" else {"fmin": "min", "fmax": "max"}[op] + f"({x[0]}, {x[1]})")
            lines.append(f"    x{i} = {text}")
        return [have[i] for i in exact_view(t, roots)]

    for c in conds:
        a, b = need(c[1:3])
        lines.append(f"    if not {a} {OPS[c[0]]} {b}: return None")
    values = need(out)
    space = {}
    exec("from math import pow, sqrt\ndef f(env):\n" + "\n".join([*lines, f"    return ({''.join(x + ', ' for x in values)})"]), space)
    return space["f"]


class Route:
    """Which route the code takes: the conditions before the call of the estimator, one program for each different list."""

    def __init__(self, S):
        lists = {tuple(c[:3] for c in p["conds"][:p["at"]]) for p in S["paths"] if p["route"] == "hllc"}
        self.ordinary = [program(S["table"], x, []) for x in sorted(lists, key=repr)]

    def __call__(self, env):
        """Is it the vacuum route?"""
        return all(f(env) is None for f in self.ordinary)


class Speeds:
    """SL, SR of the first reading of the estimator that has a value, as `hunts.borrowed` takes them."""

    def __init__(self, S):
        self.t = S["table"]
        self.all = [list(e["paths"]) for e in S["est"] if e["paths"]]
        self.made = {}

    def of(self, p):
        if id(p) not in self.made:
            self.made[id(p)] = program(self.t, p["conds"], [p["role"]["SL"], p["role"]["SR"]])
        return self.made[id(p)]

    def __call__(self, env):
        for paths in self.all:
            for k, p in enumerate(paths):
                try:
                    x = self.of(p)(env)
                except (ZeroDivisionError, ValueError, OverflowError):
                    continue
                if x is not None:
                    paths.insert(0, paths.pop(k))        # only one path holds, so their order is free: the last one is tried first
                    return x
        return None


# ---------------------------------------------------------------- the candidates

def few(x, bits):
    """x rounded to so many binary digits, so that products of the inputs are still numbers of the C type."""
    m, e = frexp(x)
    return ldexp(round(ldexp(m, bits)), e - bits)


def draw(rnd, g, vacuum):
    """(WL, WR, (uR - uL) / border) as floats whose sound speeds are rational: rho = n m, p = d m a^2 for g = n/d, as in `hunts.gas`.
    The ratio of the densities goes up to 2^12, of the sound speeds to 2^10, so of the pressures to 2^32."""
    R = rnd.random
    n, d = g.numerator, g.denominator
    unit = 1.0 if R() < 0.8 else 2.0 ** -17 if R() < 0.5 else 2.0 ** 10
    m = [(16 + int(16 * R())) / 16 * unit * 2.0 ** int(13 * R() - 6) for _ in "LR"]
    a = [(16 + int(16 * R())) / 16 * 2.0 ** int(11 * R() - 5) for _ in "LR"]
    border = 2 * (a[0] + a[1]) * d / (n - d)
    x, bits = R(), (7, 11, 22)[int(3 * R())]
    if vacuum:
        part = 1.0 if x < 0.1 else 1 + 2.0 ** (24 * R() - 22)                                # from the border to four times it, and once
        part = 2.0 ** (8 * R()) if x > 0.8 else part                                         # more, further out
    elif x < 0.6:
        part = R() if x < 0.3 else 1 - 2.0 ** (-22 * R())                                    # up to the border, and close to it
    else:
        part = -2.0 ** (12 * R() - 6)                                                        # towards each other, weak to very strong
    du = part * border
    shift = (0.0, 0.0, 2 * R() - 1, 8 * R() - 4)[int(4 * R())] * max(a)
    uL = few(-du * (1.5 * R() - 0.25) + shift, 7 if part == 1 else bits)
    uR = uL + du if part == 1 else few(uL + du, bits)
    v = [int(65 * R() - 32) / 16 for _ in "LR"]
    WL, WR = ((n * m[k], (uL, uR)[k], v[k], d * m[k] * a[k] * a[k]) for k in (0, 1))
    return WL, WR, (uR - uL) / border


def select(S, L, vacuum, allowed):
    """The states (WL, WR) whose route differs from the one that the exact condition of vacuum asks for. vacuum: states with a vacuum
    that take the ordinary route; otherwise states without one that take the vacuum route and are in G with the estimator's speeds.
    What was counted is left in L["misrouted"]."""
    count = L.setdefault("misrouted", {}).setdefault("with vacuum" if vacuum else "without vacuum", {})
    count.update(draws=0, candidates=0, wrong=0, chosen=0, off_the_border=0)
    if not any(p["route"] == "vacuum" for p in S["paths"]):
        return
    F, g, axis, near = S["map"]["entry"], float(S["g"]), S["axis"], 0
    rnd, route, speeds = Random(f"misrouted {vacuum}"), Route(S), Speeds(S)
    while count["draws"] < DRAWS and count["off_the_border"] < FAR:
        if count["draws"] == FIRST and not count["wrong"]:
            return
        count["draws"] += 1
        WL, WR, part = draw(rnd, S["g"], vacuum)
        if (part >= 1) != vacuum or not allowed(WL, WR):
            continue
        count["candidates"] += 1
        env = inputs(F, WL, WR, axis, g, 0.0)
        try:
            if route(env) == vacuum:
                continue
        except (ZeroDivisionError, ValueError, OverflowError):
            continue
        count["wrong"] += 1
        edge = abs(part - 1) < EDGE
        if edge and near >= NEAR:
            continue
        if not vacuum:
            ends = speeds(env)
            try:
                if ends is None or not good(WL, WR, *ends):
                    continue
            except ZeroDivisionError:
                continue
        count["chosen"] += 1
        near += edge
        count["off_the_border"] += not edge
        yield WL, WR
