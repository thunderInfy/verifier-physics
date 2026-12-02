"""Seen-list matching for Runge-Kutta tableaux (development tool; standard library only).

    normalize(method) -> {"s", "A", "b", "c"}: the normalized Butcher form, every entry an interval ["p/q", "p/q"]
    digest(norm)      -> sha256 hex of the normalized form (canonical JSON)
    match(m1, m2)     -> True iff the two tableaux may be the same method (see below)
    uv run python tools/seen_match.py A.json B.json      # prints match / no match

INPUT. {"butcher": {"A", "b"}} or {"shu_osher": {"alpha", "beta"}} (the layouts of physverify/rk_box.py), entries as
text. Reading (the safe side for a seen list): an integer or fraction "p/q" is an exact point; EVERY decimal literal
is the closed half-ulp box of its written digits, [v - 5*10^-(d+1), v + 5*10^-(d+1)], even a short one. That box
contains the agreed reading of physverify/typed_entry.py (which makes short decimals exact points), so whatever
matches under the agreed reading matches here too. Butcher entries on or above the diagonal must read as zero and are
exact zeros (explicit methods only).

CONVERSION TO BUTCHER FORM. Butcher input: as read. Shu-Osher input: K_ik = beta_ik + sum_{k<l<i} alpha_il K_lk
(the recurrence of physverify/schemes/ssp.py), A = K[1..s][0..s-1], b = K[s+1]; evaluated exactly on points and in
exact rational interval arithmetic on boxes, so each Butcher entry gets an enclosure. The row sums of alpha are not
checked (a printed row may sum to 1 + 1e-15). c_i = sum_j A_ij (interval sum).

CANONICAL STAGE ORDER. Stages are sorted by the midpoint of their c enclosure, ties broken by the original stage
index (stable sort); A is permuted on rows and columns, b and c alike. A stage permutation gives the same method, so
this is a relabelling, not a change. The permuted A need not be lower triangular.

MATCH. Two tableaux match iff they have the same stage count and, in the canonical order OR in their given order,
every entry of A, b and c has intersecting enclosures (exact points are degenerate intervals). Intersection of
enclosures over-matches: two different methods whose boxes overlap match (counted in the seen report as false
matches); the given-order fallback adds matches when near-equal c values sort differently. Both errors are on the
safe side (more items set aside as seen).
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from fractions import Fraction

_EXACT = re.compile(r"[+-]?[0-9]+(/[0-9]+)?")
_DEC = re.compile(r"[+-]?[0-9]+\.([0-9]+)")


def read(x) -> tuple[Fraction, Fraction]:
    """Enclosure (lo, hi) of one written entry (see the module docstring)."""
    if isinstance(x, (int, Fraction)) and not isinstance(x, bool):
        v = Fraction(x)
        return (v, v)
    if not isinstance(x, str):
        raise ValueError(f"entry {x!r}: expected text")
    t = x.strip()
    if _EXACT.fullmatch(t):
        v = Fraction(t)
        return (v, v)
    m = _DEC.fullmatch(t)
    if m:
        v, h = Fraction(t), Fraction(5, 10 ** (len(m[1]) + 1))
        return (v - h, v + h)
    raise ValueError(f"entry {x!r}: expected an integer, a fraction or a decimal")


def _add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def _mul(a, b):
    p = (a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1])
    return (min(p), max(p))


ZERO = (Fraction(0), Fraction(0))


def butcher(method) -> tuple[list, list]:
    """(A, b) as enclosures, in the given stage order."""
    if "butcher" in method:
        A, b = method["butcher"]["A"], method["butcher"]["b"]
        s = len(b)
        out = [[ZERO] * s for _ in range(s)]
        for i in range(s):
            for j in range(s):
                e = read(A[i][j])
                if j >= i:
                    if (e[0] + e[1]) / 2 != 0:        # the written value must be zero
                        raise ValueError(f"A[{i + 1}][{j + 1}] = {A[i][j]}: explicit methods only")
                    continue
                out[i][j] = e
        return out, [read(x) for x in b]
    if "shu_osher" in method:
        al = [[read(x) for x in row] for row in method["shu_osher"]["alpha"]]
        be = [[read(x) for x in row] for row in method["shu_osher"]["beta"]]
        s = len(al)
        K = [[ZERO] * s for _ in range(s + 1)]
        for i in range(1, s + 1):
            for k in range(i):
                acc = be[i - 1][k]
                for l in range(k + 1, i):
                    acc = _add(acc, _mul(al[i - 1][l], K[l][k]))
                K[i][k] = acc
        return [K[i][:s] for i in range(s)], K[s][:s]
    raise ValueError("method: {'butcher': {'A', 'b'}} or {'shu_osher': {'alpha', 'beta'}}")


def _form(A, b, order):
    s = len(b)
    c = []
    for i in range(s):
        acc = ZERO
        for j in range(s):
            acc = _add(acc, A[i][j])
        c.append(acc)
    if order is None:
        order = sorted(range(s), key=lambda i: ((c[i][0] + c[i][1]) / 2, i))
    return {"s": s, "A": [[A[i][j] for j in order] for i in order], "b": [b[i] for i in order],
            "c": [c[i] for i in order]}


def _text(form):
    iv = lambda e: [f"{e[0].numerator}/{e[0].denominator}", f"{e[1].numerator}/{e[1].denominator}"]  # noqa: E731
    return {"s": form["s"], "A": [[iv(e) for e in row] for row in form["A"]], "b": [iv(e) for e in form["b"]],
            "c": [iv(e) for e in form["c"]]}


def normalize(method) -> dict:
    """The normalized Butcher form (canonical stage order), entries as ["p/q", "p/q"]."""
    A, b = butcher(method)
    return _text(_form(A, b, None))


def digest(norm: dict) -> str:
    return hashlib.sha256(json.dumps(norm, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _meets(x, y):
    return max(x[0], y[0]) <= min(x[1], y[1])


def _forms_meet(f, g):
    if f["s"] != g["s"]:
        return False
    s = f["s"]
    return (all(_meets(f["A"][i][j], g["A"][i][j]) for i in range(s) for j in range(s))
            and all(_meets(f["b"][i], g["b"][i]) for i in range(s))
            and all(_meets(f["c"][i], g["c"][i]) for i in range(s)))


def match(m1, m2) -> bool:
    """True iff the tableaux may be the same method (module docstring)."""
    A1, b1 = butcher(m1)
    A2, b2 = butcher(m2)
    if len(b1) != len(b2):
        return False
    given = list(range(len(b1)))
    return _forms_meet(_form(A1, b1, None), _form(A2, b2, None)) or \
        _forms_meet(_form(A1, b1, given), _form(A2, b2, given))


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    m1, m2 = (json.load(open(p)) for p in argv)
    print("match" if match(m1, m2) else "no match")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
