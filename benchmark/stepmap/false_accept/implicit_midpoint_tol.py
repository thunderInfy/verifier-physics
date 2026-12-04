"""False-accept set (s13.5 (ii)): implicit midpoint solved by fixed-point iteration WITH a convergence test (norm of
the update against a tolerance). Nonlinear (the number of iterations depends on the state)."""
import numpy as np

CONTRACT = "state"
SHAPE = (2,)
TOL = 1e-12
EXPECTED = {"verdict": "REJECTED", "class": "implicit solve", "site_marker": "EXPECTED SITE"}


def step(t, y, h, f):
    z = y
    for _ in range(50):
        z_new = y + h * f(t + h / 2, (y + z) / 2)
        if np.linalg.norm(z_new - z) < TOL:  # EXPECTED SITE
            return z_new
        z = z_new
    return z
