"""IMEX stage 3 (3b), prereg addendum (u): the PLAN of the ladder L1-L4, computed and committed before any Krawczyk step.

    uv run python benchmark/imex_s3/ladder_plan.py            # writes out/LADDER_PLAN.json and out/LADDER_PLAN.md
    uv run python benchmark/imex_s3/ladder_plan.py --check    # recompute; exit 1 if the committed files differ

GOVERNING TEXT. benchmark/prereg/*-imex-s3-addendum-u.md (every numerical choice) and *-imex-s3-addendum-t.md (the
tie rule (1), the assumption T2 of (3), the predictions (5)). This script makes every choice the ladder needs and
writes it down; benchmark/imex_s3/ladder.py reads the plan and never recomputes a choice. Nothing here evaluates a
Krawczyk operator, an interval Jacobian or any enclosure: only exact linear algebra on polynomial coefficients, the
exact Jacobian at the printed point, and exact rational arithmetic for the L3 fixed point.

KEYS. From benchmark/imex_s3/out/RERUN_TIE.json: every key-reading (a) with literal variables (rerun n > 0) gets
L1, L2 (and L3 if c defaults to row sums in both tables); every key-reading (b) with n > 0 gets L4. Key-readings
with n = 0 (route exact) are listed as not laddered. Duplicated keys (same scheme under two keys) are planned and
run separately; the plan records whether their plans agree.

WHERE c DEFAULTS (L3 keys). INPUTS.json holds no c: each key's "source" names its record in
benchmark/imex_s2/out/HARVEST.json "sources", whose "definition_text" is the source's constructor call and whose
"constructor" is IMEXTableau's signature (c_exp = vec(sum(a_exp; dims = 2)), c_imp = vec(sum(a_imp; dims = 2))).
c defaults to row sums in a table iff the call passes no c_exp (resp. c_imp) keyword (regex below) and the
constructor's default is that row sum. Recorded for every laddered key.

THE PLAN PER KEY (the tied view of (t)(1), read by imex_box.LitProblem: the variables in the registered order, the
coloured-tree conditions in the registered order of irk_imex.coloured_trees):
  (u)(2) m' = exact linear rank over Q of the non-constant parts of the m' conditions' residuals (coefficient vectors
      in the monomial basis). Kept = the first m' conditions in registered order that raise the rank; every other
      condition k is dependent: its non-constant part is sum_j c_j (non-constant part of kept j), c_j rational and
      unique; it is a residual IDENTITY iff the constants match too. A condition with no variable is a dependent
      with all c_j = 0 (identity iff its constant is 0). Any non-identity => L1/L2 UNKNOWN 'non-identity
      dependence' (ARS343, (u)(6): 'overdetermined, dependences not identities'). m' > n with every dependence an
      identity => UNKNOWN 'overdetermined: m' > n, no square subsystem' (does not arise here).
      Free variables: exact column-pivoted elimination of the m' x n Jacobian of the kept conditions at the printed
      point (READING A1 below), fixed variables at their printed values.
  (u)(3) L3: T2 elimination, identity check on the c-tied variables, pivots at the printed point, the closed-form
      fixed point, the pre-check (READINGS A3-A7 below).
  L4: reading (b) as stage 2 (identify.decide_imex_b with tie="text", the readers' default limits) plus
      identify_recheck.recheck on the tied view.

THE RECORD. sha256 of INPUTS.json, HARVEST.json, RERUN_TIE.json, the two addenda, every module used. No commit id,
no wall time: the JSON is a pure function of the inputs and the code.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
S2 = ROOT / "benchmark" / "imex_s2"
sys.path.insert(0, str(ROOT))

from physverify import imex_box, irk_imex, literal_expr, rk_box  # noqa: E402

INPUTS = S2 / "out" / "INPUTS.json"
HARVEST = S2 / "out" / "HARVEST.json"
RERUN = HERE / "out" / "RERUN_TIE.json"
OUT = HERE / "out"
PLAN_JSON = OUT / "LADDER_PLAN.json"
PLAN_MD = OUT / "LADDER_PLAN.md"
MODULES = ("imex_box.py", "literal_expr.py", "rk_box.py", "irk_imex.py", "identify.py", "identify_recheck.py",
           "imex_box_recheck.py", "rk_box_recheck.py")
DBM453_M_PRIME = 10          # (u)(2): "for DBM453 this is 10"; another value STOPS the job
C_KW = re.compile(r"\bc_(exp|imp)\s*=")

# ---------------------------------------------------------------- the readings of (u) this plan takes (stated once)

READINGS = {
    "A1 pivoting": "(u)(2) 'exact column-pivoted elimination of the Jacobian at the printed point (largest |pivot|, "
                   "ties broken by registered variable order)': the kept conditions are processed as rows in their "
                   "registered order; for each row, after exact elimination of the columns already chosen, the "
                   "column with the largest |entry| among the columns not yet chosen is chosen (ties: the earliest "
                   "variable in registered order); then that column is eliminated from the rows below. If a row "
                   "has no nonzero entry left, the Jacobian of the kept conditions is singular at the printed "
                   "point: UNKNOWN 'Jacobian of the kept conditions singular at the printed point'. Complete "
                   "pivoting (largest |entry| over all remaining rows and columns) is computed too, as a diagnostic "
                   "only (not used), so the plan shows whether the choice of reading matters.",
    "A2 Y": "(u)(2) 'preconditioner = float64 inverse of the midpoint Jacobian rounded to rationals': the midpoint "
            "Jacobian is exact (Fractions at the box centre), each entry is rounded to the nearest float64 "
            "(float(Fraction)), and the float64 inverse is computed by Gauss-Jordan elimination with partial "
            "pivoting in plain Python floats (IEEE binary64, no BLAS: deterministic across machines); each entry "
            "of the result is converted exactly (Fraction(float)). A zero float pivot or a non-finite entry => "
            "UNKNOWN 'float64 midpoint Jacobian not invertible'. Nothing certified rests on Y (any Y gives a valid "
            "test).",
    "A3 L3 keys": "(u)(3) 'any key where c defaults to row sums in both tables': found from HARVEST.json (INPUTS.json "
                  "holds no c; module docstring). Every laddered key qualifies (all are IMEXTableau calls passing "
                  "neither c_exp nor c_imp), so L3 is planned for ARS343, DBM453 and SSP433.",
    "A4 T2 elimination": "(u)(3) 'eliminate the first-column entry of A_E in rows 2..s as in DBM453_IDENTITIES.md': "
                         "per row i = 2..s, d_i = (row sum of A_E) - (row sum of A_I) as a polynomial in the tied "
                         "variables. If d_i is the zero polynomial, c_E,i = c_I,i holds identically and nothing is "
                         "eliminated in that row. Otherwise A_E[i][1] must be +-(one literal variable v) with d_i "
                         "linear in v (constant nonzero dd_i/dv); v := the solution of d_i = 0, substituted "
                         "everywhere. If A_E[i][1] is anything else, L3 is UNKNOWN 'T2 elimination not defined: "
                         "A_E[i][1] is not a literal variable' (does not arise here). Row 1 is not eliminated "
                         "((u)(3) says rows 2..s); its gap d_1 is handled by the gap rule like every row.",
    "A5 private": "Our reading of 'that row's private c-tie variables' (the task's): a literal variable of the tied "
                  "view that occurs in row i of A_E or A_I and in no other row of either table and in no b entry "
                  "(so after the tie b_E_j = A_I[5][j] = b_I[j] is NOT private). The eliminated A_E[i][1] and the "
                  "named literals (named: true in INPUTS.json) are never movers. 'Non-pivot' = not among the L3 "
                  "free variables.",
    "A6 movers": "gap_i = d_i at the printed values of every tied variable (the eliminated A_E[i][1] at its printed "
                 "value). Mover k (coefficient a_k = dd_i/dk, required constant with |a_k| = 1; otherwise UNKNOWN "
                 "'ambiguous: mover coefficient not +-1', does not arise here) moves by -sign(a_k) * gap_i * w_k / "
                 "sum w, w_k = its half-ulp half-width, so that d_i = 0 with the eliminated A_E[i][1] at its "
                 "printed value. gap_i != 0 with no mover => UNKNOWN 'no fixed variable to close the gap'. Named "
                 "literals (gamma) that are not pivots stay at their printed values. The fixed point of every other "
                 "non-pivot variable is its printed value.",
    "A7 L3 box and post-check": "L3 Krawczyk: the box X is the printed half-ulp box of the L3 free variables, "
                                "midpoint = their printed values ((u)(2)'s box, as (u)(3) says 'as in (2)'); the "
                                "post-check evaluates each eliminated A_E[i][1] (its elimination polynomial) over X "
                                "x {fixed} by the natural interval extension of the expanded polynomial, exact, "
                                "and requires it inside the closed half-ulp box of A_E[i][1].",
    "A9 ARS343 and (u)(6)": "(u)(6) says ARS343's L1/L2 report UNKNOWN 'overdetermined, dependences not "
                            "identities' unless every dependence is an identity, and does not say what happens then. "
                            "The plan finds m' = 3 > n = 2 with EVERY dependence a residual identity, so the "
                            "'unless' branch applies; with m' > n no square subsystem exists, so L2 (and L3, where "
                            "T2 holds identically and changes nothing) is UNKNOWN 'overdetermined: m' = 3 > n = 2, "
                            "no square subsystem'. We report that (6)'s premise is false here rather than use its "
                            "reason string.",
    "A8 non-identity at L3": "(u)(3) names no reason string for a dependent condition that is not a residual "
                             "identity on the c-tied variables; we use (u)(2)'s 'non-identity dependence'.",
}

# ---------------------------------------------------------------- conflicts with the stage 2 code (reported, not resolved)

CONFLICTS = {
    "C1 L1": "(u)(1) defines L1 as 'float64 outward-rounded interval Krawczyk (the stage 2 routine, unchanged except "
             "for the tied variables)' and (u)(2) gives L1 and L2 the printed half-ulp box of the free variables "
             "and Y = the float64 inverse of the midpoint Jacobian. The stage 2 routine (physverify/imex_box.py "
             "reuses rk_box._Search.krawczyk unchanged) is NOT float64 outward-rounded: it evaluates K(X) in exact "
             "rational interval arithmetic (rk_box._pevali, Fraction endpoints), with Y = an inverse rounded to 200 "
             "significant bits (rk_box._inverse, MANTISSA_BITS = 200), over a sub-box of radius min(h * 1e-12, "
             "room / 2) around a Newton point (rk_box.SUBBOX), not over the printed box. No float64 interval "
             "Krawczyk exists in physverify. So 'the stage 2 routine, unchanged' and '(u)(2)'s box and Y in float64 "
             "outward-rounded arithmetic' cannot both hold. Per the brief ('stop and report the conflict rather "
             "than resolve it') L1 is NOT RUN on any key; the team decides. Note for that decision: an "
             "outward-rounded float64 evaluation of the (u)(2) Krawczyk operator encloses the exact one with the "
             "same Y, so if L2 fails, a float64 L1 on the same box and Y fails too; the converse does not hold.",
}

# ---------------------------------------------------------------- small helpers


def _rel(p: Path) -> str:
    return str(p.resolve().relative_to(ROOT))


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def prereg(tag: str) -> Path:
    (p,) = sorted((ROOT / "benchmark" / "prereg").glob(f"*-imex-s3-addendum-{tag}.md"))
    return p


def canonical(obj) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha_of(obj) -> str:
    return hashlib.sha256(canonical(obj).encode("utf-8")).hexdigest()


def fs(x: Fraction) -> str:
    return str(Fraction(x))


# ---------------------------------------------------------------- exact linear algebra (Fractions)

def rref(rows: list[list[Fraction]], ncols: int) -> list[int]:
    """Reduced row echelon form in place; returns the pivot columns."""
    piv, r = [], 0
    for c in range(ncols):
        p = next((i for i in range(r, len(rows)) if rows[i][c] != 0), None)
        if p is None:
            continue
        rows[r], rows[p] = rows[p], rows[r]
        inv = 1 / rows[r][c]
        rows[r] = [x * inv for x in rows[r]]
        for i in range(len(rows)):
            if i != r and rows[i][c] != 0:
                f = rows[i][c]
                rows[i] = [x - f * y for x, y in zip(rows[i], rows[r])]
        piv.append(c)
        r += 1
        if r == len(rows):
            break
    return piv


def rank(rows: list[list[Fraction]]) -> int:
    if not rows:
        return 0
    return len(rref([list(r) for r in rows], len(rows[0])))


def combination(target: list[Fraction], basis: list[list[Fraction]]) -> list[Fraction] | None:
    """c with target = sum_j c_j basis_j (vectors over the same coordinates), or None; unique when basis is
    independent."""
    nb = len(basis)
    ncoord = len(target)
    aug = [[basis[j][k] for j in range(nb)] + [target[k]] for k in range(ncoord)]
    piv = rref(aug, nb + 1)
    if nb in piv:
        return None
    c = [Fraction(0)] * nb
    for r, col in enumerate(piv):
        c[col] = aug[r][nb]
    return c


def column_pivots(J: list[list[Fraction]]) -> tuple[list[int] | None, list[str], int | None]:
    """READING A1: rows in order, per row the largest |entry| among unchosen columns (ties: lowest column), exact
    elimination of that column from the rows below. Returns (columns, pivot values, failing row or None)."""
    a = [list(r) for r in J]
    m = len(a)
    n = len(a[0]) if a else 0
    chosen, pv = [], []
    for r in range(m):
        best, bc = Fraction(0), None
        for c in range(n):
            if c not in chosen and abs(a[r][c]) > best:
                best, bc = abs(a[r][c]), c
        if bc is None:
            return None, pv, r
        chosen.append(bc)
        pv.append(fs(a[r][bc]))
        for q in range(r + 1, m):
            if a[q][bc]:
                f = a[q][bc] / a[r][bc]
                a[q] = [x - f * y for x, y in zip(a[q], a[r])]
    return chosen, pv, None


def complete_pivots(J: list[list[Fraction]]) -> list[int] | None:
    """Diagnostic only: complete pivoting (largest |entry| over remaining rows and columns; ties: lowest row, then
    lowest column)."""
    a = [list(r) for r in J]
    m = len(a)
    n = len(a[0]) if a else 0
    rows_left, chosen = list(range(m)), []
    for _ in range(m):
        best, br, bc = Fraction(0), None, None
        for r in rows_left:
            for c in range(n):
                if c not in chosen and abs(a[r][c]) > best:
                    best, br, bc = abs(a[r][c]), r, c
        if br is None:
            return None
        for r in rows_left:
            if r != br and a[r][bc]:
                f = a[r][bc] / a[br][bc]
                a[r] = [x - f * y for x, y in zip(a[r], a[br])]
        rows_left.remove(br)
        chosen.append(bc)
    return chosen


# ---------------------------------------------------------------- polynomials (rk_box's {((index, exp), ...): coef})

def mono_text(m, names) -> str:
    return "*".join(names[i] if e == 1 else f"{names[i]}^{e}" for i, e in m) or "1"


def poly_json(P: dict, names) -> dict:
    return {mono_text(m, names): fs(c) for m, c in sorted(P.items(), key=lambda kv: (sum(e for _i, e in kv[0]),
                                                                                    kv[0]))}


def substitute(P: dict, v: int, L: dict) -> dict:
    """P with the variable v replaced by the polynomial L."""
    out: dict = {}
    pw = [rk_box._pconst(1)]
    for m, c in P.items():
        e = dict(m).get(v, 0)
        rest = tuple((i, k) for i, k in m if i != v)
        while len(pw) <= e:
            pw.append(rk_box._pmul(pw[-1], L))
        term = rk_box._pmul({rest: c}, pw[e])
        out = rk_box._padd(out, term)
    return out


def nonconst(P: dict) -> dict:
    return {m: c for m, c in P.items() if m}


def const(P: dict) -> Fraction:
    return P.get((), Fraction(0))


def jacobian(polys: list[dict], cols: list[int], x: list[Fraction]) -> list[list[Fraction]]:
    return [[rk_box._peval(rk_box._pderiv(P, i), x) for i in cols] for P in polys]


# ---------------------------------------------------------------- the tied system


def tied_view(lit: dict) -> dict:
    un = [v["name"] for v in lit["variables"] if not v["named"]]
    tv = literal_expr.tie_text(lit["literals"], lit["A_E"], lit["b_E"], lit["A_I"], lit["b_I"], unnamed=un)
    return {"unnamed": un, "classes": tv["classes"], "tag": tv["tag"],
            "view": {k: tv[k] for k in ("literals", "A_E", "b_E", "A_I", "b_I")}}


def problem(view: dict, p: int) -> imex_box.LitProblem:
    return imex_box.LitProblem(view["literals"], view["A_E"], view["b_E"], view["A_I"], view["b_I"], p)


def system_sha(prob, polys: list[dict]) -> str:
    return sha_of([poly_json(P, prob.names) for P in polys])


def select(labels: list[str], polys: list[dict], names) -> dict:
    """(u)(2): m', the kept conditions, the dependent ones with their coefficients and the identity check."""
    monos = sorted({m for P in polys for m in P if m})
    vec = [[nonconst(P).get(m, Fraction(0)) for m in monos] for P in polys]
    kept: list[int] = []
    for k in range(len(polys)):
        if rank([vec[j] for j in kept + [k]]) > len(kept):
            kept.append(k)
    dep = []
    for k in range(len(polys)):
        if k in kept:
            continue
        c = combination(vec[k], [vec[j] for j in kept])
        assert c is not None        # m' is the rank of all of them, so every non-kept one is in the span
        mismatch = const(polys[k]) - sum(cj * const(polys[j]) for cj, j in zip(c, kept))
        dep.append({"condition": labels[k], "coefficients": {labels[j]: fs(cj) for cj, j in zip(c, kept) if cj},
                    "constant_mismatch": fs(mismatch), "identity": mismatch == 0,
                    "has_variable": bool(rk_box._pvars(polys[k]))})
    return {"m_prime": len(kept), "kept": [labels[j] for j in kept], "kept_index": kept, "dependent": dep,
            "monomials": len(monos)}


def pivot_choice(prob, polys: list[dict], kept: list[int], cols: list[int], x: list[Fraction]) -> dict:
    J = jacobian([polys[k] for k in kept], cols, x)
    ch, pv, bad = column_pivots(J)
    cp = complete_pivots(J)
    out = {"jacobian_rank_at_printed": rank(J) if J else 0,
           "complete_pivoting_free_diagnostic": None if cp is None else sorted(prob.names[cols[c]] for c in cp)}
    if ch is None:
        out.update(free=None, pivots=pv, singular_row=bad)
        return out
    out.update(free_in_pivot_order=[prob.names[cols[c]] for c in ch], pivots=pv,
               free=[prob.names[cols[c]] for c in sorted(ch)])
    out["complete_pivoting_agrees"] = out["complete_pivoting_free_diagnostic"] == sorted(out["free"])
    return out


# ---------------------------------------------------------------- per key

def c_default(harvest: dict, source: str) -> dict:
    src = harvest["sources"][source]
    call = src["definition_text"]
    cons = src["constructor"]["text"]
    passed = {f"c_{t}": f"c_{t}" in {f"c_{g}" for g in C_KW.findall(call)} for t in ("exp", "imp")}
    row_sum_default = ("c_exp = vec(sum(a_exp; dims = 2))" in cons and "c_imp = vec(sum(a_imp; dims = 2))" in cons)
    return {"source": source, "call_lines": src["call"]["lines"], "c_exp_passed": passed["c_exp"],
            "c_imp_passed": passed["c_imp"], "constructor_defaults_are_row_sums": row_sum_default,
            "both_default": (not passed["c_exp"]) and (not passed["c_imp"]) and row_sum_default}


def _row_of(cell: str):
    m = re.fullmatch(r"(A_E|A_I)\[(\d+)\]\[(\d+)\]", cell)
    return int(m[2]) if m else None


def plan_u2(prob, labels, polys) -> dict:
    n = len(prob.names)
    sel = select(labels, polys, prob.names)
    out = {"n": n, "m": sum(1 for P in polys if rk_box._pvars(P)), **{k: v for k, v in sel.items()
                                                                       if k != "kept_index"}}
    out["dependent_count"] = len(sel["dependent"])
    out["kept_count"] = sel["m_prime"]
    nonid = [d["condition"] for d in sel["dependent"] if not d["identity"]]
    out["non_identity"] = nonid
    if nonid:
        reason = ("overdetermined, dependences not identities" if sel["m_prime"] > n else
                  "non-identity dependence")
        out.update(status="UNKNOWN", reason=f"{reason} ({', '.join(nonid)})", free=None, fixed=None)
        return out
    if sel["m_prime"] > n:
        out.update(status="UNKNOWN", reason=f"overdetermined: m' = {sel['m_prime']} > n = {n}, no square subsystem",
                   free=None, fixed=None)
        return out
    pc = pivot_choice(prob, polys, sel["kept_index"], list(range(n)), list(prob.center))
    out["pivoting"] = pc
    if pc["free"] is None:
        out.update(status="UNKNOWN", reason="Jacobian of the kept conditions singular at the printed point",
                   free=None, fixed=None)
        return out
    out.update(status="READY", reason=None, free=pc["free"],
               fixed={nm: fs(prob.center[i]) for i, nm in enumerate(prob.names) if nm not in pc["free"]},
               box={nm: [fs(prob.center[i] - prob.half[i]), fs(prob.center[i] + prob.half[i])]
                    for i, nm in enumerate(prob.names) if nm in pc["free"]},
               mid={nm: fs(prob.center[i]) for i, nm in enumerate(prob.names) if nm in pc["free"]})
    return out


def plan_l3(prob, labels, polys, named: set, is_l3: bool) -> dict:
    if not is_l3:
        return {"status": "NOT AN L3 KEY", "reason": "c does not default to row sums in both tables"}
    s, names = prob.s, prob.names
    idx = {nm: i for i, nm in enumerate(names)}
    AE, bE = prob.tabs["E"]
    AI, bI = prob.tabs["I"]
    gaps = []
    for i in range(s):
        d = {}
        for j in range(s):
            d = rk_box._padd(d, AE[i][j])
            d = rk_box._padd(d, {m: -c for m, c in AI[i][j].items()})
        gaps.append(d)
    out = {"row_gap_polynomials": {str(i + 1): poly_json(gaps[i], names) for i in range(s)}}
    # T2 elimination (A4)
    elim, subst = [], {}
    for i in range(1, s):
        d = gaps[i]
        if not d:
            elim.append({"row": i + 1, "eliminated": None, "note": "c_E = c_I holds identically in this row"})
            continue
        cell = AE[i][0]
        if len(cell) != 1 or sum(e for _i, e in next(iter(cell))) != 1 or abs(next(iter(cell.values()))) != 1:
            out.update(status="UNKNOWN", reason=f"T2 elimination not defined: A_E[{i + 1}][1] is not a literal "
                                                "variable", eliminations=elim)
            return out
        ((v, _e),) = next(iter(cell))
        a = rk_box._pderiv(d, v)
        if set(a) - {()} or not a:
            out.update(status="UNKNOWN", reason=f"T2 elimination not defined: row {i + 1} gap not linear in "
                                                f"{names[v]}", eliminations=elim)
            return out
        av = a[()]
        rest = rk_box._padd(d, {((v, 1),): -av})
        L = {m: -c / av for m, c in rest.items()}
        subst[v] = L
        elim.append({"row": i + 1, "eliminated": names[v], "expression": poly_json(L, names)})
    out["eliminations"] = elim
    # the c-tied system
    sp = []
    for P in polys:
        Q = P
        for v, L in subst.items():
            Q = substitute(Q, v, L)
        sp.append(Q)
    out["system_sha256"] = system_sha(prob, sp)
    gone = set(subst)
    cols = [i for i in range(len(names)) if i not in gone]
    out["variables"] = [names[i] for i in cols]
    sel = select(labels, sp, names)
    out.update({k: v for k, v in sel.items() if k != "kept_index"})
    out["kept_count"], out["dependent_count"] = sel["m_prime"], len(sel["dependent"])
    nonid = [d["condition"] for d in sel["dependent"] if not d["identity"]]
    out["non_identity"] = nonid
    if nonid:
        out.update(status="UNKNOWN", reason=f"non-identity dependence ({', '.join(nonid)})")
        return out
    if sel["m_prime"] > len(cols):
        out.update(status="UNKNOWN", reason=f"overdetermined: m' = {sel['m_prime']} > {len(cols)} variables")
        return out
    # pivots at the printed point, before anything moves
    pc = pivot_choice(prob, sp, sel["kept_index"], cols, list(prob.center))
    out["pivoting"] = pc
    if pc["free"] is None:
        out.update(status="UNKNOWN", reason="Jacobian of the kept conditions singular at the printed point")
        return out
    free = set(pc["free"])
    # private variables (A5), the gaps at the printed values and the movers (A6)
    rows_of = {}
    for nm, d in prob.variables.items():
        rs = {_row_of(c) for c in d["in"]}
        rows_of[nm] = rs
    x = list(prob.center)
    fixed = {}
    rows = []
    ok, why = True, None
    for i in range(s):
        g = rk_box._peval(gaps[i], prob.center)
        priv = [nm for nm in names if rows_of[nm] == {i + 1} and nm not in named
                and idx[nm] not in gone]
        movers = [nm for nm in priv if nm not in free]
        row = {"row": i + 1, "gap": fs(g), "private": priv, "movers": movers, "moves": {}}
        if g != 0:
            if not movers:
                rows.append(row)
                if ok:
                    ok, why = False, f"no fixed variable to close the gap (row {i + 1}, gap {fs(g)})"
                continue
            coef = {nm: rk_box._pderiv(gaps[i], idx[nm]) for nm in movers}
            if any(set(c) != {()} or abs(c[()]) != 1 for c in coef.values()):
                rows.append(row)
                if ok:
                    ok, why = False, f"ambiguous: mover coefficient not +-1 (row {i + 1})"
                continue
            W = sum(prob.half[idx[nm]] for nm in movers)
            for nm in movers:
                a = coef[nm][()]
                dlt = -(1 if a > 0 else -1) * g * prob.half[idx[nm]] / W
                x[idx[nm]] = prob.center[idx[nm]] + dlt
                row["moves"][nm] = {"coefficient": fs(a), "delta": fs(dlt), "value": fs(x[idx[nm]]),
                                    "half_width": fs(prob.half[idx[nm]]), "inside_box": abs(dlt) <= prob.half[idx[nm]]}
            row["gap_after"] = fs(rk_box._peval(gaps[i], x))
        rows.append(row)
    out["rows"] = rows
    # Everything below is recorded even when a gap row already decided (status by precedence: gap rule first).
    for i in cols:
        if names[i] not in free:
            fixed[names[i]] = fs(x[i])
    # pre-check: moved variables and eliminated A_E[i][1] at the fixed point inside their boxes (exact)
    pre = {}
    for row in rows:
        for nm, mv in row["moves"].items():
            pre[nm] = mv["inside_box"]
    elim_at = {}
    for v, L in subst.items():
        val = rk_box._peval(L, x)
        inside = abs(val - prob.center[v]) <= prob.half[v]
        elim_at[names[v]] = {"value": fs(val), "printed": fs(prob.center[v]), "half_width": fs(prob.half[v]),
                             "inside_box": inside}
        pre[names[v]] = inside
    out["eliminated_at_fixed_point"] = elim_at
    out["pre_check"] = {"inside": pre, "passes": all(pre.values())}
    out["fixed"] = fixed
    out["free"] = pc["free"]
    out["box"] = {names[i]: [fs(prob.center[i] - prob.half[i]), fs(prob.center[i] + prob.half[i])] for i in cols
                  if names[i] in free}
    out["mid"] = {names[i]: fs(prob.center[i]) for i in cols if names[i] in free}
    if not ok:
        out["fixed_point_complete"] = False
        out["note"] = ("a gap row has no mover: the fixed point above is partial (that row unmoved) and the "
                       "pre-check on it is a diagnostic only; no Krawczyk step at L3")
        out.update(status="UNKNOWN", reason=why)
        return out
    out["fixed_point_complete"] = True
    if not out["pre_check"]["passes"]:
        out.update(status="UNKNOWN", reason="c-tie leaves the box (pre-check)")
        return out
    out.update(status="READY", reason=None)
    return out


def plan_key(k: dict, harvest: dict) -> dict:
    lit = k["literal"]
    tv = tied_view(lit)
    prob = problem(tv["view"], k["p"])
    labels = [lab for lab, _g, _r in prob.conditions]
    polys = [g for _lab, g, _r in prob.conditions]
    named = {v["name"] for v in lit["variables"] if v["named"]}
    cd = c_default(harvest, k["source"])
    rec = {"key": k["key"], "scheme": k["scheme"], "p": k["p"],
           "tie": {"tag": tv["tag"], "unnamed": tv["unnamed"],
                   "classes": {v: [[m["position"], m["sign"]] for m in ms] for v, ms in tv["classes"].items()}},
           "view": tv["view"], "view_sha256": sha_of(tv["view"]),
           "variables": [{"name": nm, "printed": prob.variables[nm]["literal"], "named": nm in named,
                          "half_width": fs(h), "in": prob.variables[nm]["in"]}
                         for nm, h in zip(prob.names, prob.half)],
           "conditions": labels, "system_sha256": system_sha(prob, polys),
           "residuals_at_printed": {lab: fs(rk_box._peval(P, prob.center)) for lab, P in zip(labels, polys)},
           "c_default": cd}
    u2 = plan_u2(prob, labels, polys)
    rec["u2"] = u2
    rec["L1"] = {"status": "NOT RUN", "reason": "conflict C1: the stage 2 routine is not the float64 interval "
                                                "Krawczyk of (u)(1)/(u)(2); reported, not resolved"}
    rec["L2"] = {"status": u2["status"], "reason": u2["reason"]}
    rec["L3"] = plan_l3(prob, labels, polys, named, cd["both_default"])
    rec["L4"] = {"status": "READY", "call": "identify.decide_imex_b(literals, A_E, b_E, A_I, b_I, p, tie='text', "
                                            "unnamed=<names flagged named: false>), stage 2 defaults; then "
                                            "identify_recheck.recheck(<tied view>, verdict)"}
    return rec


def build() -> dict:
    inputs = json.loads(INPUTS.read_text(encoding="utf-8"))
    harvest = json.loads(HARVEST.read_text(encoding="utf-8"))
    rerun = json.loads(RERUN.read_text(encoding="utf-8"))
    by_key = {k["key"]: k for k in inputs["keys"]}
    laddered, not_laddered = [], []
    for r in rerun["keys"]:
        rd = r.get("readings") or {}
        if not rd:
            not_laddered.append({"key": r["key"], "scheme": r["scheme"], "why": "class X: no table, not read"})
            continue
        for name in ("a", "b"):
            if name not in rd:
                continue
            n = rd[name]["rerun"]["n"]
            if n:
                if r["key"] not in laddered:
                    laddered.append(r["key"])
            else:
                not_laddered.append({"key": r["key"], "scheme": r["scheme"], "reading": name, "n": n,
                                     "route": rd[name]["rerun"]["route"], "verdict": rd[name]["rerun"]["verdict"],
                                     "why": "n = 0: exact route, not laddered"})
        if "a" not in rd and "b" not in rd:
            not_laddered.append({"key": r["key"], "scheme": r["scheme"], "why": "exact reading only (no literal "
                                                                                "input): not laddered"})
    keys = [plan_key(by_key[k], harvest) for k in laddered]
    # duplicated schemes: the plans must agree (everything but the key name)
    dup = {}
    for rec in keys:
        dup.setdefault(rec["scheme"], []).append(rec)
    dups = []
    for sch, recs in dup.items():
        if len(recs) > 1:
            strip = [sha_of({x: v for x, v in r.items() if x not in ("key", "c_default")}) for r in recs]
            dups.append({"scheme": sch, "keys": [r["key"] for r in recs], "plans_agree": len(set(strip)) == 1})
    stop = []
    for rec in keys:
        if rec["scheme"] == "DBM453" and rec["u2"]["m_prime"] != DBM453_M_PRIME:
            stop.append(f"{rec['key']}: m' = {rec['u2']['m_prime']} != {DBM453_M_PRIME} ((u)(2)): STOP")
    pt, pu = prereg("t"), prereg("u")
    return {"what": "IMEX stage 3 ladder plan (prereg addendum (u)): every choice of L1-L4, computed before any "
                    "Krawczyk step",
            "record": {"inputs": {_rel(p): _sha(p) for p in (INPUTS, HARVEST, RERUN, pt, pu)},
                       "modules_sha256": {m: _sha(ROOT / "physverify" / m) for m in MODULES},
                       "ladder_plan.py": _sha(Path(__file__))},
            "readings": READINGS, "conflicts": CONFLICTS, "stop": stop,
            "dbm453_m_prime_expected": DBM453_M_PRIME,
            "keys": keys, "duplicates": dups, "not_laddered": not_laddered}


# ---------------------------------------------------------------- the report

def _list(xs) -> str:
    return ", ".join(xs) if xs else "-"


def render(plan: dict) -> str:
    L = ["# IMEX stage 3 ladder: the plan (prereg addendum (u))", "",
         "Generated by `benchmark/imex_s3/ladder_plan.py`; the data is `LADDER_PLAN.json`. Computed and committed "
         "before any Krawczyk step on any key ((t)(5c)(ii)). Exact linear algebra and exact rational arithmetic "
         "only; no enclosure, interval Jacobian or Krawczyk operator is evaluated here.", "",
         "## Inputs", ""]
    L += [f"- `{p}` sha256 `{h}`" for p, h in plan["record"]["inputs"].items()]
    L += [f"- `physverify/{m}` sha256 `{h}`" for m, h in plan["record"]["modules_sha256"].items()]
    L += [f"- `benchmark/imex_s3/ladder_plan.py` sha256 `{plan['record']['ladder_plan.py']}`", ""]
    L += ["## STOP check", "",
          f"(u)(2) says m' = {plan['dbm453_m_prime_expected']} for DBM453. "
          + ("Result: " + "; ".join(plan["stop"]) if plan["stop"] else
             "Both DBM453 keys give m' = 10: no stop."), ""]
    L += ["## Conflict reported, not resolved", ""]
    L += [f"- **{k}**: {v}" for k, v in plan["conflicts"].items()]
    L += ["", "## Readings of (u) this plan takes", ""]
    L += [f"- **{k}**: {v}" for k, v in plan["readings"].items()]
    L += ["", "## Keys", "",
          "Laddered (literal variables, n > 0): " + ", ".join(f"{r['key']} ({r['scheme']})" for r in plan["keys"])
          + ".", "",
          "Duplicates (planned separately; plans compared on everything but the key name and its source record): "
          + "; ".join(f"{d['scheme']} {' / '.join(d['keys'])}: {'agree' if d['plans_agree'] else 'DIFFER'}"
                      for d in plan["duplicates"]) + ".", "",
          "Where c defaults (L3 keys), from HARVEST.json `sources[<source>]` (call text and constructor):", "",
          "| key | scheme | call lines | c_exp passed | c_imp passed | constructor defaults row sums | L3 |",
          "|---|---|---|---|---|---|---|"]
    for r in plan["keys"]:
        c = r["c_default"]
        L.append(f"| {r['key']} | {r['scheme']} | {c['call_lines'][0]}-{c['call_lines'][1]} | {c['c_exp_passed']} "
                 f"| {c['c_imp_passed']} | {c['constructor_defaults_are_row_sums']} | {c['both_default']} |")
    L += ["", "Not laddered:", ""]
    L += [f"- {x['key']} ({x['scheme']})" + (f" reading {x['reading']}: n = {x['n']}, route {x['route']}, "
                                             f"{x['verdict']}" if "reading" in x else "") + f": {x['why']}"
          for x in plan["not_laddered"]]
    L += ["", "## L1 / L2: the (u)(2) square subsystem", "",
          "| key | scheme | n | m | m' | kept | dependent | non-identity | free variables | L1 | L2 status |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in plan["keys"]:
        u = r["u2"]
        L.append(f"| {r['key']} | {r['scheme']} | {u['n']} | {u['m']} | {u['m_prime']} | {u['kept_count']} | "
                 f"{u['dependent_count']} | {_list(u['non_identity'])} | {_list(u['free'] or [])} | "
                 f"{r['L1']['status']} | {u['status']}{': ' + u['reason'] if u['reason'] else ''} |")
    L += ["", "Kept and dependent conditions (coefficients c_j: dependent = sum c_j kept_j; identity = constants "
          "match too):", ""]
    for r in plan["keys"]:
        u = r["u2"]
        L.append(f"- {r['key']} ({r['scheme']}): kept {_list(u['kept'])}")
        for d in u["dependent"]:
            co = ", ".join(f"{kk}: {v}" for kk, v in d["coefficients"].items()) or "all 0"
            L.append(f"  - {d['condition']} = [{co}]; identity {d['identity']}"
                     + ("" if d["identity"] else f" (constant mismatch {d['constant_mismatch']})"))
        if u.get("pivoting"):
            pv = u["pivoting"]
            L.append(f"  - pivot order {_list(pv.get('free_in_pivot_order') or [])}; exact Jacobian rank at the "
                     f"printed point {pv['jacobian_rank_at_printed']}; complete pivoting (diagnostic) "
                     f"{_list(pv['complete_pivoting_free_diagnostic'] or [])}, agrees: "
                     f"{pv.get('complete_pivoting_agrees')}")
    L += ["", "## L3: the identity route under T2 (c_E = c_I)", "",
          "| key | scheme | eliminated | variables | m' | kept | dependent | non-identity | free | status |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for r in plan["keys"]:
        t = r["L3"]
        el = [e["eliminated"] for e in t.get("eliminations", []) if e.get("eliminated")]
        L.append(f"| {r['key']} | {r['scheme']} | {_list(el)} | {len(t.get('variables', []))} | "
                 f"{t.get('m_prime', '-')} | {t.get('kept_count', '-')} | {t.get('dependent_count', '-')} | "
                 f"{_list(t.get('non_identity', []))} | {_list(t.get('free') or [])} | {t['status']}"
                 f"{': ' + t['reason'] if t.get('reason') else ''} |")
    for r in plan["keys"]:
        t = r["L3"]
        L += ["", f"### {r['key']} ({r['scheme']}) L3 detail", ""]
        for e in t.get("eliminations", []):
            if e.get("eliminated"):
                L.append(f"- row {e['row']}: {e['eliminated']} := "
                         + " + ".join(f"({c})*{m}" for m, c in e["expression"].items()))
            else:
                L.append(f"- row {e['row']}: {e['note']}")
        for d in t.get("dependent", []):
            co = ", ".join(f"{kk}: {v}" for kk, v in d["coefficients"].items()) or "all 0"
            L.append(f"- dependent {d['condition']} = [{co}]; identity {d['identity']}")
        for row in t.get("rows", []):
            L.append(f"- row {row['row']}: gap at the printed values {row['gap']}; private {_list(row['private'])}; "
                     f"movers {_list(row['movers'])}"
                     + "".join(f"; {nm} moves by {mv['delta']} (half-width {mv['half_width']}, inside "
                               f"{mv['inside_box']})" for nm, mv in row["moves"].items()))
        if t.get("free"):
            L.append(f"- free variables ({len(t['free'])}): {_list(t['free'])}")
            L.append(f"- fixed variables ({len(t['fixed'])}):")
            for nm, v in t["fixed"].items():
                pr = next(x["printed"] for x in r["variables"] if x["name"] == nm)
                moved = Fraction(v) != Fraction(pr)
                L.append(f"  - {nm} = {v}" + (f" (moved from {pr})" if moved else " (printed)"))
            for nm, e in t.get("eliminated_at_fixed_point", {}).items():
                L.append(f"- eliminated {nm} at the fixed point = {e['value']} (printed {e['printed']}, half-width "
                         f"{e['half_width']}, inside {e['inside_box']})")
            L.append(f"- pre-check passes: {t['pre_check']['passes']}"
                     + ("" if t.get("fixed_point_complete") else " (DIAGNOSTIC ONLY: " + t["note"] + ")"))
        if t.get("pivoting"):
            pv = t["pivoting"]
            L.append(f"- pivot order {_list(pv.get('free_in_pivot_order') or [])}; exact Jacobian rank at the "
                     f"printed point {pv['jacobian_rank_at_printed']}; complete pivoting (diagnostic) "
                     f"{_list(pv['complete_pivoting_free_diagnostic'] or [])}, agrees: "
                     f"{pv.get('complete_pivoting_agrees')}")
    L += ["", "## L4", "", "Every laddered key: " + plan["keys"][0]["L4"]["call"] + "." if plan["keys"] else ""]
    return "\n".join(L) + "\n"


def write(plan: dict) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    PLAN_JSON.write_text(json.dumps(plan, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    PLAN_MD.write_text(render(plan), encoding="utf-8")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    plan = build()
    if a.check:
        old = json.loads(PLAN_JSON.read_text(encoding="utf-8"))
        bad = [k for k in plan if old.get(k) != plan[k]]
        bad += ["LADDER_PLAN.md"] if PLAN_MD.read_text(encoding="utf-8") != render(old) else []
        print("DIFFERENT: " + ", ".join(bad) if bad else "same")
        return 1 if bad else 0
    write(plan)
    for s in plan["stop"]:
        print("STOP:", s)
    print(PLAN_JSON)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
