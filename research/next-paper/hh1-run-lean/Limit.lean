import Hh1Run

/-!
# Above 2/3 one step can fail

Two cells with g = 1: depth 1 with velocity `-V`, and depth `t²` with velocity `V + 1 - t`. Both have the speed
`V + 1`. With `t` small and `V` large the first cell loses nearly `3/2 (V + 1)` times `lam` in one step.
-/

namespace OneStep

/-- The start: cell 0, and the same state in every cell after it. -/
def apart (t V : ℝ) : Row := fun i => if i = 0 then (1, -V) else (t ^ 2, t ^ 2 * (V + 1 - t))

/-- No jump: the numerical flux is the flux. -/
theorem flux_same (g : ℝ) (U : State) : hh1.numericalFlux.1.value (pairEnv g U U) = U.2 := by
  rw [flux_fst]
  simp [strength1, strength2]

/-- Wave 2 between the two cells is fixed, and the right cell decides the size. -/
theorem apart_wave2 {t V c w e : ℝ} (h1 : t < 1) (hV : 2 ≤ V) (hc1 : c ≤ 1) (he1 : 1 ≤ e)
    (eV : V = t * e - w) (hy : (1 + t) * e = 2 * V + 1 - t) (ht : 0 < t) :
    fixedSpeed (w + c) (-V + 1) (e + w + t) = e + w + t - (w + c) := by
  have k := mul_nonneg (sub_nonneg.2 he1) (sub_nonneg.2 h1.le)
  have k' := mul_nonneg (by linarith : 0 ≤ e) (sub_nonneg.2 h1.le)
  refine max_eq_right (max_le (abs_le.2 ⟨?_, ?_⟩) ?_) <;> linarith

/-- The inequality in `flux_apart`, with the jump `Y` of the velocity. -/
theorem apart_gain {t V c z Y : ℝ} (ht : 0 < t) (h1 : t < 1) (hV : 2 ≤ V) (c0 : 2 / 3 ≤ c)
    (hy : Y = 2 * V + 1 - t) (hzc : z * c = t * Y) :
    V * (3 - 2 * t ^ 2) < V * (1 - t ^ 2) + (1 + t ^ 2) * Y - t * z := by
  have hY : 0 ≤ t * Y := mul_nonneg ht.le (by linarith)
  have hz : z ≤ 3 / 2 * (t * Y) := by
    refine le_of_mul_le_mul_right ?_ (by linarith : 0 < c)
    linarith [mul_nonneg hY (sub_nonneg.2 c0)]
  have htz := mul_le_mul_of_nonneg_left hz ht.le
  have ht2 : t ^ 2 < 1 := pow_lt_one₀ ht.le h1 two_ne_zero
  have k := mul_pos (sub_pos.2 h1) (by linarith : 0 < 1 - t ^ 2 / 2)
  subst hy
  linarith

/-- A lower bound on the depth flux between the two cells. -/
theorem flux_apart {t V : ℝ} (ht : 0 < t) (h1 : t < 1) (hV : 2 ≤ V) :
    V * (3 / 2 - t ^ 2) - V <
      hh1.numericalFlux.1.value (pairEnv 1 (1, -V) (t ^ 2, t ^ 2 * (V + 1 - t))) := by
  have h1t : 0 < 1 + t := by linarith
  obtain ⟨c, hc⟩ : ∃ c, c = √(1 * (1 + t ^ 2) / 2) := ⟨_, rfl⟩
  have c0 : 0 < c := by rw [hc]; positivity
  have hcc : 2 * c ^ 2 = 1 + t ^ 2 := by rw [hc, Real.sq_sqrt (by positivity)]; ring
  obtain ⟨htc, hc1, h2c⟩ := root_small ht c0 hcc h1.le
  obtain ⟨v, hv⟩ : ∃ v, v = V + 1 - t := ⟨_, rfl⟩
  obtain ⟨w, hw⟩ : ∃ w, w = (-V + t * v) / (1 + t) := ⟨_, rfl⟩
  obtain ⟨e, he⟩ : ∃ e, e = (v + V) / (1 + t) := ⟨_, rfl⟩
  obtain ⟨z, hz⟩ : ∃ z, z = t * (v + V) / c := ⟨_, rfl⟩
  have ev : v = e + w := by rw [he, hw]; field_simp; ring
  have eV : V = t * e - w := by rw [he, hw]; field_simp; ring
  have hy : (1 + t) * e = 2 * V + 1 - t := by rw [he, hv]; field_simp; ring
  have hzc : z * c = t * ((1 + t) * e) := by rw [hz, div_mul_cancel₀ _ c0.ne', hy, hv]; ring
  have mean : uBar (1, -V) (t ^ 2, t ^ 2 * (V + 1 - t)) = w := by
    simp only [uBar, Real.sqrt_one, Real.sqrt_sq ht.le]
    rw [hw, ← hv]
    field_simp
  have hcBar : cBar 1 (1, -V) (t ^ 2, t ^ 2 * (V + 1 - t)) = c := by rw [hc]; rfl
  have v2 : vel (t ^ 2, t ^ 2 * (V + 1 - t)) = v := by rw [hv]; simp only [vel]; field_simp
  have v1 : vel (1, -V) = -V := by simp [vel]
  rw [flux_fst, q1, q2, strength1, strength2, mean, hcBar, v1, v2]
  simp only [one_mul, Real.sqrt_one, Real.sqrt_sq ht.le]
  rw [← hv]
  have a1 : (-(t ^ 2 * v - -V) + (w + c) * (t ^ 2 - 1)) / (2 * c) = -(1 - t ^ 2 + z) / 2 := by
    rw [div_eq_div_iff (by positivity) two_ne_zero, ev, eV]
    linear_combination 2 * hzc
  have a2 : (t ^ 2 * v - -V - (w - c) * (t ^ 2 - 1)) / (2 * c) = -(1 - t ^ 2 - z) / 2 := by
    rw [div_eq_div_iff (by positivity) two_ne_zero, ev, eV]
    linear_combination (-2) * hzc
  rw [a1, a2]
  have m1 : v - t - (w - c) ≤ fixedSpeed (w - c) (-V - 1) (v - t) := le_max_right _ _
  have he1 : 1 ≤ e := by
    refine le_of_mul_le_mul_left ?_ h1t
    linarith
  have m2 : fixedSpeed (w + c) (-V + 1) (v + t) = v + t - (w + c) := by
    rw [ev]
    exact apart_wave2 h1 hV hc1 he1 eV hy ht
  rw [m2]
  have z0 : 0 ≤ z := by
    have : 0 ≤ v + V := by linarith
    rw [hz]
    positivity
  have hD : 0 ≤ 1 - t ^ 2 := by linarith [pow_lt_one₀ ht.le h1 two_ne_zero]
  have low := mul_le_mul_of_nonneg_right m1 (by linarith : 0 ≤ 1 - t ^ 2 + z)
  have total : (-V + t ^ 2 * v) / 2 - ((v - t - (w - c)) * (-(1 - t ^ 2 + z) / 2) +
      (v + t - (w + c)) * (-(1 - t ^ 2 - z) / 2)) / 2 =
      -V + (V * (1 - t ^ 2) + (1 + t ^ 2) * ((1 + t) * e) - t * z) / 2 := by
    rw [ev, eV]
    linear_combination (1 / 2) * hzc
  have c23 : 2 / 3 ≤ c := by nlinarith only [hcc, c0, sq_nonneg t]
  have gain := apart_gain ht h1 hV c23 hy hzc
  clear * - total gain low
  linarith

/-- **Above 2/3 the statement is false.** For every `C > 2/3` there are two cells of positive depth and a step at which
both have the CFL number `C` exactly, and the depth of the first is negative after the step. -/
theorem hh1_limit : ∃ p : Problem, readProblem hh1Bytes = some p ∧
    ∀ C : ℝ, 2 / 3 < C → ∃ t V lam : ℝ, 0 < lam ∧ (∀ i, 0 < (apart t V i).1) ∧
      (∀ i < 2, lam * p.speedAt 1 (apart t V i) = C) ∧ (p.rowStep 1 2 lam (apart t V) 0).1 < 0 := by
  refine ⟨hh1, hh1_reads, fun C hC => ?_⟩
  have C0 : 0 < C := by linarith
  have hD : 0 < 3 / 2 * C - 1 := by linarith
  obtain ⟨t, ht⟩ : ∃ t, t = (3 / 2 * C - 1) / (2 * C) := ⟨_, rfl⟩
  obtain ⟨V, hV⟩ : ∃ V, V = 3 / (3 / 2 * C - 1) + 2 := ⟨_, rfl⟩
  have t0 : 0 < t := by rw [ht]; positivity
  have tC : C * t = (3 / 2 * C - 1) / 2 := by rw [ht]; field_simp
  have t1 : t < 1 := by
    refine lt_of_mul_lt_mul_left ?_ C0.le
    linarith
  have V2 : 2 ≤ V := by rw [hV]; linarith [div_pos three_pos hD]
  have VD : V * (3 / 2 * C - 1) = 3 + 2 * (3 / 2 * C - 1) := by
    rw [hV, add_mul, div_mul_cancel₀ _ hD.ne']
  have V1 : 0 < V + 1 := by linarith
  refine ⟨t, V, C / (V + 1), by positivity, fun i => ?_, fun i hi => ?_, ?_⟩
  · unfold apart
    split_ifs
    · exact one_pos
    · exact pow_pos t0 2
  · have e : hh1.speedAt 1 (apart t V i) = V + 1 := by
      rw [speed_eq]
      unfold apart
      split_ifs
      · simp [vel, abs_of_nonneg (by linarith : 0 ≤ V)]
      · have : vel (t ^ 2, t ^ 2 * (V + 1 - t)) = V + 1 - t := by simp only [vel]; field_simp
        rw [this, abs_of_nonneg (by linarith), one_mul, Real.sqrt_sq t0.le]
        ring
    rw [e, div_mul_cancel₀ _ V1.ne']
  · have low := flux_apart t0 t1 V2
    change 1 - C / (V + 1) * (hh1.numericalFlux.1.value (pairEnv 1 (1, -V) (t ^ 2, t ^ 2 * (V + 1 - t))) -
      hh1.numericalFlux.1.value (pairEnv 1 (1, -V) (1, -V))) < 0
    rw [flux_same]
    have key : V + 1 < C * (V * (3 / 2 - t ^ 2)) := by
      have h2 : C * t ^ 2 ≤ C * t := mul_le_mul_of_nonneg_left (by nlinarith) C0.le
      have h3 := mul_le_mul_of_nonneg_left h2 (by linarith : 0 ≤ V)
      rw [tC] at h3
      linarith
    have h4 := mul_lt_mul_of_pos_left low C0
    rw [div_mul_eq_mul_div, sub_neg, one_lt_div V1]
    dsimp only
    linarith

end OneStep
