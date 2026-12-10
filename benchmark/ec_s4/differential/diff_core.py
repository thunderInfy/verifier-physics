"""Pure parts of the EC s4 Julia differential (prereg 2026-12-10 PREREG EC S4 JULIA DIFFERENTIAL, D2, D3, D5, D6):
point generation, the conserved inputs at a point, exact binary rounding of literals, the evaluation of a reader
reading (trace nodes) at a point, and the match rule. No Julia, no reader import: runs everywhere (tests)."""
from __future__ import annotations

import math
import random
from fractions import Fraction

import mpmath

K_POINTS = 20
GAMMAS = (Fraction(5, 4), Fraction(3, 2))          # G = gamma - 1 = 1/4, 1/2: dyadic
GRAVITIES = (Fraction(1), Fraction(157, 16))       # 1.0, 9.8125
DPS = 300                                           # reader side, mpmath digits
SKIP_REL = Fraction(1, 2 ** 20)                     # D5
TOL_256 = mpmath.mpf(2) ** -200                     # D6
TOL_1024 = mpmath.mpf(2) ** -900

# reader systems: kind, dimension (as ec_reader.SYSTEMS)
SYSTEMS = {"burgers": ("burgers", 1), "euler1d": ("euler", 1), "euler2d": ("euler", 2), "euler3d": ("euler", 3),
           "swe1d": ("swe", 1), "swe2d": ("swe", 2)}


def points(batch: str, toy_id: str, system: str, normal: bool, k=K_POINTS):
    """D3: K points of one toy, atoms as the reader names them (rho_L, p_L, w1_L, ..., h_L, u_L, n1.., G, g) plus
    'gamma'. Drawn by random.Random('ec-s4-diff:<batch>:<id>') in the registered order."""
    kind, d = SYSTEMS[system]
    rng = random.Random(f"ec-s4-diff:{batch}:{toy_id}")
    out = []
    for _ in range(k):
        gamma = rng.choice(GAMMAS)
        g = rng.choice(GRAVITIES)
        pt = {"gamma": gamma, "G": gamma - 1, "g": g}
        for side in ("L", "R"):
            if kind == "euler":
                pt[f"rho_{side}"] = Fraction(rng.randint(1, 1024), 256)
                pt[f"p_{side}"] = Fraction(rng.randint(1, 1024), 256)
            elif kind == "swe":
                pt[f"h_{side}"] = Fraction(rng.randint(1, 1024), 256)
            if kind in ("euler", "swe"):
                for i in range(1, d + 1):
                    pt[f"w{i}_{side}"] = Fraction(rng.randint(-512, 512), 256)
            else:
                pt[f"u_{side}"] = Fraction(rng.randint(-512, 512), 256)
        if normal:
            while True:
                ns = [Fraction(rng.randint(-512, 512), 256) for _ in range(d)]
                if any(ns):
                    break
            for i, v in enumerate(ns, 1):
                pt[f"n{i}"] = v
        out.append(pt)
    return out


def conserved(system: str, pt: dict, side: str):
    """The conserved state of one side, exactly (the reader's KeyReader.conserved, written out)."""
    kind, d = SYSTEMS[system]
    if kind == "euler":
        rho, p = pt[f"rho_{side}"], pt[f"p_{side}"]
        w = [pt[f"w{i}_{side}"] for i in range(1, d + 1)]
        return [rho] + [rho * wi for wi in w] + [p / pt["G"] + Fraction(1, 2) * rho * sum(wi * wi for wi in w)]
    if kind == "swe":
        h = pt[f"h_{side}"]
        return [h] + [h * pt[f"w{i}_{side}"] for i in range(1, d + 1)]
    return [pt[f"u_{side}"]]


def normal_of(system, pt):
    return [pt[f"n{i}"] for i in range(1, SYSTEMS[system][1] + 1)]


def max_input(system, pt, normal: bool):
    """M of D6: the largest magnitude among the point's inputs (conserved values, normal, gamma, g)."""
    vals = conserved(system, pt, "L") + conserved(system, pt, "R") + [pt["gamma"], pt["g"]]
    if normal:
        vals += normal_of(system, pt)
    return max(abs(v) for v in vals)


def mant_exp(q: Fraction):
    """A dyadic rational exact in Float64 as (m, e), q = m * 2^e, |m| < 2^53 (asserted)."""
    if q == 0:
        return 0, 0
    n, den = q.numerator, q.denominator
    assert den & (den - 1) == 0, f"not dyadic: {q}"
    e = -(den.bit_length() - 1)
    while n % 2 == 0:
        n //= 2
        e += 1
    assert abs(n) < 2 ** 53, f"not exact in Float64: {q}"
    return n, e


def round_binary(q: Fraction, bits: int) -> Fraction:
    """q rounded to the nearest binary float with a `bits`-bit significand (ties to even), normal range assumed:
    the value Julia parses a decimal literal to (bits 53: Float64, 24: Float32), or Int / Int gives."""
    if q == 0:
        return Fraction(0)
    s = -1 if q < 0 else 1
    a = abs(q)
    e = a.numerator.bit_length() - a.denominator.bit_length()
    if Fraction(2) ** e > a:
        e -= 1
    # 2^e <= a < 2^(e+1); significand step 2^(e - bits + 1)
    step = Fraction(2) ** (e - bits + 1)
    t = a / step
    fl = t.numerator // t.denominator
    rem = t - fl
    if rem > Fraction(1, 2) or (rem == Fraction(1, 2) and fl % 2 == 1):
        fl += 1
    return s * fl * step


class Undefined(Exception):
    """The reading is undefined at the point (log / sqrt of a non-positive value, division by zero)."""


def _mp(x):
    return x if isinstance(x, mpmath.mpf) else mpmath.mpf(x.numerator) / x.denominator


def eval_reading(nodes, want, point, const_map=None):
    """Values of trace nodes `want` at `point` (atom -> Fraction): exact Fractions while every operation is rational,
    mpmath at the ambient precision otherwise. const_map: const text -> replacement Fraction (D6 literal rounding).
    Returns (values, close) where close is True when a log-mean call had |x/y - 1| < 2^-20 (D5).
    Raises Undefined; an opaque node raises ValueError (callers never pass one)."""
    memo = {}
    close = False
    top = max(want) if want else -1
    for i in range(top + 1):
        n = nodes[i]
        op = n[0]
        if op == "atom":
            r = point.get(n[1])
        elif op == "const":
            r = const_map[n[1]] if const_map and n[1] in const_map else Fraction(n[1])
        elif op in ("add", "sub", "mul", "div"):
            a, b = memo[n[1]], memo[n[2]]
            if a is None or b is None:
                r = None
            elif op in ("add", "sub", "mul"):
                if not (isinstance(a, Fraction) and isinstance(b, Fraction)):
                    a, b = _mp(a), _mp(b)
                r = a + b if op == "add" else (a - b if op == "sub" else a * b)
            else:
                if b == 0:
                    raise Undefined("division by zero")
                if isinstance(a, Fraction) and isinstance(b, Fraction):
                    r = a / b
                else:
                    r = _mp(a) / _mp(b)
        elif op == "neg":
            a = memo[n[1]]
            r = None if a is None else -a
        elif op == "pow":
            a, k = memo[n[1]], n[2]
            if a is None:
                r = None
            elif k < 0 and a == 0:
                raise Undefined("zero to a negative power")
            else:
                r = a ** k if isinstance(a, Fraction) else _mp(a) ** k
        elif op == "ln":
            a = memo[n[1]]
            if a is None:
                r = None
            elif a <= 0:
                raise Undefined("log of a non-positive value")
            else:
                r = mpmath.log(_mp(a))
        elif op == "sqrt":
            a = memo[n[1]]
            if a is None:
                r = None
            elif a < 0:
                raise Undefined("sqrt of a negative value")
            else:
                r = mpmath.sqrt(_mp(a))
        elif op in ("ln_mean", "inv_ln_mean"):
            x, y = memo[n[1]], memo[n[2]]
            if x is None or y is None:
                r = None
            else:
                if x <= 0 or y <= 0:
                    raise Undefined(f"{op} of a non-positive value")
                if n[1] == n[2] or x == y:
                    close = True
                    r = x if op == "ln_mean" else (1 / x if isinstance(x, Fraction) else 1 / _mp(x))
                else:
                    if abs(_mp(x) / _mp(y) - 1) < _mp(SKIP_REL):
                        close = True
                    lg = mpmath.log(_mp(x)) - mpmath.log(_mp(y))
                    num = _mp(x) - _mp(y)
                    r = num / lg if op == "ln_mean" else lg / num
        elif op == "opaque":
            raise ValueError("opaque node in a reading")
        else:
            raise ValueError(f"unknown node {op}")
        memo[i] = r
    return [memo[i] for i in want], close


def reachable(nodes, roots):
    """Ids of the nodes the roots depend on (inclusive)."""
    seen = set()
    stack = list(roots)
    while stack:
        i = stack.pop()
        if i in seen:
            continue
        seen.add(i)
        n = nodes[i]
        if n[0] in ("add", "sub", "mul", "div", "ln_mean", "inv_ln_mean"):
            stack += [n[1], n[2]]
        elif n[0] in ("neg", "pow", "ln", "sqrt"):
            stack.append(n[1])
    return seen


def prune(nodes, roots_by_key):
    """Keep only the nodes reachable from the roots, renumbered in id order (topological). Returns (nodes, map)."""
    keep = sorted(reachable(nodes, [r for rs in roots_by_key for r in rs]))
    new = {old: i for i, old in enumerate(keep)}
    out = []
    for old in keep:
        n = list(nodes[old])
        if n[0] in ("add", "sub", "mul", "div", "ln_mean", "inv_ln_mean"):
            n[1], n[2] = new[n[1]], new[n[2]]
        elif n[0] in ("neg", "pow", "ln", "sqrt"):
            n[1] = new[n[1]]
        out.append(n)
    return out, new


def rel_diff(j, r, m):
    """(diff, kind): |j - r| / |r| when r != 0 ('rel'), else |j| / M ('abs', M the D6 input magnitude)."""
    j, r = _mp(j) if isinstance(j, Fraction) else j, _mp(r)
    if r == 0:
        return abs(j) / _mp(m), "abs"
    return abs(j - r) / abs(r), "rel"


def matches(j, r, m, tol):
    """D6: relative difference < tol, or |j| < tol * M when r = 0."""
    d, _ = rel_diff(j, r, m)
    return d < tol


def log2(x):
    """log2 of a non-negative mpf (None for 0), as a float for the record."""
    if x == 0:
        return None
    return float(mpmath.log(x, 2))


def literal_rounding_map(literals):
    """D6: const text -> the value Julia parses the literal to, for each literal inexact in its binary format
    (decimal float literals and Int / Int divisions -> Float64; Float32 literals -> Float32). Rationals (a//b) are
    exact in Julia's BigFloat arithmetic up to the working precision and are not replaced."""
    out = {}
    for lit in literals or []:
        if not lit.get("inexact_binary") or lit.get("kind") in ("rational", "int"):
            continue
        q = Fraction(lit["value"])
        bits = 24 if lit.get("kind") == "float32" else 53
        out[str(q)] = round_binary(q, bits)
    return out


def median(xs):
    xs = sorted(xs)
    if not xs:
        return None
    n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2


def finite(x):
    return x is not None and math.isfinite(x)
