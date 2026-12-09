"""Independent re-check of a reading (b) verdict of physverify/identify.py, from the input and the certificate alone.

Imports nothing from the package: Python's Fraction, ast and re only. It shares no code with identify.py, irk.py,
irk_imex.py or imex_box.py (tests/test_identify_recheck.py reads this file's import statements and checks that).

WHAT IT DISCHARGES, AND WHAT IT DOES NOT. A (b) verdict says: IF each listed literal equals the listed algebraic
number (the polynomial's root in its isolating interval), THEN the pair has (VERIFIED) or lacks (REFUTED) order p.
This module re-checks that conditional statement. It does NOT re-check the identification itself, i.e. that the
claimed polynomial is the only admissible one within H_max (the search over candidates of identify.py stays
trusted, and the identification stays an assumption of the verdict).

INPUT. recheck(inp, verdict): inp = {"literals": {name: decimal text}, "A_E", "b_E", "A_I", "b_I"} (the
literal-variable form identify.decide_imex_b reads), verdict = its output (verdict, p, certificate).

THE CHECKS, in order. Any failure gives FAILED; the first unsupported case gives NOT RECHECKED.
0. The verdict is VERIFIED or REFUTED (an UNKNOWN asserts nothing conditional: NOT RECHECKED), the certificate's p
   is the verdict's, and 1 <= p <= 3 (our tree counts).
1. Reading the entries (our own reader): Python's ast with "^" read as "**"; integers (digits only), names of
   listed literals (NFKC, as Python reads identifiers), inline decimal constants d.ddd (each occurrence its own
   variable "<entry>#k", k = 1, 2, ... left to right in the entry text; identical texts are not tied), unary
   +/-, + - * / (and // read as exact division), and ** with a non-negative integer constant exponent. A whole
   entry on or above the diagonal of A_E or A_I that is a decimal equal to 0 is an exact structural zero. The
   variables are the literals used by some entry; they must be exactly the certificate's "assumed" list, with the
   same literal texts, and n_variables must be their number.
2. Each assumed literal: the printed box [v - h, v + h], h = 5 * 10^-(k+1) for k digits after the point, from the
   text (our own Fractions); the claimed integer polynomial P (coeffs low -> high, degree >= 1); P irreducible
   over Q (degree 1: always; 2: the discriminant is not a square; 3: no rational root, by the rational-root test;
   4: UNSUPPORTED -> NOT RECHECKED); P has exactly one real root in the closed box (our Sturm sequence over
   Fractions, plus the endpoint); that root lies in the claimed isolating interval (P has exactly one root in box
   intersect interval); the claimed root index equals 1 + the number of real roots below that root.
3. The field: Q, or one quadratic field Q(sqrt d), d the square-free part of a discriminant. Elements are pairs
   (a, b) = a + b sqrt d with Fractions a, b (d not a square, so zero iff a = b = 0; inverse by the conjugate). A
   degree-2 literal is (-B +- k sqrt d) / (2A) for P = A x^2 + B x + C, B^2 - 4AC = k^2 d; the sign is the one
   whose value lies in the box, decided exactly (the sign of x + y sqrt d - q from squares, no float). A cubic or
   quartic literal, or two quadratic literals with different d (a compositum): NOT RECHECKED.
   If the certificate names a field (generator, monic polynomial, members' power-basis coordinates), they must
   agree: the generator's monic polynomial vanishes at our value of the generator, and every member's
   coordinates give our value of that member.
4. Every entry evaluated in the field (a division by 0 fails); A_E must be strictly lower triangular. The
   embedded imex_order certificate's tables, read in the power basis of its generator, must equal ours.
5. Our coloured trees of order <= p: grafting an E or I leaf onto every node of the trees one order down, counted
   against OEIS A038055 (2, 4, 14). Residual sum_i b^{col(root)}_i Phi_i(t) - 1/gamma(t), Phi_i(t) = prod over
   children ch of sum_j A^{col(ch)}_ij Phi_j(ch), gamma of the uncoloured shape (autonomous form). All zero ->
   VERIFIED; else REFUTED naming the first nonzero tree by (order, label), a label "E[c1,c2]" with children's
   labels sorted. It must equal the certificate's verdict, and for REFUTED the certificate's failing tree.

OUTPUT. {"status": "RECHECKED" | "FAILED" | "NOT RECHECKED", "reason": str | None, "checked": [str, ...]}.
Never raises: a malformed certificate fails the re-check.
"""

from __future__ import annotations

import ast
import re
import unicodedata
from fractions import Fraction

RECHECKED, FAILED, NOT_RECHECKED = "RECHECKED", "FAILED", "NOT RECHECKED"
_COUNTS = {1: 2, 2: 4, 3: 14}                    # OEIS A038055, orders 1..3
_DEC = re.compile(r"^\s*([+-]?)(\d+)\.(\d+)\s*$")
_DEC_BARE = re.compile(r"^\d+\.\d+$")


class _Fail(Exception):
    pass


class _NotRechecked(Exception):
    pass


# ---------------------------------------------------------------- printed box

def printed_box(text: str) -> tuple[Fraction, Fraction]:
    """[lo, hi] of a printed decimal: value +- 5 * 10^-(k+1), k = digits after the point."""
    m = _DEC.match(text) if isinstance(text, str) else None
    if not m:
        raise _Fail(f"{text!r} is not a decimal literal d.ddd")
    k = len(m[3])
    v = Fraction(int(m[2] + m[3]), 10 ** k) * (-1 if m[1] == "-" else 1)
    h = Fraction(5, 10 ** (k + 1))
    return v - h, v + h


# ---------------------------------------------------------------- polynomials over Q (low -> high)

def _strip(p):
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return p


def _ev(p, x):
    acc = Fraction(0)
    for c in reversed(p):
        acc = acc * x + c
    return acc


def _deriv(p):
    return [k * p[k] for k in range(1, len(p))]


def _rem(a, b):
    a = [Fraction(x) for x in a]
    while len(a) >= len(b) and a:
        q = a[-1] / b[-1]
        sh = len(a) - len(b)
        for k in range(len(b)):
            a[sh + k] -= q * b[k]
        a = _strip(a)
    return a


def _sturm(p):
    seq = [[Fraction(c) for c in p], [Fraction(c) for c in _deriv(p)]]
    while len(seq[-1]) > 1:
        r = _rem(seq[-2], seq[-1])
        if not r:
            break
        seq.append([-c for c in r])
    return seq


def _changes(seq, x):
    signs = [s for s in (_ev(q, x) for q in seq) if s != 0]
    return sum(1 for a, b in zip(signs, signs[1:]) if (a > 0) != (b > 0))


def _count(seq, lo, hi):
    """Distinct real roots of seq[0] in (lo, hi]."""
    return _changes(seq, lo) - _changes(seq, hi)


def _closed_count(p, lo, hi):
    """Distinct real roots of p in [lo, hi]."""
    return _count(_sturm(p), lo, hi) + (1 if _ev(p, lo) == 0 else 0)


def _cauchy(p):
    return 1 + max(abs(Fraction(c) / p[-1]) for c in p[:-1])


def _isqrt_exact(n: int):
    if n < 0:
        return None
    r = _isqrt(n)
    return r if r * r == n else None


def _isqrt(n: int) -> int:
    if n < 2:
        return n
    x = 1 << ((n.bit_length() + 1) // 2)
    while True:
        y = (x + n // x) // 2
        if y >= x:
            return x
        x = y


def _divisors(n: int):
    n = abs(n)
    out = set()
    k = 1
    while k * k <= n:
        if n % k == 0:
            out.update((k, n // k))
        k += 1
    return out


def irreducible(coeffs) -> bool | None:
    """Irreducible over Q (integer coefficients, low -> high): True / False, None for degree >= 4 (UNSUPPORTED)."""
    d = len(coeffs) - 1
    if d == 1:
        return True
    if d == 2:
        c, b, a = coeffs
        return _isqrt_exact(b * b - 4 * a * c) is None
    if d == 3:
        if coeffs[0] == 0:
            return False
        if max(abs(coeffs[0]), abs(coeffs[3])) > 10 ** 12:
            return None
        for q in _divisors(coeffs[3]):
            for pp in _divisors(coeffs[0]):
                for s in (1, -1):
                    if _ev(coeffs, Fraction(s * pp, q)) == 0:
                        return False
        return True
    return None


def _squarefree(n: int) -> tuple[int, int]:
    """(k, d) with n = k^2 d, d square-free (n != 0)."""
    sign = -1 if n < 0 else 1
    n, k, f = abs(n), 1, 2
    while f * f <= n:
        while n % (f * f) == 0:
            n //= f * f
            k *= f
        f += 1
    return k, sign * n


# ---------------------------------------------------------------- Q(sqrt d)

class Quad:
    """a + b sqrt d, d square-free and not 1 (d = 0 stands for Q: every b is then 0)."""

    def __init__(self, d: int):
        self.d = d

    def c(self, q):
        return (Fraction(q), Fraction(0))

    def add(self, x, y):
        return (x[0] + y[0], x[1] + y[1])

    def neg(self, x):
        return (-x[0], -x[1])

    def mul(self, x, y):
        return (x[0] * y[0] + self.d * x[1] * y[1], x[0] * y[1] + x[1] * y[0])

    def is_zero(self, x):
        return x[0] == 0 and x[1] == 0

    def inv(self, x):
        n = x[0] * x[0] - self.d * x[1] * x[1]
        if n == 0:
            raise _Fail("division by 0 in an entry")
        return (x[0] / n, -x[1] / n)

    def sign_minus(self, x, q):
        """Sign of x - q for a rational q, exact: x - q = u + w sqrt d."""
        u, w = x[0] - q, x[1]
        if w == 0 or self.d == 0:
            return (u > 0) - (u < 0)
        su, sw = (u > 0) - (u < 0), (w > 0) - (w < 0)
        if su == 0 or su == sw:
            return sw if su == 0 else su
        t = u * u - w * w * self.d          # |u| vs |w| sqrt d
        return su if t > 0 else sw

    def show(self, x):
        return [str(x[0]), str(x[1])]


def _quad_root(coeffs, lo, hi, F):
    c, b, a = (Fraction(x) for x in coeffs)
    k, d = _squarefree(int(b * b - 4 * a * c))
    if d != F.d:
        raise _NotRechecked(f"quadratic field Q(sqrt {d}) is not Q(sqrt {F.d}): a compositum")
    hits = []
    for s in (1, -1):
        x = (-b / (2 * a), s * k / (2 * a))
        if F.sign_minus(x, lo) >= 0 and F.sign_minus(x, hi) <= 0:
            hits.append(x)
    if len(hits) != 1:
        raise _Fail(f"{len(hits)} roots of the quadratic in the box by the closed form")
    return hits[0]


# ---------------------------------------------------------------- coloured trees

def _label(t):
    col, kids = t
    return col if not kids else col + "[" + ",".join(sorted(_label(k) for k in kids)) + "]"


def _norm(t):
    return (t[0], tuple(sorted((_norm(k) for k in t[1]), key=_label)))


def _graft(t):
    col, kids = t
    for c in "EI":
        yield (col, kids + ((c, ()),))
    for i, k in enumerate(kids):
        for g in _graft(k):
            yield (col, kids[:i] + (g,) + kids[i + 1:])


def _size(t):
    return 1 + sum(_size(k) for k in t[1])


def _gamma(t):
    g = _size(t)
    for k in t[1]:
        g *= _gamma(k)
    return g


def coloured_trees(p: int) -> list:
    """[(order, label, tree)] of every E/I-coloured rooted tree with at most p nodes, sorted by (order, label);
    counts checked against OEIS A038055."""
    level = {c: (c, ()) for c in "EI"}
    out = []
    for n in range(1, p + 1):
        if len(level) != _COUNTS[n]:
            raise _Fail(f"internal: {len(level)} coloured trees of order {n}, expected {_COUNTS[n]}")
        out += [(n, lab, level[lab]) for lab in sorted(level)]
        nxt = {}
        for t in level.values():
            for g in _graft(t):
                g = _norm(g)
                nxt[_label(g)] = g
        level = nxt
    return out


def residuals(F, tabs, s, p) -> list:
    """[(label, residual)] in (order, label) order; tabs[col] = (A, b) with field elements."""
    memo = {}

    def phi(t):
        key = _label(t)
        if key not in memo:
            vec = [F.c(1)] * s
            for ch in t[1]:
                A, w = tabs[ch[0]][0], phi(ch)
                for i in range(s):
                    acc = F.c(0)
                    for j in range(s):
                        acc = F.add(acc, F.mul(A[i][j], w[j]))
                    vec[i] = F.mul(vec[i], acc)
            memo[key] = vec
        return memo[key]

    out = []
    for _n, lab, t in coloured_trees(p):
        b, w = tabs[t[0]][1], phi(t)
        acc = F.c(-Fraction(1, _gamma(t)))
        for i in range(s):
            acc = F.add(acc, F.mul(b[i], w[i]))
        out.append((lab, acc))
    return out


# ---------------------------------------------------------------- the entries

def _read_entry(src, where, structural, names):
    """Tree ("q", Fraction) | ("v", name) | ("neg", t) | ("pow", t, e) | (op, t, t); inline literals listed."""
    if isinstance(src, bool) or isinstance(src, float):
        raise _Fail(f"{where}: binary float entry")
    if isinstance(src, (int, Fraction)):
        return ("q", Fraction(src)), {}
    if not isinstance(src, str):
        raise _Fail(f"{where}: entry {src!r} is not text")
    if structural and _DEC.match(src) and Fraction(src.strip()) == 0:
        return ("q", Fraction(0)), {}
    text = src.strip().replace("^", "**")
    try:
        root = ast.parse(text, mode="eval").body
    except SyntaxError:
        raise _Fail(f"{where}: cannot read {src!r}") from None
    floats = sorted((n for n in ast.walk(root) if isinstance(n, ast.Constant) and type(n.value) is float),
                    key=lambda n: (n.lineno, n.col_offset))
    inline = {}
    tag = {}
    for k, n in enumerate(floats):
        seg = ast.get_source_segment(text, n)
        if not _DEC_BARE.match(seg or ""):
            raise _Fail(f"{where}: {seg!r} is not a decimal literal d.ddd")
        nm = f"{where}#{k + 1}"
        inline[nm] = seg
        tag[id(n)] = nm

    def walk(n):
        if isinstance(n, ast.Constant) and type(n.value) is int and ast.get_source_segment(text, n).isdigit():
            return ("q", Fraction(n.value))
        if isinstance(n, ast.Constant) and id(n) in tag:
            return ("v", tag[id(n)])
        if isinstance(n, ast.Name):
            if n.id not in names:
                raise _Fail(f"{where}: unknown name {n.id!r}")
            return ("v", n.id)
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
            return ("neg", walk(n.operand))
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.UAdd):
            return walk(n.operand)
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Pow):
            e = n.right
            if not (isinstance(e, ast.Constant) and type(e.value) is int and e.value >= 0):
                raise _Fail(f"{where}: only non-negative integer constant exponents")
            return ("pow", walk(n.left), e.value)
        ops = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/", ast.FloorDiv: "/"}
        if isinstance(n, ast.BinOp) and type(n.op) in ops:
            return (ops[type(n.op)], walk(n.left), walk(n.right))
        raise _Fail(f"{where}: unreadable piece {ast.get_source_segment(text, n)!r} of {src!r}")
    return walk(root), inline


def _vars(t):
    if t[0] == "v":
        yield t[1]
    elif t[0] in ("neg", "pow"):
        yield from _vars(t[1])
    elif t[0] != "q":
        yield from _vars(t[1])
        yield from _vars(t[2])


def _value(F, t, val):
    k = t[0]
    if k == "q":
        return F.c(t[1])
    if k == "v":
        return val[t[1]]
    if k == "neg":
        return F.neg(_value(F, t[1], val))
    if k == "pow":
        out, base = F.c(1), _value(F, t[1], val)
        for _ in range(t[2]):
            out = F.mul(out, base)
        return out
    a, b = _value(F, t[1], val), _value(F, t[2], val)
    if k == "+":
        return F.add(a, b)
    if k == "-":
        return F.add(a, F.neg(b))
    if k == "*":
        return F.mul(a, b)
    return F.mul(a, F.inv(b))


def _cells(inp):
    AE, bE, AI, bI = inp["A_E"], inp["b_E"], inp["A_I"], inp["b_I"]
    s = len(bE)
    if s < 1 or len(bI) != s or any(len(A) != s or any(len(r) != s for r in A) for A in (AE, AI)):
        raise _Fail("the pair's shapes do not agree")
    out = []
    for side, A, b in (("E", AE, bE), ("I", AI, bI)):
        out += [(f"A_{side}[{i + 1}][{j + 1}]", A[i][j], j >= i) for i in range(s) for j in range(s)]
        out += [(f"b_{side}[{i + 1}]", b[i], False) for i in range(s)]
    return out, s


# ---------------------------------------------------------------- the re-check

def recheck(inp: dict, verdict: dict) -> dict:
    """Re-check a reading (b) verdict (module docstring). Never raises."""
    checked: list[str] = []
    try:
        _recheck(inp, verdict, checked)
        return {"status": RECHECKED, "reason": None, "checked": checked}
    except _NotRechecked as e:
        return {"status": NOT_RECHECKED, "reason": str(e), "checked": checked}
    except _Fail as e:
        return {"status": FAILED, "reason": str(e), "checked": checked}
    except Exception as e:  # a malformed certificate is a failed re-check, never a verdict
        return {"status": FAILED, "reason": f"malformed certificate ({type(e).__name__}: {e})", "checked": checked}


def check_literal(text: str, a: dict) -> dict:
    """Step 2 on one assumed literal; returns {"lo", "hi", "coeffs", "degree"}; raises _Fail / _NotRechecked."""
    lo, hi = printed_box(text)
    co = a["coeffs"]
    if not isinstance(co, list) or len(co) < 2 or any(type(c) is not int for c in co) or co[-1] == 0:
        raise _Fail(f"{a.get('variable')}: claimed coefficients {co!r} are not an integer polynomial of degree >= 1")
    d = len(co) - 1
    irr = irreducible(co)
    if irr is None:
        raise _NotRechecked(f"{a['variable']}: irreducibility of a degree {d} polynomial is UNSUPPORTED")
    if not irr:
        raise _Fail(f"{a['variable']}: claimed polynomial {co} is reducible over Q")
    n_box = _closed_count(co, lo, hi)
    if n_box != 1:
        raise _Fail(f"{a['variable']}: claimed polynomial {co} has {n_box} real roots in the printed box "
                    f"[{lo}, {hi}], not exactly one")
    ilo, ihi = (Fraction(x) for x in a["isolating_interval"])
    jlo, jhi = max(lo, ilo), min(hi, ihi)
    if jlo > jhi or _closed_count(co, jlo, jhi) != 1:
        raise _Fail(f"{a['variable']}: the root in the box is not in the claimed isolating interval "
                    f"[{ilo}, {ihi}]")
    seq, cb = _sturm(co), _cauchy(co)
    at_lo = 1 if _ev(co, jlo) == 0 else 0           # then jlo is the root itself
    below = _count(seq, -cb, jlo) - at_lo
    idx = a["root_index"]
    if type(idx) is not int or idx != below + 1:
        raise _Fail(f"{a['variable']}: claimed root index {idx!r}, recomputed {below + 1}")
    return {"lo": lo, "hi": hi, "coeffs": co, "degree": d}


def _recheck(inp, verdict, checked):
    verd = verdict.get("verdict")
    if verd not in ("VERIFIED", "REFUTED"):
        raise _NotRechecked(f"verdict {verd!r}: nothing conditional to re-check")
    cert = verdict["certificate"]
    p = verdict["p"]
    if type(p) is not int or p not in _COUNTS:
        raise _Fail(f"order {p!r} outside 1..3 cannot carry a verdict")
    # 1. the entries
    lits = {}
    for k, v in inp["literals"].items():
        lits[unicodedata.normalize("NFKC", k)] = v
    if len(lits) != len(inp["literals"]):
        raise _Fail("literal names collide under NFKC")
    cells, s = _cells(inp)
    trees, texts, used = {}, {}, []
    for where, src, structural in cells:
        t, inline = _read_entry(src, where, structural, lits)
        trees[where] = t
        texts.update(inline)
        for nm in _vars(t):
            if nm not in used:
                used.append(nm)
    for nm in used:
        if nm not in texts:
            texts[nm] = lits[nm]
    assumed = cert["assumed"]
    names = [a["variable"] for a in assumed]
    if len(set(names)) != len(names) or set(names) != set(used):
        raise _Fail(f"the certificate assumes {sorted(names)}, the entries use {sorted(used)}")
    if cert.get("n_variables") != len(used):
        raise _Fail(f"n_variables = {cert.get('n_variables')!r}, re-counted {len(used)}")
    for a in assumed:
        if a["literal"] != texts[a["variable"]]:
            raise _Fail(f"{a['variable']}: certificate literal {a['literal']!r}, input {texts[a['variable']]!r}")
    checked.append(f"entries read: {len(used)} literal variable(s), the certificate's assumed list")
    # 2. each literal
    lit = {}
    for a in assumed:
        lit[a["variable"]] = check_literal(a["literal"], a)
        checked.append(f"{a['variable']} = {a['literal']}: {lit[a['variable']]['coeffs']} irreducible, one root in "
                       f"the printed box, in the claimed interval, root index {a['root_index']}")
    # 3. the field
    degs = {x["degree"] for x in lit.values()}
    if max(degs) >= 3:
        raise _NotRechecked(f"a degree {max(degs)} literal needs a cubic/quartic field")
    ds = set()
    for x in lit.values():
        if x["degree"] == 2:
            c, b, a = x["coeffs"]
            ds.add(_squarefree(b * b - 4 * a * c)[1])
    if len(ds) > 1:
        raise _NotRechecked(f"literals in different quadratic fields {sorted(ds)}: a compositum")
    F = Quad(ds.pop() if ds else 0)
    val = {}
    for nm, x in lit.items():
        if x["degree"] == 1:
            val[nm] = F.c(Fraction(-x["coeffs"][0], x["coeffs"][1]))
        else:
            val[nm] = _quad_root(x["coeffs"], x["lo"], x["hi"], F)
    checked.append("field: Q" if F.d == 0 else f"field: Q(sqrt {F.d}); literals as a + b sqrt {F.d}: "
                   + ", ".join(f"{nm} = {F.show(v)}" for nm, v in val.items()))
    fld = cert.get("field")
    gval = None
    if fld:
        gname = fld["generator"]
        if gname not in val:
            raise _Fail(f"field generator {gname!r} is not an assumed literal")
        gval = val[gname]
        m = [Fraction(c) for c in fld["m"]]
        acc = F.c(0)
        for c in reversed(m):
            acc = F.add(F.mul(acc, gval), F.c(c))
        if not F.is_zero(acc):
            raise _Fail("the field's monic polynomial does not vanish at the generator")
        for mem in fld.get("members", []):
            if not F.is_zero(F.add(_in_basis(F, mem["coordinates"], gval), F.neg(val[mem["variable"]]))):
                raise _Fail(f"member {mem['variable']}: coordinates {mem['coordinates']} are not its value")
        checked.append(f"certificate field: generator {gname}, {len(fld.get('members', []))} member(s) agree")
    # 4. entries in the field
    ent = {w: _value(F, t, val) for w, t in trees.items()}
    for i in range(s):
        for j in range(i, s):
            if not F.is_zero(ent[f"A_E[{i + 1}][{j + 1}]"]):
                raise _Fail("A_E is not strictly lower triangular")
    tabs = {c: ([[ent[f"A_{c}[{i + 1}][{j + 1}]"] for j in range(s)] for i in range(s)],
                [ent[f"b_{c}[{i + 1}]"] for i in range(s)]) for c in "EI"}
    emb = cert.get("imex_order", {}).get("certificate")
    if emb:
        _same_tables(F, emb, tabs, s, gval)
        checked.append("embedded imex_order tables equal the entries evaluated here")
    # 5. the trees
    res = residuals(F, tabs, s, p)
    bad = [lab for lab, r in res if not F.is_zero(r)]
    mine = "VERIFIED" if not bad else "REFUTED"
    checked.append(f"{len(res)} coloured-tree conditions of order <= {p}: "
                   + ("all exactly 0" if not bad else f"{len(bad)} nonzero, first {bad[0]}"))
    if mine != verd:
        raise _Fail(f"recomputed {mine}" + (f" (first nonzero tree {bad[0]})" if bad else "")
                    + f", certificate says {verd}")
    if bad and emb and emb.get("failing") not in (None, bad[0]):
        raise _Fail(f"certificate names failing tree {emb.get('failing')!r}, first nonzero here {bad[0]}")


def _in_basis(F, coords, g):
    if g is None:                # no generator: the coordinates must be one rational (or zeros after it)
        if any(Fraction(c) for c in coords[1:]):
            raise _Fail(f"coordinates {coords} in field Q")
        return F.c(Fraction(coords[0]))
    acc, pw = F.c(0), F.c(1)
    for c in coords:
        acc = F.add(acc, F.mul(F.c(Fraction(c)), pw))
        pw = F.mul(pw, g)
    return acc


def _same_tables(F, emb, tabs, s, g):
    for c in "EI":
        A, b = tabs[c]
        eA, eb = emb[f"A_{c}"], emb[f"b_{c}"]
        if len(eA) != s or len(eb) != s:
            raise _Fail(f"embedded A_{c} / b_{c} has the wrong size")
        for i in range(s):
            for j in range(s):
                if not F.is_zero(F.add(_in_basis(F, eA[i][j], g), F.neg(A[i][j]))):
                    raise _Fail(f"embedded A_{c}[{i + 1}][{j + 1}] differs from the entry evaluated here")
            if not F.is_zero(F.add(_in_basis(F, eb[i], g), F.neg(b[i]))):
                raise _Fail(f"embedded b_{c}[{i + 1}] differs from the entry evaluated here")
