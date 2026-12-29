"""States for the paths of the estimator that random states and ties miss: a scan in du = uR - uL.

An adaptive estimator meets the velocities in its pressure only as du, so at fixed densities and pressures its branches cut
the line of du into pieces. We take uL = 0 (du = uR is then exact) and walk du from strong compression to the vacuum. Where
the path changes between two neighbours we bisect down to adjacent numbers of the C type and also run BESIDE numbers on
either side: with rounding the path may change more than once there, and an equality may be one number wide. The lines are
drawn from a fixed seed: nearly equal pressures, wide ratios, and pressures just below, at and just above every ratio where a
condition without velocities changes. Those are found by bisection on the code's own conditions, so no limit is assumed. Each
line is also run with left and right exchanged. A code may also test a velocity itself, so every change is run again with both
velocities shifted. Between the lines we try single states where both du and pR - pL are of the size of a rounding.

A scan proves nothing about a path it does not hit. What it finds goes through the bit for bit comparison like any state.
"""
import math
import random
import struct
import time
from fractions import Fraction as Q

import branches as b
from reading import inputs

BESIDE = 25                                        # numbers on either side of a change
WIDE = 8                                           # ratios of density and pressure go from 2^-WIDE to 2^WIDE
STEPS = 40                                         # of du, between compression and vacuum
SHIFTS = (1.0, -1.0, 6.0, -6.0)
EACH = 2                                           # states kept for a path
CLOSE = 2                                          # numbers between nearly equal pressures
TIES = 800                                         # in a round
QUIET = 15                                         # rounds without a new path before the scan stops
SECONDS = 120                                      # for one direction
SIDE = Q(3, 8), Q(-5, 8)                           # transverse velocities, as in `aimed`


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


class Scan:
    """The estimator of one direction on numbers. found: {path: [states (WL, WR)]}."""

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
        self.stop = math.inf

    def env(self, L, W, uL, uR):
        """L, W: (rho, p). The numbers are already of the C type where the input is the state itself."""
        got = inputs(self.F, (Q(L[0]), Q(uL), SIDE[0], Q(L[1])), (Q(W[0]), Q(uR), SIDE[1], Q(W[1])), self.axis, self.g, Q(0), {})
        return {n: b.narrow(float(x)) if self.kinds[n] == "float" else float(x) for n, x in got.items()}

    def path(self, L, W, uL, uR):
        """The path taken, kept in `found`. None where C meets inf or NaN."""
        if time.monotonic() > self.stop:
            raise TimeoutError
        self.runs += 1
        at, memo = self.tree, {}
        try:
            env = self.env(L, W, uL, uR)
            while isinstance(at, dict):
                at = at[b.side(self.t, at["c"], env, memo) in b.TRUE[at["c"].op]]
            if at is not None:
                p = self.paths[at]
                b.numbers(self.t, [x for _, x in p.needs] + p.out, env, memo)
        except (b.NotFinite, OverflowError):
            return None
        kept = self.found.setdefault(at, [])
        if len(kept) < EACH:
            kept.append(((Q(L[0]), Q(uL), SIDE[0], Q(L[1])), (Q(W[0]), Q(uR), SIDE[1], Q(W[1]))))
        return at

    def sides(self, L, W):
        """The sides of the conditions without velocities."""
        env, memo, out = self.env(L, W, 0.0, 0.0), {}, []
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

    def line(self, L, W):
        """The scan in du at fixed densities and pressures."""
        a = sum(math.sqrt(float(self.g) * p / rho) for rho, p in (L, W))
        fit, eps = (b.narrow, 2.0**-25) if self.kind == "float" else (float, 2.0**-54)
        far, vacuum = -6 * a, 2 * a / float(self.g - 1)
        steps = [far + (vacuum - far) * i / STEPS for i in range(STEPS)] + [s * a * 2.0**-e for s in (1, -1) for e in (6, 12, 20)]
        places = {order(fit(x), self.kind) for x in (0.0, *steps)}
        for i, _ in self.changes(lambda du: self.path(L, W, 0.0, du), places):
            du = number(i, self.kind)
            for n in range(-BESIDE, BESIDE + 1):     # du of any size, and in steps of the rounding of a velocity near a
                self.path(L, W, 0.0, number(i + n, self.kind))
                self.path(L, W, 0.0, fit(du + n * a * eps))
            for c in SHIFTS:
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

    def tie(self, rng):
        """One state with nearly equal pressures and du of the size of a rounding: there every order of the pressures in the
        code can come out either way."""
        L, W = self.ends(rng, "equal")
        a = sum(math.sqrt(float(self.g) * p / rho) for rho, p in (L, W))
        du = rng.choice((1, -1)) * a * 2.0**(rng.uniform(-3, 1.5) - (24 if self.kind == "float" else 53))
        for two in ((L, W), (W, L)):
            self.path(*two, 0.0, b.narrow(du) if self.kind == "float" else du)

    def run(self, wanted, tried=(), proved=(), seconds=SECONDS, seed=5):
        """Rounds of a line, its mirror image and TIES ties, until every wanted path is hit, QUIET rounds in a row hit no
        new one, or the time is over. tried: states found in another direction. proved: wanted paths shown empty there; we do
        not go on for these alone."""
        self.stop, rng, quiet = time.monotonic() + seconds, random.Random(seed), 0
        self.lines, wanted, need = 0, set(wanted), set(wanted) - set(proved)
        self.ended = "every path was hit" + (" or shown empty before" if proved else "")
        try:
            for WL, WR in tried:
                self.path((float(WL[0]), float(WL[3])), (float(WR[0]), float(WR[3])), float(WL[1]), float(WR[1]))
            while not need <= set(self.found):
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
        except TimeoutError:
            self.ended = f"the time limit of {seconds} s was reached"
        return {k: x for k, x in self.found.items() if k in wanted}


def states(J, r, wanted, tried=(), proved=(), seconds=SECONDS):
    """({path: [(WL, WR)]} for the wanted paths of the estimator that were hit, what was done)."""
    try:
        s = Scan(J, r)
    except (ValueError, KeyError) as e:
        return {}, f"no scan: {type(e).__name__}: {e}"
    found = s.run(wanted, tried, proved, seconds)
    return found, f"{len(found)} of {len(wanted)} paths hit on {s.lines} lines, {s.runs} runs: {s.ended}"
