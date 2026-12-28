import ShockRate
import Mathlib.Analysis.Calculus.BumpFunction.FiniteDimension
import Mathlib.Analysis.Calculus.FDeriv.Extend
import Mathlib.Analysis.Calculus.ParametricIntegral
import Mathlib.Data.Real.Sign
import Mathlib.MeasureTheory.Integral.DivergenceTheorem
import Mathlib.MeasureTheory.Integral.IntegralEqImproper
import Mathlib.MeasureTheory.Measure.Haar.NormedSpace
import Mathlib.MeasureTheory.Order.Group.Lattice

/-!
# The fan and the shock are entropy solutions of Burgers' equation

`JumpRun.lean` bounds the `L1` distance between PyClaw's first-order run and `jumpSolution a b t`: the fan of
`FanRate.lean` for `a < b`, the shock of `ShockRate.lean` for `a ≥ b`. Here `jumpSolution` is proved to be an entropy
solution of `u_t + (u²/2)_x = 0` in the sense of Kruzkov (1970), with initial data `a` for `x ≤ 0` and `b` for `x > 0`.
All of this is textbook mathematics.

* `IsEntropySolution`, `IsWeakSolution`: the definitions, for a bounded measurable `u(t, x)`
* `jumpSolution_isEntropySolution`: for all real `a` and `b`; `jumpSolution_shift_isEntropySolution`: the jump at `x0`
* `jumpSolution_isWeakSolution`, `jumpSolution_shift_isWeakSolution`: the weak form, with equality
* `expansion_shock_not_entropy`: for `a < b` the shock is a weak solution and not an entropy solution
* `IsEntropySolution.integrable`, `IsWeakSolution.integrable`: every integral in the definitions exists. (Lean gives an
  integral that does not exist the value `0`, so an inequality alone would say less than it seems to.)

The definition, against Kruzkov's. Times run over `t > 0`, not over a bounded interval. The test functions are `C¹` on
the plane, need not vanish at `t = 0`, and the initial data enter the inequality through the term at `t = 0`; Kruzkov's
vanish near `t = 0`, and his inequality has no such term. The initial data are also taken up in `L1` on every bounded
interval as `t → 0+`, with no exceptional set of times. `u` is a function, not a class of functions almost everywhere.

The proof. For `t > 0` both solutions are functions of `ξ = x / t`. Take a density `e` with flux `q`, and write
`m(t) = ∫ e(u(t, x)) φ(t, x) dx = t ∫ e(ξ) φ(t, ξ t) dξ`, with `e(ξ)` for the density at `ξ`. Its derivative is the
`x`-integral in the weak form minus the production `p(t)`, one integral over `ξ` (`balance_deriv`). Integrated over
`t > 0`, from the initial data to `0`, this gives: weak form = `∫ p` (`balance`). The fan has `p = 0`, for `|u - k|` and
for `u` itself. The shock has `p(t) = D φ(t, (a + b) t / 2)`, where `D` is the jump of `q - (a + b) / 2 e` across it:
`0` for `u`, `≥ 0` for `|u - k|` if `b ≤ a`, and `-(b - a)² / 4` for `k = (a + b) / 2` if `a < b`.

Not covered: uniqueness of the entropy solution (Kruzkov 1970, not proved here), PyClaw's code, floating-point numbers.

Checked by check_entropy_solution.py, which records the run in EntropySolution.check.json. Not part of the PhysVerify
library.
-/

namespace BurgersGodunov

open MeasureTheory Set Filter Topology

/-! ## The definitions -/

/-- A test function: `C¹` on the whole plane of points `(t, x)`, with compact support. The support may meet `t ≤ 0`. -/
structure IsTest (φ : ℝ × ℝ → ℝ) : Prop where
  smooth : ContDiff ℝ 1 φ
  compact : HasCompactSupport φ

/-- The partial derivative in time, `φ_t (t, x)`. -/
noncomputable def dT (φ : ℝ × ℝ → ℝ) (t x : ℝ) : ℝ := deriv (fun s => φ (s, x)) t

/-- The partial derivative in space, `φ_x (t, x)`. -/
noncomputable def dX (φ : ℝ × ℝ → ℝ) (t x : ℝ) : ℝ := deriv (fun y => φ (t, y)) x

/-- `u` is an entropy solution of `u_t + (u²/2)_x = 0` for `t > 0` with initial data `u0`, in the sense of Kruzkov. -/
structure IsEntropySolution (u : ℝ → ℝ → ℝ) (u0 : ℝ → ℝ) : Prop where
  measurable : Measurable (Function.uncurry u)
  measurable_init : Measurable u0
  bounded : ∃ C, (∀ t x, |u t x| ≤ C) ∧ ∀ x, |u0 x| ≤ C
  entropy : ∀ (k : ℝ) (φ : ℝ × ℝ → ℝ), IsTest φ → (∀ p, 0 ≤ φ p) →
    0 ≤ (∫ t in Ioi (0 : ℝ), ∫ x, (|u t x - k| * dT φ t x +
      Real.sign (u t x - k) * (u t x ^ 2 / 2 - k ^ 2 / 2) * dX φ t x)) + ∫ x, |u0 x - k| * φ (0, x)
  initial : ∀ r : ℝ, Tendsto (fun t => ∫ x in (-r)..r, |u t x - u0 x|) (𝓝[>] 0) (𝓝 0)

/-- `u` is a weak solution of the same problem: the entropy inequalities are replaced by one equality, for test
functions of any sign. The other fields are the same. -/
structure IsWeakSolution (u : ℝ → ℝ → ℝ) (u0 : ℝ → ℝ) : Prop where
  measurable : Measurable (Function.uncurry u)
  measurable_init : Measurable u0
  bounded : ∃ C, (∀ t x, |u t x| ≤ C) ∧ ∀ x, |u0 x| ≤ C
  weak : ∀ φ : ℝ × ℝ → ℝ, IsTest φ →
    (∫ t in Ioi (0 : ℝ), ∫ x, (u t x * dT φ t x + u t x ^ 2 / 2 * dX φ t x)) + ∫ x, u0 x * φ (0, x) = 0
  initial : ∀ r : ℝ, Tendsto (fun t => ∫ x in (-r)..r, |u t x - u0 x|) (𝓝[>] 0) (𝓝 0)

/-! ## Test functions -/

namespace IsTest

variable {φ : ℝ × ℝ → ℝ}

/-- The derivative along a curve `(s, g s)`. -/
theorem curve (h : IsTest φ) {g : ℝ → ℝ} {t g' : ℝ} (hg : HasDerivAt g g' t) :
    HasDerivAt (fun s => φ (s, g s)) (fderiv ℝ φ (t, g t) (1, 0) + g' * fderiv ℝ φ (t, g t) (0, 1)) t := by
  have h1 := ((h.smooth.differentiable one_ne_zero) (t, g t)).hasFDerivAt.comp_hasDerivAt t
    ((hasDerivAt_id t).prodMk hg)
  convert h1 using 1
  rw [← smul_eq_mul, ← map_smul, ← map_add]
  simp

theorem dT_eq (h : IsTest φ) (t x : ℝ) : dT φ t x = fderiv ℝ φ (t, x) (1, 0) := by
  have := (h.curve (g := fun _ => x) (hasDerivAt_const t x)).deriv
  simpa [dT] using this

theorem hasDerivAt_dX (h : IsTest φ) (t x : ℝ) : HasDerivAt (fun y => φ (t, y)) (fderiv ℝ φ (t, x) (0, 1)) x := by
  have h1 := ((h.smooth.differentiable one_ne_zero) (t, x)).hasFDerivAt.comp_hasDerivAt x
    ((hasDerivAt_const x t).prodMk (hasDerivAt_id x))
  exact h1

theorem dX_eq (h : IsTest φ) (t x : ℝ) : dX φ t x = fderiv ℝ φ (t, x) (0, 1) := (h.hasDerivAt_dX t x).deriv

theorem ray (h : IsTest φ) (ξ t : ℝ) :
    HasDerivAt (fun s => φ (s, ξ * s)) (dT φ t (ξ * t) + ξ * dX φ t (ξ * t)) t := by
  have := h.curve (g := fun s => ξ * s) (by simpa using (hasDerivAt_id t).const_mul ξ)
  rwa [← h.dT_eq, ← h.dX_eq] at this

theorem across (h : IsTest φ) (t ξ : ℝ) :
    HasDerivAt (fun y => φ (t, y * t)) (t * dX φ t (ξ * t)) ξ := by
  have h1 := h.hasDerivAt_dX t (ξ * t)
  rw [← h.dX_eq] at h1
  have := h1.comp ξ ((hasDerivAt_id ξ).mul_const t)
  simpa [mul_comm, Function.comp_def] using this

theorem continuous_dT (h : IsTest φ) : Continuous fun p : ℝ × ℝ => dT φ p.1 p.2 := by
  simp only [h.dT_eq]
  exact (h.smooth.continuous_fderiv one_ne_zero).clm_apply continuous_const

theorem continuous_dX (h : IsTest φ) : Continuous fun p : ℝ × ℝ => dX φ p.1 p.2 := by
  simp only [h.dX_eq]
  exact (h.smooth.continuous_fderiv one_ne_zero).clm_apply continuous_const

/-- One bound for the function and its two derivatives, and one box outside which they vanish. -/
theorem box (h : IsTest φ) : ∃ R > 0, ∃ B ≥ 0,
    (∀ t x, |φ (t, x)| ≤ B ∧ |dT φ t x| ≤ B ∧ |dX φ t x| ≤ B) ∧
    ∀ t x, R < |t| ∨ R < |x| → φ (t, x) = 0 ∧ dT φ t x = 0 ∧ dX φ t x = 0 := by
  obtain ⟨R, hR⟩ := h.compact.isCompact.isBounded.subset_closedBall 0
  have out : ∀ t x, max R 1 < |t| ∨ max R 1 < |x| → (t, x) ∉ tsupport φ := fun t x hx hm => by
    have := hR hm
    rw [mem_closedBall_zero_iff, Prod.norm_def, max_le_iff] at this
    simp only [Real.norm_eq_abs] at this
    rcases hx with hx | hx
    · linarith [le_max_left R 1]
    · linarith [le_max_left R 1]
  have fz : ∀ t x, (t, x) ∉ tsupport φ → fderiv ℝ φ (t, x) = 0 := fun t x hx =>
    Function.notMem_support.mp fun hm => hx (support_fderiv_subset ℝ hm)
  obtain ⟨B0, h0⟩ := h.compact.exists_bound_of_continuous h.smooth.continuous
  have cT : HasCompactSupport fun p : ℝ × ℝ => dT φ p.1 p.2 := h.compact.mono' fun p hp => by
    by_contra hn
    exact hp (by simp only [h.dT_eq]; rw [fz p.1 p.2 hn]; rfl)
  have cX : HasCompactSupport fun p : ℝ × ℝ => dX φ p.1 p.2 := h.compact.mono' fun p hp => by
    by_contra hn
    exact hp (by simp only [h.dX_eq]; rw [fz p.1 p.2 hn]; rfl)
  obtain ⟨B1, h1⟩ := cT.exists_bound_of_continuous h.continuous_dT
  obtain ⟨B2, h2⟩ := cX.exists_bound_of_continuous h.continuous_dX
  refine ⟨max R 1, lt_max_of_lt_right one_pos, max B0 (max B1 B2), ?_, fun t x => ⟨?_, ?_, ?_⟩, fun t x hx => ?_⟩
  · exact le_max_of_le_left ((norm_nonneg _).trans (h0 (0, 0)))
  · exact le_max_of_le_left (h0 (t, x))
  · exact le_max_of_le_right (le_max_of_le_left (h1 (t, x)))
  · exact le_max_of_le_right (le_max_of_le_right (h2 (t, x)))
  · have := out t x hx
    rw [h.dT_eq, h.dX_eq, fz t x this]
    exact ⟨image_eq_zero_of_notMem_tsupport this, rfl, rfl⟩

end IsTest

/-! ## Bounded measurable functions that vanish outside a box are integrable -/

theorem integrable_of_box {f : ℝ → ℝ} (hf : Measurable f) {C R : ℝ} (hb : ∀ x, |x| ≤ R → |f x| ≤ C)
    (h0 : ∀ x, R < |x| → f x = 0) : Integrable f := by
  have hs : Function.support f ⊆ Icc (-R) R := fun x hx => by
    by_contra hn
    exact hx (h0 x (not_le.mp fun h => hn (abs_le.mp h)))
  rw [← integrableOn_iff_integrable_of_support_subset hs]
  exact Measure.integrableOn_of_bounded (M := C) isCompact_Icc.measure_lt_top.ne hf.aestronglyMeasurable
    ((ae_restrict_iff' measurableSet_Icc).mpr (.of_forall fun x hx => hb x (abs_le.mpr hx)))

theorem integrable_of_box_two {f : ℝ × ℝ → ℝ} (hf : Measurable f) {C R : ℝ} (hb : ∀ p, |f p| ≤ C)
    (h0 : ∀ t x, R < |t| ∨ R < |x| → f (t, x) = 0) : Integrable f := by
  have hs : Function.support f ⊆ Icc (-R) R ×ˢ Icc (-R) R := fun ⟨t, x⟩ hx => by
    by_contra hn
    refine hx (h0 t x ?_)
    by_contra h
    push Not at h
    exact hn ⟨abs_le.mp h.1, abs_le.mp h.2⟩
  rw [← integrableOn_iff_integrable_of_support_subset hs]
  exact Measure.integrableOn_of_bounded (M := C) (isCompact_Icc.prod isCompact_Icc).measure_lt_top.ne
    hf.aestronglyMeasurable (.of_forall hb)

/-- The integrand of the weak forms is integrable over the plane, for bounded measurable densities. -/
theorem density_integrable {φ : ℝ × ℝ → ℝ} (h : IsTest φ) {E F : ℝ → ℝ → ℝ} (hE : Measurable (Function.uncurry E))
    (hF : Measurable (Function.uncurry F)) {K : ℝ} (hEb : ∀ t x, |E t x| ≤ K) (hFb : ∀ t x, |F t x| ≤ K) :
    Integrable fun p : ℝ × ℝ => E p.1 p.2 * dT φ p.1 p.2 + F p.1 p.2 * dX φ p.1 p.2 := by
  obtain ⟨R, -, B, hB, hb, h0⟩ := h.box
  have hK : 0 ≤ K := (abs_nonneg _).trans (hEb 0 0)
  refine integrable_of_box_two (C := K * B + K * B) (R := R)
    ((hE.mul h.continuous_dT.measurable).add (hF.mul h.continuous_dX.measurable)) (fun p => ?_) fun t x hx => ?_
  · refine (abs_add_le _ _).trans (add_le_add ?_ ?_)
    · rw [abs_mul]; exact mul_le_mul (hEb _ _) (hb _ _).2.1 (abs_nonneg _) hK
    · rw [abs_mul]; exact mul_le_mul (hFb _ _) (hb _ _).2.2 (abs_nonneg _) hK
  · obtain ⟨-, h1, h2⟩ := h0 t x hx
    simp only [h1, h2, mul_zero, add_zero]

/-- The integrand of the initial term is integrable. -/
theorem initial_integrable {φ : ℝ × ℝ → ℝ} (h : IsTest φ) {E0 : ℝ → ℝ} (hE : Measurable E0) {K : ℝ}
    (hEb : ∀ x, |E0 x| ≤ K) (t : ℝ) : Integrable fun x => E0 x * φ (t, x) := by
  obtain ⟨R, -, B, hB, hb, h0⟩ := h.box
  have hK : 0 ≤ K := (abs_nonneg _).trans (hEb 0)
  refine integrable_of_box (C := K * B) (R := R)
    (hE.mul (h.smooth.continuous.comp (by fun_prop : Continuous fun x : ℝ => (t, x))).measurable) (fun x _ => ?_)
    fun x hx => by simp only [(h0 t x (.inr hx)).1, mul_zero]
  rw [abs_mul]; exact mul_le_mul (hEb _) (hb _ _).1 (abs_nonneg _) hK

/-! ## The balance for functions of `x / t`

`H` and `Q` are the density and the flux of a self-similar solution, as functions of `ξ = x / t`. -/

section balance

variable {φ : ℝ × ℝ → ℝ} {H Q : ℝ → ℝ} {K : ℝ}

/-- Along the ray `x = ξ t` everything vanishes once `|ξ|` is large, uniformly for `t > c > 0`. -/
theorem ray_out {R c t ξ : ℝ} (hc : 0 < c) (ht : c < t) (hx : R / c < |ξ|) : R < |ξ * t| := by
  rw [abs_mul, abs_of_pos (hc.trans ht)]
  calc R = R / c * c := (div_mul_cancel₀ _ hc.ne').symm
    _ < |ξ| * t := mul_lt_mul hx ht.le hc (abs_nonneg _)

/-- `d/dt ∫ H(ξ) φ(t, ξ t) dξ`, under the integral sign. -/
theorem ray_integral_deriv (h : IsTest φ) (hH : Measurable H) (hHb : ∀ ξ, |H ξ| ≤ K) {t : ℝ} (ht : 0 < t) :
    Integrable (fun ξ => H ξ * (dT φ t (ξ * t) + ξ * dX φ t (ξ * t))) ∧
    HasDerivAt (fun s => ∫ ξ, H ξ * φ (s, ξ * s)) (∫ ξ, H ξ * (dT φ t (ξ * t) + ξ * dX φ t (ξ * t))) t := by
  obtain ⟨R, hR, B, hB, hb, h0⟩ := h.box
  have hK : 0 ≤ K := (abs_nonneg _).trans (hHb 0)
  have hc : 0 < t / 2 := by linarith
  have cφ : ∀ s, Continuous fun ξ : ℝ => φ (s, ξ * s) := fun s =>
    h.smooth.continuous.comp (by fun_prop : Continuous fun ξ : ℝ => (s, ξ * s))
  have cT : Continuous fun ξ : ℝ => dT φ t (ξ * t) :=
    h.continuous_dT.comp (by fun_prop : Continuous fun ξ : ℝ => (t, ξ * t))
  have cX : Continuous fun ξ : ℝ => dX φ t (ξ * t) :=
    h.continuous_dX.comp (by fun_prop : Continuous fun ξ : ℝ => (t, ξ * t))
  refine hasDerivAt_integral_of_dominated_loc_of_deriv_le (Ioi_mem_nhds (by linarith : t / 2 < t))
    (.of_forall fun s => (hH.mul (cφ s).measurable).aestronglyMeasurable) ?_
    (F' := fun s ξ => H ξ * (dT φ s (ξ * s) + ξ * dX φ s (ξ * s)))
    (hH.mul (cT.add (continuous_id.mul cX)).measurable).aestronglyMeasurable
    (bound := (Icc (-(R / (t / 2))) (R / (t / 2))).indicator fun _ => K * (B + R / (t / 2) * B))
    (.of_forall fun ξ s hs => ?_) ?_ (.of_forall fun ξ s _ => (h.ray ξ s).const_mul (H ξ))
  · refine integrable_of_box (C := K * B) (R := R / (t / 2)) (hH.mul (cφ t).measurable) (fun ξ _ => ?_) fun ξ hξ => ?_
    · rw [abs_mul]; exact mul_le_mul (hHb _) (hb _ _).1 (abs_nonneg _) hK
    · rw [(h0 t _ (.inr (ray_out hc (by linarith) hξ))).1, mul_zero]
  · by_cases hξ : |ξ| ≤ R / (t / 2)
    · rw [indicator_of_mem (show ξ ∈ Icc _ _ from abs_le.mp hξ), Real.norm_eq_abs, abs_mul]
      refine mul_le_mul (hHb _) ((abs_add_le _ _).trans (add_le_add (hb _ _).2.1 ?_)) (abs_nonneg _) hK
      rw [abs_mul]
      exact mul_le_mul hξ (hb _ _).2.2 (abs_nonneg _) (by positivity)
    · obtain ⟨-, h1, h2⟩ := h0 s (ξ * s) (.inr (ray_out hc hs (not_le.mp hξ)))
      simp only [h1, h2, mul_zero, add_zero, norm_zero]
      exact indicator_nonneg (fun _ _ => by positivity) _
  · exact (integrable_indicator_iff measurableSet_Icc).mpr
      (integrableOn_const isCompact_Icc.measure_lt_top.ne)

/-- **The balance at one time.** `∫ H(x/t) φ(t,x) dx` changes at the rate of the weak form's integrand, less the
production `p`, which one integral over `ξ` at that time defines. -/
theorem balance_deriv (h : IsTest φ) (hH : Measurable H) (hQ : Measurable Q) (hHb : ∀ ξ, |H ξ| ≤ K)
    (hQb : ∀ ξ, |Q ξ| ≤ K) {t p : ℝ} (ht : 0 < t)
    (hp : ∫ ξ, (H ξ * φ (t, ξ * t) + (ξ * H ξ - Q ξ) * (t * dX φ t (ξ * t))) = -p) :
    HasDerivAt (fun s => ∫ x, H (x / s) * φ (s, x))
      ((∫ x, (H (x / t) * dT φ t x + Q (x / t) * dX φ t x)) - p) t := by
  obtain ⟨R, hR, B, hB, hb, h0⟩ := h.box
  have hK : 0 ≤ K := (abs_nonneg _).trans (hHb 0)
  have scale : ∀ s > 0, ∀ g : ℝ → ℝ, ∫ x, g x = s * ∫ ξ, g (ξ * s) := fun s hs g => by
    rw [Measure.integral_comp_mul_right, abs_of_pos (inv_pos.mpr hs), smul_eq_mul, mul_inv_cancel_left₀ hs.ne']
  have hm : (fun s => ∫ x, H (x / s) * φ (s, x)) =ᶠ[𝓝 t] fun s => s * ∫ ξ, H ξ * φ (s, ξ * s) := by
    filter_upwards [Ioi_mem_nhds ht] with s hs
    rw [scale s hs]
    simp only [mul_div_cancel_right₀ _ (show (0 : ℝ) < s from hs).ne']
  obtain ⟨i1, d⟩ := ray_integral_deriv h hH hHb ht
  refine (((hasDerivAt_id t).mul d).congr_of_eventuallyEq hm).congr_deriv ?_
  have cφ : Continuous fun ξ : ℝ => φ (t, ξ * t) :=
    h.smooth.continuous.comp (by fun_prop : Continuous fun ξ : ℝ => (t, ξ * t))
  have cT : Continuous fun ξ : ℝ => dT φ t (ξ * t) :=
    h.continuous_dT.comp (by fun_prop : Continuous fun ξ : ℝ => (t, ξ * t))
  have cX : Continuous fun ξ : ℝ => dX φ t (ξ * t) :=
    h.continuous_dX.comp (by fun_prop : Continuous fun ξ : ℝ => (t, ξ * t))
  have out : ∀ ξ, R / (t / 2) < |ξ| → R < |ξ * t| := fun ξ hξ => ray_out (by linarith) (by linarith) hξ
  have i0 : Integrable fun ξ => H ξ * φ (t, ξ * t) :=
    integrable_of_box (C := K * B) (R := R / (t / 2)) (hH.mul cφ.measurable)
      (fun ξ _ => by rw [abs_mul]; exact mul_le_mul (hHb _) (hb _ _).1 (abs_nonneg _) hK)
      fun ξ hξ => by rw [(h0 t _ (.inr (out ξ hξ))).1, mul_zero]
  have i2 : Integrable fun ξ => H ξ * dT φ t (ξ * t) + Q ξ * dX φ t (ξ * t) := by
    refine integrable_of_box (C := K * B + K * B) (R := R / (t / 2))
      ((hH.mul cT.measurable).add (hQ.mul cX.measurable)) (fun ξ _ => ?_) fun ξ hξ => ?_
    · refine (abs_add_le _ _).trans (add_le_add ?_ ?_)
      · rw [abs_mul]; exact mul_le_mul (hHb _) (hb _ _).2.1 (abs_nonneg _) hK
      · rw [abs_mul]; exact mul_le_mul (hQb _) (hb _ _).2.2 (abs_nonneg _) hK
    · obtain ⟨-, h1, h2⟩ := h0 t _ (.inr (out ξ hξ))
      rw [h1, h2, mul_zero, mul_zero, add_zero]
  have key : (∫ ξ, (H ξ * φ (t, ξ * t) + (ξ * H ξ - Q ξ) * (t * dX φ t (ξ * t)))) =
      (∫ ξ, H ξ * φ (t, ξ * t)) + (t * ∫ ξ, H ξ * (dT φ t (ξ * t) + ξ * dX φ t (ξ * t))) -
        t * ∫ ξ, (H ξ * dT φ t (ξ * t) + Q ξ * dX φ t (ξ * t)) := by
    have i3 : Integrable fun ξ => H ξ * φ (t, ξ * t) + t * (H ξ * (dT φ t (ξ * t) + ξ * dX φ t (ξ * t))) :=
      i0.add (i1.const_mul t)
    rw [← integral_const_mul, ← integral_const_mul, ← integral_add i0 (i1.const_mul t),
      ← integral_sub i3 (i2.const_mul t)]
    exact integral_congr_ae (.of_forall fun ξ => by ring)
  rw [hp] at key
  have e := scale t ht fun x => H (x / t) * dT φ t x + Q (x / t) * dX φ t x
  simp only [mul_div_cancel_right₀ _ ht.ne'] at e
  rw [e]
  simp only [id_eq, one_mul]
  linarith

/-- The initial data: `α` up to `0`, `β` after it. -/
noncomputable def jumpInit (α β x : ℝ) : ℝ := if x ≤ 0 then α else β

theorem jumpInit_measurable (α β : ℝ) : Measurable (jumpInit α β) :=
  Measurable.ite measurableSet_Iic measurable_const measurable_const

/-- A function of `x / t` that is `α` far to the left and `β` far to the right tends to the jump as `t → 0+`. -/
theorem selfsimilar_limit {M α β : ℝ} (hα : ∀ ξ < -M, H ξ = α) (hβ : ∀ ξ > M, H ξ = β) {x : ℝ} (hx : x ≠ 0) :
    ∀ᶠ t in 𝓝[>] (0 : ℝ), H (x / t) = jumpInit α β x := by
  have inv := tendsto_inv_nhdsGT_zero (𝕜 := ℝ)
  unfold jumpInit
  rcases lt_or_gt_of_ne hx with h | h
  · filter_upwards [(inv.const_mul_atTop_of_neg h).eventually (eventually_lt_atBot (-M))] with t ht
    rw [if_pos h.le, div_eq_mul_inv, hα _ ht]
  · filter_upwards [(inv.const_mul_atTop h).eventually (eventually_gt_atTop M)] with t ht
    rw [if_neg (not_le.mpr h), div_eq_mul_inv, hβ _ ht]

/-- **The balance over all times.** The weak form of a self-similar solution is the production, summed over time. -/
theorem balance (h : IsTest φ) (hH : Measurable H) (hQ : Measurable Q) (hHb : ∀ ξ, |H ξ| ≤ K)
    (hQb : ∀ ξ, |Q ξ| ≤ K) {M α β : ℝ} (hα : ∀ ξ < -M, H ξ = α) (hβ : ∀ ξ > M, H ξ = β) {p : ℝ → ℝ}
    (hpi : IntegrableOn p (Ioi 0))
    (hp : ∀ t > 0, ∫ ξ, (H ξ * φ (t, ξ * t) + (ξ * H ξ - Q ξ) * (t * dX φ t (ξ * t))) = -p t) :
    (∫ t in Ioi (0 : ℝ), ∫ x, (H (x / t) * dT φ t x + Q (x / t) * dX φ t x)) +
      ∫ x, jumpInit α β x * φ (0, x) = ∫ t in Ioi (0 : ℝ), p t := by
  obtain ⟨R, hR, B, hB, hb, h0⟩ := h.box
  have hK : 0 ≤ K := (abs_nonneg _).trans (hHb 0)
  set m : ℝ → ℝ := fun s => ∫ x, H (x / s) * φ (s, x) with hmdef
  have mdiv : Measurable fun q : ℝ × ℝ => q.2 / q.1 := measurable_snd.div measurable_fst
  have iI : IntegrableOn (fun t => ∫ x, (H (x / t) * dT φ t x + Q (x / t) * dX φ t x)) (Ioi 0) :=
    (density_integrable h (E := fun t x => H (x / t)) (F := fun t x => Q (x / t)) (hH.comp mdiv) (hQ.comp mdiv)
      (fun _ _ => hHb _) fun _ _ => hQb _).integral_prod_left.integrableOn
  have cφ : ∀ s, Continuous fun x : ℝ => φ (s, x) := fun s =>
    h.smooth.continuous.comp (by fun_prop : Continuous fun x : ℝ => (s, x))
  have start : Tendsto m (𝓝[>] 0) (𝓝 (∫ x, jumpInit α β x * φ (0, x))) := by
    refine tendsto_integral_filter_of_dominated_convergence ((Icc (-R) R).indicator fun _ => K * B)
      (.of_forall fun s => ((hH.comp (measurable_id.div_const s)).mul (cφ s).measurable).aestronglyMeasurable)
      (.of_forall fun s => .of_forall fun x => ?_)
      ((integrable_indicator_iff measurableSet_Icc).mpr (integrableOn_const isCompact_Icc.measure_lt_top.ne)) ?_
    · by_cases hx : |x| ≤ R
      · rw [indicator_of_mem (show x ∈ Icc _ _ from abs_le.mp hx), Real.norm_eq_abs, abs_mul]
        exact mul_le_mul (hHb _) (hb _ _).1 (abs_nonneg _) hK
      · rw [(h0 s x (.inr (not_le.mp hx))).1, mul_zero, norm_zero]
        exact indicator_nonneg (fun _ _ => by positivity) _
    · filter_upwards [(measure_eq_zero_iff_ae_notMem.mp (Real.volume_singleton (a := 0)))] with x hx
      refine Tendsto.mul (tendsto_const_nhds.congr' ?_) ?_
      · filter_upwards [selfsimilar_limit hα hβ hx] with t ht using ht.symm
      · exact ((h.smooth.continuous.comp (by fun_prop : Continuous fun s : ℝ => (s, x))).tendsto 0).mono_left
          nhdsWithin_le_nhds
  have stop : Tendsto (Function.update m 0 (∫ x, jumpInit α β x * φ (0, x))) atTop (𝓝 0) := by
    refine tendsto_const_nhds.congr' ?_
    filter_upwards [eventually_gt_atTop R] with t ht
    rw [Function.update_of_ne (hR.trans ht).ne', hmdef]
    simp only [fun x => (h0 t x (.inl (ht.trans_le (le_abs_self t)))).1, mul_zero, integral_zero]
  have := integral_Ioi_of_hasDerivAt_of_tendsto
    (f' := fun t => (∫ x, (H (x / t) * dT φ t x + Q (x / t) * dX φ t x)) - p t)
    (continuousWithinAt_update_same.mpr (by rwa [Ici_diff_left])) (fun t ht => ?_) (iI.sub hpi) stop
  · rw [integral_sub iI hpi, Function.update_self] at this
    linarith
  · refine (balance_deriv h hH hQ hHb hQb ht (hp t ht)).congr_of_eventuallyEq ?_
    filter_upwards [Ioi_mem_nhds ht] with s hs
    rw [Function.update_of_ne (ne_of_gt hs)]

end balance

/-! ## The production of the fan and of the shock

`e` is a density and `q` its flux. -/

section production

variable {φ : ℝ × ℝ → ℝ} {e q : ℝ → ℝ}

/-- For `t > 0` there is an interval of rays outside which the test function vanishes at time `t`. -/
theorem IsTest.rays (h : IsTest φ) {t : ℝ} (ht : 0 < t) (m : ℝ) :
    ∃ N > m, 0 < N ∧ ∀ ξ, N ≤ |ξ| → φ (t, ξ * t) = 0 ∧ dX φ t (ξ * t) = 0 := by
  obtain ⟨R, hR, B, hB, hb, h0⟩ := h.box
  have hd : 0 < R / (t / 2) := by positivity
  refine ⟨max m (R / (t / 2)) + 1, by linarith [le_max_left m (R / (t / 2))],
    by linarith [le_max_right m (R / (t / 2))], fun ξ hξ => ?_⟩
  obtain ⟨h1, -, h2⟩ := h0 t (ξ * t) (.inr (ray_out (by linarith : 0 < t / 2) (by linarith)
    (by linarith [le_max_right m (R / (t / 2))])))
  exact ⟨h1, h2⟩

theorem IsTest.continuous_rays (h : IsTest φ) (t : ℝ) :
    (Continuous fun ξ : ℝ => φ (t, ξ * t)) ∧ Continuous fun ξ : ℝ => t * dX φ t (ξ * t) :=
  ⟨h.smooth.continuous.comp (by fun_prop : Continuous fun ξ : ℝ => (t, ξ * t)),
    continuous_const.mul (h.continuous_dX.comp (by fun_prop : Continuous fun ξ : ℝ => (t, ξ * t)))⟩

/-- The integral over all rays is one over `[-N, N]`. -/
theorem rays_integral {H Q : ℝ → ℝ} {t N : ℝ}
    (h0 : ∀ ξ, N ≤ |ξ| → φ (t, ξ * t) = 0 ∧ dX φ t (ξ * t) = 0) :
    ∫ ξ, (H ξ * φ (t, ξ * t) + (ξ * H ξ - Q ξ) * (t * dX φ t (ξ * t))) =
      ∫ ξ in (-N)..N, (H ξ * φ (t, ξ * t) + (ξ * H ξ - Q ξ) * (t * dX φ t (ξ * t))) := by
  refine (intervalIntegral.integral_eq_integral_of_support_subset fun ξ hξ => ?_).symm
  by_contra hn
  have : N ≤ |ξ| := by
    by_contra hc
    have := abs_lt.mp (not_le.mp hc)
    exact hn ⟨this.1, this.2.le⟩
  obtain ⟨h1, h2⟩ := h0 ξ this
  exact hξ (by simp only [h1, h2, mul_zero, add_zero])

/-- A constant state between two rays: only the two ends count. -/
theorem constant_piece (h : IsTest φ) (t c d x y : ℝ) :
    ∫ ξ in x..y, (c * φ (t, ξ * t) + (ξ * c - d) * (t * dX φ t (ξ * t))) =
      (y * c - d) * φ (t, y * t) - (x * c - d) * φ (t, x * t) := by
  obtain ⟨c1, c2⟩ := h.continuous_rays t
  refine intervalIntegral.integral_eq_sub_of_hasDerivAt (f := fun ξ => (ξ * c - d) * φ (t, ξ * t)) (fun ξ _ => ?_)
    (((continuous_const.mul c1).add
      (((continuous_id.mul continuous_const).sub continuous_const).mul c2)).intervalIntegrable _ _)
  simpa using (((hasDerivAt_id ξ).mul_const c).sub_const d).mul (h.across t ξ)

/-- **The shock.** The production at time `t` sits at the place of the shock. -/
theorem shock_production (h : IsTest φ) (a b s : ℝ) {t : ℝ} (ht : 0 < t) :
    ∫ ξ, (e (if ξ ≤ s then a else b) * φ (t, ξ * t) +
        (ξ * e (if ξ ≤ s then a else b) - q (if ξ ≤ s then a else b)) * (t * dX φ t (ξ * t))) =
      -(((q a - s * e a) - (q b - s * e b)) * φ (t, s * t)) := by
  obtain ⟨N, hN, N0, h0⟩ := h.rays ht |s|
  obtain ⟨n1, n2⟩ := abs_lt.mp hN
  obtain ⟨c1, c2⟩ := h.continuous_rays t
  have left : EqOn (fun ξ => e a * φ (t, ξ * t) + (ξ * e a - q a) * (t * dX φ t (ξ * t)))
      (fun ξ => e (if ξ ≤ s then a else b) * φ (t, ξ * t) +
        (ξ * e (if ξ ≤ s then a else b) - q (if ξ ≤ s then a else b)) * (t * dX φ t (ξ * t))) (uIoc (-N) s) :=
    fun ξ hξ => by
      rw [uIoc_of_le n1.le] at hξ
      simp only [if_pos hξ.2]
  have right : EqOn (fun ξ => e b * φ (t, ξ * t) + (ξ * e b - q b) * (t * dX φ t (ξ * t)))
      (fun ξ => e (if ξ ≤ s then a else b) * φ (t, ξ * t) +
        (ξ * e (if ξ ≤ s then a else b) - q (if ξ ≤ s then a else b)) * (t * dX φ t (ξ * t))) (uIoc s N) :=
    fun ξ hξ => by
      rw [uIoc_of_le n2.le] at hξ
      simp only [if_neg (not_le.mpr hξ.1)]
  have il : ∀ c d x y : ℝ, IntervalIntegrable
      (fun ξ => c * φ (t, ξ * t) + (ξ * c - d) * (t * dX φ t (ξ * t))) volume x y := fun c d x y =>
    ((continuous_const.mul c1).add
      (((continuous_id.mul continuous_const).sub continuous_const).mul c2)).intervalIntegrable _ _
  rw [rays_integral (H := fun ξ => e (if ξ ≤ s then a else b)) (Q := fun ξ => q (if ξ ≤ s then a else b)) h0,
    ← intervalIntegral.integral_add_adjacent_intervals ((il (e a) (q a) (-N) s).congr left)
      ((il (e b) (q b) s N).congr right),
    ← intervalIntegral.integral_congr_ae (.of_forall left), ← intervalIntegral.integral_congr_ae (.of_forall right),
    constant_piece h, constant_piece h, (h0 N (by rw [abs_of_pos N0])).1,
    (h0 (-N) (by rw [abs_neg, abs_of_pos N0])).1]
  ring

/-- **The fan.** It produces nothing, for a density and flux with `d/dξ (ξ e(ξ) - q(ξ)) = e(ξ)`, that is
`q' = ξ e'`, the condition for an entropy pair of Burgers' equation. -/
theorem fan_production (h : IsTest φ) {a b : ℝ} (hab : a ≤ b) (he : Continuous e) (hq : Continuous q)
    (hG : ∀ ξ, HasDerivAt (fun y => y * e y - q y) (e ξ) ξ) {t : ℝ} (ht : 0 < t) :
    ∫ ξ, (e (max a (min b ξ)) * φ (t, ξ * t) +
        (ξ * e (max a (min b ξ)) - q (max a (min b ξ))) * (t * dX φ t (ξ * t))) = 0 := by
  obtain ⟨N, -, N0, h0⟩ := h.rays ht 0
  obtain ⟨c1, c2⟩ := h.continuous_rays t
  have cU : Continuous fun ξ : ℝ => max a (min b ξ) := by fun_prop
  have ce := he.comp cU
  have cq := hq.comp cU
  simp only [Function.comp_def] at ce cq
  have ci : Continuous fun ξ : ℝ => e (max a (min b ξ)) * φ (t, ξ * t) +
      (ξ * e (max a (min b ξ)) - q (max a (min b ξ))) * (t * dX φ t (ξ * t)) :=
    (ce.mul c1).add (((continuous_id.mul ce).sub cq).mul c2)
  rw [rays_integral (H := fun ξ => e (max a (min b ξ))) (Q := fun ξ => q (max a (min b ξ))) h0,
    integral_eq_of_hasDerivAt_off_countable
      (fun ξ => (ξ * e (max a (min b ξ)) - q (max a (min b ξ))) * φ (t, ξ * t)) _ (s := {a, b})
      ((countable_singleton b).insert a) (((continuous_id.mul ce).sub cq).mul c1).continuousOn (fun ξ hξ => ?_)
      (ci.intervalIntegrable _ _)]
  · simp only [(h0 N (by rw [abs_of_pos N0])).1, (h0 (-N) (by rw [abs_neg, abs_of_pos N0])).1, mul_zero, sub_zero]
  · have hn := hξ.2
    simp only [mem_insert_iff, mem_singleton_iff, not_or] at hn
    refine HasDerivAt.mul ?_ (h.across t ξ)
    have const : ∀ c, (∀ᶠ y in 𝓝 ξ, max a (min b y) = c) →
        HasDerivAt (fun y => y * e (max a (min b y)) - q (max a (min b y))) (e (max a (min b ξ))) ξ := fun c hc => by
      rw [hc.self_of_nhds]
      have : HasDerivAt (fun y => y * e c - q c) (e c) ξ := by
        simpa using ((hasDerivAt_id ξ).mul_const (e c)).sub_const (q c)
      exact this.congr_of_eventuallyEq (hc.mono fun y hy => by simp only [hy])
    rcases lt_or_gt_of_ne hn.1 with h1 | h1
    · refine const a ?_
      filter_upwards [Iio_mem_nhds h1] with y hy
      exact max_eq_left ((min_le_right _ _).trans (le_of_lt hy))
    rcases lt_or_gt_of_ne hn.2 with h2 | h2
    · have mid : ∀ y ∈ Ioo a b, max a (min b y) = y := fun y hy => by rw [min_eq_right hy.2.le, max_eq_right hy.1.le]
      rw [mid ξ ⟨h1, h2⟩]
      refine (hG ξ).congr_of_eventuallyEq ?_
      filter_upwards [Ioo_mem_nhds h1 h2] with y hy
      simp only [mid y hy]
    · refine const b ?_
      filter_upwards [Ioi_mem_nhds h2] with y hy
      rw [min_eq_left (le_of_lt hy), max_eq_right hab]

/-- The weak form of the shock from `a` to `b`, for any density and flux: a multiple of the integral along the shock. -/
theorem shock_balance (h : IsTest φ) (a b : ℝ) (e q : ℝ → ℝ) :
    (∫ t in Ioi (0 : ℝ), ∫ x, (e (shock a b t x) * dT φ t x + q (shock a b t x) * dX φ t x)) +
      ∫ x, e (jumpInit a b x) * φ (0, x) =
    ((q a - (a + b) / 2 * e a) - (q b - (a + b) / 2 * e b)) * ∫ t in Ioi (0 : ℝ), φ (t, (a + b) / 2 * t) := by
  set s := (a + b) / 2 with hs
  have mU : Measurable fun ξ : ℝ => if ξ ≤ s then a else b :=
    Measurable.ite measurableSet_Iic measurable_const measurable_const
  have comp : ∀ f : ℝ → ℝ, (fun ξ : ℝ => f (if ξ ≤ s then a else b)) = fun ξ => if ξ ≤ s then f a else f b :=
    fun f => by ext ξ; split_ifs <;> rfl
  have mf : ∀ f : ℝ → ℝ, Measurable fun ξ : ℝ => f (if ξ ≤ s then a else b) := fun f => by
    rw [comp f]; exact Measurable.ite measurableSet_Iic measurable_const measurable_const
  obtain ⟨R, hR, B, hB, hb, h0⟩ := h.box
  have pi : Integrable fun t => φ (t, s * t) :=
    integrable_of_box (C := B) (R := R)
      (h.smooth.continuous.comp (by fun_prop : Continuous fun t : ℝ => (t, s * t))).measurable
      (fun t _ => (hb _ _).1) fun t ht => (h0 t _ (.inl ht)).1
  have := balance h (H := fun ξ => e (if ξ ≤ s then a else b)) (Q := fun ξ => q (if ξ ≤ s then a else b))
    (K := max (max |e a| |e b|) (max |q a| |q b|)) (M := |s|) (α := e a) (β := e b) (mf e) (mf q)
    (fun ξ => by simp only; split_ifs <;> simp) (fun ξ => by simp only; split_ifs <;> simp)
    (fun ξ hξ => by simp only [if_pos (hξ.le.trans (neg_abs_le s))])
    (fun ξ hξ => by simp only [if_neg (not_le.mpr ((le_abs_self s).trans_lt hξ))])
    ((pi.const_mul ((q a - s * e a) - (q b - s * e b))).integrableOn) (fun t ht => shock_production h a b s ht)
  rw [integral_const_mul] at this
  rw [← this]
  congr 1
  · refine setIntegral_congr_fun measurableSet_Ioi fun t ht => ?_
    have hU : ∀ x, shock a b t x = if x / t ≤ s then a else b := fun x => by
      unfold shock; simp only [div_le_iff₀ (show (0 : ℝ) < t from ht), hs]
    simp only [hU]
  · refine integral_congr_ae (.of_forall fun x => ?_)
    simp only [jumpInit]
    split_ifs <;> rfl

/-- The weak form of the fan is zero, for every density and flux with `d/dξ (ξ e(ξ) - q(ξ)) = e(ξ)`. -/
theorem fan_balance (h : IsTest φ) {a b : ℝ} (hab : a ≤ b) (he : Continuous e) (hq : Continuous q)
    (hG : ∀ ξ, HasDerivAt (fun y => y * e y - q y) (e ξ) ξ) :
    (∫ t in Ioi (0 : ℝ), ∫ x, (e (fan a b t x) * dT φ t x + q (fan a b t x) * dX φ t x)) +
      ∫ x, e (jumpInit a b x) * φ (0, x) = 0 := by
  have cU : Continuous fun ξ : ℝ => max a (min b ξ) := by fun_prop
  have hU : ∀ ξ : ℝ, max a (min b ξ) ∈ Icc a b := fun ξ => ⟨le_max_left _ _, max_le hab (min_le_left _ _)⟩
  obtain ⟨K1, k1⟩ := isCompact_Icc.exists_bound_of_continuousOn (s := Icc a b) he.continuousOn
  obtain ⟨K2, k2⟩ := isCompact_Icc.exists_bound_of_continuousOn (s := Icc a b) hq.continuousOn
  have := balance h (H := fun ξ => e (max a (min b ξ))) (Q := fun ξ => q (max a (min b ξ))) (K := max K1 K2)
    (M := max |a| |b|) (α := e a) (β := e b) (p := fun _ => 0) (he.comp cU).measurable (hq.comp cU).measurable
    (fun ξ => (k1 _ (hU ξ)).trans (le_max_left _ _)) (fun ξ => (k2 _ (hU ξ)).trans (le_max_right _ _))
    (fun ξ hξ => by
      have : ξ ≤ a := by linarith [neg_abs_le a, le_max_left |a| |b|]
      simp only [max_eq_left ((min_le_right b ξ).trans this)])
    (fun ξ hξ => by
      have : b ≤ ξ := by linarith [le_abs_self b, le_max_right |a| |b|]
      simp only [min_eq_left this, max_eq_right hab])
    integrableOn_zero (fun t ht => by rw [neg_zero]; exact fan_production h hab he hq hG ht)
  rw [integral_zero] at this
  refine Eq.trans ?_ this
  congr 1
  · refine setIntegral_congr_fun measurableSet_Ioi fun t ht => ?_
    simp only [fan, if_pos (show (0 : ℝ) < t from ht)]
  · refine integral_congr_ae (.of_forall fun x => ?_)
    simp only [jumpInit]
    split_ifs <;> rfl

end production

/-! ## The integrals in the definitions exist -/

/-- Kruzkov's flux, without the sign. -/
theorem kruzkov_flux (u k : ℝ) : Real.sign (u - k) * (u ^ 2 / 2 - k ^ 2 / 2) = |u - k| * ((u + k) / 2) := by
  rcases lt_trichotomy u k with h | h | h
  · rw [Real.sign_of_neg (by linarith), abs_of_neg (by linarith)]; ring
  · subst h; simp
  · rw [Real.sign_of_pos (by linarith), abs_of_pos (by linarith)]; ring

/-- At one time the integrand of the weak forms is integrable in `x`. -/
theorem density_slice {φ : ℝ × ℝ → ℝ} (h : IsTest φ) {E F : ℝ → ℝ} (hE : Measurable E) (hF : Measurable F) {K : ℝ}
    (hEb : ∀ x, |E x| ≤ K) (hFb : ∀ x, |F x| ≤ K) (t : ℝ) : Integrable fun x => E x * dT φ t x + F x * dX φ t x := by
  obtain ⟨R, -, B, hB, hb, h0⟩ := h.box
  have hK : 0 ≤ K := (abs_nonneg _).trans (hEb 0)
  have c : Continuous fun x : ℝ => (t, x) := by fun_prop
  refine integrable_of_box (C := K * B + K * B) (R := R)
    ((hE.mul (h.continuous_dT.comp c).measurable).add (hF.mul (h.continuous_dX.comp c).measurable)) (fun x _ => ?_)
    fun x hx => ?_
  · refine (abs_add_le _ _).trans (add_le_add ?_ ?_)
    · rw [abs_mul]; exact mul_le_mul (hEb _) (hb _ _).2.1 (abs_nonneg _) hK
    · rw [abs_mul]; exact mul_le_mul (hFb _) (hb _ _).2.2 (abs_nonneg _) hK
  · obtain ⟨-, h1, h2⟩ := h0 t x (.inr hx)
    simp only [h1, h2, mul_zero, add_zero]

theorem initial_diff_integrable {u : ℝ → ℝ → ℝ} {u0 : ℝ → ℝ} (hu : Measurable (Function.uncurry u)) (h0 : Measurable u0)
    {C : ℝ} (hC : ∀ t x, |u t x| ≤ C) (hC0 : ∀ x, |u0 x| ≤ C) (t x y : ℝ) :
    IntervalIntegrable (fun z => |u t z - u0 z|) volume x y := by
  have m : Measurable fun z => |u t z - u0 z| := ((hu.comp measurable_prodMk_left).sub h0).abs
  refine (intervalIntegrable_const (c := C + C)).mono_fun m.aestronglyMeasurable (.of_forall fun z => ?_)
  simp only [Real.norm_eq_abs, abs_abs]
  exact ((abs_sub _ _).trans (add_le_add (hC t z) (hC0 z))).trans (le_abs_self _)

/-- **Every integral in `IsEntropySolution` exists**: the integrand of the double integral over the plane, its integral
in `x` at every time, the integral in `t` of the latter, the initial term, and the distance to the initial data. -/
theorem IsEntropySolution.integrable {u : ℝ → ℝ → ℝ} {u0 : ℝ → ℝ} (h : IsEntropySolution u u0) (k : ℝ)
    {φ : ℝ × ℝ → ℝ} (hφ : IsTest φ) :
    Integrable (fun p : ℝ × ℝ => |u p.1 p.2 - k| * dT φ p.1 p.2 +
      Real.sign (u p.1 p.2 - k) * (u p.1 p.2 ^ 2 / 2 - k ^ 2 / 2) * dX φ p.1 p.2) ∧
    (∀ t, Integrable fun x => |u t x - k| * dT φ t x +
      Real.sign (u t x - k) * (u t x ^ 2 / 2 - k ^ 2 / 2) * dX φ t x) ∧
    IntegrableOn (fun t => ∫ x, (|u t x - k| * dT φ t x +
      Real.sign (u t x - k) * (u t x ^ 2 / 2 - k ^ 2 / 2) * dX φ t x)) (Ioi 0) ∧
    Integrable (fun x => |u0 x - k| * φ (0, x)) ∧
    ∀ t r, IntervalIntegrable (fun x => |u t x - u0 x|) volume (-r) r := by
  obtain ⟨C, hC, hC0⟩ := h.bounded
  simp only [kruzkov_flux]
  set D := C + |k| with hD
  have D0 : 0 ≤ D := add_nonneg ((abs_nonneg _).trans (hC 0 0)) (abs_nonneg _)
  have b1 : ∀ v, |v| ≤ C → |(|v - k|)| ≤ D + D * D := fun v hv => by
    rw [abs_abs]
    nlinarith [abs_sub v k, mul_nonneg D0 D0]
  have b2 : ∀ v, |v| ≤ C → |(|v - k| * ((v + k) / 2))| ≤ D + D * D := fun v hv => by
    rw [abs_mul, abs_abs, abs_div, abs_two]
    have h1 : |v - k| ≤ D := (abs_sub _ _).trans (by linarith)
    have h2 : |v + k| / 2 ≤ D := by linarith [abs_add_le v k, abs_nonneg (v + k)]
    linarith [mul_le_mul h1 h2 (by positivity) D0]
  have m1 := (h.measurable.sub_const k).abs
  have m2 := m1.mul ((h.measurable.add_const k).div_const 2)
  have pl := density_integrable hφ (E := fun t x => |u t x - k|) (F := fun t x => |u t x - k| * ((u t x + k) / 2))
    m1 m2 (fun t x => b1 _ (hC t x)) fun t x => b2 _ (hC t x)
  refine ⟨pl, fun t => ?_, pl.integral_prod_left.integrableOn, ?_, fun t r =>
    initial_diff_integrable h.measurable h.measurable_init hC hC0 t _ _⟩
  · exact density_slice hφ (m1.comp measurable_prodMk_left) (m2.comp measurable_prodMk_left)
      (fun x => b1 _ (hC t x)) (fun x => b2 _ (hC t x)) t
  · exact initial_integrable hφ (h.measurable_init.sub_const k).abs (fun x => b1 _ (hC0 x)) 0

/-- The same for `IsWeakSolution`. -/
theorem IsWeakSolution.integrable {u : ℝ → ℝ → ℝ} {u0 : ℝ → ℝ} (h : IsWeakSolution u u0) {φ : ℝ × ℝ → ℝ}
    (hφ : IsTest φ) :
    Integrable (fun p : ℝ × ℝ => u p.1 p.2 * dT φ p.1 p.2 + u p.1 p.2 ^ 2 / 2 * dX φ p.1 p.2) ∧
    (∀ t, Integrable fun x => u t x * dT φ t x + u t x ^ 2 / 2 * dX φ t x) ∧
    IntegrableOn (fun t => ∫ x, (u t x * dT φ t x + u t x ^ 2 / 2 * dX φ t x)) (Ioi 0) ∧
    Integrable (fun x => u0 x * φ (0, x)) ∧
    ∀ t r, IntervalIntegrable (fun x => |u t x - u0 x|) volume (-r) r := by
  obtain ⟨C, hC, hC0⟩ := h.bounded
  have C0 : 0 ≤ C := (abs_nonneg _).trans (hC 0 0)
  have b1 : ∀ v, |v| ≤ C → |v| ≤ C + C * C := fun v hv => by nlinarith
  have b2 : ∀ v, |v| ≤ C → |v ^ 2 / 2| ≤ C + C * C := fun v hv => by
    rw [abs_div, abs_two, abs_pow]
    nlinarith [abs_nonneg v]
  have m2 := (h.measurable.pow_const 2).div_const 2
  have pl := density_integrable hφ (E := u) (F := fun t x => u t x ^ 2 / 2) h.measurable m2
    (fun t x => b1 _ (hC t x)) fun t x => b2 _ (hC t x)
  refine ⟨pl, fun t => ?_, pl.integral_prod_left.integrableOn, ?_, fun t r =>
    initial_diff_integrable h.measurable h.measurable_init hC hC0 t _ _⟩
  · exact density_slice hφ (h.measurable.comp measurable_prodMk_left) (m2.comp measurable_prodMk_left)
      (fun x => b1 _ (hC t x)) (fun x => b2 _ (hC t x)) t
  · exact initial_integrable hφ h.measurable_init (fun x => b1 _ (hC0 x)) 0

/-! ## Moving the origin -/

theorem IsTest.shift {φ : ℝ × ℝ → ℝ} (h : IsTest φ) (x0 : ℝ) : IsTest fun p => φ (p.1, p.2 + x0) where
  smooth := h.smooth.comp (by fun_prop : ContDiff ℝ 1 fun p : ℝ × ℝ => (p.1, p.2 + x0))
  compact := by
    have := h.compact.comp_homeomorph (Homeomorph.addRight ((0, x0) : ℝ × ℝ))
    convert this using 2 with p
    exact congrArg φ (Prod.ext (add_zero _).symm rfl)

theorem dX_shift (φ : ℝ × ℝ → ℝ) (x0 t x : ℝ) : dX (fun p => φ (p.1, p.2 + x0)) t x = dX φ t (x + x0) :=
  deriv_comp_add_const (fun y => φ (t, y)) x0 x

theorem initial_shift {u : ℝ → ℝ → ℝ} {u0 : ℝ → ℝ} (hu : Measurable (Function.uncurry u)) (h0 : Measurable u0)
    (hb : ∃ C, (∀ t x, |u t x| ≤ C) ∧ ∀ x, |u0 x| ≤ C)
    (h : ∀ r : ℝ, Tendsto (fun t => ∫ x in (-r)..r, |u t x - u0 x|) (𝓝[>] 0) (𝓝 0)) (x0 r : ℝ) :
    Tendsto (fun t => ∫ x in (-r)..r, |u t (x - x0) - u0 (x - x0)|) (𝓝[>] 0) (𝓝 0) := by
  obtain ⟨C, hC, hC0⟩ := hb
  have := (h (|r| + |x0|)).abs
  rw [abs_zero] at this
  refine squeeze_zero_norm (fun t => ?_) this
  rw [intervalIntegral.integral_comp_sub_right (fun x => |u t x - u0 x|) x0, Real.norm_eq_abs]
  refine intervalIntegral.abs_integral_mono_interval (fun x hx => ?_) (.of_forall fun x => abs_nonneg _)
    (initial_diff_integrable hu h0 hC hC0 t _ _)
  rw [uIoc_of_le (by linarith [abs_nonneg r, abs_nonneg x0])]
  have := neg_abs_le r
  have := le_abs_self r
  have := neg_abs_le x0
  have := le_abs_self x0
  rcases mem_uIoc.mp hx with hx | hx
  · exact ⟨by linarith [hx.1], by linarith [hx.2]⟩
  · exact ⟨by linarith [hx.1], by linarith [hx.2]⟩

/-- The equation does not depend on the origin of `x`. -/
theorem IsEntropySolution.shift {u : ℝ → ℝ → ℝ} {u0 : ℝ → ℝ} (h : IsEntropySolution u u0) (x0 : ℝ) :
    IsEntropySolution (fun t x => u t (x - x0)) fun x => u0 (x - x0) where
  measurable := h.measurable.comp (measurable_fst.prodMk (measurable_snd.sub_const x0))
  measurable_init := h.measurable_init.comp (measurable_id.sub_const x0)
  bounded := h.bounded.imp fun _ hC => ⟨fun t x => hC.1 t _, fun x => hC.2 _⟩
  entropy k φ hφ pos := by
    have := h.entropy k _ (hφ.shift x0) fun p => pos _
    convert this using 2
    · refine setIntegral_congr_fun measurableSet_Ioi fun t _ => ?_
      simp only [dX_shift]
      symm
      rw [← integral_sub_right_eq_self _ x0]
      simp only [dT, sub_add_cancel]
    · symm
      rw [← integral_sub_right_eq_self _ x0]
      simp only [sub_add_cancel]
  initial := initial_shift h.measurable h.measurable_init h.bounded h.initial x0

theorem IsWeakSolution.shift {u : ℝ → ℝ → ℝ} {u0 : ℝ → ℝ} (h : IsWeakSolution u u0) (x0 : ℝ) :
    IsWeakSolution (fun t x => u t (x - x0)) fun x => u0 (x - x0) where
  measurable := h.measurable.comp (measurable_fst.prodMk (measurable_snd.sub_const x0))
  measurable_init := h.measurable_init.comp (measurable_id.sub_const x0)
  bounded := h.bounded.imp fun _ hC => ⟨fun t x => hC.1 t _, fun x => hC.2 _⟩
  weak φ hφ := by
    have := h.weak _ (hφ.shift x0)
    convert this using 2
    · refine setIntegral_congr_fun measurableSet_Ioi fun t _ => ?_
      simp only [dX_shift]
      symm
      rw [← integral_sub_right_eq_self _ x0]
      simp only [dT, sub_add_cancel]
    · symm
      rw [← integral_sub_right_eq_self _ x0]
      simp only [sub_add_cancel]
  initial := initial_shift h.measurable h.measurable_init h.bounded h.initial x0

/-! ## The initial data -/

theorem jumpInit_bound (α β x : ℝ) : |jumpInit α β x| ≤ max |α| |β| := by
  unfold jumpInit
  split_ifs
  · exact le_max_left _ _
  · exact le_max_right _ _

/-- A bounded function of `x / t` that is `α` far to the left and `β` far to the right takes up the jump in `L1`. -/
theorem selfsimilar_initial {u : ℝ → ℝ → ℝ} {H : ℝ → ℝ} {K M α β : ℝ} (hu : ∀ t > 0, ∀ x, u t x = H (x / t))
    (hH : Measurable H) (hHb : ∀ ξ, |H ξ| ≤ K) (hα : ∀ ξ < -M, H ξ = α) (hβ : ∀ ξ > M, H ξ = β) (r : ℝ) :
    Tendsto (fun t => ∫ x in (-r)..r, |u t x - jumpInit α β x|) (𝓝[>] 0) (𝓝 0) := by
  have lim : Tendsto (fun t => ∫ x in (-r)..r, |H (x / t) - jumpInit α β x|) (𝓝[>] 0)
      (𝓝 (∫ _ in (-r)..r, (0 : ℝ))) := by
    refine intervalIntegral.tendsto_integral_filter_of_dominated_convergence (fun _ => K + max |α| |β|)
      (.of_forall fun t =>
        ((hH.comp (measurable_id.div_const t)).sub (jumpInit_measurable α β)).abs.aestronglyMeasurable)
      (.of_forall fun t => .of_forall fun x _ => ?_) intervalIntegrable_const ?_
    · rw [Real.norm_eq_abs, abs_abs]
      exact (abs_sub _ _).trans (add_le_add (hHb _) (jumpInit_bound _ _ _))
    · filter_upwards [measure_eq_zero_iff_ae_notMem.mp (Real.volume_singleton (a := 0))] with x hx _
      refine tendsto_const_nhds.congr' ?_
      filter_upwards [selfsimilar_limit hα hβ hx] with t ht
      rw [ht, sub_self, abs_zero]
  rw [intervalIntegral.integral_zero] at lim
  refine lim.congr' ?_
  filter_upwards [self_mem_nhdsWithin] with t ht
  simp only [hu t ht]

/-! ## The shock -/

theorem shock_measurable (a b : ℝ) : Measurable (Function.uncurry (shock a b)) :=
  Measurable.ite (measurableSet_le measurable_snd (measurable_const.mul measurable_fst)) measurable_const
    measurable_const

theorem shock_bound (a b t x : ℝ) : |shock a b t x| ≤ max |a| |b| := by
  unfold shock
  split_ifs
  · exact le_max_left _ _
  · exact le_max_right _ _

theorem shock_initial (a b r : ℝ) :
    Tendsto (fun t => ∫ x in (-r)..r, |shock a b t x - jumpInit a b x|) (𝓝[>] 0) (𝓝 0) := by
  refine selfsimilar_initial (H := fun ξ => if ξ ≤ (a + b) / 2 then a else b) (K := max |a| |b|) (M := |(a + b) / 2|)
    (fun t ht x => ?_) (Measurable.ite measurableSet_Iic measurable_const measurable_const) (fun ξ => ?_)
    (fun ξ hξ => if_pos (hξ.le.trans (neg_abs_le _))) (fun ξ hξ => if_neg (not_le.mpr ((le_abs_self _).trans_lt hξ))) r
  · simp only [shock, div_le_iff₀ ht]
  · dsimp only
    split_ifs
    · exact le_max_left _ _
    · exact le_max_right _ _

/-- **The shock is a weak solution**, whatever the order of `a` and `b`. -/
theorem shock_isWeakSolution (a b : ℝ) : IsWeakSolution (shock a b) (jumpInit a b) where
  measurable := shock_measurable a b
  measurable_init := jumpInit_measurable a b
  bounded := ⟨_, shock_bound a b, jumpInit_bound a b⟩
  weak φ hφ := by
    rw [shock_balance hφ a b (fun v => v) fun v => v ^ 2 / 2]
    ring
  initial := shock_initial a b

/-- The left side of the entropy inequality for the shock. -/
theorem shock_entropy_eq {φ : ℝ × ℝ → ℝ} (hφ : IsTest φ) (a b k : ℝ) :
    (∫ t in Ioi (0 : ℝ), ∫ x, (|shock a b t x - k| * dT φ t x +
      Real.sign (shock a b t x - k) * (shock a b t x ^ 2 / 2 - k ^ 2 / 2) * dX φ t x)) +
        ∫ x, |jumpInit a b x - k| * φ (0, x) =
      (|a - k| * (k - b) + |b - k| * (a - k)) / 2 * ∫ t in Ioi (0 : ℝ), φ (t, (a + b) / 2 * t) := by
  simp only [kruzkov_flux]
  rw [shock_balance hφ a b (fun v => |v - k|) fun v => |v - k| * ((v + k) / 2)]
  ring

/-- **The shock from `a` down to `b ≤ a` is an entropy solution.** -/
theorem shock_isEntropySolution {a b : ℝ} (hab : b ≤ a) : IsEntropySolution (shock a b) (jumpInit a b) where
  measurable := shock_measurable a b
  measurable_init := jumpInit_measurable a b
  bounded := ⟨_, shock_bound a b, jumpInit_bound a b⟩
  entropy k φ hφ pos := by
    rw [shock_entropy_eq hφ]
    refine mul_nonneg (div_nonneg ?_ zero_le_two) (integral_nonneg fun t => pos _)
    rcases le_total k b with h | h
    · rw [abs_of_nonneg (by linarith), abs_of_nonneg (by linarith)]
      linarith
    rcases le_total a k with h' | h'
    · rw [abs_of_nonpos (by linarith), abs_of_nonpos (by linarith)]
      linarith
    · rw [abs_of_nonneg (by linarith), abs_of_nonpos (by linarith)]
      nlinarith [mul_nonneg (sub_nonneg.mpr h) (sub_nonneg.mpr h')]
  initial := shock_initial a b

/-- There is a test function `≥ 0` with a positive integral along a given ray `x = s t`, `t > 0`. -/
theorem exists_test_on_ray (s : ℝ) : ∃ φ : ℝ × ℝ → ℝ, IsTest φ ∧ (∀ p, 0 ≤ φ p) ∧
    0 < ∫ t in Ioi (0 : ℝ), φ (t, s * t) := by
  let f : ContDiffBump ((1, s) : ℝ × ℝ) := ⟨1, 2, one_pos, one_lt_two⟩
  have hf : IsTest f := ⟨f.contDiff, f.hasCompactSupport⟩
  have c : Continuous fun t : ℝ => f (t, s * t) := f.continuous.comp (by fun_prop)
  obtain ⟨R, -, B, -, hb, h0⟩ := hf.box
  have i : Integrable fun t : ℝ => f (t, s * t) :=
    integrable_of_box (C := B) (R := R) c.measurable (fun t _ => (hb _ _).1) fun t ht => (h0 t _ (.inl ht)).1
  refine ⟨f, hf, fun p => f.nonneg, ?_⟩
  rw [setIntegral_pos_iff_support_of_nonneg_ae (.of_forall fun t => f.nonneg) i.integrableOn]
  refine (c.isOpen_support.inter isOpen_Ioi).measure_pos volume ⟨1, ?_, mem_Ioi.mpr one_pos⟩
  have : f (1, s * 1) = 1 := f.one_of_mem_closedBall (by rw [mul_one]; exact Metric.mem_closedBall_self zero_le_one)
  rw [Function.mem_support, this]
  exact one_ne_zero

/-- **The expansion shock is a weak solution and not an entropy solution.** For `a < b` the inequality fails for
`k = (a + b) / 2`. -/
theorem expansion_shock_not_entropy {a b : ℝ} (hab : a < b) :
    IsWeakSolution (shock a b) (fun x => if x ≤ 0 then a else b) ∧
      ¬ IsEntropySolution (shock a b) (fun x => if x ≤ 0 then a else b) := by
  change IsWeakSolution (shock a b) (jumpInit a b) ∧ ¬ IsEntropySolution (shock a b) (jumpInit a b)
  refine ⟨shock_isWeakSolution a b, fun h => ?_⟩
  obtain ⟨φ, hφ, pos, hp⟩ := exists_test_on_ray ((a + b) / 2)
  have := h.entropy ((a + b) / 2) φ hφ pos
  rw [shock_entropy_eq hφ, abs_of_nonpos (by linarith), abs_of_nonneg (by linarith)] at this
  have neg : (-(a - (a + b) / 2) * ((a + b) / 2 - b) + (b - (a + b) / 2) * (a - (a + b) / 2)) / 2 < 0 := by
    nlinarith [mul_pos (sub_pos.mpr hab) (sub_pos.mpr hab)]
  exact absurd this (not_le.mpr (mul_neg_of_neg_of_pos neg hp))

/-! ## The fan -/

theorem clip_bound {a b : ℝ} (hab : a ≤ b) (ξ : ℝ) : |max a (min b ξ)| ≤ max |a| |b| :=
  abs_le_max_abs_abs (le_max_left _ _) (max_le hab (min_le_left _ _))

theorem fan_measurable (a b : ℝ) : Measurable (Function.uncurry (fan a b)) :=
  Measurable.ite (measurableSet_lt measurable_const measurable_fst)
    (measurable_const.max (measurable_const.min (measurable_snd.div measurable_fst)))
    (Measurable.ite (measurableSet_le measurable_snd measurable_const) measurable_const measurable_const)

theorem fan_bound {a b : ℝ} (hab : a ≤ b) (t x : ℝ) : |fan a b t x| ≤ max |a| |b| := by
  unfold fan
  split_ifs
  · exact clip_bound hab _
  · exact le_max_left _ _
  · exact le_max_right _ _

theorem fan_initial {a b : ℝ} (hab : a ≤ b) (r : ℝ) :
    Tendsto (fun t => ∫ x in (-r)..r, |fan a b t x - jumpInit a b x|) (𝓝[>] 0) (𝓝 0) := by
  refine selfsimilar_initial (H := fun ξ => max a (min b ξ)) (M := max |a| |b|)
    (fun t ht x => by simp only [fan, if_pos ht]) (by fun_prop) (clip_bound hab) (fun ξ hξ => ?_) (fun ξ hξ => ?_) r
  · have : ξ ≤ a := by linarith [neg_abs_le a, le_max_left |a| |b|]
    exact max_eq_left ((min_le_right b ξ).trans this)
  · have : b ≤ ξ := by linarith [le_abs_self b, le_max_right |a| |b|]
    simp only [min_eq_left this, max_eq_right hab]

/-- `|v - k|` and Kruzkov's flux are an entropy pair of Burgers' equation, also at `v = k`. -/
theorem kruzkov_pair (k ξ : ℝ) : HasDerivAt (fun y => y * |y - k| - |y - k| * ((y + k) / 2)) |ξ - k| ξ := by
  refine hasDerivAt_of_hasDerivAt_of_ne' (x := k) (g := fun y => |y - k|) (fun y hy => ?_)
    (Continuous.continuousAt (by fun_prop)) (Continuous.continuousAt (by fun_prop)) ξ
  have sq : HasDerivAt (fun z => (z - k) ^ 2 / 2) (y - k) y := by
    convert (((hasDerivAt_id y).sub_const k).pow 2).div_const 2 using 1
    simp
  change HasDerivAt _ |y - k| y
  rcases lt_or_gt_of_ne hy with h | h
  · rw [abs_of_neg (sub_neg.mpr h)]
    refine sq.neg.congr_of_eventuallyEq ?_
    filter_upwards [Iio_mem_nhds h] with z hz
    rw [abs_of_neg (sub_neg.mpr hz), Pi.neg_apply]
    ring
  · rw [abs_of_pos (sub_pos.mpr h)]
    refine sq.congr_of_eventuallyEq ?_
    filter_upwards [Ioi_mem_nhds h] with z hz
    rw [abs_of_pos (sub_pos.mpr hz)]
    ring

/-- **The fan from `a` up to `b ≥ a` is an entropy solution**, with equality in every entropy inequality. -/
theorem fan_isEntropySolution {a b : ℝ} (hab : a ≤ b) : IsEntropySolution (fan a b) (jumpInit a b) where
  measurable := fan_measurable a b
  measurable_init := jumpInit_measurable a b
  bounded := ⟨_, fan_bound hab, jumpInit_bound a b⟩
  entropy k φ hφ _ := by
    simp only [kruzkov_flux]
    exact (fan_balance hφ hab (e := fun v => |v - k|) (q := fun v => |v - k| * ((v + k) / 2)) (by fun_prop)
      (by fun_prop) (kruzkov_pair k)).ge
  initial := fan_initial hab

theorem fan_isWeakSolution {a b : ℝ} (hab : a ≤ b) : IsWeakSolution (fan a b) (jumpInit a b) where
  measurable := fan_measurable a b
  measurable_init := jumpInit_measurable a b
  bounded := ⟨_, fan_bound hab, jumpInit_bound a b⟩
  weak φ hφ := by
    refine fan_balance hφ hab (e := fun v => v) (q := fun v => v ^ 2 / 2) (by fun_prop) (by fun_prop) fun ξ => ?_
    convert ((hasDerivAt_id ξ).mul (hasDerivAt_id ξ)).sub (((hasDerivAt_id ξ).pow 2).div_const 2) using 1
    simp only [id_eq]
    norm_num
  initial := fan_initial hab

/-! ## The solution from one jump -/

/-- **Both solutions from one jump are entropy solutions**, for all real `a` and `b`. -/
theorem jumpSolution_isEntropySolution (a b : ℝ) :
    IsEntropySolution (jumpSolution a b) (fun x => if x ≤ 0 then a else b) := by
  rcases lt_or_ge a b with h | h
  · have : jumpSolution a b = fan a b := funext fun t => if_pos h
    rw [this]
    exact fan_isEntropySolution h.le
  · have : jumpSolution a b = shock a b := funext fun t => if_neg (not_lt.mpr h)
    rw [this]
    exact shock_isEntropySolution h

/-- The same with the jump at `x0`, as in `pyclaw_jump_bound`. -/
theorem jumpSolution_shift_isEntropySolution (a b x0 : ℝ) :
    IsEntropySolution (fun t x => jumpSolution a b t (x - x0)) (fun x => if x ≤ x0 then a else b) := by
  simpa only [sub_nonpos] using (jumpSolution_isEntropySolution a b).shift x0

/-- **The weak form holds with equality**, for test functions of any sign. -/
theorem jumpSolution_isWeakSolution (a b : ℝ) :
    IsWeakSolution (jumpSolution a b) (fun x => if x ≤ 0 then a else b) := by
  rcases lt_or_ge a b with h | h
  · have : jumpSolution a b = fan a b := funext fun t => if_pos h
    rw [this]
    exact fan_isWeakSolution h.le
  · have : jumpSolution a b = shock a b := funext fun t => if_neg (not_lt.mpr h)
    rw [this]
    exact shock_isWeakSolution a b

theorem jumpSolution_shift_isWeakSolution (a b x0 : ℝ) :
    IsWeakSolution (fun t x => jumpSolution a b t (x - x0)) (fun x => if x ≤ x0 then a else b) := by
  simpa only [sub_nonpos] using (jumpSolution_isWeakSolution a b).shift x0

/-! ## Axioms -/

#print axioms balance
#print axioms IsEntropySolution.integrable
#print axioms IsWeakSolution.integrable
#print axioms IsEntropySolution.shift
#print axioms IsWeakSolution.shift
#print axioms shock_isWeakSolution
#print axioms shock_isEntropySolution
#print axioms expansion_shock_not_entropy
#print axioms fan_isWeakSolution
#print axioms fan_isEntropySolution
#print axioms jumpSolution_isEntropySolution
#print axioms jumpSolution_shift_isEntropySolution
#print axioms jumpSolution_isWeakSolution
#print axioms jumpSolution_shift_isWeakSolution

end BurgersGodunov
