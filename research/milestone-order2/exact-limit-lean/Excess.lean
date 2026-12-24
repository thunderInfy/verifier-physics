import NotAbove

/-!
# Above the limit: how far a new cell can leave the range
-/

namespace OrderTwoLimit

open PhysVerify.Harten PhysVerify.BurgersOrder2

variable {α : Type*} [Field α] [LinearOrder α] [IsStrictOrderedRing α]
variable {N : ℕ}

/-- One interface: a coefficient `K` of at least 1 and at most the wave Courant number plus `P/8` moves the cell past
its neighbour by at most `(lam - (1 - P/8))^2 / (2 nu)`. -/
lemma overshoot {P ν lam K : α} (hν : 0 < ν) {u : ZMod N → α} (hu : ∀ j, ν * |u j| ≤ lam) (j : ZMod N)
    (h1 : 1 ≤ K) (h2 : K ≤ bCour ν u j + P / 8) :
    |(K - 1) * (u (j + 1) - u j)| ≤ (lam - (1 - P / 8)) ^ 2 / (2 * ν) := by
  have x := cell_bounds hν.le hu j
  have y := cell_bounds hν.le hu (j + 1)
  have ht : 2 * bCour ν u j + ν * |u (j + 1) - u j| ≤ 2 * lam := by
    rcases cour_cases hν.le u j with ⟨-, c⟩ | ⟨-, c⟩ <;>
      rcases abs_cases (u (j + 1) - u j) with ⟨a, -⟩ | ⟨a, -⟩ <;> rw [c, a] <;> linarith
  rw [abs_mul, abs_of_nonneg (sub_nonneg.mpr h1), le_div_iff₀ (by linarith)]
  obtain ⟨t, h⟩ : ∃ t, t = ν * |u (j + 1) - u j| := ⟨_, rfl⟩
  rw [← h] at ht
  have ht0 : 0 ≤ t := h ▸ mul_nonneg hν.le (abs_nonneg _)
  have hK : K - 1 ≤ lam - (1 - P / 8) - t / 2 := by linarith
  calc (K - 1) * |u (j + 1) - u j| * (2 * ν) = 2 * ((K - 1) * t) := by rw [h]; ring
    _ ≤ 2 * ((lam - (1 - P / 8) - t / 2) * t) := by linarith [mul_le_mul_of_nonneg_right hK ht0]
    _ ≤ (lam - (1 - P / 8)) ^ 2 := by linarith [sq_nonneg (lam - (1 - P / 8) - t)]

lemma extraStep_excess {φ : α → α} {P : α} (h : LimiterClass φ P) {ν lam : α} (hν : 0 < ν) (hl : lam ≤ 1)
    {u E : ZMod N → α} (hu : ∀ j, ν * |u j| ≤ lam) (hE : SmallExtra ν u E) (i : ZMod N) :
    min (u (i - 1)) (min (u i) (u (i + 1))) - (lam - (1 - P / 8)) ^ 2 / (2 * ν) ≤ extraStep φ ν u E i ∧
    extraStep φ ν u E i ≤ max (u (i - 1)) (max (u i) (u (i + 1))) + (lam - (1 - P / 8)) ^ 2 / (2 * ν) := by
  have hC := (coeffs_nonneg h hν.le hl hu hE i).1
  have hD := (coeffs_nonneg h hν.le hl hu hE (i - 1)).2
  have hB : 0 ≤ (lam - (1 - P / 8)) ^ 2 / (2 * ν) := by positivity
  by_cases hs : (burgersC φ ν u i + E i) + (burgersD φ ν u (i - 1) + E (i - 1)) ≤ 1
  · have := harten_max_principle u (fun j => burgersC φ ν u j + E j) (fun j => burgersD φ ν u j + E j) i hC hD hs
    exact ⟨by linarith [this.1, show extraStep φ ν u E i = hartenStep u _ _ i from rfl],
      by linarith [this.2, show extraStep φ ν u E i = hartenStep u _ _ i from rfl]⟩
  have m1 := min_le_left (u (i - 1)) (min (u i) (u (i + 1)))
  have m2 := (min_le_right (u (i - 1)) (min (u i) (u (i + 1)))).trans (min_le_right _ _)
  have M1 := le_max_left (u (i - 1)) (max (u i) (u (i + 1)))
  have M2 := (le_max_right (u i) (u (i + 1))).trans (le_max_right (u (i - 1)) _)
  rcases coeffs_cell h hν.le hl hu hE i with g | ⟨g0, g⟩ | ⟨g0, g⟩
  · exact absurd g hs
  · rw [g0, add_zero, not_le] at hs
    have k := abs_le.mp (overshoot hν hu i hs.le g)
    have e : extraStep φ ν u E i = u (i + 1) + (burgersC φ ν u i + E i - 1) * (u (i + 1) - u i) := by
      simp only [extraStep, hartenStep, g0]; ring
    rw [e]
    constructor <;> linarith [k.1, k.2]
  · rw [g0, zero_add, not_le] at hs
    have k := abs_le.mp (overshoot hν hu (i - 1) hs.le g)
    rw [sub_add_cancel] at k
    have e : extraStep φ ν u E i
        = u (i - 1) - (burgersD φ ν u (i - 1) + E (i - 1) - 1) * (u i - u (i - 1)) := by
      simp only [extraStep, hartenStep, g0]; ring
    rw [e]
    constructor <;> linarith [k.1, k.2]

/-- The excess bound, entropy fix off. -/
theorem excess {φ : α → α} {P : α} (h : LimiterClass φ P) {nu lam : α} (hnu : 0 < nu) (hl : lam ≤ 1)
    (u : ZMod N → α) (hu : ∀ j, nu * |u j| ≤ lam) (i : ZMod N) :
    min (u (i - 1)) (min (u i) (u (i + 1))) - (lam - (1 - P / 8)) ^ 2 / (2 * nu) ≤ burgersStep φ nu u i ∧
    burgersStep φ nu u i ≤ max (u (i - 1)) (max (u i) (u (i + 1))) + (lam - (1 - P / 8)) ^ 2 / (2 * nu) := by
  rw [burgersStep_extra φ (h.zero 0 le_rfl)]
  exact extraStep_excess h hnu hl hu (zero_small nu u) i

/-- The excess bound, entropy fix on. -/
theorem excess_fix {φ : α → α} {P : α} (h : LimiterClass φ P) {nu lam : α} (hnu : 0 < nu) (hl : lam ≤ 1)
    (u : ZMod N → α) (hu : ∀ j, nu * |u j| ≤ lam) (i : ZMod N) :
    min (u (i - 1)) (min (u i) (u (i + 1))) - (lam - (1 - P / 8)) ^ 2 / (2 * nu) ≤ burgersStepFix φ nu u i ∧
    burgersStepFix φ nu u i ≤ max (u (i - 1)) (max (u i) (u (i + 1))) + (lam - (1 - P / 8)) ^ 2 / (2 * nu) := by
  rw [burgersStepFix_extra φ (h.zero 0 le_rfl)]
  exact extraStep_excess h hnu hl hu (fixExtra_small hnu.le u) i

/-- The six cells on which minmod attains the excess bound at `nu = 9/10`. -/
def excessData : ZMod 6 → α := ![1, 1, 35 / 36, 5 / 36, 5 / 36, 5 / 36]

/-- Equality for minmod at `nu = lam = 9/10`: the cell 35/36 becomes 1 + 1/2880, the largest of its three old cells is
1, and 1/2880 is the bound. -/
theorem excess_attained :
    (∀ j, (9 / 10 : α) * |excessData j| ≤ 9 / 10) ∧
    max (excessData (2 - 1) : α) (max (excessData 2) (excessData (2 + 1))) = 1 ∧
    burgersStep minmod (9 / 10 : α) excessData 2 = 1 + 1 / 2880 ∧
    burgersStepFix minmod (9 / 10 : α) excessData 2 = 1 + 1 / 2880 ∧
    ((9 / 10 : α) - (1 - 1 / 8)) ^ 2 / (2 * (9 / 10)) = 1 / 2880 := by
  have i1 : (2 - 1 : ZMod 6) = 1 := rfl
  have i2 : (1 - 1 : ZMod 6) = 0 := rfl
  have i3 : (2 + 1 : ZMod 6) = 3 := rfl
  have i4 : (1 + 1 : ZMod 6) = 2 := rfl
  have u0 : (excessData 0 : α) = 1 := rfl
  have u1 : (excessData 1 : α) = 1 := rfl
  have u2 : (excessData 2 : α) = 35 / 36 := rfl
  have u3 : (excessData 3 : α) = 5 / 36 := rfl
  have hall : ∀ j, 0 ≤ (excessData j : α) ∧ (excessData j : α) ≤ 1 := by
    intro j
    have a : 0 ≤ (1 : α) ∧ (1 : α) ≤ 1 := ⟨zero_le_one, le_rfl⟩
    have b : 0 ≤ (35 / 36 : α) ∧ (35 / 36 : α) ≤ 1 := by constructor <;> norm_num
    have c : 0 ≤ (5 / 36 : α) ∧ (5 / 36 : α) ≤ 1 := by constructor <;> norm_num
    fin_cases j
    exacts [a, a, b, c, c, c]
  have p0 : minmod (0 : α) = 0 := by unfold minmod; norm_num
  have p1 : minmod (1 / 30 : α) = 1 / 30 := by unfold minmod; norm_num
  have r1 : ((35 / 36 - 1) / (5 / 36 - 35 / 36) : α) = 1 / 30 := by norm_num
  have s1 : (0 : α) < (1 + 35 / 36) / 2 := by norm_num
  have s2 : (0 : α) < (35 / 36 + 5 / 36) / 2 := by norm_num
  have main : burgersStep minmod (9 / 10 : α) excessData 2 = 1 + 1 / 2880 := by
    simp only [burgersStep, bCorr, bRatio, bSpeed, i1, i2, i3, i4, u0, u1, u2, u3, if_pos s1, if_pos s2,
      max_eq_left s1.le, min_eq_right s2.le, abs_of_pos s2, sub_self, zero_div, p0, r1, p1]
    norm_num
  refine ⟨fun j => ?_, ?_, main, ?_, by norm_num⟩
  · rw [abs_of_nonneg (hall j).1]
    linarith [(hall j).2]
  · rw [i1, i3, u1, u2, u3]
    norm_num
  · rw [fix_eq_of_nonneg _ _ _ fun j => (hall j).1]
    exact main

end OrderTwoLimit
