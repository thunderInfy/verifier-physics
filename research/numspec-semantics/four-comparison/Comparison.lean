/-! Sharp CFL radii for nested classes of Burgers fluxes at four unit observations. -/

namespace NumSpec.Rigidity.Comparison

open Interpolation

noncomputable section

def S (A B C W : ℝ) := Sector.S (a A) (b B) (z C) W

variable {A B C W : ℝ}

theorem shock_formula (A B C W p r : ℝ) (hp : 0 ≤ p) (hr : 0 ≤ r) :
    I A B C W p (-r) = A * p ^ 2 + B * r ^ 2 + h A B W * p * r := by
  simp [I, Sharp.E, G, Interpolation.H, R, Q, Sharp.P, h, max_eq_left hp, max_eq_left hr,
    max_eq_right (neg_nonpos.mpr hp), max_eq_right (neg_nonpos.mpr hr)]
  ring

theorem quadratic (A B C W : ℝ) : Sector.Quadratic (I A B C W) :=
  ⟨A, B, h A B W, shock_formula A B C W⟩

private theorem raw_A (A : ℝ) : Sector.A (a A) = A := by unfold Sector.A a; ring
private theorem raw_B (B : ℝ) : Sector.B (b B) = B := by unfold Sector.B b; ring
private theorem raw_C (C : ℝ) : Sector.C (z C) = C := by unfold Sector.C z; ring

private theorem raw_h (A B W : ℝ) : Sector.h (a A) (b B) W = h A B W := by
  rw [Sector.h, raw_A, raw_B, h]

private theorem parameters (ok : Admissible A B C W) :
    0 ≤ a A ∧ 0 ≤ b B ∧ 0 ≤ z C := by
  unfold a b z
  exact ⟨by linarith only [ok.1], by linarith only [ok.2.1], by linarith only [ok.2.2.1]⟩

private theorem raw_matches (A B C W c : ℝ) :
    Sector.Matches (a A) (b B) (z C) W c ↔
      ∃ F, Consistent F ∧ UnderCFL F c ∧ Matches F A B C W ∧ Sector.Quadratic F := by
  simp only [Sector.Matches, Joint.Values, Matches, a, b, z, one_pow, mul_one]
  constructor
  · rintro ⟨F, hf, hc, ⟨ha, hb, hz⟩, hw, hq⟩
    exact ⟨F, hf, hc, ⟨by linarith, by linarith, by linarith, hw⟩, hq⟩
  · rintro ⟨F, hf, hc, ⟨ha, hb, hz, hw⟩, hq⟩
    exact ⟨F, hf, hc, ⟨by linarith, by linarith, by linarith⟩, hw, hq⟩

/-- Each maximum is attained. The inclusions of the flux classes order the radii. -/
theorem radii (ok : Admissible A B C W) (hh : 0 ≤ h A B W) :
    IsGreatest {c : ℝ | UnderCFL (I A B C W) c} (1 / Interpolation.J A B C W) ∧
    IsGreatest {c : ℝ | ∃ F, Consistent F ∧ UnderCFL F c ∧ Matches F A B C W ∧ Sector.Quadratic F}
      (1 / S A B C W) ∧
    IsGreatest {c : ℝ | ∃ F, Consistent F ∧ UnderCFL F c ∧ Matches F A B C W}
      (1 / M A B C W) ∧
    0 < 1 / Interpolation.J A B C W ∧ 1 / Interpolation.J A B C W ≤ 1 / S A B C W ∧
    1 / S A B C W ≤ 1 / M A B C W := by
  obtain ⟨ha, hb, hz⟩ := parameters ok
  have hi := radius_isGreatest ok hh
  have hs := Sector.radius_isGreatest ha hb hz (hh.trans (raw_h A B W).ge)
  simp only [raw_matches] at hs
  have hm := optimum_isGreatest ok
  have hp : 0 < Interpolation.J A B C W := by
    unfold Interpolation.J d
    linarith only [ok.1, ok.2.2.1, ok.2.2.2, le_max_left A B, abs_nonneg (A - B)]
  refine ⟨hi, hs, hm, one_div_pos.mpr hp, hs.2 ?_, hm.2 ?_⟩
  · exact ⟨_, consistent A B C W, hi.1, observations A B C W, quadratic A B C W⟩
  · obtain ⟨F, hf, hc, hv, _⟩ := hs.1
    exact ⟨F, hf, hc, hv⟩

theorem negative_h (ok : Admissible A B C W) (hh : h A B W < 0) :
    (¬ ∃ c : ℝ, 0 < c ∧ UnderCFL (I A B C W) c) ∧
    (¬ ∃ c : ℝ, 0 < c ∧ ∃ F, Consistent F ∧ UnderCFL F c ∧ Matches F A B C W ∧
      Sector.Quadratic F) ∧
    0 < 1 / M A B C W ∧
    IsGreatest {c : ℝ | ∃ F, Consistent F ∧ UnderCFL F c ∧ Matches F A B C W}
      (1 / M A B C W) := by
  obtain ⟨ha, hb, hz⟩ := parameters ok
  refine ⟨?_, ?_, Four.radius_pos ha, optimum_isGreatest ok⟩
  · rintro ⟨c, hc, hf⟩
    exact hh.not_ge ((underCFL_iff ok hc).mp hf).1
  · rintro ⟨c, hc, hm⟩
    have hs := (Sector.positive_iff (k := W) ha hb hz).mp ⟨c, hc, (raw_matches A B C W c).mpr hm⟩
    rw [raw_h] at hs
    exact hh.not_ge hs

private theorem axes (A B : ℝ) :
    A + B = 2 * min A B + d A B ∧ max A B = min A B + d A B ∧
    max (2 * A) (2 * B) = A + B + d A B := by
  unfold d
  rcases le_total A B with hab | hab
  · rw [min_eq_left hab, max_eq_right hab, max_eq_right (by linarith),
      abs_of_nonpos (sub_nonpos.mpr hab)]
    exact ⟨by ring, by ring, by ring⟩
  · rw [min_eq_right hab, max_eq_left hab, max_eq_left (by linarith),
      abs_of_nonneg (sub_nonneg.mpr hab)]
    exact ⟨by ring, by ring, by ring⟩

private theorem sector_cost (A B C W : ℝ) : S A B C W = W + max (d A B) (-C) := by
  rw [S, Sector.S_eq, raw_A, raw_B, raw_C, raw_h, (axes A B).2.2, sub_eq_add_neg,
    max_add_add_left, h]
  ring

theorem formula_gap (A B C W : ℝ) : Interpolation.J A B C W - S A B C W = min (d A B) (-C) := by
  rw [Interpolation.J, sector_cost]
  rcases le_total (d A B) (-C) with hd | hd
  · rw [max_eq_right hd, min_eq_left hd]
    ring
  · rw [max_eq_left hd, min_eq_right hd]
    ring

theorem formula_eq_iff (ok : Admissible A B C W) :
    Interpolation.J A B C W = S A B C W ↔ A = B ∨ C = 0 := by
  rw [← sub_eq_zero, formula_gap]
  have hn : 0 ≤ min (d A B) (-C) := le_min (abs_nonneg _) (neg_nonneg.mpr ok.2.2.1)
  have hc : 0 ≤ C ↔ C = 0 := ⟨fun hC => le_antisymm ok.2.2.1 hC, fun hC => hC.ge⟩
  rw [le_antisymm_iff, and_iff_left hn, min_le_iff, d, abs_nonpos_iff, sub_eq_zero,
    neg_nonpos, hc]

theorem sector_gap (A B C W : ℝ) :
    S A B C W - M A B C W = min (h A B W) (min (max 0 (d A B + C)) (1/2)) := by
  rw [S, M, Sector.gap, raw_h, Sector.d, raw_A, raw_B, raw_C, d]

/-- The additional cost of choosing I plus the cost of the shock restriction. -/
theorem decomposition (A B C W : ℝ) :
    Interpolation.J A B C W - M A B C W =
      min (d A B) (-C) + min (h A B W) (min (max 0 (d A B + C)) (1/2)) := by
  rw [← formula_gap A B C W, ← sector_gap A B C W]
  ring

theorem ratio_eq_iff (ok : Admissible A B C W) (hh : 0 ≤ h A B W) :
    (1 / S A B C W) / (1 / M A B C W) = 4/5 ↔
      min A B = 1/2 ∧ max A B = 1 ∧ C = 0 ∧ W = 2 := by
  let g := S A B C W - M A B C W
  have hp : 0 < S A B C W := one_div_pos.mp
    (Sector.radius_pos (parameters ok).1 (hh.trans (raw_h A B W).ge))
  have eq : (1 / S A B C W) / (1 / M A B C W) = 4/5 ↔ S A B C W = 5 * g := by
    rw [div_eq_mul_inv (1 / S A B C W) (1 / M A B C W), one_div (M A B C W),
      inv_inv, div_mul_eq_mul_div, one_mul, div_eq_div_iff hp.ne' (by norm_num)]
    unfold g
    constructor <;> intro he <;> linarith only [he]
  rw [eq]
  obtain ⟨hsum, hmax, _⟩ := axes A B
  have hw : W = 2 * min A B + d A B + h A B W := by unfold h; linarith only [hsum]
  have gap : g = min (h A B W) (min (max 0 (d A B + C)) (1/2)) := sector_gap A B C W
  constructor
  · intro he
    obtain ⟨gh, gm, half⟩ := (show g ≤ h A B W ∧ g ≤ max 0 (d A B + C) ∧ g ≤ 1/2 by
      simpa only [le_min_iff] using gap.le)
    have gd : g ≤ d A B := gm.trans (max_le (abs_nonneg _) (by linarith only [ok.2.2.1]))
    have base := le_min ok.1 ok.2.1
    have low : 2 * min A B + 2 * d A B + h A B W ≤ S A B C W := by
      rw [sector_cost]
      linarith only [hw, le_max_left (d A B) (-C)]
    have eg : g = 1/2 := by linarith only [he, low, base, gd, gh, half]
    have ed : d A B = 1/2 := by linarith only [he, low, base, gd, gh, eg]
    have eh : h A B W = 1/2 := by linarith only [he, low, base, ed, gh, eg]
    have em : min A B = 1/2 := by linarith only [he, low, base, ed, eh, eg]
    have ec : C = 0 := by
      rcases le_max_iff.mp gm with hg | hg
      · linarith only [hg, eg]
      · linarith only [hg, eg, ed, ok.2.2.1]
    exact ⟨em, by linarith only [hmax, em, ed], ec, by linarith only [hw, em, ed, eh]⟩
  · rintro ⟨em, ex, ec, ew⟩
    have ed : d A B = 1/2 := by linarith only [hmax, em, ex]
    have eh : h A B W = 1/2 := by linarith only [hw, ew, em, ed]
    rw [gap, sector_cost, eh, ed, ec, ew]
    norm_num [max_def, min_def]

theorem family {t : ℝ} (ht : 0 ≤ t) :
    Admissible (t + 1/2) (1/2) (-t) (t + 1) ∧ h (t + 1/2) (1/2) (t + 1) = 0 ∧
    Interpolation.J (t + 1/2) (1/2) (-t) (t + 1) = 1 + 3 * t ∧
    S (t + 1/2) (1/2) (-t) (t + 1) = 1 + 2 * t ∧
    M (t + 1/2) (1/2) (-t) (t + 1) = 1 + 2 * t := by
  obtain ⟨ok, hh, hj, hm⟩ := Interpolation.family ht
  refine ⟨ok, hh, hj, ?_, hm⟩
  rw [sector_cost, d, add_sub_cancel_right, abs_of_nonneg ht, neg_neg, max_self]
  ring

/-- Even relative to the best quadrant match, the strict factor is sharp. -/
theorem formula_relative_bound (ok : Admissible A B C W) (hh : 0 ≤ h A B W) :
    (2/3) * (1 / S A B C W) < 1 / Interpolation.J A B C W := by
  obtain ⟨_, _, _, _, _, hsm⟩ := radii ok hh
  exact (mul_le_mul_of_nonneg_left hsm (by norm_num : (0 : ℝ) ≤ 2/3)).trans_lt
    (Interpolation.relative_bound ok hh)

theorem formula_sharpness (r : ℝ) (hr : 2/3 < r) :
    ∃ A B C W : ℝ, Admissible A B C W ∧ 0 ≤ h A B W ∧ S A B C W = M A B C W ∧
      1 / Interpolation.J A B C W < r * (1 / S A B C W) := by
  let t := 1 / (3 * r - 2)
  have hp : 0 < 3 * r - 2 := by linarith
  have ht : 0 < t := one_div_pos.mpr hp
  obtain ⟨ok, hh, hj, hs, hm⟩ := family ht.le
  refine ⟨_, _, _, _, ok, hh.ge, hs.trans hm.symm, ?_⟩
  rw [mul_one_div, hj, hs, div_lt_div_iff₀ (by linarith only [ht]) (by linarith only [ht])]
  have eq : t * (3 * r - 2) = 1 := div_mul_cancel₀ _ hp.ne'
  linarith only [eq, hr]

end

end NumSpec.Rigidity.Comparison
