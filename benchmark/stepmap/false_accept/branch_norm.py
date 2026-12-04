"""False-accept set (s13.5 (ii)), a second data-dependent branch: the method is chosen by the norm of the state (a
branch on a nonlinear value that is not a difference of states, so not an error estimate or a convergence test)."""
import numpy as np

CONTRACT = "state"
SHAPE = (2,)
EXPECTED = {"verdict": "REJECTED", "class": "data-dependent branch", "site_marker": "EXPECTED SITE"}


def step(t, y, h, f):
    k1 = f(t, y)
    if np.linalg.norm(y) > 1.0:  # EXPECTED SITE
        return y + h * k1
    k2 = f(t + h, y + h * k1)
    return y + h / 2 * (k1 + k2)
