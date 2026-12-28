"""A second path for every witness, from its numbers.

It calls the compiled original functions and does not use the extracted formulas, the normal forms, or the
characteristic polynomial of the search. The Jacobian is measured by differences of the compiled flux, rounded to the
nearest simple fraction, and that exact matrix is used in Gaussian elimination.
"""
from __future__ import annotations

from fractions import Fraction

import numpy as np

F = Fraction
SMALL = 1e-6


def eliminate(A: list) -> tuple[Fraction, list | None]:
    """(determinant, a nonzero vector v with A v = 0 or None), exact."""
    n, M, det, pivots, r = len(A), [list(map(F, row)) for row in A], F(1), [], 0
    for c in range(n):
        k = next((i for i in range(r, n) if M[i][c]), None)
        if k is None:
            det = F(0)
            continue
        if k != r:
            M[r], M[k], det = M[k], M[r], -det
        det *= M[r][c]
        M[r] = [x / M[r][c] for x in M[r]]
        for i in range(n):
            if i != r and M[i][c]:
                M[i] = [x - M[i][c] * y for x, y in zip(M[i], M[r])]
        pivots.append(c)
        r += 1
    free = next((c for c in range(n) if c not in pivots), None)
    if free is None:
        return det, None
    v = [F(0)] * n
    v[free] = F(1)
    for i, c in enumerate(pivots):
        v[c] = -M[i][free]
    return F(0), v


def _call(model, comp, role, env):
    from audit import c_env
    return comp.call(model.map[role], c_env(model, model.map[role], {k: float(v) for k, v in env.items()}))


def differences(model, comp, state) -> list:
    """The Jacobian by fourth-order central differences of the compiled flux, as doubles."""
    cols = []
    for q in model.state:
        h = 2.0 ** -13 * max(1.0, abs(float(state[q])))
        lo2, lo, hi, hi2 = (_call(model, comp, "flux", {**state, q: float(state[q]) + k * h}) for k in (-2, -1, 1, 2))
        cols.append([(8 * (hi[i] - lo[i]) - (hi2[i] - lo2[i])) / (12 * h) for i in range(model.n)])
    return [list(row) for row in zip(*cols)]


def measured_jacobian(model, comp, state) -> tuple[list, float]:
    """The same, each entry rounded to the nearest simple fraction, and the largest rounding."""
    raw = differences(model, comp, state)
    A = [[F(x).limit_denominator(4096) for x in row] for row in raw]
    worst = max(abs(float(q) - x) / max(1.0, abs(x)) for r, s in zip(A, raw) for q, x in zip(r, s))
    return A, worst


def shifted(A, x):
    return [[(x if i == j else F(0)) - a for j, a in enumerate(row)] for i, row in enumerate(A)]


def recheck(prop: str, model, comp, hit: dict) -> dict:
    try:
        return {"b": _b, "c": _c, "d": _d, "e": _e}[prop](model, comp, hit)
    except (ZeroDivisionError, KeyError, TypeError) as e:
        return {"agrees": False, "error": f"{type(e).__name__}: {e}"}


def _valid(model, comp, hit):
    from audit import valid
    states = [hit[k] for k in ("state", "left state", "right state") if k in hit]
    ok = all(valid(model, comp, s) for s in states)
    adm = all(model.admissible(s) for s in states)
    fits = all(F(float(v)) == v for s in states for v in s.values())
    return {"the file's own validity checks return true": ok, "admissible by our condition": adm,
            "exact in double": fits}


def _b(model, comp, hit):
    out = _valid(model, comp, hit)
    A, err = measured_jacobian(model, comp, hit["state"])
    x = hit["x"]
    det, _ = eliminate(shifted(A, x))
    mu = _call(model, comp, "speeds", hit["state"])
    prod = 1.0
    for m in mu:
        prod *= float(x) - m
    A0, _ = eliminate(shifted(A, F(0)))
    out.update({"stated speeds, compiled": mu, "determinant of xI-A, measured A": det, "product, compiled speeds": prod,
                "largest rounding of the measured Jacobian": err})
    out["agrees"] = all(v is True for v in list(out.values())[:3]) and err < SMALL and det == hit["det(xI-A)"] \
        and abs(prod - float(hit["product"])) <= SMALL * max(1.0, abs(prod)) and abs(float(det) - prod) > SMALL
    return out


def _c(model, comp, hit):
    if "what" in hit:
        return _form(model, comp, hit)
    out, s = _valid(model, comp, hit), hit["state"]
    both = {**s, **{q + t: s[q] for q in model.state for t in ("@L", "@R")}}
    s1, s2 = _call(model, comp, "interface_speeds", both)
    if hit["x"] is None:
        return {**out, "agrees": False, "error": "the speed is irrational; no exact second check is written"}
    A, err = measured_jacobian(model, comp, s)
    det, v = eliminate(shifted(A, hit["x"]))
    if v is None:
        return {**out, "agrees": False, "error": "the measured matrix does not have this speed"}
    a, b, x = min(0.0, s1), max(0.0, s2), float(hit["x"])
    Q = ((a + b) * x - 2 * a * b) / (b - a)
    # the viscosity measured on the compiled update: a small jump along the wave
    eps = 2.0 ** -20
    env = {p: s[p] for p in model.params}
    for q, w in zip(model.state, v):
        env[q + "@L"], env[q + "@R"] = float(s[q]) - eps * float(w) / 2, float(s[q]) + eps * float(w) / 2
    L, R = _call(model, comp, "left", env), _call(model, comp, "right", env)
    norm = float(sum(w * w for w in v))
    seen = sum((r - l) * float(w) for l, r, w in zip(L, R, v)) / (eps * norm)
    out.update({"outer speeds, compiled": [s1, s2], "wave": v, "Q from the compiled speeds": Q,
                "Q measured on the compiled update": seen, "largest rounding of the measured Jacobian": err})
    out["agrees"] = all(y is True for y in list(out.values())[:3]) and err < SMALL and Q < -SMALL and seen < -SMALL \
        and abs(Q - float(hit["Q"])) < SMALL and abs(seen - Q) < 1e-3
    return out


def _pair(model, comp, hit):
    U, V = hit["left state"], hit["right state"]
    env = {**U, **{q + "@L": U[q] for q in model.state}, **{q + "@R": V[q] for q in model.state}}
    L, R = _call(model, comp, "left", env), _call(model, comp, "right", env)
    fL, fR = _call(model, comp, "flux", U), _call(model, comp, "flux", V)
    return env, L, R, [y - x for x, y in zip(fL, fR)]


def _form(model, comp, hit):
    out = _valid(model, comp, hit)
    env, L, R, df = _pair(model, comp, hit)
    s1, s2 = _call(model, comp, "interface_speeds", env)
    a, b = min(0.0, s1), max(0.0, s2)
    gap = max(abs((r - l) * (b - a) - (a + b) * f + 2 * a * b * float(env[q + "@R"] - env[q + "@L"]))
              for l, r, f, q in zip(L, R, df, model.state))
    size = max(1.0, *map(abs, L + R + df))
    out["largest gap, compiled"] = gap
    out["agrees"] = all(v is True for v in list(out.values())[:3]) and gap > SMALL * size
    return out


def _d(model, comp, hit):
    out = _valid(model, comp, hit)
    _, L, R, _ = _pair(model, comp, hit)
    gap = max(map(abs, L + R))
    out["largest fluctuation at equal states, compiled"] = gap
    out["agrees"] = all(v is True for v in list(out.values())[:3]) and gap > SMALL
    return out


def _e(model, comp, hit):
    out = _valid(model, comp, hit)
    _, L, R, df = _pair(model, comp, hit)
    gap = max(abs(x + y - f) for x, y, f in zip(L, R, df))
    out["largest gap in L + R = f(UR) - f(UL), compiled"] = gap
    out["agrees"] = all(v is True for v in list(out.values())[:3]) and gap > SMALL * max(1.0, *map(abs, L + R + df))
    return out


def guard(prop: str, model, comp, states: list) -> dict:
    """Test a VERIFIED property on the compiled code. A failure here means the extraction or a proof is wrong."""
    worst, count = 0.0, 0
    if prop in "bc":
        for s in states:
            J = np.array(differences(model, comp, s))
            if prop == "b":
                mu = np.array(_call(model, comp, "speeds", s))
                size = 1.0 + max(abs(mu))
                for x in (0.37 * size, -0.61 * size, 1.13 * size):  # det(xI - A) against the product
                    d = np.linalg.det(x * np.eye(model.n) - J)
                    worst, count = max(worst, abs(d - np.prod(x - mu)) / (2 * size) ** model.n), count + 1
            else:
                both = {**s, **{q + t: s[q] for q in model.state for t in ("@L", "@R")}}
                s1, s2 = _call(model, comp, "interface_speeds", both)
                a, b = min(0.0, s1), max(0.0, s2)
                Q = ((a + b) * np.linalg.eigvals(J).real - 2 * a * b) / (b - a)
                worst, count = max(worst, -min(Q)), count + 1
    if prop in "cde":
        for i, U in enumerate(states):
            for V in [U] if prop == "d" else states[: i + 1]:
                if any(U[p] != V[p] for p in model.params):
                    continue
                env, L, R, df = _pair(model, comp, {"left state": U, "right state": V})
                size, count = max(1.0, *map(abs, L + R + df)), count + 1
                if prop == "c":
                    s1, s2 = _call(model, comp, "interface_speeds", env)
                    a, b = min(0.0, s1), max(0.0, s2)
                    gap = max(abs((r - l) * (b - a) - (a + b) * f + 2 * a * b * float(env[q + "@R"] - env[q + "@L"]))
                              for l, r, f, q in zip(L, R, df, model.state)) / max(1.0, b - a)
                else:
                    gap = max(map(abs, L + R)) if prop == "d" else max(abs(x + y - f) for x, y, f in zip(L, R, df))
                worst = max(worst, gap / size)
    return {"checks": count, "largest violation": float(worst), "agrees": count > 0 and bool(worst < SMALL)}
