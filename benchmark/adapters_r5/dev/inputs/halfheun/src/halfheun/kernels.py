"""Stage kernels."""


def heun(t, y, h, f):
    k1 = f(t, y)
    k2 = f(t + h, y + h * k1)
    return y + h / 2 * (k1 + k2)


def two_half_steps(t, y, h, f):
    return heun(t + h / 2, heun(t, y, h / 2, f), h / 2, f)
