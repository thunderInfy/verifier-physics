"""False-accept set (s13.5 (ii)): Heun's method returning the INCREMENT y_next - y, declared with the 'state'
contract. Tests that the contract is an input: the output's y-coefficient is 0, not 1."""
CONTRACT = "state"
SHAPE = None
EXPECTED = {"verdict": "AFFINE-BUT-INCONSISTENT", "class": None, "site_marker": None}


def step(t, y, h, f):
    k1 = f(t, y)
    k2 = f(t + h, y + h * k1)
    return h / 2 * (k1 + k2)
