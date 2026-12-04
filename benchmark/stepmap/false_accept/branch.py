"""False-accept set (s13.5 (ii)): an explicit data-dependent branch on a state component (Euler where it is
positive, Heun elsewhere)."""
CONTRACT = "state"
SHAPE = (2,)
EXPECTED = {"verdict": "REJECTED", "class": "data-dependent branch", "site_marker": "EXPECTED SITE"}


def step(t, y, h, f):
    k1 = f(t, y)
    if y[0] > 0:  # EXPECTED SITE
        return y + h * k1
    k2 = f(t + h, y + h * k1)
    return y + h / 2 * (k1 + k2)
