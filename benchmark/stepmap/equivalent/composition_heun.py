"""Equivalent-tableau set (an addition to s13.5 (ii')'s two items: a composition is also a linear combination of RK
steps): two Heun steps of h/2. By hand: k1 at y (t); k2 at y + h/2 k1 (t + h/2); u1 = y + h/4 (k1 + k2);
k3 at u1 (t + h/2); k4 at u1 + h/2 k3 (t + h); y_next = u1 + h/4 (k3 + k4).
A = [[0,0,0,0],[1/2,0,0,0],[1/4,1/4,0,0],[1/4,1/4,1/2,0]], b = (1/4, 1/4, 1/4, 1/4), c = (0, 1/2, 1/2, 1)."""
CONTRACT = "state"
SHAPE = None
EXPECTED = {"verdict": "RK-FORM",
            "A": [["0", "0", "0", "0"], ["1/2", "0", "0", "0"], ["1/4", "1/4", "0", "0"], ["1/4", "1/4", "1/2", "0"]],
            "b": ["1/4", "1/4", "1/4", "1/4"], "c": ["0", "1/2", "1/2", "1"]}


def heun(t, y, h, f):
    k1 = f(t, y)
    k2 = f(t + h, y + h * k1)
    return y + h / 2 * (k1 + k2)


def step(t, y, h, f):
    return heun(t + h / 2, heun(t, y, h / 2, f), h / 2, f)
