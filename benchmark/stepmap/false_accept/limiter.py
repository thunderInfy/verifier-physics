"""False-accept set (s13.5 (ii)): a positivity limiter between the two stages of SSPRK(2,2). Nonlinear (max)."""
import numpy as np

CONTRACT = "state"
SHAPE = (3,)
EXPECTED = {"verdict": "REJECTED", "class": "nonlinear op on the state", "site_marker": "EXPECTED SITE"}


def step(t, y, h, f):
    k1 = f(t, y)
    y1 = np.maximum(y + h * k1, 0.0)  # EXPECTED SITE
    k2 = f(t + h, y1)
    return 0.5 * y + 0.5 * (y1 + h * k2)
