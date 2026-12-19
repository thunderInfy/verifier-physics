/-! Semantic correspondences and proofs for the supplied inverse CFL statement. -/

namespace IndependentInverse

open NumSpec.Rigidity

variable {F : Flux} {lam c t a b z : ℝ}

theorem isConsistent_iff : IsConsistent F ↔ Consistent F := Iff.rfl

theorem update_eq (F : Flux) (lam l x r : ℝ) :
    IndependentInverse.update F lam l x r = NumSpec.Rigidity.update F lam (l, x, r) := by
  simp only [IndependentInverse.update, NumSpec.Rigidity.update]
  ring

theorem inBox_iff (hlam : 0 < lam) (c l x r : ℝ) :
    InBox (c / lam) l x r ↔ NumSpec.inBox lam c (l, x, r) := by
  simp only [InBox, NumSpec.inBox, ← le_div_iff₀' hlam, abs_le]

theorem supportsCFL_iff : SupportsCFL F c ↔ 0 < c ∧ UnderCFL F c := by
  apply and_congr_right
  intro _
  constructor
  · rintro h lam hlam ⟨l, x, r⟩ ⟨l', x', r'⟩ hu hv ⟨hl, hx, hr⟩
    rw [← update_eq, ← update_eq]
    exact h lam hlam l x r l' x' r' ((inBox_iff hlam ..).mpr hu)
      ((inBox_iff hlam ..).mpr hv) hl hx hr
  · intro h lam hlam l x r l' x' r' hu hv hl hx hr
    rw [update_eq, update_eq]
    exact h lam hlam _ _ ((inBox_iff hlam ..).mp hu) ((inBox_iff hlam ..).mp hv) ⟨hl, hx, hr⟩

theorem fitsObservations_iff : FitsObservations F t a b z ↔ Joint.Values F t a b z := by
  constructor <;> rintro ⟨ha, hb, hz⟩ <;> refine ⟨?_, ?_, ?_⟩ <;> linarith only [ha, hb, hz]

theorem attainable_iff : Attainable t a b z c ↔
    0 < c ∧ ∃ F, Consistent F ∧ UnderCFL F c ∧ Joint.Values F t a b z := by
  simp only [Attainable, isConsistent_iff, fitsObservations_iff, supportsCFL_iff]
  constructor
  · rintro ⟨F, hf, hv, hc, hu⟩
    exact ⟨hc, F, hf, hu, hv⟩
  · rintro ⟨hc, F, hf, hu, hv⟩
    exact ⟨F, hf, hv, hc, hu⟩

theorem jointBounds_iff : JointBounds a b z c ↔ Joint.Feasible (1 / c - 1) a b z := by
  constructor
  · rintro ⟨⟨ha, had⟩, ⟨hb, hbd⟩, hz, hsum⟩
    exact ⟨ha, hb, hz, had, hbd, hsum⟩
  · rintro ⟨ha, hb, hz, had, hbd, hsum⟩
    exact ⟨⟨ha, had⟩, ⟨hb, hbd⟩, hz, hsum⟩

theorem feasibilityEquivalence : FeasibilityEquivalence := by
  intro t a b z c ht hc
  rw [attainable_iff, and_iff_right hc, jointBounds_iff, Joint.exists_iff hc ht]

private theorem optimal_pos (ha : 0 ≤ a) (b z : ℝ) : 0 < optimalCFL a b z :=
  one_div_pos.mpr (add_pos_of_pos_of_nonneg zero_lt_one
    (ha.trans ((le_max_left a b).trans (le_max_left _ _))))

theorem attainedOptimalValue : AttainedOptimalValue := by
  intro t a b z ht ha hb hz
  have best := Joint.radius_isGreatest ht ha hb hz
  exact ⟨attainable_iff.mpr ⟨optimal_pos ha b z, best.1⟩,
    fun _ hc => best.2 (attainable_iff.mp hc).2⟩

/-- Select a homogeneous quadratic by the order of p, q and zero.
The coefficients are valid for arbitrary parameters, even outside the feasible region. -/
theorem flux_piecewiseQuadratic (d a b z : ℝ) :
    IsPiecewiseQuadratic (Joint.flux d a b z) := by
  let u := min z (d - a)
  let v := z - u
  let piece : ℝ → ℝ → Fin 6 := fun p q =>
    if 0 ≤ p then
      if 0 ≤ q then (if p ≤ q then 0 else 1) else 2
    else
      if 0 ≤ q then 3 else (if p ≤ q then 4 else 5)
  -- Coefficients of p², pq and q², in selector order.
  let coeff : Fin 6 → ℝ × ℝ × ℝ :=
    ![((1 - u) / 2, u, -u / 2), ((1 + a) / 2, -a, a / 2),
      ((1 + a) / 2, 0, (1 + b) / 2), (-v / 2, 0, -u / 2),
      (-v / 2, v, (1 - v) / 2), (b / 2, -b, (1 + b) / 2)]
  refine ⟨6, piece, fun i =>
    ⟨(coeff i).1, (coeff i).2.1, (coeff i).2.2, 0, 0, 0, ?_⟩⟩
  intro p q hi
  subst i
  dsimp only [piece, Joint.flux, Joint.H, Joint.G, Sharp.E, Sharp.P]
  by_cases hp : 0 ≤ p
  · simp only [if_pos hp, max_eq_left hp, max_eq_right (neg_nonpos.mpr hp)]
    by_cases hq : 0 ≤ q
    · simp only [if_pos hq, max_eq_left hq, max_eq_right (neg_nonpos.mpr hq), sub_zero,
        max_eq_right (neg_nonpos.mpr hp)]
      by_cases h : p ≤ q
      · simp only [if_pos h, max_eq_right (sub_nonpos.mpr h), max_eq_left (sub_nonneg.mpr h)]
        dsimp [coeff, u]
        ring
      · have h' := le_of_not_ge h
        simp only [if_neg h, max_eq_right (sub_nonpos.mpr h'), max_eq_left (sub_nonneg.mpr h')]
        dsimp [coeff]
        ring
    · have h := le_of_not_ge hq
      simp only [if_neg hq, max_eq_right h, max_eq_left (neg_nonneg.mpr h), sub_zero,
        max_eq_left hp, max_eq_right (sub_nonpos.mpr (h.trans hp)),
        max_eq_right (sub_nonpos.mpr (neg_le_neg (h.trans hp)))]
      dsimp [coeff]
      ring
  · have h := le_of_not_ge hp
    simp only [if_neg hp, max_eq_right h, max_eq_left (neg_nonneg.mpr h)]
    by_cases hq : 0 ≤ q
    · simp only [if_pos hq, max_eq_left hq, max_eq_right (neg_nonpos.mpr hq), sub_zero,
        max_eq_right (sub_nonpos.mpr (h.trans hq)), max_eq_left (neg_nonneg.mpr h),
        max_eq_right (sub_nonpos.mpr (neg_le_neg (h.trans hq)))]
      dsimp [coeff, v, u]
      ring
    · have h' := le_of_not_ge hq
      simp only [if_neg hq, max_eq_right h', max_eq_left (neg_nonneg.mpr h'), sub_zero,
        max_eq_right h]
      by_cases hpq : p ≤ q
      · have hn := neg_le_neg hpq
        simp only [if_pos hpq, max_eq_right (sub_nonpos.mpr hn), max_eq_left (sub_nonneg.mpr hn)]
        dsimp [coeff, v, u]
        ring
      · have hn := neg_le_neg (le_of_not_ge hpq)
        simp only [if_neg hpq, max_eq_right (sub_nonpos.mpr hn), max_eq_left (sub_nonneg.mpr hn)]
        dsimp [coeff]
        ring

theorem simultaneousAttainment : SimultaneousAttainment := by
  intro a b z ha hb hz
  have hc := optimal_pos ha b z
  have feasible := (Joint.exists_iff hc zero_lt_one).mp
    (Joint.radius_isGreatest zero_lt_one ha hb hz).1
  obtain ⟨hf, hu, hv⟩ := Joint.simultaneous hc feasible
  exact ⟨_, flux_piecewiseQuadratic _ _ _ _, isConsistent_iff.mpr hf,
    supportsCFL_iff.mpr ⟨hc, hu⟩, fun t ht => fitsObservations_iff.mpr (hv t ht.le)⟩

theorem inverseCFL : InverseCFL :=
  ⟨feasibilityEquivalence, attainedOptimalValue, simultaneousAttainment⟩

end IndependentInverse
