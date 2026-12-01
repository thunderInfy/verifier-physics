"""Exact order of accuracy for linear constant-coefficient schemes u_i^{n+1} = sum_k c_k(nu) u_{i+k}^n
for u_t + a u_x = 0, nu = a*dt/dx: truncation error, von Neumann stability, and the scope of the
Lax-Richtmyer equivalence theorem that turns the two into a convergence order.

Truncation error. For a smooth exact solution u_t = -a u_x, so u(x, t + dt) = sum_j (-a dt)^j/j! u^(j)
and u(x + k dx, t) = sum_j (k dx)^j/j! u^(j). With dt = lam*dx, lam fixed, the local truncation error
tau = (u(x, t + dt) - sum_k c_k u(x + k dx, t))/dt is sum_j e_j(nu) dx^(j-1) u^(j), where

    e_j(nu) = a/(nu j!) * ((-nu)^j - sum_k c_k(nu) k^j).

The scheme is consistent of order p iff e_j = 0 (as a function of nu) for j <= p. The first non-zero
e_j gives the modified equation u_t + a u_x = -e_j dx^(j-1) u^(j) + ...: dispersive for odd j,
diffusive or anti-diffusive for even j by its sign.

Von Neumann. The amplification factor is g(theta) = sum_k c_k e^{i k theta}; with real c_k,
|g|^2 = sum_k c_k^2 + 2 sum_{k<l} c_k c_l cos((l - k) theta), a polynomial in nu and z = cos(theta)
through Chebyshev polynomials. We certify G = 1 - |g|^2 >= 0 on nu in [lo, hi], z in [-1, 1]: strip
the factors (1 - z) and (1 + z), which are >= 0 there, then check the tensor-product Bernstein
coefficients of the rest on the box, bisecting the box when some are negative. REFUTED needs an exact
rational (nu, z) in the box with G < 0.
"""

from __future__ import annotations

from fractions import Fraction
from math import comb, factorial

from ..expr import intern
from . import checks, poly as P, replay, univariate
from .checks import NOT_APPLICABLE, REFUTED, UNKNOWN, VERIFIED, result

OFFSET = dict(checks.OFFSET5)          # um2 .. up2 -> -2 .. 2
NU, Z = P.var("nu"), P.var("z")
MAX_EXTRA = 8          # how far past p+1 we look for the leading term
MAX_BOXES = 256        # bisection budget for the von Neumann certificate


def coefficients(spec: dict, check: str, claim: str) -> tuple[tuple | None, dict | None]:
    """((a, {offset k: c_k(nu)}), None) for a linear constant-coefficient scheme, else (None, result)."""
    try:
        a, c = checks.linear_coefficients(spec)
    except checks.NotLinear as ex:
        return None, result(check, NOT_APPLICABLE, claim, f"{ex}: this check covers linear schemes only")
    except P.Undecided as ex:
        return None, result(check, UNKNOWN, claim, str(ex))
    stray = set().union(*(P.variables(p) for p in c.values())) - {"nu"}
    if stray:
        return None, result(check, NOT_APPLICABLE, claim,
                            f"coefficients depend on {sorted(stray)}, not only on nu: not constant-coefficient")
    if not a:
        return None, result(check, NOT_APPLICABLE, claim, "a = 0: nu = a*lam carries no information about lam")
    return (a, {OFFSET[k]: p for k, p in c.items()}), None


def _show_coefficients(c: dict) -> dict:
    names = checks.stencil_of({x for x, k in OFFSET.items() if k in c})
    return {name: P.show(c.get(OFFSET[name], {})) for name in names}


# ---------------------------------------------------------------- truncation error

def truncation_terms(a: Fraction, c: dict, jmax: int) -> list:
    """[e_0, ..., e_jmax] as Polys in nu (Laurent: e_j carries a factor 1/nu)."""
    out = []
    for j in range(jmax + 1):
        m = {}
        for k, p in c.items():
            m = P.add(m, P.scale(p, Fraction(k) ** j))
        d = P.add(P.scale(P.power(NU, j), (-1) ** j), m, -1)
        out.append(P.scale(P.mul(d, P.inverse(NU)), a / factorial(j)))
    return out


def _sample_nus(spec: dict) -> list:
    """Rational nu to evaluate at: inside the claimed von Neumann range first, then generic values."""
    r = spec.get("claims", {}).get("von_neumann_cfl")
    out = []
    if r:
        lo, hi = (Fraction(x) for x in r)
        out += [lo + (hi - lo) * Fraction(t, 16) for t in (8, 4, 12, 2, 14, 1, 15, 16, 0)]
    out += [Fraction(1, 2), Fraction(1, 3), Fraction(-1, 2), Fraction(2), Fraction(3, 7)]
    return [x for x in dict.fromkeys(out) if x]


def _kind(j: int, e: P.Poly, nu: Fraction) -> str:
    """The leading term -e_j dx^(j-1) u^(j) of the modified equation: dispersive for odd j; for even j,
    diffusive when (-1)^(j/2 + 1) * (-e_j) > 0 (so u_t = mu u_xx, mu > 0, or u_t = -mu u_xxxx, ...)."""
    if j % 2:
        return "dispersive"
    s = (-1) ** (j // 2 + 1) * -P.evaluate(e, {"nu": nu})
    return f"{'diffusive' if s > 0 else 'anti-diffusive' if s < 0 else 'vanishes'} at nu = {nu}"


def truncation_order(spec: dict) -> dict:
    p = spec.get("claims", {}).get("consistent_order")
    if p is None:
        return result("truncation_order", NOT_APPLICABLE, "truncation order", "no order claimed (claims.consistent_order)")
    p = int(p)
    claim = (f"consistent of order {p}: the local truncation error is O(dx^{p}) at fixed lam = dt/dx "
             f"(e_j(nu) = 0 for j <= {p})")
    got, bad = coefficients(spec, "truncation_order", claim)
    if bad:
        return bad
    a, c = got
    e = truncation_terms(a, c, p + 1 + MAX_EXTRA)
    lead = next((j for j, ej in enumerate(e) if ej), None)
    nus = _sample_nus(spec)
    wit = {"nu": f"{a}*lam (a = {a})", "coefficients": _show_coefficients(c),
           "tau": "sum_j e_j(nu) dx^(j-1) d^j u/dx^j, e_j = a/(nu j!) ((-nu)^j - sum_k c_k k^j)",
           "e_j": {j: P.show(ej) for j, ej in enumerate(e[:max(p + 2, (lead or 0) + 1)])}}
    assumptions = [f"u smooth (bounded derivatives up to order {p + 2})","dt = lam*dx with lam fixed as dx -> 0",
                   "the e_j are identities in nu, so the order holds for every lam != 0 (no CFL bound needed)"]
    if lead is None:
        return result("truncation_order", UNKNOWN, claim,
                      f"e_j = 0 for every j <= {len(e) - 1}: no leading term found", wit, assumptions)
    hit = next(((nu, v) for nu in nus if (v := P.evaluate(e[lead], {"nu": nu}))), None)
    order = lead - 1
    if hit is None:                                     # a non-zero Laurent polynomial has a non-root among these
        return result("truncation_order", UNKNOWN, claim, f"e_{lead} = {P.show(e[lead])} not decided", wit, assumptions)
    nu, v = hit
    wit["leading_term"] = {"j": lead, "e_j": P.show(e[lead]),
                           "modified_equation": f"u_t + a u_x = ({P.show(P.scale(e[lead], -1))})*dx^{lead - 1}*d^{lead}u/dx^{lead} + ...",
                           "kind": _kind(lead, e[lead], next(x for x in nus if x / a > 0))}   # dt > 0
    wit["order"] = order
    if order < p:
        wit.update(offending_j=lead, nu_value=str(nu), lam_value=str(nu / a), e_j_value=str(v))
        return result("truncation_order", REFUTED, claim,
                      f"e_{lead} = {P.show(e[lead])} is {v} != 0 at nu = {nu} (lam = {nu / a}): the scheme is "
                      f"consistent of order {order}, not {p}", wit, assumptions)
    more = "" if order == p else f"; e_{p + 1} vanishes too, so the order is {order}, higher than claimed (the claim is 'at least {p}')"
    return result("truncation_order", VERIFIED, claim,
                  f"e_0..e_{p} are identically 0 in nu; leading term e_{lead} = {P.show(e[lead])}" + more, wit, assumptions)


# ---------------------------------------------------------------- von Neumann

def _chebyshev(n: int) -> P.Poly:
    t0, t1 = P.const(1), Z
    for _ in range(n):
        t0, t1 = t1, P.add(P.scale(P.mul(Z, t1), 2), t0, -1)
    return t0


def amplification_squared(c: dict) -> P.Poly:
    """|g|^2 in nu and z = cos(theta), for real coefficients c_k(nu)."""
    ks = sorted(c)
    g2 = {}
    for i, k in enumerate(ks):
        g2 = P.add(g2, P.mul(c[k], c[k]))
        for l in ks[i + 1:]:
            g2 = P.add(g2, P.scale(P.mul(P.mul(c[k], c[l]), _chebyshev(l - k)), 2))
    return g2


def _grid(p: P.Poly) -> list | None:
    """p as rows over z of coefficient lists over nu: p = sum_j sum_i g[j][i] nu^i z^j (None if not a polynomial)."""
    if P.variables(p) - {"nu", "z"}:
        return None
    deg = {"nu": 0, "z": 0}
    for m in p:
        for x, k in m:
            if k < 0:
                return None
            deg[x[1]] = max(deg[x[1]], k)
    g = [[Fraction(0)] * (deg["nu"] + 1) for _ in range(deg["z"] + 1)]
    for m, v in p.items():
        d = {x[1]: k for x, k in m}
        g[d.get("z", 0)][d.get("nu", 0)] += v
    return g


def _divide_z(g: list, r: int) -> list | None:
    """q with g = (z - r) q, or None if g(z = r) is not identically 0 in nu."""
    n = len(g) - 1
    if n < 1:
        return None
    q = [None] * n
    q[n - 1] = list(g[n])
    for j in range(n - 1, 0, -1):
        q[j - 1] = [a + r * b for a, b in zip(g[j], q[j])]
    if any(a + r * b for a, b in zip(g[0], q[0])):
        return None
    return q


def _bernstein_fixed(c: list, lo: Fraction, hi: Fraction) -> list:
    """Bernstein coefficients of the polynomial with power coefficients c, on [lo, hi], degree len(c) - 1."""
    a = checks._compose_affine(c, lo, hi - lo)[:len(c)]
    n = len(c) - 1
    return [sum(Fraction(comb(k, j), comb(n, j)) * a[j] for j in range(k + 1)) for k in range(n + 1)]


def tensor_bernstein(g: list, nu: tuple, z: tuple) -> list:
    """Tensor-product Bernstein coefficients b[j][i] of g on the box nu x z; all >= 0 certifies g >= 0 there."""
    rows = [_bernstein_fixed(row, *nu) for row in g]                         # along nu, per power of z
    cols = [_bernstein_fixed([rows[j][i] for j in range(len(g))], *z) for i in range(len(g[0]))]
    return [[cols[i][j] for i in range(len(g[0]))] for j in range(len(g))]


def _value(g: list, nu: Fraction, z: Fraction) -> Fraction:
    return sum((v * nu ** i * z ** j for j, row in enumerate(g) for i, v in enumerate(row)), Fraction(0))


def _certify_box(g: list, nu: tuple, z: tuple) -> tuple[list | None, list]:
    """(certified boxes with their coefficients, or None; the boxes still failing when the budget ran out)."""
    todo, done = [(nu, z)], []
    while todo:
        if len(done) + len(todo) > MAX_BOXES:
            return None, todo
        bn, bz = todo.pop(0)
        b = tensor_bernstein(g, bn, bz)
        if min(min(row) for row in b) >= 0:
            done.append({"nu": [str(x) for x in bn], "z": [str(x) for x in bz],
                         "bernstein": [[str(x) for x in row] for row in b]})
            continue
        wn, wz = (bn[1] - bn[0]), (bz[1] - bz[0]) / 2      # z spans 2, so compare relative widths
        if wn >= wz and wn > 0:
            m = (bn[0] + bn[1]) / 2
            todo += [((bn[0], m), bz), ((m, bn[1]), bz)]
        elif wz > 0:
            m = (bz[0] + bz[1]) / 2
            todo += [(bn, (bz[0], m)), (bn, (m, bz[1]))]
        else:
            return None, [(bn, bz)]
    return done, []


def _strip(grid: list) -> tuple[list, str, P.Poly]:
    """(q, 'factored' text, Q as a Poly) with grid = (1 - z)^a (1 + z)^b q; the factors are >= 0 on [-1, 1]."""
    q, factors = grid, {"1 - z": 0, "1 + z": 0}
    for name, root, sign in (("1 - z", 1, -1), ("1 + z", -1, 1)):    # 1 - z = -(z - 1), 1 + z = (z + 1)
        while (d := _divide_z(q, root)) is not None:
            q, factors[name] = [[sign * x for x in row] for row in d], factors[name] + 1
    Q = {}
    for j, row in enumerate(q):
        for i, v in enumerate(row):
            Q = P.add(Q, P.scale(P.mul(P.power(NU, i), P.power(Z, j)), v))
    return q, (" * ".join(f"({f})^{k}" for f, k in factors.items() if k) + " * Q").lstrip(" *"), Q


def _growth(spec: dict, nu: Fraction, z: Fraction) -> Fraction:
    """|g|^2 > 1 at nu and cos(theta) = z in [-1, 1], by replay.py from the spec's update (its response to
    the unit data, not the c_k of the normal form) and lam = nu/a; Failed if |g|^2 <= 1 there."""
    replay.in_range("cos(theta)", z, -1, 1)
    g2 = replay.amplification_squared(intern(checks.update(spec)), nu / replay.speed(checks.pde_flux(spec)), z)
    replay.require("|g|^2 exceeds 1", 1, "<", g2)
    return g2


def von_neumann(spec: dict) -> dict:
    r = spec.get("claims", {}).get("von_neumann_cfl")
    if r is None:
        return result("von_neumann", NOT_APPLICABLE, "von Neumann stability", "no CFL range claimed (claims.von_neumann_cfl)")
    lo, hi = (Fraction(x) for x in r)
    claim = f"von Neumann stable: |g(theta)|^2 <= 1 for every theta and every nu = a*dt/dx in [{lo}, {hi}]"
    if lo > hi:
        return checks.empty_range("von_neumann", claim, "von_neumann_cfl", lo, hi)
    got, bad = coefficients(spec, "von_neumann", claim)
    if bad:
        return bad
    a, c = got
    g2 = amplification_squared(c)
    G = P.add(P.const(1), g2, -1)
    wit = {"nu": f"{a}*lam (a = {a})", "coefficients": _show_coefficients(c), "z": "cos(theta)",
           "|g|^2": P.show(g2), "1 - |g|^2": P.show(G)}
    assumptions = ["periodic grid, constant coefficients: Fourier modes decouple, so |g| <= 1 is l2 stability",
                   "g depends on theta and nu only (not on dt), so |g| <= 1 is the von Neumann condition itself"]
    grid = _grid(G)
    if grid is None:
        return result("von_neumann", UNKNOWN, claim, "1 - |g|^2 is not a polynomial in nu and z", wit, assumptions)
    q, factored, Q = _strip(grid)
    wit["factored"], wit["Q"] = factored, P.show(Q)
    boxes, failing = _certify_box(q, (lo, hi), (Fraction(-1), Fraction(1)))
    if boxes is not None:
        wit["certificate"] = {"boxes": boxes, "rule": "every tensor Bernstein coefficient of Q on each box is >= 0, "
                              "and the boxes cover [lo, hi] x [-1, 1]; the stripped factors are >= 0 for z in [-1, 1]"}
        return result("von_neumann", VERIFIED, claim,
                      f"1 - |g|^2 = {wit['factored']} with Q >= 0 certified on {len(boxes)} box(es)", wit, assumptions)
    # simple points first: the ends and middle of the range, z = 0, then finer grids, then the failing boxes
    nus = list(dict.fromkeys([hi, lo, (lo + hi) / 2] + [lo + (hi - lo) * Fraction(t, 32) for t in range(33)]))
    zs = list(dict.fromkeys([Fraction(0), Fraction(1, 2), Fraction(-1, 2)] + [Fraction(t, 16) for t in range(-16, 17)]))
    pts = [(n, z) for n in nus for z in zs] + [((bn[0] + bn[1]) / 2, (bz[0] + bz[1]) / 2) for bn, bz in failing]
    first = None
    for n, z in pts:
        v = _value(grid, n, z)
        if v < 0:
            try:
                replay.in_range("nu", n, lo, hi)
                replay.agree("|g|^2", 1 - v, _growth(spec, n, z))
            except checks.NOT_CONFIRMED as ex:
                if checks.no_value(ex):          # a denominator of the spec vanishes here (lam = 0 at nu = 0): next
                    first = first or ex
                    continue
                return checks.unconfirmed("von_neumann", ex, claim, wit, assumptions)
            wit["counterexample"] = {"nu": str(n), "lam": str(n / a), "z = cos(theta)": str(z),
                                     "|g|^2": str(1 - v), "1 - |g|^2": str(v)}
            return result("von_neumann", REFUTED, claim,
                          f"|g|^2 = {1 - v} > 1 at nu = {n} (lam = {n / a}), cos(theta) = {z}", wit, assumptions)
    if first is not None:
        return checks.unconfirmed("von_neumann", first, claim, wit, assumptions)
    return result("von_neumann", UNKNOWN, claim,
                  f"no Bernstein certificate within {MAX_BOXES} boxes and no rational point with |g|^2 > 1 found",
                  wit, assumptions)


# ---------------------------------------------------------------- stability for all small CFL numbers

SMALL_NU = [Fraction(1, 2 ** k) for k in range(11)]            # 1, 1/2, ..., 2^-10
Z_TRIES = list(dict.fromkeys([Fraction(0), Fraction(1, 2), Fraction(-1, 2), Fraction(1), Fraction(-1)]
                             + [Fraction(t, 256) for t in range(-256, 257)]))


def von_neumann_small_cfl(spec: dict) -> dict:
    """Stability for every small enough CFL number: is there nu0 > 0 with 1 - |g|^2 >= 0 for every theta
    and every nu in (0, nu0]? Here s = |nu| = |a|*dt/dx with dt > 0, so for a < 0 the check works with
    nu = -s; below, nu means s.

    Refute. Write G(nu, z) = 1 - |g|^2 = sum_k q_k(z) nu^k (z = cos theta) and take the lowest k with
    q_k not identically 0. If q_k(z0) < 0 at an exact rational z0 in [-1, 1], let c = -q_k(z0) and
    M = max_{j > k} |q_j(z0)|, and nu1 = c/(c + 2M) (nu1 = 1 if M = 0). For 0 < nu <= nu1 < 1,
    sum_{j > k} |q_j(z0)| nu^(j-k) <= M nu/(1 - nu) <= M nu1/(1 - nu1) = c/2, so
    G(nu, z0) <= nu^k (-c + c/2) < 0. Every nu0 > 0 has some nu in (0, min(nu0, nu1)], so no nu0 works:
    REFUTED, with the witness (k, q_k, z0, q_k(z0), nu1) and exact spot values of G at rational nu in
    (0, nu1], so it can be checked without asymptotics. G is continuous, so G < 0 on an open set of
    theta around arccos(z0); on a periodic grid the Fourier modes are eigenvectors of the update, so
    once N is large enough for a grid mode 2 pi j/N to land there, that mode grows like |g|^n in every
    norm, the max norm included. So this also refutes max-norm stability.

    Verify. The von Neumann Bernstein certificate on [0, nu1] x [-1, 1] for nu1 = 1, 1/2, ..., 2^-10;
    the first that succeeds gives nu0 = nu1: VERIFIED, with the certificate as witness.

    Neither: UNKNOWN. In particular q_k >= 0 on [-1, 1] does not settle the claim when q_k has zeros
    in z, where higher terms decide, so the check does not read anything into it."""
    claim = ("stable for small CFL numbers: there is nu0 > 0 with |g(theta)| <= 1 for every theta and every "
             "nu = a*dt/dx, dt > 0, with 0 < |nu| <= nu0")
    got, bad = coefficients(spec, "von_neumann_small_cfl", claim)
    if bad:
        return bad
    a, c = got
    G = P.add(P.const(1), amplification_squared(c), -1)
    sign = 1 if a > 0 else -1
    Gs = P.subst(G, {"nu": P.scale(NU, sign)})                     # in s = |nu| >= 0
    wit = {"nu": f"{a}*lam (a = {a})", "coefficients": _show_coefficients(c), "z": "cos(theta)",
           "1 - |g|^2": P.show(G)}
    if sign < 0:
        wit["s = |nu| = -nu"] = "a < 0, so dt > 0 means nu < 0; below, nu stands for s and G(s, z) = 1 - |g|^2 at nu = -s"
        wit["G(s, z)"] = P.show(Gs)
    assumptions = ["periodic grid, constant coefficients: Fourier modes decouple, so |g| <= 1 is l2 stability",
                   "g depends on theta and nu only (not on dt), so the claim is about nu alone"]
    grid = _grid(Gs)
    if grid is None:
        return result("von_neumann_small_cfl", UNKNOWN, claim, "1 - |g|^2 is not a polynomial in nu and z", wit, assumptions)
    cols = [[row[i] for row in grid] for i in range(len(grid[0]))]     # cols[k][j]: coefficient of nu^k z^j
    at = lambda col, z: sum((v * z ** j for j, v in enumerate(col)), Fraction(0))
    def show_z(col):
        out = {}
        for j, v in enumerate(col):
            out = P.add(out, P.scale(P.power(Z, j), v))
        return P.show(out)
    k = next((i for i, col in enumerate(cols) if any(col)), None)
    if k is not None:
        z0 = next((z for z in Z_TRIES if at(cols[k], z) < 0), None)
        if z0 is not None:
            cneg = -at(cols[k], z0)
            M = max((abs(at(col, z0)) for col in cols[k + 1:]), default=Fraction(0))
            nu1 = Fraction(1) if M == 0 else cneg / (cneg + 2 * M)
            spots = {str(n): str(_value(grid, n, z0)) for n in (nu1, nu1 / 2, nu1 / 10)}
            if any(Fraction(v) >= 0 for v in spots.values()):           # the bound above says this cannot happen
                return result("von_neumann_small_cfl", UNKNOWN, claim, f"bound check failed at z0 = {z0}: {spots}",
                              wit, assumptions)
            try:        # the spot values only: "for every nu in (0, nu1]" rests on q_k, read off the normal form
                for s, v in spots.items():
                    replay.agree(f"|g|^2 at nu = {s}", 1 - Fraction(v), _growth(spec, sign * Fraction(s), z0))
            except checks.NOT_CONFIRMED as ex:
                return checks.unconfirmed("von_neumann_small_cfl", ex, claim, wit, assumptions)
            wit["refutation"] = {"k (lowest power of nu)": k, "q_k(z)": show_z(cols[k]), "z0 = cos(theta)": str(z0),
                                 "q_k(z0)": str(-cneg), "M = max_{j>k} |q_j(z0)|": str(M), "nu1": str(nu1),
                                 "bound": "G(nu, z0) <= -|q_k(z0)| nu^k / 2 < 0 for 0 < nu <= nu1",
                                 "G(nu, z0) at nu": spots}
            return result("von_neumann_small_cfl", REFUTED, claim,
                          f"G = 1 - |g|^2 has lowest term ({show_z(cols[k])})*nu^{k}, which is {-cneg} < 0 at "
                          f"cos(theta) = {z0}; so |g|^2 > 1 there for every nu in (0, {nu1}], and no nu0 works (replayed from the update "
                          f"as written: |g|^2 at nu = {', '.join(spots)}; not replayed: the bound for every nu "
                          "in the interval, which rests on the normal form)",
                          wit, assumptions + ["|g| > 1 on an open theta-set gives growth in every norm on a fine "
                                              "enough periodic grid, so max-norm stability is refuted too"])
    q, factored, Q = _strip(grid)
    wit["factored"], wit["Q"] = factored, P.show(Q)
    for nu1 in SMALL_NU:
        boxes, _ = _certify_box(q, (Fraction(0), nu1), (Fraction(-1), Fraction(1)))
        if boxes is not None:
            wit["nu0"] = str(nu1)
            wit["certificate"] = {"boxes": boxes, "rule": "every tensor Bernstein coefficient of Q on each box is >= 0, "
                                  f"and the boxes cover [0, {nu1}] x [-1, 1]; the stripped factors are >= 0 for z in [-1, 1]"}
            return result("von_neumann_small_cfl", VERIFIED, claim,
                          f"nu0 = {nu1}: 1 - |g|^2 = {factored} with Q >= 0 certified on [0, {nu1}] x [-1, 1] "
                          f"({len(boxes)} box(es))", wit, assumptions)
    if k is not None:
        wit["lowest term"] = {"k": k, "q_k(z)": show_z(cols[k])}
    return result("von_neumann_small_cfl", UNKNOWN, claim,
                  f"no rational z with q_k(z) < 0 and no Bernstein certificate on [0, nu1] for nu1 down to "
                  f"{SMALL_NU[-1]}", wit, assumptions)


# ---------------------------------------------------------------- scope of Lax-Richtmyer

SMOOTH_PROBLEMS = ("advection-sine",)


def lax_richtmyer_scope(spec: dict) -> dict:
    """Structural precondition for reading consistency + stability as convergence (Lax-Richtmyer):
    a linear constant-coefficient scheme, a convergence claim that is about refining dx at fixed dt/dx
    (the combined study) at the consistency order claimed, run at a dt/dx inside the claimed von Neumann
    range, on smooth data, on a periodic grid. VERIFIED when all hold; NOT_APPLICABLE (never a failure)
    otherwise. Periodicity is implicit in the convergence studies (they step with np.roll on the periodic
    unit interval, and advection-sine is periodic there), so only an explicit non-periodic
    `test.boundary` in the spec makes this NOT_APPLICABLE."""
    claim = "Lax-Richtmyer applies: linear constant-coefficient scheme, combined refinement at a dt/dx inside the claimed von Neumann range, smooth data"
    got, bad = coefficients(spec, "lax_richtmyer_scope", claim)
    if bad:
        return result("lax_richtmyer_scope", NOT_APPLICABLE, claim, bad["detail"])
    a, _ = got
    cl, test = spec.get("claims", {}), spec.get("test", {})
    order, p, r = cl.get("order", {}), cl.get("consistent_order"), cl.get("von_neumann_cfl")
    why = []
    if set(order) != {"combined"}:
        why.append(f"claimed studies {sorted(order)}: the theorem covers refining dx at fixed dt/dx (combined) only")
    if p is None or order.get("combined") != p:
        why.append(f"combined order {order.get('combined')} is not the claimed consistency order {p}")
    nu = a * Fraction(str(test["lam"])) if "lam" in test else None
    if r is None or nu is None or not Fraction(r[0]) <= nu <= Fraction(r[1]):
        why.append(f"the study's nu = {nu} is not inside the claimed von Neumann range {r}")
    if test.get("problem", {}).get("kind") not in SMOOTH_PROBLEMS:
        why.append("the test problem is not one of the smooth ones " + str(SMOOTH_PROBLEMS))
    if test.get("boundary", "periodic") != "periodic":
        why.append(f"boundary {test['boundary']!r}: the theorem is applied on periodic grids only")
    if why:
        return result("lax_richtmyer_scope", NOT_APPLICABLE, claim, "; ".join(why))
    return result("lax_richtmyer_scope", VERIFIED, claim, "every precondition holds (structural, exact)",
                  {"a": str(a), "nu of the study": str(nu), "von Neumann range": [str(x) for x in r],
                   "order": p, "problem": test["problem"]["kind"]})


# ---------------------------------------------------------------- TVD and the local maximum principle, linear schemes

def _tvd_setup(spec: dict, check: str, claim_of) -> tuple:
    """((lo, hi, a, {k: c_k}, claim), None) for a linear consistent scheme with claims.tvd_cfl, else (None, result)."""
    r = spec.get("claims", {}).get("tvd_cfl")
    if r is None:
        return None, result(check, NOT_APPLICABLE, "TVD", "no CFL range claimed (claims.tvd_cfl)")
    lo, hi = (Fraction(x) for x in r)
    claim = claim_of(lo, hi)
    if lo > hi:
        return None, checks.empty_range(check, claim, "tvd_cfl", lo, hi)
    got, bad = coefficients(spec, check, claim)
    if bad:
        return None, bad
    a, c = got
    total: P.Poly = {}
    for p in c.values():
        total = P.add(total, p)
    if total != P.const(1):
        return None, result(check, UNKNOWN, claim, f"sum_k c_k = {P.show(total)}, not 1: the equivalence needs "
                            "constants preserved (a consistent scheme)")
    return (lo, hi, a, c, claim), None


def negative_coefficient(c: dict, lo: Fraction, hi: Fraction) -> tuple[dict, tuple | None]:
    """Decide c_k(nu) >= 0 on [lo, hi] for every k, exactly: Bernstein on the whole interval, else the
    square-free/Sturm decision. (certificates, None), or (certificates, (k, nu, c_k(nu))) with c_k(nu) < 0
    at a rational nu inside (lo, hi)."""
    certs = {}
    for k in sorted(c):
        cl = checks.nu_coefficients(c[k])
        if cl is None:
            raise P.Undecided(f"coefficient c_{k} is not a polynomial in nu")
        b = checks.bernstein(cl, lo, hi)
        if min(b) >= 0:
            certs[k] = {"bernstein": [str(x) for x in b]}
            continue
        d = univariate.nonneg_on(cl, lo, hi)
        certs[k] = univariate.jsonable(d["certificate"])
        if not d["nonneg"]:
            x = d["counterexample"]["x"]
            if x == 0 and lo < hi:
                # nu = 0 is lam = 0, where a flux written with /lam has no value and the replay withdraws the
                # witness: c_k(0) < 0, so c_k < 0 at rational points near 0 inside the range too; take one
                x = next(y for k_ in range(1, 200) for y in ((hi - lo) / 2 ** k_, -(hi - lo) / 2 ** k_)
                         if lo <= y <= hi and checks._horner(cl, y) < 0)
            return certs, (k, x, checks._horner(cl, x))
    return certs, None


def _box_data(spec: dict, c: dict, a: Fraction, nu: Fraction) -> dict:
    """The box counterexample: u = 1 on cells 1..w, 0 elsewhere, on a periodic grid of N = 2w cells,
    stepped once with the spec's own update (Fraction arithmetic), cross-checked against the c_k."""
    from . import limiters
    ks = sorted(k for k in c if c[k])
    w = ks[-1] - ks[0] + 1
    n = 2 * w
    u = [Fraction(1 if 1 <= j <= w else 0) for j in range(n)]
    v = limiters._step(checks.update(spec), u, nu / a, checks.numerical_flux(spec))
    conv = [sum((P.evaluate(c[k], {"nu": nu}) * u[(i + k) % n] for k in c), Fraction(0)) for i in range(n)]
    if v != conv:
        raise P.Undecided("the update and its coefficients disagree on the box data")
    tv0, tv1 = limiters.total_variation(u), limiters.total_variation(v)
    return {"stencil width w": w, "periodic grid N = 2w": n, "nu": str(nu), "lam": str(nu / a),
            "periodic state u^n": [str(x) for x in u], "u^{n+1}": [str(x) for x in v],
            "TV(u^n)": str(tv0), "TV(u^{n+1})": str(tv1)}, tv1 > tv0


def tvd_linear(spec: dict) -> dict:
    """TVD for a linear consistent scheme, decided exactly: TV-nonincreasing for all data iff every
    c_k(nu) >= 0 on the claimed range (the theorem is stated with its row in claims.py). REFUTED comes with the box data and its TV before
    and after one step, at a rational nu where some c_k < 0."""
    from .limiters import tvd_claim
    got, bad = _tvd_setup(spec, "tvd_linear", lambda lo, hi: tvd_claim((lo, hi)))
    if bad:
        return bad
    lo, hi, a, c, claim = got
    try:
        certs, neg = negative_coefficient(c, lo, hi)
        wit = {"nu": f"{a}*lam (a = {a})", "coefficients": _show_coefficients(c), "sum_k c_k": "1",
               "nonnegativity": {f"c_{k}": v for k, v in certs.items()}}
        if neg is None:
            return result("tvd_linear", VERIFIED, claim,
                          f"every c_k(nu) >= 0 on [{lo}, {hi}] and sum_k c_k = 1: each step is a convex combination "
                          "of shifts, which does not increase the total variation", wit)
        k, nu, v = neg
        box, grows = _box_data(spec, c, a, nu)
    except P.Undecided as ex:
        return result("tvd_linear", UNKNOWN, claim, str(ex))
    wit.update(negative={"k": k, "nu": str(nu), "c_k(nu)": str(v)}, counterexample=box)
    try:
        replay.in_range("nu", nu, lo, hi)
        u = [Fraction(x) for x in box["periodic state u^n"]]
        new = replay.scalar_step(intern(checks.update(spec)), u, nu / replay.speed(checks.pde_flux(spec)))
        if [str(x) for x in new] != box["u^{n+1}"]:
            raise replay.Failed(f"u^(n+1): the search reported {box['u^{n+1}']}, the replay computes {[str(x) for x in new]}")
        replay.agree("TV(u^{n+1})", box["TV(u^{n+1})"], replay.total_variation(new))
        if grows:
            replay.require("the total variation rises", replay.total_variation(u), "<", replay.total_variation(new))
    except checks.NOT_CONFIRMED as ex:
        return checks.unconfirmed("tvd_linear", ex, claim, wit)
    if not grows:
        return result("tvd_linear", UNKNOWN, claim, f"c_{k}({nu}) = {v} < 0, but the box data did not increase "
                      "the total variation (a bug in this check)", wit)
    return result("tvd_linear", REFUTED, claim,
                  f"c_{k}(nu) = {v} < 0 at nu = {nu}: the box data on N = {box['periodic grid N = 2w']} periodic cells "
                  f"has TV {box['TV(u^n)']} before and {box['TV(u^{n+1})']} after one step", wit)


def max_principle_linear(spec: dict) -> dict:
    """The local maximum principle for a linear consistent scheme, decided exactly: it holds for all
    data iff every c_k(nu) >= 0 on the claimed range (see claims.py)."""
    def claim_of(lo, hi):
        return (f"local maximum principle: u_i^{{n+1}} lies between the smallest and largest values of its stencil "
                f"for every state and every nu = a*dt/dx in [{lo}, {hi}]")
    got, bad = _tvd_setup(spec, "max_principle_linear", claim_of)
    if bad:
        return bad
    lo, hi, a, c, claim = got
    try:
        certs, neg = negative_coefficient(c, lo, hi)
    except P.Undecided as ex:
        return result("max_principle_linear", UNKNOWN, claim, str(ex))
    wit = {"nu": f"{a}*lam (a = {a})", "coefficients": _show_coefficients(c), "sum_k c_k": "1",
           "nonnegativity": {f"c_{k}": v for k, v in certs.items()}}
    if neg is None:
        return result("max_principle_linear", VERIFIED, claim,
                      f"every c_k(nu) >= 0 on [{lo}, {hi}] and sum_k c_k = 1: u_i^{{n+1}} is a convex combination of "
                      "its stencil values", wit)
    k, nu, v = neg
    try:
        replay.in_range("nu", nu, lo, hi)
        got = replay.unit_response(intern(checks.update(spec)), k, nu / replay.speed(checks.pde_flux(spec)))
        replay.agree(f"c_{k}(nu)", v, got)
        replay.require("u_i^{n+1} is below the stencil's range [0, 1]", got, "<", 0)
    except checks.NOT_CONFIRMED as ex:
        return checks.unconfirmed("max_principle_linear", ex, claim, wit)
    ks = sorted(j for j in c if c[j])
    stencil = {f"u_(i{j:+d})" if j else "u_i": "1" if j == k else "0" for j in range(ks[0], ks[-1] + 1)}
    u = [Fraction(1 if j == k else 0) for j in range(ks[0], ks[-1] + 1)]
    got_v = sum((P.evaluate(c[j], {"nu": nu}) * u[j - ks[0]] for j in c), Fraction(0))
    wit.update(negative={"k": k, "nu": str(nu), "c_k(nu)": str(v)},
               counterexample={"nu": str(nu), "lam": str(nu / a), "stencil values": stencil, "u_i^{n+1}": str(got_v)})
    return result("max_principle_linear", REFUTED, claim,
                  f"c_{k}(nu) = {v} < 0 at nu = {nu}: with 1 at offset {k} and 0 elsewhere in the stencil, "
                  f"u_i^{{n+1}} = {got_v} < 0, below the stencil's range [0, 1]", wit)
