/-! From the normalized four-observation theorem to the supplied raw statement. -/

namespace IndependentFour

open NumSpec.Rigidity

noncomputable section

variable {F : ℝ → ℝ → ℝ} {lam c t A B C W : ℝ}

theorem consistent_iff : Consistent F ↔ NumSpec.Rigidity.Consistent F := Iff.rfl

theorem update_eq (F : ℝ → ℝ → ℝ) (lam l x r : ℝ) :
    H F lam l x r = update F lam (l, x, r) := by
  simp only [H, update]
  ring

theorem inBox_iff (hlam : 0 < lam) (c l x r : ℝ) :
    (l ∈ Set.Icc (-c / lam) (c / lam) ∧ x ∈ Set.Icc (-c / lam) (c / lam) ∧
      r ∈ Set.Icc (-c / lam) (c / lam)) ↔ NumSpec.inBox lam c (l, x, r) := by
  simp only [Set.mem_Icc, neg_div, NumSpec.inBox, ← le_div_iff₀' hlam, abs_le]

theorem monotoneUpdates_iff : MonotoneUpdates F c ↔ UnderCFL F c := by
  constructor
  · rintro h lam hlam ⟨l, x, r⟩ ⟨l', x', r'⟩ hu hv ⟨hl, hx, hr⟩
    obtain ⟨u, v, w⟩ := (inBox_iff hlam ..).mpr hu
    obtain ⟨u', v', w'⟩ := (inBox_iff hlam ..).mpr hv
    rw [← update_eq, ← update_eq]
    exact h lam hlam l x r l' x' r' u v w u' v' w' hl hx hr
  · intro h lam hlam
    dsimp only
    intro l x r l' x' r' u v w u' v' w' hl hx hr
    rw [update_eq, update_eq]
    exact h lam hlam _ _ ((inBox_iff hlam ..).mp ⟨u, v, w⟩)
      ((inBox_iff hlam ..).mp ⟨u', v', w'⟩) ⟨hl, hx, hr⟩

def axis (t X : ℝ) := 2 * X / t ^ 2 - 1
def cross (t C : ℝ) := -2 * C / t ^ 2

theorem scaledObservations_iff (s : ℝ) :
    Observations F s ((s / t) ^ 2 * A) ((s / t) ^ 2 * B)
      ((s / t) ^ 2 * C) ((s / t) ^ 2 * W) ↔
    Joint.Values F s (axis t A) (axis t B) (cross t C) ∧ F s (-s) = W / t ^ 2 * s ^ 2 := by
  have coeff (X : ℝ) : axis t X * s ^ 2 / 2 + s ^ 2 / 2 = (s / t) ^ 2 * X := by
    rw [axis, div_pow]
    ring
  have neg : -(cross t C * s ^ 2 / 2) = (s / t) ^ 2 * C := by
    rw [cross, div_pow]
    ring
  have fourth : W / t ^ 2 * s ^ 2 = (s / t) ^ 2 * W := by rw [div_pow]; ring
  simp only [Observations, Joint.Values, sub_eq_iff_eq_add, neg_eq_iff_eq_neg, coeff, neg,
    fourth, and_assoc]

theorem observations_iff (ht : 0 < t) :
    Observations F t A B C W ↔
    Joint.Values F t (axis t A) (axis t B) (cross t C) ∧ F t (-t) = W / t ^ 2 * t ^ 2 := by
  simpa only [div_self ht.ne', one_pow, one_mul] using
    (scaledObservations_iff (F := F) (t := t) (A := A) (B := B) (C := C) (W := W) t)

theorem attains_iff (ht : 0 < t) :
    Attains F t A B C W c ↔
    0 < c ∧ NumSpec.Rigidity.Consistent F ∧ UnderCFL F c ∧
      Joint.Values F t (axis t A) (axis t B) (cross t C) ∧ F t (-t) = W / t ^ 2 * t ^ 2 := by
  rw [Attains, consistent_iff, observations_iff ht, monotoneUpdates_iff]
  exact and_congr_right fun _ => and_congr_right fun _ => and_comm

theorem attainable_iff (ht : 0 < t) :
    Attainable t A B C W c ↔
    0 < c ∧ ∃ F, NumSpec.Rigidity.Consistent F ∧ UnderCFL F c ∧
      Joint.Values F t (axis t A) (axis t B) (cross t C) ∧ F t (-t) = W / t ^ 2 * t ^ 2 := by
  simp only [Attainable, attains_iff ht, exists_and_left]

theorem dataConditions_iff (ht : 0 < t) :
    DataConditions t A B C W ↔
    0 ≤ axis t A ∧ 0 ≤ axis t B ∧ 0 ≤ cross t C ∧
      Four.L (axis t A) (axis t B) ≤ W / t ^ 2 := by
  have hT := pow_pos ht 2
  have sign (X : ℝ) : 0 ≤ axis t X ↔ t ^ 2 / 2 ≤ X := by
    rw [axis, sub_nonneg, le_div_iff₀ hT]
    constructor <;> intro h <;> linarith only [h]
  have coeff (X : ℝ) : (1 + axis t X) / 2 = X / t ^ 2 := by unfold axis; ring
  have hz : 0 ≤ cross t C ↔ C ≤ 0 := by
    rw [cross, le_div_iff₀ hT, zero_mul]
    constructor <;> intro h <;> linarith only [h]
  simp only [DataConditions, ge_iff_le, sign, hz, Four.L, coeff, max_le_iff,
    div_le_div_iff_of_pos_right hT]

/-- The five terms agree for any data, before any feasibility hypothesis. -/
theorem maximum_eq (ht : 0 < t) :
    M t A B C W / t ^ 2 =
      Four.M (axis t A) (axis t B) (cross t C) (W / t ^ 2) := by
  have divMax (d : ℝ) (hd : 0 < d) (x y : ℝ) : max x y / d = max (x / d) (y / d) :=
    (show Monotone (fun u : ℝ => u / d) from
      fun _ _ h => div_le_div_of_nonneg_right h hd.le).map_max
  have addMax (d x y : ℝ) : d + max x y = max (d + x) (d + y) :=
    (show Monotone (fun u : ℝ => d + u) from fun _ _ h => add_le_add le_rfl h).map_max
  have diff : |axis t A - axis t B| = 2 * |A - B| / t ^ 2 := by
    rw [show axis t A - axis t B = 2 * (A - B) / t ^ 2 by unfold axis; ring,
      abs_div, abs_mul, abs_of_pos (pow_pos ht 2), abs_of_pos (by norm_num : (0 : ℝ) < 2)]
  simp only [M, Four.M, Four.D, Four.m, diff, divMax _ (pow_pos ht 2),
    divMax _ (by norm_num : (0 : ℝ) < 2), addMax, max_assoc]
  refine congrArg₂ max ?_ (congrArg₂ max ?_ (congrArg₂ max ?_ (congrArg₂ max ?_ ?_)))
  · unfold axis
    ring
  · unfold axis
    ring
  · unfold axis cross
    ring
  · unfold cross
    ring
  · rw [sub_div, div_right_comm (t ^ 2) 2 (t ^ 2), div_self (pow_pos ht 2).ne']
    ring

theorem maximum_pos (ht : 0 < t) (h : DataConditions t A B C W) : 0 < M t A B C W := by
  have ha : 0 < 2 * A := by linarith only [pow_pos ht 2, h.1]
  exact ha.trans_le ((le_max_left _ _).trans (le_max_left _ _))

theorem upper_eq (ht : 0 < t) (h : DataConditions t A B C W) :
    t ^ 2 / M t A B C W =
      1 / Four.M (axis t A) (axis t B) (cross t C) (W / t ^ 2) := by
  have hp := maximum_pos ht h
  rw [← maximum_eq ht, eq_div_iff (div_pos hp (pow_pos ht 2)).ne',
    div_mul_div_cancel₀ hp.ne', div_self (pow_pos ht 2).ne']

theorem positive_iff (ht : 0 < t) :
    (∃ c, Attainable t A B C W c) ↔ DataConditions t A B C W := by
  simp only [attainable_iff ht, Four.positive_iff ht, dataConditions_iff ht]

theorem inadmissible (ht : 0 < t) (h : ¬ DataConditions t A B C W) :
    ¬ Attainable t A B C W c :=
  fun hc => h ((positive_iff ht).mp ⟨c, hc⟩)

theorem attainable_interval (ht : 0 < t) (h : DataConditions t A B C W) :
    {c : ℝ | Attainable t A B C W c} = Set.Ioc 0 (t ^ 2 / M t A B C W) := by
  obtain ⟨ha, hb, hz, hl⟩ := (dataConditions_iff ht).mp h
  have hp := div_pos (maximum_pos ht h) (pow_pos ht 2)
  rw [maximum_eq ht] at hp
  ext c
  rw [Set.mem_setOf_eq, Set.mem_Ioc, attainable_iff ht, upper_eq ht h]
  apply and_congr_right
  intro hc
  rw [Four.exists_iff hc ht, and_iff_right ha, and_iff_right hb, and_iff_right hz,
    and_iff_right hl, le_div_iff₀ hc, le_div_iff₀' hp]

theorem simultaneous (ht : 0 < t) (h : DataConditions t A B C W) :
    ∃ F, Attains F t A B C W (t ^ 2 / M t A B C W) ∧
      ∀ s : ℝ, 0 < s → Observations F s ((s / t) ^ 2 * A) ((s / t) ^ 2 * B)
        ((s / t) ^ 2 * C) ((s / t) ^ 2 * W) := by
  obtain ⟨ha, hb, hz, hl⟩ := (dataConditions_iff ht).mp h
  obtain ⟨F, hf, hu, hv⟩ := Four.simultaneous ha hb hz hl
  rw [upper_eq ht h]
  exact ⟨F, (attains_iff ht).mpr ⟨Four.radius_pos ha, hf, hu, hv t ht⟩,
    fun s hs => (scaledObservations_iff s).mpr (hv s hs)⟩

theorem fourObservationClaim : FourObservationClaim := by
  intro t A B C W ht
  exact ⟨positive_iff ht, fun h => ⟨attainable_interval ht h, simultaneous ht h⟩⟩

end

end IndependentFour
