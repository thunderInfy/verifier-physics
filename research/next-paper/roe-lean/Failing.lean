import RoeProblem
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp

/-!
# The exact failing case at the CFL number 442853/500000

The data are those of section 9 of ROE_BOUND.md. Every square root is replaced by a rational bracket, and each bracket
is proved by squaring its ends.
-/

namespace OneStep

/-- A bracket for a square root, checked by squaring. -/
theorem root_bracket {a b x : ℝ} (hb : 0 ≤ b) (h1 : a ^ 2 ≤ x) (h2 : x ≤ b ^ 2) : a ≤ √x ∧ √x ≤ b :=
  ⟨Real.le_sqrt_of_sq_le h1, Real.sqrt_le_iff.2 ⟨hb, h2⟩⟩

theorem root1 : (1651629498404 / 10 ^ 12 : ℝ) ≤ √(68197 / 25000) ∧ √(68197 / 25000 : ℝ) ≤ 1651629498405 / 10 ^ 12 :=
  root_bracket (by norm_num) (by norm_num) (by norm_num)

theorem root3 : (5668527145 / 10 ^ 12 : ℝ) ≤ √(160661 / 5000000000) ∧
    √(160661 / 5000000000 : ℝ) ≤ 5668527146 / 10 ^ 12 :=
  root_bracket (by norm_num) (by norm_num) (by norm_num)

theorem root12 : (1365261879640 / 10 ^ 12 : ℝ) ≤ cRoe 1 (68197 / 25000) 1 ∧
    cRoe 1 (68197 / 25000) 1 ≤ 1365261879641 / 10 ^ 12 :=
  root_bracket (by norm_num) (by norm_num) (by norm_num)

theorem root23 : cRoe 1 1 (160661 / 5000000000) ≤ 1 :=
  Real.sqrt_le_iff.2 ⟨by norm_num, by norm_num⟩

/-- Left face: the smaller wave speed is slightly negative, and the flux is just above the left momentum. -/
theorem flux12 : p.F 1 (68197 / 25000, -173149 / 100000) (1, 116713 / 25000) < -1731488 / 1000000 := by
  obtain ⟨a1, a2⟩ := root1
  obtain ⟨c1, c2⟩ := root12
  rw [depth_flux]
  set u := uRoe (68197 / 25000) (-173149 / 100000) 1 (116713 / 25000) with hu
  set c := cRoe 1 (68197 / 25000) 1
  have hu' : u = (-173149 / 100000 / √(68197 / 25000) + 116713 / 25000) / (√(68197 / 25000) + 1) := by
    rw [hu, uRoe, Real.sqrt_one, div_one]
  set s := √(68197 / 25000 : ℝ)
  have hs : 0 < s := by linarith
  have e : -173149 / 100000 / s * s = -173149 / 100000 := div_mul_cancel₀ _ hs.ne'
  set r := -173149 / 100000 / s
  have r1 : -104835256 / 100000000 ≤ r := by
    by_contra h
    nlinarith
  have r2 : r ≤ -10483 / 10000 := by
    by_contra h
    nlinarith
  have hs1 : 0 < s + 1 := by linarith
  have u1 : 13652614 / 10000000 ≤ u := by
    rw [hu', le_div_iff₀ hs1]
    linarith
  have u2 : u ≤ 13654 / 10000 := by
    rw [hu', div_le_iff₀ hs1]
    linarith
  have hc : 0 < 2 * c := by linarith
  rw [min_eq_right (by linarith : (0 : ℝ) ≤ u + c), zero_mul, zero_div, add_zero]
  have hB : 0 ≤ -(-(116713 / 25000 - -173149 / 100000) + (u + c) * (1 - 68197 / 25000)) := by linarith
  have hB' : -(-(116713 / 25000 - -173149 / 100000) + (u + c) * (1 - 68197 / 25000)) ≤ 112 / 10 := by linarith
  have hw : 0 ≤ -min (u - c) 0 := by linarith [min_le_right (u - c) 0]
  have hw' : -min (u - c) 0 ≤ 48 / 10 ^ 8 := by
    rw [neg_le]
    exact le_min (by linarith) (by norm_num)
  have key : min (u - c) 0 * (-(116713 / 25000 - -173149 / 100000) + (u + c) * (1 - 68197 / 25000)) / (2 * c)
      < 2 / 10 ^ 6 := by
    rw [div_lt_iff₀ hc]
    have := mul_le_mul hw' hB' hB (by norm_num)
    linarith
  linarith

/-- Right face: both wave speeds are positive, so the flux is the momentum of the middle cell. -/
theorem flux23 : p.F 1 (1, 116713 / 25000) (160661 / 5000000000, -30357 / 200000000) = 116713 / 25000 := by
  obtain ⟨a1, a2⟩ := root3
  have c2 := root23
  have c1 : 0 ≤ cRoe 1 1 (160661 / 5000000000) := Real.sqrt_nonneg _
  rw [depth_flux]
  set u := uRoe 1 (116713 / 25000) (160661 / 5000000000) (-30357 / 200000000) with hu
  set c := cRoe 1 1 (160661 / 5000000000)
  have hu' : u = (116713 / 25000 + -30357 / 200000000 / √(160661 / 5000000000)) / (1 + √(160661 / 5000000000)) := by
    rw [hu, uRoe, Real.sqrt_one, div_one]
  set s := √(160661 / 5000000000 : ℝ)
  have hs : 0 < s := by linarith
  have e : -30357 / 200000000 / s * s = -30357 / 200000000 := div_mul_cancel₀ _ hs.ne'
  set r := -30357 / 200000000 / s
  have r1 : -1 ≤ r := by
    by_contra h
    nlinarith
  have u1 : 1 ≤ u := by
    rw [hu', le_div_iff₀ (by linarith)]
    linarith
  rw [min_eq_right (by linarith : (0 : ℝ) ≤ u + c), min_eq_right (by linarith : (0 : ℝ) ≤ u - c)]
  simp

/-- **The failing case.** From these three admissible cells, one step with CFL number at most 442853/500000 makes the
depth negative. -/
theorem failing : p.FailingCase (442853 / 500000) := by
  obtain ⟨a1, a2⟩ := root1
  obtain ⟨b1, b2⟩ := root3
  have wet12 : p.Pair 1 (68197 / 25000, -173149 / 100000) (1, 116713 / 25000) := by
    rw [pair_iff, one_mul, one_mul, Real.sqrt_one]
    linarith
  have wet23 : p.Pair 1 (1, 116713 / 25000) (160661 / 5000000000, -30357 / 200000000) := by
    rw [pair_iff, one_mul, one_mul, Real.sqrt_one]
    linarith
  have adm : p.Admissible 1 (68197 / 25000, -173149 / 100000) (1, 116713 / 25000)
      (160661 / 5000000000, -30357 / 200000000) :=
    ⟨(positive_iff _ _ _).2 (by norm_num), (positive_iff _ _ _).2 (by norm_num), (positive_iff _ _ _).2 (by norm_num),
      wet12, wet23⟩
  refine ⟨1, 46874986769 / 300000000000, _, _, _, adm, defined adm, by norm_num, ?_, ?_⟩
  · have hS : p.S 1 (68197 / 25000, -173149 / 100000) (1, 116713 / 25000)
        (160661 / 5000000000, -30357 / 200000000) ≤ 566852 / 100000 := by
      simp only [Problem.S, speed_eq, one_mul, Real.sqrt_one]
      refine max_le (max_le ?_ ?_) ?_
      · rw [abs_of_neg (by norm_num)]
        linarith
      · rw [abs_of_pos (by norm_num)]
        norm_num
      · rw [abs_of_neg (by norm_num)]
        linarith
    linarith
  · rw [step_eq, flux23]
    linarith [flux12]

#print axioms failing
end OneStep
