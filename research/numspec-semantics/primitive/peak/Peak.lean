/-! A ratio-dependent Burgers flux that lowers an isolated primitive peak. -/

namespace NumSpec.Primitive.Peak

noncomputable section

def G (R x y : ℝ) : ℝ := max x y ^ 2 / 2 + R * min x y

def F (lam p q : ℝ) : ℝ := G (1 / lam) (max p 0) (max (-q) 0)

theorem consistent (lam : ℝ) : Consistent (F lam) := by
  intro x
  rcases le_total 0 x with hx | hx
  · simp [F, G, max_eq_left hx, max_eq_right (neg_nonpos.mpr hx), min_eq_right hx]
  · have hn := neg_nonneg.mpr hx
    simp [F, G, max_eq_right hx, max_eq_left hn, max_eq_right hn, min_eq_left hn]

theorem vanishes (lam : ℝ) {p q : ℝ} (hp : p ≤ 0) (hq : 0 ≤ q) : F lam p q = 0 := by
  simp [F, G, max_eq_right hp, max_eq_right (neg_nonpos.mpr hq)]

variable {R lam t : ℝ}

/-- The increments of the maximum and minimum are nonnegative and sum to b − a. -/
theorem G_increment {a b y : ℝ} (ha : 0 ≤ a) (hab : a ≤ b) (hb : b ≤ R) (hy : y ≤ R) :
    0 ≤ G R b y - G R a y ∧ G R b y - G R a y ≤ R * (b - a) := by
  have hm := sub_nonneg.mpr (max_le_max hab (le_refl y))
  have hn := sub_nonneg.mpr (min_le_min hab (le_refl y))
  have hsum : max b y - max a y + (min b y - min a y) = b - a := by
    linarith only [max_add_min b y, max_add_min a y]
  have ha' := ha.trans (le_max_left a y)
  have hb' := (ha.trans hab).trans (le_max_left b y)
  unfold G
  constructor
  · linarith only [mul_nonneg hm (add_nonneg hb' ha'), mul_nonneg (ha.trans (hab.trans hb)) hn]
  · have h := add_le_add (max_le hb hy) (max_le (hab.trans hb) hy)
    rw [← hsum]
    linarith only [mul_le_mul_of_nonneg_left h hm]

theorem G_symm (R x y : ℝ) : G R x y = G R y x := by
  rw [G, G, max_comm x y, min_comm x y]

/-- When the second input falls, only the rise in the first can raise G. -/
theorem G_change {x X y Y : ℝ} (hx : 0 ≤ x) (hxX : x ≤ X) (hX : X ≤ R)
    (hY : 0 ≤ Y) (hYy : Y ≤ y) (hy : y ≤ R) :
    G R X Y - G R x y ≤ R * (X - x) := by
  have h := (G_increment hY hYy hy hX).1
  rw [G_symm R y X, G_symm R Y X] at h
  linarith only [h, (G_increment hx hxX hX hy).2]

theorem parts (z : ℝ) : max z 0 - max (-z) 0 = z := by
  rcases le_total 0 z with hz | hz
  · rw [max_eq_left hz, max_eq_right (neg_nonpos.mpr hz), sub_zero]
  · rw [max_eq_right hz, max_eq_left (neg_nonneg.mpr hz), zero_sub, neg_neg]

theorem monoAt (hl : 0 < lam) : MonoAt (F lam) lam := by
  rintro ⟨a, b, d⟩ ⟨A, B, E⟩ ⟨_, hb, hd⟩ ⟨hA, hB, _⟩ ⟨haA, hbB, hdE⟩
  have bounds (z : ℝ) (hz : lam * |z| ≤ 1) :
      max z 0 ≤ 1 / lam ∧ max (-z) 0 ≤ 1 / lam := by
    rw [mul_comm, ← le_div_iff₀ hl] at hz
    exact ⟨(max_le (le_abs_self z) (abs_nonneg z)).trans hz,
      (max_le (neg_le_abs z) (abs_nonneg z)).trans hz⟩
  have right : F lam B E - F lam b d ≤ 1 / lam * (max B 0 - max b 0) :=
    G_change (le_max_right _ _) (max_le_max hbB le_rfl) (bounds B hB).1
      (le_max_right _ _) (max_le_max (neg_le_neg hdE) le_rfl) (bounds d hd).2
  have left : F lam a b - F lam A B ≤ 1 / lam * (max (-b) 0 - max (-B) 0) := by
    unfold F
    rw [G_symm _ (max a 0), G_symm _ (max A 0)]
    exact G_change (le_max_right _ _) (max_le_max (neg_le_neg hbB) le_rfl) (bounds b hb).2
      (le_max_right _ _) (max_le_max haA le_rfl) (bounds A hA).1
  have loss := mul_le_mul_of_nonneg_left (add_le_add right left) hl.le
  rw [← mul_add, ← mul_assoc, mul_one_div_cancel hl.ne', one_mul] at loss
  simp only [update]
  linarith only [loss, parts b, parts B]

/-- The exact deficit in (2.13b) holds even beyond the box. -/
theorem deficit (hl : 0 < lam) (ht : 0 < t) :
    t - lam * F lam t (-t) = -lam * t ^ 2 / 2 ∧ -lam * t ^ 2 / 2 < 0 := by
  constructor
  · simp only [F, G, neg_neg, max_eq_left ht.le, max_self, min_self]
    rw [mul_add, ← mul_assoc lam (1 / lam), mul_one_div_cancel hl.ne']
    ring
  · exact div_neg_of_neg_of_pos (mul_neg_of_neg_of_pos (neg_neg_of_pos hl)
      (pow_pos ht 2)) (by norm_num)

theorem exceeds_cost (hl : 0 < lam) (ht : 0 < t) :
    max (max t (-(-t))) 0 < lam * F lam t (-t) := by
  rw [neg_neg, max_self, max_eq_left ht.le]
  exact sub_neg.mp ((deficit hl ht).1.trans_lt (deficit hl ht).2)

theorem not_cost (hl : 0 < lam) : ¬ Cost (F lam) lam := by
  have hr : 0 < 1 / lam := one_div_pos.mpr hl
  have hb : lam * |1 / lam| ≤ 1 := by rw [abs_of_pos hr, mul_one_div_cancel hl.ne']
  intro hk
  exact (exceeds_cost hl hr).not_ge (hk _ _ hb (by rwa [abs_neg])).2

def peak (t : ℝ) (j : ℤ) : ℝ := if j = 0 then t else 0

theorem peak_slopes (ht : 0 < t) (j : ℤ) : |D (peak t) j| ≤ t := by
  unfold D peak
  split_ifs <;> simp [abs_of_pos ht, ht.le]

theorem peak_admissible (hl : 0 < lam) (ht : 0 < t) (hbox : t ≤ 1 / lam) :
    Admissible lam (peak t) := by
  intro j
  rw [mul_comm, ← le_div_iff₀ hl]
  exact (peak_slopes ht j).trans hbox

theorem peak_lower (ht : 0 < t) : ∀ j, 0 ≤ peak t j := by
  intro j
  unfold peak
  split
  · exact ht.le
  · exact le_rfl

theorem peak_step (hl : 0 < lam) (ht : 0 < t) :
    T (F lam) lam (peak t) 0 = -lam * t ^ 2 / 2 := by
  simpa [T, D, peak] using (deficit hl ht).1

theorem lower_lost (hl : 0 < lam) (ht : 0 < t) (hbox : t ≤ 1 / lam) :
    Admissible lam (peak t) ∧ (∀ j, 0 ≤ peak t j) ∧ ¬ ∀ j, 0 ≤ T (F lam) lam (peak t) j := by
  refine ⟨peak_admissible hl ht hbox, peak_lower ht, fun h => ?_⟩
  exact (deficit hl ht).2.not_ge ((h 0).trans_eq (peak_step hl ht))

/-- At half the radius every slope is strictly inside the box. -/
theorem half_radius (hl : 0 < lam) :
    let P := peak ((1 / lam) / 2)
    (∀ j, lam * |D P j| < 1) ∧ (∀ j, 0 ≤ P j) ∧ ¬ ∀ j, 0 ≤ T (F lam) lam P j := by
  have hr := one_div_pos.mpr hl
  have ht := half_pos hr
  have hbox := half_lt_self hr
  refine ⟨fun j => ?_, (lower_lost hl ht hbox.le).2⟩
  rw [mul_comm, ← lt_div_iff₀ hl]
  exact (peak_slopes ht j).trans_lt hbox

end

end NumSpec.Primitive.Peak
