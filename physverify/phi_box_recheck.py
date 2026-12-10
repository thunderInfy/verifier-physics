"""Independent re-check of the certificates of physverify/phi_box.py, from the certificate alone.

Shares no code with phi_box.py. It has its own tokenizer and parser (min, max, minmod are nodes of their own here,
not |x| formulas), its own decimal reading (the S-digit rule of typed_entry, written again), its own slope -> phi
degree rule, its own text of the properties L1..L4, its own exact and interval evaluation, and its own derivation
of the rational function of every condition on every piece. Its polynomial arithmetic, gcd and root counts are
physverify/recheck_algebra.py's (Descartes' rule of signs with bisection, no Sturm sequence), since 2026-12-10; it
does not import physverify/schemes/univariate.py (Sturm counts), which phi_box.py uses, nor phi_box.py, and
tests/test_recheck_imports.py checks that over its whole import closure. Anything recheck_algebra does not settle
(Undecided) fails the re-check with its code, so the door prints UNKNOWN.

REFUTED: the box is re-read from the text and must equal the certificate's; at the certificate's r0 (inside the
condition's interval) our enclosure of the condition over the whole box must violate it (0 excluded for "=",
everything below 0 for ">="), and must meet the certificate's enclosure.

VERIFIED: the witness names exactly the box variables, each in its box; with the witness substituted:
  1. the certificate's breakpoints are sorted and disjoint; a rational one is a number, an irrational one an
     interval (a, b) holding exactly one root of the certificate's polynomial S (Descartes), S(a) S(b) != 0; every
     finite end of every condition's interval is a rational breakpoint;
  2. in each gap between breakpoints we take our OWN point x (the midpoint, or an end -+ 1 on a ray), read off the
     signs there of every |.|, min/max difference, minmod argument (innermost first), and derive each condition's
     rational function N/D; every switch, denominator and condition polynomial goes into our own critical product
     T. T must have no root in any gap (Descartes; a gap's end that is an interval end is included) and, inside an
     interval (a, b), only the certificate's root (every root of T there is a root of gcd(T, S));
  3. so on every gap the signs read at x hold throughout (induction from the innermost switch), and each condition
     is N/D there with N, D free of roots: ">=" holds iff N = 0 or the value at x is > 0; "=" iff N = 0;
  4. each rational breakpoint inside a condition's interval is checked by exact evaluation; at an irrational one
     inside, every denominator's rational function on the gap to the left must be non-zero at the root (gcd with S
     and a Descartes count), which makes the condition continuous there.
"""

from __future__ import annotations

import re
from fractions import Fraction

from .recheck_algebra import (Undecided, q_add, q_divmod, q_eval, q_gcd, q_mul, q_pow, q_roots, q_square_free,
                              q_trim)

F0, F1 = Fraction(0), Fraction(1)
_TOK = re.compile(r"\s*(\d+\.\d+|\d+|[A-Za-z_][A-Za-z0-9_]*|\*\*|[-+*/^(),])")
_FUN = {"abs": 1, "min": 2, "max": 2, "minmod": 2}


class _Bad(Exception):
    pass


class _Undef(Exception):
    pass


# ---------------------------------------------------------------- reading

def _tokens(s: str) -> list[str]:
    out, i, s = [], 0, s.strip()
    while i < len(s):
        m = _TOK.match(s, i)
        if not m:
            raise _Bad(f"unreadable text at {s[i:]!r}")
        out.append("^" if m[1] == "**" else m[1])
        i = m.end()
    return out


def _number(tok: str, S: int, boxes: list):
    if "." not in tok:
        return ("n", Fraction(int(tok)))
    ip, fp = tok.split(".")
    v = Fraction(int(ip + fp), 10 ** len(fp))
    if len((ip + fp).lstrip("0")) < S:
        return ("n", v)
    h = Fraction(5, 10 ** (len(fp) + 1))
    name = f"c{len(boxes) + 1}"
    boxes.append((name, v - h, v + h))
    return ("v", name)


def parse(text: str, S: int, names: set) -> tuple[tuple, list]:
    t, boxes, pos = _tokens(text), [], [0]

    def peek():
        return t[pos[0]] if pos[0] < len(t) else None

    def take(want=None):
        x = peek()
        if x is None or (want is not None and x != want):
            raise _Bad(f"expected {want!r}, got {x!r}")
        pos[0] += 1
        return x

    def expr():
        x = term()
        while peek() in ("+", "-"):
            op = take()
            x = (op, x, term())
        return x

    def term():
        x = unary()
        while peek() in ("*", "/"):
            op = take()
            x = (op, x, unary())
        return x

    def unary():
        if peek() == "-":
            take()
            return ("neg", unary())
        if peek() == "+":
            take()
            return unary()
        x = atom()
        if peek() == "^":
            take()
            x = ("^", x, exponent())
        return x

    def exponent():
        paren = peek() == "("
        if paren:
            take()
        sign = -1 if peek() == "-" else 1
        if sign < 0:
            take()
        k = take()
        if not k.isdigit():
            raise _Bad(f"exponent {k!r}: integers only")
        if paren:
            take(")")
        return sign * int(k)

    def atom():
        x = take()
        if x == "(":
            y = expr()
            take(")")
            return y
        if x[0].isdigit():
            return _number(x, S, boxes)
        if x in _FUN:
            take("(")
            args = [expr()]
            while peek() == ",":
                take()
                args.append(expr())
            take(")")
            if len(args) != _FUN[x]:
                raise _Bad(f"{x} takes {_FUN[x]} argument(s)")
            return (x, *args)
        if x not in names:
            raise _Bad(f"unknown name {x!r}")
        return ("v", x)

    e = expr()
    if peek() is not None:
        raise _Bad("trailing text")
    return e, boxes


def _subst(e: tuple, env: dict) -> tuple:
    if e[0] == "v":
        return env.get(e[1], e)
    if e[0] in ("n",):
        return e
    if e[0] == "^":
        return ("^", _subst(e[1], env), e[2])
    return (e[0], *[_subst(a, env) for a in e[1:]])


# ---------------------------------------------------------------- slope -> phi (degree rule)

def _deg(e: tuple):
    k = e[0]
    if k == "n":
        return "any" if e[1] == 0 else 0
    if k == "v":
        return 1 if e[1] in ("a", "b") else 0
    if k in ("neg", "abs"):
        return _deg(e[1])
    if k == "^":
        d = _deg(e[1])
        if d == "any":
            if e[2] <= 0:
                raise _Bad("0 to a non-positive power")
            return d
        return d * e[2]
    d1, d2 = _deg(e[1]), _deg(e[2])
    if k in ("+", "-", "min", "max", "minmod"):
        if "any" not in (d1, d2) and d1 != d2:
            raise _Bad(f"{k} of degrees {d1} and {d2}")
        return d2 if d1 == "any" else d1
    if k == "*":
        return "any" if "any" in (d1, d2) else d1 + d2
    if d2 == "any":
        raise _Bad("division by 0")
    return "any" if d1 == "any" else d1 - d2


# ---------------------------------------------------------------- the properties, written again

R = ("v", "r")


def _n(x):
    return ("n", Fraction(x))


def props(phi: tuple, prop: str) -> list:
    """[(name, rel, f, (lo, lo_in, hi, hi_in))]: f >= 0 or f = 0 on the interval; None is infinite."""
    pos = (F0, False, None, False)
    neg = ("phi(r) = 0 for r <= 0", "==", phi, (None, False, F0, True))
    if prop == "L1":
        return [neg, ("phi(r) >= 0 for r > 0", ">=", phi, pos),
                ("phi(r) <= min(2r, 2) for r > 0", ">=", ("-", ("min", ("*", _n(2), R), _n(2)), phi), pos)]
    if prop == "L2":
        return [("phi(1) = 1", "==", ("-", phi, _n(1)), (F1, True, F1, True))]
    if prop == "L3":
        return [("phi(1/r) = phi(r)/r for r > 0", "==",
                 ("-", _subst(phi, {"r": ("/", _n(1), R)}), ("/", phi, R)), pos)]
    if prop == "L4":
        a, b = (F0, False, F1, True), (F1, True, None, False)
        return [neg, ("phi(r) >= r on (0, 1]", ">=", ("-", phi, R), a),
                ("phi(r) <= min(2r, 1) on (0, 1]", ">=", ("-", ("min", ("*", _n(2), R), _n(1)), phi), a),
                ("phi(r) >= 1 on [1, inf)", ">=", ("-", phi, _n(1)), b),
                ("phi(r) <= min(r, 2) on [1, inf)", ">=", ("-", ("min", R, _n(2)), phi), b)]
    raise _Bad(f"property {prop!r}")


def _inside(x, J) -> bool:
    lo, li, hi, hn = J
    return (lo is None or x > lo or (li and x == lo)) and (hi is None or x < hi or (hn and x == hi))


# ---------------------------------------------------------------- evaluation

def _mm(x, y):
    if x > 0 and y > 0:
        return min(x, y)
    if x < 0 and y < 0:
        return max(x, y)
    return F0


def value(e: tuple, env: dict) -> Fraction:
    k = e[0]
    if k == "n":
        return e[1]
    if k == "v":
        return env[e[1]]
    if k == "neg":
        return -value(e[1], env)
    if k == "abs":
        return abs(value(e[1], env))
    if k == "^":
        x = value(e[1], env)
        if x == 0 and e[2] < 0:
            raise _Undef()
        return x ** e[2]
    x, y = value(e[1], env), value(e[2], env)
    if k == "/":
        if y == 0:
            raise _Undef()
        return x / y
    return {"+": lambda: x + y, "-": lambda: x - y, "*": lambda: x * y, "min": lambda: min(x, y),
            "max": lambda: max(x, y), "minmod": lambda: _mm(x, y)}[k]()


def interval(e: tuple, env: dict) -> tuple:
    k = e[0]
    if k == "n":
        return (e[1], e[1])
    if k == "v":
        return env[e[1]]
    if k == "neg":
        x = interval(e[1], env)
        return (-x[1], -x[0])
    if k == "abs":
        lo, hi = interval(e[1], env)
        return (lo, hi) if lo >= 0 else (-hi, -lo) if hi <= 0 else (F0, max(-lo, hi))
    if k == "^":
        x, n = interval(e[1], env), e[2]
        if n < 0:
            if x[0] <= 0 <= x[1]:
                raise _Undef()
            x, n = (1 / x[1], 1 / x[0]), -n
        if n == 0:
            return (F1, F1)
        ends = (x[0] ** n, x[1] ** n)
        if n % 2 == 0 and x[0] <= 0 <= x[1]:
            return (F0, max(ends))
        return (min(ends), max(ends))
    x, y = interval(e[1], env), interval(e[2], env)
    if k == "+":
        return (x[0] + y[0], x[1] + y[1])
    if k == "-":
        return (x[0] - y[1], x[1] - y[0])
    if k in ("min", "max", "minmod"):            # each is non-decreasing in both arguments
        f = {"min": min, "max": max, "minmod": _mm}[k]
        return (f(x[0], y[0]), f(x[1], y[1]))
    if k == "/":
        if y[0] <= 0 <= y[1]:
            raise _Undef()
        y = (1 / y[1], 1 / y[0])
    p = [x[0] * y[0], x[0] * y[1], x[1] * y[0], x[1] * y[1]]
    return (min(p), max(p))


# ---------------------------------------------------------------- rational functions on a gap

def _lowest(N, D):
    N, D = q_trim(N), q_trim(D)
    if not D:
        raise _Undef()
    if not N:
        return [], [F1]
    g = q_gcd(N, D)
    N, D = q_divmod(N, g)[0], q_divmod(D, g)[0]
    return [c / D[-1] for c in N], [c / D[-1] for c in D]


def _sg(q):
    N, D, x = q[0], q[1], q[2]
    v = q_eval(N, x) * q_eval(D, x)
    return (v > 0) - (v < 0)


def piece(e: tuple, env: dict, x: Fraction, polys: list, dens: dict) -> tuple[list, list]:
    """N/D of e on the gap of x, the switches decided by their signs at x; their polynomials go into polys,
    each denominator's (N, D) into dens (keyed by id of the node)."""
    k = e[0]
    if k == "n":
        return [e[1]] if e[1] else [], [F1]
    if k == "v":
        return ([F0, F1], [F1]) if e[1] == "r" else (([env[e[1]]] if env[e[1]] else []), [F1])
    if k == "neg":
        N, D = piece(e[1], env, x, polys, dens)
        return [-c for c in N], D
    if k == "^":
        N, D = piece(e[1], env, x, polys, dens)
        if e[2] < 0:
            polys += [N, D]
            dens[id(e)] = (N, D)
            return _lowest(q_pow(D, -e[2]), q_pow(N, -e[2]))
        return q_pow(N, e[2]), q_pow(D, e[2])
    if k == "abs":
        N, D = piece(e[1], env, x, polys, dens)
        polys += [N, D]
        return ([-c for c in N] if _sg((N, D, x)) < 0 else N), D
    a, b = piece(e[1], env, x, polys, dens), piece(e[2], env, x, polys, dens)
    if k in ("min", "max"):
        dN, dD = _lowest(q_add(q_mul(a[0], b[1]), q_mul(b[0], a[1]), -1), q_mul(a[1], b[1]))
        polys += [dN, dD]
        s = _sg((dN, dD, x))                       # sign of a - b
        return a if (s <= 0) == (k == "min") else b
    if k == "minmod":
        dN, dD = _lowest(q_add(q_mul(a[0], b[1]), q_mul(b[0], a[1]), -1), q_mul(a[1], b[1]))
        polys += [a[0], a[1], b[0], b[1], dN, dD]
        sa, sb, s = _sg((a[0], a[1], x)), _sg((b[0], b[1], x)), _sg((dN, dD, x))
        if sa > 0 and sb > 0:
            return a if s <= 0 else b
        if sa < 0 and sb < 0:
            return a if s >= 0 else b
        return [], [F1]
    if k == "+":
        return _lowest(q_add(q_mul(a[0], b[1]), q_mul(b[0], a[1])), q_mul(a[1], b[1]))
    if k == "-":
        return _lowest(q_add(q_mul(a[0], b[1]), q_mul(b[0], a[1]), -1), q_mul(a[1], b[1]))
    if k == "*":
        return _lowest(q_mul(a[0], b[0]), q_mul(a[1], b[1]))
    polys += [b[0], b[1]]                          # "/"
    dens[id(e)] = b
    if not q_trim(b[0]):
        raise _Undef()
    return _lowest(q_mul(a[0], b[1]), q_mul(a[1], b[0]))


def _pdeg(p) -> int:
    return len(q_trim(p)) - 1


def _zero_at(p, S, a, b) -> bool:
    """p = 0, or p shares a root with S in the open (a, b)."""
    p = q_trim(p)
    if not p:
        return True
    h = q_gcd(p, S)
    return _pdeg(h) > 0 and q_roots(h, a, b) > 0


# ---------------------------------------------------------------- the re-check

def _decision(c: dict, conds: list, env: dict) -> None:
    d = c["decision"]
    S = q_square_free([Fraction(v) for v in d["S"]]) if len(d["S"]) > 1 else [F1]
    if not S:
        raise _Bad("S is the zero polynomial")
    bps = []
    for b in d["breakpoints"]:
        if "r" in b:
            bps.append(("q", Fraction(b["r"]), Fraction(b["r"])))
        else:
            a, z = (Fraction(v) for v in b["root_in"])
            if _pdeg(S) < 1 or not a < z or q_eval(S, a) == 0 or q_eval(S, z) == 0 or q_roots(S, a, z) != 1:
                raise _Bad(f"interval ({a}, {z}) does not isolate one root of S")
            bps.append(("alg", a, z))
    for p, q in zip(bps, bps[1:]):
        if not (p[2] < q[1] or (p[2] == q[1] and p[0] == q[0] == "alg")):
            raise _Bad("breakpoints not sorted and disjoint")
    rationals = {b[1] for b in bps if b[0] == "q"}
    for _, _, _, J in conds:
        for e in (J[0], J[2]):
            if e is not None and e not in rationals:
                raise _Bad(f"interval end {e} is not a breakpoint")
    gaps = [(None if i == 0 else bps[i - 1], None if i == len(bps) else bps[i]) for i in range(len(bps) + 1)]
    polys, rows = [], []
    for lb, rb in gaps:
        lo, hi = (None if lb is None else lb[2]), (None if rb is None else rb[1])
        x = (F0 if lo is None and hi is None else hi - 1 if lo is None else lo + 1 if hi is None else (lo + hi) / 2)
        dens, fs = {}, {}
        for name, rel, f, J in conds:
            if _inside(x, J):
                fs[name] = piece(f, env, x, polys, dens)
                polys += list(fs[name])
        rows.append((x, fs, dens))
    T = [F1]
    for p in polys:
        if _pdeg(p) > 0:
            T = q_mul(T, q_square_free(p))
    if _pdeg(T) > 0:
        T = q_square_free(T)
        for lb, rb in gaps:
            lo, hi = (None if lb is None else lb[2]), (None if rb is None else rb[1])
            if q_roots(T, lo, hi):
                raise _Bad(f"a switch, denominator or condition polynomial has a root in the gap ({lo}, {hi})")
            for end, b in ((lo, lb), (hi, rb)):
                if b is not None and b[0] == "alg" and q_eval(T, end) == 0:
                    raise _Bad(f"a critical polynomial vanishes at the gap end {end}")
        for b in bps:
            if b[0] == "alg":
                h = q_gcd(T, S)
                nh = q_roots(h, b[1], b[2]) if _pdeg(h) > 0 else 0
                if q_roots(T, b[1], b[2]) != nh:
                    raise _Bad(f"a critical root in ({b[1]}, {b[2]}) other than the certificate's")
    for x, fs, _ in rows:
        for name, rel, f, J in conds:
            if name in fs:
                N, D = fs[name]
                ok = not N if rel == "==" else (not N or _sg((N, D, x)) > 0)
                if not ok:
                    raise _Bad(f"{name} fails on the gap around {x}")
    for i, b in enumerate(bps):
        for name, rel, f, J in conds:
            if b[0] == "q":
                if _inside(b[1], J):
                    try:
                        v = value(f, {**env, "r": b[1]})
                    except _Undef:
                        raise _Bad(f"{name} undefined at r = {b[1]}") from None
                    if v != 0 if rel == "==" else v < 0:
                        raise _Bad(f"{name} fails at r = {b[1]}")
            elif (J[0] is None or b[1] >= J[0]) and (J[2] is None or b[2] <= J[2]):
                dens = rows[i][2]
                for N, D in dens.values():
                    if _zero_at(N, S, b[1], b[2]) or _zero_at(D, S, b[1], b[2]):
                        raise _Bad(f"a denominator may vanish at the root in ({b[1]}, {b[2]})")


def recheck(c: dict) -> tuple[bool, str | None]:
    """(True, None) if the certificate stands, else (False, the reason)."""
    try:
        form, S = c["form"], c["S"]
        names = {"r"} if form == "phi" else {"a", "b"}
        e, boxes = parse(c["phi"], S, names)
        box = {n: (lo, hi) for n, lo, hi in boxes}
        if {n: [str(lo), str(hi)] for n, (lo, hi) in box.items()} != c["box"]:
            return False, "the certificate's box is not the box of the text"
        if form == "slope":
            if _deg(e) != 1:
                return False, "the slope limiter is not of degree 1"
            e = _subst(e, {"a": R, "b": _n(1)})
        conds = props(e, c["property"])
        if c["kind"] == "refuted":
            r0 = Fraction(c["r0"])
            hit = [x for x in conds if x[0] == c["condition"]]
            if not hit or not _inside(r0, hit[0][3]):
                return False, "no such condition at r0"
            _, rel, f, _ = hit[0]
            lo, hi = interval(f, {**box, "r": (r0, r0)})
            if not ((rel == "==" and not lo <= 0 <= hi) or (rel == ">=" and hi < 0)):
                return False, f"our enclosure [{lo}, {hi}] does not violate {c['condition']}"
            clo, chi = (Fraction(v) for v in c["enclosure"])
            if chi < lo or hi < clo:
                return False, "the certificate's enclosure does not meet ours"
            return True, None
        if c["kind"] != "verified":
            return False, "unknown certificate kind"
        w = {k: Fraction(v) for k, v in c["witness"].items()}
        if set(w) != set(box) or any(not box[k][0] <= v <= box[k][1] for k, v in w.items()):
            return False, "the witness is not a point of the box"
        _decision(c, conds, w)
        return True, None
    except Undecided as ex:
        return False, f"UNKNOWN ({ex.code}): {ex.why}"
    except (_Bad, _Undef, KeyError, ValueError, TypeError, ZeroDivisionError) as ex:
        return False, f"{type(ex).__name__}: {ex}"
