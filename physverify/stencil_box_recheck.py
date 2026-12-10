"""Independent re-check of the certificates of physverify/stencil_box.py, from the certificate alone.

Shares no code with stencil_box.py or with the kernel checks it routes to (schemes/linear.py, schemes/checks.py):
its own reading of the weights (the S-digit rule of typed_entry, written again), its own polynomials in nu, its
own interval arithmetic. Non-negativity on [lo, hi] is physverify/recheck_algebra.py's q_nonneg_on (a Moebius map
onto [0, inf), Yun's odd part, Descartes root counts), since 2026-12-10; it does not import
physverify/schemes/univariate.py (nonneg_on: square-free decomposition + Sturm), which the kernel's positivity and
TVD checks use, nor stencil_box.py, and tests/test_recheck_imports.py checks that over its whole import closure.
Anything recheck_algebra does not settle (Undecided) fails the re-check with its code, so the door prints UNKNOWN.

REFUTED: the box is re-read from the weights and must equal the certificate's; at the certificate's point the
violation is recomputed over the whole box:
  order        the named coefficient of (-nu)^j - sum_k c_k(nu) k^j (j <= p) excludes 0;
  positive     c_k(nu0) < 0 over the box, nu0 in the range;
  von_neumann  1 - sum_k c_k^2 - 2 sum_{k<l} c_k c_l T_{l-k}(z0) < 0 over the box, nu0 in the range, |z0| <= 1;
  tvd          the data are the bump state, 1 on cells 1..W+1 and 0 on the rest of N = 2W + 2 periodic cells (W the
               stencil width); each difference of one step is enclosed again, and sum_i min|difference_i| > 2 =
               TV(data). For an exact stencil the enclosures are points: the TV after one step is exact.
TVD, both kinds: "consistent" must equal our own value: for VERIFIED, sum_k c_k = 1 identically at the witness; for
REFUTED, some stencil of the box has sum_k c_k = 1 (per power of nu, the interval sum of the weights contains it).
VERIFIED: the witness names exactly the box weights, each in its box; at the witness:
  order        every coefficient of (-nu)^j - sum_k c_k(nu) k^j, j <= p, is 0;
  positive     every c_k(nu) >= 0 on [lo, hi] (recheck_algebra.q_nonneg_on);
  tvd          sum_k |c_k(nu)| <= 1 on [lo, hi] (TV(Hu) <= sum_k |c_k| TV(u)), from the certificate's pieces:
               they must tile [lo, hi] in order with rational ends; the signs must name exactly the non-zero c_k;
               a sign '+' ('-') is checked as c_k >= 0 (-c_k >= 0) on the piece (q_nonneg_on), '+-' allows
               either; then 1 - sum_k s_k c_k >= 0 on the piece for EVERY sign pattern s the signs allow (all
               2^(number of '+-') of them, enumerated here). Since s . c <= sum |c_k| with equality at the true
               signs, this is exactly sum |c_k| <= 1 on the piece.
  von_neumann  G = 1 - |g|^2 (our own Chebyshev expansion) is divided by (1 - z) and (1 + z) as long as it goes;
               the kernel's boxes must tile [lo, hi] x [-1, 1] (inside it, interiors disjoint, areas summing to
               its area) and on each box every tensor Bernstein coefficient of the quotient, computed here, is >= 0.
"""

from __future__ import annotations

from fractions import Fraction
from math import comb

from .recheck_algebra import Undecided, q_add, q_mul, q_nonneg_on, q_pow, q_trim

F0, F1 = Fraction(0), Fraction(1)


class _Bad(Exception):
    pass


def _show(p, x="nu"):
    """p as text, for messages."""
    terms = []
    for i, a in enumerate(q_trim(p)):
        if a:
            mono = x + (f"^{i}" if i > 1 else "")
            terms.append(str(a) if i == 0 else mono if a == 1 else f"-{mono}" if a == -1 else f"({a})*{mono}")
    return " + ".join(terms) or "0"


def _read(x, S):
    """(lo, hi) of one weight."""
    if isinstance(x, (bool, float)):
        raise _Bad("float weight")
    if isinstance(x, (int, Fraction)):
        return Fraction(x), Fraction(x)
    t = x.strip()
    if "." in t:
        sign = -1 if t.startswith("-") else 1
        ip, fp = t.lstrip("+-").split(".")
        v = sign * Fraction(int(ip + fp), 10 ** len(fp))
        if len((ip + fp).lstrip("0")) >= S:
            h = Fraction(5, 10 ** (len(fp) + 1))
            return v - h, v + h
        return v, v
    return Fraction(t), Fraction(t)


def _weights(c: dict) -> tuple[dict, dict]:
    """({k: [(lo, hi)]}, box {name: (lo, hi)})."""
    out, box = {}, {}
    for key, row in c["weights"].items():
        k = int(key)
        out[k] = []
        for j, x in enumerate(row):
            lo, hi = _read(x, c["S"])
            out[k].append((lo, hi))
            if lo != hi:
                box[f"c_{k}[{j}]"] = (lo, hi)
    return out, box


def _mul(x, y):
    p = [x[0] * y[0], x[0] * y[1], x[1] * y[0], x[1] * y[1]]
    return min(p), max(p)


def _c_at(row, nu):
    lo = hi = F0
    for j, iv in enumerate(row):
        a, b = _mul(iv, (nu ** j, nu ** j))
        lo, hi = lo + a, hi + b
    return lo, hi


def _cheb(n, z):
    a, b = F1, z
    for _ in range(n):
        a, b = b, 2 * z * b - a
    return a


def _refuted(c, W, prop) -> str | None:
    lo, hi = (Fraction(x) for x in c["nu_range"])
    enc = None
    if isinstance(prop, dict):
        j, i = c["j"], c["i"]
        if not 0 <= j <= prop["order"]:
            return "j outside 0..p"
        s = Fraction((-1) ** j) if i == j else F0
        elo = ehi = s
        for k, row in W.items():
            if i < len(row):
                a, b = _mul(row[i], (-Fraction(k) ** j, -Fraction(k) ** j))
                elo, ehi = elo + a, ehi + b
        enc = (elo, ehi)
        ok = not elo <= 0 <= ehi
    else:
        nu = Fraction(c["nu"])
        if not lo <= nu <= hi:
            return "nu outside the range"
        cs = {k: _c_at(row, nu) for k, row in W.items()}
        if prop == "positive":
            k = c["k"]
            if k not in cs:
                return "no such offset"
            enc = cs[k]
            ok = enc[1] < 0
        elif prop == "von_neumann":
            z = Fraction(c["z"])
            if not -1 <= z <= 1:
                return "z outside [-1, 1]"
            g_lo = g_hi = F0
            ks = sorted(cs)
            for a_, k in enumerate(ks):
                x = cs[k]
                sq = (F0 if x[0] <= 0 <= x[1] else min(x[0] ** 2, x[1] ** 2), max(x[0] ** 2, x[1] ** 2))
                g_lo, g_hi = g_lo + sq[0], g_hi + sq[1]
                for l in ks[a_ + 1:]:
                    t = 2 * _cheb(l - k, z)
                    p = _mul(_mul(x, cs[l]), (t, t))
                    g_lo, g_hi = g_lo + p[0], g_hi + p[1]
            enc = (1 - g_hi, 1 - g_lo)
            ok = enc[1] < 0
        elif prop == "tvd":
            w = max(W) - min(W) + 1
            n = 2 * w + 2
            u = [F1 if 1 <= i <= w + 1 else F0 for i in range(n)]
            if [str(x) for x in u] != c["data"]:
                return "not the box data"
            low = F0
            for i in range(n):
                dlo = dhi = F0
                for k, iv in cs.items():
                    d = u[(i + 1 + k) % n] - u[(i + k) % n]
                    a, b = _mul(iv, (d, d))
                    dlo, dhi = dlo + a, dhi + b
                low += F0 if dlo <= 0 <= dhi else min(abs(dlo), abs(dhi))
            return None if low > 2 else f"TV after one step only known to be >= {low}"
        else:
            return "unknown property"
    if not ok:
        return f"our enclosure [{enc[0]}, {enc[1]}] does not show the violation"
    clo, chi = (Fraction(x) for x in c["enclosure"])
    if chi < enc[0] or enc[1] < clo:
        return "the certificate's enclosure does not meet ours"
    return None


# ---------------------------------------------------------------- von Neumann, bivariate

def _g(cw: dict) -> dict:
    """G(nu, z) = 1 - |g|^2 as {(i, j): coefficient of nu^i z^j}."""
    def cheb_poly(n):              # coefficients of T_n(z), low first
        a, b = [F1], [F0, F1]
        for _ in range(n):
            a, b = b, q_add(q_mul([F0, Fraction(2)], b), a, -1)
        return a

    out: dict = {(0, 0): F1}

    def put(nu_poly, z_poly, s):
        for i, x in enumerate(nu_poly):
            for j, y in enumerate(z_poly):
                if x and y:
                    out[(i, j)] = out.get((i, j), F0) + s * x * y

    ks = sorted(cw)
    for a, k in enumerate(ks):
        put(q_mul(cw[k], cw[k]), [F1], -1)
        for l in ks[a + 1:]:
            put(q_mul(cw[k], cw[l]), cheb_poly(l - k), -2)
    return {m: v for m, v in out.items() if v}


def _rows(G: dict, dn: int) -> list:
    """G as rows over z of coefficient lists over nu (length dn + 1)."""
    dz = max((j for _, j in G), default=0)
    rows = [[F0] * (dn + 1) for _ in range(dz + 1)]
    for (i, j), v in G.items():
        rows[j][i] += v
    return rows


def _divide(rows, root):
    """q with rows = (z - root) q (rows over z), or None."""
    n = len(rows) - 1
    if n < 1:
        return None
    q = [None] * n
    q[n - 1] = list(rows[n])
    for j in range(n - 1, 0, -1):
        q[j - 1] = [a + root * b for a, b in zip(rows[j], q[j])]
    if any(a + root * b for a, b in zip(rows[0], q[0])):
        return None
    return q


def _bern1(c, lo, hi):
    """Bernstein coefficients on [lo, hi] of the polynomial with power coefficients c (degree len(c) - 1)."""
    n, w = len(c) - 1, hi - lo
    # coefficients in t, x = lo + w t: a_m = sum_i c_i C(i, m) lo^(i-m) w^m
    a = [sum(c[i] * comb(i, m) * lo ** (i - m) for i in range(m, n + 1)) * w ** m for m in range(n + 1)]
    return [sum(Fraction(comb(k, m), comb(n, m)) * a[m] for m in range(k + 1)) for k in range(n + 1)]


def _von_neumann(c: dict, cw: dict, lo, hi) -> str | None:
    cert = c["kernel"]["witness"].get("certificate")
    if not cert or "boxes" not in cert:
        return "no box certificate"
    G = _g(cw)
    dn = max((i for i, _ in G), default=0)
    q = _rows(G, dn)
    for root, sign in ((1, -1), (-1, 1)):            # 1 - z = -(z - 1) >= 0, 1 + z = (z + 1) >= 0 on [-1, 1]
        while (d := _divide(q, root)) is not None:
            q = [[sign * x for x in row] for row in d]
    area, boxes = F0, []
    for b in cert["boxes"]:
        bn = tuple(Fraction(x) for x in b["nu"])
        bz = tuple(Fraction(x) for x in b["z"])
        if not (lo <= bn[0] <= bn[1] <= hi and -1 <= bz[0] <= bz[1] <= 1):
            return "a box leaves [lo, hi] x [-1, 1]"
        rows = [_bern1(row, *bn) for row in q]                       # along nu, per power of z
        for i in range(dn + 1):
            if min(_bern1([rows[j][i] for j in range(len(q))], *bz)) < 0:
                return f"a Bernstein coefficient is negative on the box {bn} x {bz}"
        area += (bn[1] - bn[0]) * (bz[1] - bz[0])
        boxes.append((bn, bz))
    for a, (n1, z1) in enumerate(boxes):
        for n2, z2 in boxes[a + 1:]:
            if min(n1[1], n2[1]) > max(n1[0], n2[0]) and min(z1[1], z2[1]) > max(z1[0], z2[0]):
                return "two boxes overlap"
    if lo < hi and area != (hi - lo) * 2:
        return "the boxes do not cover [lo, hi] x [-1, 1]"
    if lo == hi:
        # a degenerate range: the boxes are segments nu = lo; their z-lengths must cover [-1, 1]
        if sum(z[1] - z[0] for _, z in boxes) != 2:
            return "the boxes do not cover {lo} x [-1, 1]"
    return None


def _tvd_pieces(pieces, cw: dict, lo, hi) -> str | None:
    nz = {k: q_trim(row) for k, row in cw.items() if q_trim(row)}
    at = lo
    if not pieces:
        return "no pieces"
    for pc in pieces:
        a, b = (Fraction(x) for x in pc["nu"])
        if a != at or b < a:
            return "the pieces do not tile the range in order"
        at = b
        signs = {int(k): v for k, v in pc["signs"].items()}
        if set(signs) != set(nz):
            return "the signs do not name exactly the non-zero c_k"
        fixed, free = {}, []
        for k, v in signs.items():
            if v == "+-":
                free.append(k)
            elif v in ("+", "-"):
                fixed[k] = 1 if v == "+" else -1
                if not q_nonneg_on([fixed[k] * x for x in nz[k]], a, b):
                    return f"c_{k} does not keep the sign {v} on [{a}, {b}]"
            else:
                return f"sign {v!r}"
        for bits in range(2 ** len(free)):
            s = dict(fixed)
            s.update({k: (-1 if bits >> i & 1 else 1) for i, k in enumerate(free)})
            d = [F1]
            for k, row in nz.items():
                d = q_add(d, [s[k] * x for x in row], -1)
            if not q_nonneg_on(d, a, b):
                return f"sum_k s_k c_k exceeds 1 on [{a}, {b}] for s = {s}"
    if at != hi:
        return "the pieces do not reach the end of the range"
    return None


def _box_consistent(W: dict) -> bool:
    width = max((len(row) for row in W.values()), default=1)
    for j in range(max(width, 1)):
        lo_ = hi_ = F0
        for row in W.values():
            if j < len(row):
                lo_, hi_ = lo_ + row[j][0], hi_ + row[j][1]
        if not lo_ <= (F1 if j == 0 else F0) <= hi_:
            return False
    return True


def _verified(c, W, prop) -> str | None:
    w = {k: Fraction(v) for k, v in c["witness"].items()}
    cw = {}
    for k, row in W.items():
        cw[k] = []
        for j, iv in enumerate(row):
            if iv[0] == iv[1]:
                cw[k].append(iv[0])
            else:
                name = f"c_{k}[{j}]"
                if name not in w or not iv[0] <= w[name] <= iv[1]:
                    return "the witness is not a point of the box"
                cw[k].append(w[name])
    lo, hi = (Fraction(x) for x in c["nu_range"])
    if isinstance(prop, dict):
        for j in range(prop["order"] + 1):
            p = q_add(q_pow([F0, -F1], j), [], 1)
            for k, row in cw.items():
                p = q_add(p, [x * Fraction(k) ** j for x in row], -1)
            if q_trim(p):
                return f"(-nu)^{j} - sum_k c_k k^{j} = {_show(p)} is not 0"
        return None
    if prop == "tvd":
        total = []
        for row in cw.values():
            total = q_add(total, row)
        if c.get("consistent") is not (q_trim(total) == [F1]):
            return "the consistency label is wrong"
        return _tvd_pieces(c["kernel"]["witness"]["pieces"], cw, lo, hi)
    if prop == "positive":
        for k, row in cw.items():
            if not q_nonneg_on(row, lo, hi):
                return f"c_{k} is negative somewhere in [{lo}, {hi}]"
        return None
    if prop == "von_neumann":
        return _von_neumann(c, cw, lo, hi)
    return "unknown property"


def recheck(c: dict) -> tuple[bool, str | None]:
    try:
        W, box = _weights(c)
        if {n: [str(a), str(b)] for n, (a, b) in box.items()} != c["box"]:
            return False, "the certificate's box is not the box of the weights"
        prop = c["property"]
        if c["kind"] == "refuted":
            why = _refuted(c, W, prop)
            if why is None and prop == "tvd" and c.get("consistent") is not _box_consistent(W):
                why = "the consistency label is wrong"
        elif c["kind"] == "verified":
            if set(c["witness"]) != set(box):
                return False, "the witness does not name exactly the box weights"
            why = _verified(c, W, prop)
        else:
            why = "unknown certificate kind"
        return (why is None), why
    except Undecided as ex:
        return False, f"UNKNOWN ({ex.code}): {ex.why}"
    except (_Bad, KeyError, ValueError, TypeError, ZeroDivisionError) as ex:
        return False, f"{type(ex).__name__}: {ex}"
