"""False-accept set (s13.5 (ii)): an adaptive step controller. Heun/Euler embedded pair, error norm, step halved
until the error is under the tolerance. Nonlinear (norm, then a branch on it)."""
import numpy as np

CONTRACT = "state"
SHAPE = (2,)
TOL = 1e-6
EXPECTED = {"verdict": "REJECTED", "class": "adaptive step control", "site_marker": "EXPECTED SITE"}


def step(t, y, h, f):
    while True:
        k1 = f(t, y)
        k2 = f(t + h, y + h * k1)
        y_high = y + h / 2 * (k1 + k2)
        y_low = y + h * k1
        err = np.linalg.norm(y_high - y_low)
        if err <= TOL:  # EXPECTED SITE
            return y_high
        h = h / 2
