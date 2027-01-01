"""States for the paths of the estimator that random states and ties miss: a scan in du = uR - uL.

An adaptive estimator meets the velocities in its pressure only as du, so at fixed densities and pressures its branches cut
the line of du into pieces. We take uL = 0 (du = uR is then exact) and walk du from strong compression to the vacuum. Where
the path changes between two neighbours we bisect down to adjacent numbers of the C type and also run BESIDE numbers on
either side: with rounding the path may change more than once there, and an equality may be one number wide. The lines are
drawn from a fixed seed: nearly equal pressures, wide ratios, and pressures just below, at and just above every ratio where a
condition without velocities changes. Those are found by bisection on the code's own conditions, so no limit is assumed. Each
line is also run with left and right exchanged. A code may also test a velocity itself, so every change is run again with both
velocities shifted. Between the lines we try single states where both du and pR - pL are of the size of a rounding.

If a path is still missing then, more lines and ties start at the constants of the code: see `constants` and `at_constants`, and
the rule in PROPERTIES.md, "Joining the pieces", (ii-a). They have draws and a number of runs of their own.

If a path is missing even then, `closing` takes gases that collide, with the velocity difference over many scales and shared
between the two sides: a condition on both speeds at once, such as SL > 0 and SR < 0, needs a shift that fits the state.

Each of the three scans ends after RUNS runs, not after some time, so what it hits does not depend on the machine (PROPERTIES.md,
"Searches and the load of the machine"). SECONDS is only a safety stop, and the record says so when it is reached.

A scan proves nothing about a path it does not hit. What it finds goes through the bit for bit comparison like any state.
"""
import math
import random
import struct
from fractions import Fraction as Q

import branches as b
import clock
from cvalues import Irrational, exact, exact_path, nearest
from reading import inputs, plain

BESIDE = 25                                        # numbers on either side of a change
WIDE = 8                                           # ratios of density and pressure go from 2^-WIDE to 2^WIDE
STEPS = 40                                         # of du, between compression and vacuum
SHIFTS = (1.0, -1.0, 6.0, -6.0)
EACH = 2                                           # states kept for a path
CLOSE = 2                                          # numbers between nearly equal pressures
TIES = 800                                         # in a round
QUIET = 15                                         # rounds without a new path before the scan stops
RUNS = 400_000                                     # states given to the estimator in one scan, the same for every file
SECONDS = 1200                                     # the safety stop of one scan, in CPU seconds
SIDE = Q(3, 8), Q(-5, 8)                           # transverse velocities, as in `aimed`
MOST = 8                                           # constants of the code we start at
AT = [(what, how) for what in ("p", "rho", "both") for how in ("at", "near", "both cells")]  # what is put at a constant, and how
FEW = 200                                          # ties there, for each of AT in both cells
SCALES = [i / 2 for i in range(-8, 25)]            # uL - uR of colliding gases is 2^this times the sum of the speeds of sound
PAIRS = 4                                          # densities and pressures in a round of `closing`


class Enough(Exception):
    """The scan has had all its runs."""


def order(x, kind):
    """The place of x among the numbers of its type: neighbours differ by 1."""
    n = struct.unpack("<q", struct.pack("<d", x))[0] if kind == "double" else struct.unpack("<i", struct.pack("<f", x))[0]
    return n if n >= 0 else -(n & (2**63 - 1 if kind == "double" else 2**31 - 1))


def number(n, kind):
    size, letters = (2**63, "<Q<d") if kind == "double" else (2**31, "<I<f")
    return struct.unpack(letters[2:], struct.pack(letters[:2], n if n >= 0 else -n + size))[0]


def tree(paths):
    """The conditions of the paths as a tree: {"c": condition, True: tree, False: tree} or the number of a path."""
    def go(some, k):
        if len(some) == 1 and len(paths[some[0]].conditions) == k:
            return some[0]
        c = paths[some[0]].conditions[k][0]
        if any(paths[i].conditions[k][0] != c for i in some):
            raise ValueError("the paths are not a tree")
        parts = {t: [i for i in some if paths[i].conditions[k][1] == t] for t in (True, False)}
        return {"c": c, **{t: go(x, k + 1) if x else None for t, x in parts.items()}}
    return go(list(range(len(paths))), 0)


def constants(J, r, kind):
    """([number of the C type], [text of one left out]): the positive constants that a condition of the estimator (r), of the
    entry function or of another piece compares with something that has a variable, an input or not. Those of the estimator
    first, then in the order of the code."""
    found, unusable = _constants(J, r, kind)
    return found[:MOST], [f"{x:.9g}" for x in found[MOST:]] + unusable


def _constants(J, r, kind):
    """`constants` before the first MOST are taken: ([all numbers], [text of one that cannot be used])."""
    t, found, left = J["table"], [], []
    others = [x for f, rs in J["pieces"].items() if J["by"][f] != "estimator" for x in rs]
    for paths in (r["paths"], J["entry"]["paths"], *(x["paths"] for x in others)):
        for c in dict.fromkeys(tuple(c[1:]) for p in paths for c in plain(exact_path(t, p))["conds"]):
            for x, y in (c[:2], c[1::-1]):
                if t.variables([y]) or not t.variables([x]):
                    continue
                try:
                    value = exact(t, [y], {})[0]
                    if value > 0:
                        near = nearest(value, kind)
                        found.append(near) if near > 0 else left.append(f"one too small for a {kind} in {c[2]}")
                except (Irrational, ZeroDivisionError, OverflowError) as e:
                    left.append(f"one without a value we can use in {c[2]}: {type(e).__name__}")
    return list(dict.fromkeys(found)), list(dict.fromkeys(left))


class Scan:
    """The estimator of one direction on numbers. found: {path: [states (WL, WR)]}. late: the last scan met its
    safety stop. begun, beyond: how many constants `at_constants` got to, and {constant: how often it was cut short there}."""
    late, begun, beyond = False, 0, {}
    stop = sought = arrives = last = None          # last: `runs` where the scan ends; the two before it: see `at_constants`

    def __init__(self, J, r):
        self.F, self.t, self.axis, self.g = J["m"]["pieces"]["estimator"], J["table"], J["axis"], J["m"]["g"]
        self.paths, self.tree, self.runs, self.found = r["paths"], tree(r["paths"]), 0, {}
        nodes = {i for p in self.paths for i in self.t.reach([*p.out, *(x for c, _ in p.conditions for x in (c.left, c.right))])}
        kinds = {self.t.nodes[i][1]: self.t.nodes[i][-1] for i in nodes if self.t.nodes[i][0] == "var"}
        self.kinds = {n: kinds.get(n, "double") for n in self.F["inputs"]}
        self.kind = "float" if "float" in self.kinds.values() else "double"
        moving = {n for n, x in self.F["inputs"].items() if x.split(".")[-1] not in ("rho", "p")}
        still = {c for p in self.paths for c, _ in p.conditions if not moving & set(self.t.variables([c.left, c.right]))}
        self.still = sorted(still, key=lambda c: (c.line, c.column, c.left, c.right))

    def env(self, L, W, uL, uR):
        """L, W: (rho, p). The numbers are already of the C type where the input is the state itself."""
        got = inputs(self.F, (Q(L[0]), Q(uL), SIDE[0], Q(L[1])), (Q(W[0]), Q(uR), SIDE[1], Q(W[1])), self.axis, self.g, Q(0), {})
        return {n: b.narrow(float(x)) if self.kinds[n] == "float" else float(x) for n, x in got.items()}

    def path(self, L, W, uL, uR):
        """The path taken, kept in `found`. None where C meets inf or NaN."""
        if self.stop and (over := self.stop.over()):
            raise TimeoutError(over)
        if self.runs == self.last:
            raise Enough
        self.runs += 1
        at, memo = self.tree, b.Known()
        try:
            env = self.env(L, W, uL, uR)
            while isinstance(at, dict):
                at = at[b.side(self.t, at["c"], env, memo) in b.TRUE[at["c"].op]]
            if at is not None:
                p = self.paths[at]
                b.numbers(self.t, [x for _, x in p.needs] + p.out, env, memo)
        except (b.NotFinite, OverflowError):
            return None
        if self.sought is not None and at not in self.sought:
            return at
        kept = self.found.get(at, [])
        if len(kept) < EACH:
            state = (Q(L[0]), Q(uL), SIDE[0], Q(L[1])), (Q(W[0]), Q(uR), SIDE[1], Q(W[1]))
            if self.sought is None or self.arrives is None or at in self.arrives(state):
                self.found[at] = [*kept, state]
        return at

    def sides(self, L, W):
        """The sides of the conditions without velocities."""
        env, memo, out = self.env(L, W, 0.0, 0.0), b.Known(), []
        for c in self.still:
            try:
                out.append(b.side(self.t, c, env, memo))
            except b.NotFinite:
                out.append(None)
        return tuple(out)

    def changes(self, f, values):
        """[(last with one value of f, first with the next)] between neighbours of `values`, as places of adjacent numbers."""
        out, seen = [], [(n, f(number(n, self.kind))) for n in sorted(values)]
        todo = [(x, y) for x, y in zip(seen, seen[1:]) if x[1] != y[1]]
        while todo:
            (i, x), (j, y) = todo.pop()
            if j - i == 1:
                out.append((i, j))
                continue
            h = (i + j) // 2
            z = f(number(h, self.kind))
            todo += [(p, q) for p, q in (((i, x), (h, z)), ((h, z), (j, y))) if p[1] != q[1]]
        return sorted(set(out))

    def switches(self, L, W, k):
        """Values of W[k] (0: rho, 1: p) around every change of a condition without velocities."""
        def at(x):
            return self.sides(L, (x, W[1]) if k == 0 else (W[0], x))
        grid = {order(b.narrow(L[k] * 2.0**e), self.kind) for e in range(-12, 13)}
        near = {n for i, j in self.changes(at, grid) for n in (i - 1, i, j, j + 1)}
        return [number(n, self.kind) for n in sorted(near)]

    def sound(self, L, W):
        """The sum of the two speeds of sound."""
        return sum(math.sqrt(float(self.g) * p / rho) for rho, p in (L, W))

    def line(self, L, W, unit=1.0):
        """The scan in du at fixed densities and pressures. unit: of the shifts of both velocities."""
        a = self.sound(L, W)
        fit, eps = (b.narrow, 2.0**-25) if self.kind == "float" else (float, 2.0**-54)
        far, vacuum = -6 * a, 2 * a / float(self.g - 1)
        steps = [far + (vacuum - far) * i / STEPS for i in range(STEPS)] + [s * a * 2.0**-e for s in (1, -1) for e in (6, 12, 20)]
        places = {order(fit(x), self.kind) for x in (0.0, *steps)}
        for i, _ in self.changes(lambda du: self.path(L, W, 0.0, du), places):
            du = number(i, self.kind)
            for n in range(-BESIDE, BESIDE + 1):     # du of any size, and in steps of the rounding of a velocity near a
                self.path(L, W, 0.0, number(i + n, self.kind))
                self.path(L, W, 0.0, fit(du + n * a * eps))
            for c in (fit(unit * x) for x in SHIFTS):
                for up in (0, 1, -1):               # the rounded sum, and its neighbours
                    self.path(L, W, c, number(order(fit(c + du), self.kind) + up, self.kind))

    def ends(self, rng, kind):
        """Random densities and pressures of the two sides."""
        fit, some = b.narrow if self.kind == "float" else float, lambda size: 2.0**rng.uniform(-size, size)
        L = fit(some(3)), fit(some(3))
        W = L[0] if rng.random() < 0.2 else fit(L[0] * some(WIDE)), L[1]
        if kind == "equal":
            return L, (W[0], number(order(L[1], self.kind) + rng.randint(-CLOSE, CLOSE), self.kind))
        near = self.switches(L, W, 1) if kind == "switch" else []
        return L, (W[0], rng.choice(near) if near else fit(L[1] * some(WIDE)))

    def tie(self, rng, two=None):
        """One state with nearly equal pressures and du of the size of a rounding: there every order of the pressures in the
        code can come out either way. two: the densities and pressures, if not drawn here; then half the time both velocities
        are shifted by about the speed of sound, up or down."""
        L, W = two or self.ends(rng, "equal")
        a = self.sound(L, W)
        du = rng.choice((1, -1)) * a * 2.0**(rng.uniform(-3, 1.5) - (24 if self.kind == "float" else 53))
        fit = b.narrow if self.kind == "float" else float
        u = fit(rng.choice((0, 0, 1, -1)) * a) if two else 0.0
        for x, y in ((L, W), (W, L)):
            self.path(x, y, u, fit(u + du))

    def begin(self, seconds, runs):
        """The limits of a scan that begins now."""
        self.asked = RUNS if runs is None else runs
        self.stop, self.last, self.before, self.late = clock.End(seconds), self.runs + self.asked, self.runs, False

    def cut(self, e):
        """Why the scan ended, as a text, when `path` ended it."""
        if isinstance(e, Enough):
            return f"stopped at the {self.asked} runs that each scan has"
        self.late = True
        return f"{e}. This is the safety stop of a scan: what it hit stands, but another run of the judge may hit other paths"

    def run(self, wanted, tried=(), seconds=SECONDS, runs=None, seed=5):
        """Rounds of a line, its mirror image and TIES ties, until every wanted path is hit, QUIET rounds in a row hit no
        new one, or the runs are used up. tried: states found in another direction; they count as runs. What was shown empty
        there is not asked: that is a proof with a time limit."""
        self.begin(seconds, runs)
        rng, quiet = random.Random(seed), 0
        self.lines, wanted = 0, set(wanted)
        self.ended = "every path was hit"
        try:
            for WL, WR in tried:
                self.path((float(WL[0]), float(WL[3])), (float(WR[0]), float(WR[3])), float(WL[1]), float(WR[1]))
            while not wanted <= set(self.found):
                if quiet == QUIET:
                    self.ended = f"{QUIET} rounds hit no new path"
                    break
                before = len(wanted & set(self.found))
                for _ in range(TIES):
                    self.tie(rng)
                L, W = self.ends(rng, ("switch", "wide", "equal")[self.lines // 2 % 3])
                for two in ((L, W), (W, L)):
                    self.line(*two)
                    self.lines += 1
                quiet = 0 if len(wanted & set(self.found)) > before else quiet + 1
        except (TimeoutError, Enough) as e:
            self.ended = self.cut(e)
        return {k: x for k, x in self.found.items() if k in wanted}

    def beside(self, rng, c, what, how):
        """Densities and pressures of the two sides, with what is named (rho, p or both) next to the constant c: c itself, up to
        CLOSE numbers from it, or within a ratio of 2 or much less. how: "both cells"; "tie", in both cells and there up to
        CLOSE numbers from each other, with nearly equal pressures in any case; "near", in one cell, and the other is at an
        ordinary ratio to it or next to a change of a condition without velocities; "at", exactly c in one cell and the other at
        an ordinary ratio. The last has a turn of its own because the entry function may turn away all that is below c, and a
        path may need the smaller pressure not to be above it."""
        fit, digits = (b.narrow, 24) if self.kind == "float" else (float, 53)

        def near():
            if how == "at":
                return c
            size = rng.choice(("next", "ratio", "small"))
            if size == "next":
                return number(order(c, self.kind) + rng.randint(-CLOSE, CLOSE), self.kind)
            return fit(c * 2.0**(rng.uniform(-1, 1) if size == "ratio" else rng.choice((1, -1)) * 2.0**-rng.uniform(0, digits)))
        L, W = (list(x) for x in self.ends(rng, "equal" if how == "tie" else "wide"))
        put = {"rho": (0,), "p": (1,), "both": (0, 1)}[what]
        for k in put:
            L[k] = near()
            if how == "tie":
                W[k] = number(order(L[k], self.kind) + rng.randint(-CLOSE, CLOSE), self.kind)
            else:
                W[k] = near() if how == "both cells" else fit(L[k] * 2.0**rng.uniform(-WIDE, WIDE))
        if how == "near" and rng.random() < 0.5:
            k = put[-1]
            W[k] = rng.choice(self.switches(tuple(L), tuple(W), k) or [W[k]])
        return tuple(L), tuple(W)

    def at_constants(self, some, sought, arrives=None, seconds=SECONDS, runs=None, seed=6):
        """The scan at the constants `some`, for the paths `sought`: turns over all constants. For each of them and each of
        AT a line and its mirror image, and FEW ties if both cells are near it. Until every path is hit, QUIET turns in a row
        hit no new one, or the runs are used up. The shifts of both velocities are in units of the speed of sound, which may be
        far from 1 here: next to a much larger velocity a small du is lost in the rounding. arrives: the paths of the estimator
        that the entry function really gets to with a state; one that it turns away before is not kept. Returns what is hit and
        what was done."""
        self.begin(seconds, runs)
        self.found, self.sought, self.arrives = {}, set(sought), arrives
        rng, lines, quiet, begun = random.Random(seed), 0, 0, 0
        self.begun, self.beyond = 0, {}
        beyond = self.beyond
        self.ended = "every path was hit"
        try:
            while quiet < QUIET and not self.sought <= set(self.found):
                before = len(self.found)
                for n, c in enumerate(some):
                    self.begun = begun = max(begun, n + 1)
                    for what, how in AT:
                        try:
                            for _ in range(FEW if how == "both cells" else 0):
                                self.tie(rng, self.beside(rng, c, what, "tie"))
                            L, W = self.beside(rng, c, what, how)
                            for two in ((L, W), (W, L)):
                                self.line(*two, unit=self.sound(L, W))
                                lines += 1
                        except (OverflowError, ValueError, ZeroDivisionError):
                            beyond[c] = beyond.get(c, 0) + 1    # a number too large or too small for the C type
                        if self.sought <= set(self.found):
                            break
                    if self.sought <= set(self.found):
                        break
                quiet = 0 if len(self.found) > before else quiet + 1
            if not self.sought <= set(self.found):
                self.ended = f"{QUIET} turns hit no new path"
        except (TimeoutError, Enough) as e:
            self.ended = self.cut(e)
        said = f"{len(self.found)} of {len(self.sought)} paths still sought hit on {lines} lines, {self.runs - self.before} runs: {self.ended}"
        if begun < len(some):
            said += f"; not begun: {', '.join(f'{x:.9g}' for x in some[begun:])}"
        if beyond:
            said += "; cut short because a number left the range of the C type: " + ", ".join(f"{n} times at {x:.9g}" for x, n in beyond.items())
        return self.found, said

    def collide(self, L, W, share):
        """The gases collide: uL - uR = N over many scales, uL = share N. Where the path changes we bisect."""
        fit, a = b.narrow if self.kind == "float" else float, self.sound(L, W)
        self.changes(lambda N: self.path(L, W, fit(share * N), fit((share - 1) * N)), {order(fit(a * 2.0**e), self.kind) for e in SCALES})

    def closing(self, sought, arrives=None, seconds=SECONDS, runs=None, seed=7):
        """The scan with colliding gases, for the paths `sought`: rounds of PAIRS densities and pressures, each also mirrored, and
        for each three ways to share uL - uR: by the speeds of sound, in halves, and at random. Until every path is hit, QUIET
        rounds in a row hit no new one, or the runs are used up. arrives and what is returned: as in `at_constants`."""
        self.begin(seconds, runs)
        self.found, self.sought, self.arrives = {}, set(sought), arrives
        rng, pairs, quiet = random.Random(seed), 0, 0
        self.ended = "every path was hit"
        try:
            while not self.sought <= set(self.found):
                if quiet == QUIET:
                    self.ended = f"{QUIET} rounds hit no new path"
                    break
                before = len(self.found)
                for _ in range(PAIRS):
                    L, W = self.ends(rng, ("switch", "wide", "equal")[pairs % 3])
                    pairs += 1
                    for x, y in ((L, W), (W, L)):
                        for share in (self.sound(x, x) / (2 * self.sound(x, y)), 0.5, rng.random()):
                            self.collide(x, y, share)
                quiet = 0 if len(self.found) > before else quiet + 1
        except (TimeoutError, Enough) as e:
            self.ended = self.cut(e)
        return self.found, (f"{len(self.found)} of {len(self.sought)} paths still sought hit with {pairs} pairs of gases, "
                            f"{self.runs - self.before} runs: {self.ended}")


def states(J, r, wanted, tried=(), seconds=SECONDS, arrives=None, notes=None, runs=None):
    """({path: [(WL, WR)]} for the wanted paths of the estimator that were hit, what was done). arrives: see `at_constants`,
    which goes on for the paths that no state of the first scan gets to through the entry function. `closing` goes on for those
    that are left after that.

    notes: a list that gets one entry for each scan, in this order: from random states, at the constants of the code, with colliding gases. "ran":
    False if it could not begin, and "error" says why. "stopped at time limit": it met its safety stop, and "hits repeat"
    is then False; "stopped at constant limit": the code has more than MOST constants. The rest is what it did and what was left out."""
    def note(name, sought, found, s=None, over=False, **more):
        if notes is not None:
            did = {"runs asked for": s.asked, "runs done": s.runs - s.before, "ended": s.ended, "hits repeat": not s.late} if s else {}
            notes.append({"scan": name, "ran": s is not None, "stopped at time limit": s is not None and s.late, "stopped at constant limit": over,
                          "time limit in seconds": seconds, "paths sought": sorted(sought), "paths not hit": sorted(set(sought) - set(found)), **did, **more})
    try:
        s = Scan(J, r)
    except (ValueError, KeyError) as e:
        note("random states", wanted, (), error=f"{type(e).__name__}: {e}")
        return {}, f"no scan: {type(e).__name__}: {e}"
    found = s.run(wanted, tried, seconds, runs)
    note("random states", wanted, found, s)
    said = f"{len(found)} of {len(wanted)} paths hit on {s.lines} lines, {s.runs} runs: {s.ended}"
    sought = {k for k in set(wanted) if not any(arrives is None or k in arrives(x) for x in found.get(k, ()))}
    if not sought:
        return found, said
    some, left = constants(J, r, s.kind)
    every, unusable = _constants(J, r, s.kind)
    about = {"over": len(every) > MOST, "constants used": some, "constants left out": every[MOST:], "constants that cannot be used": unusable}
    if some:
        more, what = s.at_constants(some, sought, arrives, seconds, runs)
        note("constants of the code", sought, more, s, **about, **{"constants not begun": some[s.begun:], "constants cut short": sorted(s.beyond)})
        found = {k: found.get(k, []) + more.get(k, []) for k in sorted({*found, *more})}
        said += f"; then at the constants {', '.join(f'{x:.9g}' for x in some)} of the code: {what}"
        sought -= set(more)
    elif left:
        note("constants of the code", sought, (), error="no constant that can be used", **about)
    if sought:
        more, what = s.closing(sought, arrives, seconds, runs)
        note("colliding gases", sought, more, s)
        found = {k: found.get(k, []) + more.get(k, []) for k in sorted({*found, *more})}
        said += f"; then with colliding gases: {what}"
    if left:
        said += f"; constants left out: {', '.join(left)}"
    return found, said
