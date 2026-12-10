"""Expression trees for the round-2 review generator, and their exact / high-precision evaluation.

Our own code; imports nothing from benchmark/ec_s4/reader/. A node is a tuple (op, *args):

  ('var', name)            a primitive state variable (rho_ll, v1_rr, p_ll, h_rr, ue_ll ...) or a binding name
  ('const', Fraction)      a rational constant
  ('param', 'gamma'|'g')   the system parameter
  ('nrm', i)               component i of the normal direction
  ('add', a, b) ('sub', a, b) ('mul', a, b) ('div', a, b) ('neg', a) ('pow', a, k: int)
  ('log', a) ('sqrt', a) ('inv', a)
  ('mean', kind, a, b)     kind: arith (a+b)/2, log (log mean), ilog (1 / log mean), geo sqrt(a b), prod a b,
                           third (a+b)/3 (only used for the 'same-named local helper' trap)
  ('muladd', a, b, c) ('fma', a, b, c)   a*b + c
  ('surf', kind, *args)    a surface form: the printer writes a specific Julia text, whose Julia meaning is the
                           semantics given in SURF (see SEMANTICS.md)

A flux is a dict:
  system      'burgers' | 'euler1d' | 'euler2d' | 'euler3d' | 'swe1d' | 'swe2d'
  direction   'orientation' | 'normal'
  bindings    [(name, node)], evaluated in order (a later binding of a name overwrites it, as in Julia)
  branches    {o: {'bindings': [...], 'out': [nodes]}}; o is 1..d for 'orientation', 'n' for 'normal'
  plus optional printing-only fields (see r2_printer.py) that never change the meaning unless listed in SEMANTICS.md.
"""
from __future__ import annotations

import copy
from fractions import Fraction

import mpmath

DPS = 60


class Undefined(Exception):
    """The formula is not defined at this point (division by zero, log or sqrt of a non-positive number)."""


class JuliaError(Exception):
    """Julia would raise an error evaluating this text (e.g. calling a local Float64 value)."""


def V(name):
    return ("var", name)


def C(x):
    return ("const", Fraction(x))


def add(a, b):
    return ("add", a, b)


def sub(a, b):
    return ("sub", a, b)


def mul(a, b):
    return ("mul", a, b)


def div(a, b):
    return ("div", a, b)


def neg(a):
    return ("neg", a)


def pw(a, k):
    return ("pow", a, k)


def mean(kind, a, b):
    return ("mean", kind, a, b)


HALF = C(Fraction(1, 2))
GAMMA = ("param", "gamma")
GRAV = ("param", "g")


def gm1():
    return sub(GAMMA, C(1))


# ------------------------------------------------------------------------------------------------ numbers

def _mpf(x):
    if isinstance(x, Fraction):
        return mpmath.mpf(x.numerator) / x.denominator
    return x


def _both_exact(a, b):
    return isinstance(a, Fraction) and isinstance(b, Fraction)


def n_add(a, b):
    return a + b if _both_exact(a, b) else _mpf(a) + _mpf(b)


def n_sub(a, b):
    return a - b if _both_exact(a, b) else _mpf(a) - _mpf(b)


def n_mul(a, b):
    return a * b if _both_exact(a, b) else _mpf(a) * _mpf(b)


def n_div(a, b):
    if b == 0:
        raise Undefined("division by zero")
    return a / b if _both_exact(a, b) else _mpf(a) / _mpf(b)


def n_pow(a, k):
    if k < 0 and a == 0:
        raise Undefined("zero to a negative power")
    return a ** k if isinstance(a, Fraction) else _mpf(a) ** k


def _isqrt_exact(q: Fraction):
    import math
    n, d = q.numerator, q.denominator
    rn, rd = math.isqrt(n), math.isqrt(d)
    if rn * rn == n and rd * rd == d:
        return Fraction(rn, rd)
    return None


def n_sqrt(a):
    if a < 0:
        raise Undefined("sqrt of a negative number")
    if isinstance(a, Fraction):
        r = _isqrt_exact(a)
        if r is not None:
            return r
    return mpmath.sqrt(_mpf(a))


def n_log(a):
    if a <= 0:
        raise Undefined("log of a non-positive number")
    if a == 1:
        return Fraction(0)
    return mpmath.log(_mpf(a))


def n_lnmean(a, b):
    """The logarithmic mean (a - b) / (ln a - ln b), extended by a at a = b; computed as
    (a - b) / (2 atanh((a - b) / (a + b))), which is accurate also when a and b are close."""
    if a <= 0 or b <= 0:
        raise Undefined("log mean of a non-positive number")
    if a == b:
        return a
    z = n_div(n_sub(a, b), n_add(a, b))
    return _mpf(n_sub(a, b)) / (2 * mpmath.atanh(_mpf(z)))


def n_mean(kind, a, b):
    if kind == "arith":
        return n_div(n_add(a, b), Fraction(2))
    if kind == "third":
        return n_div(n_add(a, b), Fraction(3))
    if kind == "prod":
        return n_mul(a, b)
    if kind == "geo":
        return n_sqrt(n_mul(a, b))
    if kind == "log":
        return n_lnmean(a, b)
    if kind == "ilog":
        return n_div(Fraction(1), n_lnmean(a, b))
    raise ValueError(kind)


# ------------------------------------------------------------------------------------------------ surface forms
# kind -> (arity, semantic function on the evaluated children). The Julia text of each is in r2_printer.Printer.surf;
# the Julia rule that makes text and semantics agree is in SEMANTICS.md.

SURF = {
    "juxt_recip": (1, lambda x: n_div(Fraction(1), x)),                 # (2 / 2x)          == 1/x
    "juxt_sq_over": (1, lambda x: n_div(n_mul(Fraction(2), n_pow(x, 2)), n_mul(Fraction(2), x))),   # (2x^2 / 2x) == x
    "juxt_pair": (1, lambda x: n_sub(n_mul(Fraction(3), x), n_mul(Fraction(2), x))),        # (3x - 2x)         == x
    "negpow": (1, lambda x: n_mul(Fraction(-1), n_pow(x, 2))),                     # (-x^2)            == -(x^2)
    "negneg_pow": (1, lambda x: n_pow(x, 2)),                            # (-(-x^2))         == x^2
    "pow_m1": (2, lambda a, x: n_mul(a, n_div(Fraction(1), x))),         # a * x^-1          == a/x
    "abcd_pres": (3, lambda p, q, c: n_mul(n_div(n_mul(p, c), c), q)),   # (p) * c / c * (q) == p q
    "abcd_trap": (3, lambda p, q, c: n_mul(n_div(n_mul(n_mul(n_mul(p, q), c), c), c), c)),  # p q c c / c * c
    "ldiv": (2, lambda n, d: n_div(n, d)),                               # (d) \ (n)         == n/d
    "ldiv_trap": (2, lambda n, d: n_div(d, n)),                          # (n) \ (d)         == d/n
    "abs2": (1, lambda x: n_pow(x, 2)),                                  # abs2(x)
    "inv": (1, lambda x: n_div(Fraction(1), x)),                         # inv(x)
    "dot": (2, lambda a, b: n_mul(a, b)),                                # (a) .* (b)
    "rat_slash": (1, lambda x: n_div(x, Fraction(2))),                   # (x) / 4//2        == x/2
    "rat_coef": (1, lambda x: n_mul(Fraction(1, 2), x)),                 # 1//2 * (x)
    "intdiv_coef": (1, lambda x: n_mul(Fraction(1, 2), x)),              # 1/2 * (x)
    "f32_pair": (1, None),                                               # (3f1 - 2f1)       == 10 (Float32 literals)
    "intdiv_trap": (1, lambda x: n_div(Fraction(1), n_mul(Fraction(2), x))),       # 1/2x              == 1/(2x)
}


# ------------------------------------------------------------------------------------------------ evaluation

def ev(node, env):
    op = node[0]
    if op == "var":
        if node[1] not in env:
            raise KeyError(node[1])
        v = env[node[1]]
        if v == "ERROR":
            raise JuliaError(node[1])
        return v
    if op == "const":
        return node[1]
    if op == "param":
        return env["$" + node[1]]
    if op == "nrm":
        return env[f"$n{node[1]}"]
    if op == "add":
        return n_add(ev(node[1], env), ev(node[2], env))
    if op == "sub":
        return n_sub(ev(node[1], env), ev(node[2], env))
    if op == "mul":
        return n_mul(ev(node[1], env), ev(node[2], env))
    if op == "div":
        return n_div(ev(node[1], env), ev(node[2], env))
    if op == "neg":
        x = ev(node[1], env)
        return -x
    if op == "pow":
        return n_pow(ev(node[1], env), node[2])
    if op == "log":
        return n_log(ev(node[1], env))
    if op == "sqrt":
        return n_sqrt(ev(node[1], env))
    if op == "inv":
        return n_div(Fraction(1), ev(node[1], env))
    if op == "mean":
        return n_mean(node[1], ev(node[2], env), ev(node[3], env))
    if op in ("muladd", "fma"):
        return n_add(n_mul(ev(node[1], env), ev(node[2], env)), ev(node[3], env))
    if op == "surf":
        kind = node[1]
        if kind == "call_local_value":       # Julia: calling a Float64 local raises a MethodError
            raise JuliaError("call of a local value")
        if kind == "call_scope_leak":        # Julia: a global function naming a caller's local: UndefVarError
            raise JuliaError("undefined global in a helper")
        if kind == "f32_pair":                # the text has no variable: 3f<k> - 2f<k> = 10^k
            return Fraction(10) ** int(node[2][1][1:])
        ar, fn = SURF[kind]
        return fn(*[ev(c, env) for c in node[2:2 + ar]])
    raise ValueError(op)


def eval_flux(flux, env, o):
    """The output vector of the flux for direction o (an orientation or 'n') at env (atoms and parameters)."""
    env = dict(env)
    for name, node in flux["bindings"]:
        env[name] = ev(node, env)
    br = flux["branches"][o]
    for name, node in br["bindings"]:
        env[name] = ev(node, env)
    return [ev(x, env) for x in br["out"]]


# ------------------------------------------------------------------------------------------------ tree utilities

def children(node):
    """(index, child) pairs of the sub-nodes of node."""
    op = node[0]
    if op in ("var", "const", "param", "nrm"):
        return []
    if op == "pow":
        return [(1, node[1])]
    if op == "mean":
        return [(2, node[2]), (3, node[3])]
    if op == "surf":
        return [(i, c) for i, c in enumerate(node) if i >= 2 and isinstance(c, tuple)]
    return [(i, c) for i, c in enumerate(node) if i >= 1 and isinstance(c, tuple)]


def walk(node, path=()):
    yield path, node
    for i, c in children(node):
        yield from walk(c, path + (i,))


def replace_at(node, path, new):
    if not path:
        return new
    i = path[0]
    lst = list(node)
    lst[i] = replace_at(node[i], path[1:], new)
    return tuple(lst)


def roots(flux):
    """(loc, node) for every expression root of the flux; loc addresses it for set_root."""
    out = [(("bind", i), n) for i, (_, n) in enumerate(flux["bindings"])]
    for o, br in flux["branches"].items():
        out += [(("bbind", o, i), n) for i, (_, n) in enumerate(br["bindings"])]
        out += [(("out", o, k), n) for k, n in enumerate(br["out"])]
    return out


def sites(flux):
    """(loc, path, node) for every node of every expression root."""
    for loc, r in roots(flux):
        for path, n in walk(r):
            yield loc, path, n


def get_root(flux, loc):
    if loc[0] == "bind":
        return flux["bindings"][loc[1]][1]
    if loc[0] == "bbind":
        return flux["branches"][loc[1]]["bindings"][loc[2]][1]
    return flux["branches"][loc[1]]["out"][loc[2]]


def set_root(flux, loc, node):
    f = copy.deepcopy(flux)
    if loc[0] == "bind":
        name = f["bindings"][loc[1]][0]
        f["bindings"][loc[1]] = (name, node)
    elif loc[0] == "bbind":
        bl = f["branches"][loc[1]]["bindings"]
        bl[loc[2]] = (bl[loc[2]][0], node)
    else:
        f["branches"][loc[1]]["out"][loc[2]] = node
    return f


def replace_site(flux, loc, path, new):
    return set_root(flux, loc, replace_at(get_root(flux, loc), path, new))


def vars_in(node):
    return {n[1] for _, n in walk(node) if n[0] == "var"}


def substitute(node, mapping):
    """Replace ('var', name) by mapping[name] everywhere (used to inline branch-local bindings)."""
    if node[0] == "var" and node[1] in mapping:
        return mapping[node[1]]
    ch = children(node)
    if not ch:
        return node
    lst = list(node)
    for i, c in ch:
        lst[i] = substitute(c, mapping)
    return tuple(lst)
