namespace NumSpec.Edge.Plateau

/-- Product of the positive part of the left state and the negative part of the right. -/
def base : Flux :=
  .mul (.max .L (.lit 0)) (.max (.sub (.lit 0) .R) (.lit 0))

/-- Subtract the excess of the left state over K. -/
def perturbed (K : ℚ) : Flux :=
  .sub base (.max (.sub .L (.lit K)) (.lit 0))

private theorem neighbors {lam a A b d D : ℝ} (hl : 0 < lam) (ha : a ≤ A) (hd : d ≤ D) :
    H base lam (a, b, d) ≤ H base lam (A, b, D) := by
  simp only [H, base, eval, Rat.cast_zero, zero_sub]
  exact sub_le_sub_left (mul_le_mul_of_nonneg_left (sub_le_sub
    (mul_le_mul_of_nonneg_left (max_le_max (neg_le_neg hd) le_rfl) (le_max_right _ _))
    (mul_le_mul_of_nonneg_right (max_le_max ha le_rfl) (le_max_right _ _))) hl.le) _

-- The coefficients are the right and left slopes at zero.
private theorem center (lam a b d : ℝ) :
    H base lam (a, b, d) =
      max b 0 * (1 - lam * max (-d) 0) - max (-b) 0 * (1 - lam * max a 0) := by
  simp only [H, base, eval, Rat.cast_zero, zero_sub]
  rcases le_total b 0 with hb | hb
  · rw [max_eq_right hb, max_eq_left (neg_nonneg.mpr hb)]
    ring
  · rw [max_eq_left hb, max_eq_right (neg_nonpos.mpr hb)]
    ring

private theorem base_safe {c : ℝ} (hc : c ≤ 1) : MonotoneUnderCFL base c := by
  rintro lam hl ⟨a, b, d⟩ ⟨A, B, D⟩ _ ⟨hA, _, hD⟩ ⟨ha, hb, hd⟩
  have slope {x : ℝ} (hx : lam * |x| ≤ c) : 0 ≤ 1 - lam * max x 0 :=
    sub_nonneg.mpr ((mul_le_mul_of_nonneg_left
      (max_le (le_abs_self x) (abs_nonneg x)) hl.le).trans (hx.trans hc))
  apply (neighbors (b := b) hl ha hd).trans
  rw [center, center]
  exact sub_le_sub
    (mul_le_mul_of_nonneg_right (max_le_max hb le_rfl) (slope (x := -D) (by rwa [abs_neg])))
    (mul_le_mul_of_nonneg_right (max_le_max (neg_le_neg hb) le_rfl) (slope hA))

private theorem base_drop {c : ℝ} (hc : 1 < c) :
    inBox c c (0, 0, -1) ∧ inBox c c (0, 1, -1) ∧ ordered ((0, 0, -1) : Triple ℝ) (0, 1, -1) ∧
    H base c (0, 1, -1) < H base c (0, 0, -1) := by
  have hp := zero_lt_one.trans hc
  norm_num [inBox, ordered, H, base, eval, hp.le, sub_neg.mpr hc]

theorem base_iff (c : ℝ) : MonotoneUnderCFL base c ↔ c ≤ 1 := by
  refine ⟨fun mono => le_of_not_gt fun hc => ?_, base_safe⟩
  obtain ⟨hu, hv, ho, drop⟩ := base_drop hc
  exact drop.not_ge (mono c (zero_lt_one.trans hc) _ _ hu hv ho)

private theorem nonpositive (f : Flux) {c : ℝ} (hc : c ≤ 0) : MonotoneUnderCFL f c := by
  intro lam hl u v hu hv _
  rcases hc.eq_or_lt with rfl | hneg
  · have zero (x : ℝ) (hx : lam * |x| ≤ 0) : x = 0 := by
      by_contra h
      exact (mul_pos hl (abs_pos.mpr h)).not_ge hx
    have origin (w : Triple ℝ) (hw : inBox lam 0 w) : w = (0, 0, 0) :=
      Prod.ext (zero _ hw.1) (Prod.ext (zero _ hw.2.1) (zero _ hw.2.2))
    rw [origin u hu, origin v hv]
  · exact (hneg.not_ge ((mul_nonneg hl.le (abs_nonneg _)).trans hu.1)).elim

theorem perturbed_iff {K : ℚ} (hK : 1 ≤ K) (c : ℝ) :
    MonotoneUnderCFL (perturbed K) c ↔ c ≤ 0 := by
  refine ⟨fun mono => le_of_not_gt fun hc => ?_, nonpositive _⟩
  have hk : 0 ≤ (K : ℝ) := by exact_mod_cast (zero_le_one.trans hK)
  have hp := add_pos_of_nonneg_of_pos hk zero_lt_one
  let lam := c / ((K : ℝ) + 1)
  have hl : 0 < lam := div_pos hc hp
  have top : lam * ((K : ℝ) + 1) = c := div_mul_cancel₀ _ hp.ne'
  have step : (K : ℝ) ≤ K + 1 := le_add_of_nonneg_right zero_le_one
  have low := (mul_le_mul_of_nonneg_left step hl.le).trans_eq top
  have hu : inBox lam c ((K : ℝ), 0, 0) := by simp [inBox, abs_of_nonneg hk, low, hc.le]
  have hv : inBox lam c ((K : ℝ) + 1, 0, 0) := by simp [inBox, abs_of_pos hp, top, hc.le]
  have h := mono lam hl _ _ hu hv ⟨step, le_rfl, le_rfl⟩
  simp [H, perturbed, base, eval, max_eq_right (neg_nonpos.mpr hk)] at h
  exact hl.not_ge h

theorem eval_eq {K : ℚ} {p : ℝ} (hp : p ≤ K) (q : ℝ) :
    eval p q (perturbed K) = eval p q base := by
  simp [perturbed, eval, max_eq_right (sub_nonpos.mpr hp)]

theorem holdsOn_base_iff {xs : List ℚ} (hn : -1 ∈ xs) (hz : 0 ∈ xs) (hp : 1 ∈ xs)
    (c : ℚ) : HoldsOn ⟨base, c⟩ xs ↔ c ≤ 1 := by
  constructor
  · intro mono
    apply le_of_not_gt
    intro hc
    have hc' : 1 < (c : ℝ) := by exact_mod_cast hc
    obtain ⟨hu, hv, ho, drop⟩ := base_drop hc'
    have h := mono c (zero_lt_one.trans hc') (0, 0, -1) (0, 1, -1) ⟨hz, hz, hn⟩ ⟨hz, hp, hn⟩
    simp only [toReal, Rat.cast_neg, Rat.cast_one, Rat.cast_zero] at h
    exact drop.not_ge (h hu hv ho)
  · intro hc lam hl u v _ _ hu hv ho
    exact base_safe (c := c) (by exact_mod_cast hc) lam hl _ _ hu hv ho

theorem holdsOn_perturbed_iff {K : ℚ} {xs : List ℚ} (bound : ∀ x ∈ xs, x ≤ K)
    (hn : -1 ∈ xs) (hz : 0 ∈ xs) (hp : 1 ∈ xs) (c : ℚ) :
    HoldsOn ⟨perturbed K, c⟩ xs ↔ c ≤ 1 := by
  have same (lam : ℝ) (u : Triple ℚ) (hu : OnLevels xs u) :
      H (perturbed K) lam (toReal u) = H base lam (toReal u) := by
    have ha : (u.1 : ℝ) ≤ K := by exact_mod_cast bound _ hu.1
    have hb : (u.2.1 : ℝ) ≤ K := by exact_mod_cast bound _ hu.2.1
    simp only [H, toReal, eval_eq ha, eval_eq hb]
  rw [← holdsOn_base_iff hn hz hp]
  constructor <;> intro mono lam hl u v hu hv bu bv ho
  · simpa only [same lam u hu, same lam v hv] using mono lam hl u v hu hv bu bv ho
  · rw [same lam u hu, same lam v hv]
    exact mono lam hl u v hu hv bu bv ho

private theorem optimum_one {f : Flux} {xs : List ℚ}
    (safe : ∀ c : ℚ, HoldsOn ⟨f, c⟩ xs ↔ c ≤ 1) :
    ∃ w, levelOptimum f xs = some (1, w) := by
  cases h : levelOptimum f xs with
  | none =>
    have bad := (safe 2).mp ((levelOptimum_none_iff f xs).mp h 2)
    norm_num at bad
  | some pair =>
    obtain ⟨r, w⟩ := pair
    obtain ⟨_, _, _, _, spec⟩ := levelOptimum_spec h
    have hr : r = 1 := le_antisymm
      ((safe r).mp ((spec r).1.mpr le_rfl)) ((spec 1).1.mp ((safe 1).mpr le_rfl))
    exact ⟨w, by rw [hr]⟩

theorem levelOptima {K : ℚ} {xs : List ℚ} (bound : ∀ x ∈ xs, x ≤ K)
    (hn : -1 ∈ xs) (hz : 0 ∈ xs) (hp : 1 ∈ xs) :
    (∃ w, levelOptimum base xs = some (1, w)) ∧
    (∃ w, levelOptimum (perturbed K) xs = some (1, w)) :=
  ⟨optimum_one (holdsOn_base_iff hn hz hp),
   optimum_one (holdsOn_perturbed_iff bound hn hz hp)⟩

private theorem upper (xs : List ℚ) : ∃ K : ℚ, 1 ≤ K ∧ ∀ x ∈ xs, x ≤ K := by
  induction xs with
  | nil => exact ⟨1, le_rfl, by simp⟩
  | cons a xs ih =>
    obtain ⟨K, hK, bound⟩ := ih
    refine ⟨max a K, hK.trans (le_max_right _ _), fun x hx => ?_⟩
    rcases List.mem_cons.mp hx with rfl | hx
    · exact le_max_left _ _
    · exact (bound x hx).trans (le_max_right _ _)

/-- One threshold works simultaneously for every anchored subset of the finite table. -/
theorem finite_plateau (xs : List ℚ) :
    ∃ K : ℚ, 1 ≤ K ∧
      (∀ p ∈ xs, ∀ q ∈ xs, eval (p : ℝ) q (perturbed K) = eval (p : ℝ) q base) ∧
      (∀ c : ℝ, MonotoneUnderCFL base c ↔ c ≤ 1) ∧
      (∀ c : ℝ, MonotoneUnderCFL (perturbed K) c ↔ c ≤ 0) ∧
      ∀ ys : List ℚ, ys ⊆ (-1 :: 0 :: 1 :: xs) → -1 ∈ ys → 0 ∈ ys → 1 ∈ ys →
        (∃ w, levelOptimum base ys = some (1, w)) ∧
        (∃ w, levelOptimum (perturbed K) ys = some (1, w)) := by
  obtain ⟨K, hK, bound⟩ := upper (-1 :: 0 :: 1 :: xs)
  refine ⟨K, hK, ?_, base_iff, perturbed_iff hK, fun ys sub => levelOptima
    (xs := ys) (fun x hx => bound x (sub hx))⟩
  intro p hp q _
  have h := bound p (by simp [hp])
  exact eval_eq (by exact_mod_cast h) _

end NumSpec.Edge.Plateau
