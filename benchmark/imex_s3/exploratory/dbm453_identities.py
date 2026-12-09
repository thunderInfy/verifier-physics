"""EXPLORATORY (no verdict, grade or preregistered result depends on this). IMEX stage 3: do the 7 dependent order
conditions of DBM453 (IMEX stage 2 run 1, keys CliMA/ClimaTimeSteppers.jl#21 and #69) hold IDENTICALLY as polynomials
in the literal variables, or only at the printed point?

Input: the literal-variable input of key #21 in benchmark/imex_s2/out/INPUTS.json (key #69 has the same input; the
script checks that). Entries are parsed by physverify.identify's parser, as in run 1, and turned into polynomials
with Fraction coefficients (a small exact polynomial type below; the project does not depend on sympy). Everything is
exact except step 0, which re-runs the float64 rank diagnostic (benchmark/imex_s2/rank_diag.py) only to recover the
list of kept / dependent conditions and the float coefficients, and checks that it matches run 1's record.

Residual of a coloured tree t (order <= 3): r_t = b_{col(t)} . Phi_t - 1/gamma(t) (irk_imex's convention).
For each tie set (T0 none; T1 A_I_5_j := b_E_j; T2 = T1 plus c_E = c_I row by row, eliminating A_E_i_1) and each
dependent condition g:
  (a) is the non-constant part of r_g in the Q-span of the non-constant parts of the 13 kept r_k (exact linear algebra
      on monomial coefficient vectors)? If yes: the rational coefficients c_k, and whether the constants match too,
      i.e. whether r_g = sum c_k r_k holds identically (then g is implied by the kept conditions everywhere) or only
      grad r_g = sum c_k grad r_k (then the kept conditions force r_g to a nonzero constant: inconsistent).
  (b) for the 5 integer-coefficient dependences, the rounded rank_diag combination tested as an identity.
Also: the exact rank of the 20 x n Jacobian at two seeded random rational points (a lower bound on the generic rank
over Q(vars), equal to it unless a point lies on a proper subvariety) and at the printed decimals taken as exact
rationals, and the linear rank of the residual polynomials (non-constant parts).

No Groebner bases or polynomial-coefficient syzygies (out of scope).

Usage: uv run python benchmark/imex_s3/exploratory/dbm453_identities.py [--check]
  --check: recompute and compare with the committed DBM453_IDENTITIES.json (ignores run metadata): exact, except
           float vs float within math.isclose(rel_tol=1e-10, abs_tol=1e-12) (same_up_to_float_noise).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import subprocess
import sys
import time
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "benchmark" / "imex_s2"))

from physverify import identify, irk_imex  # noqa: E402

import rank_diag  # noqa: E402

INPUTS = ROOT / "benchmark" / "imex_s2" / "out" / "INPUTS.json"
RUN1 = ROOT / "benchmark" / "imex_s2" / "out" / "run_1.json"
KEYS = ("CliMA/ClimaTimeSteppers.jl#21", "CliMA/ClimaTimeSteppers.jl#69")
OUT_JSON = HERE / "DBM453_IDENTITIES.json"
OUT_MD = HERE / "DBM453_IDENTITIES.md"
SEEDS = (20261209, 4531)
LABEL = "EXPLORATORY (no verdict, grade or preregistered result depends on this)"
ONE = ()  # the empty monomial


# ---------------------------------------------------------------- exact polynomials
# A polynomial is a dict {monomial: Fraction}; a monomial is a sorted tuple of variable names (with repeats).

def P_const(c):
    c = Fraction(c)
    return {ONE: c} if c else {}


def P_var(n):
    return {(n,): Fraction(1)}


def P_add(a, b, sign=1):
    out = dict(a)
    for m, c in b.items():
        v = out.get(m, 0) + sign * c
        if v:
            out[m] = v
        else:
            out.pop(m, None)
    return out


def P_scale(a, k):
    k = Fraction(k)
    return {m: c * k for m, c in a.items()} if k else {}


def P_mul(a, b):
    out = {}
    for ma, ca in a.items():
        for mb, cb in b.items():
            m = tuple(sorted(ma + mb))
            v = out.get(m, 0) + ca * cb
            if v:
                out[m] = v
            else:
                out.pop(m, None)
    return out


def P_sum(polys):
    out = {}
    for p in polys:
        out = P_add(out, p)
    return out


def P_eval(a, point):
    tot = Fraction(0)
    for m, c in a.items():
        t = c
        for n in m:
            t *= point[n]
        tot += t
    return tot


def P_diff(a, n):
    out = {}
    for m, c in a.items():
        k = m.count(n)
        if k:
            lst = list(m)
            lst.remove(n)
            out = P_add(out, {tuple(lst): c * k})
    return out


def P_str(a):
    if not a:
        return "0"
    parts = []
    for m in sorted(a, key=lambda m: (len(m), m)):
        c = a[m]
        mono = "*".join(m)
        if not mono:
            parts.append(str(c))
        elif c == 1:
            parts.append(mono)
        elif c == -1:
            parts.append("-" + mono)
        else:
            parts.append(f"{c}*{mono}")
    return " + ".join(parts).replace("+ -", "- ")


def to_poly(node, env):
    k = node[0]
    if k == "c":
        return P_const(node[1])
    if k == "v":
        return env[node[1]]
    if k == "neg":
        return P_scale(to_poly(node[1], env), -1)
    if k == "pow":
        out, base = P_const(1), to_poly(node[1], env)
        for _ in range(node[2]):
            out = P_mul(out, base)
        return out
    a, b = to_poly(node[1], env), to_poly(node[2], env)
    if k == "+":
        return P_add(a, b)
    if k == "-":
        return P_add(a, b, -1)
    if k == "*":
        return P_mul(a, b)
    if set(b) <= {ONE} and b:  # division by a nonzero constant only
        return P_scale(a, 1 / b[ONE])
    raise ValueError("division by a non-constant: not a polynomial")


# ---------------------------------------------------------------- exact linear algebra (Fractions)

def rref(rows, ncols):
    """Reduced row echelon form in place; returns pivot columns."""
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


def rank(rows):
    if not rows:
        return 0
    rows = [list(map(Fraction, r)) for r in rows]
    return len(rref(rows, len(rows[0])))


def span_test(target, basis):
    """x with target = sum x_k basis_k (polys, compared on all monomials), or None; plus rank(basis), #free."""
    monos = sorted({m for d in basis + [target] for m in d}, key=lambda m: (len(m), m))
    nb = len(basis)
    aug = [[d.get(m, Fraction(0)) for d in basis] + [target.get(m, Fraction(0))] for m in monos]
    piv = rref(aug, nb + 1)
    if nb in piv:
        return None, len(piv) - 1, None
    x = [Fraction(0)] * nb
    for r, c in enumerate(piv):
        x[c] = aug[r][nb]
    return x, len(piv), nb - len(piv)


# ---------------------------------------------------------------- the problem

def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_input():
    data = json.loads(INPUTS.read_text())
    ks = {k["key"]: k for k in data["keys"] if k["key"] in KEYS}
    assert set(ks) == set(KEYS), sorted(ks)
    assert ks[KEYS[0]]["literal"] == ks[KEYS[1]]["literal"], "keys #21 and #69 differ"
    return ks[KEYS[0]]


def parse_tables(lit):
    parser = identify._Parser(lit["literals"])
    s = len(lit["b_E"])
    trees = {}
    for side in "EI":
        trees[side] = ([[parser.parse(lit[f"A_{side}"][i][j], f"A_{side}[{i + 1}][{j + 1}]", j >= i)
                         for j in range(s)] for i in range(s)],
                       [parser.parse(lit[f"b_{side}"][i], f"b_{side}[{i + 1}]", False) for i in range(s)])
    assert not parser.inline, parser.inline
    return trees


def tables(trees, env):
    return {side: ([[to_poly(t, env) for t in row] for row in A], [to_poly(t, env) for t in b])
            for side, (A, b) in trees.items()}


def residuals(tabs, p=3):
    s = len(tabs["E"][1])
    phi = {}

    def weights(label):
        if label not in phi:
            vec = [P_const(1)] * s
            for ch in irk_imex._cchildren(label):
                w, A = weights(ch), tabs[ch[0]][0]
                vec = [P_mul(vec[i], P_sum(P_mul(A[i][j], w[j]) for j in range(s))) for i in range(s)]
            phi[label] = vec
        return phi[label]

    out = {}
    for lab, _n, g in irk_imex.coloured_trees(p):
        b = tabs[lab[0]][1]
        out[lab] = P_add(P_sum(P_mul(b[i], weights(lab)[i]) for i in range(s)), P_const(Fraction(1, g)), -1)
    return out


def tie_sets(names, trees):
    """{name: (description, env, eliminated names)}. env maps every literal name to its polynomial."""
    base = {n: P_var(n) for n in names}
    t1 = dict(base)
    for j in range(1, 5):
        t1[f"A_I_5_{j}"] = P_var(f"b_E_{j}")
    tabs1 = tables(trees, t1)
    AE, AI = tabs1["E"][0], tabs1["I"][0]
    t2 = dict(t1)
    elim = []
    for i in range(1, len(AE)):
        v = f"A_E_{i + 1}_1"
        cE, cI = P_sum(AE[i]), P_sum(AI[i])
        d = P_add(cE, cI, -1)  # c_E - c_I, linear; solve d = 0 for v
        a = d[(v,)]
        assert all(v not in m or m == (v,) for m in d), d
        sol = P_scale(P_add(d, {(v,): a}, -1), -1 / a)
        t2[v] = sol
        elim.append(f"{v} := {P_str(sol)} (row {i + 1}: c_E = {P_str(cE)}, c_I = {P_str(cI)})")
    gone1 = [f"A_I_5_{j}" for j in range(1, 5)]
    return {
        "T0": ("no ties (the run 1 input as is)", base, []),
        "T1": ("A_I_5_j := b_E_j, j = 1..4 (A_I row 5 = b_E; the signs already match)", t1, gone1),
        "T2": ("T1, plus c_E = c_I row by row, imposed by eliminating the first-column entry of A_E in rows 2..5 "
               "(row 1 is zero in both): " + "; ".join(elim), t2, gone1 + [f"A_E_{i}_1" for i in range(2, 6)]),
    }


def jac_rank_at(res_list, gens, point):
    return rank([[P_eval(P_diff(r, v), point) for v in gens] for r in res_list])


def random_point(gens, seed):
    rng = random.Random(seed)
    return {v: Fraction(rng.randint(-97, 97), rng.randint(1, 31)) for v in gens}


def run():
    t0 = time.monotonic()
    key = load_input()
    lit = key["literal"]
    names = [v["name"] for v in lit["variables"]]
    trees = parse_tables(lit)

    # step 0: float diagnostic (as in run 1), checked against the stored run 1 record
    diag = rank_diag.diagnose(lit["literals"], lit["A_E"], lit["b_E"], lit["A_I"], lit["b_I"], key["p"], {},
                              "printed values")
    run1 = json.loads(RUN1.read_text())
    stored = next(r for r in run1["keys"] if r["key"] == KEYS[0])["rank_diagnostic"]
    assert diag["independent"] == stored["independent"], (diag["independent"], stored["independent"])
    assert [d["condition"] for d in diag["dependent"]] == [d["condition"] for d in stored["dependent"]]
    kept = diag["independent"]
    dependent = {d["condition"]: d["on"] for d in diag["dependent"]}
    integer_combo = {}
    for g, on in dependent.items():
        rounded = {k: round(c) for k, c in on.items()}
        if all(abs(c - rounded[k]) < 1e-9 for k, c in on.items()):
            integer_combo[g] = rounded

    printed = {n: Fraction(lit["literals"][n]) for n in names}
    ties = tie_sets(names, trees)
    # the printed point moved onto c_E = c_I (A_E_i_1 from T2's elimination, evaluated at the printed values)
    on_t2 = dict(printed)
    for v in (f"A_E_{i}_1" for i in range(2, 6)):
        on_t2[v] = P_eval(ties["T2"][1][v], printed)
    shift = {v: str(on_t2[v] - printed[v]) for v in (f"A_E_{i}_1" for i in range(2, 6))}
    out_ties = {}
    for tname, (desc, env, gone) in ties.items():
        res = residuals(tables(trees, env), key["p"])
        labels = list(res)
        gens = [n for n in names if n not in gone]
        nc = {lab: {m: c for m, c in r.items() if m != ONE} for lab, r in res.items()}
        const = {lab: r.get(ONE, Fraction(0)) for lab, r in res.items()}
        basis = [nc[k] for k in kept]
        conds = {}
        kept_rank = None
        for g in dependent:
            coef, kept_rank, free = span_test(nc[g], basis)
            entry = {"in_span": coef is not None}
            if coef is not None:
                mismatch = const[g] - sum(c * const[k] for c, k in zip(coef, kept))
                entry["coefficients"] = {k: str(c) for c, k in zip(coef, kept) if c != 0}
                entry["coefficients_unique"] = free == 0
                entry["constant_mismatch"] = str(mismatch)
                entry["residual_identity"] = mismatch == 0
            if g in integer_combo:
                combo = integer_combo[g]
                diff = P_add(res[g], P_sum(P_scale(res[k], c) for k, c in combo.items()), -1)
                left = [m for m in diff if m != ONE]
                entry["integer_combination"] = {
                    "combination": combo,
                    "gradient_identity": not left,
                    "residual_identity": not diff,
                    "constant_mismatch": str(diff.get(ONE, Fraction(0))) if not left else None,
                    "nonconstant_terms_left": len(left),
                }
            conds[g] = entry
        monos = sorted({m for d in nc.values() for m in d}, key=lambda m: (len(m), m))
        lin_rank = rank([[nc[lab].get(m, 0) for m in monos] for lab in labels])
        reslist = [res[lab] for lab in labels]
        out_ties[tname] = {
            "ties": desc,
            "n_variables": len(gens),
            "jacobian_rank_random_points": {str(sd): jac_rank_at(reslist, gens, random_point(gens, sd))
                                            for sd in SEEDS},
            "jacobian_rank_printed_values_exact": jac_rank_at(reslist, gens, printed),
            "jacobian_rank_printed_values_moved_to_c_E_eq_c_I_exact": jac_rank_at(reslist, gens, on_t2),
            "linear_rank_of_nonconstant_parts_all_20": lin_rank,
            "linear_rank_of_nonconstant_parts_kept_13": kept_rank,
            "dependent": conds,
        }

    # do the printed decimals satisfy the ties? (exact differences)
    tabs0 = tables(trees, {n: P_var(n) for n in names})
    AE, AI = tabs0["E"][0], tabs0["I"][0]
    cdiff = [str(P_eval(P_add(P_sum(AE[i]), P_sum(AI[i]), -1), printed)) for i in range(len(AE))]
    tdiff = [str(printed[f"A_I_5_{j}"] - printed[f"b_E_{j}"]) for j in range(1, 5)]
    res0 = residuals(tabs0, key["p"])

    return {
        "label": LABEL,
        "what": "DBM453 (IMEX stage 2 run 1): do the dependent order-3 conditions hold identically as polynomials?",
        "keys": list(KEYS),
        "input": str(INPUTS.relative_to(ROOT)),
        "input_sha256": _sha256(INPUTS),
        "run1": str(RUN1.relative_to(ROOT)),
        "run1_sha256": _sha256(RUN1),
        "n_literals": len(names),
        "m_conditions": len(res0),
        "float_diagnostic": {"rank": diag["rank"], "kept": kept, "dependent": dependent,
                             "matches_run1_record": True},
        "integer_dependences": sorted(integer_combo),
        "printed_values": {
            "A_I_5_j_minus_b_E_j": tdiff,
            "c_E_minus_c_I_by_row": cdiff,
            "shift_of_A_E_i_1_to_reach_c_E_eq_c_I": shift,
            "residuals_float": {lab: float(P_eval(r, printed)) for lab, r in res0.items()},
        },
        "tie_sets": out_ties,
        "seeds": list(SEEDS),
        "_seconds": round(time.monotonic() - t0, 1),
    }


def source_ties():
    """What the source (as recorded in HARVEST.json; the file itself is not in our repo) states."""
    return [
        "Source: CliMA/ClimaTimeSteppers.jl src/solvers/imex_tableaus.jl, upstream record id 70702b21 (full id and "
        "file sha256 in INPUTS.json source_files), as recorded in benchmark/imex_s2/out/HARVEST.json. The file itself "
        "is not in our repo; we did not refetch it.",
        "γ is one binding (line 807) used for b_exp[5] and the 4 diagonal entries of a_imp: already one variable "
        "(γ) in T0.",
        "b_imp is not passed; the constructor default b_imp = a_imp[end, :] makes b_I = A_I row 5: already in T0 "
        "(the input's b_I uses the A_I_5_j variables).",
        "b_exp is passed explicitly as 4 decimals and γ; nothing in the call builds it from a_imp or the other way "
        "round. The 4 decimals equal A_I row 5's text (same signs), which T1 ties; the source states no such tie.",
        "c_exp and c_imp are not passed; the defaults are the row sums of each table separately, and the constructor "
        "asserts that c_exp equals the row sums of a_exp. Nothing states c_E = c_I, so T2 is our assumption, not "
        "the source's.",
        "So the source states no tie beyond T0, and there is no T3.",
        "Limit: HARVEST.json records the struct line (805), the definition (806-835) and the constructor (64-71), "
        "not any comment lines above line 805.",
    ]


def render_md(d):
    L = [f"# DBM453 identities: {d['label']}", "",
         "IMEX stage 3, exploratory. It informs how we preregister a later ladder. Nothing here changes a run 1 "
         "verdict or grade.", "",
         f"- input: `{d['input']}` sha256 `{d['input_sha256']}` (keys {', '.join(d['keys'])}, same input)",
         f"- run 1 record: `{d['run1']}` sha256 `{d['run1_sha256']}`",
         f"- main at run time: `{d['main_sha']}`; HEAD `{d['head_sha']}`; tree clean before writing: "
         f"{d['tree_clean']}",
         f"- runtime: {d['_seconds']} s", "",
         "## Method", "",
         "Each condition's residual r_t = b·Φ_t - 1/γ(t) is a polynomial with rational coefficients in the literal "
         "variables (exact, Fractions). The 13 kept and 7 dependent conditions are the float diagnostic's (re-run "
         "here; it matches run 1's record). For a dependent g, (a) asks whether the non-constant part of r_g is a "
         "Q-linear combination of the non-constant parts of the 13 kept residuals. If it is, the gradients satisfy "
         "that relation everywhere. The full residuals satisfy it too exactly when the constants also match "
         "(\"residual identity\"); if they differ, the kept conditions force r_g to a nonzero constant, so the 20 "
         "conditions cannot all hold. (b) tests the rounded integer combination from the float diagnostic as an "
         "identity.", "",
         "Jacobian ranks are exact ranks at seeded random rational points (seeds " +
         ", ".join(str(s) for s in d["seeds"]) + "). They are lower bounds on the generic rank over Q(vars) and "
         "equal to it unless a point happens to lie on a proper subvariety. The rank at the printed decimals, taken "
         "as exact rationals, is also given.", "",
         "## Ranks", "",
         "| tie set | variables | Jacobian rank at 2 random points | exact rank at printed values | exact rank, "
         "printed values moved onto c_E = c_I | linear rank of the 20 residuals (non-constant parts) |",
         "|---|---|---|---|---|---|"]
    for t, v in d["tie_sets"].items():
        L.append(f"| {t} | {v['n_variables']} | {', '.join(str(x) for x in v['jacobian_rank_random_points'].values())}"
                 f" | {v['jacobian_rank_printed_values_exact']} "
                 f"| {v['jacobian_rank_printed_values_moved_to_c_E_eq_c_I_exact']} "
                 f"| {v['linear_rank_of_nonconstant_parts_all_20']} |")
    t0, t1, t2 = (d["tie_sets"][k] for k in ("T0", "T1", "T2"))
    dep = d["float_diagnostic"]["dependent"]
    in1 = [g for g in dep if t1["dependent"][g]["in_span"]]
    L += ["", "## Reading", "",
          f"- **T0 (no ties): no dependence is structural.** The generic Jacobian rank is "
          f"{t0['jacobian_rank_random_points'][str(d['seeds'][0])]} = m, and none of the 7 dependent conditions is in "
          f"the Q-span of the kept 13; none of the 5 integer combinations is an identity. The rank deficiency is a "
          f"property of the point.",
          f"- The exact rank at the printed values is {t0['jacobian_rank_printed_values_exact']}, not the float "
          f"diagnostic's {d['float_diagnostic']['rank']}. The printed point satisfies T1 exactly (identical decimals) "
          f"and c_E = c_I only to within about 1e-17 per row. Moving A_E_i_1 by that much "
          f"({', '.join(d['printed_values']['shift_of_A_E_i_1_to_reach_c_E_eq_c_I'].values())}) onto c_E = c_I "
          f"gives exact rank {t0['jacobian_rank_printed_values_moved_to_c_E_eq_c_I_exact']}: float64 could not see "
          f"the difference.",
          f"- **T1 (A_I row 5 = b_E, so b_I = b_E):** generic rank {t1['jacobian_rank_random_points'][str(d['seeds'][0])]}"
          f". With one weight vector b, the residual of I[x] is literally that of E[x] (same interior), so the 20 "
          f"conditions collapse to 10 distinct polynomials. Identical in T1: {', '.join(in1)}. Not in the span in "
          f"T1: {', '.join(g for g in dep if g not in in1)}; these need c_E = c_I as well. (At the printed point "
          f"moved onto c_E = c_I the T1 rank drops to {t1['jacobian_rank_printed_values_moved_to_c_E_eq_c_I_exact']}"
          f": a point effect, not structural in T1.)",
          f"- **T2 (T1 plus c_E = c_I):** generic rank {t2['jacobian_rank_random_points'][str(d['seeds'][0])]}. All 7 "
          f"dependences hold identically, with matching constants (residual identities), and so do the 5 integer "
          f"combinations from the float diagnostic. The two non-integer float combinations (I[I[E]], I[I[I]]) are "
          f"artefacts of expressing a gradient in the untied 25 variables at one point; as identities, each is a "
          f"single coefficient 1 on another kept condition (T1: I[I[E]] = E[I[E]], I[I[I]] = E[I[I]]).",
          "- The source states neither T1 nor T2 (see below). So the dependence in run 1 comes from ties the printed "
          "numbers satisfy (T1 exactly, T2 to about 1e-17) but the source does not state.",
          "- Coefficients marked \"not unique\" are one solution among several: under the ties the kept 13 "
          "are no longer linearly independent (several of them become the same polynomial)."]
    L += ["", "Tie sets:", ""]
    for t, v in d["tie_sets"].items():
        L.append(f"- **{t}**: {v['ties']}")
    L += ["", "## Dependent conditions", "",
          "| condition | tie set | (a) in Q-span of kept 13 | residual identity | coefficients | (b) integer "
          "combination identical |", "|---|---|---|---|---|---|"]
    for g in d["float_diagnostic"]["dependent"]:
        for t, v in d["tie_sets"].items():
            e = v["dependent"][g]
            if e["in_span"]:
                coef = ", ".join(f"{k}: {c}" for k, c in e["coefficients"].items()) or "(all zero)"
                if not e["coefficients_unique"]:
                    coef += " (not unique)"
                ri = "yes" if e["residual_identity"] else f"no (constant {e['constant_mismatch']})"
            else:
                coef, ri = "n/a", "n/a"
            ic = e.get("integer_combination")
            if ic is None:
                ib = "n/a (non-integer)"
            elif ic["residual_identity"]:
                ib = "yes"
            elif ic["gradient_identity"]:
                ib = f"gradients only (constant {ic['constant_mismatch']})"
            else:
                ib = f"no ({ic['nonconstant_terms_left']} terms left)"
            L.append(f"| {g} | {t} | {'yes' if e['in_span'] else 'no'} | {ri} | {coef} | {ib} |")
    L += ["", "Integer combinations from the float diagnostic (rounded):", ""]
    for g in d["integer_dependences"]:
        on = d["tie_sets"]["T0"]["dependent"][g]["integer_combination"]["combination"]
        L.append(f"- {g} = " + " + ".join(f"({c})·{k}" for k, c in on.items()))
    pv = d["printed_values"]
    L += ["", "## The printed values", "",
          f"- A_I_5_j - b_E_j at the printed decimals: {pv['A_I_5_j_minus_b_E_j']}",
          f"- c_E - c_I by row at the printed decimals (exact): {pv['c_E_minus_c_I_by_row']}", "",
          "## What the source states", ""]
    L += [f"- {x}" for x in d["source_ties"]]
    L += ["", "## Out of scope", "",
          "A dependent condition outside the Q-span may still lie in the ideal of the kept conditions with "
          "polynomial coefficients. We did not test that (no Groebner bases, no syzygies).", ""]
    return "\n".join(L)


def _git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


STRIP = ("_seconds", "main_sha", "head_sha", "tree_clean")


def comparable(d):
    return {k: v for k, v in json.loads(json.dumps(d, ensure_ascii=False)).items() if k not in STRIP}


# Every exact quantity in the output is an int, bool, str (rationals are written as strings) or a container of them.
# The only JSON floats are float64 diagnostics (the lstsq coefficients under float_diagnostic.dependent and the
# float residuals), whose last digits depend on the machine / BLAS build, so only those get a tolerance.
REL_TOL, ABS_TOL = 1e-10, 1e-12


def same_up_to_float_noise(a, b, path="$"):
    """Raise AssertionError at the first difference between two JSON-like values: exact for everything except
    float vs float, which is compared with math.isclose(rel_tol=1e-10, abs_tol=1e-12). Dict key sets, list lengths
    and types (bool is not int, int is not float) must match exactly. Explicit raises, so it also works under -O."""
    def fail(msg):
        raise AssertionError(f"{path}: {msg}")
    if isinstance(a, float) and isinstance(b, float):
        if not math.isclose(a, b, rel_tol=REL_TOL, abs_tol=ABS_TOL):
            fail(f"{a!r} != {b!r}")
        return
    if type(a) is not type(b):
        fail(f"type {type(a).__name__} != {type(b).__name__}")
    if isinstance(a, dict):
        if set(a) != set(b):
            fail(f"keys differ: {sorted(set(a) ^ set(b))}")
        for k in a:
            same_up_to_float_noise(a[k], b[k], f"{path}.{k}")
    elif isinstance(a, list):
        if len(a) != len(b):
            fail(f"length {len(a)} != {len(b)}")
        for i, (x, y) in enumerate(zip(a, b)):
            same_up_to_float_noise(x, y, f"{path}[{i}]")
    elif a != b:
        fail(f"{a!r} != {b!r}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    tree_clean = _git("status", "--porcelain") == ""
    d = run()
    d["source_ties"] = source_ties()
    if a.check:
        try:
            same_up_to_float_noise(comparable(json.loads(OUT_JSON.read_text())), comparable(d))
        except AssertionError as e:
            print(f"DIFFERENT: {e}")
            sys.exit(1)
        print("consistent")
        sys.exit(0)
    d["main_sha"] = _git("rev-parse", "main")
    d["head_sha"] = _git("rev-parse", "HEAD")
    d["tree_clean"] = tree_clean
    OUT_JSON.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
    OUT_MD.write_text(render_md(d))
    print(f"wrote {OUT_JSON.relative_to(ROOT)} and {OUT_MD.relative_to(ROOT)} in {d['_seconds']} s")


if __name__ == "__main__":
    main()
