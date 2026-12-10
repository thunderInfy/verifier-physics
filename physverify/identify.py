"""Reading (b) of the IMEX stage 2 entry: the identified constant. One decimal literal -> an algebraic number of
degree <= 4 and small height, or UNKNOWN; then the IMEX pair decided exactly, CONDITIONAL on the identifications.

GOVERNING TEXT. benchmark/prereg/20261209T160644Z-imex-s2-addendum-b.md, items (1)-(7). This module implements
(2)-(5); item (7)'s pre-run checks are benchmark/imex_s2/b_prerun.py.

ONE LITERAL: identify_literal(text) -> dict.
  * BOX (2). rk_box.entry(text) gives (v, h); the box is the CLOSED interval [v - h, v + h], the same printed box as
    reading (a). Only what rk_box.entry reads as a decimal (d.ddd) is a literal here; anything else is refused
    (status UNKNOWN, reason "not a decimal literal").
  * D (3). The significant digit count: the digits of the literal without sign and point, leading zeros dropped,
    trailing zeros kept ("0.4300" -> 4, "0.000" -> 0, "-12.50" -> 4).
  * H_max (3). For each degree d = 1..4, the largest integer H with (2H + 1)^(d + 1) <= 10^(D - 4), capped at 100.
    This is the entry's H <= min(100, floor((10^((D - 4)/(d + 1)) - 1)/2)) in exact integer arithmetic (2H + 1 <=
    10^((D-4)/(d+1)) iff (2H + 1)^(d+1) <= 10^(D-4)). No H >= 1 exists for D <= 4: nothing is admissible.
  * CANDIDATES (3). Integer polynomials P = a_d x^d + ... + a_0 with a_d >= 1, max |a_k| <= H_max(d, D), gcd of
    the coefficients 1 (primitive), irreducible over Q (irk.irreducibility on P / a_d, exact). A candidate is
    COUNTED when it has at least one real root in the closed box. Root counting is exact: Sturm sequences of P over
    Q (irk.sturm, irk.p_count) count the distinct roots in (lo, hi], plus one if P(lo) = 0; P is irreducible, so
    square-free, and its distinct roots are its roots. No float enters a decision (floats only PRUNE, below).
  * UNIQUENESS (4). Exactly one counted polynomial AND exactly one of its real roots in the box: "identified", with
    the polynomial, its root index (1 = smallest real root; Sturm count of the roots below lo, plus 1), the
    isolating interval (the box itself: the Sturm count on it is 1, so it isolates the root; for d >= 2 the
    endpoints are rational and P has no rational root, so [lo, hi] and (lo, hi] hold the same roots), D and H_max.
    Otherwise UNKNOWN with the count and up to 10 candidates. A degree 1 hit is reported as a (b) rational, with the
    field "rational"; it is never relabelled as an exact source rational.

PRUNING, AND WHY IT IS SOUND (candidates(), method="pruned"; method="brute" is the exhaustive reference).
  Let B = [lo, hi] = [v - h, v + h] and X = |v| + h, so |x| <= X on B.
  Degree 1: a_1 x + a_0 has its root in B iff -a_1 hi <= a_0 <= -a_1 lo (a_1 > 0). For each a_1 the integers a_0 in
    that range (and in [-H, H]) are listed exactly: nothing is pruned, no float is used.
  Degree d >= 2: if P has a root r in B then, by the mean value theorem,
        |P(v)| = |P(v) - P(r)| <= |v - r| max_B |P'| <= h * H * sum_{k=1..d} k X^(k-1) =: T.        (*)
    Write P(v) = L + R with L = sum_{k>=2} a_k v^k (the "top" coefficients) and R = a_1 v + a_0. (*) says
    R lies in [-L - T, -L + T]. The screen computes every R and every L in float64, sorts the R values, and keeps
    the pairs with fl(R) in [fl(-fl(L) - tol), fl(-fl(L) + tol)], tol = T + E. E covers every rounding: with
    u = 2^-53 and M = H * sum_{k=0..d} X^k (a bound on |L|, |R| and every partial sum), fl(v) has relative error
    <= u, fl(v)^k <= (k + 1) u (k <= 4), each product one more u, each sum of at most 3 terms 2u of M; so
    |fl(L) - L| + |fl(R) - R| <= 16 u M, and forming -fl(L) +- tol adds at most u (M + tol). We take
    E = 2^-44 (M + 1) >= 512 * 16 u M, so every pair satisfying (*) survives the screen (comparisons of floats are
    exact). Survivors are then checked EXACTLY (Sturm count, primitivity, irreducibility); the screen only throws
    away polynomials that cannot have a root in B. Before the Sturm count a survivor is also dropped when it is
    imprimitive, has a_0 = 0 (d >= 2: x divides it) or is divisible (exact integer pseudo-division) by a candidate
    of lower degree already found: each is an exact proof that it is not admissible (reducible or imprimitive), so
    these skips change nothing but the time (literals near a quadratic surd have ~10^5 reducible multiples). Hence pruned == exhaustive; tests/test_identify.py checks it
    against brute force on small (d, H) over many boxes, including wide ones where many candidates hit.

THE PAIR: decide_imex_b(literals, A_E, b_E, A_I, b_I, p) (item (5)).
  Input: the literal-variable form of draft addendum (c) item (3), read by the entry-language parser shared with
  reading (a), physverify/literal_expr.py (its docstring has the grammar and the decision per former difference):
  `literals` maps a name to its decimal literal text (one variable per name), and every entry is an expression
  string over those names, integers, exact divisions (/ and //, both exact rational division) and inline decimal
  literals; each inline decimal literal occurrence is its own variable (named "<entry>#<k>", e.g. "A_E[2][1]#1",
  here also for a lone one: a compatibility switch, literal_expr D1), identical strings are NOT tied; a minus
  written directly before a decimal literal belongs to it. Ints and Fractions are exact entries. On or above the
  diagonal of A_E or A_I an entry that is a single unnamed decimal literal printed 0, or an exact expression with
  value 0, is an exact structural zero (literal_expr D4; a NAMED literal printed 0 stays a variable here, the second
  compatibility switch); A_E must be such a zero on and above its diagonal, else the input is refused. Anywhere else
  a decimal zero is a variable with D = 0, so UNKNOWN. Variables are ordered as reading (a) orders them: the listed
  literals used (listed order), then the unnamed ones in table order.
  Every variable is identified; one UNKNOWN makes the table UNKNOWN for (b), with the unidentified listed.
  Field: the identified numbers must share one field Q(g) of degree <= 4 (stage 1's irk.make_field, power basis),
  g = the first identified number of largest degree (variables in table order). Every other non-rational number
  beta is shown to lie in Q(g) by a guess and an exact check: mpmath.pslq finds integers with
  m_0 beta + m_1 + m_2 g + ... = 0 from 160-digit values (the guess; nothing rests on it), and then, exactly,
  e = -(m_1 + m_2 g + ...)/m_0 satisfies q(e) = 0 in Q(g) (q = beta's polynomial) and the interval enclosure of e
  over a refined isolating interval of g lies inside beta's box, where q has exactly one root: so e = beta. A
  number not shown to lie in Q(g) (another field, a compositum, a failed guess) gives UNKNOWN('limit: field: ...');
  we do not form composita (conservative: stage 1's machinery takes one generator). Then the entries are
  evaluated in Q(g) and irk_imex.imex_order decides the pair (autonomous form, check_c=False, as reading (a)).
  The verdict is labelled conditional; the certificate lists every assumed literal and ASSUMPTION.
"""

from __future__ import annotations

import time
from fractions import Fraction
from math import gcd

from . import irk, irk_imex, literal_expr, rk_box
from .schemes.checks import REFUTED, UNKNOWN, VERIFIED

MAX_DEGREE = irk.MAX_FIELD_DEGREE        # 4, the stage 1 field cap
MAX_HEIGHT = 100
MAX_REPORTED = 10                        # candidates listed in an UNKNOWN
ASSUMPTION = "each listed literal is the listed algebraic number"
PSLQ_DPS = 160                           # decimal digits of the membership guess (a guess only)
PSLQ_MAXCOEFF = 10 ** 15
MAX_REFINE = 4000                        # bisections of g's interval for the membership check


class NotLiteral(ValueError):
    pass


# ---------------------------------------------------------------- one literal

def significant_digits(text: str) -> int:
    """D of item (3): digits without sign and point, leading zeros dropped, trailing zeros kept."""
    s = text.strip().lstrip("+-")
    digits = s.replace(".", "")
    if not digits.isdigit() or s.count(".") != 1:
        raise NotLiteral(f"{text!r}: not a decimal literal")
    return len(digits.lstrip("0"))


def h_max(d: int, D: int) -> int:
    """Largest H with (2H + 1)^(d + 1) <= 10^(D - 4), capped at MAX_HEIGHT; 0 when none (nothing admissible)."""
    if D <= 4:
        return 0
    H = 0
    while H < MAX_HEIGHT and (2 * (H + 1) + 1) ** (d + 1) <= 10 ** (D - 4):
        H += 1
    return H


def printed_box(text: str) -> tuple[Fraction, Fraction, Fraction]:
    """(v, lo, hi): rk_box's printed box of a decimal literal (closed)."""
    if not rk_box.DECIMAL.match(text):
        raise NotLiteral(f"{text!r}: not a decimal literal rk_box reads (d.ddd)")
    v, h = rk_box.entry(text)
    return v, v - h, v + h


def _qpoly(coeffs):
    return irk._q([Fraction(c) for c in coeffs])


def _eval(coeffs, x):
    acc = Fraction(0)
    for c in reversed(coeffs):
        acc = acc * x + c
    return acc


def roots_in_box(coeffs, lo: Fraction, hi: Fraction) -> int:
    """Distinct real roots of the integer polynomial (low -> high) in the CLOSED box [lo, hi], exact."""
    seq = irk.sturm(irk.QQ, _qpoly(coeffs))
    return irk.p_count(irk.QQ, seq, lo, hi) + (1 if _eval(coeffs, lo) == 0 else 0)


def _root_index(coeffs, lo: Fraction) -> tuple[int, int]:
    """(1-based index of the first root >= lo among the real roots, number of real roots)."""
    seq = irk.sturm(irk.QQ, _qpoly(coeffs))
    cb = 1 + max(abs(Fraction(c, coeffs[-1])) for c in coeffs[:-1])     # Cauchy bound: all roots in (-cb, cb)
    below = irk.p_count(irk.QQ, seq, -cb, lo) - (1 if _eval(coeffs, lo) == 0 else 0)
    return below + 1, irk.p_count(irk.QQ, seq, -cb, cb)


def _admissible(coeffs) -> bool:
    """Primitive, positive leading coefficient, irreducible over Q (exact)."""
    if coeffs[-1] <= 0:
        return False
    g = 0
    for c in coeffs:
        g = gcd(g, c)
    if g != 1:
        return False
    return irk.irreducibility([Fraction(c, coeffs[-1]) for c in coeffs])["irreducible"]


def _brute(lo, hi, d, H):
    """Every polynomial of degree d, height <= H, positive leading coefficient: one int64 array (rows low -> high)."""
    import numpy as np
    from itertools import product
    rows = [tuple(reversed(rest)) + (top,) for top in range(1, H + 1) for rest in product(range(-H, H + 1), repeat=d)]
    yield np.array(rows, dtype=np.int64).reshape(-1, d + 1)


def _screen(v: Fraction, lo: Fraction, hi: Fraction, d: int, H: int):
    """int64 arrays of coefficient rows (low -> high) that MAY have a root in [lo, hi]; together a superset of those
    that do (module docstring)."""
    import numpy as np
    if d == 1:
        rows = []
        for a1 in range(1, H + 1):
            a0_lo, a0_hi = -((a1 * hi).__floor__()), -((a1 * lo).__ceil__())   # -a1 hi <= a0 <= -a1 lo
            rows += [(a0, a1) for a0 in range(max(a0_lo - 1, -H), min(a0_hi + 1, H) + 1)]
        yield np.array(rows, dtype=np.int64).reshape(-1, 2)
        return
    h = (hi - lo) / 2
    X = abs(v) + h
    T = h * H * sum(k * X ** (k - 1) for k in range(1, d + 1))
    M = H * sum(X ** k for k in range(d + 1))
    tol = float(T + (M + 1) / 2 ** 44) * (1 + 2 ** -40)
    x = float(v)
    rng = np.arange(-H, H + 1, dtype=np.float64)
    irng = np.arange(-H, H + 1, dtype=np.int64)
    R = (rng[:, None] * x + rng[None, :]).ravel()            # index i*(2H+1) + j: a1 = rng[i], a0 = rng[j]
    order = np.argsort(R, kind="stable")
    Rs = R[order]
    n = 2 * H + 1
    pw = [x ** k for k in range(d + 1)]
    mids = d - 2                                              # coefficients a_2 .. a_{d-1}
    grids = np.meshgrid(*([rng] * mids), indexing="ij") if mids else []
    for top in range(1, H + 1):
        L = (top * pw[d] + sum(grids[k] * pw[k + 2] for k in range(mids))).ravel() if mids else \
            np.array([top * pw[d]])
        a = np.searchsorted(Rs, -L - tol, side="left")
        b = np.searchsorted(Rs, -L + tol, side="right")
        li = np.nonzero(b > a)[0]
        if not len(li):
            continue
        cnt = b[li] - a[li]
        tot = int(cnt.sum())
        starts = np.repeat(a[li], cnt) + (np.arange(tot) - np.repeat(np.cumsum(cnt) - cnt, cnt))
        i, j = np.divmod(order[starts], n)
        cols = [irng[j], irng[i]]
        if mids:
            for k in np.unravel_index(np.repeat(li, cnt), (n,) * mids):
                cols.append(irng[k])
        cols.append(np.full(tot, top, dtype=np.int64))
        yield np.stack(cols, axis=1)


def _divides(f, c) -> bool:
    """Exact: the integer polynomial f (low -> high, degree >= 1) divides c over Q (integer pseudo-division: the
    pseudo-remainder is lead(f)^k times the remainder, so one is 0 iff the other is)."""
    return not _pseudo_rem(f, [[x] for x in c])[0].any()


def _pseudo_rem(f, cols):
    """Pseudo-remainders of many polynomials at once: cols[k] = the k-th coefficients (low -> high), int64 arrays
    or lists; returns the remainder coefficient columns stacked (any nonzero <=> f does not divide). |coefficients|
    <= 100, deg f >= 1, at most 4 steps: every intermediate is below 10^12, far inside int64."""
    import numpy as np
    r = [np.asarray(c, dtype=np.int64) for c in cols]
    df, lf = len(f) - 1, f[-1]
    while len(r) - 1 >= df:
        q = r[-1]
        r = [lf * x for x in r]
        for j in range(df + 1):
            r[len(r) - 1 - df + j] = r[len(r) - 1 - df + j] - q * f[j]
        r.pop()
    return np.stack(r)


def candidates(v: Fraction, lo: Fraction, hi: Fraction, d: int, H: int, method: str = "pruned",
               known: tuple = ()) -> list[dict]:
    """Admissible polynomials of degree d, height <= H, with a root in [lo, hi]: [{"coeffs": low->high, "roots"}].
    `known`: lower-degree polynomials; a multiple of one is reducible and skipped before the (slower) Sturm count
    (speed only: it is not admissible anyway). Imprimitive rows and (d >= 2) rows with a_0 = 0 are skipped too."""
    import numpy as np
    if H < 1:
        return []
    gen = _brute(lo, hi, d, H) if method == "brute" else _screen(v, lo, hi, d, H)
    out, seen = [], set()
    for C in gen:
        if not len(C):
            continue
        keep = (C[:, -1] > 0) & (np.abs(C).max(axis=1) <= H) & (np.gcd.reduce(C, axis=1) == 1)
        if d >= 2:
            keep &= C[:, 0] != 0
        for f in known:
            keep &= _pseudo_rem(f, [C[:, k] for k in range(d + 1)]).any(axis=0)
        for row in C[keep]:
            c = tuple(int(x) for x in row)
            if c in seen:
                continue
            seen.add(c)
            k = roots_in_box(list(c), lo, hi)
            if k and _admissible(c):
                out.append({"coeffs": list(c), "roots": k})
    return sorted(out, key=lambda r: (len(r["coeffs"]), r["coeffs"]))


def poly_text(coeffs) -> str:
    terms = []
    for k in range(len(coeffs) - 1, -1, -1):
        c = coeffs[k]
        if c == 0:
            continue
        mag = abs(c)
        body = ("" if mag == 1 and k else str(mag)) + ("x" if k else "") + (f"^{k}" if k > 1 else "")
        terms.append(("-" if c < 0 else "+", body))
    s = ("-" if terms[0][0] == "-" else "") + terms[0][1]
    return s + "".join(f" {sg} {b}" for sg, b in terms[1:])


def identify_literal(text: str) -> dict:
    """Item (3)-(4) on one decimal literal; see the module docstring."""
    t0 = time.perf_counter()
    out = {"literal": text}
    try:
        v, lo, hi = printed_box(text)
        D = significant_digits(text)
    except (NotLiteral, rk_box.Unsupported) as e:
        return {**out, "status": UNKNOWN, "reason": f"not a decimal literal: {e}", "count": 0, "candidates": []}
    hm = {d: h_max(d, D) for d in range(1, MAX_DEGREE + 1)}
    out.update({"value": str(v), "box": [str(lo), str(hi)], "D": D, "H_max": {str(d): hm[d] for d in hm}})
    out.update(identify_box(v, lo, hi, hm))
    out["seconds"] = round(time.perf_counter() - t0, 4)
    return out


def identify_box(v: Fraction, lo: Fraction, hi: Fraction, hm: dict) -> dict:
    """Items (3)-(4) on the box [lo, hi] around v with the height bound hm[d] per degree."""
    found = []
    for d in range(1, MAX_DEGREE + 1):
        found += candidates(v, lo, hi, d, hm.get(d, 0), known=tuple(f["coeffs"] for f in found))
    return uniqueness(found, lo, hi)


def uniqueness(found: list[dict], lo: Fraction, hi: Fraction) -> dict:
    """Item (4): identified iff exactly one polynomial with exactly one root in the box."""
    out = {"count": len(found),
           "candidates": [{"polynomial": poly_text(c["coeffs"]), "coeffs": c["coeffs"], "roots_in_box": c["roots"]}
                          for c in found[:MAX_REPORTED]]}
    if len(found) == 1 and found[0]["roots"] == 1:
        c = found[0]["coeffs"]
        idx, nreal = _root_index(c, lo)
        out.update({"status": "identified", "polynomial": poly_text(c), "coeffs": c, "degree": len(c) - 1,
                    "height": max(abs(x) for x in c), "root_index": idx, "real_roots": nreal,
                    "isolating_interval": [str(lo), str(hi)]})
        if len(c) == 2:
            out["rational"] = str(Fraction(-c[0], c[1]))
        return out
    out["status"] = UNKNOWN
    out["reason"] = ("no admissible candidate" if not found else
                     f"{len(found)} candidates" if len(found) > 1 else
                     f"{found[0]['roots']} roots of one candidate in the box")
    return out


# ---------------------------------------------------------------- the pair (item (5))

# The entry language is physverify/literal_expr.py, shared with reading (a). Two COMPATIBILITY switches keep
# reading (b)'s former behaviour where existing stage 2 tests pin it (literal_expr docstring, D1 and D4): a lone
# unnamed literal is named "entry#1", and a NAMED literal printed 0 on or above the diagonal stays a variable.
_ALWAYS_INDEX = True
_NAMED_ZERO = False
_OPS = {"add": "+", "sub": "-", "mul": "*", "div": "/"}


def _from_tree(t):
    """A literal_expr tree (every literal a ("var", name)) -> this module's tree: ("c", Fraction) | ("v", name) |
    ("neg", a) | ("pow", a, k) | (op, a, b), op in + - * /."""
    k = t[0]
    if k == "num":
        return ("c", t[1])
    if k == "var":
        return ("v", t[1])
    if k == "neg":
        return ("neg", _from_tree(t[1]))
    if k == "pow":
        return ("pow", _from_tree(t[1]), int(t[2][1]))
    return (_OPS[k], _from_tree(t[1]), _from_tree(t[2]))


def _tables(literals, AE, bE, AI, bI, tie=None, unnamed=()) -> literal_expr.Tables:
    try:
        return literal_expr.Tables(literals, AE, bE, AI, bI, always_index=_ALWAYS_INDEX, named_zero=_NAMED_ZERO,
                                   tie=tie, unnamed=unnamed)
    except literal_expr.Refused as e:
        raise NotLiteral(str(e)) from None


def variable_list(literals, AE, bE, AI, bI, *, tie=None, unnamed=()) -> list[list[str]]:
    """[name, printed literal] of reading (b)'s variables in decide_imex_b's order (tie: decide_imex_b's).
    Raises NotLiteral."""
    return [[n, d["literal"]] for n, d in _tables(literals, AE, bE, AI, bI, tie, unnamed).variables.items()]


class _Parser:
    """One entry at a time, in the shared entry language (literal_expr), to this module's tree (_from_tree); the
    entry's unnamed literals are recorded in .inline {name: printed text}. Raises NotLiteral."""

    def __init__(self, literals: dict):
        try:
            self.literals, self.refusal = literal_expr.check_literals(literals), None
        except literal_expr.Refused as e:
            self.literals, self.refusal = dict(literals) if isinstance(literals, dict) else {}, str(e)
        self.inline: dict[str, str] = {}

    def parse(self, entry, where: str, structural: bool):
        if self.refusal:
            raise NotLiteral(self.refusal)
        try:
            t = literal_expr.read_entry(entry, self.literals, where)
        except literal_expr.Refused as e:
            raise NotLiteral(str(e)) from None
        if structural and literal_expr.structural_zero(t, self.literals, named_zero=_NAMED_ZERO):
            return ("c", Fraction(0))
        leaves = literal_expr.leaves(t)
        names = literal_expr.unnamed_names(where, len(leaves), always_index=_ALWAYS_INDEX)
        for n, leaf in zip(names, leaves):
            self.inline[n] = leaf[1]
        return _from_tree(literal_expr.rename(t, {id(leaf): n for n, leaf in zip(names, leaves)}))


def _ev(F, node, vals):
    k = node[0]
    if k == "c":
        return F.c(node[1])
    if k == "v":
        return vals[node[1]]
    if k == "neg":
        return F.neg(_ev(F, node[1], vals))
    if k == "pow":
        out, base = F.one(), _ev(F, node[1], vals)
        for _ in range(node[2]):
            out = F.mul(out, base)
        return out
    a, b = _ev(F, node[1], vals), _ev(F, node[2], vals)
    if k == "/":
        if F.is_zero(b):
            raise ZeroDivisionError("division by 0 in an entry")
        return F.mul(a, F.inv(b))
    return {"+": F.add, "-": F.sub, "*": F.mul}[k](a, b)


def _refine_root(coeffs, lo: Fraction, hi: Fraction, bits: int) -> tuple[Fraction, Fraction]:
    """Bisect [lo, hi] (exactly one simple root inside, not at an endpoint) to width <= 2^-bits."""
    slo = _eval(coeffs, lo)
    while hi - lo > Fraction(1, 2 ** bits):
        mid = (lo + hi) / 2
        sm = _eval(coeffs, mid)
        if sm == 0:
            return mid, mid
        if (sm > 0) == (slo > 0):
            lo, slo = mid, sm
        else:
            hi = mid
    return lo, hi


def _in_field(F, g, beta) -> tuple | None:
    """Coordinates of beta in Q(g) (exactly checked) or None. g, beta: identification dicts."""
    import mpmath
    d = len(g["coeffs"]) - 1
    bits = int(PSLQ_DPS * 3.33) + 20
    with mpmath.workdps(PSLQ_DPS):
        def val(r):
            a, b = _refine_root(r["coeffs"], Fraction(r["isolating_interval"][0]),
                                Fraction(r["isolating_interval"][1]), bits)
            return mpmath.mpf(a.numerator) / a.denominator
        gv, bv = val(g), val(beta)
        rel = mpmath.pslq([bv] + [gv ** k for k in range(d)], maxcoeff=PSLQ_MAXCOEFF, maxsteps=10 ** 5)
    if not rel or rel[0] == 0:
        return None
    coords = tuple(Fraction(-rel[k + 1], rel[0]) for k in range(d))
    q = [F.c(c) for c in beta["coeffs"]]
    if not F.is_zero(irk.p_eval(F, q, coords)):
        return None
    blo, bhi = (Fraction(x) for x in beta["isolating_interval"])
    for _ in range(MAX_REFINE):
        elo, ehi = F.enclose(coords)
        if blo <= elo and ehi <= bhi:
            return coords
        mid = (F.lo + F.hi) / 2
        if irk.p_count(irk.QQ, F._sturm, F.lo, mid) == 1:
            F.hi = mid
        else:
            F.lo = mid
    return None


def decide_imex_b(literals: dict, AE, bE, AI, bI, p: int, *, tie: str | None = None, unnamed=()) -> dict:
    """Reading (b) of one IMEX pair in the literal-variable form; see the module docstring.

    tie="text" (stage 3, prereg addendum (t)(1); literal_expr docstring, TIE MODE): the input is first rewritten by
    literal_expr.tie_text (`unnamed`: the listed names that stand for unnamed source literals) and the view is read
    as above. The result and its certificate carry "tie" (tag, tie classes, the view and the source input) and the
    text ends with the tag. The compatibility switches _ALWAYS_INDEX and _NAMED_ZERO apply to the view unchanged (a
    NAMED literal printed 0 stays a variable; named literals are outside the tie). tie=None: stage 2, unchanged."""
    t0 = time.perf_counter()
    base = {"reading": "b", "conditional": True, "assumption": ASSUMPTION, "p": p}
    tied = None

    def done(verdict, reason=None, **extra):
        text = (f"{verdict} (reading (b), conditional on the assumption: {ASSUMPTION})"
                if verdict in (VERIFIED, REFUTED) else f"UNKNOWN for (b): {reason}")
        if tied is not None:
            text = f"{text} {literal_expr.TIE_TAG}"
            if extra.get("certificate") is not None:
                extra["certificate"] = {**extra["certificate"], "tie": tied}
        return {**base, "verdict": verdict, "reason": reason, "text": text, **extra,
                **({"tie": tied} if tied is not None else {}), "seconds": round(time.perf_counter() - t0, 3)}

    if tie is not None:
        src = {"literals": literals, "A_E": AE, "b_E": bE, "A_I": AI, "b_I": bI}
        try:
            tv = literal_expr.tie_text(literals, AE, bE, AI, bI, unnamed=unnamed, mode=tie)
        except literal_expr.Refused as e:
            tied = {"mode": tie, "tag": literal_expr.TIE_TAG, "refused": str(e)}
            return done(UNKNOWN, f"input: {e}")
        literals, AE, bE, AI, bI = (tv[k] for k in ("literals", "A_E", "b_E", "A_I", "b_I"))
        tied = {"mode": tv["mode"], "tag": tv["tag"], "rule": "prereg addendum (t)(1)", "unnamed": tv["unnamed"],
                "classes": tv["classes"], "source_input": src,
                "input": {"literals": literals, "A_E": AE, "b_E": bE, "A_I": AI, "b_I": bI}}
    try:
        s = len(bE)
        for side, A, b in (("E", AE, bE), ("I", AI, bI)):
            if len(A) != s or len(b) != s or any(len(r) != s for r in A):
                raise NotLiteral(f"A_{side}, b_{side}: not {s} x {s} and {s}")
        tab = _tables(literals, AE, bE, AI, bI)
    except NotLiteral as e:
        return done(UNKNOWN, f"input: {e}")
    # cells in table order A_E row-major, b_E, A_I, b_I; variables in literal_expr's order (D3)
    trees = {w: ("c", Fraction(0)) if st else _from_tree(tab.trees[w]) for _n, _i, _j, w, _x, _t, st in tab.cells}
    used = list(tab.variables)
    texts = {n: d["literal"] for n, d in tab.variables.items()}
    ident = {n: identify_literal(texts[n]) for n in used}
    assumed = [{"variable": n, **{k: r[k] for k in ("literal", "polynomial", "coeffs", "root_index",
                                                     "isolating_interval", "D", "H_max") if k in r},
                **({"rational": r["rational"]} if "rational" in r else {})}
               for n, r in ident.items() if r["status"] == "identified"]
    bad = [{"variable": n, "literal": r["literal"], "reason": r["reason"], "count": r["count"],
            "candidates": r["candidates"]} for n, r in ident.items() if r["status"] != "identified"]
    cert = {"assumption": ASSUMPTION, "assumed": assumed, "n_variables": len(used)}
    if bad:
        return done(UNKNOWN, f"{len(bad)} of {len(used)} literal(s) not identified: "
                             + ", ".join(f"{x['variable']} = {x['literal']} ({x['reason']})" for x in bad),
                    certificate={**cert, "unidentified": bad})
    # the field
    numbers = {}
    for n in used:
        r = ident[n]
        if r["degree"] >= 2:
            numbers.setdefault((tuple(r["coeffs"]), r["root_index"]), []).append(n)
    if numbers:
        gkey = max(numbers, key=lambda k: (len(k[0]), -used.index(numbers[k][0])))
        g = ident[numbers[gkey][0]]
        monic = [Fraction(c, g["coeffs"][-1]) for c in g["coeffs"]]
        spec = {"m": [str(c) for c in monic], "interval": g["isolating_interval"]}
        try:
            F = irk.make_field(spec["m"], spec["interval"])
        except irk.Refused as e:
            return done(UNKNOWN, f"limit: field: {e}", certificate=cert)
    else:
        spec, F = None, irk.QQ
    vals, members = {}, []
    for n in used:
        r = ident[n]
        if r["degree"] == 1:
            vals[n] = F.c(Fraction(r["rational"]))
            continue
        key = (tuple(r["coeffs"]), r["root_index"])
        if key == gkey:
            vals[n] = F.read([0, 1])
            continue
        coords = _in_field(F, g, r)
        if coords is None:
            return done(UNKNOWN, f"limit: field: {n} = {r['literal']} ({r['polynomial']}) not shown to lie in "
                                 f"Q(g), g the root of {g['polynomial']} in {g['isolating_interval']}; composita "
                                 f"are not formed", certificate={**cert, "field": spec})
        vals[n] = coords
        members.append({"variable": n, "coordinates": [str(c) for c in coords],
                        "check": "q(e) = 0 exactly in Q(g) and e's enclosure lies in the literal's box"})
    if numbers:
        cert["field"] = {**spec, "generator": numbers[gkey][0], "polynomial": g["polynomial"],
                         "members": members}
    else:
        cert["field"] = None
    try:
        ent = {k: _ev(F, t, vals) for k, t in trees.items()}
    except ZeroDivisionError as e:
        return done(UNKNOWN, f"input: {e}", certificate=cert)
    s = len(bE)
    show = F.show
    mat = {side: [[show(ent[f"A_{side}[{i + 1}][{j + 1}]"]) for j in range(s)] for i in range(s)] for side in "EI"}
    vec = {side: [show(ent[f"b_{side}[{i + 1}]"]) for i in range(s)] for side in "EI"}
    res = irk_imex.imex_order(mat["E"], vec["E"], mat["I"], vec["I"], p, field=spec, check_c=False)
    cert["imex_order"] = res
    return done(res["verdict"], res.get("reason"), certificate=cert)


def _names(t):
    if t[0] == "v":
        yield t[1]
    elif t[0] in ("neg", "pow"):
        yield from _names(t[1])
    elif t[0] != "c":
        yield from _names(t[1])
        yield from _names(t[2])
