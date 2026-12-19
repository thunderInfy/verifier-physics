/-! Quantitative bounds and arbitrarily small sharp CFL radii with local agreement. -/

namespace NumSpec.Primitive.Threshold

open Locality

variable {F : ℝ → ℝ → ℝ} {R K lam ε ρ : ℝ}

/-- The excess of the sharp all-ratio radius over the normalized shift is
exactly the normalized diagonal excess of the baseline flux. -/
theorem radius_bounds (hf : Rigidity.Consistent F) (hc : Rigidity.UnderCFL F 1)
    (hr : 0 < R) (hk : 0 < K) (hcap : K < R ^ 2) :
    let δ := shift R K
    let s := root F R K
    let a := K ^ 2 / (16 * R ^ 4)
    let r := s / R
    δ / R = a ∧ 0 < a ∧ r < 2 * a ∧
      0 ≤ r - a ∧ r - a = (F s (-s) - s ^ 2 / 2) / R ^ 2 ∧
      r - a ≤ r ^ 2 / 2 ∧ r ^ 2 / 2 < 2 * a ^ 2 ∧
      ∀ c : ℝ, 0 ≤ c → (Rigidity.UnderCFL (perturb F R δ K) c ↔ c ≤ r) := by
  intro δ s a r
  obtain ⟨loc, _, hz, _⟩ := root_spec hf hc hr hk hcap
  have ha : δ / R = a := by
    unfold δ shift a
    field_simp
    ring
  have hpos : 0 < a := div_pos (pow_pos hk 2) (mul_pos (by norm_num) (pow_pos hr 4))
  have hlo : a ≤ r := ha.symm.le.trans (div_le_div_of_nonneg_right loc.1 hr.le)
  have hhi : r < 2 * a := by
    rw [← ha, ← mul_div_assoc]
    exact (div_lt_div_iff_of_pos_right hr).mpr loc.2
  have hs : 0 < s := (div_pos_iff_of_pos_right hr).mp (hpos.trans_le hlo)
  have diag := Shock.quadrant_bounds (Shock.axes hf hc) (Shock.slots hc) hs.le hs.le
  rw [max_self, Shock.quadrant] at diag
  have eq : r - a = (F s (-s) - s ^ 2 / 2) / R ^ 2 := by
    change gap F R δ s = 0 at hz
    unfold gap at hz
    rw [← ha]
    unfold r
    field_simp
    linarith only [hz]
  refine ⟨ha, hpos, hhi, ?_, eq, ?_, ?_, ?_⟩
  · rw [eq]
    exact div_nonneg (sub_nonneg.mpr diag.1) (sq_nonneg _)
  · rw [eq]
    calc
      _ ≤ (s ^ 2 / 2) / R ^ 2 :=
        div_le_div_of_nonneg_right (by linarith only [diag.2]) (sq_nonneg _)
      _ = r ^ 2 / 2 := by rw [div_right_comm, ← div_pow]
  · linarith only [pow_lt_pow_left₀ hhi (hpos.le.trans hlo) (by decide : 2 ≠ 0)]
  · intro c h0
    have hK : K < (1 / (1 / R)) ^ 2 := by rwa [one_div_one_div]
    simpa only [one_div_one_div] using underCFL_iff hf hc (one_div_pos.mpr hr) hk hK h0

/-- One perturbation agrees on all sampled neighborhoods and has a sharp
all-ratio radius below any prescribed tolerance, with both fixed-ratio endpoints. -/
theorem small_radius (hf : Rigidity.Consistent F) (hc : Rigidity.UnderCFL F 1)
    (hl : 0 < lam) (he : 0 < ε) (hρ : 0 < ρ) (samples : List (ℝ × ℝ)) :
    ∃ (H : ℝ → ℝ → ℝ) (r : ℝ), Consistent H ∧
      (∀ p q, p ≤ 0 → 0 ≤ q → H p q = 0) ∧
      (∀ p q, 0 ≤ H p q - F p q ∧ H p q - F p q < ε) ∧
      (∀ z ∈ samples, ∃ d : ℝ, 0 < d ∧ ∀ p q, |p - z.1| < d → |q - z.2| < d →
        H p q = F p q) ∧
      0 < r ∧ r < ρ ∧
      (∀ c : ℝ, 0 ≤ c → (Rigidity.UnderCFL H c ↔ c ≤ r)) ∧
      (∀ μ : ℝ, 0 < μ → (MonoAt H μ ↔ μ ≤ lam ∨ 1 ≤ μ * r * (1 / lam))) ∧
      ¬ Cost H lam ∧
      ∃ t : ℝ, 0 < t ∧ t < (1 / lam) / 2 ∧
        (∀ j, 0 ≤ Peak.peak t j) ∧ (∀ j, lam * |D (Peak.peak t) j| < 1) ∧
        T H lam (Peak.peak t) 0 = -lam * t ^ 2 / 4 ∧ T H lam (Peak.peak t) 0 < 0 := by
  let R := 1 / lam
  have hr : 0 < R := one_div_pos.mpr hl
  have hr2 := pow_pos hr 2
  obtain ⟨K, hk, hcap, samplesK⟩ :=
    sample_cap (lt_min he (lt_min hr2 (mul_pos hρ hr2))) samples
  obtain ⟨hε, hb⟩ := lt_min_iff.mp hcap
  obtain ⟨hK, hKρ⟩ := lt_min_iff.mp hb
  let t := K / (2 * R)
  let δ := shift R K
  let s := root F R K
  let r := s / R
  obtain ⟨_, ha, hhi, hlo, _, _, _, sharp⟩ := radius_bounds hf hc hr hk hK
  have hpos : 0 < r := ha.trans_le (sub_nonneg.mp hlo)
  have small : r < ρ := by
    let q := K / R ^ 2
    have hq : 0 < q := div_pos hk hr2
    have hq1 : q < 1 := (div_lt_one hr2).mpr hK
    have hqρ : q < ρ := (div_lt_iff₀ hr2).mpr hKρ
    calc
      r < 2 * (K ^ 2 / (16 * R ^ 4)) := hhi
      _ = q ^ 2 / 8 := by
        unfold q
        rw [div_pow K, ← pow_mul]
        ring
      _ < q := by linarith only [hq, mul_lt_mul_of_pos_right hq1 hq]
      _ < ρ := hqρ
  have ht : 0 < t := div_pos hk (mul_pos two_pos hr)
  have htR : t < R / 2 := (div_lt_iff₀ (mul_pos two_pos hr)).mpr (by linarith only [hK])
  have hd : 0 < δ := div_pos (pow_pos ht 2) (mul_pos (by norm_num) hr)
  have heq : 2 * R * t = K := mul_div_cancel₀ _ (mul_pos two_pos hr).ne'
  have hshift : R * δ = t ^ 2 / 4 := by
    change R * (t ^ 2 / (4 * R)) = _
    field_simp
  obtain ⟨bad, peak⟩ := peak_failure hf hc hl ht htR heq hshift
  refine ⟨perturb F R δ K, r, consistent hf hc hr.le hd.le,
    fun _ _ => vanishes hf hc hr.le hd.le, close hf hc he hε,
    fun z hz => agreement hf hc hr.le hd z.1 z.2 (samplesK z hz),
    hpos, small, sharp, ?_, bad, t, ht, htR, peak⟩
  intro μ hμ
  have hs : 0 < s := (div_pos_iff_of_pos_right hr).mp hpos
  change MonoAt (perturb F R δ K) μ ↔ μ ≤ lam ∨ 1 ≤ μ * (s / R) * R
  rw [mul_assoc, div_mul_cancel₀ _ hr.ne', ← div_le_iff₀ hs]
  exact monoAt_iff hf hc hl hk hK hμ

end NumSpec.Primitive.Threshold
