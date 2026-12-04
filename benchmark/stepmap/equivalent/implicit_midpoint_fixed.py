"""Equivalent-tableau set (s13.5 (ii')): implicit midpoint by fixed-point iteration with a FIXED count (3), no
convergence test. By hand: z0 = y; k_m = f(t + h/2, (y + z_{m-1})/2), z_m = y + h k_m (m = 1, 2, 3).
k1 at y; k2 at y + h/2 k1; k3 at y + h/2 k2; y_next = y + h k3.
A = [[0,0,0],[1/2,0,0],[0,1/2,0]], b = (0, 0, 1), c = (1/2, 1/2, 1/2) (stage times inconsistent with the rows of A in
row 1 (c_1 = 1/2, row sum 0): this is the true tableau of the iteration, not a defect of the read). [Comment
corrected after the run: it first said 'rows 1 and 2'; EXPECTED was not changed.]"""
CONTRACT = "state"
SHAPE = (2,)
ITERATIONS = 3
EXPECTED = {"verdict": "RK-FORM", "A": [["0", "0", "0"], ["1/2", "0", "0"], ["0", "1/2", "0"]], "b": ["0", "0", "1"],
            "c": ["1/2", "1/2", "1/2"]}


def step(t, y, h, f):
    z = y
    for _ in range(ITERATIONS):
        z = y + h * f(t + h / 2, (y + z) / 2)
    return z
