"""Propose the certificates of the energy bound of the chain (ChainBound.lean), for a bound N of the number of particles.

    uv run python research/lagrangian-to-code/lean/ChainBoundGen.py [--write]

Nothing here is trusted: Lean computes every number again and compares. All arithmetic is with exact rationals, or with
the integer evaluator of StepBoundEval.lean (repeated in StepBoundGen.py), and every rounding is upward.

The bound of one step is u E c(n), c(n) = A + B sqrt(n) + C sqrt(n) sqrt(n + 1).
"""
import argparse
import sys
from fractions import Fraction as F
from math import ceil, sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from StepBoundGen import (MAX_J, ONE, U, Refused, ev, fam_d, fam_k, fam_v, grid, parse, rat, root_up,  # noqa: E402
                          smallest_count, up)

TINY = F(1, 2**200)   # above 2^-1075, the error of a rounded value near zero
SEXTIC = ("(q + y)*(0.5 + (0.25*(q*q + y*y) + 0.125*((q*q)*(q*q) + (q*q)*(y*y) + (y*y)*(y*y))))",
          (F(1, 2), F(1, 4), F(1, 8)))
QUARTIC = ("(q + y)*(0.5 + 0.25*(q*q + y*y))", (F(1, 2), F(1, 4), F(0)))
CELLS = 64                         # cells of the inequality for one bond
MID = "p - (0.5*h)*(lam - w)"      # `midE` of ChainProgram.lean; lam and w stand for the two bond terms


def of(n: int) -> F:
    return F(n, ONE)


def fam_c(a, x, y):
    """D(x, y) = (x + y) * fam_c(x, y)."""
    return a[0] + a[1] * (x * x + y * y) + a[2] * (x**4 + x * x * y * y + y**4)


def cells_of(a, qb: F, t: F, slope: bool = False) -> list[tuple[F, F]]:
    """For each cell of the length |r| of a bond: D (or its slope in s) at the upper end, and V at the lower end."""
    x = [qb * k / CELLS for k in range(CELLS + 1)]
    return [(fam_k(a, x1, x1 + t) if slope else fam_d(a, x1, x1 + t), fam_v(a, x0)) for x0, x1 in zip(x, x[1:])]


def window(a, h: F, hb: F, qb: F, t: F) -> tuple[F, F, F]:
    """The least lam/2 + hb/lam + 2 W over the lam of a grid, with this lam and W. Lean checks the same inequality."""
    cells = cells_of(a, qb, t)
    options = []
    for k in range(8, 65):
        lam = F(k, 16)
        w = grid(max(h / 2 * d - v / lam for d, v in cells), 14)
        options.append((lam / 2 + hb / lam + 2 * w, lam, w))
    return min(options)


def slopes(a, hb: F, qb: F, t: F) -> tuple[F, F, F]:
    """The least K with slope hb + 2 W2 <= 2 K over the slopes of a grid, with this slope and W2: K is the mean of two bonds."""
    cells = cells_of(a, qb, t, slope=True)
    options = []
    for k in range(0, 40 * 16, 2):
        nu = F(k, 16)
        w = grid(max(kk - nu * v for kk, v in cells), 14)
        options.append((grid((nu * hb + 2 * w) / 2, 14), nu, w))
    return min(options)


def propose(program: tuple, energy: F, h: F, n_max: int, count: int | None = None) -> dict:
    """The numbers of a certificate, or `Refused` with the term that does not close."""
    d, a = parse(program[0]), program[1]
    h_max = 2 * energy * (1 + F(1, 1024))
    hb = h_max * (1 + F(1, 2**20))
    below, qb = F(0), F(1024)
    while qb - below > F(1, 2**18):
        middle = (below + qb) / 2
        below, qb = (below, middle) if fam_v(a, middle) > hb else (middle, qb)
    pb = grid(root_up(2 * hb), 20)
    rho = grid(root_up(hb / a[0]), 20)                       # |r|_2 <= rho
    root_n = grid(root_up(F(n_max + 1)), 20)                 # sqrt(N + 1)
    ys = grid(U * grid(root_up(rho * rho / 2), 20))          # error of y: ys sqrt(n + 1) + yc

    def at(r: F) -> dict:
        yc = grid(2 * U * h * r * (1 + F(1, 2**20)) + F(1, 2**150))
        ey = ys * root_n + yc
        s = qb + 2 * h * r                                   # the exact B(q + h m)
        s0 = grid(U * s * (1 + F(1, 2**20)) + 2 * yc * (1 + U))
        s1 = grid(2 * ys * (1 + U))
        es = s1 * root_n + s0                                # error of s
        sb = s + es
        er = U * qb + TINY
        bond = ev(d, {"q": (-up(qb), up(qb), up(er)), "y": (-up(sb), up(sb), 0)})
        mid = ev(parse(MID), {"p": (-up(pb), up(pb), 0), "h": (-up(h), up(h), 0), "lam": bond, "w": bond})
        share = window(a, h, hb, qb, sb - qb)
        return dict(yc=yc, ey=ey, s0=s0, s1=s1, es=es, sb=sb, em=of(mid[2]), need=share[0] + of(mid[2]), lam=share[1],
                    W=share[2], size_d=of(max(-bond[0], bond[1])), ed=of(bond[2]))

    unit = F(1, 2**10)
    r = ceil(pb / unit) * unit
    while True:
        w = at(r)
        if w["need"] <= r:
            break
        r = ceil(w["need"] / unit) * unit
        if r > 100:
            raise Refused("no window: the bound of |m| grows without limit")
    k, slope, w2 = slopes(a, hb, qb, w["sb"] - qb)
    contraction = grid(2 * h * h * k, 12)
    if contraction >= 1:
        raise Refused(f"no contraction: L = {float(contraction):.3f}")
    first = h * fam_d(a, qb, w["sb"])
    factor = (1 + contraction) / (1 - contraction)
    local0, local1 = w["em"] + h * k * w["s0"], h * k * w["s1"]      # local residual: local0 + local1 sqrt(n + 1)
    j = count or smallest_count(contraction, first, factor * local0 / 16)
    if count is None and j > MAX_J:
        raise Refused(f"too many iterations: L = {float(contraction):.3f}, so {j} are needed, and the cap is {MAX_J}")
    solver = contraction**j * first
    res0, res1 = grid(solver + factor * local0), grid(factor * local1)
    mu = grid(root_n * (res0 + res1 * root_n))               # |residual|_2, for every n <= N
    if h_max + 2 * (pb + mu) * mu > hb:
        raise Refused("the residual at N particles is too large for the windows")
    dmax = grid(2 * root_n * w["ey"])                        # |B (q' - q - h m)|_2
    kap = grid(fam_c(a, qb, qb + 2 * w["ey"]))
    dp = grid(U * pb + root_n * TINY)
    parts = {
        "p'": (pb * dp + dp * dp / 2, F(0), F(0)),
        "q'": (F(0), kap * (2 * rho + dmax) * 2 * w["yc"], kap * (2 * rho + dmax) * 2 * ys),
        "solver": (F(0), 2 * (pb + mu) * solver, F(0)),
        "iterate, no y": (F(0), 2 * (pb + mu) * factor * w["em"], F(0)),
        "iterate, y and s": (F(0), 2 * (pb + mu) * factor * h * k * w["s0"], 2 * (pb + mu) * factor * h * k * w["s1"]),
    }
    total = (pb * dp + dp * dp / 2, 2 * (pb + mu) * res0 + kap * (2 * rho + dmax) * 2 * w["yc"],
             2 * (pb + mu) * res1 + kap * (2 * rho + dmax) * 2 * ys)
    ca, cb, cc = (F(ceil(x / (U * energy) * 16), 16) for x in total)
    return {"N": n_max, "cells": CELLS, "h": h, "E": energy, "Hb": hb, "Qb": qb, "Pb": pb, "rho": rho, "rootN": root_n,
            "R": r, "ys": ys, "yc": w["yc"], "s0": w["s0"], "s1": w["s1"], "Sb": w["sb"], "lam": w["lam"], "W": w["W"],
            "slope": slope, "W2": w2, "K": k, "L": contraction, "res0": res0, "res1": res1, "mu": mu, "dmax": dmax, "kap": kap,
            "dp": dp, "A": ca, "B": cb, "C": cc, "J": j,
            "_parts": parts, "_em": w["em"], "_first": first, "_ey": w["ey"], "_D": w["size_d"], "_ed": w["ed"]}


def bound(cert: dict, n: int) -> float:
    """c(n), as a float."""
    return float(cert["A"]) + float(cert["B"]) * sqrt(n) + float(cert["C"]) * sqrt(n * (n + 1))


def describe(cert: dict) -> str:
    n, e = cert["N"], cert["E"]
    out = [f"N = {n}, E = {e}, h = {cert['h']}: J = {cert['J']}, L = {float(cert['L']):.4f}, K = {float(cert['K']):.3f}",
           f"  |r_b| <= {float(cert['Qb']):.4f}  |s_b| <= {float(cert['Sb']):.4f}  |p_i| <= {float(cert['Pb']):.4f}  "
           f"|m_i| <= {float(cert['R']):.4f}  |r|_2 <= {float(cert['rho']):.4f}  |D| <= {float(cert['_D']):.3f}  "
           f"lam = {float(cert['lam'])}  W = {float(cert['W']):.4f}  "
           f"slope = {float(cert['slope'])}  W2 = {float(cert['W2']):.4f}  h Dmax = {float(cert['_first']):.4f}",
           f"  errors in u, at N: y {float(cert['_ey'] / U):.3f}  s {float((cert['s0'] + cert['s1'] * cert['rootN']) / U):.3f}  "
           f"D {float(cert['_ed'] / U):.3f}  iterate without y {float(cert['_em'] / U):.3f}  "
           f"residual {float((cert['res0'] + cert['res1'] * cert['rootN']) / U):.3f}",
           f"  c(n) = {float(cert['A'])} + {float(cert['B'])} sqrt(n) + {float(cert['C'])} sqrt(n (n+1)),  "
           f"c({n}) = {bound(cert, n):.1f},  c({n}) E = {bound(cert, n) * float(e):.1f}",
           "  parts of c(N) E: " + "  ".join(
               f"{name} {sum(float(x / U) * f for x, f in zip(part, (1, sqrt(n), sqrt(n * (n + 1))))):.2f}"
               for name, part in cert["_parts"].items())]
    return "\n".join(out)


# --- the Lean file ---

ROWS = (("N", "cells", "h", "E", "Hb"), ("Qb", "Pb", "rho", "rootN"), ("R", "Sb", "lam", "W"), ("slope", "W2", "K", "L"),
        ("ys", "yc", "s0", "s1"), ("res0", "res1", "mu"), ("dmax", "kap", "dp"), ("A", "B", "C"))
# File: (E, N: name). Sextic, h = 1/8.
INSTANCES = {"ChainBoundS": (F(1, 2), {32: "chainS32", 1024: "chainS1024"}),
             "ChainBoundS1": (F(1), {32: "chainS32E1", 1024: "chainS1024E1"})}
# What the statements say of E: the bound of H before a step, the bound at the start, the drift allowed in k steps.
WORDS = {F(1, 2): ("1 + 1 / 2 ^ 10", "1", "1 / 2 ^ 11", "1 / 2"), F(1): ("2 * (1 + 1 / 2 ^ 10)", "2", "1 / 2 ^ 10", "1")}

TOP = """/-
The chain with V = r^2/2 + r^4/4 + r^6/8, h = 1/8, H <= 1 (E = 1/2): the certificates for N = 32 and N = 1024, the bounds
that follow, and certificates that the checker refuses.
Written by ChainBoundGen.py; do not edit. The numbers are proposals: `decide +kernel` checks them.
This file has no `import` lines: check_chain_bound.py puts them in front of it.
-/
namespace PhysVerify.LagrangianToCode.StepBound

open PhysVerify PhysVerify.Expr PhysVerify.MidpointRounding Matrix

def springsS : Springs where
  D := sexticD
  a₁ := 1 / 2
  a₂ := 1 / 4
  a₃ := 1 / 8
  reads := sexticD_reads
  hD := by intro r s; simp only [sexticD, sqE, Expr.eval, famD, springEnv]; push_cast; ring

/-- The length of bond b of n particles between two walls: q_b - q_(b-1), where the walls are at 0. -/
noncomputable def bondLength (n : ℕ) (q : ℕ → ℝ) (b : ℕ) : ℝ :=
  (if b < n then q b else 0) - (if 0 < b then q (b - 1) else 0)

/-- The energy, written out: q_i is variable i, p_i is variable n + i. -/
noncomputable def sexticChainH (n : ℕ) (env : ℕ → ℝ) : ℝ :=
  ∑ i ∈ Finset.range n, env (n + i) ^ 2 / 2 + ∑ b ∈ Finset.range (n + 1),
    (bondLength n env b ^ 2 / 2 + bondLength n env b ^ 4 / 4 + bondLength n env b ^ 6 / 8)

theorem springsS_H (n : ℕ) (env : ℕ → ℝ) : springsS.H n env = sexticChainH n env := by
  unfold Springs.H chainH sexticChainH
  rw [← Fin.sum_univ_eq_sum_range (fun i => env (n + i) ^ 2 / 2), ← Fin.sum_univ_eq_sum_range
    (fun b => bondLength n env b ^ 2 / 2 + bondLength n env b ^ 4 / 4 + bondLength n env b ^ 6 / 8)]
  refine congrArg₂ _ rfl (Finset.sum_congr rfl fun b _ => ?_)
  rw [chainB_mulVec]
  change famV _ _ _ (bondLength n env b) = _
  simp only [famV, springsS]; push_cast; ring

"""

TOP1 = """/-
The chain of ChainBoundS.lean at twice the energy, H <= 2 (E = 1): the certificates for N = 32 and N = 1024, the bounds that
follow, and certificates that the checker refuses.
Written by ChainBoundGen.py; do not edit. The numbers are proposals: `decide +kernel` checks them.
This file has no `import` lines: check_chain_bound.py puts them in front of it.
-/
namespace PhysVerify.LagrangianToCode.StepBound

open PhysVerify PhysVerify.Expr PhysVerify.MidpointRounding Matrix

"""

CASE = """/-! #### At most {n} particles, J = {j} -/

def {name} : ChainNums ℚ :=
  {{ {fields} }}

theorem {name}_check : {name}.check springsS {j} = true := by decide +kernel

/-- One rounded step. -/
theorem {name}_step {{n : ℕ}} (hn : 1 ≤ n) (hN : n ≤ {n}) {{env env' : ℕ → ℝ}} {{t : List Check}}
    (run : RExec (chainProg n sexticD {j}) env env' t) (hh : env (2 * n) = 1 / 8)
    (hH : sexticChainH n env ≤ {cap}) :
    AllOk t ∧ |sexticChainH n env' - sexticChainH n env| ≤ ({a} + {b} * √n + {c} * (√n * √(n + 1))) * u := by
  have k := chain_step springsS {name}_check hn hN run (by rw [hh]; norm_num [{name}])
    (by rw [springsS_H]; norm_num [{name}]; linarith)
  rw [springsS_H, springsS_H] at k
  exact ⟨k.1, k.2.1.trans (le_of_eq (by norm_num [ChainNums.cn, {name}]{ring}))⟩

/-- k rounded steps: from every start with H <= {start} there is a run, and this holds for every run. -/
theorem {name}_steps {{n : ℕ}} (hn : 1 ≤ n) (hN : n ≤ {n}) {{k : ℕ}}
    (hk : k * (({a} + {b} * √n + {c} * (√n * √(n + 1))) * u) ≤ {slack}) (env : ℕ → ℝ) (hh : env (2 * n) = 1 / 8)
    (hH : sexticChainH n env ≤ {start}) :
    (∃ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check), z 0 = env ∧
      ∀ j, RExec (chainProg n sexticD {j}) (z j) (z (j + 1)) (tr j)) ∧
    ∀ (z : ℕ → ℕ → ℝ) (tr : ℕ → List Check), z 0 = env →
      (∀ j < k, RExec (chainProg n sexticD {j}) (z j) (z (j + 1)) (tr j)) →
      (∀ j ≤ k, |sexticChainH n (z j) - sexticChainH n env|
        ≤ j * (({a} + {b} * √n + {c} * (√n * √(n + 1))) * u)) ∧ ∀ j < k, AllOk (tr j) := by
  refine ⟨chain_run_exists sexticD_roundable n {j} env, ?_⟩
  rintro z tr rfl run
  have e : {name}.cn n * u * ({name}.E : ℝ) = ({a} + {b} * √n + {c} * (√n * √(n + 1))) * u := by
    norm_num [ChainNums.cn, {name}]{ring}
  have e2 : ({name}.E : ℝ) = {energy} := by norm_num [{name}]
  have h := chain_steps springsS {name}_check hn hN (z := z) (tr := tr) (k := k)
    (by rw [← e, e2] at hk; linarith) run (by rw [hh]; norm_num [{name}]) (by rw [springsS_H, e2]; linarith)
  rw [e] at h
  exact ⟨fun j hj => by have := h.1 j hj; rwa [springsS_H, springsS_H] at this, h.2⟩

"""

LAST = """/-! #### Refused -/

/-- The same numbers with a third of the iterations. -/
theorem {name}_third : {name}.check springsS {third} = false := by decide +kernel

/-- The same numbers with h = 1/2. -/
theorem {name}_half : ({{ {name} with h := 1 / 2 }} : ChainNums ℚ).check springsS {j} = false := by decide +kernel

"""

GENERAL = """/-- The arithmetic of `half_refused`: with h = 1/2 and H >= 1 in the windows, 2 h^2 K < 1 is impossible. -/
lemma half_window {Q P R S K L W e nu Z : ℝ} {cells : ℕ} (Q0 : 0 ≤ Q) (P0 : 0 ≤ P) (e0 : 0 ≤ e) (w1 : 1 ≤ W)
    (w2 : W < famV (1 / 2) (1 / 4) (1 / 8) Q) (w3 : 2 * W ≤ P ^ 2) (w4 : P ≤ R) (s : Q + 2 * (1 / 2 * R) + e ≤ S)
    (n0 : 0 ≤ nu) (hc : 1 ≤ cells)
    (cell : ∀ k < cells, famK (1 / 2) (1 / 4) (1 / 8) (node Q cells ((k : ℝ) + 1)) (node Q cells ((k : ℝ) + 1) + (S - Q))
      (node Q cells ((k : ℝ) + 1) + (S - Q)) ≤ nu * famV (1 / 2) (1 / 4) (1 / 8) (node Q cells (k : ℝ)) + Z)
    (fit : nu * W + 2 * Z ≤ 2 * K) (l : 2 * (1 / 2) ^ 2 * K ≤ L) : 1 ≤ L := by
  unfold famV at w2
  have P1 : 1 ≤ P := by nlinarith
  have Q1 : 1 ≤ Q := by
    by_contra q
    have q1 : Q * Q ≤ 1 := by nlinarith
    have q0 : 0 ≤ Q * Q := by positivity
    have q2 : Q * Q * (Q * Q) ≤ 1 := by nlinarith
    have q3 : Q * Q * (Q * Q) * (Q * Q) ≤ 1 := by nlinarith [mul_nonneg q0 q0]
    linarith
  have T1 : 1 ≤ S - Q := by linarith
  have at0 := slope_shared (r := 0) (s := 0) (s' := 0) (by norm_num) (by norm_num) (by norm_num) n0 hc cell
    (by simpa using Q0) (by simp; linarith) (by simp; linarith)
  have at1 := slope_shared (r := 1) (s := 2) (s' := 2) (by norm_num) (by norm_num) (by norm_num) n0 hc cell
    (by simpa using Q1) (by norm_num; linarith) (by norm_num; linarith)
  have Z0 : 0 ≤ Z := by
    refine (abs_nonneg _).trans (at0.trans (le_of_eq ?_))
    norm_num [famV]
  have big : 4 ≤ |famK (1 / 2 : ℝ) (1 / 4) (1 / 8) 1 2 2| := by norm_num [famK, abs_of_nonneg]
  have v1 : famV (1 / 2 : ℝ) (1 / 4) (1 / 8) 1 ≤ W := by norm_num [famV]; linarith
  have := mul_le_mul_of_nonneg_left v1 n0
  linarith

/-- With h = 1/2 and E at least 1/2 no numbers and no J help: the windows make 2 h^2 K at least 1. -/
theorem half_refused (c : ChainNums ℚ) (J : ℕ) (hh : c.h = 1 / 2) (hE : 1 / 2 ≤ c.E) : c.check springsS J = false := by
  by_contra hc
  obtain ⟨d, b, -, -, C⟩ := check_unfold (Bool.eq_true_of_not_eq_false hc)
  obtain ⟨⟨-, ⟨-, -, Q0, P0, -, N0⟩, ⟨-, -, s0, s1⟩, ⟨-, -, L1⟩, r0, r1⟩, ⟨w1, w2, w3, -, -, w4⟩, ⟨-, -, -, -, sb, -⟩,
    ⟨-, -, -, ⟨n0, hc1, cell, fit⟩, l, -, -, mu⟩, -⟩ := C
  have h2 : c.real.h = 1 / 2 := by change (c.h : ℝ) = _; rw [hh]; norm_num
  have E2 : 1 / 2 ≤ c.real.E := by
    have : ((1 / 2 : ℚ) : ℝ) ≤ c.E := by exact_mod_cast hE
    change _ ≤ (c.E : ℝ); norm_num at this ⊢; exact this
  have e1 : (springsS.a₁ : ℝ) = 1 / 2 := by norm_num [springsS]
  have e2 : (springsS.a₂ : ℝ) = 1 / 4 := by norm_num [springsS]
  have e3 : (springsS.a₃ : ℝ) = 1 / 8 := by norm_num [springsS]
  rw [e1, e2, e3] at w2 cell
  rw [h2] at sb l
  have m0 := (mul_nonneg N0 (add_nonneg r0 (mul_nonneg r1 N0))).trans mu
  have m1 := mul_nonneg (add_nonneg P0 m0) m0
  exact absurd (half_window Q0 P0 (add_nonneg s0 (mul_nonneg s1 N0)) (by linarith) w2 w3 w4 sb n0 hc1 cell fit l) (not_le.2 L1)
"""
END = "end PhysVerify.LagrangianToCode.StepBound\n"


def lean_file(module: str) -> str:
    energy, instances = INSTANCES[module]
    cap, start, slack, value = WORDS[energy]
    half = module == "ChainBoundS"
    text = TOP if half else TOP1
    for n, name in instances.items():
        cert = propose(SEXTIC, energy, F(1, 8), n)
        fields = ",\n    ".join(", ".join(f"{k} := {cert[k] if k in ('N', 'cells') else rat(cert[k])}" for k in row)
                                for row in ROWS)
        a, b, c = (rat(cert[k] * cert["E"]) for k in "ABC")
        text += CASE.format(name=name, n=n, j=cert["J"], fields=fields, a=a, b=b, c=c, cap=cap, start=start, slack=slack,
                            energy=value, ring="" if energy == 1 else "; ring")
        if n == 32:
            last = LAST.format(name=name, third=cert["J"] // 3, j=cert["J"])
    return text + last + (GENERAL + "\n" if half else "") + END


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--write", action="store_true", help="write ChainBoundS.lean and ChainBoundS1.lean")
    if ap.parse_args().write:
        for module in INSTANCES:
            (HERE / f"{module}.lean").write_text(lean_file(module))
    for energy in (F(1), F(3, 4), F(1, 2)):
        for n in (1, 32, 1024):
            try:
                print(describe(propose(SEXTIC, energy, F(1, 8), n)))
            except Refused as why:
                print(f"N = {n}, E = {energy}, h = 1/8: refused, {why}")


if __name__ == "__main__":
    main()
