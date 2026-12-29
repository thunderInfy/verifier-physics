"""Write a Lean file that states and proves one failure found by audit.py.

    uv run --with pycparser python research/code-audit/lean_witness.py FILE.c MAPPING.json RESULT.json b|c OUT.lean

The definitions `flux`, `mu`, `s1`, `s2`, `Admissible` are printed from the formulas extracted from the C file. `jac` is
defined with `deriv`, so the Jacobian in the statement is the real one, not a matrix written by us. The theorem is

    not_b : ¬ ∀ p u, Admissible p u → (jac p u).charpoly = ∏ i, (X - C (mu p u i))
    not_c : ¬ ∀ p u, Admissible p u → ∀ x v, v ≠ 0 → jac p u *ᵥ v = x • v → 0 ≤ Q p u x

What Lean does not check: that these definitions are what the C file computes (that is the extraction test).
"""
from __future__ import annotations

import json
import os
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

F = Fraction


def num(x) -> str:
    x = F(x)
    s = str(abs(x.numerator)) if x.denominator == 1 else f"{abs(x.numerator)}/{x.denominator}"
    return f"(-({s}))" if x < 0 else f"({s})" if "/" in s else s


def show(T, root, names) -> str:
    memo = {}
    for i in T.reach([root]):
        op, *a = T.nodes[i]
        if op in ("num", "decimal"):
            memo[i] = num(a[0])
        elif op == "var":
            memo[i] = names[a[0]]
        else:
            b = [memo[j] for j in a]
            memo[i] = {"+": "({} + {})", "-": "({} - {})", "*": "({} * {})", "/": "({} / {})", "neg": "(-{})",
                       "sqrt": "(Real.sqrt {})", "fabs": "|{}|", "fmin": "(min {} {})",
                       "fmax": "(max {} {})"}[op].format(*b)
    return memo[root]


def laurent(T, root, env) -> dict:
    """The value as {power of t: coefficient}; env gives numbers, and None for the variable t."""
    memo = {}
    for i in T.reach([root]):
        op, *a = T.nodes[i]
        if op in ("num", "decimal"):
            r = {0: a[0]}
        elif op == "var":
            r = {1: F(1)} if env[a[0]] is None else {0: env[a[0]]}
        else:
            x = memo[a[0]]
            y = memo[a[1]] if len(a) > 1 else None
            if op in "+-":
                r = dict(x)
                for k, v in y.items():
                    r[k] = r.get(k, 0) + (v if op == "+" else -v)
            elif op == "neg":
                r = {k: -v for k, v in x.items()}
            elif op == "*":
                r = {}
                for k, v in x.items():
                    for m, w in y.items():
                        r[k + m] = r.get(k + m, 0) + v * w
            elif op == "/" and len(y) == 1:
                (m, w), = y.items()
                r = {k - m: v / w for k, v in x.items()}
            else:
                raise SystemExit(f"the flux is not a Laurent polynomial in one variable ({op})")
        memo[i] = {k: v for k, v in r.items() if v}
    return memo[root]


HEAD = """import Mathlib.LinearAlgebra.Matrix.Charpoly.Basic
import Mathlib.LinearAlgebra.Matrix.ToLinearEquiv
import Mathlib.Analysis.Calculus.Deriv.Inv
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.SpecialFunctions.Sqrt
import Mathlib.Tactic

/-! Written by research/code-audit/lean_witness.py. Source file sha256: {sha}
State: {state}. Parameters: {params}. -/

set_option maxHeartbeats 4000000
set_option linter.all false

open Matrix Polynomial

namespace Audit

noncomputable section
"""

HELP = """
theorem deriv_poly {f : ℝ → ℝ} {t0 : ℝ} (a b c g : ℝ) (h : ∀ t, f t = a + b * t + c * t ^ 2 + g * t ^ 3) :
    deriv f t0 = b + 2 * c * t0 + 3 * g * t0 ^ 2 := by
  rw [show f = fun t => a + b * t + c * t ^ 2 + g * t ^ 3 from funext h]
  have := ((((hasDerivAt_id t0).const_mul b).const_add a).add (((hasDerivAt_id t0).pow 2).const_mul c)).add
    (((hasDerivAt_id t0).pow 3).const_mul g)
  refine (this.congr_deriv ?_).deriv
  simp; ring

theorem deriv_laurent {f : ℝ → ℝ} {t0 : ℝ} (ht : t0 ≠ 0) (a b c d e : ℝ)
    (h : ∀ t, t ≠ 0 → f t = a + b * t + c * t ^ 2 + d * t⁻¹ + e * (t⁻¹) ^ 2) :
    deriv f t0 = b + 2 * c * t0 - d / t0 ^ 2 - 2 * e / t0 ^ 3 := by
  have h' : f =ᶠ[nhds t0] fun t => a + b * t + c * t ^ 2 + d * t⁻¹ + e * (t⁻¹) ^ 2 :=
    (eventually_ne_nhds ht).mono h
  rw [h'.deriv_eq]
  have := ((((hasDerivAt_id t0).const_mul b).const_add a).add (((hasDerivAt_id t0).pow 2).const_mul c)).add
    ((hasDerivAt_inv ht).const_mul d) |>.add (((hasDerivAt_inv ht).pow 2).const_mul e)
  refine (this.congr_deriv ?_).deriv
  simp
  field_simp
  ring
"""


def vec(xs):
    return "![" + ", ".join(num(x) for x in xs) + "]"


def write(model, hit: dict, prop: str, sha: str) -> str:
    import recheck
    T, n, m = model.T, model.n, len(model.params)
    st = {k: F(v) for k, v in hit["state"].items()}
    names = {q: f"p {i}" for i, q in enumerate(model.params)}
    for i, q in enumerate(model.state):
        names.update({q: f"u {i}", q + "@L": f"uL {i}", q + "@R": f"uR {i}"})
    names = {k: f"({v})" for k, v in names.items()}
    out = [HEAD.format(sha=sha, state=", ".join(model.state), params=", ".join(model.params))]

    def vector(name, nodes, args):
        rows = ",\n    ".join(show(T, i, names) for i in nodes)
        return f"def {name} {args} : Fin {n} → ℝ := ![\n    {rows}]\n"

    U1 = f"(p : Fin {m} → ℝ) (u : Fin {n} → ℝ)"
    U2 = f"(p : Fin {m} → ℝ) (uL uR : Fin {n} → ℝ)"
    out.append(vector("flux", model.flux, U1))
    out.append(f"/-- The Jacobian of the extracted flux. -/\ndef jac {U1} : Matrix (Fin {n}) (Fin {n}) ℝ :=\n"
               "  Matrix.of fun i j => deriv (fun t => flux p (Function.update u j t) i) (u j)\n")
    cond = [f"{'0 < ' if s == 'pos' else '0 ≤ '}{show(T, model.fwd[k], names)}" for k, s in model.signs.items()]
    cond += [f"0 ≤ {show(T, e, names)}" for e in model.extra]
    out.append(f"def Admissible {U1} : Prop :=\n  " + " ∧\n  ".join(cond) + "\n")
    if prop == "b":
        out.append("/-- The stated wave speeds. -/\n" + vector("mu", model.mu, U1))
    else:
        for name, i in zip(("s1", "s2"), model.s):
            out.append(f"def {name} {U2} : ℝ :=\n  {show(T, i, names)}\n")
        out.append(f"/-- Numerical viscosity of the two-wave scheme for a wave of speed x on the constant state u. -/\n"
                   f"def Q {U1} (x : ℝ) : ℝ :=\n  ((min 0 (s1 p u u) + max 0 (s2 p u u)) * x - 2 * min 0 (s1 p u u) * "
                   "max 0 (s2 p u u)) /\n    (max 0 (s2 p u u) - min 0 (s1 p u u))\n")
    out.append(HELP)
    out.append(f"def P : Fin {m} → ℝ := {vec(st[q] for q in model.params)}\n"
               f"def U : Fin {n} → ℝ := {vec(st[q] for q in model.state)}\n")
    entries = [("P", i, st[q]) for i, q in enumerate(model.params)] + [("U", i, st[q]) for i, q in enumerate(model.state)]
    out.append("\n".join(f"theorem {v}_{i} : {v} {i} = {num(x)} := rfl" for v, i, x in entries) + "\n")
    at = ", ".join(f"{v}_{i}" for v, i, _ in entries)  # simp does not evaluate ![..] at a numeral in every position
    J = [[None] * n for _ in range(n)]
    for j, q in enumerate(model.state):
        lines = []
        for i, f in enumerate(model.flux):
            g, t0 = laurent(T, f, {**st, q: None}), st[q]
            if not set(g) <= {-2, -1, 0, 1, 2, 3}:
                raise SystemExit(f"power outside -2..3 in the flux: {sorted(g)}")
            c = [num(g.get(k, 0)) for k in (0, 1, 2, 3, -1, -2)]
            J[i][j] = sum(k * v * t0 ** (k - 1) for k, v in g.items() if k)
            unfold = f"simp [flux, {at}, Function.update_apply]"
            if g.keys() & {-1, -2} or any(T.nodes[k][0] == "/" and q in T.variables([T.nodes[k][2]])
                                          for k in T.reach([f])):
                if 3 in g:
                    raise SystemExit("a cube and a quotient in one variable")
                call = (f"deriv_laurent (by norm_num [{at}]) {' '.join(c[:3] + c[4:])} (fun t ht => by "
                        f"{unfold} <;> field_simp <;> ring)")
            else:
                call = f"deriv_poly {' '.join(c[:4])} (fun t => by {unfold} <;> ring)"
            lines.append(f"  · exact ({call}).trans\n      (by norm_num [{at}])")
        out.append(f"theorem col{j} (i : Fin {n}) : jac P U i {j} = "
                   f"({vec(J[i][j] for i in range(n))} : Fin {n} → ℝ) i := by\n  fin_cases i\n" + "\n".join(lines) + "\n")
    rows = ",\n    ".join(vec(r) for r in J)
    out.append(f"def J : Matrix (Fin {n}) (Fin {n}) ℝ := ![\n    {rows}]\n")
    out.append("theorem jac_eq : jac P U = J := by\n  ext i j\n  fin_cases j\n" + "\n".join(
        f"  · exact (col{j} i).trans (by fin_cases i <;> rfl)" for j in range(n)) + "\n")
    out.append("theorem admissible : Admissible P U := by\n  unfold Admissible\n"
               "  refine ⟨" + ", ".join(["?_"] * len(cond)) + "⟩ <;> norm_num [" + at + "]\n")
    x = F(hit["x"])
    M = recheck.shifted(J, x)
    if prop == "b":
        mu = [F(v) for v in hit["stated"]]
        out.append(f"theorem mu_eq : mu P U = {vec(mu)} := by\n  ext i\n  fin_cases i <;> "
                   f"norm_num [mu, {at}, min_def, max_def]\n")
        out.append("theorem not_b : ¬ ∀ p u, Admissible p u → (jac p u).charpoly = ∏ i, (X - C (mu p u i)) := by\n"
                   f"  intro H\n  have h := congrArg (Polynomial.eval {num(x)}) (H P U admissible)\n"
                   "  rw [Matrix.eval_charpoly, jac_eq, mu_eq, Polynomial.eval_prod] at h\n"
                   "  simp only [Polynomial.eval_sub, Polynomial.eval_X, Polynomial.eval_C] at h")
        if F(hit["product"]) == 0:
            inv = []  # row i of the inverse, by elimination of (M^T | e_i)
            for i in range(n):
                inv.append(solve([list(c) for c in zip(*M)], [F(int(i == k)) for k in range(n)]))
            rows = ",\n    ".join(vec(r) for r in inv)
            k = mu.index(x)
            out[-1] += (f"\n  rw [Finset.prod_eq_zero (Finset.mem_univ ({k} : Fin {n})) (by norm_num)] at h\n"
                        "  exact Matrix.det_ne_zero_of_left_inverse inverse h\n")
            rational = f"Matrix (Fin {n}) (Fin {n}) ℚ"
            shifted = ",\n    ".join(vec(r) for r in M)
            # The product is checked over ℚ by evaluation in the kernel, then carried to ℝ. Doing the n² entries of the
            # product over ℝ with norm_num took minutes for n = 12.
            out.insert(-1, f"def B : {rational} := ![\n    {rows}]\n\ndef M : {rational} := ![\n    {shifted}]\n")
            out.insert(-1, "theorem inverse_rat : B * M = 1 := by decide +kernel\n")
            out.insert(-1, f"theorem shifted : Matrix.scalar (Fin {n}) {num(x)} - J = M.map (Rat.castHom ℝ) := by\n"
                       "  ext i j\n  fin_cases i <;> fin_cases j <;> norm_num [J, M, Matrix.diagonal_apply]\n")
            out.insert(-1, f"theorem inverse : B.map (Rat.castHom ℝ) * (Matrix.scalar (Fin {n}) {num(x)} - J) = 1 := by\n"
                       "  rw [shifted, ← Matrix.map_mul, inverse_rat]\n  simp\n")
        else:
            _, v = recheck.eliminate(M)
            out[-1] += ("\n  have h0 : (Matrix.scalar _ " + num(x) + " - J).det = 0 :=\n"
                        "    Matrix.exists_mulVec_eq_zero_iff.mp ⟨V, V_ne, kernel⟩\n  rw [h0] at h\n"
                        "  refine (Finset.prod_ne_zero_iff.mpr ?_) h.symm\n  intro i _\n  fin_cases i <;> norm_num\n")
            out.insert(-1, vector_v(n, v))
            out.insert(-1, f"theorem kernel : (Matrix.scalar (Fin {n}) {num(x)} - J) *ᵥ V = 0 := by\n  ext i\n"
                       "  fin_cases i <;>\n    norm_num [V, J, Matrix.mulVec, dotProduct, Fin.sum_univ_succ, "
                       "Matrix.diagonal_apply]\n")
    else:
        _, v = recheck.eliminate(M)
        out.append(vector_v(n, v))
        out.append(f"theorem wave : jac P U *ᵥ V = ({num(x)} : ℝ) • V := by\n  rw [jac_eq]\n  ext i\n  fin_cases i <;>\n"
                   "    norm_num [V, J, Matrix.mulVec, dotProduct, Fin.sum_univ_succ]\n")
        for name, val in zip(("s1", "s2"), hit["outer speeds"]):
            out.append(f"theorem {name}_eq : {name} P U U = {num(val)} := by\n"
                       f"  norm_num [{name}, {at}, min_def, max_def, abs_of_nonneg]\n")
        out.append(f"theorem Q_eq : Q P U {num(x)} = {num(hit['Q'])} := by\n  unfold Q\n  rw [s1_eq, s2_eq]\n"
                   "  norm_num [min_def, max_def]\n")
        out.append("theorem not_c : ¬ ∀ p u, Admissible p u → ∀ (x : ℝ) (v : Fin " + str(n) + " → ℝ), v ≠ 0 →\n"
                   "    jac p u *ᵥ v = x • v → 0 ≤ Q p u x := by\n  intro H\n"
                   "  have h := H P U admissible _ V V_ne wave\n  rw [Q_eq] at h\n  norm_num at h\n")
    out.append(f"end\n\nend Audit\n\n#print axioms Audit.not_{prop}\n")
    return "\n".join(out)


def vector_v(n, v) -> str:
    k = next(i for i, w in enumerate(v) if w)
    return (f"def V : Fin {n} → ℝ := {vec(v)}\n\ntheorem V_ne : V ≠ 0 := by\n  intro h\n"
            f"  have e : V {k} = {num(v[k])} := rfl\n  rw [h] at e\n  norm_num at e\n")


def solve(A, y) -> list:
    n = len(A)
    M = [row + [b] for row, b in zip(A, y)]
    for c in range(n):
        k = next(i for i in range(c, n) if M[i][c])
        M[c], M[k] = M[k], M[c]
        M[c] = [a / M[c][c] for a in M[c]]
        for i in range(n):
            if i != c and M[i][c]:
                M[i] = [a - M[i][c] * b for a, b in zip(M[i], M[c])]
    return [row[-1] for row in M]


def main():
    import audit
    import evaluate
    path, mapping, result, prop, target = sys.argv[1:]
    with open(mapping) as f:
        model = audit.Model(path, json.load(f))
    with open(result) as f:
        r = json.load(f)
    hit = r["properties"][prop].get("witness")
    if r["properties"][prop]["verdict"] != "REFUTED" or "x" not in hit or hit["x"] is None:
        sys.exit("no witness of the kind this writer knows")
    if prop == "b" and (F(hit["product"]) == 0) == (F(hit["det(xI-A)"]) == 0):
        sys.exit("only a multiplicity is wrong: not written")
    if prop == "c":
        st = {k: F(v) for k, v in hit["state"].items()}
        hit["outer speeds"] = evaluate.exact(model.T, model.s, {
            **st, **{q + t: st[q] for q in model.state for t in ("@L", "@R")}})
    text = write(model, hit, prop, r["sha256"])
    with open(target, "w") as f:
        f.write(text)


if __name__ == "__main__":
    main()
