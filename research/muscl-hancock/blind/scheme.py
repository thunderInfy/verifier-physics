"""One step of the scheme in the brief, for the middle one of five cells. Exact when given Fractions."""
from fractions import Fraction


def half_slope(left, mid, right, theta):
    a, b = mid - left, right - mid
    if a * b <= 0:
        return 0 * a
    size = min(theta * abs(a), theta * abs(b), abs(a + b) / 2) / 2
    return size if a > 0 else -size


def faces(left, mid, right, theta, lam):
    """(value at the left face, value at the right face) of the cell `mid`."""
    h = half_slope(left, mid, right, theta)
    return mid - h * (1 + lam * mid), mid + h * (1 - lam * mid)


def flux_A(a, b):
    return (a * a + b * b) / 4 - max(abs(a), abs(b)) * (b - a) / 2


def flux_B(a, b):
    p, n = max(a, 0 * a), min(b, 0 * b)
    return max(p * p, n * n) / 2


def step(w, theta, lam, flux):
    """New value of w[2] from the five values w[0..4]."""
    _, r1 = faces(w[0], w[1], w[2], theta, lam)
    l2, r2 = faces(w[1], w[2], w[3], theta, lam)
    l3, _ = faces(w[2], w[3], w[4], theta, lam)
    return w[2] - lam * (flux(r2, l3) - flux(r1, l2))


if __name__ == "__main__":
    data = [Fraction(n, 10) for n in (9, 4, 1, -2, -3)]
    for flux in (flux_A, flux_B):
        print(flux.__name__, step(data, Fraction(3, 2), Fraction(1, 5), flux))
