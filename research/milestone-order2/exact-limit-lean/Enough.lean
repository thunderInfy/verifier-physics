import PyClawStep

/-!
# Up to `nu |u j| <= 1 - P/8` the range is kept and the total variation does not grow

The entropy fix adds the same number `fixExtra` to both incremental coefficients of `burgersStep`, so the steps with and
without the fix are treated together. The case split of the hand proof (`EXACT_LIMIT.md`) becomes a split on the signs
of the wave speeds, closed by linear arithmetic in the scaled cells `nu u j`.
-/

namespace OrderTwoLimit

open PhysVerify.Harten PhysVerify.BurgersOrder2

variable {α : Type*} [Field α] [LinearOrder α]
variable {N : ℕ}

/-- The limiter class for the slope bound `P`. No symmetry is asked for. -/
structure LimiterClass (φ : α → α) (P : α) : Prop where
  P_pos : 0 < P
  P_le_two : P ≤ 2
  zero : ∀ r, r ≤ 0 → φ r = 0
  nonneg : ∀ r, 0 < r → 0 ≤ φ r
  le_two : ∀ r, 0 < r → φ r ≤ 2
  le_mul : ∀ r, 0 < r → φ r ≤ P * r

/-- (R): every new cell lies between the smallest and the largest of its three old cells. -/
def InRange (u v : ZMod N → α) : Prop :=
  ∀ i, min (u (i - 1)) (min (u i) (u (i + 1))) ≤ v i ∧ v i ≤ max (u (i - 1)) (max (u i) (u (i + 1)))

/-- What the entropy fix adds to both incremental coefficients at interface `j`. -/
def fixExtra (ν : α) (u : ZMod N → α) (j : ZMod N) : α :=
  if u j < 0 ∧ 0 < u (j + 1) then ν * min (u j ^ 2) (u (j + 1) ^ 2) / (2 * (u (j + 1) - u j)) else 0

/-- What the proofs use of `fixExtra`; the zero function has it too. -/
def SmallExtra (ν : α) (u E : ZMod N → α) : Prop :=
  ∀ j, E j = 0 ∨ (ν * u j ≤ 0 ∧ 0 ≤ ν * u (j + 1) ∧ 0 ≤ E j ∧ 4 * E j ≤ -(ν * u j) ∧ 4 * E j ≤ ν * u (j + 1))

variable [IsStrictOrderedRing α]

lemma fixExtra_small {ν : α} (hν : 0 ≤ ν) (u : ZMod N → α) : SmallExtra ν u (fixExtra ν u) := by
  intro j
  unfold fixExtra
  split_ifs with h
  · right
    obtain ⟨h0, h1⟩ := h
    have hd : 0 < 2 * (u (j + 1) - u j) := by linarith
    have hm0 : 0 ≤ min (u j ^ 2) (u (j + 1) ^ 2) := le_min (sq_nonneg _) (sq_nonneg _)
    have hm1 := min_le_left (u j ^ 2) (u (j + 1) ^ 2)
    have hm2 := min_le_right (u j ^ 2) (u (j + 1) ^ 2)
    -- the smaller square is at most the product of the two sizes
    have hm3 : min (u j ^ 2) (u (j + 1) ^ 2) ≤ -u j * u (j + 1) := by
      rcases le_total (-u j) (u (j + 1)) with h | h
      · nlinarith
      · nlinarith
    refine ⟨mul_nonpos_of_nonneg_of_nonpos hν h0.le, mul_nonneg hν h1.le,
      div_nonneg (mul_nonneg hν hm0) hd.le, ?_, ?_⟩
    · rw [← mul_div_assoc, div_le_iff₀ hd]
      have : 0 ≤ ν * (-u j * (2 * (u (j + 1) - u j)) - 4 * min (u j ^ 2) (u (j + 1) ^ 2)) :=
        mul_nonneg hν (by nlinarith)
      linarith
    · rw [← mul_div_assoc, div_le_iff₀ hd]
      have : 0 ≤ ν * (u (j + 1) * (2 * (u (j + 1) - u j)) - 4 * min (u j ^ 2) (u (j + 1) ^ 2)) :=
        mul_nonneg hν (by nlinarith)
      linarith
  · exact Or.inl rfl

omit [IsStrictOrderedRing α] in
lemma zero_small (ν : α) (u : ZMod N → α) : SmallExtra ν u (fun _ => 0) := fun _ => Or.inl rfl

lemma fixPlus_eq (u : ZMod N → α) (j : ZMod N) :
    fixPlus u j = max (bSpeed u j) 0 * (u (j + 1) - u j)
      + if u j < 0 ∧ 0 < u (j + 1) then min (u j ^ 2) (u (j + 1) ^ 2) / 2 else 0 := by
  unfold fixPlus bSpeed
  split_ifs with h
  · obtain ⟨h0, h1⟩ := h
    rcases le_total 0 ((u j + u (j + 1)) / 2) with hs | hs
    · rw [max_eq_left hs, min_eq_left (by nlinarith)]; ring
    · rw [max_eq_right hs, min_eq_right (by nlinarith)]; ring
  · ring

lemma fixMinus_eq (u : ZMod N → α) (j : ZMod N) :
    fixMinus u j = min (bSpeed u j) 0 * (u (j + 1) - u j)
      - if u j < 0 ∧ 0 < u (j + 1) then min (u j ^ 2) (u (j + 1) ^ 2) / 2 else 0 := by
  unfold fixMinus bSpeed
  split_ifs with h
  · obtain ⟨h0, h1⟩ := h
    rcases le_total 0 ((u j + u (j + 1)) / 2) with hs | hs
    · rw [min_eq_right hs, min_eq_left (by nlinarith)]; ring
    · rw [min_eq_left hs, min_eq_right (by nlinarith)]; ring
  · ring

lemma fixExtra_mul (ν : α) (u : ZMod N → α) (j : ZMod N) :
    fixExtra ν u j * (u (j + 1) - u j)
      = ν * if u j < 0 ∧ 0 < u (j + 1) then min (u j ^ 2) (u (j + 1) ^ 2) / 2 else 0 := by
  unfold fixExtra
  split_ifs with h
  · have hd : u (j + 1) - u j ≠ 0 := by linarith [h.1, h.2] |> fun h : 0 < u (j + 1) - u j => h.ne'
    field_simp
  · ring

/-- The incremental form with an extra `E` in both coefficients. -/
def extraStep (φ : α → α) (ν : α) (u E : ZMod N → α) : ZMod N → α :=
  hartenStep u (fun j => burgersC φ ν u j + E j) (fun j => burgersD φ ν u j + E j)

lemma burgersStep_extra (φ : α → α) (h0 : φ 0 = 0) (ν : α) (u : ZMod N → α) :
    burgersStep φ ν u = extraStep φ ν u (fun _ => 0) := by
  funext i
  rw [burgersStep_form φ h0]
  simp only [extraStep, add_zero]

lemma burgersStepFix_extra (φ : α → α) (h0 : φ 0 = 0) (ν : α) (u : ZMod N → α) :
    burgersStepFix φ ν u = extraStep φ ν u (fixExtra ν u) := by
  funext i
  have h1 := burgersStep_form φ h0 ν u i
  have h2 := fixExtra_mul ν u i
  have h3 := fixExtra_mul ν u (i - 1)
  have h4 := fixPlus_eq u (i - 1)
  have h5 := fixMinus_eq u i
  rw [sub_add_cancel] at h3 h4
  unfold extraStep hartenStep
  unfold hartenStep burgersStep at h1
  unfold burgersStepFix
  rw [h4, h5]
  linear_combination h1 - h2 + h3

/-! ### The bounds at one interface -/

lemma cell_bounds {ν lam : α} (hν : 0 ≤ ν) {u : ZMod N → α} (hu : ∀ j, ν * |u j| ≤ lam) (j : ZMod N) :
    -lam ≤ ν * u j ∧ ν * u j ≤ lam := by
  have h := hu j
  rw [← abs_of_nonneg hν, ← abs_mul] at h
  exact abs_le.mp h

/-- The sign of the speed and the wave Courant number in the scaled cells. -/
lemma cour_cases {ν : α} (hν : 0 ≤ ν) (u : ZMod N → α) (j : ZMod N) :
    (0 < bSpeed u j ∧ 2 * bCour ν u j = ν * u j + ν * u (j + 1)) ∨
      (¬ 0 < bSpeed u j ∧ 2 * bCour ν u j = -(ν * u j + ν * u (j + 1))) := by
  have _ := hν
  by_cases h : 0 < bSpeed u j
  · refine Or.inl ⟨h, ?_⟩
    unfold bCour
    rw [abs_of_pos h]
    unfold bSpeed
    ring
  · refine Or.inr ⟨h, ?_⟩
    unfold bCour
    rw [abs_of_nonpos (not_lt.mp h)]
    unfold bSpeed
    ring

lemma slope_bounds {φ : α → α} {P : α} (h : LimiterClass φ P) (r : α) :
    0 ≤ φ r ∧ φ r ≤ 2 ∧ 0 ≤ φ r / r ∧ φ r / r ≤ P := by
  rcases le_or_gt r 0 with hr | hr
  · rw [h.zero r hr, zero_div]
    exact ⟨le_rfl, zero_le_two, le_rfl, h.P_pos.le⟩
  · exact ⟨h.nonneg r hr, h.le_two r hr, div_nonneg (h.nonneg r hr) hr.le, (div_le_iff₀ hr).mpr (h.le_mul r hr)⟩

/-- The two products in the coefficients. -/
lemma product_bounds {φ : α → α} {P : α} (h : LimiterClass φ P) {ν lam : α} (hν : 0 ≤ ν) (hl : lam ≤ 1)
    {u : ZMod N → α} (hu : ∀ j, ν * |u j| ≤ lam) (j : ZMod N) :
    0 ≤ bCour ν u j ∧
    0 ≤ bk (bCour ν u j) * φ (bRatio u j) ∧ bk (bCour ν u j) * φ (bRatio u j) ≤ bCour ν u j ∧
    0 ≤ bk (bCour ν u j) * bP φ u j ∧ bk (bCour ν u j) * bP φ u j ≤ P / 8 ∧
    bk (bCour ν u j) * bP φ u j ≤ bCour ν u j := by
  have hc0 : 0 ≤ bCour ν u j := mul_nonneg hν (abs_nonneg _)
  have hc1 : bCour ν u j ≤ 1 := by
    have h1 := cell_bounds hν hu j
    have h2 := cell_bounds hν hu (j + 1)
    rcases cour_cases hν u j with h | h <;> linarith [h.2]
  obtain ⟨hk0, hk1⟩ := bk_bounds hc0 hc1
  have hk2 : bk (bCour ν u j) * 2 ≤ bCour ν u j := by unfold bk; nlinarith
  obtain ⟨p0, p1, p2, p3⟩ := slope_bounds h (bRatio u j)
  have hP := h.P_le_two
  have hP0 := h.P_pos
  unfold bP
  refine ⟨hc0, mul_nonneg hk0 p0, (mul_le_mul_of_nonneg_left p1 hk0).trans hk2, mul_nonneg hk0 p2, ?_,
    (mul_le_mul_of_nonneg_left (p3.trans hP) hk0).trans hk2⟩
  calc _ ≤ 1 / 8 * P := mul_le_mul hk1 p3 p2 (by norm_num)
    _ = P / 8 := by ring

/-! ### The coefficients -/

lemma coeffs_nonneg {φ : α → α} {P : α} (h : LimiterClass φ P) {ν lam : α} (hν : 0 ≤ ν) (hl : lam ≤ 1)
    {u E : ZMod N → α} (hu : ∀ j, ν * |u j| ≤ lam) (hE : SmallExtra ν u E) (j : ZMod N) :
    0 ≤ burgersC φ ν u j + E j ∧ 0 ≤ burgersD φ ν u j + E j := by
  obtain ⟨-, a1, a2, -, -, -⟩ := product_bounds h hν hl hu j
  obtain ⟨-, -, -, b1, -, -⟩ := product_bounds h hν hl hu (j - 1)
  obtain ⟨-, -, -, d1, -, -⟩ := product_bounds h hν hl hu (j + 1)
  have e0 : 0 ≤ E j := by rcases hE j with h | h; exacts [h.ge, h.2.2.1]
  unfold burgersC burgersD
  constructor <;> split_ifs <;> linarith

/-- The two coefficients at one interface: this gives (T). -/
lemma coeffs_same {φ : α → α} {P : α} (h : LimiterClass φ P) {ν : α} (hν : 0 ≤ ν)
    {u E : ZMod N → α} (hu : ∀ j, ν * |u j| ≤ 1 - P / 8) (hE : SmallExtra ν u E) (j : ZMod N) :
    (burgersC φ ν u j + E j) + (burgersD φ ν u j + E j) ≤ 1 := by
  have hP := h.P_le_two
  have hP0 := h.P_pos
  have hl : 1 - P / 8 ≤ 1 := by linarith
  obtain ⟨a0, a1, a2, -, -, -⟩ := product_bounds h hν hl hu j
  obtain ⟨b0, -, -, b1, b2, b3⟩ := product_bounds h hν hl hu (j - 1)
  obtain ⟨d0, -, -, d1, d2, d3⟩ := product_bounds h hν hl hu (j + 1)
  have x0 := cell_bounds hν hu (j - 1)
  have x1 := cell_bounds hν hu j
  have x2 := cell_bounds hν hu (j + 1)
  have x3 := cell_bounds hν hu (j + 1 + 1)
  have c0 := cour_cases hν u (j - 1)
  have c2 := cour_cases hν u (j + 1)
  rw [sub_add_cancel] at c0
  unfold burgersC burgersD
  -- the terms of the two neighbouring interfaces, whatever the signs of their speeds
  obtain ⟨l, hl0, hl1, hl2⟩ : ∃ l, l = (if 0 < bSpeed u (j - 1) then 0
      else bk (bCour ν u (j - 1)) * bP φ u (j - 1)) ∧ l ≤ P / 8 ∧ 2 * l ≤ 1 - P / 8 - ν * u j := by
    refine ⟨_, rfl, ?_⟩
    rcases c0 with ⟨s0, c0⟩ | ⟨s0, c0⟩ <;> simp only [s0, if_true, if_false] <;> constructor <;> linarith
  obtain ⟨r, hr0, hr1, hr2⟩ : ∃ r, r = (if 0 < bSpeed u (j + 1)
      then bk (bCour ν u (j + 1)) * bP φ u (j + 1) else 0) ∧ r ≤ P / 8 ∧ 2 * r ≤ 1 - P / 8 + ν * u (j + 1) := by
    refine ⟨_, rfl, ?_⟩
    rcases c2 with ⟨s2, c2⟩ | ⟨s2, c2⟩ <;> simp only [s2, if_true, if_false] <;> constructor <;> linarith
  rw [← hl0, ← hr0]
  clear hl0 hr0 c0 c2 b1 b2 b3 d1 d2 d3 b0 d0 x0 x3
  have e := hE j
  rcases cour_cases hν u j with ⟨s1, c1⟩ | ⟨s1, c1⟩ <;> simp only [s1, if_true, if_false]
  · rcases e with e | ⟨e1, e2, e3, e4, e5⟩
    · rcases le_total (ν * u j) 0 with y | y <;> linarith
    · linarith
  · rcases e with e | ⟨e1, e2, e3, e4, e5⟩
    · rcases le_total (ν * u (j + 1)) 0 with y | y <;> linarith
    · linarith

/-- The two coefficients at one cell. Either they sum to at most 1, or one of them is 0 and the other is at most the
wave Courant number at its interface plus `P/8`. This gives (R) and the excess bound. -/
lemma coeffs_cell {φ : α → α} {P : α} (h : LimiterClass φ P) {ν lam : α} (hν : 0 ≤ ν) (hl : lam ≤ 1)
    {u E : ZMod N → α} (hu : ∀ j, ν * |u j| ≤ lam) (hE : SmallExtra ν u E) (i : ZMod N) :
    (burgersC φ ν u i + E i) + (burgersD φ ν u (i - 1) + E (i - 1)) ≤ 1 ∨
    (burgersD φ ν u (i - 1) + E (i - 1) = 0 ∧ burgersC φ ν u i + E i ≤ bCour ν u i + P / 8) ∨
    (burgersC φ ν u i + E i = 0 ∧ burgersD φ ν u (i - 1) + E (i - 1) ≤ bCour ν u (i - 1) + P / 8) := by
  have hP := h.P_le_two
  have hP0 := h.P_pos
  obtain ⟨a0, a1, a2, a3, a4, a5⟩ := product_bounds h hν hl hu i
  obtain ⟨b0, b1, b2, b3, b4, b5⟩ := product_bounds h hν hl hu (i - 1)
  have x0 := cell_bounds hν hu (i - 1)
  have x1 := cell_bounds hν hu i
  have x2 := cell_bounds hν hu (i + 1)
  have c0 := cour_cases hν u (i - 1)
  have c1 := cour_cases hν u i
  have e0 := hE (i - 1)
  have e1 := hE i
  rw [sub_add_cancel] at c0 e0
  unfold burgersC burgersD
  rw [sub_add_cancel]
  rcases c0 with ⟨s0, c0⟩ | ⟨s0, c0⟩ <;> rcases c1 with ⟨s1, c1⟩ | ⟨s1, c1⟩ <;>
    simp only [s0, s1, if_true, if_false]
  · rcases e0 with e0 | ⟨g1, g2, g3, g4, g5⟩ <;> rcases e1 with f0 | ⟨f1, f2, f3, f4, f5⟩
    · right; right; constructor <;> linarith
    all_goals left; linarith
  · left
    rcases e0 with e0 | ⟨g1, g2, g3, g4, g5⟩ <;> rcases e1 with f0 | ⟨f1, f2, f3, f4, f5⟩ <;> linarith
  · left
    rcases e0 with e0 | ⟨g1, g2, g3, g4, g5⟩ <;> rcases e1 with f0 | ⟨f1, f2, f3, f4, f5⟩ <;> linarith
  · rcases e0 with e0 | ⟨g1, g2, g3, g4, g5⟩ <;> rcases e1 with f0 | ⟨f1, f2, f3, f4, f5⟩
    · right; left; constructor <;> linarith
    all_goals left; linarith

/-! ### Enough -/

lemma extraStep_inRange {φ : α → α} {P : α} (h : LimiterClass φ P) {ν : α} (hν : 0 ≤ ν)
    {u E : ZMod N → α} (hu : ∀ j, ν * |u j| ≤ 1 - P / 8) (hE : SmallExtra ν u E) :
    InRange u (extraStep φ ν u E) := by
  intro i
  have hP0 := h.P_pos
  have hl : 1 - P / 8 ≤ 1 := by linarith
  refine harten_max_principle u _ _ i (coeffs_nonneg h hν hl hu hE i).1 (coeffs_nonneg h hν hl hu hE (i - 1)).2 ?_
  have cour : ∀ j, bCour ν u j ≤ 1 - P / 8 := fun j => by
    have h1 := cell_bounds hν hu j
    have h2 := cell_bounds hν hu (j + 1)
    rcases cour_cases hν u j with h | h <;> linarith [h.2]
  have c0 := cour i
  have c1 := cour (i - 1)
  rcases coeffs_cell h hν hl hu hE i with g | g | g
  · exact g
  · linarith [g.1, g.2]
  · linarith [g.1, g.2]

lemma extraStep_tv [NeZero N] {φ : α → α} {P : α} (h : LimiterClass φ P) {ν : α} (hν : 0 ≤ ν)
    {u E : ZMod N → α} (hu : ∀ j, ν * |u j| ≤ 1 - P / 8) (hE : SmallExtra ν u E) :
    TV (extraStep φ ν u E) ≤ TV u := by
  have hP0 := h.P_pos
  have hl : 1 - P / 8 ≤ 1 := by linarith
  exact harten_tvd u _ _ (fun j => (coeffs_nonneg h hν hl hu hE j).1) (fun j => (coeffs_nonneg h hν hl hu hE j).2)
    (coeffs_same h hν hu hE)

/-- Enough, entropy fix off. -/
theorem enough {N : ℕ} [NeZero N] {φ : α → α} {P : α} (h : LimiterClass φ P) {nu : α} (hnu : 0 ≤ nu)
    (u : ZMod N → α) (hu : ∀ j, nu * |u j| ≤ 1 - P / 8) :
    InRange u (burgersStep φ nu u) ∧ TV (burgersStep φ nu u) ≤ TV u := by
  rw [burgersStep_extra φ (h.zero 0 le_rfl)]
  exact ⟨extraStep_inRange h hnu hu (zero_small nu u), extraStep_tv h hnu hu (zero_small nu u)⟩

/-- Enough, entropy fix on. -/
theorem enough_fix {N : ℕ} [NeZero N] {φ : α → α} {P : α} (h : LimiterClass φ P) {nu : α} (hnu : 0 ≤ nu)
    (u : ZMod N → α) (hu : ∀ j, nu * |u j| ≤ 1 - P / 8) :
    InRange u (burgersStepFix φ nu u) ∧ TV (burgersStepFix φ nu u) ≤ TV u := by
  rw [burgersStepFix_extra φ (h.zero 0 le_rfl)]
  exact ⟨extraStep_inRange h hnu hu (fixExtra_small hnu u), extraStep_tv h hnu hu (fixExtra_small hnu u)⟩

end OrderTwoLimit
