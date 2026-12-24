"""Exact checks for GODUNOV_LIMIT.md (MUSCL-Hancock, Godunov flux, Burgers). Standard library only, all arithmetic in
rationals. The proof in the note is by hand; this script does three separate things:

  identities()   polynomial identities and root counts the note cites (EXACT CHECK, holds for all theta and lam);
  necessity()    runs the scheme on the two failing families just above the limit (EXACT CHECK at listed theta);
  sampled()      runs the scheme and every inequality of the proof on random rational data (SAMPLED, proves nothing).

Run: python3 research/muscl-hancock/godunov_limit.py
"""
import random
from fractions import Fraction as Fr

ONE, HALF = Fr(1), Fr(1, 2)


# ---------------------------------------------------------------- the scheme

def slope(left, mid, right, theta):
    """h_i: half the limited slope."""
    dm, dp = mid - left, right - mid
    if dm * dp <= 0:
        return Fr(0)
    size = min(theta * abs(dm), theta * abs(dp), abs(dm + dp) / 2) / 2
    return size if dm > 0 else -size


def right_face(w, h, lam):
    return w + h * (1 - lam * w)


def left_face(w, h, lam):
    return w - h * (1 + lam * w)


def flux(a, b):
    return max(max(a, Fr(0)) ** 2, min(b, Fr(0)) ** 2) / 2


def step(data, theta, lam):
    """New value of the middle cell of five."""
    a, v, w, u, z = data
    k, h, j = slope(a, v, w, theta), slope(v, w, u, theta), slope(w, u, z, theta)
    out = flux(right_face(w, h, lam), left_face(u, j, lam))
    into = flux(right_face(v, k, lam), left_face(w, h, lam))
    return w - lam * (out - into)


# ---------------------------------------------------------------- polynomials in (lam, theta, d): {exponents: coeff}

def padd(*ps):
    out = {}
    for p in ps:
        for e, c in p.items():
            out[e] = out.get(e, 0) + c
    return {e: c for e, c in out.items() if c}


def pmul(*ps):
    out = {(0, 0, 0): ONE}
    for p in ps:
        new = {}
        for e, c in out.items():
            for f, k in p.items():
                g = (e[0] + f[0], e[1] + f[1], e[2] + f[2])
                new[g] = new.get(g, 0) + c * k
        out = {e: c for e, c in new.items() if c}
    return out


def const(c):
    return {(0, 0, 0): Fr(c)} if c else {}


LAM, THETA, D = {(1, 0, 0): ONE}, {(0, 1, 0): ONE}, {(0, 0, 1): ONE}

# coefficient of lam^k in Q, as a list of coefficients in theta (constant term first)
Q_ROWS = [[16, -84, 12, 2], [0, 48, 12, -6], [0, 4, -20, 7], [0, 0, 12, -4], [0, 0, 0, 1]]
Q_POLY = {(k, j, 0): Fr(c) for k, row in enumerate(Q_ROWS) for j, c in enumerate(row) if c}


def Q(lam, theta):
    return sum(c * lam ** k * theta ** j for (k, j, _), c in Q_POLY.items())


def g(d, theta, lam):
    q = 1 + theta * (1 - lam) / 2 + lam * theta * d / 2
    return q - d * q * q / 2


def discriminant():
    """Discriminant in d of lam g(d) - 1, a cubic in d, as a polynomial in lam and theta."""
    a_ = padd(const(1), pmul(const(HALF), THETA), pmul(const(-HALF), LAM, THETA))      # q = a_ + b_ d
    b_ = pmul(const(HALF), LAM, THETA)
    c3 = pmul(const(-HALF), LAM, b_, b_)
    c2 = pmul(const(-1), LAM, a_, b_)
    c1 = pmul(LAM, padd(b_, pmul(const(-HALF), a_, a_)))
    c0 = padd(pmul(LAM, a_), const(-1))
    # the four coefficients really are lam g(d) - 1
    q = padd(a_, pmul(b_, D))
    direct = padd(pmul(LAM, padd(q, pmul(const(-HALF), D, q, q))), const(-1))
    assert direct == padd(c0, pmul(c1, D), pmul(c2, D, D), pmul(c3, D, D, D))
    return padd(pmul(const(18), c3, c2, c1, c0), pmul(const(-4), c2, c2, c2, c0), pmul(c2, c2, c1, c1),
                pmul(const(-4), c3, c1, c1, c1), pmul(const(-27), c3, c3, c0, c0))


# ---------------------------------------------------------------- one-variable polynomials, Sturm root count

def trim(p):
    while p and p[-1] == 0:
        p = p[:-1]
    return p


def ev(p, x):
    out = Fr(0)
    for c in reversed(p):
        out = out * x + c
    return out


def rem(p, q):
    p = list(p)
    while len(p) >= len(q):
        c, n = p[-1] / q[-1], len(p) - len(q)
        for i, b in enumerate(q):
            p[n + i] -= c * b
        p = p[:-1]
    return trim(p)


def roots_between(p, lo, hi):
    """Number of distinct real roots in (lo, hi]; p must not vanish at lo or hi."""
    assert ev(p, lo) and ev(p, hi)
    chain = [p, [i * c for i, c in enumerate(p)][1:]]
    while True:
        r = rem(chain[-2], chain[-1])
        if not r:
            break
        chain.append([-c for c in r])

    def changes(x):
        signs = [s for s in (ev(c, x) for c in chain) if s]
        return sum(1 for s, t in zip(signs, signs[1:]) if (s > 0) != (t > 0))
    return changes(lo) - changes(hi)


def crossing_poly():
    """Q(4 - 2 theta, theta) as a list of coefficients in theta."""
    lam = padd(const(4), pmul(const(-2), THETA))
    total = {}
    for (k, j, _), c in Q_POLY.items():
        total = padd(total, pmul(const(c), *([lam] * k), *([THETA] * j)))
    out = [Fr(0)] * (1 + max(e[1] for e in total))
    for e, c in total.items():
        assert e[0] == e[2] == 0
        out[e[1]] = c
    return out


def bisect(f, lo, hi, bits=60):
    """f(lo) < 0 < f(hi): a bracket of width (hi - lo) / 2^bits."""
    assert f(lo) < 0 < f(hi)
    for _ in range(bits):
        mid = (lo + hi) / 2
        if f(mid) < 0:
            lo = mid
        else:
            hi = mid
    return lo, hi


def beta(theta):
    """Rational bracket (lo, hi) of beta(theta), 1 <= theta <= 2."""
    if theta == 1:
        return ONE, ONE
    return bisect(lambda x: Q(x, theta), Fr(0), ONE)


def limit(theta):
    lo, hi = beta(theta)
    return min(lo, 4 - 2 * theta), min(hi, 4 - 2 * theta)


def short_form(t):
    """(theta, beta) from t: theta = J(t), beta = D(t) in the note's short form."""
    c = 1 + 2 * t - t * t
    return c * (1 + t) ** 2 / (1 + t * t), 1 - 4 * t * t / (c * (1 + t))


def short_form_identity(points=60):
    """Q(D(t), J(t)) = 0 for all t: more zeros than the numerator's degree. Returns the degree bound."""
    # D is degree 3 over 3, J is 4 over 2; over the common denominator lam^k theta^j has degree <= 3*4 + 4j + 2(3 - j)
    degree = max(3 * 4 + 4 * j + 2 * (3 - j) for _, j, _ in Q_POLY)
    assert points > degree
    for i in range(1, points + 1):
        theta, lam = short_form(Fr(i, points + 1))
        assert Q(lam, theta) == 0
    return degree


def identities():
    disc = discriminant()
    # discriminant = c lam^i theta^j Q with c > 0: no other factor vanishes for lam > 0, theta > 0
    low = min(e[0] for e in disc), min(e[1] for e in disc)
    factor = {(low[0], low[1], 0): disc[(low[0], low[1], 0)] / Q_ROWS[0][0]}
    assert disc == pmul(factor, Q_POLY) and min(factor.values()) > 0
    # Q(1, theta) = 16 (theta - 1)^2
    at_one = [sum(Fr(row[j]) for row in Q_ROWS) for j in range(4)]
    assert at_one == [16, -32, 16, 0]
    # the curves beta and 4 - 2 theta cross once on [3/2, 2]
    p = crossing_poly()
    assert ev(p, Fr(3, 2)) > 0 > ev(p, Fr(2))
    assert roots_between(p, Fr(3, 2), Fr(2)) == 1
    cross = bisect(lambda t: -ev(p, t), Fr(3, 2), Fr(2))
    return {"factor": factor, "cross": cross, "short_form_degree": short_form_identity()}


# ---------------------------------------------------------------- necessity

THETAS = [ONE] + [Fr(n, 100) for n in (105, 110, 125, 140, 150, 152, 153, 160, 175, 190, 198)] + [Fr(2)]


def family_a(theta, d):
    y = 1 - 2 * theta * d
    return [ONE, ONE, 1 - d, y, y]


def family_b(theta, p):
    w = (1 - 2 * theta * p) / (2 * theta - 1)
    return [-ONE, -p, w, w, w]


def necessity():
    """For each theta: data that overshoot at a lam at most 1/1000 above the limit."""
    out = []
    for theta in THETAS:
        lo, hi = limit(theta)
        lam = hi * Fr(1001, 1000) if theta < 2 else Fr(1, 1000)
        if hi < 4 - 2 * theta:
            d = max((Fr(n, 2000) for n in range(1, 1001)), key=lambda x: g(x, theta, lam))
            data, name = family_a(theta, d), "A"
            assert d < 1 / (2 * theta) and min(data) > 0
            assert step(data, theta, lam) - 1 == d * (lam * g(d, theta, lam) - 1)
        else:
            p = ((2 - theta) / (theta * lam) + 1 / (2 * theta)) / 2       # midpoint of the allowed interval
            data, name = family_b(theta, p), "B"
        assert max(map(abs, data)) <= 1
        over = step(data, theta, lam) - max(data)
        assert over > 0
        for c in (Fr(1, 2), Fr(1, 7)):                                     # scaling to larger lam
            assert step([c * x for x in data], theta, lam / c) == c * step(data, theta, lam)
        out.append((theta, lam, name, data, over))
    return out


# ---------------------------------------------------------------- the inequalities of the proof

def pos(x):
    return max(x, Fr(0))


def lemma_u(data, theta, lam):
    """Upper bound, inflow through R_{i-1}. Returns the case used; asserts each inequality of the note."""
    a, v, w, u, _ = data
    k, h = slope(a, v, w, theta), slope(v, w, u, theta)
    P, R = right_face(v, k, lam), right_face(w, h, lam)
    if P <= 0:
        return "U0"
    if v >= w:
        assert k <= 0 and h <= 0 and 0 < P <= v
        if v == w:
            assert h == 0 and R == v
            return "U1"
        d, mu = v - w, lam * v
        delta = d / v
        q = 1 + theta * (1 - mu + mu * delta) / 2
        assert R >= v * (1 - delta * q)
        if delta >= HALF:
            assert mu / 2 <= delta
            case = "U2"
        else:
            assert q <= 2 and delta * q < 1
            assert mu * (q - delta * q * q / 2) <= 1
            case = "U3"
        assert lam * (v * v - pos(R) ** 2) / 2 <= d
        return case
    assert k >= 0 and h >= 0 and R >= w
    assert P <= pos(w)
    return "U4" if v >= 0 else "U5"


def lemma_d(data, theta, lam):
    """Lower bound, outflow through R_i. Needs only lam <= 1."""
    a, v, w, u, _ = data
    k, h = slope(a, v, w, theta), slope(v, w, u, theta)
    P, R = right_face(v, k, lam), right_face(w, h, lam)
    if R <= 0:
        return "D0"
    if v >= w:
        assert w > 0 and R <= w <= P
        return "D1"
    d, x = w - v, lam * w
    if v >= 0:
        assert P >= v and R - v <= d * (1 + theta * (1 - x) / 2)
        assert lam * (R + v) / 2 <= x and x * (1 + theta * (1 - x) / 2) <= 1
        case = "D2"
    elif w <= 0:
        assert R <= h <= HALF and h <= d
        case = "D3"
    else:
        assert R <= 1 and R <= 2 * d
        case = "D4"
    assert lam * (R * R - pos(P) ** 2) / 2 <= d
    return case


def mirror(data):
    return [-x for x in reversed(data)]


def sample_data(rng):
    n = rng.choice((4, 12, 60, 1000))
    kind = rng.randrange(4)
    if kind == 0:                                                          # near family A
        d = Fr(rng.randint(1, 60), 120)
        base = [ONE, ONE, 1 - d, 1 - 2 * d - Fr(rng.randint(0, 60), 120), Fr(rng.randint(-n, n), n)]
    elif kind == 1:                                                        # near family B
        p = Fr(rng.randint(1, 120), 240)
        w = Fr(rng.randint(-20, 60), 240)
        base = [-ONE, -p, w, w + Fr(rng.randint(0, 6), 240), w]
    else:
        base = [Fr(rng.randint(-n, n), n) for _ in range(5)]
        if kind == 3:
            base.sort(reverse=rng.random() < 0.5)
    return [max(-ONE, min(ONE, x)) for x in base]


def sampled(count=6000, seed=2683):
    """Random rational data at and below the limit (its lower rational bracket)."""
    rng = random.Random(seed)
    lims = [(t, limit(t)[0]) for t in THETAS if t < 2]
    cases = {}
    for _ in range(count):
        theta, lim = rng.choice(lims)
        lam = lim * rng.choice((ONE, ONE, Fr(rng.randint(1, 50), 50)))
        for data in (lambda b: (b, mirror(b)))(sample_data(rng)):
            new = step(data, theta, lam)
            assert min(data) <= new <= max(data), (data, theta, lam)
            assert step(mirror(data), theta, lam) == -new
            for case in (lemma_u(data, theta, lam), lemma_d(data, theta, lam)):
                cases[case] = cases.get(case, 0) + 1
    return dict(sorted(cases.items()))


def dropped_term_fault():
    """Constant data -1: with L_{i+1} dropped, the bound for w_i' is -1 + lam/2, above the maximum -1."""
    lam, w = HALF, -ONE
    assert step([w] * 5, Fr(3, 2), lam) == w
    return w + lam / 2 * (max(pos(w) ** 2, min(w, Fr(0)) ** 2) - pos(w) ** 2)


def size_example():
    """theta = 2, lam = 1: overshoot as a share of the data range."""
    data = family_a(Fr(2), Fr(43, 200))
    return data, (step(data, Fr(2), ONE) - max(data)) / (max(data) - min(data))


def main():
    ids = identities()
    (e, c), = ids["factor"].items()
    print(f"discriminant = {c} lam^{e[0]} theta^{e[1]} Q(lam, theta)")
    print(f"curves cross at theta = {float(ids['cross'][0]):.6f}")
    print(f"short form of beta solves Q = 0: zero at 60 points, degree at most {ids['short_form_degree']}")
    for theta, lam, name, data, over in necessity():
        lo = float(limit(theta)[0])
        print(f"theta {float(theta):.2f}  limit {lo:.6f}  family {name}  lam {float(lam):.6f}  overshoot {float(over):.2e}")
    print("dropped-term bound on constant data -1:", dropped_term_fault())
    data, share = size_example()
    print("theta 2, lam 1, data", [str(x) for x in data], f"overshoot / range = {float(share):.4%}")
    print("cases met by the sample:", sampled())


if __name__ == "__main__":
    main()
