/-! A fixed-ratio converse for lower bounds. Append to Primitive.lean. -/

namespace NumSpec.Primitive.Converse

noncomputable section

def Preserves (F : ℝ → ℝ → ℝ) (lam : ℝ) (P : ℤ → ℝ) : Prop :=
  ∀ r : ℝ, (∀ j, r ≤ T F lam P j) ↔ ∀ j, r ≤ P j

/-- Both flux conditions (2.13a,b) at this ratio. -/
def FluxConditions (F : ℝ → ℝ → ℝ) (lam : ℝ) : Prop :=
  (∀ u v : ℝ, -(1 / lam) ≤ u → u ≤ 0 → 0 ≤ v → v ≤ 1 / lam → F u v = 0) ∧
  (∀ t : ℝ, 0 ≤ t → t ≤ 1 / lam → lam * F t (-t) ≤ t)

def valley (lam : ℝ) (j : ℤ) : ℝ :=
  if j = 0 then 0 else if j = -1 ∨ j = 1 then 1 / lam else 2 * (1 / lam)

def peak (t : ℝ) (j : ℤ) : ℝ := if j = 0 then t else 0

def Tests (F : ℝ → ℝ → ℝ) (lam : ℝ) : Prop :=
  Preserves F lam (valley lam) ∧
  ∀ t : ℝ, 0 ≤ t → t ≤ 1 / lam → Preserves F lam (peak t)

variable {F : ℝ → ℝ → ℝ} {lam t : ℝ}

theorem D_valley (lam : ℝ) (j : ℤ) :
    D (valley lam) j =
      if j = -1 ∨ j = 0 then -(1 / lam) else if j = 1 ∨ j = 2 then 1 / lam else 0 := by
  unfold D valley
  split_ifs <;> first | omega | ring

theorem D_peak (t : ℝ) (j : ℤ) :
    D (peak t) j = if j = 0 then t else if j = 1 then -t else 0 := by
  unfold D peak
  split_ifs <;> first | omega | ring

theorem valley_finite (lam : ℝ) : (Function.support (D (valley lam))).Finite := by
  refine (show ({-1, 0, 1, 2} : Set ℤ).Finite by simp).subset ?_
  intro j hj
  change D (valley lam) j ≠ 0 at hj
  rw [D_valley] at hj
  simp only [Set.mem_insert_iff, Set.mem_singleton_iff]
  split_ifs at hj <;> first | omega | contradiction

theorem peak_finite (t : ℝ) : (Function.support (D (peak t))).Finite := by
  refine (show ({0, 1} : Set ℤ).Finite by simp).subset ?_
  intro j hj
  change D (peak t) j ≠ 0 at hj
  rw [D_peak] at hj
  simp only [Set.mem_insert_iff, Set.mem_singleton_iff]
  split_ifs at hj <;> first | omega | contradiction

private theorem slopes (hl : 0 < lam) (ht : 0 ≤ t) (hb : t ≤ 1 / lam) :
    lam * |t| ≤ 1 ∧ lam * |-t| ≤ 1 := by
  rw [abs_neg, abs_of_nonneg ht, mul_comm]
  exact ⟨(le_div_iff₀ hl).mp hb, (le_div_iff₀ hl).mp hb⟩

theorem valley_admissible (hl : 0 < lam) : Admissible lam (valley lam) := by
  obtain ⟨hp, hn⟩ := slopes hl (one_div_pos.mpr hl).le le_rfl
  intro j
  rw [D_valley]
  split_ifs <;> first | exact hn | exact hp | simp

theorem peak_admissible (hl : 0 < lam) (ht : 0 ≤ t) (hb : t ≤ 1 / lam) :
    Admissible lam (peak t) := by
  obtain ⟨hp, hn⟩ := slopes hl ht hb
  intro j
  rw [D_peak]
  split_ifs <;> first | exact hp | exact hn | simp

/-- Vary the left input of one row and the right input of another. -/
theorem flux_le (hl : 0 < lam) (hm : MonoAt F lam) {u v a b : ℝ}
    (hu : lam * |u| ≤ 1) (hv : lam * |v| ≤ 1)
    (ha : lam * |a| ≤ 1) (hb : lam * |b| ≤ 1)
    (hua : u ≤ a) (hbv : b ≤ v) : F u v ≤ F a b := by
  have h₁ := hm (u, v, v) (a, v, v) ⟨hu, hv, hv⟩ ⟨ha, hv, hv⟩ ⟨hua, le_rfl, le_rfl⟩
  have h₂ := hm (a, a, b) (a, a, v) ⟨ha, ha, hb⟩ ⟨ha, ha, hv⟩ ⟨le_rfl, le_rfl, hbv⟩
  simp only [update] at h₁ h₂
  apply le_of_mul_le_mul_left _ hl
  linarith only [h₁, h₂]

theorem cost_iff_flux (hl : 0 < lam) (hm : MonoAt F lam) :
    Cost F lam ↔ FluxConditions F lam := by
  have hr := (one_div_pos.mpr hl).le
  constructor
  · intro hk
    constructor
    · intro u v hu hu0 hv0 hv
      have h := hk u v ((box_interval hl _).mpr ⟨hu, hu0.trans hr⟩)
        ((box_interval hl _).mpr ⟨(neg_nonpos.mpr hr).trans hv0, hv⟩)
      have hz := h.2.trans (max_le (max_le hu0 (neg_nonpos.mpr hv0)) le_rfl)
      exact (mul_eq_zero.mp (le_antisymm hz h.1)).resolve_left hl.ne'
    · intro t ht hb
      obtain ⟨hp, hn⟩ := slopes hl ht hb
      simpa only [neg_neg, max_self, max_eq_left ht] using (hk t (-t) hp hn).2
  · rintro ⟨hz, ht⟩ u v hu hv
    obtain ⟨hul, hur⟩ := (box_interval hl _).mp hu
    obtain ⟨hvl, hvr⟩ := (box_interval hl _).mp hv
    obtain ⟨hp, hn⟩ := slopes hl hr le_rfl
    have hlo := flux_le hl hm hn hp hu hv hul hvr
    rw [hz _ _ le_rfl (neg_nonpos.mpr hr) hr le_rfl] at hlo
    refine ⟨mul_nonneg hl.le hlo, ?_⟩
    let m := max (max u (-v)) 0
    have hm0 : 0 ≤ m := le_max_right _ _
    have hmr : m ≤ 1 / lam := max_le (max_le hur (neg_le.mp hvl)) hr
    obtain ⟨hmp, hmn⟩ := slopes hl hm0 hmr
    have hum : u ≤ m := (le_max_left _ _).trans (le_max_left _ _)
    have hvm : -v ≤ m := (le_max_right _ _).trans (le_max_left _ _)
    exact (mul_le_mul_of_nonneg_left (flux_le hl hm hu hv hmp hmn hum (neg_le.mp hvm))
      hl.le).trans (ht m hm0 hmr)

/-- The old lower bound zero survives at the summit. -/
theorem peak_bound (ht : 0 ≤ t) (hp : Preserves F lam (peak t)) :
    lam * F t (-t) ≤ t := by
  have h := (hp 0).mpr (by intro j; unfold peak; split <;> simp [ht]) 0
  simpa [T, D_peak, peak, sub_nonneg] using h

/-- The peak at the largest admissible height controls the flat part of the valley. -/
theorem valley_away (hl : 0 < lam) (hc : Consistent F) (hm : MonoAt F lam)
    (hmax : lam * F (1 / lam) (-(1 / lam)) ≤ 1 / lam) {j : ℤ} (hj : j ≠ 0) :
    1 / lam / 2 ≤ T F lam (valley lam) j := by
  have hr := one_div_pos.mpr hl
  have edge : 1 / lam - lam * ((1 / lam) ^ 2 / 2) = 1 / lam / 2 := by
    field_simp
    ring
  by_cases h : j = -1 ∨ j = 1
  · rcases h with rfl | rfl
    · norm_num [T, D_valley, valley, -one_div, hc (-(1 / lam)), neg_sq, edge]
    · norm_num [T, D_valley, valley, -one_div, hc (1 / lam), edge]
  have ha := valley_admissible hl
  obtain ⟨hp, hn⟩ := slopes hl hr.le le_rfl
  have hle := flux_le hl hm (ha j) (ha (j + 1)) hp hn
    ((box_interval hl _).mp (ha j)).2 ((box_interval hl _).mp (ha (j + 1))).1
  have hb := (mul_le_mul_of_nonneg_left hle hl.le).trans hmax
  unfold T
  rw [show valley lam j = 2 * (1 / lam) by simp [valley, hj, h]]
  linarith only [hb, hr]

/-- A positive center after the step would give a new positive lower bound. -/
theorem valley_corner (hl : 0 < lam) (hc : Consistent F) (hm : MonoAt F lam)
    (hmax : lam * F (1 / lam) (-(1 / lam)) ≤ 1 / lam)
    (hv : Preserves F lam (valley lam)) : F (-(1 / lam)) (1 / lam) = 0 := by
  have hr := one_div_pos.mpr hl
  let c := T F lam (valley lam) 0
  have hpos : 0 ≤ c := (hv 0).mpr (by
    intro j
    unfold valley
    split_ifs <;> linarith only [hr]) 0
  have hmin : ∀ j, min c (1 / lam / 2) ≤ T F lam (valley lam) j := by
    intro j
    by_cases hj : j = 0
    · subst j
      exact min_le_left _ _
    · exact (min_le_right _ _).trans (valley_away hl hc hm hmax hj)
  have hzero : min c (1 / lam / 2) ≤ 0 := by
    simpa [valley] using (hv _).mp hmin 0
  have hc0 : c = 0 := le_antisymm
    ((min_le_iff.mp hzero).resolve_right (not_le.mpr (half_pos hr))) hpos
  have hz : lam * F (-(1 / lam)) (1 / lam) = 0 := by
    simpa [c, T, D_valley, valley] using hc0
  exact (mul_eq_zero.mp hz).resolve_left hl.ne'

theorem flux_of_tests (hl : 0 < lam) (hc : Consistent F) (hm : MonoAt F lam)
    (h : Tests F lam) : FluxConditions F lam := by
  have ht (t : ℝ) (ht : 0 ≤ t) (hb : t ≤ 1 / lam) :=
    peak_bound ht (h.2 t ht hb)
  refine ⟨?_, ht⟩
  intro u v hu hu0 hv0 hv
  have hr := (one_div_pos.mpr hl).le
  have hcorner := valley_corner hl hc hm (ht _ hr le_rfl) h.1
  have h0 : lam * |(0 : ℝ)| ≤ 1 := by simp
  have hu' := (box_interval hl u).mpr ⟨hu, hu0.trans hr⟩
  have hv' := (box_interval hl v).mpr ⟨(neg_nonpos.mpr hr).trans hv0, hv⟩
  obtain ⟨hp, hn⟩ := slopes hl hr le_rfl
  have h00 : F 0 0 = 0 := by norm_num [hc 0]
  exact le_antisymm ((flux_le hl hm hu' hv' h0 h0 hu0 hv0).trans h00.le)
    (hcorner.ge.trans (flux_le hl hm hn hp hu' hv' hu hv))

theorem cost_iff_tests (hl : 0 < lam) (hc : Consistent F) (hm : MonoAt F lam) :
    Cost F lam ↔ Tests F lam := by
  constructor
  · intro hk
    exact ⟨lower_step hk (valley_admissible hl),
      fun _ ht hb => lower_step hk (peak_admissible hl ht hb)⟩
  · exact fun h => (cost_iff_flux hl hm).mpr (flux_of_tests hl hc hm h)

theorem cost_iff_finite (hl : 0 < lam) (hc : Consistent F) (hm : MonoAt F lam) :
    Cost F lam ↔ ∀ P, Admissible lam P → (Function.support (D P)).Finite → Preserves F lam P := by
  constructor
  · exact fun hk _ hp _ => lower_step hk hp
  · intro h
    exact (cost_iff_tests hl hc hm).mpr
      ⟨h _ (valley_admissible hl) (valley_finite lam),
        fun t ht hb => h _ (peak_admissible hl ht hb) (peak_finite t)⟩

theorem cost_iff_preserves (hl : 0 < lam) (hc : Consistent F) (hm : MonoAt F lam) :
    Cost F lam ↔ ∀ P, Admissible lam P → Preserves F lam P := by
  constructor
  · exact fun hk _ hp => lower_step hk hp
  · exact fun h => (cost_iff_finite hl hc hm).mpr (fun P hp _ => h P hp)

theorem cost_iff_iterates (hl : 0 < lam) (hc : Consistent F) (hm : MonoAt F lam) :
    Cost F lam ↔ ∀ P, Admissible lam P → ∀ (n : ℕ) (r : ℝ),
      (∀ j, r ≤ (T F lam)^[n] P j) ↔ ∀ j, r ≤ P j := by
  constructor
  · exact fun hk _ hp => lower_iterate hl hc hm hk hp
  · intro h
    apply (cost_iff_preserves hl hc hm).mpr
    intro P hp r
    simpa using h P hp 1 r

end

#print axioms D_valley
#print axioms D_peak
#print axioms valley_finite
#print axioms peak_finite
#print axioms valley_admissible
#print axioms peak_admissible
#print axioms flux_le
#print axioms cost_iff_flux
#print axioms peak_bound
#print axioms valley_away
#print axioms valley_corner
#print axioms flux_of_tests
#print axioms cost_iff_tests
#print axioms cost_iff_finite
#print axioms cost_iff_preserves
#print axioms cost_iff_iterates

end NumSpec.Primitive.Converse
