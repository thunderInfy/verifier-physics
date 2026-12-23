import Hh2Flux

/-!
# The maximum, the absolute value and the branches, once

For a wave of speed `l` with gap `d` and `q` of the second fix, `m = (q - l)/2` is `-l`, `0` or `(d - l)^2/(4 d)`.
`half_fix2` says so without `max`, `|·|` or a quotient; the modules of the cases use only this form. The rest are the
facts about `m` and about the letters that several cases share.
-/

namespace OneStep

/-- `d = max(0, x, y)`. -/
def Gap (d x y : ℝ) : Prop := 0 ≤ d ∧ x ≤ d ∧ y ≤ d ∧ (d = 0 ∨ d = x ∨ d = y)

/-- `m = (q - l)/2`: the wave runs to the left, or to the right, or it is fixed. -/
def Half (m l d : ℝ) : Prop :=
  (l ≤ -d ∧ m = -l) ∨ (d ≤ l ∧ m = 0) ∨ (-d < l ∧ l < d ∧ 4 * d * m = (d - l) ^ 2)

theorem gap_spec (l p q : ℝ) : Gap (gap l p q) (l - p) (q - l) := by
  refine ⟨gap_nonneg _ _ _, (le_max_right _ _).trans (le_max_left _ _), le_max_right _ _, ?_⟩
  unfold gap
  rcases max_choice (max 0 (l - p)) (q - l) with h | h
  · rw [h]
    rcases max_choice 0 (l - p) with k | k
    · exact .inl k
    · exact .inr (.inl k)
  · exact .inr (.inr h)

theorem half_fix2 (l p q : ℝ) : Half ((fix2 l p q - l) / 2) l (gap l p q) := by
  have h0 := gap_nonneg l p q
  unfold fix2
  generalize gap l p q = d at *
  split_ifs with h
  · rcases le_total 0 l with k | k
    · rw [abs_of_nonneg k] at *
      exact .inr (.inl ⟨h, by ring⟩)
    · rw [abs_of_nonpos k] at *
      exact .inl ⟨by linarith, by ring⟩
  · obtain ⟨h1, h2⟩ := abs_lt.1 (not_le.1 h)
    have hd : 0 < d := by linarith
    exact .inr (.inr ⟨h1, h2, by field_simp; ring⟩)

theorem Half.nonneg {m l d : ℝ} (h : Half m l d) (hd : 0 ≤ d) : 0 ≤ m := by
  rcases h with ⟨h, rfl⟩ | ⟨_, rfl⟩ | ⟨h1, h2, h⟩
  · linarith
  · exact le_rfl
  · have : 0 < 4 * d := by linarith
    exact nonneg_of_mul_nonneg_right (h ▸ sq_nonneg _) this

theorem Half.neg_le {m l d : ℝ} (h : Half m l d) (hd : 0 ≤ d) : -l ≤ m := by
  rcases h with ⟨_, rfl⟩ | ⟨h, rfl⟩ | ⟨h1, h2, h⟩
  · exact le_rfl
  · linarith
  · have : 0 < 4 * d := by linarith
    have : 0 ≤ m + l := nonneg_of_mul_nonneg_right (by linarith [sq_nonneg (d + l)] : 0 ≤ 4 * d * (m + l)) this
    linarith

/-- A fixed wave has `m ≤ (d - l)/2`. -/
theorem fixed_le {m l d : ℝ} (h1 : -d < l) (h2 : l < d) (h : 4 * d * m = (d - l) ^ 2) : m ≤ (d - l) / 2 := by
  have : 0 < 4 * d := by linarith
  refine le_of_mul_le_mul_left ?_ this
  have := mul_nonneg (by linarith : 0 ≤ d - l) (by linarith : 0 ≤ d + l)
  linarith

/-- The mean wave speed `c` when the right cell is the shallower one. -/
theorem shallow_facts {t c : ℝ} (ht : 0 < t) (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2) (h : t ≤ 1) :
    0 ≤ 1 - t ∧ 0 ≤ c - t ∧ 0 ≤ 1 - c ∧ 0 ≤ 2 * c - 1 - t := by
  refine ⟨by linarith, ?_, ?_, ?_⟩ <;> by_contra! k <;> nlinarith [sq_nonneg (1 - t)]

/-- The mean wave speed `c` when the right cell is the deeper one. -/
theorem deep_facts {t c : ℝ} (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2) (h : 1 ≤ t) :
    0 ≤ t - 1 ∧ 0 ≤ t - c ∧ 0 ≤ c - 1 ∧ 0 ≤ 2 * c - 1 - t := by
  refine ⟨by linarith, ?_, ?_, ?_⟩ <;> by_contra! k <;> nlinarith [sq_nonneg (1 - t)]

end OneStep
