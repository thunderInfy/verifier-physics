import Godunov
import Mathlib.Analysis.SpecificLimits.Basic
import Mathlib.Analysis.SpecialFunctions.Exp
import Mathlib.Topology.Algebra.InfiniteSum.Real

/-!
# Two steps of the variable-time-step argument for Godunov's scheme and Burgers' equation

The argument is research/milestone-burgers/VARIABLE_DT_STATEMENT.md. Proved here:

* section C2, the comparison of two runs that take the same time steps, in a sum with exponential weights:
  `weighted_step_le` (one step) and `weighted_run_le` (all steps). The constant contains the elapsed time and not the
  number of steps.
* section C1, the CFL condition (4.5) of Osher and Sanders (1983) from the local CFL number: `cfl45` and `cfl45_cells`.

`F`, `update` and `step` are those of Godunov.lean, imported unchanged. `lam` is the ratio (time step)/(cell width).

`∑'` over the cells is 0 by convention when a series is not summable, so the inequalities on sums would say little
without `summable_weighted`, `summable_weighted_step` and `summable_weighted_run`. With them, every sum below is a true
sum.

Not covered: the limit R → ∞ and the finite speed of the entropy solution in C2, the convergence theorem itself, that
PyClaw's steps satisfy the hypotheses (Propositions B and C), and floating point. All is over the real numbers.

Checked by check_variable_dt.py, which records the run in VariableDt.check.json. Not part of the PhysVerify library.
-/

namespace BurgersGodunov

/-! ## The weights -/

/-- The weight of cell `i`, `exp (-α |i dx - x0|)`. -/
noncomputable def weight (α dx x0 : ℝ) (i : ℤ) : ℝ := Real.exp (-(α * |(i : ℝ) * dx - x0|))

theorem weight_pos (α dx x0 : ℝ) (i : ℤ) : 0 < weight α dx x0 i := Real.exp_pos _

/-- The weights are summable over all cells. -/
theorem summable_weight {α dx : ℝ} (hα : 0 < α) (hdx : 0 < dx) (x0 : ℝ) : Summable (weight α dx x0) := by
  have hr : Real.exp (-(α * dx)) < 1 :=
    (Real.exp_lt_exp.mpr (by linarith [mul_pos hα hdx])).trans_eq Real.exp_zero
  have hgeo : Summable fun n : ℕ => Real.exp (α * |x0|) * Real.exp (-(α * dx)) ^ n :=
    (summable_geometric_of_lt_one (Real.exp_pos _).le hr).mul_left _
  have key : ∀ (n : ℕ) (y : ℝ), |y| = n * dx →
      Real.exp (-(α * |y - x0|)) ≤ Real.exp (α * |x0|) * Real.exp (-(α * dx)) ^ n := by
    intro n y hy
    rw [← Real.exp_nat_mul, ← Real.exp_add]
    apply Real.exp_le_exp.mpr
    have h := mul_le_mul_of_nonneg_left (abs_sub_abs_le_abs_sub y x0) hα.le
    rw [hy] at h
    linarith
  refine Summable.of_nat_of_neg ?_ ?_
  · refine Summable.of_nonneg_of_le (fun n => (weight_pos _ _ _ _).le) (fun n => ?_) hgeo
    exact key n _ (by push_cast; exact abs_of_nonneg (by positivity))
  · refine Summable.of_nonneg_of_le (fun n => (weight_pos _ _ _ _).le) (fun n => ?_) hgeo
    refine key n _ ?_
    push_cast
    rw [neg_mul, abs_neg]
    exact abs_of_nonneg (by positivity)

/-- `exp` changes by at most `c exp c` times its smaller value over a distance at most `c`. -/
theorem abs_exp_sub_exp_le {s t c : ℝ} (h : |s - t| ≤ c) :
    |Real.exp s - Real.exp t| ≤ c * Real.exp c * min (Real.exp s) (Real.exp t) := by
  wlog hts : t ≤ s generalizing s t
  · rw [abs_sub_comm, min_comm]
    exact this (by rwa [abs_sub_comm]) (le_of_not_ge hts)
  have hd : 0 ≤ s - t := sub_nonneg.mpr hts
  rw [abs_of_nonneg hd] at h
  have e : Real.exp s = Real.exp t * Real.exp (s - t) := by rw [← Real.exp_add]; ring_nf
  have h1 : Real.exp (s - t) - 1 ≤ (s - t) * Real.exp (s - t) := by
    have a := mul_le_mul_of_nonneg_right (Real.add_one_le_exp (-(s - t))) (Real.exp_pos (s - t)).le
    rw [← Real.exp_add, neg_add_cancel, Real.exp_zero] at a
    linarith
  have h2 : (s - t) * Real.exp (s - t) ≤ c * Real.exp c :=
    mul_le_mul h (Real.exp_le_exp.mpr h) (Real.exp_pos _).le (hd.trans h)
  have h3 := mul_le_mul_of_nonneg_left (h1.trans h2) (Real.exp_pos t).le
  rw [min_eq_right (Real.exp_le_exp.mpr hts), abs_of_nonneg (sub_nonneg.mpr (Real.exp_le_exp.mpr hts)), e]
  linarith

theorem abs_weight_succ_sub_le {α dx : ℝ} (hα : 0 < α) (hdx : 0 < dx) (x0 : ℝ) (i : ℤ) :
    |weight α dx x0 (i + 1) - weight α dx x0 i| ≤
      α * dx * Real.exp (α * dx) * min (weight α dx x0 (i + 1)) (weight α dx x0 i) := by
  apply abs_exp_sub_exp_le
  have h := abs_abs_sub_abs_le_abs_sub ((i : ℝ) * dx - x0) (((i + 1 : ℤ) : ℝ) * dx - x0)
  have e : (i : ℝ) * dx - x0 - (((i + 1 : ℤ) : ℝ) * dx - x0) = -dx := by push_cast; ring
  rw [e, abs_neg, abs_of_pos hdx] at h
  rw [show ∀ a b : ℝ, -(α * a) - -(α * b) = α * (b - a) by intros; ring, abs_mul, abs_of_pos hα]
  exact mul_le_mul_of_nonneg_left h hα.le

/-! ## One step -/

/-- One step keeps the bound `M`. -/
theorem abs_step_le {M lam : ℝ} {u : ℤ → ℝ} (hu : ∀ i, |u i| ≤ M) (hlam : 0 ≤ lam) (hcfl : lam * M ≤ 1) (i : ℤ) :
    |step F lam u i| ≤ M := by
  have hM : 0 ≤ M := (abs_nonneg _).trans (hu 0)
  have flat : ∀ k, update F lam k k k = k := fun k => by simp only [update]; ring
  have lo := update_mono hlam hcfl (by rw [abs_neg, abs_of_nonneg hM]) (hu i)
    (abs_le.mp (hu (i - 1))).1 (abs_le.mp (hu i)).1 (abs_le.mp (hu (i + 1))).1
  have hi := update_mono hlam hcfl (hu i) (abs_of_nonneg hM).le
    (abs_le.mp (hu (i - 1))).2 (abs_le.mp (hu i)).2 (abs_le.mp (hu (i + 1))).2
  rw [flat] at lo hi
  exact abs_le.mpr ⟨lo, hi⟩

/-- For data bounded by `M`, the weighted differences are summable. -/
theorem summable_weighted {α dx M : ℝ} (hα : 0 < α) (hdx : 0 < dx) (x0 : ℝ) {u v : ℤ → ℝ}
    (hu : ∀ i, |u i| ≤ M) (hv : ∀ i, |v i| ≤ M) : Summable fun i => weight α dx x0 i * |u i - v i| := by
  refine Summable.of_nonneg_of_le (fun i => mul_nonneg (weight_pos _ _ _ _).le (abs_nonneg _)) (fun i => ?_)
    ((summable_weight hα hdx x0).mul_right (2 * M))
  exact mul_le_mul_of_nonneg_left (by linarith [abs_sub (u i) (v i), hu i, hv i]) (weight_pos _ _ _ _).le

/-- The series on the left of `weighted_step_le` is summable. The one on the right is `summable_weighted`. -/
theorem summable_weighted_step {α dx M lam : ℝ} (hα : 0 < α) (hdx : 0 < dx) (x0 : ℝ) {u v : ℤ → ℝ}
    (hu : ∀ i, |u i| ≤ M) (hv : ∀ i, |v i| ≤ M) (hlam : 0 ≤ lam) (hcfl : lam * M ≤ 1) :
    Summable fun i => weight α dx x0 i * |step F lam u i - step F lam v i| :=
  summable_weighted hα hdx x0 (abs_step_le hu hlam hcfl) (abs_step_le hv hlam hcfl)

/-- The flux difference at the right face of cell `i` between the cellwise maximum and minimum of `u` and `v`. -/
noncomputable def fluxGap (u v : ℤ → ℝ) (i : ℤ) : ℝ :=
  F (max (u i) (v i)) (max (u (i + 1)) (v (i + 1))) - F (min (u i) (v i)) (min (u (i + 1)) (v (i + 1)))

theorem abs_fluxGap_le {M : ℝ} {u v : ℤ → ℝ} (hu : ∀ i, |u i| ≤ M) (hv : ∀ i, |v i| ≤ M) (i : ℤ) :
    |fluxGap u v i| ≤ M * (|u i - v i| + |u (i + 1) - v (i + 1)|) := by
  have hM : 0 ≤ M := (abs_nonneg _).trans (hu 0)
  have hp : ∀ j, |max (u j) (v j)| ≤ M := fun j => abs_max_le_max_abs_abs.trans (max_le (hu j) (hv j))
  have hq : ∀ j, |min (u j) (v j)| ≤ M := fun j => abs_min_le_max_abs_abs.trans (max_le (hu j) (hv j))
  refine (F_lipschitz (hp i) (hp (i + 1)) (hq i) (hq (i + 1))).trans (mul_le_mul_of_nonneg_left ?_ hM)
  simp only [max_sub_min_eq_abs', abs_abs]
  exact max_le_add_of_nonneg (abs_nonneg _) (abs_nonneg _)

/-- Monotonicity bounds the new difference by the old one and a difference of fluxes. -/
theorem abs_step_sub_step_le {M lam : ℝ} {u v : ℤ → ℝ} (hu : ∀ i, |u i| ≤ M) (hv : ∀ i, |v i| ≤ M)
    (hlam : 0 ≤ lam) (hcfl : lam * M ≤ 1) (i : ℤ) :
    |step F lam u i - step F lam v i| ≤ |u i - v i| - lam * (fluxGap u v i - fluxGap u v (i - 1)) := by
  have hp : |max (u i) (v i)| ≤ M := abs_max_le_max_abs_abs.trans (max_le (hu i) (hv i))
  have hq : |min (u i) (v i)| ≤ M := abs_min_le_max_abs_abs.trans (max_le (hu i) (hv i))
  have u1 : step F lam u i ≤ _ := update_mono hlam hcfl (hu i) hp
    (le_max_left (u (i - 1)) (v (i - 1))) (le_max_left _ _) (le_max_left (u (i + 1)) (v (i + 1)))
  have v1 : step F lam v i ≤ _ := update_mono hlam hcfl (hv i) hp
    (le_max_right (u (i - 1)) (v (i - 1))) (le_max_right _ _) (le_max_right (u (i + 1)) (v (i + 1)))
  have u2 : _ ≤ step F lam u i := update_mono hlam hcfl hq (hu i)
    (min_le_left (u (i - 1)) (v (i - 1))) (min_le_left _ _) (min_le_left (u (i + 1)) (v (i + 1)))
  have v2 : _ ≤ step F lam v i := update_mono hlam hcfl hq (hv i)
    (min_le_right (u (i - 1)) (v (i - 1))) (min_le_right _ _) (min_le_right (u (i + 1)) (v (i + 1)))
  have e := max_sub_min_eq_abs' (u i) (v i)
  simp only [update] at u1 v1 u2 v2
  simp only [fluxGap, sub_add_cancel]
  rw [abs_le]
  constructor <;> linarith

/-- **One step of the weighted comparison** (VARIABLE_DT_STATEMENT.md, C2). Both series are summable:
`summable_weighted_step` and `summable_weighted`. Without that the inequality could be empty, since `∑'` is 0 for a
series that is not summable. -/
theorem weighted_step_le {α dx M lam : ℝ} (hα : 0 < α) (hdx : 0 < dx) (x0 : ℝ) {u v : ℤ → ℝ}
    (hu : ∀ i, |u i| ≤ M) (hv : ∀ i, |v i| ≤ M) (hlam : 0 ≤ lam) (hcfl : lam * M ≤ 1) :
    ∑' i, weight α dx x0 i * |step F lam u i - step F lam v i| ≤
      (1 + 2 * α * M * Real.exp (α * dx) * (lam * dx)) * ∑' i, weight α dx x0 i * |u i - v i| := by
  have hM : 0 ≤ M := (abs_nonneg _).trans (hu 0)
  set g := weight α dx x0 with hg
  have g0 : ∀ i, 0 ≤ g i := fun i => (weight_pos _ _ _ _).le
  set C := α * dx * Real.exp (α * dx) with hC
  have hC0 : 0 ≤ C := by positivity
  have sd : Summable fun i => g i * |u i - v i| := summable_weighted hα hdx x0 hu hv
  have sd' : Summable fun i => g (i + 1) * |u (i + 1) - v (i + 1)| :=
    ((Equiv.addRight (1 : ℤ)).summable_iff (f := fun i => g i * |u i - v i|)).mpr sd
  have td' : ∑' i, g (i + 1) * |u (i + 1) - v (i + 1)| = ∑' i, g i * |u i - v i| :=
    (Equiv.addRight (1 : ℤ)).tsum_eq fun i => g i * |u i - v i|
  -- the flux differences are bounded, so their weighted series is summable
  have sG : Summable fun i => g i * fluxGap u v i := by
    refine Summable.of_norm_bounded ((summable_weight hα hdx x0).mul_right (M * (2 * M + 2 * M))) fun i => ?_
    rw [Real.norm_eq_abs, abs_mul, abs_of_nonneg (g0 i)]
    refine mul_le_mul_of_nonneg_left ((abs_fluxGap_le hu hv i).trans (mul_le_mul_of_nonneg_left ?_ hM)) (g0 i)
    linarith [abs_sub (u i) (v i), hu i, hv i, abs_sub (u (i + 1)) (v (i + 1)), hu (i + 1), hv (i + 1)]
  have sL : Summable fun i => g i * fluxGap u v (i - 1) := by
    refine Summable.of_norm_bounded ((summable_weight hα hdx x0).mul_right (M * (2 * M + 2 * M))) fun i => ?_
    rw [Real.norm_eq_abs, abs_mul, abs_of_nonneg (g0 i)]
    refine mul_le_mul_of_nonneg_left ((abs_fluxGap_le hu hv _).trans (mul_le_mul_of_nonneg_left ?_ hM)) (g0 i)
    rw [sub_add_cancel]
    linarith [abs_sub (u i) (v i), hu i, hv i, abs_sub (u (i - 1)) (v (i - 1)), hu (i - 1), hv (i - 1)]
  have sR : Summable fun i => g (i + 1) * fluxGap u v i := by
    have h := (Equiv.addRight (1 : ℤ)).summable_iff.mpr sL
    simpa [Function.comp_def] using h
  -- summation by parts: a shift of the index
  have tL : ∑' i, g i * fluxGap u v (i - 1) = ∑' i, g (i + 1) * fluxGap u v i := by
    rw [← (Equiv.addRight (1 : ℤ)).tsum_eq]
    simp
  have face : ∀ i, g (i + 1) * fluxGap u v i - g i * fluxGap u v i ≤
      C * M * (g i * |u i - v i| + g (i + 1) * |u (i + 1) - v (i + 1)|) := by
    intro i
    have h1 := abs_weight_succ_sub_le hα hdx x0 i
    rw [← hg, ← hC] at h1
    have h2 := abs_fluxGap_le hu hv i
    have m0 : 0 ≤ min (g (i + 1)) (g i) := le_min (g0 _) (g0 _)
    calc g (i + 1) * fluxGap u v i - g i * fluxGap u v i = (g (i + 1) - g i) * fluxGap u v i := by ring
      _ ≤ |g (i + 1) - g i| * |fluxGap u v i| := (le_abs_self _).trans (abs_mul _ _).le
      _ ≤ (C * min (g (i + 1)) (g i)) * (M * (|u i - v i| + |u (i + 1) - v (i + 1)|)) :=
          mul_le_mul h1 h2 (abs_nonneg _) (mul_nonneg hC0 m0)
      _ = C * M * (min (g (i + 1)) (g i) * |u i - v i| + min (g (i + 1)) (g i) * |u (i + 1) - v (i + 1)|) := by ring
      _ ≤ _ := mul_le_mul_of_nonneg_left (add_le_add
          (mul_le_mul_of_nonneg_right (min_le_right _ _) (abs_nonneg _))
          (mul_le_mul_of_nonneg_right (min_le_left _ _) (abs_nonneg _))) (mul_nonneg hC0 hM)
  have faces : ∑' i, g (i + 1) * fluxGap u v i - ∑' i, g i * fluxGap u v i ≤
      C * M * (2 * ∑' i, g i * |u i - v i|) := by
    rw [← sR.tsum_sub sG]
    have right := (sd.add sd').mul_left (C * M)
    refine (Summable.tsum_le_tsum face (sR.sub sG) right).trans (le_of_eq ?_)
    rw [tsum_mul_left, sd.tsum_add sd', td', two_mul]
  have cells : ∑' i, g i * |step F lam u i - step F lam v i| ≤
      ∑' i, (g i * |u i - v i| - lam * (g i * fluxGap u v i - g i * fluxGap u v (i - 1))) := by
    have right := sd.sub ((sG.sub sL).mul_left lam)
    refine Summable.tsum_le_tsum (fun i => ?_) (summable_weighted_step hα hdx x0 hu hv hlam hcfl) right
    have h := mul_le_mul_of_nonneg_left (abs_step_sub_step_le hu hv hlam hcfl i) (g0 i)
    linarith
  rw [sd.tsum_sub ((sG.sub sL).mul_left lam), tsum_mul_left, sG.tsum_sub sL, tL] at cells
  have h := mul_le_mul_of_nonneg_left faces hlam
  rw [hC] at h
  linarith

/-! ## All steps -/

/-- The run from `u` with the ratio `lam n` at step `n`: `U 0 = u`, `U (n + 1) = step F (lam n) (U n)`. -/
noncomputable def run (lam : ℕ → ℝ) (u : ℤ → ℝ) : ℕ → ℤ → ℝ
  | 0 => u
  | n + 1 => step F (lam n) (run lam u n)

/-- Every value of a run keeps the bound of the starting data. -/
theorem abs_run_le {M : ℝ} {lam : ℕ → ℝ} {u : ℤ → ℝ} (hu : ∀ i, |u i| ≤ M) (hlam : ∀ n, 0 ≤ lam n)
    (hcfl : ∀ n, lam n * M ≤ 1) (n : ℕ) : ∀ i, |run lam u n i| ≤ M := by
  induction n with
  | zero => exact hu
  | succ n ih => exact abs_step_le ih (hlam n) (hcfl n)

/-- The series of `weighted_run_le` are summable: the left one at `n`, the right one at `n = 0`. -/
theorem summable_weighted_run {α dx M : ℝ} (hα : 0 < α) (hdx : 0 < dx) (x0 : ℝ) {lam : ℕ → ℝ} {u v : ℤ → ℝ}
    (hu : ∀ i, |u i| ≤ M) (hv : ∀ i, |v i| ≤ M) (hlam : ∀ n, 0 ≤ lam n) (hcfl : ∀ n, lam n * M ≤ 1) (n : ℕ) :
    Summable fun i => weight α dx x0 i * |run lam u n i - run lam v n i| :=
  summable_weighted hα hdx x0 (abs_run_le hu hlam hcfl n) (abs_run_le hv hlam hcfl n)

/-- **The weighted comparison over all steps** (VARIABLE_DT_STATEMENT.md, C2): two runs with the same ratios `lam n`,
which may change from step to step. `T` bounds the elapsed time, the sum of the time steps `lam k * dx`; the number of
steps `n` is not in the constant. For a run that ends, take `lam k = 0` after its last step. The bounds are assumed for
the starting data only. Both series are summable (`summable_weighted_run`); without that the inequality could be empty,
since `∑'` is 0 for a series that is not summable. -/
theorem weighted_run_le {α dx M T : ℝ} (hα : 0 < α) (hdx : 0 < dx) (x0 : ℝ) {lam : ℕ → ℝ} {u v : ℤ → ℝ}
    (hu : ∀ i, |u i| ≤ M) (hv : ∀ i, |v i| ≤ M) (hlam : ∀ n, 0 ≤ lam n) (hcfl : ∀ n, lam n * M ≤ 1) (n : ℕ)
    (hT : ∑ k ∈ Finset.range n, lam k * dx ≤ T) :
    ∑' i, weight α dx x0 i * |run lam u n i - run lam v n i| ≤
      Real.exp (2 * α * M * Real.exp (α * dx) * T) * ∑' i, weight α dx x0 i * |u i - v i| := by
  have hM : 0 ≤ M := (abs_nonneg _).trans (hu 0)
  set K := 2 * α * M * Real.exp (α * dx) with hK
  have hK0 : 0 ≤ K := by positivity
  have nonneg : ∀ a b : ℤ → ℝ, 0 ≤ ∑' i, weight α dx x0 i * |a i - b i| := fun a b =>
    tsum_nonneg fun i => mul_nonneg (weight_pos _ _ _ _).le (abs_nonneg _)
  have main : ∀ n, ∑' i, weight α dx x0 i * |run lam u n i - run lam v n i| ≤
      Real.exp (K * ∑ k ∈ Finset.range n, lam k * dx) * ∑' i, weight α dx x0 i * |u i - v i| := by
    intro n
    induction n with
    | zero => simp [run]
    | succ n ih =>
      have h := weighted_step_le hα hdx x0 (abs_run_le hu hlam hcfl n) (abs_run_le hv hlam hcfl n) (hlam n) (hcfl n)
      rw [← hK] at h
      have e : 1 + K * (lam n * dx) ≤ Real.exp (K * (lam n * dx)) := by
        linarith [Real.add_one_le_exp (K * (lam n * dx))]
      calc _ ≤ _ := h
        _ ≤ Real.exp (K * (lam n * dx)) * _ := mul_le_mul_of_nonneg_right e (nonneg _ _)
        _ ≤ Real.exp (K * (lam n * dx)) * _ := mul_le_mul_of_nonneg_left ih (Real.exp_pos _).le
        _ = _ := by rw [Finset.sum_range_succ, ← mul_assoc, ← Real.exp_add]; ring_nf
  exact (main n).trans (mul_le_mul_of_nonneg_right
    (Real.exp_le_exp.mpr (mul_le_mul_of_nonneg_left hT hK0)) (nonneg _ _))

/-! ## The CFL condition (4.5) -/

/-- **(4.5) of Osher and Sanders for Godunov's flux** (VARIABLE_DT_STATEMENT.md, C1), for every pair `u`, `w` of
outer states. `F` takes the left value first; the paper writes h(right, left). -/
theorem cfl45 {lam s v1 v2 : ℝ} (hlam : 0 ≤ lam) (hs : lam * s ≤ 1) (hne : v1 ≠ v2) (h1 : |v1| ≤ s) (h2 : |v2| ≤ s)
    (u w : ℝ) :
    lam * ((F v1 u - F v2 u) / (v1 - v2) - (F w v1 - F w v2) / (v1 - v2)) ≤ 1 := by
  -- exchanging v1 and v2 changes neither quotient
  wlog h : v2 < v1 generalizing v1 v2
  · have := this hne.symm h2 h1 (lt_of_le_of_ne (not_lt.mp h) hne)
    rwa [← neg_sub (F v1 u), ← neg_sub (F w v1), ← neg_sub v1, neg_div_neg_eq, neg_div_neg_eq] at this
  refine le_trans (mul_le_mul_of_nonneg_left ?_ hlam) hs
  rw [← sub_div, div_le_iff₀ (sub_pos.mpr h)]
  linarith [F_middle (a := w) (c := u) h2 h1 h.le]

/-- **(4.5) at every cell from the local CFL number**: `v1` and `v2` lie between the least and the largest of the three
neighbouring values, `u` and `w` are any reals. The hypothesis uses the current values `U` only, not the maximum of the
starting data. -/
theorem cfl45_cells {lam : ℝ} {U : ℤ → ℝ} (hlam : 0 ≤ lam) (hcfl : ∀ i, lam * |U i| ≤ 1) (i : ℤ) {v1 v2 : ℝ}
    (hne : v1 ≠ v2)
    (h1 : v1 ∈ Set.Icc (min (U (i - 1)) (min (U i) (U (i + 1)))) (max (U (i - 1)) (max (U i) (U (i + 1)))))
    (h2 : v2 ∈ Set.Icc (min (U (i - 1)) (min (U i) (U (i + 1)))) (max (U (i - 1)) (max (U i) (U (i + 1)))))
    (u w : ℝ) :
    lam * ((F v1 u - F v2 u) / (v1 - v2) - (F w v1 - F w v2) / (v1 - v2)) ≤ 1 := by
  set s := max |U (i - 1)| (max |U i| |U (i + 1)|) with hs
  have a : |U (i - 1)| ≤ s := le_max_left _ _
  have b : |U i| ≤ s := (le_max_left _ _).trans (le_max_right _ _)
  have c : |U (i + 1)| ≤ s := (le_max_right _ _).trans (le_max_right _ _)
  have bound : ∀ v ∈ Set.Icc (min (U (i - 1)) (min (U i) (U (i + 1)))) (max (U (i - 1)) (max (U i) (U (i + 1)))),
      |v| ≤ s := fun v hv => abs_le.mpr
    ⟨(le_min (abs_le.mp a).1 (le_min (abs_le.mp b).1 (abs_le.mp c).1)).trans hv.1,
      hv.2.trans (max_le (abs_le.mp a).2 (max_le (abs_le.mp b).2 (abs_le.mp c).2))⟩
  refine cfl45 hlam ?_ hne (bound _ h1) (bound _ h2) u w
  rw [hs, mul_max_of_nonneg _ _ hlam, mul_max_of_nonneg _ _ hlam]
  exact max_le (hcfl _) (max_le (hcfl _) (hcfl _))

#print axioms summable_weight
#print axioms summable_weighted
#print axioms summable_weighted_step
#print axioms weighted_step_le
#print axioms abs_run_le
#print axioms summable_weighted_run
#print axioms weighted_run_le
#print axioms cfl45
#print axioms cfl45_cells

end BurgersGodunov
