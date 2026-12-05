"""Layer 2, MEASURED (benchmark/ARTIFACT_PREREG.md s13.4): empirical convergence order of a step map. It never
prints VERIFIED.

The map is the same public-API step map layer 1 probes, step(t, y, h, f) -> y_next, called here in plain doubles
(float for a scalar state, a numpy float64 array for the 2D rotation). Contract 'increment' maps return y_next - y;
the caller says which.

SUITE (closed form, t in [0, 1], y(0) given):
* decay:     y' = -y,          y(0) = 1,      y(1) = e^-1;
* forced:    y' = y + t,       y(0) = 1,      y(t) = 2 e^t - t - 1;
* riccati:   y' = -2 t y^2,    y(0) = 1,      y(t) = 1 / (1 + t^2);
* rotation:  (u, v)' = (-v, u), (1, 0),       (cos 1, sin 1).
N = 2^k steps of h = 1/N, k = 3..12; the error is the max-norm error at t = 1.

FIT. The log2 ratios e(N)/e(2N) of consecutive k, kept only where both errors are above the floor 1e3 * eps
(eps = 2^-52, the double machine epsilon); order = the median of the last 3 kept ratios, spread = their max - min.
CONSISTENT with p iff |order - p| <= 0.2 and spread <= 0.3, else INCONCLUSIVE (also with fewer than 3 kept ratios).
p >= 5 is decided only in BigFloat; in doubles the result for p >= 5 is 'inconclusive in doubles'.
"""

from __future__ import annotations

import math
import statistics

import numpy as np

EPS = 2.0 ** -52
FLOOR = 1e3 * EPS
KS = range(3, 13)
CONSISTENT = "CONSISTENT"
INCONCLUSIVE = "INCONCLUSIVE"
INCONCLUSIVE_DOUBLES = "inconclusive in doubles"


def _decay(t, y):
    return -y


def _forced(t, y):
    return y + t


def _riccati(t, y):
    return -2.0 * t * y * y


def _rotation(t, y):
    return np.array([-y[1], y[0]])


SUITE = {
    "decay": (_decay, 1.0, lambda: math.exp(-1.0)),
    "forced": (_forced, 1.0, lambda: 2.0 * math.exp(1.0) - 2.0),
    "riccati": (_riccati, 1.0, lambda: 0.5),
    "rotation": (_rotation, np.array([1.0, 0.0]), lambda: np.array([math.cos(1.0), math.sin(1.0)])),
}


def errors(step, problem, contract="state", ks=KS) -> list[float]:
    """The max-norm error at t = 1 for N = 2^k, k in ks."""
    f, y0, exact = SUITE[problem]
    out = []
    for k in ks:
        n = 2 ** k
        h = 1.0 / n
        y = np.array(y0, dtype=float) if isinstance(y0, np.ndarray) else float(y0)
        for i in range(n):
            t = i * h
            r = step(t, y.copy() if isinstance(y, np.ndarray) else y, h, f)
            y = (y + r) if contract == "increment" else r
        e = np.max(np.abs(np.asarray(y, dtype=float) - np.asarray(exact(), dtype=float)))
        out.append(float(e))
    return out


def fit(errs: list[float], p: int | None = None, ks=KS) -> dict:
    """The 13.4 fit rule on an error sequence (module docstring)."""
    ks = list(ks)
    ratios = []
    for i in range(len(errs) - 1):
        a, b = errs[i], errs[i + 1]
        if a > FLOOR and b > FLOOR:
            ratios.append({"k": ks[i], "ratio": math.log2(a / b)})
    last = [r["ratio"] for r in ratios[-3:]]
    res = {"errors": dict(zip(ks, errs)), "ratios": ratios, "floor": FLOOR, "used": last}
    if len(last) < 3:
        res.update(order=None, spread=None)
    else:
        res.update(order=statistics.median(last), spread=max(last) - min(last))
    if p is not None:
        res["p"] = p
        if p >= 5:
            res["verdict"] = INCONCLUSIVE_DOUBLES
        elif res["order"] is None:
            res["verdict"] = INCONCLUSIVE
            res["reason"] = f"{len(last)} ratio(s) above the floor, 3 needed"
        else:
            ok = abs(res["order"] - p) <= 0.2 and res["spread"] <= 0.3
            res["verdict"] = CONSISTENT if ok else INCONCLUSIVE
    return res


def measure(step, p: int | None = None, contract="state", problems=tuple(SUITE)) -> dict:
    """The fit for each problem of the suite, against p where given."""
    return {name: fit(errors(step, name, contract), p) for name in problems}
