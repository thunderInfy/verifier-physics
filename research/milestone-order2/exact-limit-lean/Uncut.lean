import ClassLimit
import Mathlib.Tactic.FinCases

/-!
# Limiters that are not cut at `r <= 0`: without the entropy fix, no Courant number is safe

`LimiterClass` asks for `phi(r) = 0` at `r <= 0`. PyClaw's Python limiter table has formulas without that cut, entries 7
and 8. Here `phi` is any function with `phi(r0) > 0` at one ratio `r0 < -1`, and the entropy fix is off. The jump
`-m -> m` has speed 0, so it carries no wave and no correction, and the correction at the next interface pushes the cell
`m` above the old maximum, at every Courant number in `(0, 1]`.
-/

namespace OrderTwoLimit

open PhysVerify.Harten PhysVerify.BurgersOrder2

variable {α : Type*} [Field α] [LinearOrder α]

/-- `[-m, -m, m, b, b]` with `b = m + 2 m/r0`, so that the ratio at the jump `m -> b` is `r0`. -/
def uncutData (m r0 : α) : ZMod 5 → α := ![-m, -m, m, m + 2 * m / r0, m + 2 * m / r0]

/-- The three cells `[-m, m, 0]`. -/
def threeCells (m : α) : ZMod 3 → α := ![-m, m, 0]

/-- Entry 7 of PyClaw's Python limiter table, van Albada's formula at every `r`. -/
def entry7 (r : α) : α := (r ^ 2 + r) / (1 + r ^ 2)

/-- Entry 8 of PyClaw's Python limiter table. -/
def entry8 (r : α) : α := 1 / 2 * (1 + r) * (1 - |1 - r| ^ 3 / (1 + |r| ^ 3))

variable [IsStrictOrderedRing α]

/-! ### The five cells -/

/-- Cells 1 and 2 after one step, for any `phi`: the first does not move, the second gains a multiple of `phi(r0)`. -/
theorem uncut_cells (φ : α → α) {ν m r0 : α} (hm : 0 < m) (hr : r0 < -1) :
    classStep φ false ν (uncutData m r0) 1 = -m ∧
    classStep φ false ν (uncutData m r0) 2 =
      m + ν * (m + m / r0) * (1 - ν * (m + m / r0)) * (m / -r0) * φ r0 := by
  obtain ⟨u, hu⟩ : ∃ u, u = uncutData m r0 := ⟨_, rfl⟩
  obtain ⟨b, hb⟩ : ∃ b, b = m + 2 * m / r0 := ⟨_, rfl⟩
  rw [← hu]
  unfold uncutData at hu
  rw [← hb] at hu
  have hr0 : r0 ≠ 0 := by linarith
  have i1 : (1 - 1 : ZMod 5) = 0 := rfl
  have i2 : (0 + 1 : ZMod 5) = 1 := rfl
  have i3 : (1 + 1 : ZMod 5) = 2 := rfl
  have i4 : (2 - 1 : ZMod 5) = 1 := rfl
  have i5 : (2 + 1 : ZMod 5) = 3 := rfl
  have u0 : u 0 = -m := by rw [hu]; rfl
  have u1 : u 1 = -m := by rw [hu]; rfl
  have u2 : u 2 = m := by rw [hu]; rfl
  have u3 : u 3 = b := by rw [hu]; rfl
  have hs : (m + b) / 2 = m + m / r0 := by rw [hb]; ring
  have hs0 : 0 < m + m / r0 := by
    have : m + m / r0 = m * (r0 + 1) / r0 := by field_simp
    rw [this]
    exact div_pos_of_neg_of_neg (mul_neg_of_pos_of_neg hm (by linarith)) (by linarith)
  have hd : b - m = 2 * m / r0 := by rw [hb]; ring
  have hq : (m - -m) / (2 * m / r0) = r0 := by
    have := hm.ne'
    field_simp
    ring
  have hz : (-m + m) / 2 = 0 := by ring
  constructor
  · change burgersStep φ ν u 1 = _
    simp only [burgersStep, bCorr, bSpeed, i1, i2, i3, u0, u1, u2, hz, sub_self, min_self, abs_zero, mul_zero,
      zero_mul, zero_div, add_zero, sub_zero]
  · change burgersStep φ ν u 2 = _
    simp only [burgersStep, bCorr, bRatio, bSpeed, i3, i4, i5, u1, u2, u3, hz, hs, hd, if_pos hs0, hq, max_self,
      min_eq_right hs0.le, abs_of_pos hs0, abs_zero, mul_zero, zero_mul, zero_div, add_zero, sub_zero]
    rw [div_neg]
    ring

omit [IsStrictOrderedRing α] in
lemma tv_five (v : ZMod 5 → α) :
    TV v = |v 1 - v 0| + |v 2 - v 1| + |v 3 - v 2| + |v 4 - v 3| + |v 0 - v 4| :=
  Fin.sum_univ_five (M := α) (fun i : ZMod 5 => |v (i + 1) - v i|)

/-- Headline. Entropy fix off, any function `phi` with `phi(r0) > 0` at one `r0 < -1`: at every mesh ratio and every
Courant number in `(0, 1]` these five cells break the range and the total variation. -/
theorem uncut_fails {φ : α → α} {r0 nu lam : α} (hr : r0 < -1) (hφ : 0 < φ r0) (hnu : 0 < nu) (h0 : 0 < lam)
    (h1 : lam ≤ 1) :
    (∀ j, nu * |uncutData (lam / nu) r0 j| ≤ lam) ∧
    ¬ InRange (uncutData (lam / nu) r0) (classStep φ false nu (uncutData (lam / nu) r0)) ∧
    ¬ TV (classStep φ false nu (uncutData (lam / nu) r0)) ≤ TV (uncutData (lam / nu) r0) := by
  obtain ⟨m, hm⟩ : ∃ m, m = lam / nu := ⟨_, rfl⟩
  rw [← hm]
  have hm0 : 0 < m := hm ▸ div_pos h0 hnu
  have hml : nu * m = lam := by rw [hm]; field_simp
  obtain ⟨c1, c2⟩ := uncut_cells φ (ν := nu) hm0 hr
  obtain ⟨v, hv⟩ : ∃ v, v = classStep φ false nu (uncutData m r0) := ⟨_, rfl⟩
  rw [← hv] at c1 c2 ⊢
  -- `b = m + 2 t` with `-m < t < 0`
  obtain ⟨t, ht⟩ : ∃ t, t = m / r0 := ⟨_, rfl⟩
  have hr0 : r0 < 0 := by linarith
  have htr : t * r0 = m := by rw [ht]; exact div_mul_cancel₀ _ hr0.ne
  have ht0 : t < 0 := ht ▸ div_neg_of_pos_of_neg hm0 hr0
  have htm : 0 < m + t := by nlinarith
  have hb : m + 2 * m / r0 = m + 2 * t := by rw [ht]; ring
  have hgt : m < v 2 := by
    rw [c2, ← ht, div_neg, ← ht]
    have a : 0 < nu * (m + t) := mul_pos hnu htm
    have b : 0 < 1 - nu * (m + t) := by nlinarith
    have := mul_pos (mul_pos (mul_pos a b) (neg_pos.mpr ht0)) hφ
    linarith
  obtain ⟨u, hu⟩ : ∃ u, u = uncutData m r0 := ⟨_, rfl⟩
  rw [← hu]
  unfold uncutData at hu
  rw [hb] at hu
  have u0 : u 0 = -m := by rw [hu]; rfl
  have u1 : u 1 = -m := by rw [hu]; rfl
  have u2 : u 2 = m := by rw [hu]; rfl
  have u3 : u 3 = m + 2 * t := by rw [hu]; rfl
  have u4 : u 4 = m + 2 * t := by rw [hu]; rfl
  refine ⟨fun j => ?_, fun h => ?_, ?_⟩
  · rw [← hml]
    refine mul_le_mul_of_nonneg_left (abs_le.mpr ?_) hnu.le
    have : u j = -m ∨ u j = m ∨ u j = m + 2 * t := by
      fin_cases j
      exacts [.inl u0, .inl u1, .inr (.inl u2), .inr (.inr u3), .inr (.inr u4)]
    rcases this with e | e | e <;> rw [e] <;> constructor <;> linarith
  · have k := (h 2).2
    change v 2 ≤ max (u 1) (max (u 2) (u 3)) at k
    rw [u1, u2, u3, max_eq_left (by linarith : m + 2 * t ≤ m), max_eq_right (by linarith : -m ≤ m)] at k
    exact absurd k (not_le.mpr hgt)
  · rw [not_le, tv_five u, tv_five v, u0, u1, u2, u3, u4, sub_self, sub_self, abs_zero,
      abs_of_pos (by linarith : 0 < m - -m), abs_of_neg (by linarith : m + 2 * t - m < 0),
      abs_of_neg (by linarith : -m - (m + 2 * t) < 0)]
    linarith [le_abs_self (v 2 - v 1), neg_abs_le (v 3 - v 2), neg_abs_le (v 4 - v 3), neg_abs_le (v 0 - v 4),
      neg_abs_le (v 1 - v 0)]

/-- The range: no `lam > 0` is a safe Courant number. -/
theorem uncut_no_range_limit {φ : α → α} {r0 lam : α} (hr : r0 < -1) (hφ : 0 < φ r0) (h0 : 0 < lam) :
    ¬ ∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep φ false nu u) := by
  intro h
  obtain ⟨a, b, -⟩ := uncut_fails hr hφ one_pos (lt_min h0 one_pos) (min_le_right lam 1)
  exact b (h 5 1 _ one_pos fun j => (a j).trans (min_le_left _ _))

/-- The total variation: no `lam > 0` is a safe Courant number. -/
theorem uncut_no_tv_limit {φ : α → α} {r0 lam : α} (hr : r0 < -1) (hφ : 0 < φ r0) (h0 : 0 < lam) :
    ¬ ∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep φ false nu u) ≤ TV u := by
  intro h
  obtain ⟨a, -, b⟩ := uncut_fails hr hφ one_pos (lt_min h0 one_pos) (min_le_right lam 1)
  exact b (h 5 1 _ one_pos fun j => (a j).trans (min_le_left _ _))

/-! ### Three cells -/

/-- One step takes `[-m, m, 0]` to `[-m - e, m + e, 0]`, for any `phi`. -/
theorem uncut_three (φ : α → α) (ν : α) {m e : α} (hm : 0 < m) (he : e = ν * m ^ 2 * (2 - ν * m) * φ (-2) / 8) :
    classStep φ false ν (threeCells m) = threeCells (m + e) := by
  obtain ⟨u, hu⟩ : ∃ u, u = threeCells m := ⟨_, rfl⟩
  rw [← hu]
  have u0 : u 0 = -m := by rw [hu]; rfl
  have u1 : u 1 = m := by rw [hu]; rfl
  have u2 : u 2 = 0 := by rw [hu]; rfl
  have i1 : (0 - 1 : ZMod 3) = 2 := rfl
  have i2 : (0 + 1 : ZMod 3) = 1 := rfl
  have i3 : (1 - 1 : ZMod 3) = 0 := rfl
  have i4 : (1 + 1 : ZMod 3) = 2 := rfl
  have i5 : (2 - 1 : ZMod 3) = 1 := rfl
  have i6 : (2 + 1 : ZMod 3) = 0 := rfl
  have hz : (-m + m) / 2 = 0 := by ring
  have hp : 0 < (m + 0) / 2 := by linarith
  have hn : (0 + -m) / 2 < 0 := by linarith
  have q1 : (m - -m) / (0 - m) = -2 := by rw [div_eq_iff (by linarith)]; ring
  have q2 : (m - -m) / (-m - 0) = -2 := by rw [div_eq_iff (by linarith)]; ring
  funext i
  change burgersStep φ ν u i = _
  fin_cases i
  · change burgersStep φ ν u 0 = -(m + e)
    simp only [burgersStep, bCorr, bRatio, bSpeed, i1, i2, i6, u0, u1, u2, hz, if_neg (not_lt.mpr hn.le), q2,
      min_self, max_eq_right hn.le, abs_of_neg hn, abs_zero, mul_zero, zero_mul, zero_div]
    rw [he]; ring
  · change burgersStep φ ν u 1 = m + e
    simp only [burgersStep, bCorr, bRatio, bSpeed, i2, i3, i4, u0, u1, u2, hz, if_pos hp, q1, max_self,
      min_eq_right hp.le, abs_of_pos hp, abs_zero, mul_zero, zero_mul, zero_div]
    rw [he]; ring
  · change burgersStep φ ν u 2 = 0
    simp only [burgersStep, bCorr, bRatio, bSpeed, i2, i3, i4, i5, i6, u0, u1, u2, if_pos hp, if_neg (not_lt.mpr hn.le),
      q1, q2, max_eq_left hp.le, min_eq_left hn.le, abs_of_pos hp, abs_of_neg hn]
    ring

/-- The total variation of `[-x, x, 0]`. -/
lemma tv_three {x : α} (hx : 0 ≤ x) : TV (threeCells x) = 4 * x := by
  have h : TV (threeCells x) = |x - -x| + |0 - x| + |-x - 0| :=
    Fin.sum_univ_three (M := α) (fun i : ZMod 3 => |threeCells x (i + 1) - threeCells x i|)
  rw [h, abs_of_nonneg (by linarith : 0 ≤ x - -x), abs_of_nonpos (by linarith : 0 - x ≤ 0),
    abs_of_nonpos (by linarith : -x - 0 ≤ 0)]
  ring

/-- If `phi(-2) > 0`, the three cells break both properties for `0 < nu m < 2`, and the total variation rises by `4 e`. -/
theorem uncut_three_fails {φ : α → α} (hφ : 0 < φ (-2)) {ν m e : α} (hν : 0 < ν) (hm : 0 < m) (h2 : ν * m < 2)
    (he : e = ν * m ^ 2 * (2 - ν * m) * φ (-2) / 8) :
    ¬ InRange (threeCells m) (classStep φ false ν (threeCells m)) ∧
    0 < e ∧ TV (classStep φ false ν (threeCells m)) = TV (threeCells m) + 4 * e := by
  have he0 : 0 < e := by
    have := sub_pos.mpr h2
    rw [he]; positivity
  rw [uncut_three φ ν hm he]
  refine ⟨fun h => ?_, he0, ?_⟩
  · have k : m + e ≤ max (-m) (max m 0) := (h 1).2
    rw [max_eq_left hm.le, max_eq_right (by linarith : -m ≤ m)] at k
    linarith
  · rw [tv_three (by linarith), tv_three hm.le]
    ring

/-! ### Entries 7 and 8 -/

lemma entry7_at : entry7 (-2 : α) = 2 / 5 := by unfold entry7; norm_num

lemma entry8_at : entry8 (-2 : α) = 1 := by
  unfold entry8
  rw [abs_of_pos (by norm_num : (0 : α) < 1 - -2), abs_of_neg (by norm_num : (-2 : α) < 0)]
  norm_num

/-- Entry 7: `e = nu m^2 (2 - nu m)/20`. -/
theorem entry7_three (ν : α) {m e : α} (hm : 0 < m) (he : e = ν * m ^ 2 * (2 - ν * m) / 20) :
    classStep entry7 false ν (threeCells m) = threeCells (m + e) :=
  uncut_three entry7 ν hm (by rw [he, entry7_at]; ring)

/-- Entry 8: `e = nu m^2 (2 - nu m)/8`. -/
theorem entry8_three (ν : α) {m e : α} (hm : 0 < m) (he : e = ν * m ^ 2 * (2 - ν * m) / 8) :
    classStep entry8 false ν (threeCells m) = threeCells (m + e) :=
  uncut_three entry8 ν hm (by rw [he, entry8_at]; ring)

/-- Entry 7 with the fix off: no Courant number is safe, for the range or for the total variation. -/
theorem entry7_no_limit {lam : α} (h0 : 0 < lam) :
    (¬ ∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep entry7 false nu u)) ∧
    ¬ ∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep entry7 false nu u) ≤ TV u := by
  have h : 0 < entry7 (-2 : α) := by rw [entry7_at]; norm_num
  exact ⟨uncut_no_range_limit (by norm_num) h h0, uncut_no_tv_limit (by norm_num) h h0⟩

/-- Entry 8 with the fix off: the same. -/
theorem entry8_no_limit {lam : α} (h0 : 0 < lam) :
    (¬ ∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep entry8 false nu u)) ∧
    ¬ ∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep entry8 false nu u) ≤ TV u := by
  have h : 0 < entry8 (-2 : α) := by rw [entry8_at]; norm_num
  exact ⟨uncut_no_range_limit (by norm_num) h h0, uncut_no_tv_limit (by norm_num) h h0⟩

end OrderTwoLimit
