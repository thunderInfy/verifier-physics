"""TESTS and ESTIMATES for the energy-keeping step on a chain of n particles with fixed ends. Nothing here is a proof.

    uv run python research/lagrangian-to-code/coupled_chain.py [--starts 2000] [--write]

H(q,p) = sum_i p_i^2/2 + sum_b V(r_b),  V(r) = a1 r^2 + a2 r^4 + a3 r^6,  n particles, n+1 bonds:
r_0 = q_0,  r_b = q_b - q_(b-1),  r_n = -q_(n-1).

THE ORDER OF THE OPERATIONS (it fixes the rounding). Every operation is one double operation, rounded to nearest:

    for b:  r_b = q_b - q_(b-1)                      r_0 = q_0 and r_n = -q_(n-1) without an operation
    for i:  m_i = p_i
    J times:
        for i:  y_i = q_i + h*m_i
        for b:  s_b = y_b - y_(b-1)                  the ends as for r
                D_b = (r+s)*(0.5 + (0.25*(r*r + s*s) + 0.125*(((r*r)*(r*r) + (r*r)*(s*s)) + (s*s)*(s*s))))
                                                     quartic: D_b = (r+s)*(0.5 + 0.25*(r*r + s*s))
        for i:  m_i = p_i - (0.5*h)*(D_i - D_(i+1))
    for i:  q_i = q_i + h*m_i
    for i:  p_i = 2*m_i - p_i

All y are computed before any m changes. h, 0.5*h, 0.25, 0.125 and 2 are powers of two: products with them are exact here.

THE STARTS. Total energy 1, up to the rounding of the scaling. A share f of it is potential.
* random: f uniform in [0,1]; q and p have independent standard normal entries, then each is scaled to its share.
* mixed:  q = cos(t) v1/|B v1| + sin(t) vn/|B vn|, with v1 the longest and vn the most alternating mode of the chain,
          t uniform in [0, 2 pi); f = 1 (p = 0) for one start in four, else uniform in [0,1]; p is the same kind of mixture
          v1, vn with an angle of its own. Both are scaled to their shares.
The seed is fixed.
* searched: not a set of its own. From the start with the largest estimate in a set, one q_i or p_i at a time is moved by at
          most 1000 units in the last place, SEARCH times, and the move is kept if |change of H| grows. This looks for
          rounding errors that line up, which random low bits do not show.

THE TWO PARTS. `solver`: |change of H| of the step in exact arithmetic with J iterations. It is |sum 2 m_i (m_i - G_i(m))|,
calculated with 256 bits after the point. `rounding`: |change of H| of the double program after J_REF iterations, where
the solver part is far below it. H is evaluated exactly, in integers, on the doubles. `needed` is the least J at which the
largest solver part of a set is below 1/16 of its largest rounding part.
"""
import argparse
import json
import math
import random
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path

H_STEP, U, J_REF, SEED, SEARCH = 0.125, Fraction(1, 2 ** 53), 30, 20261225, 1500
SIZES = (2, 3, 8, 32)
POTENTIALS = {"quartic": (0.5, 0.25, 0.0), "sextic": (0.5, 0.25, 0.125)}      # sextic: the numbers of sextic.json
BITS = 256


# ---------------------------------------------------------------- the program

def stretch(q: list) -> list:
    """B q for the chain with fixed ends."""
    return [q[0], *(b - a for a, b in zip(q, q[1:])), -q[-1]]


def slope(sextic: bool, r: float, s: float) -> float:
    rr, ss = r * r, s * s
    if sextic:
        return (r + s) * (0.5 + (0.25 * (rr + ss) + 0.125 * ((rr * rr + rr * ss) + ss * ss)))
    return (r + s) * (0.5 + 0.25 * (rr + ss))


def step(sextic: bool, q: list, p: list, J: int, wrong: bool = False) -> tuple[list, list]:
    """One step in doubles. `wrong`: the pull of the middle bond on the particle left of it has the wrong sign."""
    h, r, m, n = H_STEP, stretch(q), p, len(q)
    for _ in range(J):
        s = stretch([a + h * b for a, b in zip(q, m)])
        D = [slope(sextic, a, b) for a, b in zip(r, s)]
        pull = [a - b for a, b in zip(D, D[1:])]
        if wrong:
            pull[n // 2 - 1] = D[n // 2 - 1] + D[n // 2]
        m = [a - (0.5 * h) * b for a, b in zip(p, pull)]
    return [a + h * b for a, b in zip(q, m)], [2 * b - a for a, b in zip(p, m)]


def bond_step(sextic: bool, r: list, q: list, p: list, J: int) -> tuple[list, list, list]:
    """The other choice of state: the program carries r, r' = r + h*(B m), and never reads q. q is carried for comparison."""
    h, m = H_STEP, p
    for _ in range(J):
        s = [a + h * b for a, b in zip(r, stretch(m))]
        D = [slope(sextic, a, b) for a, b in zip(r, s)]
        m = [a - (0.5 * h) * (b - c) for a, b, c in zip(p, D, D[1:])]
    return ([a + h * b for a, b in zip(r, stretch(m))], [a + h * b for a, b in zip(q, m)],
            [2 * b - a for a, b in zip(p, m)])


# ---------------------------------------------------------------- exact evaluation

def energy(pot: tuple, p: list, q: list | None = None, r: list | None = None) -> Fraction:
    """H, exactly, on doubles. The bonds are the exact differences of q, or the given r."""
    e = max(Fraction(x).denominator.bit_length() - 1 for x in (*p, *(r if q is None else q)))
    whole = [int(Fraction(x) * 2 ** e) for x in (r if q is None else q)]
    r2 = [x * x for x in (whole if q is None else stretch(whole))]
    p2 = sum(int(Fraction(x) * 2 ** e) ** 2 for x in p)
    a1, a2, a3 = map(Fraction, pot)
    return (Fraction(p2, 2) + a1 * sum(r2)) / 4 ** e + a2 * Fraction(sum(x * x for x in r2), 16 ** e) \
        + a3 * Fraction(sum(x ** 3 for x in r2), 64 ** e)


def solver_parts(pot: tuple, q: list, p: list) -> list[float]:
    """|change of H| in the exact step after J = 0, 1, ..., J_REF - 1 iterations, by the energy identity, with BITS bits."""
    one = 1 << BITS
    a1, a2, a3 = (int(Fraction(a) * 8) for a in pot)
    Q, P = ([int(Fraction(x) * one) for x in z] for z in (q, p))
    r = stretch(Q)
    r2 = [x * x >> BITS for x in r]
    m, out = P, []
    for _ in range(J_REF):
        D = []
        for x, xx, y in zip(r, r2, stretch([a + (b >> 3) for a, b in zip(Q, m)])):
            yy = y * y >> BITS
            D.append((x + y) * ((a1 << BITS) + a2 * (xx + yy) + a3 * ((xx * (xx + yy) + yy * yy) >> BITS)) >> BITS + 3)
        G = [a - (b - c >> 4) for a, b, c in zip(P, D, D[1:])]
        out.append(abs(sum(2 * a * (a - b) for a, b in zip(m, G)) / one ** 2))
        m = G
    return out


# ---------------------------------------------------------------- the starts

def potential(pot: tuple, r: list) -> float:
    return sum(x * x * (pot[0] + x * x * (pot[1] + x * x * pot[2])) for x in r)


def scaled(pot: tuple, q: list, share: float) -> list:
    """t q with potential energy `share`, by bisection."""
    r, lo, hi = stretch(q), 0.0, 1.0
    while potential(pot, [hi * x for x in r]) < share:
        hi *= 2
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if potential(pot, [mid * x for x in r]) < share else (lo, mid)
    return [hi * x for x in q]


def kinetic(p: list, share: float) -> list:
    size = math.sqrt(2 * share / sum(x * x for x in p))
    return [size * x for x in p]


def mode(n: int, k: int) -> list:
    return [math.sin(math.pi * k * (i + 1) / (n + 1)) for i in range(n)]


def mixture(n: int, t: float) -> list:
    a, b = mode(n, 1), mode(n, n)
    x, y = (f(t) / math.sqrt(sum(z * z for z in stretch(v))) for f, v in ((math.cos, a), (math.sin, b)))
    return [x * c + y * d for c, d in zip(a, b)]


def starts(kind: str, pot: tuple, n: int, count: int) -> list[tuple[list, list]]:
    rng, out = random.Random(f"{SEED} {kind} {pot} {n}"), []
    for k in range(count):
        f = rng.random()
        if kind == "random":
            q, p = ([rng.gauss(0, 1) for _ in range(n)] for _ in range(2))
        else:
            f = 1.0 if k % 4 == 0 else f
            q, p = (mixture(n, 2 * math.pi * rng.random()) for _ in range(2))
        out.append((scaled(pot, q, f), kinetic(p, 1 - f)))
    return out


# ---------------------------------------------------------------- the estimates, first order in u, in units u E

TERMS = ("q'", "p'", "m: last subtraction", "m: D_i - D_(i+1)", "m: inside D", "m: y", "m: r and s")


def fam_k(pot: tuple, q: float, y: float) -> float:
    """The slope of D(q, .) at y."""
    a1, a2, a3 = pot
    return a1 + a2 * (q * q + 2 * q * y + 3 * y * y) + a3 * (q ** 4 + 2 * q ** 3 * y + 3 * q * q * y * y + 4 * q * y ** 3
                                                             + 5 * y ** 4)


def d_roundings(pot: tuple) -> int:
    """The error of the text of D at given r, s is at most this many u |D|: all terms of the bracket have one sign."""
    return 9 if pot[2] else 5


def estimate(pot: tuple, q: list, p: list) -> list[float]:
    """The terms of TERMS at one start: what each rounding can cost if all signs line up. Not a bound: first order, and the
    feedback of an error of m through the last iteration, a factor of at most (1+L)/(1-L), is left out."""
    h, q1p1 = H_STEP, step(bool(pot[2]), q, p, J_REF)
    q1, p1 = q1p1
    m = [(a + b) / 2 for a, b in zip(p, p1)]
    r, s, w = stretch(q), stretch(q1), stretch(m)
    D = [slope(bool(pot[2]), a, b) for a, b in zip(r, s)]
    dV = [x * (2 * pot[0] + x * x * (4 * pot[1] + 6 * pot[2] * x * x)) for x in s]
    ks, kr = [fam_k(pot, a, b) for a, b in zip(r, s)], [fam_k(pot, b, a) for a, b in zip(r, s)]
    kw = [a * b for a, b in zip(ks, w)]
    return [sum(abs((a - b) * x) for a, b, x in zip(dV, dV[1:], q1)),
            sum(x * x for x in p1),
            2 * sum(x * x for x in m),
            h * sum(abs(x * (a - b)) for x, a, b in zip(m, D, D[1:])),
            h * d_roundings(pot) * sum(abs(a * b) for a, b in zip(w, D)),
            h * sum(abs(x * (a - b)) for x, a, b in zip(q1, kw, kw[1:])),
            h * sum(abs(x) * (kb * abs(b) + ka * abs(a)) for x, a, b, ka, kb in zip(w, r, s, kr, ks))]


def paper(pot: tuple, n: int) -> dict:
    """The bounds of COUPLED.md for each term, for every state of energy at most 1. On paper, first order in u."""
    lo, hi, h = 0.0, 2.0, H_STEP
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if potential(pot, [mid]) < 1 else (lo, mid)
    top = hi                                             # one bond has all the energy
    G = top * (2 * pot[0] + top ** 2 * (4 * pot[1] + 6 * pot[2] * top ** 2))        # V'(top)
    N, K = G - 2 * pot[0] * top, fam_k(pot, top, top)
    grid = [top * i / 1000 for i in range(1, 1001)]
    ratio = [(x * (2 * pot[0] + x ** 2 * (4 * pot[1] + 6 * pot[2] * x ** 2)), potential(pot, [x]), x) for x in grid]
    assert max(v * v / e for v, e, _ in ratio) <= G * G * (1 + 1e-9)            # |V'(r)|_2 is largest with one bond
    assert max((v - 2 * pot[0] * x) / e for v, e, x in ratio) <= N * (1 + 1e-9)     # the same for sum |V' - 2 a1 r|
    smin, w = 2 * math.sin(math.pi / (2 * (n + 1))), 2 * math.sqrt(2)
    L = h * h / 2 * 4 * K
    assert max((fam_k(pot, x, x) - pot[0]) ** 2 / e for _, e, x in ratio) <= (K - pot[0]) ** 2 * (1 + 1e-9)
    from_y = min(8 * h * K / smin, 8 * h * pot[0] / smin + 8 * h * (K - pot[0]) * math.sqrt((n + 1) / 2))
    terms = [2 / math.sin(math.pi / (n + 1)) + 2 * N * math.sqrt((n + 1) / 2), 2.0, 4.0, h * w * G,
             h * d_roundings(pot) * w * G, from_y, 8 * h * K]
    return {"terms": terms, "L": L, "sum": sum(terms[:2]) + (1 + L) / (1 - L) * sum(terms[2:])}


def quadratic_estimate(n: int, count: int = 2000) -> tuple[float, float, float]:
    """The estimate of the brief for V = r^2/2, E = 1, p = 0: sum |F_i| |q_i|. Mixed starts, random starts, 2/sin(pi/(n+1))."""
    pot, rng = (0.5, 0.0, 0.0), random.Random(SEED + n)

    def cost(q: list) -> float:
        r = stretch(q)
        return sum(abs((a - b) * x) for a, b, x in zip(r, r[1:], q)) / potential(pot, r)
    mixed = max(cost(mixture(n, math.pi * k / 2000)) for k in range(2000))
    return mixed, max(cost([rng.gauss(0, 1) for _ in range(n)]) for _ in range(count)), 2 / math.sin(math.pi / (n + 1))


# ---------------------------------------------------------------- the runs

def in_u(x: Fraction | float) -> float:
    return float(abs(x) / U)


def change(pot: tuple, q: list, p: list, J: int, wrong: bool = False) -> float:
    q1, p1 = step(bool(pot[2]), q, p, J, wrong)
    return in_u(energy(pot, p1, q1) - energy(pot, p, q))


def searched(pot: tuple, q: list, p: list) -> float:
    rng, best, z, n = random.Random(SEED), change(pot, q, p, J_REF), [*q, *p], len(q)
    for _ in range(SEARCH):
        i, new = rng.randrange(2 * n), list(z)
        new[i] += rng.randint(-1000, 1000) * math.ulp(new[i])
        x = change(pot, new[:n], new[n:], J_REF)
        if x > best:
            best, z = x, new
    return best


def identity_holds(pot: tuple, n: int) -> bool:
    """H(q + h m, 2m - p) - H(q, p) = sum 2 m_i (m_i - G_i(m)) at random fractions, in fractions. A test of the formula."""
    rng, h, half = random.Random(SEED), Fraction(1, 8), Fraction(1, 16)
    a1, a2, a3 = map(Fraction, pot)

    def H(q, p):
        return sum(x * x for x in p) / 2 + sum(a1 * x ** 2 + a2 * x ** 4 + a3 * x ** 6 for x in stretch(q))
    q, p, m = ([Fraction(rng.randint(-99, 99), 64) for _ in range(n)] for _ in range(3))
    q1 = [a + h * b for a, b in zip(q, m)]
    D = [(x + y) * (a1 + a2 * (x * x + y * y) + a3 * (x ** 4 + x * x * y * y + y ** 4))
         for x, y in zip(stretch(q), stretch(q1))]
    residual = [b - (a - half * (c - d)) for a, b, c, d in zip(p, m, D, D[1:])]
    return H(q1, [2 * b - a for a, b in zip(p, m)]) - H(q, p) == sum(2 * a * b for a, b in zip(m, residual))


def bond_run(pot: tuple, n: int, count: int, steps: int = 1000) -> tuple[float, float]:
    """The state r. Largest one-step change of H(r,p) in u E over the mixed starts, and max |r - B q| / u after `steps`
    steps from the first of them, with q carried beside r. r starts as the rounded B q."""
    sextic, worst = bool(pot[2]), 0.0
    for q, p in starts("mixed", pot, n, count):
        r = stretch(q)
        r1, _, p1 = bond_step(sextic, r, q, p, J_REF)
        worst = max(worst, in_u(energy(pot, p1, r=r1) - energy(pot, p, r=r)))
    q, p = starts("mixed", pot, n, 2)[1]
    r = stretch(q)
    for _ in range(steps):
        r, q, p = bond_step(sextic, r, q, p, 20)
    return worst, max(in_u(Fraction(a) - b) for a, b in zip(r, stretch(list(map(Fraction, q)))))


def measure(name: str, n: int, kind: str, count: int) -> dict:
    pot = POTENTIALS[name]
    states = starts(kind, pot, n, count)
    solver = [max(col) / float(U) for col in zip(*(solver_parts(pot, q, p) for q, p in states))]
    rounding = max(change(pot, q, p, J_REF) for q, p in states)
    needed = next(J for J, x in enumerate(solver) if x < rounding / 16)
    parts = [estimate(pot, q, p) for q, p in states]
    top = max(range(count), key=lambda i: sum(parts[i]))
    return {"potential": name, "n": n, "starts": kind, "count": count, "needed": needed,
            "searched": searched(pot, *states[top]),
            "solver_at_needed": solver[needed], "rounding": rounding,
            "at_needed": max(change(pot, q, p, needed) for q, p in states),
            "estimate_sum": max(map(sum, parts)), "estimate_terms": [max(col) for col in zip(*parts)],
            "one_iteration": max(change(pot, q, p, 1) for q, p in states[:200]),
            "one_iteration_least": min(change(pot, q, p, 1) for q, p in states[:200]),
            "wrong_sign": max(change(pot, q, p, J_REF, wrong=True) for q, p in states[:200]),
            "wrong_sign_least": min(change(pot, q, p, J_REF, wrong=True) for q, p in states[:200])}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--starts", type=int, default=2000)
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--write", action="store_true", help="record the numbers in coupled_chain.json")
    a = ap.parse_args()
    assert all(identity_holds(pot, n) for pot in POTENTIALS.values() for n in SIZES)
    print("TEST: the energy identity with a residual holds at random fractions, n = 2, 3, 8, 32\n")
    cases = [(name, n, kind, a.starts) for name in POTENTIALS for n in SIZES for kind in ("random", "mixed")]
    with ProcessPoolExecutor(a.jobs) as pool:                   # the largest n first: they take the longest
        done = {c: pool.submit(measure, *c) for c in sorted(cases, key=lambda c: -c[1])}
        chains = [(name, n) for name in POTENTIALS for n in SIZES]
        runs = [pool.submit(bond_run, POTENTIALS[name], n, a.starts) for name, n in chains]
        rows = [done[c].result() for c in cases]
        bonds = [(*c, *r.result()) for c, r in zip(chains, runs)]
    print(f"One step, h = 1/8, E = 1, {a.starts} starts in each set. |change of H| in u E, u = 2^-53\n"
          "potential  n starts | J needed, solver part there | measured at J_REF, at J needed, searched | estimate, signs lined up")
    for r in rows:
        print(f"{r['potential']:8} {r['n']:3} {r['starts']:6} | {r['needed']:3}  {r['solver_at_needed']:.3f} | "
              f"{r['rounding']:6.2f} {r['at_needed']:6.2f} {r['searched']:6.2f} | {r['estimate_sum']:6.1f}   "
              + " ".join(f"{x:.2f}" for x in r["estimate_terms"]))
    print(f"terms: {'; '.join(TERMS)}\n\nBounds on paper, first order in u, every state of energy at most 1:")
    bounds = [{"potential": name, "n": n, **paper(pot, n)} for name, pot in POTENTIALS.items() for n in (*SIZES, 128)]
    for b in bounds:
        print(f"{b['potential']:8} {b['n']:3} | {b['sum']:6.1f}   " + " ".join(f"{x:.2f}" for x in b["terms"]) + f"   L = {b['L']:.3f}")
    print("\nMUST FAIL, largest and least |change of H| in u E over 200 starts:")
    for r in rows:
        print(f"{r['potential']:8} {r['n']:3} {r['starts']:6} | one iteration {r['one_iteration']:.2e} {r['one_iteration_least']:.2e}"
              f" | wrong sign in one bond {r['wrong_sign']:.2e} {r['wrong_sign_least']:.2e}")
    quadratic = [(n, *quadratic_estimate(n)) for n in (*SIZES, 128)]
    print("\nV = r^2/2, p = 0, sum |F_i||q_i|: n, mixed, random, 2/sin(pi/(n+1))")
    for q in quadratic:
        print(f"{q[0]:4} {q[1]:7.2f} {q[2]:7.2f} {q[3]:7.2f}")
    print("\nThe state r in place of q: n, largest |change of H(r,p)| in u E (mixed), max |r - B q| in u after 1000 steps")
    for b in bonds:
        print(f"{b[0]:8} {b[1]:3} {b[2]:6.2f} {b[3]:9.1f}")
    if a.write:
        Path(__file__).with_suffix(".json").write_text(json.dumps(
            {"what": "TESTS and ESTIMATES, one step, in units u E; see coupled_chain.py", "seed": SEED, "terms": TERMS,
             "rows": rows, "paper": bounds, "quadratic": quadratic, "bond_state": bonds}, indent=1) + "\n")


if __name__ == "__main__":
    main()
