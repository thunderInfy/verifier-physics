"""A spec and a claim kind, as ONE first-order sentence over the reals. The document is ENCODING.md, next to
this file: every rule here is a line there.

A sentence is `for all vars: (every hyp holds) -> concl`, read over the points where every term of it has a
value (no division by zero). Terms and formulas are nested tuples:

    term     Fraction | variable name | ("+", t, ...) | ("-", t, t) | ("*", t, ...) | ("/", t, t) | ("abs", t)
    formula  ("<=", t, t) | ("<", t, t) | ("=", t, t) | ("and", f, ...) | ("or", f, ...) | ("not", f)

Three readers of a sentence: `show` (text), `truth` (exact, at a rational point) and `smt` (the SMT-LIB text of
its negation, with `abs` and `/` replaced by case splits and defining equations).

The only thing taken from the checker is the parser of an expression string, `physverify.expr.parse`. Nothing
else of `physverify` is imported (tests/test_differential.py scans the imports of this file)."""

from fractions import Fraction as Q

from physverify.expr import parse

STENCIL = ("um2", "um1", "u0", "up1", "up2")          # u_{i-2} .. u_{i+2}
ZERO, ONE = Q(0), Q(1)


class NotEncoded(Exception):
    """The spec or the kind is outside what this file translates; the message says why."""


class Undefined(Exception):
    """A term has no value at the point (a zero denominator)."""


# ---------------------------------------------------------------- from the parser's tree to a term

def term(e, env):
    """The tree of `physverify.expr.parse` as a term; every name has to be in `env` (name -> term)."""
    k, a = e.kind, [term(x, env) for x in e.args]
    if k == "var":
        if e.name not in env:
            raise NotEncoded(f"the symbol {e.name} has no meaning here")
        return env[e.name]
    if k == "lit":
        return Q(e.q)
    if k == "neg":
        return ("*", Q(-1), a[0])
    if k in ("add", "sub", "mul", "div"):
        return ({"add": "+", "sub": "-", "mul": "*", "div": "/"}[k], *a)
    if k == "powi":
        p = ("*", *a * abs(e.q)) if e.q else ONE
        return p if e.q >= 0 else ("/", ONE, p)
    if k == "sqrt" and e.args[0].kind == "powi" and e.args[0].q == 2:
        return ("abs", term(e.args[0].args[0], env))      # sqrt(x^2); abs, min, max, minmod are parsed into it
    raise NotEncoded(f"{k} is outside the polynomial fragment (only sqrt of a square is read)")


def names(t):
    return {t} if isinstance(t, str) else set() if isinstance(t, Q) else set().union(*map(names, t[1:]))


def sub(t, env):
    return env.get(t, t) if isinstance(t, str) else t if isinstance(t, Q) else (t[0], *(sub(x, env) for x in t[1:]))


def d(t, x):
    """The derivative in x of a term that is a polynomial in x."""
    if isinstance(t, (Q, str)):
        return ONE if t == x else ZERO
    op, a = t[0], t[1:]
    if op in "+-":
        return (op, *(d(y, x) for y in a))
    if op == "*":
        return ("+", *(("*", *a[:i], d(y, x), *a[i + 1:]) for i, y in enumerate(a)))
    if op == "/" and x not in names(a[1]):
        return ("/", d(a[0], x), a[1])
    raise NotEncoded(f"no derivative in {x} of a term with {op}")


# ---------------------------------------------------------------- three readers of a sentence

def value(t, pt):
    if isinstance(t, Q):
        return t
    if isinstance(t, str):
        return pt[t]
    op, v = t[0], [value(x, pt) for x in t[1:]]
    if op == "+":
        return sum(v, ZERO)
    if op == "-":
        return v[0] - v[1]
    if op == "abs":
        return abs(v[0])
    if op == "/":
        if v[1] == 0:
            raise Undefined(show(t[2]))
        return v[0] / v[1]
    out = ONE
    for x in v:
        out *= x
    return out


def truth(f, pt):
    op, a = f[0], f[1:]
    if op in ("and", "or", "not"):
        r = [truth(x, pt) for x in a]                       # every part is evaluated: a part without a value raises
        return all(r) if op == "and" else any(r) if op == "or" else not r[0]
    x, y = value(a[0], pt), value(a[1], pt)
    return x <= y if op == "<=" else x < y if op == "<" else x == y


def member(s, pt):
    """Is the point in the quantified domain: every term has a value there and every hypothesis holds."""
    try:
        truth(s["concl"], pt)
        return all([truth(h, pt) for h in s["hyp"]])
    except Undefined:
        return False


def violates(s, pt):
    """Does the point contradict the sentence: a member of the domain at which the conclusion is false."""
    return member(s, pt) and not truth(s["concl"], pt)


def show(x):
    if isinstance(x, Q):
        return str(x) if x >= 0 else f"({x})"
    if isinstance(x, str):
        return x
    op, a = x[0], [show(y) for y in x[1:]]
    if op in ("abs", "not"):
        return f"{op}({a[0]})"
    return "(" + f" {op} ".join(a) + ")"


def _num(q):
    s = str(abs(q.numerator)) if q.denominator == 1 else f"(/ {abs(q.numerator)} {q.denominator})"
    return s if q >= 0 else f"(- {s})"


def smt(s):
    """The negation of the sentence as an SMT-LIB script without `check-sat`: satisfiable iff the sentence
    fails. `abs(x)` becomes a new variable t with (x >= 0 and t = x) or (x <= 0 and t = -x); `n/d` becomes a new
    variable q with d != 0 and q*d = n (a constant d: multiplication by 1/d; the constant 0: no point)."""
    return _smt(s["vars"], [*s["hyp"], ("not", s["concl"])])


def denominators(s):
    """The denominators of the sentence that go to the well-formedness question (ENCODING.md, convention 1):
    every term d of a quotient n/d, in a hypothesis or the conclusion, nested ones included, that is not a
    rational constant and has a variable other than lam, or no variable at all. In order, each once."""
    out = []

    def walk(t):
        if isinstance(t, (Q, str)):
            return
        if t[0] == "/" and not isinstance(t[2], Q) and (names(t[2]) - {"lam"} or not names(t[2])) and t[2] not in out:
            out.append(t[2])
        for x in t[1:]:
            walk(x)

    for f in [*s["hyp"], s["concl"]]:
        walk(f)
    return out


def smt_zero(s, d):
    """The existential question of convention 1 as an SMT-LIB script: is there a point of the domain (every
    hypothesis has a value and holds) at which d has a value and is 0? Satisfiable iff d vanishes there."""
    return _smt(s["vars"], [*s["hyp"], ("=", d, ZERO)])


def zero_at(s, d, pt):
    """Exact check of a witness of `smt_zero`: every hypothesis holds at pt and d has the value 0 there."""
    try:
        return all([truth(h, pt) for h in s["hyp"]]) and value(d, pt) == 0
    except Undefined:
        return False


def _smt(vs, formulas):
    """Every formula asserted, as SMT-LIB without `check-sat`; the case splits and quotients as in `smt`."""
    aux, out = {}, []

    def tm(t):
        if isinstance(t, Q):
            return _num(t)
        if isinstance(t, str):
            return t
        op, a = t[0], t[1:]
        if op == "/" and isinstance(a[1], Q):
            if a[1] == 0:
                out.append("(assert false)")
                return tm(a[0])
            return f"(* {_num(1 / a[1])} {tm(a[0])})"
        if op not in ("abs", "/"):
            return tm(a[0]) if len(a) == 1 else f"({op} {' '.join(map(tm, a))})"
        if t not in aux:
            x = [tm(y) for y in a]
            v = aux[t] = f"aux{len(aux)}"
            out.append(f"(assert (or (and (>= {x[0]} 0) (= {v} {x[0]})) (and (<= {x[0]} 0) (= {v} (- {x[0]})))))"
                       if op == "abs" else f"(assert (and (distinct {x[1]} 0) (= (* {v} {x[1]}) {x[0]})))")
        return aux[t]

    def fm(f):
        return f"({f[0]} {' '.join(map(fm if f[0] in ('and', 'or', 'not') else tm, f[1:]))})"

    out += [f"(assert {fm(f)})" for f in formulas]
    decl = [f"(declare-const {v} Real)" for v in [*vs, *aux.values()]]
    return "\n".join(["(set-logic QF_NRA)", *decl, *out]) + "\n"


def well_formed(s):
    """The rule of ENCODING.md, section 2: a member of the domain, found among the listed points by exact
    evaluation, or the reason there is none. No solver is asked."""
    if s["empty"]:
        return {"well_formed": "no", "why": s["empty"]}
    for pt in s["seeds"]:
        if member(s, pt):
            return {"well_formed": "yes", "witness": {k: str(v) for k, v in pt.items()}}
    return {"well_formed": "no", "why": f"no member among the {len(s['seeds'])} points tried (emptiness not shown)"}


# ---------------------------------------------------------------- the parts of a scalar spec

def scalar(spec):
    """f(u), F(uLL, uL, uR, uRR) or None, H(states) and the stencil names H reads; params are substituted."""
    try:
        par = {k: Q(v) for k, v in spec.get("params", {}).items()}
    except (ValueError, TypeError) as ex:
        raise NotEncoded(f"a param that is no number: {ex}")
    if isinstance(spec["pde"]["flux"], list):
        raise NotEncoded("systems are not encoded")
    fe, sch = parse(spec["pde"]["flux"]), spec["scheme"]

    def f(u):
        return term(fe, {**par, "u": u})

    if "numerical_flux" in sch:
        Fe = parse(sch["numerical_flux"])

        def F(LL, L, R, RR):
            return term(Fe, {**par, "lam": "lam", "uLL": LL, "uL": L, "uR": R, "uRR": RR})

        def H(s):          # u_i - lam*(F_{i+1/2} - F_{i-1/2})
            return ("-", s["u0"], ("*", "lam", ("-", F(s["um1"], s["u0"], s["up1"], s["up2"]),
                                                F(s["um2"], s["um1"], s["u0"], s["up1"]))))
    else:
        He, F = parse(sch["update"]), None

        def H(s):
            return term(He, {**par, "lam": "lam", **s})
    used = [n for n in STENCIL if n in names(H({n: n for n in STENCIL}))]
    return f, F, H, used


def _at(used, of):
    """A stencil: the names H reads get of(name), the others 0 (H does not read them)."""
    return {n: of(n) if n in used else ZERO for n in STENCIL}


def _seeds(vs, specials, values=(ZERO, ONE, Q(-1), Q(1, 2))):
    """Candidate members of a domain: each choice of the special variables, with every other variable = v."""
    return [{**{x: v for x in vs}, **sp} for sp in specials for v in values]


def _sentence(vs, hyp, concl, specials, empty=None, relation="equivalent", **kw):
    return {"vars": vs, "hyp": hyp, "concl": concl, "seeds": _seeds(vs, specials, **kw), "empty": empty,
            "relation": relation}


def _nu_range(spec, key, f):
    """The hypotheses of a claim on a range of nu = a*dt/dx, a = f(1) - f(0); and the conjunct f(w) = a*w."""
    if key not in spec.get("claims", {}):
        raise NotEncoded(f"claims.{key} is absent")
    lo, hi = (Q(x) for x in spec["claims"][key])
    a = value(f(ONE), {}) - value(f(ZERO), {})
    hyp = [("<=", lo, "nu"), ("<=", "nu", hi), ("=", "nu", ("*", a, "lam"))]
    specials = [{"nu": n, "lam": n / a} for n in (lo, hi, (lo + hi) / 2)] if a else []
    empty = f"the range [{lo}, {hi}] of claims.{key} has lo > hi: no nu" if lo > hi else None
    return hyp, ("=", f("w"), ("*", a, "w")), specials, empty


def _bound(c, key):
    return f"the bound {c} of claims.{key} is negative: no state has lam*abs(.) <= {c}" if c < 0 else None


def _lams(c):
    return [{"lam": x} for x in (ONE, Q(1, 2), c, c / 2, c / 4, Q(1, 100)) if x > 0]


# ---------------------------------------------------------------- the kinds (ENCODING.md, section 3)

def consistent(spec):
    f, F, H, used = scalar(spec)
    if F is None:
        raise NotEncoded("consistency of an update (its flux has to be recovered first)")
    vs = ["w"] + ["lam"] * ("lam" in names(F("w", "w", "w", "w")))
    return _sentence(vs, [], ("=", F("w", "w", "w", "w"), f("w")), [{}])


def positive_under_cfl(spec):
    f, F, H, used = scalar(spec)
    hyp, flin, sp, empty = _nu_range(spec, "positive_cfl", f)
    hyp += [("<=", ZERO, n) for n in used]
    return _sentence(["nu", "lam", "w", *used], hyp, ("and", ("<=", ZERO, H(_at(used, str))), flin), sp, empty)


def local_max_principle_under_cfl(spec):
    f, F, H, used = scalar(spec)
    hyp, flin, sp, empty = _nu_range(spec, "tvd_cfl", f)
    hyp += [g for n in used for g in (("<=", "m", n), ("<=", n, "M"))]
    h = H(_at(used, str))
    return _sentence(["nu", "lam", "w", "m", "M", *used], hyp, ("and", ("<=", "m", h), ("<=", h, "M"), flin),
                     [{**x, "m": Q(-1), "M": ONE} for x in sp], empty)


def tvd_under_cfl(spec, sentence="grid", N=5):
    f, F, H, used = scalar(spec)
    hyp, flin, sp, empty = _nu_range(spec, "tvd_cfl", f)
    if sentence == "harten_upwind":       # u_i' = u_i - C*(u_i - u_{i-1}) with 0 <= C <= 1, written without C
        h = H(_at(used, str))
        D, G = ("-", "u0", "um1"), ("-", "u0", h)
        concl = ("and", ("<=", ZERO, ("*", G, D)), ("<=", ("*", G, D), ("*", D, D)),
                 ("or", ("not", ("=", D, ZERO)), ("=", G, ZERO)), flin)
        # D reads u_{i-1} and u_i whether or not H does (corrected 2026-12-01: they were left unquantified)
        vs = [n for n in STENCIL if n in used or n in ("um1", "u0")]
        return _sentence(["nu", "lam", "w", *vs], hyp, concl, sp, empty, relation="sufficient")
    v = [f"v{i}" for i in range(N)]
    new = [H({n: v[(i + k) % N] for n, k in zip(STENCIL, range(-2, 3))}) for i in range(N)]

    def tv(x):
        return ("+", *(("abs", ("-", x[(i + 1) % N], x[i])) for i in range(N)))

    return _sentence(["nu", "lam", "w", *v], hyp, ("and", ("<=", tv(new), tv(v)), flin), sp, empty,
                     relation="necessary")


def von_neumann_stable_under_cfl(spec):
    f, F, H, used = scalar(spec)
    hyp, flin, sp, empty = _nu_range(spec, "von_neumann_cfl", f)
    c2, s2 = ("-", ("*", "c", "c"), ("*", "s", "s")), ("*", Q(2), "s", "c")
    cos = dict(zip(STENCIL, (c2, "c", ONE, "c", c2)))                      # cos(k*theta), k = -2 .. 2
    sin = dict(zip(STENCIL, (("*", Q(-1), s2), ("*", Q(-1), "s"), ZERO, "s", s2)))
    re, im = H(cos), H(sin)
    xs, ys = _at(used, lambda n: "x_" + n), _at(used, lambda n: "y_" + n)
    additive = ("=", H({n: ("+", xs[n], ys[n]) for n in STENCIL}), ("+", H(xs), H(ys)))
    hyp.append(("=", ("+", ("*", "c", "c"), ("*", "s", "s")), ONE))
    vs = ["nu", "lam", "w", "c", "s", *(p + n for p in ("x_", "y_") for n in used)]
    return _sentence(vs, hyp, ("and", ("<=", ("+", ("*", re, re), ("*", im, im)), ONE), additive, flin),
                     [{**x, "c": ONE, "s": ZERO} for x in sp], empty)


def consistent_order_p(spec):
    f, F, H, used = scalar(spec)
    if "consistent_order" not in spec.get("claims", {}):
        raise NotEncoded("claims.consistent_order is absent")
    p, a = int(spec["claims"]["consistent_order"]), value(f(ONE), {}) - value(f(ZERO), {})
    exact = [("=", H({n: Q(k) ** j for n, k in zip(STENCIL, range(-2, 3))}),
              ("*", *[("*", Q(-1), "nu")] * j) if j else ONE) for j in range(p + 1)]
    return _sentence(["nu", "lam", "w"], [("=", "nu", ("*", a, "lam"))],
                     ("and", *exact, ("=", f("w"), ("*", a, "w"))), [{"nu": a, "lam": ONE}] if a else [])


def monotone_under_cfl(spec):
    f, F, H, used = scalar(spec)
    if "monotone_cfl" not in spec.get("claims", {}):
        raise NotEncoded("claims.monotone_cfl is absent")
    c, df = Q(spec["claims"]["monotone_cfl"]), d(f("u"), "u")
    hyp = [("<", ZERO, "lam")] + [("<=", ("*", "lam", ("abs", sub(df, {"u": n}))), c) for n in (*used, "t")]
    s = _at(used, str)
    steps = [("or", ("<", "t", n), ("<=", H(s), H({**s, n: "t"}))) for n in used]
    return _sentence(["lam", "t", *used], hyp, ("and", *steps), _lams(c), _bound(c, "monotone_cfl"))


def entropy_stable_tadmor(spec):
    f, F, H, used = scalar(spec)
    if F is None or names(F("uLL", "uL", "uR", "uRR")) & {"uLL", "uRR"}:
        raise NotEncoded("Tadmor's inequality is stated for a two-point numerical flux F(uL, uR)")
    es = spec.get("claims", {}).get("entropy_stability") or {}
    eta, q = (term(parse(es.get(k, default)), {"u": "u"}) for k, default in (("eta", "u^2/2"), ("q", "u^3/3")))
    v = d(eta, "u")
    psi = ("-", ("*", v, f("u")), q)
    jump = [("-", sub(g, {"u": "uR"}), sub(g, {"u": "uL"})) for g in (v, psi)]
    pair = [("=", sub(d(q, "u"), {"u": "w"}), sub(("*", v, d(f("u"), "u")), {"u": "w"})),
            ("<=", ZERO, sub(d(v, "u"), {"u": "w"}))]
    hyp, empty = [("<", ZERO, "lam")], None
    if "cfl" in es:
        c = Q(es["cfl"])
        hyp += [("<=", ("*", "lam", ("abs", n)), c) for n in ("uL", "uR")]
        empty = _bound(c, "entropy_stability.cfl")
    Qd = ("-", jump[1], ("*", jump[0], F(ZERO, "uL", "uR", ZERO)))        # [psi] - [v]*F = -[v]*(F - F*)
    return _sentence(["lam", "w", "uL", "uR"], hyp, ("and", ("<=", ZERO, Qd), *pair),
                     _lams(Q(es.get("cfl", 1))), empty)


def cell_average_max_principle(spec, claim=0):
    r = spec["reconstruction"]
    k, cells = int(r["degree"]), {}

    def functional(j, y):               # p_j(y) or the average of p_j over [-1/2, 1/2]; p_j = sum_d coef*y^d
        p = cells.setdefault(j, [f"p{'m' * (j < 0)}{abs(j)}_{e}" for e in range(k + 1)])
        w = [(Q(1, 2) ** e / (e + 1) if e % 2 == 0 else ZERO) if y == "avg" else Q(y) ** e for e in range(k + 1)]
        return ("+", *(("*", x, c) for x, c in zip(w, p)))

    env = {"lam": "lam", **{n: functional(int(j), y) for n, (j, y) in r["values"].items()}}
    lo, hi = (Q(x) for x in spec["claims"][claim]["lam"])
    upd, hs = term(parse(r["update"]), env), [term(parse(h), env) for h in r["hypotheses"]]
    hyp = [("<=", lo, "lam"), ("<=", "lam", hi), ("<=", "m", "M")] + [g for h in hs for g in (("<=", "m", h), ("<=", h, "M"))]
    empty = (f"the range [{lo}, {hi}] of claims[].lam has lo > hi: no lam" if lo > hi else
             "the list reconstruction.hypotheses has no entry" if not hs else None)
    vs = ["lam", "m", "M", *(x for p in cells.values() for x in p)]
    const = {x: (ONE if x.endswith("_0") else ZERO) for p in cells.values() for x in p}     # every p_j = 1
    return _sentence(vs, hyp, ("and", ("<=", "m", upd), ("<=", upd, "M")),
                     [{**const, "lam": x, "m": ONE, "M": ONE} for x in (lo, hi, (lo + hi) / 2)], empty, values=(ZERO,))


KINDS = {g.__name__: g for g in (consistent, positive_under_cfl, local_max_principle_under_cfl, tvd_under_cfl,
                                 von_neumann_stable_under_cfl, consistent_order_p, monotone_under_cfl,
                                 entropy_stable_tadmor, cell_average_max_principle)}


def encode(spec, kind, **variant):
    """The sentence of (spec, kind): a dict with vars, hyp, concl, relation (of the sentence to the claim:
    equivalent, necessary or sufficient), seeds and empty (for `well_formed`). Raises NotEncoded."""
    if kind not in KINDS:
        raise NotEncoded(f"the kind {kind} is not encoded (ENCODING.md, section 5)")
    try:
        return KINDS[kind](spec, **variant)
    except (KeyError, ValueError, TypeError, Undefined) as ex:
        raise NotEncoded(f"the spec cannot be read: {type(ex).__name__}: {ex}")
