"""Independent exact re-check of an IMEX stage 3 ladder certificate (L2, L3; benchmark/imex_s3/ladder.py).

Does NOT import physverify/imex_box.py, rk_box.py, literal_expr.py, benchmark/imex_s3/ladder.py or ladder_plan.py.
It reads the certificate alone and takes from physverify/imex_box_recheck.py (itself independent of imex_box and
rk_box) only its reading of a literal-variable input (_LitReading: Python's ast parser, its own variable naming)
and its coloured-tree residuals (_residuals by grafting, _Poly: monomials as sorted tuples of variable names).

What is checked, exactly (Fractions throughout):
 1. The residual polynomial of every coloured tree up to the certificate's p is re-derived from the certificate's
    input (the tied view). The variables are the view's box variables; the printed box of each is re-read.
 2. L3 only: for each listed elimination (row i, variable v, expression), the row gap d_i = (row sum of A_E) -
    (row sum of A_I) is re-derived from the view, must be linear in v with a nonzero constant coefficient, and the
    solution of d_i = 0 for v must equal the listed expression; every residual is then substituted.
 3. The certificate's conditions are every coloured tree, split into kept and dependent; each dependent k with its
    listed rational coefficients c_j satisfies residual_k - sum_j c_j residual_j = 0 IDENTICALLY (constants
    included); the free and fixed variables partition the system's variables; |free| = |kept|.
 4. Every fixed value lies in its printed closed box; X is exactly the printed box of the free variables and mid its
    centre.
 5. K(X) = mid - Y f(mid) + (I - Y J(X)) (X - mid), with the certificate's Y (any Y gives a valid test), f(mid) exact
    and J(X) the natural interval extension of the expanded derivative polynomials over X x {fixed} (exact, even
    powers tight), is recomputed and must EQUAL the certificate's K (endpoint by endpoint); "inside" must equal
    whether K is strictly inside X componentwise, both ends.
 6. L3 only: each eliminated variable's expression, over X x {fixed} in the same exact interval arithmetic, lies in
    its own closed printed box (the post-check), and the certificate's post-check record agrees.
A VERIFIED needs inside = True and (L3) the post-check passing; a failure of any step is a failed re-check.
Never raises: a malformed certificate fails.
"""
from __future__ import annotations

from fractions import Fraction

from physverify.imex_box_recheck import _LitReading, _Poly, _residuals

Q = Fraction


# ---------------------------------------------------------------- polynomials {tuple of sorted names: Fraction}

def _padd(P, R, k=Q(1)):
    out = dict(P)
    for m, c in R.items():
        v = out.get(m, 0) + k * c
        if v:
            out[m] = v
        else:
            out.pop(m, None)
    return out


def _subst(P, v, L):
    out: dict = {}
    pw = [{(): Q(1)}]
    for m, c in P.items():
        e = m.count(v)
        rest = tuple(x for x in m if x != v)
        while len(pw) <= e:
            pw.append(_Poly.mul(pw[-1], L))
        out = _padd(out, _Poly.mul({rest: c}, pw[e]))
    return out


def _deriv(P, v):
    out: dict = {}
    for m, c in P.items():
        e = m.count(v)
        if e:
            lst = list(m)
            lst.remove(v)
            out = _padd(out, {tuple(lst): c * e})
    return out


def _eval(P, x):
    tot = Q(0)
    for m, c in P.items():
        t = c
        for v in m:
            t *= x[v]
        tot += t
    return tot


def _imul(a, b):
    p = (a[0] * b[0], a[0] * b[1], a[1] * b[0], a[1] * b[1])
    return (min(p), max(p))


def _ipow(a, e):
    lo, hi = a[0] ** e, a[1] ** e
    if e % 2 == 0:
        if a[0] <= 0 <= a[1]:
            return (Q(0), max(lo, hi))
        return (min(lo, hi), max(lo, hi))
    return (lo, hi)


def _ieval(P, X):
    """Natural interval extension of the expanded polynomial: per monomial c * prod x_v^e (powers tight)."""
    lo = hi = Q(0)
    for m, c in P.items():
        t = (c, c)
        for v in sorted(set(m)):
            t = _imul(t, _ipow(X[v], m.count(v)))
        lo += t[0]
        hi += t[1]
    return (lo, hi)


def _mono_key(text: str) -> tuple:
    """'A_E_2_1*γ^2' -> ('A_E_2_1', 'γ', 'γ'), '1' -> ()."""
    if text == "1":
        return ()
    out = []
    for f in text.split("*"):
        nm, _, e = f.partition("^")
        out += [nm] * (int(e) if e else 1)
    return tuple(sorted(out))


def _iv(pair):
    return (Q(pair[0]), Q(pair[1]))


class _Fail(Exception):
    pass


def _need(cond, why):
    if not cond:
        raise _Fail(why)


# ---------------------------------------------------------------- the re-check

def recheck(cert: dict) -> tuple[bool, str]:
    """(True, "") if the certificate holds (module docstring), else (False, why). Never raises."""
    try:
        _recheck(cert)
        return True, ""
    except _Fail as e:
        return False, str(e)
    except Exception as e:  # a malformed certificate fails, never passes
        return False, f"malformed certificate ({type(e).__name__}: {e})"


def _recheck(c):
    _need(c.get("rung") in ("L2", "L3"), f"rung {c.get('rung')!r}")
    rd = _LitReading(c["input"])
    p = c["p"]
    names = list(rd.box)
    _need(sorted(names) == sorted(c["variables"]), "the certificate's variables are not the view's box variables")
    one = {nm: {(nm,): Q(1)} for nm in names}
    res = _residuals(rd.pair(one, _Poly), rd.s, p, _Poly)
    centre = {nm: (lo + hi) / 2 for nm, (lo, hi) in rd.box.items()}
    system_vars = list(names)
    elim = {}
    if c["rung"] == "L3":
        (AE, _bE), (AI, _bI) = rd.pair(one, _Poly)["E"], rd.pair(one, _Poly)["I"]
        for e in c["eliminations"]:
            i, v = e["row"] - 1, e["eliminated"]
            _need(v in names, f"eliminated {v!r} is not a variable")
            d: dict = {}
            for j in range(rd.s):
                if AE[i][j] is not None:
                    d = _padd(d, AE[i][j])
                if AI[i][j] is not None:
                    d = _padd(d, AI[i][j], Q(-1))
            a = _deriv(d, v)
            _need(set(a) == {()} and a[()] != 0, f"row {e['row']} gap is not linear in {v}")
            L = {m: -cf / a[()] for m, cf in _padd(d, {(v,): a[()]}, Q(-1)).items()}
            listed = {_mono_key(m): Q(cf) for m, cf in e["expression"].items()}
            _need(L == listed, f"elimination of {v}: the listed expression is not the solution of d_{e['row']} = 0")
            elim[v] = L
        for v, L in elim.items():
            res = {lab: _subst(P, v, L) for lab, P in res.items()}
        for v, L in elim.items():
            _need(all(v not in m for P in res.values() for m in P), f"{v} left after substitution")
        system_vars = [nm for nm in names if nm not in elim]
    labels = list(res)
    kept = c["kept"]
    dep = c["dependent"]
    _need(sorted(kept + [d["condition"] for d in dep]) == sorted(labels), "kept + dependent are not every condition")
    _need(len(set(kept)) == len(kept), "a kept condition is listed twice")
    for d in dep:
        acc = dict(res[d["condition"]])
        for lab, cf in d["coefficients"].items():
            _need(lab in kept, f"coefficient on {lab}, not a kept condition")
            acc = _padd(acc, res[lab], -Q(cf))
        _need(not acc, f"{d['condition']} is not the listed combination of kept residuals (identity fails)")
    free, fixed = c["free"], c["fixed"]
    _need(len(free) == len(kept), f"{len(free)} free variables for {len(kept)} kept conditions")
    _need(sorted(free + list(fixed)) == sorted(system_vars) and not set(free) & set(fixed),
          "free and fixed do not partition the system's variables")
    for nm, v in fixed.items():
        lo, hi = rd.box[nm]
        _need(lo <= Q(v) <= hi, f"fixed {nm} = {v} outside its printed box")
    X = {}
    for nm in free:
        lo, hi = rd.box[nm]
        _need(_iv(c["X"][nm]) == (lo, hi), f"X[{nm}] is not its printed box")
        _need(Q(c["mid"][nm]) == centre[nm], f"mid[{nm}] is not the box centre")
        X[nm] = (lo, hi)
    point = {nm: Q(v) for nm, v in fixed.items()}
    point.update({nm: centre[nm] for nm in free})
    Xfull = {nm: (Q(v), Q(v)) for nm, v in fixed.items()}
    Xfull.update(X)
    polys = [res[lab] for lab in kept]
    f = [_eval(P, point) for P in polys]
    JX = [[_ieval(_deriv(P, v), Xfull) for v in free] for P in polys]
    Y = [[Q(y) for y in row] for row in c["Y"]]
    m = len(free)
    _need(len(Y) == m and all(len(r) == m for r in Y), "Y is not square of the system's size")
    K = []
    for a in range(m):
        yf = sum(Y[a][r] * f[r] for r in range(m))
        acc = (point[free[a]] - yf, point[free[a]] - yf)
        for j in range(m):
            M = (Q(int(a == j)), Q(int(a == j)))
            for r in range(m):
                lo, hi = JX[r][j]
                y = -Y[a][r]
                t = (y * lo, y * hi) if y >= 0 else (y * hi, y * lo)
                M = (M[0] + t[0], M[1] + t[1])
            h = (X[free[j]][1] - X[free[j]][0]) / 2
            t = _imul(M, (-h, h))
            acc = (acc[0] + t[0], acc[1] + t[1])
        K.append(acc)
    for a, nm in enumerate(free):
        _need(_iv(c["K"][nm]) == K[a], f"K[{nm}] differs from the recomputed image")
    inside = all(X[nm][0] < K[a][0] and K[a][1] < X[nm][1] for a, nm in enumerate(free))
    _need(bool(c["inside"]) == inside, f"'inside' says {c['inside']}, the recomputed image says {inside}")
    if c["rung"] == "L3":
        post = {}
        for v, L in elim.items():
            enc = _ieval(L, Xfull)
            lo, hi = rd.box[v]
            post[v] = lo <= enc[0] and enc[1] <= hi
            if "post_check" in c and c["post_check"] is not None:
                rec = c["post_check"]["enclosures"][v]
                _need(_iv(rec) == enc, f"post-check enclosure of {v} differs")
        if c.get("post_check") is not None:
            _need(c["post_check"]["passes"] == all(post.values()), "post-check result differs")
    if c.get("verdict") == "VERIFIED":
        _need(inside, "VERIFIED but K(X) is not strictly inside X")
        if c["rung"] == "L3":
            _need(c.get("post_check") and c["post_check"]["passes"], "VERIFIED but the post-check fails")
