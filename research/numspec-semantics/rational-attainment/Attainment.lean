namespace NumSpec.Edge.Attainment

/-- The product branch gives a full unit slope on the anchor interval. -/
def F : Flux :=
  let u := Flux.max .L (.lit 0)
  let v := Flux.max (.scale (-1) .R) (.lit 0)
  .max (.max (.scale (1/2) (.square u)) (.scale (1/2) (.square v))) (.mul u v)

noncomputable def P (x : ℝ) : ℝ := max x 0

noncomputable def G (x y : ℝ) : ℝ := max (max (x^2 / 2) (y^2 / 2)) (x * y)

theorem eval_F (p q : ℝ) : eval p q F = G (P p) (P (-q)) := by
  norm_num [F, eval, G, P, div_eq_mul_inv, mul_comm]

theorem consistent (x : ℝ) : eval x x F = x^2 / 2 := by
  have h : 0 ≤ x^2 / 2 := div_nonneg (sq_nonneg _) (by norm_num)
  rw [eval_F]
  rcases le_total 0 x with hx | hx
  · simp [G, P, max_eq_left hx, max_eq_right (neg_nonpos.mpr hx), max_eq_left h]
  · simp [G, P, max_eq_right hx, max_eq_left (neg_nonneg.mpr hx), max_eq_right h,
      max_eq_left h]

theorem homogeneous {t : ℝ} (ht : 0 ≤ t) (p q : ℝ) :
    eval (t * p) (t * q) F = t^2 * eval p q F := by
  have scale (x : ℝ) : P (t * x) = t * P x := by
    rw [P, P, mul_max_of_nonneg _ _ ht, mul_zero]
  rw [eval_F, eval_F, ← mul_neg, scale, scale]
  simp only [G, mul_max_of_nonneg _ _ (sq_nonneg t), mul_pow, ← mul_div_assoc,
    mul_mul_mul_comm t (P p) t, ← pow_two]

private theorem G_symm (x y : ℝ) : G x y = G y x := by
  rw [G, G, max_comm (x^2 / 2), mul_comm]

theorem G_mono {x X y : ℝ} (hx : 0 ≤ x) (h : x ≤ X) (hy : 0 ≤ y) :
    G x y ≤ G X y :=
  max_le_max (max_le_max (div_le_div_of_nonneg_right (pow_le_pow_left₀ hx h 2)
    (by norm_num)) le_rfl) (mul_le_mul_of_nonneg_right h hy)

/-- Each branch rises by at most M times the change in the first argument. -/
theorem G_increment {x X y M : ℝ} (hx : 0 ≤ x) (h : x ≤ X) (hX : X ≤ M) (hy : y ≤ M) :
    G X y - G x y ≤ M * (X - x) := by
  have hd := sub_nonneg.mpr h
  have square : X^2 / 2 - x^2 / 2 ≤ M * (X - x) := by
    calc
      _ = (X + x) / 2 * (X - x) := by ring
      _ ≤ M * (X - x) := by
        apply mul_le_mul_of_nonneg_right _ hd
        rw [div_le_iff₀ (by norm_num : (0 : ℝ) < 2), mul_two]
        exact add_le_add hX (h.trans hX)
  have fixed : y^2 / 2 - y^2 / 2 ≤ M * (X - x) := by
    rw [sub_self]
    exact mul_nonneg (hx.trans (h.trans hX)) hd
  have product : X * y - x * y ≤ M * (X - x) := by
    rw [← sub_mul, mul_comm]
    exact mul_le_mul_of_nonneg_right hy hd
  rw [G, G, sub_le_iff_le_add, ← max_add_add_left, ← max_add_add_left]
  exact max_le_max (max_le_max (sub_le_iff_le_add.mp square) (sub_le_iff_le_add.mp fixed))
    (sub_le_iff_le_add.mp product)

private theorem parts (x : ℝ) : P x - P (-x) = x := by
  rcases le_total 0 x with hx | hx
  · rw [P, P, max_eq_left hx, max_eq_right (neg_nonpos.mpr hx), sub_zero]
  · rw [P, P, max_eq_right hx, max_eq_left (neg_nonneg.mpr hx), zero_sub, neg_neg]

private theorem center {lam c a b B d : ℝ} (hl : 0 < lam) (hc : c ≤ 1)
    (ha : lam * |a| ≤ c) (hb : lam * |b| ≤ c) (hB : lam * |B| ≤ c)
    (hd : lam * |d| ≤ c) (h : b ≤ B) :
    H F lam (a, b, d) ≤ H F lam (a, B, d) := by
  have bounds (z : ℝ) (hz : lam * |z| ≤ c) : P z ≤ 1 / lam ∧ P (-z) ≤ 1 / lam := by
    have hz' : |z| ≤ 1 / lam := by
      rw [le_div_iff₀ hl, mul_comm]
      exact hz.trans hc
    exact ⟨(max_le (le_abs_self z) (abs_nonneg z)).trans hz',
      (max_le (neg_le_abs z) (abs_nonneg z)).trans hz'⟩
  have out : eval B d F - eval b d F ≤ 1 / lam * (P B - P b) := by
    rw [eval_F, eval_F]
    exact G_increment (le_max_right _ _) (max_le_max h le_rfl) (bounds B hB).1 (bounds d hd).2
  have inc : eval a b F - eval a B F ≤ 1 / lam * (P (-b) - P (-B)) := by
    rw [eval_F, eval_F, G_symm (P a), G_symm (P a)]
    exact G_increment (le_max_right _ _) (max_le_max (neg_le_neg h) le_rfl)
      (bounds b hb).2 (bounds a ha).1
  have total := mul_le_mul_of_nonneg_left (add_le_add out inc) hl.le
  rw [← mul_add, ← mul_assoc, mul_one_div_cancel hl.ne', one_mul,
    show P B - P b + (P (-b) - P (-B)) = (P B - P (-B)) - (P b - P (-b)) by ring,
    parts, parts] at total
  rw [← sub_nonneg]
  convert sub_nonneg.mpr total using 1
  simp only [H]
  ring

private theorem safe {c : ℝ} (hc : c ≤ 1) : MonotoneUnderCFL F c := by
  rintro lam hl ⟨a, b, d⟩ ⟨A, B, D⟩ ⟨_, hb, hd⟩ ⟨hA, hB, _⟩ ⟨ha, h, hdD⟩
  have left : eval a b F ≤ eval A b F := by
    rw [eval_F, eval_F]
    exact G_mono (le_max_right _ _) (max_le_max ha le_rfl) (le_max_right _ _)
  have right : eval B D F ≤ eval B d F := by
    rw [eval_F, eval_F, G_symm (P B) (P (-D)), G_symm (P B) (P (-d))]
    exact G_mono (le_max_right _ _) (max_le_max (neg_le_neg hdD) le_rfl) (le_max_right _ _)
  calc
    H F lam (a, b, d) ≤ H F lam (A, b, d) :=
      sub_le_sub_left (mul_le_mul_of_nonneg_left (sub_le_sub_left left _) hl.le) _
    _ ≤ H F lam (A, B, d) := center hl hc hA hb hB hd h
    _ ≤ H F lam (A, B, D) :=
      sub_le_sub_left (mul_le_mul_of_nonneg_left (sub_le_sub_right right _) hl.le) _

private theorem anchor {c : ℝ} (hc : 1 < c) :
    inBox c c (0, 1/2, -1) ∧ inBox c c (0, 1, -1) ∧
    ordered ((0, 1/2, -1) : Triple ℝ) (0, 1, -1) ∧
    H F c (0, 1, -1) < H F c (0, 1/2, -1) := by
  have hp := zero_le_one.trans hc.le
  refine ⟨?_, ?_, ?_, ?_⟩
  · norm_num [inBox, abs_of_nonneg, hp]
    exact mul_le_of_le_one_right hp (by norm_num)
  · norm_num [inBox, hp]
  · norm_num [ordered]
  · rw [← sub_pos]
    convert div_pos (sub_pos.mpr hc) (by norm_num : (0 : ℝ) < 2) using 1
    norm_num [H, eval_F, G, P, max_def]
    ring

theorem monotoneUnderCFL_iff (c : ℝ) : MonotoneUnderCFL F c ↔ c ≤ 1 := by
  refine ⟨fun mono => le_of_not_gt fun hc => ?_, safe⟩
  obtain ⟨hu, hv, ho, drop⟩ := anchor hc
  exact drop.not_ge (mono c (zero_lt_one.trans hc) _ _ hu hv ho)

variable {xs : List ℚ}

theorem holdsOn_iff (hz : 0 ∈ xs) (hh : 1/2 ∈ xs) (ho : 1 ∈ xs) (hn : -1 ∈ xs)
    (c : ℚ) : HoldsOn ⟨F, c⟩ xs ↔ c ≤ 1 := by
  rw [← Rat.cast_le (K := ℝ), Rat.cast_one]
  constructor
  · intro mono
    apply le_of_not_gt
    intro hc
    obtain ⟨hu, hv, horder, drop⟩ := anchor hc
    have test := mono c (zero_lt_one.trans hc) (0, 1/2, -1) (0, 1, -1)
      ⟨hz, hh, hn⟩ ⟨hz, ho, hn⟩
    rw [show toReal (0, 1/2, -1) = (0, 1/2, -1) by norm_num [toReal],
        show toReal (0, 1, -1) = (0, 1, -1) by norm_num [toReal]] at test
    exact drop.not_ge (test hu hv horder)
  · intro hc lam hl u v _ _ hu hv horder
    exact safe hc lam hl _ _ hu hv horder

theorem levelOptimum_eq_one (hz : 0 ∈ xs) (hh : 1/2 ∈ xs) (ho : 1 ∈ xs) (hn : -1 ∈ xs) :
    ∃ w, levelOptimum F xs = some (1, w) := by
  have sharp := holdsOn_iff hz hh ho hn
  cases h : levelOptimum F xs with
  | none =>
    exact absurd ((sharp 2).mp ((levelOptimum_none_iff F xs).mp h 2)) (by norm_num)
  | some pair =>
    obtain ⟨r, w⟩ := pair
    obtain ⟨_, _, _, _, spec⟩ := levelOptimum_spec h
    have hr : r = 1 := le_antisymm ((sharp r).mp ((spec r).1.mpr le_rfl))
      ((spec 1).1.mp ((sharp 1).mpr le_rfl))
    exact ⟨w, by rw [hr]⟩

end NumSpec.Edge.Attainment
