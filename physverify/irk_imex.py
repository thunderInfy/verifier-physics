"""IMEX (additive Runge-Kutta) order on bicoloured trees: the second half of physverify/irk.py (split for size).

An additive pair (A_E, b_E) explicit, (A_I, b_I): one condition per rooted tree whose nodes carry a colour E or I;
the root's colour picks b, each child the A of the child's colour (Phi_i(t) = prod over children ch of
sum_j A^{col(ch)}_ij Phi_j(ch)); the residual is sum_i b^{col(root)}_i Phi_i(t) - 1/gamma(t), gamma that of the
uncoloured shape (the autonomous form). A leaf is "E" or "I", a node "E[c1,...]" with its children's labels sorted.
The number of coloured trees of order n is OEIS A038055 (rooted trees with nodes of 2 colours: 2, 4, 14, 52, 214),
checked at every call; irk_recheck.py recomputes it from the Euler-transform recurrence. With A_E = A_I and
b_E = b_I every coloured residual equals the residual of its shape (imex_collapse). A_E must be strictly lower
triangular (refused otherwise). Field, table parsing, verdicts and re-check are those of irk.py.
"""

from __future__ import annotations

from fractions import Fraction

from . import rk_box
from .irk import Refused, _field_of, _guard, _matrix, _residuals, _rowdot, _show_matrix, _table, \
    _vector, _verdict
from .schemes.checks import REFUTED, VERIFIED

# OEIS A038055: rooted trees with n nodes, each node one of 2 colours. It is 2 x OEIS A000151 (1, 2, 7, 26, 107:
# 2-coloured NON-root nodes), the factor 2 being the root's colour.
A038055 = {1: 2, 2: 4, 3: 14, 4: 52, 5: 214}

# Stage-1 scope (benchmark/DESIGN_IMEX.md, claim kind 4): IMEX order is decided for p <= 3 only. Orders 4-5 need
# their own pre-registered known-answer ladder before this is raised. The count table above stays to order 5.
IMEX_MAX_ORDER = 3


def coloured_trees(p: int) -> list[tuple[str, int, int]]:
    """(label, order, gamma) of every rooted tree with E/I-coloured nodes of order <= p."""
    by_order: dict[int, list] = {1: [("E", 1), ("I", 1)]}

    def multisets(pool, total, start):
        if total == 0:
            yield []
            return
        for k in range(start, len(pool)):
            lab, n, g = pool[k]
            if n <= total:
                for rest in multisets(pool, total - n, k):
                    yield [(lab, g)] + rest

    for n in range(2, p + 1):
        pool = [(lab, k, g) for k in range(1, n) for lab, g in by_order[k]]
        found = {}
        for kids in multisets(pool, n - 1, 0):
            g = n
            for _, gk in kids:
                g *= gk
            inner = "[" + ",".join(sorted(lab for lab, _ in kids)) + "]"
            for col in "EI":
                found[col + inner] = g
        by_order[n] = sorted(found.items())
    return [(lab, n, g) for n in range(1, p + 1) for lab, g in by_order.get(n, [])]


def _cchildren(label: str) -> list[str]:
    return [] if len(label) == 1 else rk_box._children(label[1:])


def shape(label: str) -> str:
    """The uncoloured tree (rk_box.trees label) of a coloured label."""
    kids = _cchildren(label)
    return "t" if not kids else "[" + ",".join(sorted(shape(k) for k in kids)) + "]"


def _coloured_residuals(F, tabs, p):
    """tabs = {"E": (A, b), "I": (A, b)}; (label, order, gamma, residual) per coloured tree of order <= p."""
    s = len(tabs["E"][1])
    phi: dict[str, list] = {}

    def weights(label):
        if label not in phi:
            vec = [F.one()] * s
            for ch in _cchildren(label):
                w, A = weights(ch), tabs[ch[0]][0]
                vec = [F.mul(vec[i], _rowdot(F, A[i], w)) for i in range(s)]
            phi[label] = vec
        return phi[label]

    return [(lab, n, g, F.sub(_rowdot(F, tabs[lab[0]][1], weights(lab)), F.c(Fraction(1, g))))
            for lab, n, g in coloured_trees(p)]


def _imex_tables(F, AE, bE, AI, bI):
    bbE = _vector(F, bE, "b_E")
    s = len(bbE)
    bbI = _vector(F, bI, "b_I", s)
    AAE, AAI = _matrix(F, AE, s, "A_E"), _matrix(F, AI, s, "A_I")
    upper = [(i + 1, j + 1) for i in range(s) for j in range(i, s) if not F.is_zero(AAE[i][j])]
    if upper:
        raise Refused("IMEX_NOT_EXPLICIT", f"A_E is not strictly lower triangular (nonzero at {upper})")
    return {"E": (AAE, bbE), "I": (AAI, bbI)}


def _counts_ok(p):
    counts = {}
    for _, n, _ in coloured_trees(p):
        counts[n] = counts.get(n, 0) + 1
    if any(counts.get(n) != A038055[n] for n in range(1, p + 1)):
        raise Refused("INTERNAL", f"coloured tree counts {counts} differ from OEIS A038055")
    return counts


def imex_order(AE, bE, AI, bI, p: int, *, field=None, check_c=False) -> dict:
    """The verdict on "the additive pair has order p" (coloured-tree conditions, autonomous form). With check_c,
    the certificate also says whether the row sums c_E and c_I agree (recorded, not part of the order verdict)."""
    def run():
        F = _field_of(field)
        if not isinstance(p, int) or isinstance(p, bool) or not 1 <= p <= IMEX_MAX_ORDER:
            raise Refused("LIMIT", f"order {p!r}: IMEX order is decided for 1..{IMEX_MAX_ORDER} (stage-1 scope "
                          f"limit {IMEX_MAX_ORDER})")
        tabs = _imex_tables(F, AE, bE, AI, bI)
        counts = _counts_ok(p)
        res = _coloured_residuals(F, tabs, p)
        fails = [r for r in res if not F.is_zero(r[3])]
        bad = fails[0] if fails else None
        cert = {"kind": "imex_order", "field": F.describe(), "p": p,
                "A_E": _show_matrix(F, tabs["E"][0]), "b_E": [F.show(x) for x in tabs["E"][1]],
                "A_I": _show_matrix(F, tabs["I"][0]), "b_I": [F.show(x) for x in tabs["I"][1]],
                "counts": {str(n): k for n, k in counts.items()},
                "residuals": [[lab, g, F.show(r)] for lab, _, g, r in res],
                "failing": None if bad is None else bad[0], "failing_all": [r[0] for r in fails]}
        if check_c:
            cE = [_rowdot(F, r, [F.one()] * len(r)) for r in tabs["E"][0]]
            cI = [_rowdot(F, r, [F.one()] * len(r)) for r in tabs["I"][0]]
            cert["c"] = {"c_E": [F.show(x) for x in cE], "c_I": [F.show(x) for x in cI],
                         "equal": all(F.eq(x, y) for x, y in zip(cE, cI))}
        if bad is None:
            return _verdict("imex_order", VERIFIED, cert)
        return _verdict("imex_order", REFUTED, cert,
                        reason=f"coloured tree {bad[0]} (order {bad[1]}): residual {F.show(bad[3])} != 0; "
                               f"{len(fails)} of {len(res)} conditions fail: {', '.join(r[0] for r in fails)}")
    return _guard("imex_order", run)


def imex_collapse(A, b, p: int, *, field=None) -> dict:
    """Self-consistency: with A_E = A_I = A and b_E = b_I = b, every coloured residual equals the residual of its
    shape, and the shapes are exactly rk_box.trees(p). VERIFIED when both hold."""
    def run():
        F = _field_of(field)
        if not isinstance(p, int) or isinstance(p, bool) or not 1 <= p <= IMEX_MAX_ORDER:
            raise Refused("LIMIT", f"order {p!r}: IMEX order is decided for 1..{IMEX_MAX_ORDER} (stage-1 scope "
                          f"limit {IMEX_MAX_ORDER})")
        AA, bb = _table(F, A, b)
        plain = {lab: r for lab, _, _, r in _residuals(F, AA, bb, p)}
        col = _coloured_residuals(F, {"E": (AA, bb), "I": (AA, bb)}, p)
        mism = [lab for lab, _, _, r in col if not F.eq(r, plain[shape(lab)])]
        shapes = {shape(lab) for lab, _, _, _ in col}
        cert = {"kind": "imex_collapse", "field": F.describe(), "A": _show_matrix(F, AA),
                "b": [F.show(x) for x in bb], "p": p, "mismatches": mism, "shapes_equal": shapes == set(plain)}
        ok = not mism and shapes == set(plain)
        return _verdict("imex_collapse", VERIFIED if ok else REFUTED, cert,
                        reason=None if ok else f"mismatching coloured trees {mism[:5]}")
    return _guard("imex_collapse", run)
