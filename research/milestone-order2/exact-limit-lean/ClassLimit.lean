import NotAbove

/-!
# The exact limit for a class of limiters

`enough` and `enough_fix` hold for every `phi` in `LimiterClass phi P`. Here is the other direction. If `phi(r)/r` comes
arbitrarily close to `Q` near `0+`, both properties fail at every `nu` in `(1 - Q/8, 1]`. With `Q = P` the limit
`1 - P/8` is exact.
-/

namespace OrderTwoLimit

open PhysVerify.Harten PhysVerify.BurgersOrder2

variable {α : Type*} [Field α] [LinearOrder α]

/-- `phi(r)/r` comes arbitrarily close to `Q`, or goes above it, at arbitrarily small `r > 0`. It need not have a limit. -/
def SlopeNearZero (φ : α → α) (Q : α) : Prop :=
  ∀ eta, 0 < eta → ∀ delta, 0 < delta → ∃ r, 0 < r ∧ r < delta ∧ (Q - eta) * r ≤ φ r

/-- The step with any limiter function, with the entropy fix off or on. -/
def classStep {N : ℕ} (φ : α → α) (efix : Bool) : α → (ZMod N → α) → ZMod N → α :=
  if efix = true then burgersStepFix φ else burgersStep φ

/-- Koren's limiter, `max(0, min(2r, (1 + 2r)/3, 2))`. It is not one of the five of `NamedLimiter`. -/
def koren (r : α) : α := max 0 (min (min (2 * r) ((1 + 2 * r) / 3)) 2)

variable [IsStrictOrderedRing α]

/-- Not above, for the class: for `1 - Q/8 < nu <= 1` there are six cells with `|u j| <= 1`, with 1 attained, on which
both properties fail, with the entropy fix off and on. -/
theorem class_not_above {φ : α → α} {P Q : α} (h : LimiterClass φ P) (hQ : SlopeNearZero φ Q) {nu : α}
    (h0 : 1 - Q / 8 < nu) (h1 : nu ≤ 1) :
    ∃ u : ZMod 6 → α, (∀ j, |u j| ≤ 1) ∧ (∃ j, |u j| = 1) ∧
      (¬ InRange u (burgersStep φ nu u) ∧ ¬ TV (burgersStep φ nu u) ≤ TV u) ∧
      (¬ InRange u (burgersStepFix φ nu u) ∧ ¬ TV (burgersStepFix φ nu u) ≤ TV u) := by
  obtain ⟨g, hg⟩ : ∃ g, g = nu - (1 - Q / 8) := ⟨_, rfl⟩
  have hg0 : 0 < g := by linarith
  obtain ⟨r, hr0, hrg, hr⟩ := hQ g hg0 g hg0
  -- the slope at `r` is `q`, with `Q - g <= q <= P <= 2`
  obtain ⟨q, hq⟩ : ∃ q, q = φ r / r := ⟨_, rfl⟩
  have hqr : φ r = q * r := by rw [hq, div_mul_cancel₀ _ hr0.ne']
  have hq1 : Q - g ≤ q := by rw [hq, le_div_iff₀ hr0]; exact hr
  have hq2 : q ≤ 2 := by
    rw [hq, div_le_iff₀ hr0]
    exact (h.le_mul r hr0).trans (mul_le_mul_of_nonneg_right h.P_le_two hr0.le)
  have hg1 : g ≤ 2 / 7 := by linarith
  have hnu : 5 / 7 ≤ nu := by linarith
  have hnu0 : 0 < nu := by linarith
  obtain ⟨B, hB⟩ : ∃ B, B = 1 / nu - 1 := ⟨_, rfl⟩
  have hBnu : nu * (1 + B) = 1 := by rw [hB]; field_simp; ring
  have hB0 : 0 ≤ B := by rw [hB, sub_nonneg, le_div_iff₀ hnu0]; linarith
  have hB1 : B < 1 := by rw [hB, sub_lt_iff_lt_add, div_lt_iff₀ hnu0]; linarith
  have hr1 : 0 < 1 + r := by linarith
  obtain ⟨e, he⟩ : ∃ e, e = r * (1 - B) / (1 + r) := ⟨_, rfl⟩
  have her : e * (1 + r) = r * (1 - B) := by rw [he, div_mul_cancel₀ _ hr1.ne']
  have he0 : 0 < e := by rw [he]; exact div_pos (mul_pos hr0 (by linarith)) hr1
  have hw : e = r * (1 - B - e) := by linear_combination her
  have hw0 : 0 < 1 - B - e := pos_of_mul_pos_right (hw ▸ he0) hr0.le
  have heg : e < g := by
    have : r * (1 - B - e) ≤ r * 1 := mul_le_mul_of_nonneg_left (by linarith) hr0.le
    linarith
  have hratio : (1 - e - 1) / (B - (1 - e)) = r := by
    rw [div_eq_iff (by linarith)]
    linear_combination -hw
  obtain ⟨u, hu⟩ : ∃ u : ZMod 6 → α, u = ![1, 1, 1 - e, B, B, B] := ⟨_, rfl⟩
  have hcell : ∀ j, 0 ≤ u j ∧ u j ≤ 1 := by
    intro j
    rw [hu]
    fin_cases j
    exacts [⟨zero_le_one, le_rfl⟩, ⟨zero_le_one, le_rfl⟩, ⟨(by linarith : 0 ≤ 1 - e), (by linarith : 1 - e ≤ 1)⟩,
      ⟨hB0, hB1.le⟩, ⟨hB0, hB1.le⟩, ⟨hB0, hB1.le⟩]
  have main : ¬ InRange u (burgersStep φ nu u) ∧ ¬ TV (burgersStep φ nu u) ≤ TV u := by
    refine sharp_fails φ (h.zero 0 le_rfl) (q := q) hBnu hB0 he0 (by linarith) (by linarith) ?_ ?_ u hu
    · rw [hratio, hqr]
      linear_combination q * hw
    · -- the bracket is at least `1 + g - g/8 - e/2 - e^2/4`
      have h2 : nu * e ≤ e := mul_le_of_le_one_left he0.le h1
      have h3 : 0 ≤ nu * e := (mul_pos hnu0 he0).le
      have h4 : (nu * e) ^ 2 ≤ e * (2 / 7) := by
        rw [sq]; exact mul_le_mul h2 (by linarith) h3 he0.le
      have h5 : (nu * e) ^ 2 * q ≤ (nu * e) ^ 2 * 2 := mul_le_mul_of_nonneg_left hq2 (sq_nonneg _)
      linarith only [h2, h4, h5, hq1, hg, heg, he0]
  refine ⟨u, fun j => ?_, ⟨0, ?_⟩, main, ?_⟩
  · rw [abs_of_nonneg (hcell j).1]
    exact (hcell j).2
  · have : u 0 = 1 := by rw [hu]; rfl
    rw [this, abs_one]
  · rw [fix_eq_of_nonneg _ _ u fun j => (hcell j).1]
    exact main

/-! ### The two-way statements -/

lemma class_enough {N : ℕ} [NeZero N] {φ : α → α} {P : α} (h : LimiterClass φ P) (efix : Bool) {nu : α} (hnu : 0 ≤ nu)
    (u : ZMod N → α) (hu : ∀ j, nu * |u j| ≤ 1 - P / 8) :
    InRange u (classStep φ efix nu u) ∧ TV (classStep φ efix nu u) ≤ TV u := by
  cases efix
  · exact enough h hnu u hu
  · exact enough_fix h hnu u hu

lemma class_fails {φ : α → α} {P : α} (h : LimiterClass φ P) (hP : SlopeNearZero φ P) (efix : Bool) {lam : α}
    (hl : 1 - P / 8 < lam) :
    ∃ (nu : α) (u : ZMod 6 → α), 0 < nu ∧ (∀ j, nu * |u j| ≤ lam) ∧
      ¬ InRange u (classStep φ efix nu u) ∧ ¬ TV (classStep φ efix nu u) ≤ TV u := by
  have hP0 := h.P_pos
  have hP2 := h.P_le_two
  have h1 : 1 - P / 8 < min lam 1 := lt_min hl (by linarith)
  have hpos : 0 < min lam 1 := by linarith
  obtain ⟨u, a, -, b, c⟩ := class_not_above h hP h1 (min_le_right _ _)
  refine ⟨min lam 1, u, hpos, fun j => (mul_le_of_le_one_right hpos.le (a j)).trans (min_le_left _ _), ?_⟩
  cases efix
  · exact b
  · exact c

/-- The range, for the class: if `phi(r)/r` comes arbitrarily close to its bound `P` near `0+`, the limit `1 - P/8` is
exact. -/
theorem class_range_iff {φ : α → α} {P : α} (h : LimiterClass φ P) (hP : SlopeNearZero φ P) (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (classStep φ efix nu u)) ↔ lam ≤ 1 - P / 8 := by
  constructor
  · intro H
    by_contra hl
    obtain ⟨nu, u, h0, h1, h2, -⟩ := class_fails h hP efix (not_le.mp hl)
    exact h2 (H 6 nu u h0 h1)
  · intro hl N _ nu u h0 hu
    exact (class_enough h efix h0.le u fun j => (hu j).trans hl).1

/-- The total variation, for the class. -/
theorem class_tv_iff {φ : α → α} {P : α} (h : LimiterClass φ P) (hP : SlopeNearZero φ P) (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (classStep φ efix nu u) ≤ TV u) ↔ lam ≤ 1 - P / 8 := by
  constructor
  · intro H
    by_contra hl
    obtain ⟨nu, u, h0, h1, -, h2⟩ := class_fails h hP efix (not_le.mp hl)
    exact h2 (H 6 nu u h0 h1)
  · intro hl N _ nu u h0 hu
    exact (class_enough h efix h0.le u fun j => (hu j).trans hl).2

/-! ### The hypotheses hold for the five named limiters and for Koren's -/

theorem NamedLimiter.slopeNearZero (lim : NamedLimiter) : SlopeNearZero (lim.phi : α → α) lim.P := by
  intro eta h1 delta h2
  obtain ⟨r, hr0, hr⟩ := exists_between (lt_min (lt_min h2 (half_pos h1)) (by norm_num : (0 : α) < 1 / 3))
  obtain ⟨hr, hr3⟩ := lt_min_iff.mp hr
  obtain ⟨hr1, hr2⟩ := lt_min_iff.mp hr
  refine ⟨r, hr0, hr1, ?_⟩
  have h3 : 0 < eta * r := mul_pos h1 hr0
  rcases phi_small lim hr0 hr3.le with h | ⟨hP, h⟩
  · rw [h]; linarith
  · rw [h, hP, le_div_iff₀ (by linarith)]
    nlinarith

theorem koren_inClass : LimiterClass (koren : α → α) 2 := by
  refine ⟨two_pos, le_rfl, fun r hr => ?_, fun r _ => le_max_left _ _, fun r _ => ?_, fun r hr => ?_⟩
  · exact max_eq_left ((min_le_left _ _).trans ((min_le_left _ _).trans (by linarith)))
  · exact max_le zero_le_two (min_le_right _ _)
  · exact max_le (by linarith) ((min_le_left _ _).trans (min_le_left _ _))

theorem koren_slopeNearZero : SlopeNearZero (koren : α → α) 2 := by
  intro eta h1 delta h2
  obtain ⟨r, hr0, hr⟩ := exists_between (lt_min h2 (by norm_num : (0 : α) < 1 / 4))
  obtain ⟨hr1, hr2⟩ := lt_min_iff.mp hr
  refine ⟨r, hr0, hr1, ?_⟩
  have h3 : 0 < eta * r := mul_pos h1 hr0
  unfold koren
  rw [min_eq_left (show 2 * r ≤ (1 + 2 * r) / 3 by linarith), min_eq_left (by linarith), max_eq_right (by linarith)]
  linarith

end OrderTwoLimit
