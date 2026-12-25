/-
The energy of one step of the chain, from the residual of the last iterate and the rounding of q' and p'. Real numbers
and vectors; no program here.

This file has no `import` lines: check_chain_bound.py puts them in front of it.
-/
namespace PhysVerify.LagrangianToCode.StepBound

open Matrix

section norms

variable {ι : Type*} [Fintype ι]

lemma nn_add_le (x y : ι → ℝ) : nn (x + y) ≤ nn x + nn y := by
  refine nn_le (add_nonneg (nn_nonneg _) (nn_nonneg _)) ?_
  have e : ∑ i, (x + y) i ^ 2 = nn x ^ 2 + 2 * ∑ i, x i * y i + nn y ^ 2 := by
    simp only [nn_sq, Finset.mul_sum, ← Finset.sum_add_distrib]
    exact Finset.sum_congr rfl fun i _ => by simp only [Pi.add_apply]; ring
  have := (abs_le.1 (inner_le_nn x y)).2
  rw [e]; linarith

/-- The 2-norm of a rounding error: relative to the vector, plus a small number for each entry. -/
lemma nn_round {x e : ι → ℝ} {v τ : ℝ} (hv : 0 ≤ v) (hτ : 0 ≤ τ) (h : ∀ i, |e i| ≤ v * |x i| + τ) :
    nn e ≤ v * nn x + √(Fintype.card ι) * τ := by
  have h1 : nn e ≤ nn ((fun i => v * |x i|) + fun _ => τ) :=
    nn_le (nn_nonneg _) (by
      rw [nn_sq]
      refine Finset.sum_le_sum fun i _ => ?_
      have k := abs_le.1 (h i)
      exact sq_le_sq' k.1 k.2)
  have h2 : nn (fun i => v * |x i|) ≤ v * nn x := nn_le (mul_nonneg hv (nn_nonneg x)) (by
    rw [mul_pow, nn_sq, Finset.mul_sum]
    exact le_of_eq (Finset.sum_congr rfl fun i _ => by rw [mul_pow, sq_abs]))
  exact h1.trans ((nn_add_le _ _).trans (add_le_add h2 (nn_le_max hτ fun _ => (abs_of_nonneg hτ).le)))

end norms

lemma famC_le {a₁ a₂ a₃ x y Q Y : ℝ} (h₁ : 0 ≤ a₁) (h₂ : 0 ≤ a₂) (h₃ : 0 ≤ a₃) (hx : |x| ≤ Q) (hy : |y| ≤ Y) :
    |famC a₁ a₂ a₃ x y| ≤ famC a₁ a₂ a₃ Q Y := by
  have hQ := (abs_nonneg _).trans hx
  have hY := (abs_nonneg _).trans hy
  have kx : x * x ≤ Q * Q := by rw [← abs_mul_abs_self x]; gcongr
  have ky : y * y ≤ Y * Y := by rw [← abs_mul_abs_self y]; gcongr
  have x0 := mul_self_nonneg x
  have y0 := mul_self_nonneg y
  rw [abs_of_nonneg (by unfold famC; positivity)]
  unfold famC; gcongr

lemma famV_sub (a₁ a₂ a₃ x y : ℝ) :
    famV a₁ a₂ a₃ y - famV a₁ a₂ a₃ x = famC a₁ a₂ a₃ x y * (x + y) * (y - x) := by
  unfold famV famC; ring

/-- A bond length is in the window when its energy is below the energy at the end of the window. -/
lemma bond_window {a₁ a₂ a₃ x Q H : ℝ} (h₁ : 0 ≤ a₁) (h₂ : 0 ≤ a₂) (h₃ : 0 ≤ a₃) (hQ : 0 ≤ Q)
    (hx : famV a₁ a₂ a₃ x ≤ H) (hH : H < famV a₁ a₂ a₃ Q) : |x| ≤ Q := by
  by_contra k
  have := famV_mono h₁ h₂ h₃ le_rfl le_rfl le_rfl hQ (not_le.1 k).le
  rw [famV_abs] at this
  linarith

/-- The windows that follow from an energy of at most `Hb`. -/
lemma windows {c : ChainNums ℝ} {a₁ a₂ a₃ : ℝ} (hs : c.Signs a₁ a₂ a₃) (hw : c.Window a₁ a₂ a₃) {n : ℕ}
    {q p : Fin n → ℝ} (hH : chainH a₁ a₂ a₃ (chainB n) q p ≤ c.Hb) :
    nn p ≤ c.Pb ∧ nn (chainB n *ᵥ q) ≤ c.rho ∧ ∀ b, |(chainB n *ᵥ q) b| ≤ c.Qb := by
  obtain ⟨⟨a1, a2, a3⟩, ⟨-, -, Qb0, Pb0, rho0, -⟩, -⟩ := hs
  obtain ⟨-, w2, w3, w4, -⟩ := hw
  obtain ⟨kp, kr, kv, -⟩ := chainH_parts a1.le a2 a3 hH
  refine ⟨abs_le_of_sq_le_sq' (kp.trans w3) Pb0 |>.2, abs_le_of_sq_le_sq' ?_ rho0 |>.2,
    fun b => bond_window a1.le a2 a3 Qb0 (kv b) w2⟩
  exact le_of_mul_le_mul_left (kr.trans w4) a1

/-- **The energy of one step.** `m` is any vector whose residual is at most `res0 + res1 sqrt(n + 1)` in the maximum
norm; `q'` and `p'` are the exact new values with the errors of their rounding. -/
theorem energy_sound {c : ChainNums ℝ} {a₁ a₂ a₃ em size : ℝ} {J : ℕ} (hc : c.Conds a₁ a₂ a₃ J em size) {n : ℕ}
    (hN : n ≤ c.N) {h : ℝ} {q p m q' p' : Fin n → ℝ}
    (hH : chainH a₁ a₂ a₃ (chainB n) q p ≤ 2 * c.E * (1 + 1 / 2 ^ 10))
    (hm : ∀ i, |m i - chainG a₁ a₂ a₃ (chainB n) (chainB n)ᵀ h q p m i| ≤ c.res0 + c.res1 * √((n : ℝ) + 1))
    (hq' : ∀ i, |q' i - (q + h • m) i| ≤ c.yc + c.ys * √((n : ℝ) + 1))
    (hp' : ∀ i, |p' i - (2 • m - p) i| ≤ 1 / 2 ^ 53 * |(2 • m - p) i| + 1 / 2 ^ 200) :
    |chainH a₁ a₂ a₃ (chainB n) q' p' - chainH a₁ a₂ a₃ (chainB n) q p|
      ≤ (c.A + c.B * √n + c.C * (√n * √((n : ℝ) + 1))) * (1 / 2 ^ 53) * c.E := by
  obtain ⟨hs, hw, -, hI, hE⟩ := hc
  have W := @windows c a₁ a₂ a₃ hs hw n
  obtain ⟨⟨a1, a2, a3⟩, ⟨-, E0, Qb0, Pb0, rho0, N0⟩, ⟨ys0, yc0, -, -⟩, -, r00, r10⟩ := hs
  obtain ⟨w1, w2, w3, w4, w5, -⟩ := hw
  obtain ⟨-, -, -, -, -, -, -, hmu⟩ := hI
  obtain ⟨e1, e2, e3, e4, e5, e6⟩ := hE
  set M := √((n : ℝ) + 1) with hMdef
  set s := √(n : ℝ) with hsdef
  have s0 : 0 ≤ s := Real.sqrt_nonneg _
  have M0 : 0 ≤ M := Real.sqrt_nonneg _
  have MN : M ≤ c.rootN := Real.sqrt_le_iff.2 ⟨N0, by
    have : (n : ℝ) ≤ c.N := by exact_mod_cast hN
    linarith⟩
  have sM : s ≤ M := Real.sqrt_le_sqrt (by linarith)
  have sN := sM.trans MN
  -- the residual in the 2-norm
  set ρ : Fin n → ℝ := fun i => m i - chainG a₁ a₂ a₃ (chainB n) (chainB n)ᵀ h q p m i with hρ
  have res0 : 0 ≤ c.res0 + c.res1 * M := by positivity
  have t1 : nn ρ ≤ s * (c.res0 + c.res1 * M) := by simpa using nn_le_max res0 hm
  have t2 : nn ρ ≤ c.mu := t1.trans (le_trans (by gcongr) hmu)
  have tn := nn_nonneg ρ
  have mu0 := tn.trans t2
  have step : |chainH a₁ a₂ a₃ (chainB n) (q + h • m) (2 • m - p) - chainH a₁ a₂ a₃ (chainB n) q p| ≤ 2 * (nn m * nn ρ) :=
    chainH_step_le a₁ a₂ a₃ (chainB n) h q p m
  have big : 0 ≤ (c.Pb + c.mu) * c.mu := by positivity
  have hHb : chainH a₁ a₂ a₃ (chainB n) q p ≤ c.Hb := by linarith
  have mean : nn m ≤ c.Pb + nn ρ := by
    refine momentum_mean (H := c.Hb) (p := p) Pb0 tn w3 (chainH_parts a1.le a2 a3 hHb).1 ?_
    have := (chainH_parts a1.le a2 a3 (hH := le_refl (chainH a₁ a₂ a₃ (chainB n) (q + h • m) (2 • m - p)))).1
    linarith [(abs_le.1 step).2]
  have mean' : nn m ≤ c.Pb + c.mu := by linarith
  have mn := nn_nonneg m
  have hnew : chainH a₁ a₂ a₃ (chainB n) (q + h • m) (2 • m - p) ≤ c.Hb := by
    have : nn m * nn ρ ≤ (c.Pb + c.mu) * c.mu := by gcongr
    linarith [(abs_le.1 step).2]
  obtain ⟨np, nr, nb⟩ := W hnew
  have first : |chainH a₁ a₂ a₃ (chainB n) (q + h • m) (2 • m - p) - chainH a₁ a₂ a₃ (chainB n) q p|
      ≤ 2 * (c.Pb + c.mu) * (s * (c.res0 + c.res1 * M)) := by
    refine step.trans ?_
    have : nn m * nn ρ ≤ (c.Pb + c.mu) * (s * (c.res0 + c.res1 * M)) := by gcongr
    linarith
  -- the rounding of q'
  set e := c.yc + c.ys * M with he
  have eN : e ≤ c.yc + c.ys * c.rootN := by rw [he]; gcongr
  have ee : 0 ≤ e := by positivity
  set y := chainB n *ᵥ q' with hy
  set x := chainB n *ᵥ (q + h • m) with hx
  have yx : y - x = chainB n *ᵥ (q' - (q + h • m)) := by rw [hy, hx, mulVec_sub]
  have dqn : nn (q' - (q + h • m)) ≤ s * e := by simpa using nn_le_max ee hq'
  have dn : nn (y - x) ≤ 2 * (s * e) := by
    rw [yx]
    refine (nn_mulVec zero_le_two (chainB_row n) (chainB_col n) _).trans ?_
    linarith
  have dn' : nn (y - x) ≤ c.dmax := dn.trans (le_trans (by gcongr) e1)
  have db : ∀ b, |y b - x b| ≤ 2 * e := fun b => by
    have := mulVec_le (A := chainB n) (x := q' - (q + h • m)) (chainB_row n b) hq' ee
    rwa [← yx] at this
  have kap0 : 0 ≤ c.kap := le_trans (by unfold famC; positivity) e2
  have pot := potential_perturb (a₁ := a₁) (a₂ := a₂) (a₃ := a₃) (x := x) (y := y) kap0 (fun b => by
    rw [famV_sub, abs_mul, abs_mul]
    have yb : |y b| ≤ c.Qb + 2 * (c.yc + c.ys * c.rootN) := by
      have := abs_add_le' (nb b) (db b)
      rw [add_sub_cancel] at this
      linarith
    have := (famC_le a1.le a2 a3 (nb b) yb).trans e2
    gcongr)
  have nn0 := nn_nonneg (y - x)
  have second : |∑ b, famV a₁ a₂ a₃ (y b) - ∑ b, famV a₁ a₂ a₃ (x b)| ≤ c.kap * (2 * c.rho + c.dmax) * (2 * (s * e)) := by
    refine pot.trans ?_
    have := nn_nonneg x
    have : 0 ≤ c.dmax := nn0.trans dn'
    gcongr
  -- the rounding of p'
  have pn : nn (p' - (2 • m - p)) ≤ c.dp := by
    have := nn_round (x := 2 • m - p) (e := p' - (2 • m - p)) (by positivity) (by positivity) hp'
    refine (this.trans ?_).trans e3
    rw [Fintype.card_fin]
    gcongr
  have pn0 := nn_nonneg (p' - (2 • m - p))
  have third : |∑ i, p' i ^ 2 / 2 - ∑ i, (2 • m - p) i ^ 2 / 2| ≤ c.Pb * c.dp + c.dp ^ 2 / 2 := by
    refine (kinetic_perturb (2 • m - p) p').trans ?_
    have := nn_nonneg (2 • m - p)
    gcongr
  -- together
  have split : chainH a₁ a₂ a₃ (chainB n) q' p' - chainH a₁ a₂ a₃ (chainB n) q p
      = (chainH a₁ a₂ a₃ (chainB n) (q + h • m) (2 • m - p) - chainH a₁ a₂ a₃ (chainB n) q p)
        + (∑ b, famV a₁ a₂ a₃ (y b) - ∑ b, famV a₁ a₂ a₃ (x b)) + (∑ i, p' i ^ 2 / 2 - ∑ i, (2 • m - p) i ^ 2 / 2) := by
    unfold chainH; ring
  rw [split]
  refine (abs_add_le' (abs_add_le' first second) third).trans ?_
  have k5 := mul_le_mul_of_nonneg_left e5 s0
  have k6 := mul_le_mul_of_nonneg_left e6 (mul_nonneg s0 M0)
  rw [he]
  linarith

end PhysVerify.LagrangianToCode.StepBound
