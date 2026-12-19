/-! A single corner test for Burgers primitives under a positive CFL certificate.
Append to Checker, Rigidity, Primitive and Converse. -/

namespace NumSpec.Primitive.Corner

noncomputable section

variable {F : ℝ → ℝ → ℝ} {c lam : ℝ} {P : ℤ → ℝ}

section Peaks

variable (h : Rigidity.UnderCFL F c) (hc : 0 < c)
include h hc

/-- Move the two arguments separately. In each center comparison the unused
interface contributes a nonnegative increment. -/
theorem peak_increments {x y : ℝ} (hx : 0 ≤ x) (hxy : x ≤ y) :
    c * (F y (-y) - F x (-y)) ≤ y * (y - x) ∧
    c * (F x (-y) - F x (-x)) ≤ y * (y - x) := by
  rcases (hx.trans hxy).eq_or_lt with hy | hy
  · have he : x = y := le_antisymm hxy (hy.symm.le.trans hx)
    simp [he]
  have bx : |x| ≤ y := (abs_of_nonneg hx).le.trans hxy
  have by' : |y| ≤ y := (abs_of_pos hy).le
  have bn : |-y| ≤ y := by rwa [abs_neg]
  constructor
  · have cmp := h.center hc hy bx bn bx by' hxy
    linarith only [cmp, mul_le_mul_of_nonneg_left (h.right_anti hc x hxy) hc.le]
  · have cmp := h.center hc hy bx bn bn (show |-x| ≤ y by rwa [abs_neg]) (neg_le_neg hxy)
    have drop : F (-y) (-y) ≤ F (-x) (-y) := h.left_mono hc (-y) (neg_le_neg hxy)
    linarith only [cmp, mul_le_mul_of_nonneg_left drop hc.le]

theorem peak_upper (hf : Rigidity.Consistent F) {t : ℝ} (ht : 0 ≤ t) :
    c * F t (-t) ≤ t ^ 2 := by
  have bound := Rigidity.quadratic_increment (g := fun x => c * F x (-x) - x ^ 2)
      (K := 1) ht (by
        intro x y hx hxy _
        obtain ⟨h₁, h₂⟩ := peak_increments h hc hx hxy
        linarith only [h₁, h₂])
  simpa [hf.zero, sub_nonpos] using bound

theorem peak_cost (hf : Rigidity.Consistent F) (hl : 0 < lam)
    {t : ℝ} (ht : 0 ≤ t) (hb : t ≤ c / lam) : lam * F t (-t) ≤ t := by
  apply le_of_mul_le_mul_left _ hc
  linarith only [mul_le_mul_of_nonneg_left (peak_upper h hc hf ht) hl.le,
    mul_le_mul_of_nonneg_right ((le_div_iff₀ hl).mp hb) ht]

end Peaks

/-- The box scales with c. The time step in T is always lam. -/
def AdmissibleAt (c lam : ℝ) (P : ℤ → ℝ) : Prop :=
  ∀ j, lam * |D P j| ≤ c

private theorem rescale (hc : 0 < c) (x : ℝ) :
    lam / c * |x| ≤ 1 ↔ lam * |x| ≤ c := by
  rw [div_mul_eq_mul_div, div_le_iff₀ hc, one_mul]

theorem admissible_iff (hc : 0 < c) :
    AdmissibleAt c lam P ↔ Admissible (lam / c) P :=
  forall_congr' fun _ => (rescale hc _).symm

private theorem interval (hl : 0 < lam) (x : ℝ) :
    lam * |x| ≤ c ↔ -(c / lam) ≤ x ∧ x ≤ c / lam := by
  rw [mul_comm, ← le_div_iff₀ hl, abs_le]

section Box

variable (h : Rigidity.UnderCFL F c) (hc : 0 < c) (hl : 0 < lam)
include h hc hl

theorem admissible_step (hp : AdmissibleAt c lam P) : AdmissibleAt c lam (T F lam P) := by
  let R := c / lam
  have hneg : -R ≤ R := neg_le_self (div_pos hc hl).le
  have lo := (interval (c := c) hl (-R)).mpr ⟨le_rfl, hneg⟩
  have hi := (interval (c := c) hl R).mpr ⟨hneg, le_rfl⟩
  have fixed (x : ℝ) : Rigidity.update F lam (x, x, x) = x := by simp [Rigidity.update]
  have bounds (i : ℤ) := (interval hl _).mp (hp i)
  intro j
  rw [D_T, interval hl]
  let row := (D P (j - 1), D P j, D P (j + 1))
  have hb : inBox lam c row := ⟨hp _, hp _, hp _⟩
  constructor
  · exact (fixed (-R)).symm.le.trans (h lam hl (-R, -R, -R) row ⟨lo, lo, lo⟩ hb
      ⟨(bounds _).1, (bounds _).1, (bounds _).1⟩)
  · exact (h lam hl row (R, R, R) hb ⟨hi, hi, hi⟩
      ⟨(bounds _).2, (bounds _).2, (bounds _).2⟩).trans (fixed R).le

theorem admissible_iterate (hp : AdmissibleAt c lam P) (n : ℕ) :
    AdmissibleAt c lam ((T F lam)^[n] P) := by
  induction n with
  | zero => exact hp
  | succ n ih =>
    rw [Function.iterate_succ_apply']
    exact admissible_step h hc hl ih

variable (hf : Rigidity.Consistent F)
include hf

/-- The upper bound is independent of the corner test. -/
theorem decrement_upper {p q : ℝ} (hp : lam * |p| ≤ c) (hq : lam * |q| ≤ c) :
    lam * F p q ≤ max (max p (-q)) 0 := by
  let M := max (max p (-q)) 0
  have hm : 0 ≤ M := le_max_right _ _
  have hb : M ≤ c / lam := max_le (max_le ((interval hl _).mp hp).2
    (neg_le.mp ((interval hl _).mp hq).1)) (div_pos hc hl).le
  have hpm : p ≤ M := (le_max_left _ _).trans (le_max_left _ _)
  have hqm : -q ≤ M := (le_max_right _ _).trans (le_max_left _ _)
  have cmp : F p q ≤ F M (-M) :=
    (h.left_mono hc q hpm).trans (h.right_anti hc M (neg_le.mp hqm))
  exact (mul_le_mul_of_nonneg_left cmp hl.le).trans (peak_cost h hc hf hl hm hb)

section Vanishing

variable (hz : F (-(c / lam)) (c / lam) = 0)
include hz

theorem decrement_bounds {p q : ℝ} (hp : lam * |p| ≤ c) (hq : lam * |q| ≤ c) :
    0 ≤ lam * F p q ∧ lam * F p q ≤ max (max p (-q)) 0 := by
  have cmp : F (-(c / lam)) (c / lam) ≤ F p q :=
    (h.left_mono hc _ ((interval hl _).mp hp).1).trans
      (h.right_anti hc p ((interval hl _).mp hq).2)
  exact ⟨mul_nonneg hl.le (hz.ge.trans cmp), decrement_upper h hc hl hf hp hq⟩

/-- Rescale only to apply the local cost lemma. -/
theorem scaled_cost : Cost (fun p q => c * F p q) (lam / c) := by
  intro p q hp hq
  rw [← mul_assoc, div_mul_cancel₀ _ hc.ne']
  exact decrement_bounds h hc hl hf hz ((rescale hc p).mp hp) ((rescale hc q).mp hq)

theorem lower_step (hp : AdmissibleAt c lam P) : Converse.Preserves F lam P := by
  have eq : T (fun p q => c * F p q) (lam / c) P = T F lam P := by
    funext j
    unfold T
    rw [← mul_assoc, div_mul_cancel₀ _ hc.ne']
  intro r
  rw [← eq]
  exact Primitive.lower_step (scaled_cost h hc hl hf hz) ((admissible_iff hc).mp hp) r

theorem lower_iterate (hp : AdmissibleAt c lam P) (n : ℕ) (r : ℝ) :
    (∀ j, r ≤ (T F lam)^[n] P j) ↔ ∀ j, r ≤ P j := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [Function.iterate_succ_apply',
      lower_step h hc hl hf hz (admissible_iterate h hc hl hp n) r, ih]

theorem minimum_fixed (hp : AdmissibleAt c lam P) (i : ℤ) (hi : ∀ j, P i ≤ P j) (n : ℕ) :
    (T F lam)^[n] P i = P i := by
  induction n with
  | zero => rfl
  | succ n ih =>
    refine le_antisymm ?_ ((lower_iterate h hc hl hf hz hp (n + 1) (P i)).mpr hi i)
    rw [Function.iterate_succ_apply']
    have ha := admissible_iterate h hc hl hp n
    exact (sub_le_self _ (decrement_bounds h hc hl hf hz (ha i) (ha (i + 1))).1).trans ih.le

end Vanishing

end Box

open Converse

theorem valley_in_box (hc : 0 < c) (hl : 0 < lam) :
    AdmissibleAt c lam (valley (lam / c)) :=
  (admissible_iff hc).mpr (valley_admissible (div_pos hl hc))

theorem valley_center (F : ℝ → ℝ → ℝ) (c lam : ℝ) :
    T F lam (valley (lam / c)) 0 = -(lam * F (-(c / lam)) (c / lam)) := by
  simp [T, D_valley, valley, one_div]

theorem valley_far (hf : Rigidity.Consistent F) {j : ℤ} (hj : j < -2 ∨ 2 < j) :
    T F lam (valley (lam / c)) j = 2 * (c / lam) := by
  simp only [T, D_valley, valley]
  split_ifs <;> first | omega | simp [hf.zero, one_div]

section Decision

variable (h : Rigidity.UnderCFL F c) (hc : 0 < c) (hl : 0 < lam) (hf : Rigidity.Consistent F)
include h hc hl hf

/-- At both shoulders, even the largest admissible decrement leaves height R. -/
theorem valley_outer {j : ℤ} (hj : j ≤ -2 ∨ 2 ≤ j) :
    c / lam ≤ T F lam (valley (lam / c)) j := by
  have ha := valley_in_box hc hl
  have bound := (decrement_upper h hc hl hf (ha j) (ha (j + 1))).trans
    (max_le (max_le ((interval hl _).mp (ha j)).2
      (neg_le.mp ((interval hl _).mp (ha (j + 1))).1)) (div_pos hc hl).le)
  have height : valley (lam / c) j = 2 * (c / lam) := by
    unfold valley
    split_ifs <;> first | omega | simp [one_div]
  unfold T
  rw [height]
  linarith only [bound]

theorem valley_away {j : ℤ} (hj : j ≠ 0) :
    c / lam / 2 ≤ T F lam (valley (lam / c)) j := by
  have hr := div_pos hc hl
  have edge : c / lam / 2 ≤ c / lam - lam * ((c / lam) ^ 2 / 2) := by
    have id : lam * (c / lam) = c := mul_div_cancel₀ c hl.ne'
    rw [sq, ← mul_div_assoc, ← mul_assoc, id]
    linarith only [mul_le_mul_of_nonneg_right (h.cfl_le_one hc hf) hr.le]
  by_cases near : j = -1 ∨ j = 1
  · rcases near with rfl | rfl
    · simpa [T, D_valley, valley, one_div, hf (-(c / lam))] using edge
    · simpa [T, D_valley, valley, one_div, hf (c / lam)] using edge
  exact (half_le_self hr.le).trans (valley_outer h hc hl hf (by omega))

/-- A single finite-slope valley gains the displayed strictly positive lower bound. -/
theorem valley_witness (hne : F (-(c / lam)) (c / lam) ≠ 0) :
    let V := valley (lam / c)
    let r := min (-(lam * F (-(c / lam)) (c / lam))) (c / lam / 2)
    AdmissibleAt c lam V ∧ (Function.support (D V)).Finite ∧
      0 < r ∧ (∀ j, r ≤ T F lam V j) ∧ ¬ (∀ j, r ≤ V j) := by
  have hr := div_pos hc hl
  have hn := lt_of_le_of_ne (h.mixed_nonpos hc hf (neg_nonpos.mpr hr.le) hr.le) hne
  have positive := lt_min (neg_pos.mpr (mul_neg_of_pos_of_neg hl hn)) (half_pos hr)
  refine ⟨valley_in_box hc hl, valley_finite _, positive, ?_, ?_⟩
  · intro j
    by_cases hj : j = 0
    · subst j
      rw [valley_center]
      exact min_le_left _ _
    exact (min_le_right _ _).trans (valley_away h hc hl hf hj)
  · intro old
    exact positive.not_ge (by simpa [valley] using old 0)

theorem corner_iff_valley :
    F (-(c / lam)) (c / lam) = 0 ↔ Preserves F lam (valley (lam / c)) := by
  refine ⟨fun hz => lower_step h hc hl hf hz (valley_in_box hc hl), ?_⟩
  intro hv
  by_contra hne
  obtain ⟨_, _, _, after, before⟩ := valley_witness h hc hl hf hne
  exact before ((hv _).mp after)

theorem corner_iff_preserves :
    F (-(c / lam)) (c / lam) = 0 ↔ ∀ P, AdmissibleAt c lam P → Preserves F lam P := by
  exact ⟨fun hz _ hp => lower_step h hc hl hf hz hp,
    fun all => (corner_iff_valley h hc hl hf).mpr (all _ (valley_in_box hc hl))⟩

theorem corner_iff_iterates :
    F (-(c / lam)) (c / lam) = 0 ↔ ∀ P, AdmissibleAt c lam P → ∀ (n : ℕ) (r : ℝ),
      (∀ j, r ≤ (T F lam)^[n] P j) ↔ ∀ j, r ≤ P j := by
  refine ⟨fun hz _ hp => lower_iterate h hc hl hf hz hp, ?_⟩
  intro all
  apply (corner_iff_preserves h hc hl hf).mpr
  intro P hp r
  simpa using all P hp 1 r

theorem corner_iff_finite :
    F (-(c / lam)) (c / lam) = 0 ↔ ∀ P, AdmissibleAt c lam P →
      (Function.support (D P)).Finite → Preserves F lam P := by
  exact ⟨fun hz _ hp _ => lower_step h hc hl hf hz hp,
    fun all => (corner_iff_valley h hc hl hf).mpr (all _ (valley_in_box hc hl) (valley_finite _))⟩

end Decision

def TwoHomogeneous (F : ℝ → ℝ → ℝ) : Prop :=
  ∀ s p q : ℝ, 0 < s → F (s * p) (s * q) = s ^ 2 * F p q

theorem unit_iff_corner (hs : TwoHomogeneous F) {R : ℝ} (hr : 0 < R) :
    F (-1) 1 = 0 ↔ F (-R) R = 0 := by
  have scale := hs R (-1) 1 hr
  rw [mul_neg_one, mul_one] at scale
  rw [scale, mul_eq_zero, or_iff_right (pow_ne_zero 2 hr.ne')]

section Ratios

variable (h : Rigidity.UnderCFL F c) (hc : 0 < c) (hf : Rigidity.Consistent F)
include h hc hf

theorem homogeneous_iff_preserves (hl : 0 < lam) (hs : TwoHomogeneous F) :
    F (-1) 1 = 0 ↔ ∀ P, AdmissibleAt c lam P → Preserves F lam P :=
  (unit_iff_corner hs (div_pos hc hl)).trans (corner_iff_preserves h hc hl hf)

theorem homogeneous_iff_iterates (hl : 0 < lam) (hs : TwoHomogeneous F) :
    F (-1) 1 = 0 ↔ ∀ P, AdmissibleAt c lam P → ∀ (n : ℕ) (r : ℝ),
      (∀ j, r ≤ (T F lam)^[n] P j) ↔ ∀ j, r ≤ P j :=
  (unit_iff_corner hs (div_pos hc hl)).trans (corner_iff_iterates h hc hl hf)

/-- Every positive radius occurs at ratio c / t. -/
theorem diagonal_iff_all_ratios :
    (∀ t : ℝ, 0 ≤ t → F (-t) t = 0) ↔
    ∀ lam : ℝ, 0 < lam → ∀ P, AdmissibleAt c lam P → Preserves F lam P := by
  constructor
  · exact fun hz _ hl => (corner_iff_preserves h hc hl hf).mp (hz _ (div_pos hc hl).le)
  intro all t ht
  rcases ht.eq_or_lt with rfl | ht
  · simpa using hf.zero
  have hl := div_pos hc ht
  have hz := (corner_iff_preserves h hc hl hf).mpr (all _ hl)
  rwa [div_div_cancel₀ hc.ne'] at hz

end Ratios

end

end NumSpec.Primitive.Corner
