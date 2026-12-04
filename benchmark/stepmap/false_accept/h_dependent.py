"""False-accept set (s13.5 (ii)): h-dependent weights (an exponential weight w = exp(lambda h) mixing the two
stages of Heun's method). Affine in y and the k_j at each h, but not a fixed tableau."""
import math

CONTRACT = "state"
SHAPE = None
LAM = -2.0
EXPECTED = {"verdict": "REJECTED", "class": "h-dependent coefficients", "site_marker": None}


def step(t, y, h, f):
    w = math.exp(LAM * h)
    k1 = f(t, y)
    k2 = f(t + h, y + h * k1)
    return y + h * (w * k1 + (1 - w) * k2)
