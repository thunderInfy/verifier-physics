import Mathlib.Data.Real.Sqrt
import Mathlib.Topology.Order.Compact
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Positivity

/-!
# The constant

`kappa2` is the largest value of `K t / 8` for `t` between 0 and 1. Here `t` is the root of the ratio of the two depths
at a face. `one_div_kappa2` encloses `1 / kappa2`, the largest CFL number of the theorem.
-/

namespace OneStep

noncomputable def K (t : ℝ) : ℝ := 9 + 5 * t ^ 2 - 2 * t ^ 3 - t ^ 2 * (1 + t) * (3 - t) / √((1 + t ^ 2) / 2)

/-- The supremum of `K t / 8` for `0 ≤ t ≤ 1`. It is attained: `kappa2_attained`. -/
noncomputable def kappa2 : ℝ := sSup ((fun t => K t / 8) '' Set.Icc 0 1)

theorem K_continuous : Continuous fun t => K t / 8 := by
  have h : ∀ t : ℝ, √((1 + t ^ 2) / 2) ≠ 0 := fun t => by positivity
  have h' : Continuous fun t : ℝ => √((1 + t ^ 2) / 2) := by fun_prop
  have h'' : Continuous fun t : ℝ => t ^ 2 * (1 + t) * (3 - t) := by fun_prop
  have h3 : Continuous fun t : ℝ => 9 + 5 * t ^ 2 - 2 * t ^ 3 := by fun_prop
  exact (h3.sub (h''.div₀ h' h)).div_const 8

/-- `kappa2` is a value of `K / 8` on `[0, 1]`, and no value there is larger. -/
theorem kappa2_attained : (∃ t ∈ Set.Icc (0 : ℝ) 1, K t / 8 = kappa2) ∧ ∀ t ∈ Set.Icc (0 : ℝ) 1, K t / 8 ≤ kappa2 := by
  have h := (isCompact_Icc (a := (0 : ℝ)) (b := 1)).image K_continuous
  exact ⟨h.sSup_mem ((Set.nonempty_Icc.2 zero_le_one).image _), fun t ht => le_csSup h.bddAbove ⟨t, ht, rfl⟩⟩

/-- `t = 1/7` gives more than 9/8, so the CFL number 8/9 is above the limit. -/
theorem nine_eighths_lt_kappa2 : 9 / 8 < kappa2 := by
  refine lt_of_lt_of_le ?_ (kappa2_attained.2 (1 / 7) (by norm_num))
  rw [K, show ((1 + (1 / 7 : ℝ) ^ 2) / 2) = (5 / 7) ^ 2 by norm_num, Real.sqrt_sq (by norm_num)]
  norm_num

/-- The tangent of `y ↦ 1/y^2` at `r` in another form: a lower bound on `1/c` by a polynomial in `c^2`. -/
theorem inv_root_ge {c r : ℝ} (hc : 0 < c) (hr : 0 < r) : r * (3 - r ^ 2 * c ^ 2) / 2 ≤ 1 / c := by
  rw [le_div_iff₀ hc]
  linarith [mul_nonneg (sq_nonneg (r * c - 1)) (by positivity : 0 ≤ r * c + 2)]

/-- `K` with a polynomial in place of the root. -/
theorem K_le {t r : ℝ} (h0 : 0 ≤ t) (h1 : t ≤ 1) (hr : 0 < r) :
    K t ≤ 9 + 5 * t ^ 2 - 2 * t ^ 3 - t ^ 2 * (1 + t) * (3 - t) * (r * (3 - r ^ 2 * ((1 + t ^ 2) / 2)) / 2) := by
  have h := inv_root_ge (c := √((1 + t ^ 2) / 2)) (by positivity) hr
  rw [Real.sq_sqrt (by positivity)] at h
  have h3 : 0 ≤ 3 - t := by linarith
  have := mul_le_mul_of_nonneg_left h (by positivity : 0 ≤ t ^ 2 * (1 + t) * (3 - t))
  rw [mul_one_div] at this
  rw [K]
  linarith

theorem kappa2_lt : kappa2 < 100000 / 88856 := by
  obtain ⟨⟨t, ⟨h0, h1⟩, e⟩, -⟩ := kappa2_attained
  rw [← e]
  rcases le_total t (1 / 2) with h | h
  · have k := K_le h0 h1 (by norm_num : (0 : ℝ) < 14043 / 10000)
    have t0 := h0
    have t1 : 0 ≤ 1 / 2 - t := by linarith
    linarith [t0, sq_nonneg (t-119/1000), mul_nonneg t0 (sq_nonneg (t-119/1000)),
      mul_nonneg (mul_nonneg t0 t1) (sq_nonneg (t-1191/10000)),
      mul_nonneg (mul_nonneg t1 (sq_nonneg (t-119/1000))) (sq_nonneg (t-119/1000)),
      mul_nonneg (mul_nonneg (sq_nonneg (t-1191/10000)) (sq_nonneg (t-1191/10000))) (sq_nonneg (t-1191/10000))]
  · have k := K_le h0 h1 (by norm_num : (0 : ℝ) < 6 / 5)
    have t0 : 0 ≤ t - 1 / 2 := by linarith
    have t1 : 0 ≤ 1 - t := by linarith
    linarith [t0, mul_nonneg (mul_nonneg t0 t0) t1, mul_nonneg (mul_nonneg t1 t1) t1,
      mul_nonneg (mul_nonneg (mul_nonneg t0 t0) t0) t1,
      mul_nonneg (mul_nonneg (mul_nonneg (mul_nonneg t0 t1) t1) t1) t1,
      mul_nonneg (mul_nonneg (mul_nonneg (mul_nonneg (mul_nonneg t0 t0) t0) t0) t1) t1]

theorem lt_kappa2 : 100000 / 88857 < kappa2 := by
  refine lt_of_lt_of_le ?_ (kappa2_attained.2 (119 / 1000) (by norm_num))
  have h : (71209 / 100000 : ℝ) ≤ √((1 + (119 / 1000) ^ 2) / 2) := Real.le_sqrt_of_sq_le (by norm_num)
  have := div_le_div_of_nonneg_left (by norm_num : (0 : ℝ) ≤ (119 / 1000) ^ 2 * (1 + 119 / 1000) * (3 - 119 / 1000))
    (by norm_num) h
  rw [K]
  norm_num at this ⊢
  linarith

/-- **The largest CFL number of the theorem**, to four digits. It is below 8/9 = 0.8889. -/
theorem one_div_kappa2 : 0.88856 < 1 / kappa2 ∧ 1 / kappa2 < 0.88857 ∧ 1 / kappa2 < 8 / 9 := by
  have k : 0 < kappa2 := by linarith [nine_eighths_lt_kappa2]
  refine ⟨?_, ?_, ?_⟩
  · rw [lt_div_iff₀ k]
    linarith [kappa2_lt]
  · rw [div_lt_iff₀ k]
    linarith [lt_kappa2]
  · rw [div_lt_iff₀ k]
    linarith [nine_eighths_lt_kappa2]

end OneStep
