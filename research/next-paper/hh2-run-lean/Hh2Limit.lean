import Hh2Run

/-!
# Above `1 / kappa2` one step can fail

Two cells with g = 1: depth 1 with velocity `-V`, and depth `t²` with velocity `V + 1 - t`. Both have the speed `V + 1`.
For large `V` the first cell loses nearly `K t / 8 * (V + 1)` times `lam` in one step. With `t` where `K t / 8` is
`kappa2`, that is more than its depth.
-/

namespace OneStep

/-- The start: cell 0, and the same state in every cell after it. -/
def apart (t V : ℝ) : Row := fun i => if i = 0 then (1, -V) else (t ^ 2, t ^ 2 * (V + 1 - t))

/-- No jump: the numerical flux is the flux. -/
theorem schemeFlux_same (g : ℝ) (U : State) : (schemeFlux g U U).1 = U.2 := by
  simp [schemeFlux, strength1, strength2]

/-- `x ^ 2 / p` is at least each of its tangents. -/
theorem tangent_le {p x m : ℝ} (r : ℝ) (hp : 0 < p) (j : 4 * p * m = x ^ 2) : 2 * r * x - r ^ 2 * p ≤ 4 * m := by
  refine le_of_mul_le_mul_left ?_ hp
  linarith [sq_nonneg (x - r * p)]

/-- Both waves fixed, on the line of the start, `k` for `K t / 8`: a lower bound on the loss. -/
theorem apart_loss {t c e a k m1 m2 : ℝ} (ht : 0 < t) (hc : 0 < c) (hcc : 2 * c ^ 2 = 1 + t ^ 2) (h1 : t ≤ 1)
    (he : 10 ≤ e) (ha : a = (1 - t) * (e - 1) / 2)
    (hk : 8 * (k * c) = (9 + 5 * t ^ 2 - 2 * t ^ 3) * c - t ^ 2 * (1 + t) * (3 - t))
    (j1 : 4 * (e + c - t) * m1 = (e + a + (2 * c - t)) ^ 2) (j2 : 4 * (e - c + t) * m2 = (e + a - (2 * c - t)) ^ 2) :
    c * ((1 + t) * e * k - 25) ≤
      m1 * (c * (1 - t ^ 2) + t * (1 + t) * e) + m2 * (c * (1 - t ^ 2) - t * (1 + t) * e) := by
  obtain ⟨t1, ct, c1, cb⟩ := shallow_facts ht hc hcc h1
  have c2 : 2 / 3 ≤ c := by nlinarith only [hcc, hc, sq_nonneg t]
  have p1 : 0 < e + c - t := by linarith
  have p2 : 0 < e - c + t := by linarith
  obtain ⟨r, hr⟩ : ∃ r, r = (3 - t) / 2 := ⟨_, rfl⟩
  have b1 := tangent_le r p1 j1
  have b2 := tangent_le r p2 j2
  -- what the tangent misses for the second wave
  obtain ⟨q, hq⟩ : ∃ q, q = e + a - (2 * c - t) - r * (e - c + t) := ⟨_, rfl⟩
  have hq' : q = r * (c - t) - (1 - t) / 2 - (2 * c - t) := by rw [hq, ha, hr]; ring
  have q1 : q ≤ 3 := by
    have := mul_nonneg ht.le (sub_nonneg.2 ct)
    rw [hq', hr]
    linarith
  have q2 : -3 ≤ q := by
    have := mul_nonneg (by linarith : 0 ≤ 3 - t) (sub_nonneg.2 ct)
    rw [hq', hr]
    linarith
  have q3 : q ^ 2 ≤ 9 := by linarith [mul_nonneg (sub_nonneg.2 q1) (by linarith : 0 ≤ q + 3)]
  obtain ⟨y, hy⟩ : ∃ y, y = 4 * m2 - (2 * r * (e + a - (2 * c - t)) - r ^ 2 * (e - c + t)) := ⟨_, rfl⟩
  have y0 : 0 ≤ y := by linarith
  have y1 : (e - c + t) * y = q ^ 2 := by
    rw [hy, hq]
    linear_combination j2
  have y2 : e * y ≤ 18 := by
    have := mul_nonneg y0 (by linarith : 0 ≤ e - 2 * c + 2 * t)
    linarith
  have hT : 0 ≤ t * (1 + t) := by positivity
  have hD : 0 ≤ c * (1 - t ^ 2) := mul_nonneg hc.le (by nlinarith only [ht, h1])
  have s1 := mul_nonneg (sub_nonneg.2 b1) (add_nonneg hD (mul_nonneg hT (by linarith : 0 ≤ e)))
  have s2 := mul_nonneg y0 hD
  have s3 := mul_nonneg hT (sub_nonneg.2 y2)
  have s4 : t * (1 + t) ≤ 2 := by nlinarith only [ht, h1]
  have s5 : c * ((1 - t ^ 2) * ((3 - t) * (1 - t))) ≤ c * 3 := by
    refine mul_le_mul_of_nonneg_left ?_ hc.le
    have a1 : (3 - t) * (1 - t) ≤ 3 := by nlinarith only [ht, h1]
    have a2 : 0 ≤ (3 - t) * (1 - t) := mul_nonneg (by linarith) t1
    have a3 := mul_nonneg (sq_nonneg t) a2
    linarith
  have main : 4 * (m1 * (c * (1 - t ^ 2) + t * (1 + t) * e) + m2 * (c * (1 - t ^ 2) - t * (1 + t) * e)) =
      (4 * m1 - (2 * r * (e + a + (2 * c - t)) - r ^ 2 * (e + c - t))) * (c * (1 - t ^ 2) + t * (1 + t) * e) +
        y * (c * (1 - t ^ 2)) + t * (1 + t) * (18 - e * y) - 18 * (t * (1 + t)) +
        4 * (c * ((1 + t) * e * k)) - c * ((1 - t ^ 2) * ((3 - t) * (1 - t))) := by
    rw [hy, ha, hr]
    linear_combination (-(1 + t) * e / 2) * hk
  linarith

/-- The two waves between the cells of the start are fixed, and the first cell loses this much there. -/
theorem flux_apart {t V : ℝ} (ht : 0 < t) (h1 : t < 1) (hV : 10 ≤ V) :
    V * (K t / 8) - 25 / 2 - V ≤ (schemeFlux 1 (1, -V) (t ^ 2, t ^ 2 * (V + 1 - t))).1 ∧
      ¬ZeroWave 1 (1, -V) (t ^ 2, t ^ 2 * (V + 1 - t)) := by
  have h1t : 0 < 1 + t := by linarith
  obtain ⟨c, hc⟩ : ∃ c, c = √((1 + t ^ 2) / 2) := ⟨_, rfl⟩
  have c0 : 0 < c := by rw [hc]; positivity
  have hcc : 2 * c ^ 2 = 1 + t ^ 2 := by rw [hc, Real.sq_sqrt (by positivity)]; ring
  obtain ⟨t1, ct, c1, cb⟩ := shallow_facts ht c0 hcc h1.le
  obtain ⟨v, hv⟩ : ∃ v, v = V + 1 - t := ⟨_, rfl⟩
  obtain ⟨w, hw⟩ : ∃ w, w = (-V + t * v) / (1 + t) := ⟨_, rfl⟩
  obtain ⟨e, he⟩ : ∃ e, e = (v - -V) / (1 + t) := ⟨_, rfl⟩
  have ev : v = e + w := by rw [he, hw]; field_simp; ring
  have eV : -V = w - t * e := by rw [he, hw]; field_simp; ring
  have hy : (1 + t) * e = 2 * V + 1 - t := by rw [he, hv]; field_simp; ring
  have he10 : 10 ≤ e := by
    refine le_of_mul_le_mul_left ?_ h1t
    linarith
  have ha : -w = (1 - t) * (e - 1) / 2 := by linarith
  have mean : uBar (1, -V) (t ^ 2, t ^ 2 * (V + 1 - t)) = w := by
    simp only [uBar, Real.sqrt_one, Real.sqrt_sq ht.le]
    rw [hw, ← hv]
    field_simp
  have hcBar : cBar 1 (1, -V) (t ^ 2, t ^ 2 * (V + 1 - t)) = c := by rw [hc]; simp only [cBar, one_mul]
  have v2 : vel (t ^ 2, t ^ 2 * (V + 1 - t)) = v := by rw [hv]; simp only [vel]; field_simp
  have v1 : vel (1, -V) = -V := by simp [vel]
  have g1 := gap_spec (w - c) (-V - 1) (v - t)
  have g2 := gap_spec (w + c) (-V + 1) (v + t)
  have x1 := half_fix2 (w - c) (-V - 1) (v - t)
  have x2 := half_fix2 (w + c) (-V + 1) (v + t)
  have key := loss_eq ht c0 hw he (fix2 (w - c) (-V - 1) (v - t)) (fix2 (w + c) (-V + 1) (v + t))
  rw [ZeroWave, schemeFlux, schemeQ1, schemeQ2, strength1, strength2, mean, hcBar, v1, v2]
  simp only [one_mul, Real.sqrt_one, Real.sqrt_sq ht.le]
  rw [← hv]
  generalize (fix2 (w - c) (-V - 1) (v - t) - (w - c)) / 2 = m1 at *
  generalize (fix2 (w + c) (-V + 1) (v + t) - (w + c)) / 2 = m2 at *
  generalize gap (w - c) (-V - 1) (v - t) = d1 at *
  generalize gap (w + c) (-V + 1) (v + t) = d2 at *
  rw [show w - c - (-V - 1) = t * e + 1 - c by linarith, show v - t - (w - c) = e + c - t by linarith] at g1
  rw [show w + c - (-V + 1) = t * e + c - 1 by linarith, show v + t - (w + c) = e - c + t by linarith] at g2
  have y1 := g1.2.2.1
  have y2 := g2.2.2.1
  have z1 := gap_first ht c0 hcc h1.le (by linarith) g1
  have z2 : d2 = e - c + t := (gap_second ht c0 hcc h1.le g2).resolve_left (by linarith)
  have te := mul_nonneg ht.le (by linarith : 0 ≤ e - 1)
  have w0 := mul_nonneg t1 (by linarith : 0 ≤ e - 1)
  refine ⟨?_, by rintro (⟨-, h⟩ | ⟨-, h⟩) <;> linarith⟩
  have j1 : 4 * d1 * m1 = (d1 - (w - c)) ^ 2 := by
    rcases x1 with ⟨h, -⟩ | ⟨h, -⟩ | ⟨-, -, h⟩
    · linarith
    · linarith
    · exact h
  have j2 : 4 * d2 * m2 = (d2 - (w + c)) ^ 2 := by
    rcases x2 with ⟨h, -⟩ | ⟨h, -⟩ | ⟨-, -, h⟩
    · linarith
    · linarith
    · exact h
  have hk : 8 * (K t / 8 * c) = (9 + 5 * t ^ 2 - 2 * t ^ 3) * c - t ^ 2 * (1 + t) * (3 - t) := by
    rw [K, ← hc]
    field_simp
  rw [z1] at j1
  rw [z2] at j2
  have low := apart_loss (m1 := m1) (m2 := m2) ht c0 hcc h1.le he10 ha hk (by linear_combination j1)
    (by linear_combination j2)
  rw [hy] at low
  have k0 : 0 ≤ c * ((1 - t) * (K t / 8)) := by
    have : 0 ≤ 8 * (K t / 8 * c) := by
      rw [hk]
      have h3 := mul_nonneg (by positivity : 0 ≤ t * (1 + t) * (3 + t)) (sub_nonneg.2 ct)
      nlinarith only [h3, c0, ht, h1, mul_pos c0 ht, mul_nonneg c0.le t1, mul_nonneg (mul_nonneg c0.le ht.le) t1,
        mul_nonneg (mul_nonneg c0.le (sq_nonneg t)) t1, mul_nonneg (mul_nonneg ht.le ht.le) (sub_nonneg.2 ct),
        mul_nonneg ht.le (sub_nonneg.2 ct)]
    have := mul_nonneg t1 this
    linarith
  refine le_of_mul_le_mul_left ?_ c0
  rw [key]
  linarith

/-- `kappa2` is `K t / 8` at a `t` strictly between 0 and 1. -/
theorem kappa2_inside : ∃ t : ℝ, 0 < t ∧ t < 1 ∧ K t / 8 = kappa2 := by
  obtain ⟨⟨t, ⟨h0, h1⟩, e⟩, -⟩ := kappa2_attained
  have k := nine_eighths_lt_kappa2
  refine ⟨t, h0.lt_of_ne ?_, h1.lt_of_ne ?_, e⟩ <;> rintro rfl <;> rw [← e, K] at k <;> norm_num at k

theorem no_zeroWave_same {U : State} (hU : 0 < U.1) (h : √(1 * U.1) < |vel U|) : ¬ZeroWave 1 U U := by
  have hs : 0 < √U.1 := Real.sqrt_pos.2 hU
  have e1 : uBar U U = vel U := by
    have := Real.sq_sqrt hU.le
    simp only [uBar, vel]
    rw [div_eq_div_iff (by positivity) hU.ne']
    field_simp
    linear_combination (-U.2) * this
  have e2 : cBar 1 U U = √(1 * U.1) := by rw [cBar]; congr 1; ring
  rw [ZeroWave, e1, e2]
  have := Real.sqrt_nonneg (1 * U.1)
  rintro (⟨k, -⟩ | ⟨k, -⟩)
  · rw [sub_eq_zero.1 k, abs_of_nonneg this] at h
    exact h.false
  · rw [eq_neg_of_add_eq_zero_left k, abs_neg, abs_of_nonneg this] at h
    exact h.false

/-- **Above `1 / kappa2` the statement is false.** For every `C > 1 / kappa2` there are two cells of positive depth and a
step at which both have the CFL number `C` exactly, and the depth of the first is negative after the step. The formulas
of the file are defined on this row, so nothing here depends on a convention about division by 0. -/
theorem hh2_limit : ∃ p : Problem, readProblem hh2Bytes = some p ∧
    ∀ C : ℝ, 1 / kappa2 < C → ∃ t V lam : ℝ, 0 < lam ∧ (∀ i, 0 < (apart t V i).1) ∧
      (∀ i < 2, lam * p.speedAt 1 (apart t V i) = C) ∧ p.DefinedRow 1 2 (apart t V) ∧
      (p.rowStep 1 2 lam (apart t V) 0).1 < 0 := by
  refine ⟨hh2, hh2_reads, fun C hC => ?_⟩
  have k0 : 0 < kappa2 := by linarith [nine_eighths_lt_kappa2]
  have C0 : 0 < C := (one_div_pos.2 k0).trans hC
  have hD : 0 < C * kappa2 - 1 := by linarith [(div_lt_iff₀ k0).1 hC]
  obtain ⟨t, t0, t1, tk⟩ := kappa2_inside
  obtain ⟨V, hV⟩ : ∃ V, V = (2 + 13 * C) / (C * kappa2 - 1) + 10 := ⟨_, rfl⟩
  have V10 : 10 ≤ V := by
    have : 0 ≤ (2 + 13 * C) / (C * kappa2 - 1) := by positivity
    linarith
  have VD : V * (C * kappa2 - 1) = 2 + 13 * C + 10 * (C * kappa2 - 1) := by
    rw [hV, add_mul, div_mul_cancel₀ _ hD.ne']
  have V1 : 0 < V + 1 := by linarith
  have pos : ∀ i, 0 < (apart t V i).1 := fun i => by
    unfold apart
    split_ifs
    · exact one_pos
    · exact pow_pos t0 2
  have v2 : vel (t ^ 2, t ^ 2 * (V + 1 - t)) = V + 1 - t := by simp only [vel]; field_simp
  obtain ⟨low, mid⟩ := flux_apart t0 t1 V10
  rw [tk] at low
  refine ⟨t, V, C / (V + 1), by positivity, pos, fun i hi => ?_, ?_, ?_⟩
  · have e : hh2.speedAt 1 (apart t V i) = V + 1 := by
      rw [hh2_speed_eq]
      unfold apart
      split_ifs
      · simp [vel, abs_of_nonneg (by linarith : 0 ≤ V)]
      · rw [v2, abs_of_nonneg (by linarith), one_mul, Real.sqrt_sq t0.le]
        ring
    rw [e, div_mul_cancel₀ _ V1.ne']
  · have s1 : ¬ZeroWave 1 (1, -V) (1, -V) := no_zeroWave_same one_pos (by
      simp only [vel, div_one, abs_neg, mul_one, Real.sqrt_one]
      rw [abs_of_nonneg (by linarith)]
      linarith)
    have s2 : ¬ZeroWave 1 (t ^ 2, t ^ 2 * (V + 1 - t)) (t ^ 2, t ^ 2 * (V + 1 - t)) :=
      no_zeroWave_same (pow_pos t0 2) (by
        rw [v2, one_mul, Real.sqrt_sq t0.le, abs_of_nonneg (by linarith)]
        linarith)
    refine (definedRow_iff one_pos fun i _ => pos i).2 fun i hi => ?_
    obtain rfl | rfl : i = 0 ∨ i = 1 := by omega
    · exact ⟨s1, mid⟩
    · exact ⟨mid, s2⟩
  · have e := congrFun (rowRun_eq 1 2 (fun _ => C / (V + 1)) (apart t V) 1) 0
    change hh2.rowStep 1 2 (C / (V + 1)) (apart t V) 0 = _ at e
    rw [e]
    change 1 - C / (V + 1) * ((schemeFlux 1 (1, -V) (t ^ 2, t ^ 2 * (V + 1 - t))).1 -
      (schemeFlux 1 (1, -V) (1, -V)).1) < 0
    rw [schemeFlux_same]
    have h4 := mul_le_mul_of_nonneg_left low C0.le
    rw [div_mul_eq_mul_div, sub_neg, one_lt_div V1]
    dsimp only
    linarith

end OneStep
