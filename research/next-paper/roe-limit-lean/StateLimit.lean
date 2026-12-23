import MiddleCell

/-!
# The state-CFL limit of the depth is `1 / sup T`

The failing data near the end of the wet range, the two equivalences in terms of `T`, and the two rational bounds.
-/

namespace OneStep

/-! ## Failing data -/

/-- A linear function that is positive at 1 is positive at some `a` with `1 / 2 ≤ a < 1`. -/
theorem exists_near_one {A B : ℝ} (h : 0 < A + B) : ∃ a, 1 / 2 ≤ a ∧ a < 1 ∧ 0 < A + B * a := by
  have hd : 0 < A + B + |B| := by positivity
  obtain ⟨t, ht⟩ : ∃ t, t = (A + B) / (2 * (A + B + |B|)) := ⟨_, rfl⟩
  have h0 : 0 < t := ht ▸ by positivity
  have e : t * (A + B + |B|) = (A + B) / 2 := by
    rw [ht]
    field_simp
  have h1 : t ≤ 1 / 2 := by
    rw [ht, div_le_div_iff₀ (by linarith) two_pos]
    linarith [abs_nonneg B]
  have h2 := mul_le_mul_of_nonneg_left (le_abs_self B) h0.le
  exact ⟨1 - t, by linarith, by linarith, by linarith [mul_pos h0 h]⟩

/-- Depths `1, 1, r ^ 2` and velocities `-b - 2 r a, -b - 2 r a, -b + 2 a`: the Roe velocity at the right
face is `-b`. -/
theorem failing {c r : ℝ} (hc : 0 < c) (hr : 0 < r) (h : 1 < c * T r) : p.FailingCase c := by
  have hb := bRoe_pos r
  have hk := one_add_le hb (bRoe_sq r)
  have h' := not_le.1 (mt (mul_T_le hr).2 (not_le.2 h))
  obtain ⟨b, hbr⟩ : ∃ b, b = bRoe r := ⟨_, rfl⟩
  rw [← hbr] at hb hk h'
  obtain ⟨a, a0, a1, ha⟩ := exists_near_one (A := c * (b * (1 - r ^ 2)) - (1 + b)) (B := c * (2 * r * (1 + r)) - 2 * r)
    (by linarith)
  have ha0 : 0 < a := by linarith
  have hS : 0 < 1 + b + 2 * r * a := by positivity
  have hr2 : 0 < r ^ 2 := by positivity
  have hra : 0 < r * a := by positivity
  have adm : p.Admissible 1 (1, -b - 2 * r * a) (1, -b - 2 * r * a)
      (r ^ 2, r ^ 2 * (-b - 2 * r * a + 2 * a * (1 + r))) := by
    refine ⟨(positive_iff _ _ _).2 ⟨one_pos, one_pos⟩, (positive_iff _ _ _).2 ⟨one_pos, one_pos⟩,
      (positive_iff _ _ _).2 ⟨hr2, one_pos⟩, (pair_iff _ _ _ _ _).2 ?_, (pair_iff _ _ _ _ _).2 ?_⟩
    · rw [sub_self]
      positivity
    · rw [mul_div_cancel_left₀ _ hr2.ne', one_mul, one_mul, Real.sqrt_one, Real.sqrt_sq hr.le, div_one]
      linarith [mul_lt_mul_of_pos_right a1 (by linarith : 0 < 1 + r)]
  refine ⟨1, c / (1 + b + 2 * r * a), _, _, _, adm, defined adm, by positivity, ?_, ?_⟩
  · have s1 : p.speedAt 1 (1, -b - 2 * r * a) ≤ 1 + b + 2 * r * a := by
      rw [speed_eq, one_mul, Real.sqrt_one, div_one, abs_of_neg (by linarith)]
      linarith
    have s2 : p.speedAt 1 (r ^ 2, r ^ 2 * (-b - 2 * r * a + 2 * a * (1 + r))) ≤ 1 + b + 2 * r * a := by
      rw [speed_eq, mul_div_cancel_left₀ _ hr2.ne', one_mul, Real.sqrt_sq hr.le]
      have : |-b - 2 * r * a + 2 * a * (1 + r)| ≤ 1 + b + 2 * r * a - r := by
        rw [abs_le]
        constructor
        · linarith [mul_nonneg hr.le (sub_nonneg.2 a0)]
        · rcases le_total r 1 with h1 | h1
          · linarith [mul_nonneg (sub_nonneg.2 h1) (sub_nonneg.2 a1.le)]
          · linarith [mul_nonneg (sub_nonneg.2 h1) ha0.le]
      linarith
    calc _ ≤ c / (1 + b + 2 * r * a) * (1 + b + 2 * r * a) :=
          mul_le_mul_of_nonneg_left (max_le (max_le s1 s1) s2) (by positivity)
      _ = c := div_mul_cancel₀ _ hS.ne'
  · have f1 : p.F 1 (1, -b - 2 * r * a) (1, -b - 2 * r * a) = -b - 2 * r * a := by
      have := flux_right one_pos (-b - 2 * r * a) 0
      simpa [loss] using this
    have f2 := flux_right hr (-b - 2 * r * a) (2 * a * (1 + r))
    have ex : r * (2 * a * (1 + r)) / (1 + r) = 2 * r * a := by field_simp
    rw [ex, ← hbr, loss_left hb (by linarith)] at f2
    rw [step_eq, f1, f2, div_mul_eq_mul_div, sub_neg, lt_div_iff₀ hS]
    linarith

/-! ## The limit in terms of `T` -/

theorem lowerBound {c : ℝ} (hc0 : 0 < c) (hc : ∀ r, 0 < r → c * T r ≤ 1) : p.LowerBound c := by
  intro g lam U1 U2 U3 adm _ hlam hcfl
  refine middle_cell hc0 hc adm hlam (le_trans ?_ hcfl)
  exact mul_le_mul_of_nonneg_left ((le_max_right _ _).trans (le_max_left _ _)) hlam.le

theorem not_both {c : ℝ} (h1 : p.LowerBound c) (h2 : p.FailingCase c) : False := by
  obtain ⟨g, lam, U1, U2, U3, adm, d, hl, hS, neg⟩ := h2
  exact lt_asymm neg (h1 g lam U1 U2 U3 adm d hl hS)

/-- **The limit.** `c` is safe exactly when `c * T(r) ≤ 1` for all `r > 0`. -/
theorem lowerBound_iff {c : ℝ} (hc : 0 < c) : p.LowerBound c ↔ ∀ r, 0 < r → c * T r ≤ 1 :=
  ⟨fun h _ hr => not_lt.1 fun h1 => not_both h (failing hc hr h1), lowerBound hc⟩

theorem failingCase_iff {c : ℝ} (hc : 0 < c) : p.FailingCase c ↔ ∃ r, 0 < r ∧ 1 < c * T r := by
  refine ⟨fun h => ?_, fun ⟨r, hr, h⟩ => failing hc hr h⟩
  by_contra hn
  exact not_both (lowerBound hc fun r hr => not_lt.1 fun h1 => hn ⟨r, hr, h1⟩) h

/-! ## Two rational bounds -/

theorem safe_177_200 : p.LowerBound (177 / 200) := by
  refine lowerBound (by norm_num) fun r hr => (mul_T_le hr).2 ?_
  have hb : (47 + 79 * r) / 130 ≤ bRoe r := by
    refine le_of_sq_le_sq ?_ (bRoe_pos r).le
    linarith [bRoe_sq r, sq_nonneg (79 - 47 * r)]
  have h1 := mul_le_mul_of_nonneg_left hb (by positivity : 0 ≤ 23 + 177 * r ^ 2)
  have h2 : 0 < (139830 * r + 98412) * (10 * r - 17) ^ 2 + 84621 * (10 * r - 17) + 78489 := by
    linarith [mul_nonneg hr.le (sq_nonneg (10 * r - 17)), sq_nonneg (10 * r - 17), sq_nonneg (2 * (10 * r - 17) + 1)]
  linarith

theorem fails_886_1000 : p.FailingCase (886 / 1000) := by
  refine failing (by norm_num) (by norm_num : (0 : ℝ) < 79 / 47) ?_
  rw [T_79_47]
  norm_num

#print axioms lowerBound_iff
#print axioms failingCase_iff
#print axioms safe_177_200
#print axioms fails_886_1000
end OneStep
