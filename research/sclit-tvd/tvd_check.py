"""Independent exact TVD evidence checker. Run python3 tvd_check.py --self-test.

check(row, proposed, verdict, lam=None) raises ValueError for unsupported
inputs or failed checks. Extra row and proposal metadata are ignored.
For 'sat' pass a rational step string, for 'unsat' omit it. The proposal
has stencil_order [um1,u0,up1], coefficient_order [constant,lam], three
coefficients pairs in those orders, boolean sum_identically_one, and domain
with a, nu_closed, lam_closed and excluded_lam. Numbers are signed decimal
integer strings or fractions with positive denominator. Both closed pairs
are increasing (ties allowed). Exclusions list all original denominator
roots, even outside the interval. For 'limiter' pass proposed=None and
omit lam. Only status 'checked' certifies evidence. 'unresolved' records
an inconclusive limiter replay. No search or SMT processing.

Deliberately narrow grammar for small inputs. Fixed parameters a,q,s
(a required), physical a*u, monomial denominators, square of constants,
constant abs/min/max/sqrt and homogeneous state expressions. The only
wide operation is a two-argument minmod in numerical fluxes. Bounds
may reject valid expressions requiring algebraic simplification.
"""
import ast
import json
import math
import operator
import re
import sys
from fractions import Fraction as Q

STENCIL = ("um1", "u0", "up1")
FACE = ("uL", "uR", "uLL")
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.Div: operator.truediv}


def require(test, reason):
    if not test:
        raise ValueError(reason)


def rational(s):
    require(type(s) is str and re.fullmatch(r"[+-]?[0-9]+(?:/[0-9]+)?", s),
            "expected rational string")
    try:
        return Q(s)
    except ZeroDivisionError as exc:
        raise ValueError("zero denominator") from exc


def numbers(xs):
    require(type(xs) is list, "expected list")
    return list(map(rational, xs))


def parse(s):
    require(type(s) is str and s.isascii(), "expected ASCII expression")
    try:
        return ast.parse(s.strip().replace("^", "**"), mode="eval").body
    except SyntaxError as exc:
        raise ValueError("invalid expression") from exc


def root(x):
    require(x >= 0, "negative radicand")
    r = Q(math.isqrt(x.numerator), math.isqrt(x.denominator))
    require(r*r == x, "irrational root")
    return r


def minmod(x, y):
    if x*y <= 0:
        return Q(0)
    return min(x, y) if x > 0 else max(x, y)


FUN = {"abs": (1, abs), "sqrt": (1, root), "min": (2, min),
       "max": (2, max), "minmod": (2, minmod)}


def evaluate(n, env):
    """Interpret an already validated original tree, with exact division."""
    if isinstance(n, ast.Constant):
        return Q(n.value)
    if isinstance(n, ast.Name):
        return env[n.id]
    if isinstance(n, ast.UnaryOp):
        x = evaluate(n.operand, env)
        return -x if isinstance(n.op, ast.USub) else x
    if isinstance(n, ast.Call):
        return FUN[n.func.id][1](*(evaluate(arg, env) for arg in n.args))
    x, y = evaluate(n.left, env), evaluate(n.right, env)
    if isinstance(n.op, ast.Pow):
        return x*x
    if isinstance(n.op, ast.Div):
        require(y != 0, "division by zero in original expression")
    return OPS[type(n.op)](x, y)


def analyze(tree, params, flux):
    """Return (wide, excluded). A triple (d,lo,hi) bounds each subtree.

    d=0 is scalar, d=1 is homogeneous linear in the permitted states.
    Powers of lam in its Laurent polynomial lie in [lo,hi]. Products
    add bounds, sums take their hull. A scalar with equal bounds is
    c*lam**lo, so evaluation at 1 determines c exactly. Every division
    is visited before its parent, preserving holes under cancellation.
    For minmod the triple above that node is only a syntactic marker
    for replay. It can never enter a divisor or a linear certificate.
    """
    excluded = set()
    wide = False
    states = FACE if flux else STENCIL

    def visit(n):
        nonlocal wide
        if isinstance(n, ast.Constant):
            require(type(n.value) is int, "integer literals only")
            return 0, 0, 0
        if isinstance(n, ast.Name):
            if n.id in params:
                return 0, 0, 0
            if n.id == "lam":
                return 0, 1, 1
            require(n.id in states, "unbound or unsupported name")
            return 1, 0, 0
        if isinstance(n, ast.UnaryOp):
            require(isinstance(n.op, (ast.UAdd, ast.USub)), "invalid unary op")
            return visit(n.operand)
        if isinstance(n, ast.Call):
            require(isinstance(n.func, ast.Name) and n.func.id in FUN
                    and not n.keywords and len(n.args) == FUN[n.func.id][0],
                    "unsupported call")
            args = [visit(arg) for arg in n.args]
            if n.func.id == "minmod":
                require(flux and args == [(1, 0, 0)]*2, "unsupported minmod")
                wide = True
                return 1, 0, 0
            require(all(b == (0, 0, 0) for b in args), "nonconstant call")
            evaluate(n, dict(params, lam=Q(1)))
            return 0, 0, 0
        require(isinstance(n, ast.BinOp), "unsupported syntax")
        d, l, h = visit(n.left)
        e, r, t = visit(n.right)
        if isinstance(n.op, (ast.Add, ast.Sub)):
            require(d == e, "inhomogeneous sum")
            return d, min(l, r), max(h, t)
        if isinstance(n.op, ast.Mult):
            require(d + e <= 1, "nonlinear product")
            return d + e, l + r, h + t
        if isinstance(n.op, ast.Div):
            require(e == 0 and r == t, "expected scalar monomial divisor")
            require(evaluate(n.right, dict(params, lam=Q(1))) != 0,
                    "identically zero divisor")
            if r != 0:
                excluded.add(Q(0))
            return d, l-r, h-r
        require(isinstance(n.op, ast.Pow) and (d, l, h) == (0, 0, 0)
                and isinstance(n.right, ast.Constant) and n.right.value == 2,
                "only fixed squares supported")
        return 0, 0, 0

    d, low, high = visit(tree)
    require(d == 1, "state dependence required")
    far = any(isinstance(n, ast.Name) and n.id == "uLL" for n in ast.walk(tree))
    require(far == wide, "unsupported stencil")
    if not wide:
        # For fluxes both faces have the same bounds. Multiplying their
        # difference by lam shifts both by one. Adding u0 contributes 0.
        require(low + int(flux) >= 0 and high + int(flux) <= 1,
                "update not proved affine in lam")
    return wide, sorted(excluded)


def prepare(row):
    require(isinstance(row, dict), "expected row")
    p = row.get("params")
    require(isinstance(p, dict) and "a" in p and p.keys() <= {"a", "q", "s"},
            "invalid parameters")
    params = {k: rational(v) for k, v in p.items()}
    a = params["a"]
    physical = parse(row.get("pde_flux"))
    require(a != 0 and ast.dump(physical) == ast.dump(parse("a*u")),
            "expected nonzero speed and a*u")
    claim = row.get("claim")
    require(type(claim) is str and claim.startswith("tvd_cfl "), "invalid claim")
    nu = numbers(json.loads(claim[len("tvd_cfl "):]))
    require(len(nu) == 2 and nu[0] <= nu[1], "invalid nu interval")
    interval = sorted(x/a for x in nu)
    scheme = row.get("scheme")
    require(type(scheme) is str, "missing scheme")
    kind, sep, expr = scheme.partition(":")
    require(sep and kind in ("update", "numerical_flux"), "invalid scheme")
    flux = kind == "numerical_flux"
    tree = parse(expr)
    wide, holes = analyze(tree, params, flux)
    require(interval[0] != interval[1] or interval[0] not in holes, "empty domain")

    def update(values, i, step):
        def at(j):
            return values[j % len(values)]

        def face(j):
            return evaluate(tree, dict(params, lam=step, uLL=at(j-1),
                                       uL=at(j), uR=at(j+1)))

        if flux:
            return at(i) - step*(face(i) - face(i-1))
        return evaluate(tree, dict(params, lam=step, um1=at(i-1),
                                   u0=at(i), up1=at(i+1)))

    domain = dict(a=a, nu_closed=nu, lam_closed=interval, excluded_lam=holes)
    return update, wide, domain


def interpolate(update):
    """Three unit states isolate the ordered weights by linearity.
    At center 1 on a ring of length 3 all three sites are distinct.
    Steps -1 and 1 avoid every possible pole. Even outside the claim,
    these determine the unique affine extension proved by analyze().
    """
    pairs = []
    for j in range(3):
        state = [Q(i == j) for i in range(3)]
        m, p = (update(state, 1, x) for x in (Q(-1), Q(1)))
        pairs.append([(p+m)/2, (p-m)/2])
    return pairs


def verify(proposed, domain, pairs):
    require(isinstance(proposed, dict)
            and proposed.get("stencil_order") == list(STENCIL)
            and proposed.get("coefficient_order") == ["constant", "lam"],
            "incorrect order")
    given = proposed.get("domain")
    require(isinstance(given, dict) and rational(given.get("a")) == domain["a"],
            "speed mismatch")
    for key in ("nu_closed", "lam_closed", "excluded_lam"):
        require(numbers(given.get(key)) == domain[key], "domain mismatch: " + key)
    cs = proposed.get("coefficients")
    require(type(cs) is list and [numbers(c) for c in cs] == pairs,
            "coefficient mismatch")
    one = list(map(sum, zip(*pairs))) == [1, 0]
    require(proposed.get("sum_identically_one") is one, "sum flag mismatch")
    return one


def tv(v):
    return sum(abs(x - v[i-1]) for i, x in enumerate(v))


def strings(xs):
    return list(map(str, xs))


def check(row, proposed, verdict, lam=None):
    """Return JSON-ready evidence. See module docstring for the contract."""
    update, wide, domain = prepare(row)
    require(verdict in ("sat", "unsat", "limiter") and wide == (verdict == "limiter")
            and (lam is not None) == (verdict == "sat"), "invalid mode or step")
    lo, hi = domain["lam_closed"]
    result = dict(status="checked", verdict=verdict,
                  domain={k: str(v) if k == "a" else strings(v)
                          for k, v in domain.items()})
    if wide:
        require(proposed is None, "unexpected limiter proposal")
        step, state = hi, [Q(0), Q(1)]
    else:
        pairs = interpolate(update)
        one = verify(proposed, domain, pairs)
        result.update(coefficients=list(map(strings, pairs)), sum_identically_one=one,
                      stencil_order=list(STENCIL), coefficient_order=["constant", "lam"])
        if verdict == "unsat":
            endpoints = []
            for x in (lo, hi):
                weights = [b + m*x for b, m in pairs]
                bound = sum(map(abs, weights))
                require(bound <= 1, "endpoint bound exceeds one")
                endpoints.append(dict(lam=str(x), nu=str(x*domain["a"]),
                                      weights=strings(weights), sum_abs=str(bound)))
            result.update(endpoints=endpoints, proof=(
                "The sum of absolute affine weights is convex, so its endpoint "
                "maximum bounds the entire interval including limits at holes. "
                "Periodic differencing commutes with every stencil shift. "
                "Each shift preserves the difference l1 norm, so the triangle "
                "inequality bounds output TV by this sum times input TV on "
                "every finite periodic grid, even with repeated sites."))
            return result
        step, state = rational(lam), list(map(Q, [0, 0, 0, 1, 1, 1]))
    require(lo <= step <= hi and step not in domain["excluded_lam"], "invalid step")
    out = [update(state, i, step) for i in range(len(state))]
    before, after = tv(state), tv(out)
    result.update(lam=str(step), nu=str(step*domain["a"]), inputs=strings(state),
                  outputs=strings(out), tv_before=str(before), tv_after=str(after))
    if after <= before:
        require(wide, "no strict TV increase")
        result["status"] = "unresolved"
    return result


def self_test():
    def test(condition):
        if not condition:
            raise AssertionError("synthetic check failed")

    def reject(*args):
        try:
            check(*args)
        except ValueError:
            return
        raise AssertionError("accepted invalid evidence")

    row = dict(params={"a": "1"}, pde_flux="a*u", claim='tvd_cfl ["0","1"]',
               scheme="numerical_flux: (uL-uR)/(4*lam)")
    domain = dict(a="1", nu_closed=["0", "1"], lam_closed=["0", "1"],
                  excluded_lam=["0"])
    proposal = dict(stencil_order=["um1", "u0", "up1"],
                    coefficient_order=["constant", "lam"], domain=domain,
                    coefficients=[["1/4", "0"], ["1/2", "0"], ["1/4", "0"]],
                    sum_identically_one=True)
    proof = check(row, proposal, "unsat")
    test([e["sum_abs"] for e in proof["endpoints"]] == ["1", "1"])
    reject(row, dict(proposal, domain=dict(domain, excluded_lam=[])), "unsat")
    reject(row, dict(proposal, sum_identically_one=1), "unsat")
    reject(row, proposal, "unsat", "1")
    reject(dict(row, claim='tvd_cfl ["0","0"]'), proposal, "unsat")
    reject(row, None, "limiter")

    negative = dict(row, params={"a": "-2"},
                    scheme="numerical_flux: -sqrt(a^2)*uL")
    signed = dict(domain, a="-2", lam_closed=["-1/2", "0"], excluded_lam=[])
    up = dict(proposal, domain=signed,
              coefficients=[["0", "-2"], ["1", "2"], ["0", "0"]])
    test(check(negative, up, "unsat")["endpoints"][0]["weights"] == ["1", "0", "0"])
    reject(negative, dict(up, coefficients=up["coefficients"][::-1]), "unsat")
    reject(negative, dict(up, domain=dict(signed, lam_closed=["0", "1/2"])), "unsat")
    reject(negative, up, "sat", "-1/4")

    # Signed step with an expanding right-neighbor difference.
    right = dict(negative, scheme="numerical_flux: a*uR")
    right_weights = dict(up, coefficients=[["0", "0"], ["1", "-2"], ["0", "2"]])
    signed_run = check(right, right_weights, "sat", "-1/4")
    test(signed_run["outputs"] == ["0", "0", "-1/2", "1", "1", "3/2"]
         and signed_run["tv_after"] == "4")
    reject(right, right_weights, "unsat")
    reject(right, right_weights, "sat", "1/4")

    growth = dict(row, scheme="update: (1 + lam/lam)*u0")
    double = dict(proposal, sum_identically_one=False,
                  coefficients=[["0", "0"], ["2", "0"], ["0", "0"]])
    replay = check(growth, double, "sat", "2/4")
    test(replay["tv_after"] == "4" and replay["outputs"] == list("000222"))
    reject(growth, double, "unsat")
    reject(growth, dict(double, sum_identically_one=True), "sat", "1")
    for step in (None, "0", "-1", "3/2", "1/0", "0.5", 1):
        reject(growth, double, "sat", step)

    plain = dict(domain, excluded_lam=[])
    identity = dict(proposal, domain=plain,
                    coefficients=[["0", "0"], ["1", "0"], ["0", "0"]])
    for expr in ("u0", "(abs(a)+min(a,0))*u0/max(a,1)"):
        test(check(dict(row, scheme="update: "+expr), identity, "unsat")["status"]
             == "checked")
    # Several impostors agree at both samples on every unit vector.
    for expr in ("lam*lam*u0", "u0*u0", "u0+um1*up1", "abs(u0)",
                 "u0+1", "u0+unknown", "u0/(a-a)", "sqrt(2)*u0",
                 "u0/(lam+2)", "u0**1", "u0.real", "True*u0", "f(u0)"):
        reject(dict(row, scheme="update: "+expr), identity, "unsat")
    for expr in ("lam*uL", "uLL", "uL/(lam*lam)"):
        reject(dict(row, scheme="numerical_flux: "+expr), identity, "unsat")
    reject(dict(row, scheme="update: u0", pde_flux="a*u+1"), identity, "unsat")

    wide = dict(row, scheme="numerical_flux: minmod(uR-uL,uLL-uL)")
    result = check(wide, None, "limiter")
    test(result["outputs"] == ["-2", "3"] and result["tv_after"] == "10")
    quiet = dict(row, scheme="numerical_flux: minmod(uR-uL,uL-uLL)")
    test(check(quiet, None, "limiter")["status"] == "unresolved")
    reject(wide, identity, "unsat")
    test(minmod(-3, -2) == -2 and minmod(0, 1) == 0)
    json.dumps([result, proof, replay])
    print("Synthetic tests passed")


if __name__ == "__main__":
    if sys.argv[1:] != ["--self-test"]:
        raise SystemExit("Usage: python3 tvd_check.py --self-test")
    self_test()
