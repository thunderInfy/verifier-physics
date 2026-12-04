"""Equivalent-tableau set (s13.5 (ii')): Richardson extrapolation of forward Euler reusing k1 = f(t, y) for the
first half step. By hand: k1 = f(t, y); k2 = f(t + h/2, y + h/2 k1).
y_next = 2 (y + h/2 k1 + h/2 k2) - (y + h k1) = y + h k2: the explicit midpoint method.
A = [[0,0],[1/2,0]], b = (0, 1), c = (0, 1/2)."""
CONTRACT = "state"
SHAPE = None
EXPECTED = {"verdict": "RK-FORM", "A": [["0", "0"], ["1/2", "0"]], "b": ["0", "1"], "c": ["0", "1/2"]}


def step(t, y, h, f):
    k1 = f(t, y)
    full = y + h * k1
    mid = y + h / 2 * k1
    half = mid + h / 2 * f(t + h / 2, mid)
    return 2 * half - full
