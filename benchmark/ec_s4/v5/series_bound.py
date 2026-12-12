"""v5 S2c (prereg 20261212T141956Z): a proved bound |r| <= B on the log-mean series paths of a key.

A failing path (S2b: not proved) is a series path when it takes the series branch of a log mean: a branch literal
`U < V` (lt_float, V a Float64 constant with 0 < V < 1) whose left side U is exactly ((y - x)/(y + x))^2 for two
positive trace values x, y (the f2 of Trixi's ln_mean / inv_ln_mean), true on the path. On that branch the code
evaluates a polynomial Q(U) (read from the IR, its coefficients the Float64 literals' exact values) where the exact
log mean has S(U) = sum_{k>=0} 2 U^k / (2k + 1):

    ln y - ln x = f S(f^2),  f = (y - x)/(y + x)                             (L1: 2 atanh f, textbook, not checked)

so the code computes the log mean with f Q(U) in place of ln y - ln x. With e = S(U) - Q(U) a fresh symbol, every log
in the claim's entropy variables is rewritten through the log means' tau = ln y - ln x (exact linear algebra on the
lam atoms): a series tau becomes f (Q(U) + e), a log-branch tau stays a symbol meaning ln(y/x). The path's residual
r then is a rational function r_sub of the inputs, the log-branch tau's and the e's; the prover checks, exactly:

  (m1) x, y syntactically positive;  (m2) U (y + x)^2 - (y - x)^2 = 0;  (m3) 0 < V < 1;
  (m4) no lam atom left;  (m5) r_sub = 0 at e = 0;  (m6) r_sub = sum_j g_j e_j (affine, no e in a denominator);
  (m7) every denominator factor of every g_j nonzero on the path.

With (L2) 0 <= sum_{k>=K} s_k u^k <= s_K u^K / (1 - u) for 0 <= u < 1 (s_k = 2/(2k+1) decreasing; textbook, not
checked) and the triangle inequality, on the path's region (its literals as exact real predicates):

    |r| <= B = sum_j |g_j| (T_j + C_j),  T_j = s_K U_j^K / (1 - U_j),  C_j = sum_{k<K} |s_k - q_k| U_j^k,

K = deg Q + 1. T is the truncation term, C the coefficient term (the code's Float64 constants against the rationals
2/(2k+1)). B bounds the real-arithmetic reading of the code as written; Float64 rounding stays outside the claim.
Nothing here is evaluated numerically except `evaluate` (illustration only, never an input to a verdict).
"""
from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hyp as H  # noqa: E402
import prove as P  # noqa: E402
import translate as T  # noqa: E402

from ec_poly import (RF, cancel, content_split, freeze, padd, pmul, poly_is_syntactically_positive, ppow,  # noqa: E402
                     rf_atoms)

E_ATOM = "E#{}"           # e_j = S(U_j) - Q_j(U_j): the series remainder of log mean j (a real number)
TAU_ATOM = "tau#{}"       # tau_k = ln(y_k / x_k) of a log mean on its log branch (a real number)
CROSS_REL_WIDTH = Fraction(1, 10 ** 6)
VWB_SENTENCE = ("VERIFIED-WITH-BOUND is not VERIFIED: on the series paths the EC residual is not zero; it is bounded "
                "by B. B bounds the real-arithmetic reading of the code as written (every Float64 constant read as "
                "its exact binary value, every operation exact); Float64 rounding of the operations stays outside "
                "the claim, as everywhere in the reader. B is not a floating-point error bound, and no eps terms are "
                "to be added on top of it.")
CROSS_SENTENCE = "for u < u* the bound is set by the code's Float64 coefficients, not by the series truncation"


class NoBound(Exception):
    def __init__(self, reason: str, detail: str = ""):
        super().__init__(f"{reason} {detail}".strip())
        self.reason, self.detail = reason, detail


def s_k(k: int) -> Fraction:
    return Fraction(2, 2 * k + 1)


# ------------------------------------------------------------------------------------------------ trace helpers
def cone(ctx: T.Ctx, roots: list) -> set:
    nodes, seen, todo = ctx.A.t.nodes, set(), list(roots)
    while todo:
        i = todo.pop()
        if i in seen:
            continue
        seen.add(i)
        todo += P.kids(nodes[i])
    return seen


class _R:
    """A bare value with an exact .rf, for v4's log_rf."""
    def __init__(self, rf):
        self.rf = rf


def lam_form(ctx: T.Ctx, rf) -> dict | None:
    """ln(rf) as {lam atom: coefficient} (v4's log_rf of a monomial), or None."""
    r = ctx.A.log_rf(_R(rf))
    if r is None or r.den:
        return None
    out = {}
    for m, c in r.num.items():
        if len(m) != 1 or m[0][1] != 1:
            return None
        out[m[0][0]] = Fraction(c)
    return out


# ------------------------------------------------------------------------------------------------ log-mean literals
def log_mean_literal(ctx: T.Ctx, c: dict) -> dict | None:
    """The log mean behind a branch literal, or None if the literal is not one (part 2 of the prereg)."""
    if c["ir_op"] != "lt_float":
        return None
    V = ctx.sc[c["b"]].rf.const_value()
    if V is None or not (0 < V < 1):
        return None
    U = ctx.sc[c["a"]].rf
    if U.const_value() is not None:
        return None
    cand = sorted(n for n in cone(ctx, [c["a"]]) if n in ctx.sc and n != c["a"]
                  and ctx.sc[n].rf.const_value() is None and ctx.A.positive(ctx.sc[n]))
    for i, nx in enumerate(cand):
        for ny in cand[i + 1:]:
            x, y = ctx.sc[nx].rf, ctx.sc[ny].rf
            if not (U * (y + x) * (y + x) - (y - x) * (y - x)).is_zero():
                continue
            tau = lam_form(ctx, y / x)
            if tau is None:
                continue
            return {"x": nx, "y": ny, "U": c["a"], "V": Fraction(V), "tau": tau, "series": c["truth"],
                    "literal": c}
    return None


def _upoly(ctx: T.Ctx, u: int) -> dict:
    """{node: coefficient list} for every trace node that is a polynomial in node u with constant coefficients."""
    nodes, memo = ctx.A.t.nodes, {}

    def go(i):
        if i in memo:
            return memo[i]
        n = nodes[i]
        r = None
        if i == u:
            r = [Fraction(0), Fraction(1)]
        elif n[0] == "const":
            r = [Fraction(n[1])]
        elif n[0] in ("add", "sub", "mul"):
            a, b = go(n[1]), go(n[2])
            if a is not None and b is not None:
                if n[0] == "mul":
                    r = [Fraction(0)] * (len(a) + len(b) - 1)
                    for p, x in enumerate(a):
                        for q, y in enumerate(b):
                            r[p + q] += x * y
                else:
                    s = 1 if n[0] == "add" else -1
                    r = [(a[k] if k < len(a) else 0) + s * (b[k] if k < len(b) else 0)
                         for k in range(max(len(a), len(b)))]
        elif n[0] == "neg":
            a = go(n[1])
            r = None if a is None else [-x for x in a]
        if r is not None:
            while len(r) > 1 and r[-1] == 0:
                r.pop()
        memo[i] = r
        return r
    return go


def series_poly(ctx: T.Ctx, path: dict, lm: dict) -> tuple[int, list]:
    """(node, coefficients) of the one polynomial in U the path's outputs use (maximal under use)."""
    nodes = ctx.A.t.nodes
    go = _upoly(ctx, lm["U"])
    found = set()
    for i in cone(ctx, path["outputs"]):
        mine = go(i)
        if mine is not None:
            if i in path["outputs"] and len(mine) > 1:
                found.add(i)
            continue
        for k in P.kids(nodes[i]):
            if isinstance(k, int):
                ck = go(k)
                if ck is not None and len(ck) > 1:
                    found.add(k)
    if len(found) != 1:
        raise NoBound("[series polynomial not identified]",
                      f"{len(found)} maximal polynomials in the f2 of {lm['literal']['loc']['cmp'] if lm['literal']['loc'] else '?'}")
    (q,) = found
    return q, go(q)


def rf_poly_in(U, coeffs: list):
    r = RF.const(0)
    for c in reversed(coeffs):
        r = r * U + RF.const(c)
    return r


# ------------------------------------------------------------------------------------------------ substitution
def subst(rf, m: dict):
    """rf with the atoms in m replaced by rational functions (exact). The values are put over one common
    denominator D first, so each polynomial is rebuilt with polynomial arithmetic only: sum c * rest * prod N_a^e *
    D^(k_max - k), over D^k_max."""
    den = {}
    for v in m.values():
        for k, e in v.den.items():
            den[k] = max(den.get(k, 0), e)
    Dpoly = {(): Fraction(1)}
    for k, e in den.items():
        Dpoly = pmul(Dpoly, ppow(dict(k), e))
    N = {}
    for a, v in m.items():
        n = v.num
        for k, e in den.items():
            if e - v.den.get(k, 0):
                n = pmul(n, ppow(dict(k), e - v.den.get(k, 0)))
        N[a] = n
    powN, powD = {}, {0: {(): Fraction(1)}}

    def pw(a, e):
        if (a, e) not in powN:
            powN[(a, e)] = ppow(N[a], e)
        return powN[(a, e)]

    def pD(e):
        if e not in powD:
            powD[e] = pmul(pD(e - 1), Dpoly)
        return powD[e]

    def poly(p):
        kmax = max((sum(int(e) for a, e in mono if a in m) for mono in p), default=0)
        out = {}
        for mono, c in p.items():
            rest = tuple((a, e) for a, e in mono if a not in m)
            t = {rest: Fraction(c)}
            k = 0
            for a, e in mono:
                if a in m:
                    t = pmul(t, pw(a, int(e)))
                    k += int(e)
            out = padd(out, pmul(t, pD(kmax - k)))
        return RF(out, {k: e * kmax for k, e in den.items()} if kmax else {})
    num = poly(rf.num)
    for k, e in rf.den.items():
        d = poly(dict(k))
        if d.is_zero():
            raise NoBound("[substitution]", "a denominator factor becomes zero")
        num = num / (d ** e)
    return num            # not cancelled here (slow on the 3D keys); each g_j is cancelled on its own


def solve_lams(taus: list[dict]) -> dict:
    """lam atom -> {symbol: coefficient} (symbols: 'tau<j>' and free lam atoms), from sum_a c_ja lam_a = tau_j."""
    piv = {}                                  # pivot lam -> expression dict
    for j, t in enumerate(taus):
        e = {f"tau<{j}>": Fraction(-1)}       # E_j = sum c lam - tau_j = 0
        for a, c in t.items():
            if a in piv:
                for s, v in piv[a].items():
                    e[s] = e.get(s, 0) + c * v
            else:
                e[a] = e.get(a, 0) + c
        e = {s: v for s, v in e.items() if v}
        lams = sorted(s for s in e if not s.startswith("tau<"))
        if not lams:
            raise NoBound("[log means not independent]", f"log mean {j} is a combination of the others")
        a = next((s for s in lams if s.endswith("_R)")), lams[0])
        c = e.pop(a)
        expr = {s: -v / c for s, v in e.items()}
        for b in piv:
            if a in piv[b]:
                k = piv[b].pop(a)
                for s, v in expr.items():
                    piv[b][s] = piv[b].get(s, 0) + k * v
                piv[b] = {s: v for s, v in piv[b].items() if v}
        piv[a] = expr
    return piv


# ------------------------------------------------------------------------------------------------ one path
def path_bound(ctx: T.Ctx, path: dict) -> dict:
    """The bound of one failing path, or raise NoBound. `path` is a judge_path record (prove.py)."""
    lms = []
    for c in path["conds"]:
        lm = log_mean_literal(ctx, c)
        if lm is not None and all(o["U"] != lm["U"] for o in lms):
            lms.append(lm)
    series = [lm for lm in lms if lm["series"]]
    if not series:
        raise NoBound("[not a series path]", "no series log-mean literal on the path")
    conds = [(c["ir_op"], ctx.sc[c["a"]], ctx.sc[c["b"]], c["truth"]) for c in path["conds"]]
    # (m1)-(m3) are part of log_mean_literal (positivity, the f2 identity, 0 < V < 1); Q per series mean
    for lm in series:
        lm["Qnode"], lm["q"] = series_poly(ctx, path, lm)
        if any(q <= 0 for q in lm["q"]):
            raise NoBound("[series coefficients not all positive]", str(lm["q"]))
    # rewrite the logs through the tau's
    piv = solve_lams([lm["tau"] for lm in lms])
    val = {}
    for j, lm in enumerate(lms):
        x, y, U = ctx.sc[lm["x"]].rf, ctx.sc[lm["y"]].rf, ctx.sc[lm["U"]].rf
        if lm["series"]:
            f = (y - x) / (y + x)
            val[f"tau<{j}>"] = f * (rf_poly_in(U, lm["q"]) + RF.atom(E_ATOM.format(j)))
        else:
            val[f"tau<{j}>"] = RF.atom(TAU_ATOM.format(j))
    m = {}
    for a, expr in piv.items():
        r = RF.const(0)
        for s, v in expr.items():
            r = r + RF.const(v) * (val[s] if s.startswith("tau<") else RF.atom(s))
        m[a] = r
    (res_node,) = path["residual_nodes"] if len(path["residual_nodes"]) == 1 else (None,)
    if res_node is None:
        raise NoBound("[not a Tadmor path]", "a series path with several residuals (consistency) is not bounded")
    r = subst(ctx.sc[res_node].rf, m)
    left = sorted(a for a in rf_atoms(r) if a.startswith("lam"))
    if left:                                                                   # (m4)
        raise NoBound("[lam atoms left]", f"{left}")
    eat = {E_ATOM.format(j) for j, lm in enumerate(lms) if lm["series"]}
    if any(a in eat for k in r.den for mono, _ in k for a, _ in mono):         # (m6) no e in a denominator
        raise NoBound("[not affine in the remainders]", "a remainder in a denominator")
    const, lin = {}, {a: {} for a in eat}
    for mono, c in r.num.items():
        es = [(a, e) for a, e in mono if a in eat]
        if not es:
            const[mono] = c
        elif len(es) == 1 and es[0][1] == 1:
            rest = tuple((a, e) for a, e in mono if a not in eat)
            lin[es[0][0]][rest] = lin[es[0][0]].get(rest, 0) + c
        else:
            raise NoBound("[not affine in the remainders]", "a product or power of remainders")
    if const:                                                                  # (m5)
        raise NoBound("[residual not zero at e = 0]", "the series value is not the log mean with f Q(U) in place "
                                                      "of ln(y/x)")
    terms = []
    for j, lm in enumerate(lms):
        if not lm["series"]:
            continue
        g = cancel(RF({k: v for k, v in lin[E_ATOM.format(j)].items() if v}, dict(r.den)))
        why = [den_nonzero(ctx, dict(k), conds, lms) for k in g.den]           # (m7)
        if not all(why):
            bad = [H.poly_text(dict(k)) for k, w in zip(g.den, why) if not w]
            raise NoBound("[denominator of g not shown nonzero]", "; ".join(bad)[:300])
        K = len(lm["q"])
        coef = [abs(s_k(k) - lm["q"][k]) for k in range(K)]
        terms.append({"j": j, "g": g, "K": K, "coef_diff": coef, "den_reasons": sorted(set(why))})
    return {"means": lms, "terms": terms, "residual_node": res_node}


def den_nonzero(ctx: T.Ctx, F: dict, conds: list, lms: list):
    if poly_is_syntactically_positive(F):
        return "syntactically positive"
    atoms = {a for mono in F for a, _ in mono}
    if len(F) == 1 and len(atoms) == 1 and next(iter(atoms)).startswith("tau#"):
        j = int(next(iter(atoms))[4:])
        if not lms[j]["series"] and lms[j]["V"] > 0:
            return "tau_k = ln(y_k/x_k) on its log branch: U_k >= V_k > 0, so x_k != y_k and tau_k != 0"
    if any(a.startswith(("tau#", "E#")) for a in atoms):
        return None
    for lm in lms:
        if lm["series"]:
            qn = cancel(rf_poly_in(ctx.sc[lm["U"]].rf, lm["q"])).num
            if freeze(content_split(qn)[2]) == freeze(content_split(F)[2]):
                return "the numerator of Q(U) (positive coefficients, U >= 0)"
    return P.poly_nonzero(F, conds) and "P.poly_nonzero: " + P.poly_nonzero(F, conds)


# ------------------------------------------------------------------------------------------------ key level
def key_bounds(proof: dict) -> dict:
    """Per failing path: the bound (proved) or the reason it is not. Only the proof's context is read."""
    ctx = proof["_ctx"]
    out = []
    for rd in proof["readings"]:
        for k, p in enumerate(rd["paths"]):
            if p["proved"]:
                continue
            rec = {"direction": rd["direction"], "check": rd["check"], "path": k,
                   "conds": [{kk: c[kk] for kk in ("op", "truth")} | {"text": lit_text(ctx, c)} for c in p["conds"]],
                   "conds_raw": p["conds"]}
            try:
                b = path_bound(ctx, p)
                rec.update(status="proved", bound=b)
            except NoBound as e:
                rec.update(status="UNKNOWN", reason=f"{e.reason} {e.detail}".strip())
            out.append(rec)
    return {"paths": out, "all_bounded": bool(out) and all(r["status"] == "proved" for r in out)}


def lit_text(ctx: T.Ctx, c: dict) -> str:
    t = f"{H.side_text(ctx, c['a'])} {c['op']} {H.side_text(ctx, c['b'])}"
    return t if c["truth"] else f"not ({t})"


# ------------------------------------------------------------------------------------------------ text
def _q_text(q: Fraction) -> str:
    return f"{T.exact_decimal(q)} [0x{q.numerator:x}/2^{q.denominator.bit_length() - 1}]" if (
        q.denominator & (q.denominator - 1) == 0) else str(q)


def term_text(ctx: T.Ctx, b: dict, t: dict) -> list[str]:
    lm = b["means"][t["j"]]
    K = t["K"]
    nm = f"U{t['j']}"
    sub = {E_ATOM.format(j): f"e{j}" for j in range(len(b["means"]))}
    sub |= {TAU_ATOM.format(j): f"ln({H.rf_text(ctx.sc[m['y']].rf / ctx.sc[m['x']].rf)})"
            for j, m in enumerate(b["means"])}
    gt = H.rf_text(t["g"])
    for a, s in sub.items():
        gt = gt.replace(a, s)
    ctext = " + ".join(f"{c}*{nm}^{k}" if k else str(c) for k, c in enumerate(t["coef_diff"]) if c) or "0"
    lines = [f"  {nm} = {H.rf_text(ctx.sc[lm['U']].rf)}  (f2 of x = {H.rf_text(ctx.sc[lm['x']].rf)}, "
             f"y = {H.rf_text(ctx.sc[lm['y']].rf)}; series branch: {nm} < {T.exact_decimal(lm['V'])})",
             f"  Q{t['j']}(u) = " + " + ".join(f"{_q_text(q)}*u^{k}" for k, q in enumerate(lm["q"])),
             f"  g{t['j']} = {gt}",
             f"  T{t['j']} (truncation) = {s_k(K)}*{nm}^{K} / (1 - {nm})",
             f"  C{t['j']} (coefficient) = {ctext}   (|2/(2k+1) - q_k| exactly)"]
    return lines


def path_text(ctx: T.Ctx, rec: dict) -> list[str]:
    head = f"path {rec['path']} (direction {rec['direction']}, {rec['check']}): region " + " and ".join(
        c["text"] for c in rec["conds"])
    if rec["status"] != "proved":
        return [head, f"  bound UNKNOWN {rec['reason']}"]
    b = rec["bound"]
    js = [t["j"] for t in b["terms"]]
    lines = [head, "  |r| <= B = B_trunc + B_coef,  B_trunc = " + " + ".join(f"|g{j}|*T{j}" for j in js) +
             ",  B_coef = " + " + ".join(f"|g{j}|*C{j}" for j in js)]
    for t in b["terms"]:
        lines += term_text(ctx, b, t)
    return lines


# ------------------------------------------------------------------------------------------------ crossover
def crossover(K: int, coef: list, V: Fraction):
    """[lo, hi] enclosing the u in (0, V] where s_K u^K/(1-u) = sum coef_k u^k (unique: the ratio increases), or
    None when the coefficient term is identically zero or the truncation term stays below it on (0, V]."""
    if not any(coef):
        return None

    def T_(u):
        return s_k(K) * u ** K / (1 - u)

    def C_(u):
        return sum(c * u ** k for k, c in enumerate(coef))
    if T_(V) <= C_(V):
        return None
    lo, hi = V, V
    while T_(lo) >= C_(lo):
        lo /= 2
    while hi - lo > CROSS_REL_WIDTH * lo:
        mid = (lo + hi) / 2
        if T_(mid) < C_(mid):
            lo = mid
        else:
            hi = mid
    return lo, hi


# ------------------------------------------------------------------------------------------------ evaluation (illustration)
def evaluate(ctx: T.Ctx, rec: dict, pt: dict, prec: int = 300):
    """See _evaluate; mpmath's global interval precision is restored afterwards."""
    import mpmath as mp  # noqa: PLC0415
    before = mp.iv.prec
    try:
        return _evaluate(ctx, rec, pt, prec)
    finally:
        mp.iv.prec = before


def _evaluate(ctx: T.Ctx, rec: dict, pt: dict, prec: int):
    """Outward-rounded interval enclosure [lo, hi] of B at the point pt (exact rationals) and of its two terms, or
    None when pt is not in the path's region. Illustration of a proved formula only; never a verdict input."""
    import mpmath as mp  # noqa: PLC0415
    b = rec["bound"]
    lit = [(c, H.eval_rf(ctx.sc[c["a"]].rf, pt), H.eval_rf(ctx.sc[c["b"]].rf, pt)) for c in rec["conds_raw"]]
    if any(a is None or bb is None or H.holds(c["op"], a, bb) != c["truth"] for c, a, bb in lit):
        return None
    iv = mp.iv
    iv.prec = prec
    vals = {}
    for k, v in pt.items():
        vals[k] = iv.mpf([v.numerator, v.numerator]) / iv.mpf([v.denominator, v.denominator])
    for j, m in enumerate(b["means"]):
        if not m["series"]:
            q = H.eval_rf(ctx.sc[m["y"]].rf, pt) / H.eval_rf(ctx.sc[m["x"]].rf, pt)
            vals[TAU_ATOM.format(j)] = iv.log(iv.mpf([q.numerator, q.numerator]) / iv.mpf([q.denominator,
                                                                                          q.denominator]))

    def ev_poly(p):
        s = iv.mpf(0)
        for mono, c in p.items():
            t = iv.mpf([Fraction(c).numerator] * 2) / iv.mpf([Fraction(c).denominator] * 2)
            for a, e in mono:
                t = t * vals[a] ** int(e) if Fraction(e).denominator == 1 else t * iv.sqrt(vals[a]) ** int(2 * e)
            s += t
        return s

    def ev(rf):
        r = ev_poly(rf.num)
        for k, e in rf.den.items():
            r = r / ev_poly(dict(k)) ** e
        return r
    trunc = coefm = iv.mpf(0)
    for t in b["terms"]:
        m = b["means"][t["j"]]
        U = H.eval_rf(ctx.sc[m["U"]].rf, pt)
        g = abs(ev(t["g"]))
        g = iv.mpf([0, g.b]) if g.a < 0 else g
        Tv = s_k(t["K"]) * U ** t["K"] / (1 - U)
        Cv = sum(c * U ** k for k, c in enumerate(t["coef_diff"]))
        trunc += g * (iv.mpf([Tv.numerator] * 2) / iv.mpf([Tv.denominator] * 2))
        coefm += g * (iv.mpf([Cv.numerator] * 2) / iv.mpf([Cv.denominator] * 2)) if Cv else iv.mpf(0)
    tot = trunc + coefm
    return {"B": [float(tot.a), float(tot.b)], "B_hi": mp.mpf(tot.b), "B_trunc": [float(trunc.a), float(trunc.b)],
            "B_coef": [float(coefm.a), float(coefm.b)]}
