#!/usr/bin/env python3
"""The identities ROE_BOUND.md relies on, checked in exact arithmetic (standard library only).

  python3 roe_identities.py        prints one line for each fact; exit code 0 if all of them hold

The formulas for the slacks, the wave speeds and the flux are written by hand below, in the symbols
  B = sqrt(g), A = sqrt(h2), u = |v2|, T, a = sqrt(h_j), v = |v_j|, q with q^2 = 2(A^2 + a^2)
(j is the neighbour, v_i = m_i/h_i).  They are compared with the sign cases that
derive_bound_repaired.py builds from problem.json.  The polynomial arithmetic, the walk over the outer
cells and the failing case use none of that program's code.
"""
import importlib.util
import itertools
import json
import pathlib
import sys
from fractions import Fraction as Fr

HERE = pathlib.Path(__file__).resolve().parent
NAMES = ("B", "A", "u", "T", "a", "v", "q")
UNITS = [[1, 0, 1, 1, 0, 1], [0, 1, 1, 1, 1, 1]]      # scaling by sqrt(g), scaling by sqrt(h2)


# ------------------------------------------------------------------ polynomials in NAMES
class Poly:
    def __init__(self, c=()):
        self.c = {k: Fr(x) for k, x in dict(c).items() if x}

    @staticmethod
    def of(x):
        return x if isinstance(x, Poly) else Poly({(0,) * 7: x})

    def __add__(self, o):
        r = dict(self.c)
        for k, x in Poly.of(o).c.items():
            r[k] = r.get(k, 0) + x
        return Poly(r)

    def __mul__(self, o):
        r = {}
        for (k, x), (l, y) in itertools.product(self.c.items(), Poly.of(o).c.items()):
            m = tuple(i + j for i, j in zip(k, l))
            r[m] = r.get(m, 0) + x * y
        return Poly(r)

    __radd__, __rmul__ = __add__, __mul__

    def __neg__(self):
        return self * -1

    def __sub__(self, o):
        return self + -Poly.of(o)

    def reduced(self):
        """with q^2 replaced by 2(A^2 + a^2) until q has degree at most 1"""
        p = self
        while any(k[6] > 1 for k in p.c):
            r = Poly()
            for k, x in p.c.items():
                t = Poly({k: x})
                r = r + (Poly({k[:6] + (k[6] - 2,): x}) * Q2 if k[6] > 1 else t)
            p = r
        return p

    def primitive(self):
        """up to a positive number and a monomial"""
        low = [min(k[i] for k in self.c) for i in range(7)]
        lead = abs(self.c[max(self.c)])
        return {tuple(i - j for i, j in zip(k, low)): x / lead for k, x in self.c.items()}

    def degree(self, w):
        """the weighted degree (None if not homogeneous); q has half the degree of q^2"""
        wq = Fr(2 * w[1], 2)
        d = {sum(i * j for i, j in zip(k, w)) + k[6] * wq for k in self.c}
        return d.pop() if len(d) == 1 else None

    def normalised(self):
        """A = B = 1"""
        r = {}
        for k, x in self.c.items():
            k = (0, 0) + k[2:]
            r[k] = r.get(k, 0) + x
        return Poly(r)


B, A, u, T, a, v, q = [Poly({tuple(int(i == j) for j in range(7)): 1}) for i in range(7)]
Q2 = 2 * (A * A + a * a)


def need(ok, what):
    if not ok:
        raise SystemExit("FAILED: " + what)


# ------------------------------------------------------------------ the sign cases of the program
def convert(p):
    need(all(not any(k[7:]) for k in p), "only one root occurs")
    return Poly({k[:7]: x for k, x in p.items()})


def check_cases(program, problem, cert):
    chart = program.Chart(program.Problem(problem), cert["lower"]["chart"])
    need(chart.w == UNITS and chart.norm == [0, 1], "the certificate's weights are the two of ROE_BOUND.md")
    total, impossible, per_group = 0, 0, {}
    for sigma, side, tau in itertools.product((1, -1), "RL", (1, -1)):
        U, V = sigma * u, tau * v
        b = 2 * (A + a)
        w = {s: 2 * (A * U + a * V) + s * (A + a) * B * q for s in (1, -1)}
        centre, near = (A, U), (a, V)
        (aL, VL), (aR, VR) = (centre, near) if side == "R" else (near, centre)
        slacks = [T - B * A - U, T - B * A + U, T - B * a - V, T - B * a + V, 2 * B * (aL + aR) + VL - VR]
        mL, dm, dh = aL * aL * VL, aR * aR * VR - aL * aL * VL, aR * aR - aL * aL
        cases = program.enum_cases(chart, side, {2: sigma, 5: tau})
        seen = set()
        for c in cases:
            need([convert(R).c for R in c.rads] in ([], [Q2.c]), "the only root is q")
            cons = [convert(p) for p in c.cons]
            need([p.primitive() for p in cons[:5]] == [p.primitive() for p in slacks] and c.nadm == 5,
                 "the first five constraints are the slacks")
            # the sign of each wave speed: by its coefficients, or chosen by the case
            sign = {}
            for s in (1, -1):
                x = set(1 if y > 0 else -1 for y in w[s].c.values())
                if len(x) == 1:
                    sign[s] = x.pop()
            for p in cons[5:]:
                hit = [(s, e) for s in (1, -1) for e in (1, -1) if (e * w[s]).primitive() == p.primitive()]
                need(len(hit) == 1 and hit[0][0] not in sign, "a sign choice is a choice for one wave speed")
                sign[hit[0][0]] = hit[0][1]
            need(set(sign) == {1, -1}, "both wave speeds have a sign")
            seen.add((sign[-1], sign[1]))
            impossible += sign[-1] > 0 > sign[1]
            # N/KD = F/K2 with F the flux in the hand-written form, modulo q^2 = 2(A^2 + a^2)
            jump = Poly()
            if sign[-1] < 0:
                jump = jump + w[-1] * (w[1] * dh - b * dm)
            if sign[1] < 0:
                jump = jump + w[1] * (b * dm - w[-1] * dh)
            N, KD, den = convert(c.N), convert(c.KD), b * b * B * q
            need(not (N * A * A * den - KD * (mL * den + jump)).reduced().c, "flux identity")
            one = KD.normalised().primitive()
            need(one in (Poly.of(1).c, ((1 + a) * q).primitive()) and min(KD.c.values()) > 0,
                 "KD is positive: 1 or b q up to a positive number")
            for W in UNITS:
                need(None not in [p.degree(W) for p in cons + [KD]], "homogeneous for both scalings")
                need(N.degree(W) == KD.degree(W) + 1, "N/KD scales like T")
            total += 1
        need(len(seen) == len(cases) == (2 if sigma == tau else 4), "2 cases for equal signs, 4 for opposite signs")
        per_group[sigma] = per_group.get(sigma, 0) + len(cases)
    need(total == 24 and set(per_group.values()) == {12}, "12 cases for each sign of v2")
    need([Q2.degree(W) for W in UNITS] == [0, 2], "weighted degrees of q^2")
    print("sign cases: %d, 12 for each sign of v2; %d of them have w- > 0 > w+ (empty)" % (total, impossible))
    print("flux identity: holds in all %d cases; KD is 1 or a positive multiple of b*q" % total)
    print("scaling: every constraint homogeneous, N/KD of the degree of T, q^2 of degrees 0 and 2")


# ------------------------------------------------------------------ the outer cells
def check_outer(cert):
    """rays are (z, u, T); the slacks of cell 2 are T - z - sigma u (index 0) and T - z + sigma u (index 1)"""
    lower, kept, kinds = cert["lower"], 0, {"p": 0, "excluded": 0, "m": 0}
    dropped = []
    need(len(lower["outer"]) == 2, "one tree for each sign of v2")
    for sigma, tokens in zip((1, -1), lower["outer"]):
        stack = [[(1, 0, 0), (0, 1, 0), (0, 0, 1)]]
        for t in tokens:
            rays = stack.pop()
            if isinstance(t, dict):
                kept += 1
                for x in itertools.chain(*t["trees"]):
                    if x == "p" or isinstance(x, int):
                        kinds["p" if x == "p" else "excluded"] += 1
                    elif x[0] == "m":
                        kinds["m"] += 1
            elif isinstance(t, int):
                need(t in (0, 1), "a dropped cell names a slack of cell 2")
                s = sigma if t == 0 else -sigma
                val = [T_ - z - s * u_ for z, u_, T_ in rays]
                need(max(val) <= 0 and min(val) < 0, "the slack is negative inside the dropped cell")
                dropped.append((sigma, t, rays, val))
            else:
                i, j, r, s = t
                need(i != j and r > 0 and s > 0, "a split is a positive combination")
                new = tuple(r * x + s * y for x, y in zip(rays[i], rays[j]))
                first, second = list(rays), list(rays)
                first[j], second[i] = new, new
                stack += [second, first]
        need(not stack, "the outer tree is complete")
    need(len(dropped) == 6 and kept == 12, "6 dropped and 12 ordinary outer cells")
    for sigma, t, rays, val in dropped:
        print("dropped: sign of v2 %+d, slack T-z%su, rays (z,u,T) %s, values %s"
              % (sigma, "-" if (t == 0) == (sigma > 0) else "+", rays, val))
    print("leaves: %d ordinary outer cells; %s; total %d" % (kept, kinds, sum(kinds.values())))
    print("margin: proved_for - lower = %s" % (Fr(lower["proved_for"]) - Fr(lower["value"])))
    need(Fr(lower["proved_for"]) > Fr(lower["value"]), "margin")


# ------------------------------------------------------------------ the failing case
class Iv:
    """closed interval with rational end points"""

    def __init__(self, lo, hi=None):
        self.lo, self.hi = Fr(lo), Fr(lo if hi is None else hi)

    def __add__(self, o):
        return Iv(self.lo + o.lo, self.hi + o.hi)

    def __neg__(self):
        return Iv(-self.hi, -self.lo)

    def __sub__(self, o):
        return self + -o

    def __mul__(self, o):
        c = [x * y for x in (self.lo, self.hi) for y in (o.lo, o.hi)]
        return Iv(min(c), max(c))

    def __truediv__(self, o):
        need(o.lo > 0, "divisor is positive")
        return self * Iv(1 / o.hi, 1 / o.lo)


FLOORS = {"h1": 1651629498404, "h2": 1000000000000, "h3": 5668527145, "12": 1365261879640, "23": 707118141543}


def check_witness(cert):
    up = cert["upper"]
    need(Fr(up["parameters"]["g"]) == 1, "g = 1")
    h = [Fr(s["h"]) for s in up["states"]]
    m = [Fr(s["m"]) for s in up["states"]]
    lam, value, e = Fr(up["lam"]), Fr(up["value"]), Fr(1, 10 ** 12)
    root = {}
    for k, x in zip(FLOORS, h + [(h[0] + h[1]) / 2, (h[1] + h[2]) / 2]):
        n = FLOORS[k]
        need((n * e) ** 2 <= x < ((n + 1) * e) ** 2, "floor of 10^12 times a root")
        root[k] = Iv(n * e, n * e if (n * e) ** 2 == x else (n + 1) * e)
    r = [root["h1"], root["h2"], root["h3"]]
    for i in (0, 1):
        need(m[i + 1] / h[i + 1] - m[i] / h[i] < 2 * (r[i].lo + r[i + 1].lo), "pair hypothesis")
    waves = []
    for i, c in ((0, root["12"]), (1, root["23"])):
        ut = (Iv(m[i]) / r[i] + Iv(m[i + 1]) / r[i + 1]) / (r[i] + r[i + 1])
        waves.append((ut - c, ut + c, c))
    (w1, w2, c), (w3, w4, _) = waves
    need(w1.hi < 0 < w2.lo and w3.lo > 0 and w4.lo > 0, "signs of the wave speeds")
    two = Iv(2)
    F12 = Iv(m[0]) + w1 * (w2 * Iv(h[1] - h[0]) - Iv(m[1] - m[0])) / (two * c)
    F23 = m[1]
    need(F12.hi < Fr(-1731488, 10 ** 6) and F23 == Fr(466852, 10 ** 5), "the two fluxes")
    speeds = [abs(x / y) + z.hi for x, y, z in zip(m, h, r)]
    need(max(speeds) == speeds[1] == Fr(566852, 10 ** 5), "the largest speed is that of cell 2")
    need(value - lam * speeds[1] == Fr(4703, 7500000000000000), "lam*S is below the upper number")
    bound = h[1] - lam * (F23 + Fr(1731488, 10 ** 6))
    need(bound == Fr(-12096728923, 12500000000000000) < 0, "K2' is negative")
    print("failing case: F12 < -1.731488, F23 = 4.66852, S = 5.66852, upper - lam*S = %s, h2' < %s"
          % (value - lam * speeds[1], bound))


def main():
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("derived_cfl_program", HERE / "derive_bound_repaired.py")
    program = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(program)
    problem, cert = [json.loads((HERE / "fixtures" / f).read_text()) for f in ("problem.json", "certificate.json")]
    check_cases(program, problem, cert)
    check_outer(cert)
    check_witness(cert)
    print("ALL IDENTITIES HOLD")


if __name__ == "__main__":
    main()
