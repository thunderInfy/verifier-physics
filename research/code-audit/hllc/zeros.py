"""Exact zeros of the divisors on the path in use, from the code's own formulas (PROPERTIES.md, H13, 31 December 2026).

`states(S)` solves "divisor = 0" on small families of states with one unknown, the left pressure. The search runs in double and
only gives guesses. `exact` decides: the exact view of the formula is 0 there (surds.py), and every input is a float without rounding.
What the compiled C does at such a state is for rule 6 to say (`hunts.at`, `speeds.judge_division`). Finding none proves nothing.
"""
import math
from fractions import Fraction as Q
from itertools import product

import clock
import ieee
import surds
import textbook
import witness
from cvalues import Irrational, exact_view, narrow
from gate import whole
from reading import inputs
from textbook import T

GRID = [2.0 ** (k / 2) for k in range(-20, 21)]
SMALL = 4096                                                     # the largest denominator of a pressure that is recognised
CLOSE = 1e-9                                                     # how near the guess is to that fraction
SCALES = [(r, s) for r in (1, 3, 5, 7) for s in range(1, 16, 2)][1:]    # rho r^2, p r^2 s^2, u s: 31 tries for a state
NOTHING = Q(1, 10**40)                                           # of the size of its terms: the textbook's 60 digits show a 0
OPS = {"<": lambda a, b: a < b, "<=": lambda a, b: a <= b, ">": lambda a, b: a > b, ">=": lambda a, b: a >= b,
       "==": lambda a, b: a == b, "!=": lambda a, b: a != b}
DO = {"+": lambda x, y: x + y, "-": lambda x, y: x - y, "*": lambda x, y: x * y, "/": lambda x, y: x / y, "neg": lambda x: -x,
      "sqrt": math.sqrt, "pow": math.pow, "fabs": abs, "fmin": min, "fmax": max}


def families():
    """p -> (WL, WR), one for each choice of the rest."""
    def family(r, q, u, v):
        return lambda p: ((Q(1), u[0], v[0], p), (r, u[1], v[1], q * p))
    sides = [(Q(1), Q(1)), (Q(4), Q(1)), (Q(1, 4), Q(1)), *product((Q(1), Q(4), Q(1, 4)), (Q(4), Q(1, 4)))]
    speeds = [(c - s, c + s) for s in (Q(1), Q(-1)) for c in (Q(0), Q(1, 2))]
    return [family(r, q, u, v) for (r, q), u, v in product(sides, speeds, ((Q(0), Q(0)), (Q(-1, 4), Q(3, 4))))]


class Double:
    """The exact view in double. The steps to each node are listed once, since a search asks for the same ones very often."""
    def __init__(self, t):
        self.t, self.steps = t, {}

    def value(self, n, env, memo):
        """ZeroDivisionError, ValueError or OverflowError where the formula has no value."""
        if n not in self.steps:
            i = exact_view(self.t, [n])[0]
            self.steps[n] = i, [(j, *self.t.nodes[j]) for j in self.t.reach([i])]
        i, steps = self.steps[n]
        if i not in memo:
            for j, op, *a in steps:
                if j not in memo:
                    memo[j] = float(a[0]) if op == "num" else env[a[0]] if op == "var" else DO[op](*[memo[k] for k in a])
        return memo[i]

    def holds(self, conds, env, memo):
        for c in conds:                                          # paths share most of their conditions: each is asked once a state
            if c[:3] not in memo:
                memo[c[:3]] = OPS[c[0]](self.value(c[1], env, memo), self.value(c[2], env, memo))
            if not memo[c[:3]]:
                return False
        return True

    def divisors(self, needs, env, memo, out, mark):
        for kind, n in needs:
            if kind == "nonzero":
                out[mark, n] = x = self.value(n, env, memo)
                if x == 0:
                    raise ZeroDivisionError


def divisors(S, WL, WR):
    """{(piece, node): value in double} of the divisors on the path in use, up to the first that is 0."""
    D, out, memo = S.setdefault("in double", Double(S["table"])), {}, {}
    env = {n: float(x) for n, x in inputs(S["map"]["entry"], WL, WR, S["axis"], S["g"], Q(0)).items()}
    after = {}                                                   # estimator -> what is known after its call, or None
    try:
        for p in S["paths"]:
            if not D.holds(p["conds"][:p["at"]], env, memo):
                continue
            given, mine = env, memo
            if p["route"] == "hllc":
                if p["est"] not in after:
                    q = next((q for q in S["est"][p["est"]]["paths"] or [] if D.holds(q["conds"], env, memo)), None)
                    if q is None:
                        return out
                    D.divisors(q["needs"], env, memo, out, ("estimator", p["est"], q["k"]))
                    after[p["est"]] = {**env}, {k: x for k, x in memo.items()}, q
                given, mine, q = after[p["est"]]
                for role, x in p["symbols"].items():
                    given[S["table"].nodes[x][1]] = mine[x] = D.value(q["role"][role], env, memo)
            if D.holds(p["conds"][p["at"]:], given, mine):
                D.divisors(p["needs"], given, mine, out, ("entry", p["k"]))
                return out
    except (ZeroDivisionError, ValueError, OverflowError):
        pass
    return out


def _guesses(S, family):
    """Pressures where a divisor is 0 in double or changes its sign between two neighbours, found by halving."""
    rows = [(p, divisors(S, *family(p))) for p in GRID]
    for p, x in rows:
        if 0 in x.values():
            yield p
    for (a, x), (b, y) in zip(rows, rows[1:]):
        for n in x:
            if n in y and x[n] * y[n] < 0:
                lo, hi, below = a, b, x[n] < 0
                for _ in range(60):
                    mid = (lo + hi) / 2
                    z = divisors(S, *family(mid)).get(n)
                    if z is None:
                        break                                    # another path begins in between
                    if z == 0:
                        lo = hi = mid
                        break
                    lo, hi = (mid, hi) if (z < 0) == below else (lo, mid)
                yield (lo + hi) / 2


def odd(n):
    while n % 2 == 0:
        n //= 2
    return n


def exact(S, WL, WR):
    """The exact view of a divisor on the path in use is 0 at this state, and its inputs are floats without rounding."""
    t, env = S["table"], inputs(S["map"]["entry"], WL, WR, S["axis"], S["g"], Q(0))
    if any(role != "gamma" and narrow(float(env[n])) != env[n] for n, role in S["map"]["entry"]["inputs"].items() if n in env):
        return False

    def holds(conds, val):
        return surds.holds(t, conds, env, val)

    def zero(needs, val):
        return any(kind == "nonzero" and surds.values(t, [n], env, val) == [{}] for kind, n in needs)
    try:
        val = {}
        for p in S["paths"]:
            if not holds(p["conds"][:p["at"]], val):
                continue
            mine = val
            if p["route"] == "hllc":
                q = next((q for q in S["est"][p["est"]]["paths"] or [] if holds(q["conds"], val)), None)
                if q is None:
                    return False
                if zero(q["needs"], val):
                    return True
                mine = dict(val)
                for role, x in p["symbols"].items():
                    mine[x] = surds.values(t, [q["role"][role]], env, val)[0]
            if holds(p["conds"][p["at"]:], mine):
                return zero(p["needs"], mine)
    except ZeroDivisionError:                                    # `surds` raises it only for a divisor that is exactly 0
        return True
    except (Irrational, ValueError, OverflowError):
        pass
    return False


def states(S):
    """[(WL, WR)], each once: exact zeros of a divisor on the path in use. One search for all who ask with this S, see `_search`."""
    if "zeros" not in S:
        _search(S)
    return sorted(S["zeros"], key=lambda x: x[0][2] != x[1][2])          # first those that `gap` can say something about


def _search(S):
    """Fills S["zeros"] state by state, so that a stop loses none. S["zeros stopped"]: why the search ended early, or None. It is
    not begun again after a stop: `states` then gives what there is."""
    found = S["zeros"] = []
    S |= {"tries": 0, "hits": 0, "zeros stopped": "it did not end"}
    try:
        for family in families() if S["paths"] else ():
            for p in _guesses(S, family):
                near = Q(p).limit_denominator(SMALL)
                if near <= 0 or abs(near - Q(p)) > CLOSE * near:
                    continue
                m = odd(near.denominator)
                for m in dict.fromkeys((m, m * m)):              # the square keeps a rational root of the density rational
                    WL, WR = ((W[0] * m, *W[1:3], W[3] * m) for W in family(near))
                    if (WL, WR) in found:
                        break
                    if exact(S, WL, WR):
                        found.append((WL, WR))
                        break
        for x in relatives(S, list(found)):
            if x not in found:
                found.append(x)
        S["zeros stopped"] = None
    except Exception as e:
        S["zeros stopped"] = clock.stopped(e) or str(e) or type(e).__name__
        raise


KEPT = "zeros", "tries", "hits", "zeros stopped"                         # what another reading of the same direction can take over


def stopped(S):
    """A sentence if the search was stopped, else an empty text."""
    why = S.get("zeros stopped")
    return f"The search for exact zeros was stopped ({why}): of its states, only the {len(S['zeros'])} found before that are used" if why else ""


# the same zeros in floats ----------------------------------------------------------------------------------------------
def in_floats(S, WL, WR):
    """[(divisor, quotient by it)] of our rounded reading, for the divisors on its path that are exactly 0 over the reals. None
    if there is no such reading. The quotient is the largest one, None if nothing is divided by this node directly."""
    t, raw = S["table"], S["raw"]
    if "rounded" not in S:
        P = {S["map"]["pieces"][n]["function"]: [r] for n, r in raw.items() if n != "entry"}
        S["rounded"] = whole(t, raw["entry"], P)[0] if "entry" in raw else None
    if S["rounded"] is None:
        return None
    env, memo, val, out = inputs(S["map"]["entry"], WL, WR, S["axis"], S["g"], Q(0)), {}, {}, []
    reading = ieee.carry(t, S["rounded"], env)
    if len(reading.ways) != 1:                                   # not one path, or fmin or fmax of +0 and -0 decides
        return None
    p = S["rounded"][reading.ways[0][0]]
    ieee.values(t, [n for _, n in p.needs] + p.out, env, memo)
    for n in dict.fromkeys(n for kind, n in p.needs if kind == "nonzero"):
        try:
            if surds.values(t, [n], env, val) != [{}]:
                continue
        except (ZeroDivisionError, ValueError, Irrational):      # it has no value itself, or is not decided
            continue
        by = [memo[i] for i in t.reach([x for _, x in p.needs] + p.out) if t.nodes[i][0] in ("/", "/f") and t.nodes[i][2] == n]
        out.append((memo[n], max(by, key=abs, default=None)))
    return out


def missed(S, WL, WR):
    """The first (divisor, quotient) of `in_floats` if no divisor that is 0 over the reals is 0 in floats; else None."""
    got = in_floats(S, WL, WR)
    return got[0] if got and all(x != 0 for x, _ in got) else None


def relatives(S, found):
    """For each state whose zero the rounded reading misses, the first scaled one where it does not ("Zeros that floats miss")."""
    S["tries"] = S["hits"] = 0
    for WL, WR in found:
        if not missed(S, WL, WR):
            continue
        for r, s in SCALES:
            S["tries"] += 1
            new = tuple((W[0] * r**2, W[1] * s, W[2] * s, W[3] * (r * s) ** 2) for W in (WL, WR))
            if any(x == 0 for x, _ in in_floats(S, *new) or ()) and exact(S, *new):
                S["hits"] += 1
                yield new
                break


# the textbook at such a state ------------------------------------------------------------------------------------------
def _pair(found):
    return found["base"].outer if found and found.get("pair") and found.get("clipped") else (found or {}).get("pair")


def gap(found, WL, WR, g):
    """Has the textbook formula of the matched estimate no value there? None: no estimate was matched, or it has a value but the
    transverse velocities differ, which our textbook speeds do not see (they take vL = vR). found: the row of (ii-d)."""
    pair = _pair(found)
    if not pair:
        return None
    try:
        SL, SR = pair(*((W[0], W[1], W[3], textbook.root(g * W[3] / W[0], 1, 2)) for W in (WL, WR)), g)
        mL, mR = WL[0] * (SL - WL[1]), WR[0] * (SR - WR[1])
        if abs(mL - mR) <= NOTHING * (WL[0] * (abs(SL) + abs(WL[1])) + WR[0] * (abs(SR) + abs(WR[1]))):
            return True
        name = T.region(SL, T.sstar(WL, WR, SL, SR), SR)          # behind a wave the energy divides by its mass flux
        S, W = (SL, WL) if name == "L*" else (SR, WR)
        if len(name) == 2 and abs(S - W[1]) <= NOTHING * (abs(S) + abs(W[1])):
            return True
        T.F(WL, WR, SL, SR, g)
    except (ZeroDivisionError, ValueError):
        return True
    return None if WL[2] != WR[2] else False


def class_of(found, WL, WR, g):
    """The class of a witness without a value at this state (PROPERTIES.md, "Exact zeros: the class and the order of a witness")."""
    gone = gap(found, WL, WR, g)
    return witness.GAP if gone else witness.NOT_COMPARED if gone is None and _pair(found) else witness.ORDINARY


def of_the_textbook(found, WL, WR, g):
    """What the textbook formula of the matched estimate gives there, in words."""
    gone = gap(found, WL, WR, g)
    if gone is None and _pair(found):
        return (f"not compared with the textbook: our textbook formula of \"{found['base'].name}\" is written for equal transverse "
                "velocities, so it does not say whether the estimate itself has a value at this state")
    if gone is None:
        return "no accepted estimate matched the code's speeds, so there is no textbook formula to compare with at this state"
    name = f"the textbook formula of \"{found['base'].name}\""
    return (f"{name} has no value at this state either: the estimate itself has this gap, it is not a mistake in the coding" if gone
            else f"{name} has a value at this state: the code does not follow it there")
