"""Findings, never graded: the M4 entropy-variable comparison (prereg EC s4, N7) and the helper float-vs-200-bit
measurement (N4 last bullet).

compare_entropy_vars(v_src, v_m3): v_src = a v_M3 + l with a > 0 and l a constant vector? Solved exactly: the
unknowns a and l_k range over the Q-span of the parameter monomials G^j, j = -2..2 (READER_RULES M1: "symbolic
positive" a is such a combination with non-negative coefficients, not all zero; G = gamma - 1 > 0). Each component
gives the polynomial identity num(v_src_k - a v_M3_k - l_k) = 0 over the common denominator; matching coefficients
of every monomial gives a linear system over Q, solved by Gaussian elimination with Fractions. Equivalent iff the
system is consistent with a positive. Otherwise the finding records the difference v_src - v_M3.

read_function(...) reads a same-source function such as cons2entropy(u, equations) with the reader's surface (the
same static scan and refusals as a key), at u = the conserved variables in L atoms.

helper_float_error(float_impl, name): the maximum relative difference between a float64 implementation of the
helper and a 200-bit reference of the exact function, over the fixed sample of N4: 10^4 points, seed 20261210,
x/y in [1 - 2^-6, 1 + 2^-6]; drawn as y = 1, x = 1 + (2 u - 1) 2^-6 with u = random.Random(20261210).random()
(READER_RULES H2). The reference is the N4 formula evaluated with the interval logarithm (width <= 2^-200) at the
exact rational value of the float x; the relative difference uses the interval's endpoint farthest from the float
value, so the reported number is an upper bound of the true one (and exceeds it by at most ~2^-190 relative).
"""
from __future__ import annotations

import random
from fractions import Fraction

import ec_interval as I
from ec_poly import RF, pmul, ppow, ONE
from ec_reader import Source, KeyReader, Vec, EqV, Stop

PARAM_BASIS = [((("G", Fraction(j)),) if j else ()) for j in range(-2, 3)]


def _over_common(rfs):
    """Numerators of rfs over one common denominator (a list of polynomials)."""
    keys = {}
    for r in rfs:
        for k, e in r.den.items():
            keys[k] = max(keys.get(k, 0), e)
    out = []
    for r in rfs:
        n = r.num
        for k, e in keys.items():
            d = e - r.den.get(k, 0)
            if d:
                n = pmul(n, ppow(dict(k), d))
        out.append(n)
    return out


def _solve(rows, nvars):
    """Gaussian elimination on [A | b] rows (lists of Fractions). Returns a solution (free variables 0) or None."""
    rows = [r[:] for r in rows]
    piv_cols = []
    r = 0
    for c in range(nvars):
        p = next((i for i in range(r, len(rows)) if rows[i][c] != 0), None)
        if p is None:
            continue
        rows[r], rows[p] = rows[p], rows[r]
        pv = rows[r][c]
        rows[r] = [x / pv for x in rows[r]]
        for i in range(len(rows)):
            if i != r and rows[i][c] != 0:
                f = rows[i][c]
                rows[i] = [x - f * y for x, y in zip(rows[i], rows[r])]
        piv_cols.append(c)
        r += 1
    for row in rows[r:]:
        if row[nvars] != 0:
            return None
    sol = [Fraction(0)] * nvars
    for i, c in enumerate(piv_cols):
        sol[c] = rows[i][nvars]
    return sol


def compare_entropy_vars(v_src: list, v_m3: list) -> dict:
    if len(v_src) != len(v_m3):
        return {"equivalent": False, "finding": f"length {len(v_src)} vs {len(v_m3)}"}
    m = len(v_src)
    nb = len(PARAM_BASIS)
    nvars = nb * (1 + m)          # a, then l_1..l_m, each over the basis
    rows = {}
    for k in range(m):
        terms = [v_src[k]] + [v_m3[k] * RF({b: ONE}) for b in PARAM_BASIS] + [RF({b: ONE}) for b in PARAM_BASIS]
        nums = _over_common(terms)
        # identity: nums[0] - sum_j a_j nums[1+j] - sum_j l_kj nums[1+nb+j] = 0
        monos = set()
        for n in nums:
            monos |= set(n)
        for mono in monos:
            row = [Fraction(0)] * (nvars + 1)
            for j in range(nb):
                row[j] += nums[1 + j].get(mono, 0)
                row[nb * (1 + k) + j] += nums[1 + nb + j].get(mono, 0)
            row[nvars] = nums[0].get(mono, Fraction(0))
            rows[(k, mono)] = row
    sol = _solve(list(rows.values()), nvars)
    if sol is None:
        diff = [repr((s - t).num) for s, t in zip(v_src, v_m3)]
        return {"equivalent": False, "finding": "no a, l with v_src = a v_M3 + l", "difference_numerators": diff}
    a = sol[:nb]
    a_txt = {f"G^{j - 2}": str(c) for j, c in enumerate(a) if c}
    positive = all(c >= 0 for c in a) and any(c != 0 for c in a)
    l_txt = [{f"G^{j - 2}": str(c) for j, c in enumerate(sol[nb * (1 + k):nb * (2 + k)]) if c} for k in range(m)]
    if not positive:
        return {"equivalent": False, "finding": "scale a is not positive", "a": a_txt, "l": l_txt}
    return {"equivalent": True, "a": a_txt, "l": l_txt}


def read_function(files: dict, path: str, system: str, name: str, reading="PRIMARY"):
    """Read `name(u, equations)` from the source at u = conserved variables in L atoms. Returns (values or None,
    reason or None, KeyReader)."""
    src = Source(files)
    fds = [f for f in src.funcs.get(name, []) if f.file == path and len(f.params) == 2]
    if len(fds) != 1:
        return None, "unparsed: function not found uniquely", None
    fd = fds[0]
    kr = KeyReader(src, fd, system, reading)
    st = kr.run_static()
    if st.reasons:
        return None, kr.reasons()[0].text(), kr
    try:
        stL = kr.state("L")
        v = kr.ev.call_function(fd, [Vec(kr.conserved(stL)), EqV(fd.params[1].type)])
    except Stop as e:
        rs = kr.reasons()
        return None, rs[0].text() if rs else f"unparsed: {e}", kr
    rs = kr.reasons()
    if rs:
        return None, rs[0].text(), kr
    if not isinstance(v, Vec):
        return None, "unparsed: not a vector", kr
    return [kr.ev.scalar(x) for x in v.items], None, kr


def m3_entropy_vars(kr: KeyReader):
    """The M3 v in the same reader (same atoms), for compare_entropy_vars."""
    from ec_check import entropy_vars
    return entropy_vars(kr.alg, kr.kind, kr.state("L"))


def helper_float_error(float_impl, name="ln_mean", n=10 ** 4, seed=20261210):
    rng = random.Random(seed)
    worst = Fraction(0)
    worst_x = None
    for _ in range(n):
        u = rng.random()
        x = 1.0 + (2.0 * u - 1.0) * 2.0 ** -6
        y = 1.0
        f = float_impl(x, y)
        X, Y = Fraction(x), Fraction(y)
        ref = I.ln_mean(I.Iv(X), I.Iv(Y), inverse=(name == "inv_ln_mean"))
        F = Fraction(f)
        dev = max(abs(F - ref.lo), abs(F - ref.hi)) / min(abs(ref.lo), abs(ref.hi))
        if dev > worst:
            worst, worst_x = dev, x
    return {"max_rel_diff": float(worst), "max_rel_diff_upper": str(worst), "at_x": worst_x, "y": 1.0,
            "points": n, "seed": seed}
