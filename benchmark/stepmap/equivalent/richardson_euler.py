"""Equivalent-tableau set (s13.5 (ii')): Richardson extrapolation of forward Euler, 2 * (two Euler steps of h/2) -
(one Euler step of h), the right-hand side evaluated anew for each Euler step (f(t, y) is called twice).

By hand, in call order: k1 = f(t, y) (the full step); k2 = f(t, y) (first half step); k3 = f(t + h/2, y + h/2 k2).
y_next = 2 (y + h/2 k2 + h/2 k3) - (y + h k1) = y - h k1 + h k2 + h k3.
A = [[0,0,0],[0,0,0],[0,1/2,0]], b = (-1, 1, 1), c = (0, 0, 1/2)."""
CONTRACT = "state"
SHAPE = (3,)
EXPECTED = {"verdict": "RK-FORM", "A": [["0", "0", "0"], ["0", "0", "0"], ["0", "1/2", "0"]], "b": ["-1", "1", "1"],
            "c": ["0", "0", "1/2"]}


def euler(t, y, h, f):
    return y + h * f(t, y)


def step(t, y, h, f):
    full = euler(t, y, h, f)
    half = euler(t + h / 2, euler(t, y, h / 2, f), h / 2, f)
    return 2 * half - full
