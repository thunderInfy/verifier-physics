/-! Sharp lower-bound preservation with a variable slope box and a fixed step ratio. -/

namespace NumSpec.Primitive.Threshold

open Locality

/-- Only the slope constraint varies with c. The primitive step always uses lam. -/
def Good (H : ℝ → ℝ → ℝ) (lam c : ℝ) : Prop :=
  ∀ P : ℤ → ℝ, (∀ j, lam * |D P j| ≤ c) → ∀ b : ℝ,
    (∀ j, b ≤ T H lam P j) ↔ ∀ j, b ≤ P j

variable {F : ℝ → ℝ → ℝ} {R K lam c : ℝ}

/-- The transition height lies strictly below the test peak of height t. -/
private theorem cutoff_spec (hr : 0 < R) (hk : 0 < K) (hcap : K < R ^ 2) :
    let a := K ^ 2 / (16 * R ^ 4)
    let w := R * Real.sqrt (2 * a)
    let t := K / (2 * R)
    0 < 2 * a ∧ w ^ 2 / 2 = R * shift R K ∧ w < t ∧ t < R := by
  intro a w t
  have ha : 0 < 2 * a := mul_pos two_pos
    (div_pos (pow_pos hk 2) (mul_pos (by norm_num) (pow_pos hr 4)))
  have ht : 0 < t := div_pos hk (mul_pos two_pos hr)
  have he : w ^ 2 / 2 = R * shift R K := by
    rw [show w = R * Real.sqrt (2 * a) from rfl, mul_pow, Real.sq_sqrt ha.le]
    unfold a shift
    field_simp
    ring
  have hs : R * shift R K = t ^ 2 / 4 := by
    change R * (t ^ 2 / (4 * R)) = _
    field_simp
  refine ⟨ha, he, lt_of_pow_lt_pow_left₀ 2 ht.le ?_, ?_⟩
  · linarith only [he, hs, pow_pos ht 2]
  · exact (div_lt_iff₀ (mul_pos two_pos hr)).mpr (by linarith only [hcap, hk])

/-- On the small box, the quadratic contribution is paid for by the shift. -/
private theorem flux_bounds (hf : Rigidity.Consistent F) (hc : Rigidity.UnderCFL F 1)
    (hl : 0 < lam) {s p q : ℝ} (hs : s ≤ 1 / lam)
    (hδ : s ^ 2 / 2 ≤ (1 / lam) * shift (1 / lam) K)
    (hp : |p| ≤ s) (hq : |q| ≤ s) :
    let R := 1 / lam
    let H := perturb F R (shift R K) K
    0 ≤ lam * H p q ∧ lam * H p q ≤ size p q := by
  intro R H
  let x := max p 0
  let y := max (-q) 0
  let M := size p q
  have hr : 0 < R := one_div_pos.mpr hl
  have hx : 0 ≤ x := le_max_right _ _
  have hy : 0 ≤ y := le_max_right _ _
  have hM : 0 ≤ M := hx.trans (le_max_left x y)
  have hMs : M ≤ s :=
    max_le (max_le ((le_abs_self _).trans hp) ((abs_nonneg _).trans hp))
      (max_le ((neg_le_abs _).trans hq) ((abs_nonneg _).trans hq))
  obtain ⟨lo, hi⟩ := Shock.bounds hf hc p q
  have hF : F p q ≤ M ^ 2 := by
    change F p q ≤ (x ^ 2 + y ^ 2) / 2 at hi
    linarith only [hi, pow_le_pow_left₀ hx (show x ≤ M from le_max_left _ _) 2,
      pow_le_pow_left₀ hy (show y ≤ M from le_max_right _ _) 2]
  refine ⟨mul_nonneg hl.le (((div_nonneg (sq_nonneg M) two_pos.le).trans lo).trans (le_max_left _ _)), ?_⟩
  rw [← le_div_iff₀' hl, ← mul_one_div, mul_comm]
  apply max_le
  · rw [sq] at hF
    exact hF.trans (mul_le_mul_of_nonneg_right (hMs.trans hs) hM)
  · apply min_le_of_left_le
    change M ^ 2 / 2 + R * min x y - R * shift R K ≤ R * M
    have hm : min x y ≤ M := min_le_max
    linarith only [pow_le_pow_left₀ hM hMs 2, hδ, mul_le_mul_of_nonneg_left hm hr.le]

/-- From the transition height up to t the added branch wins without clipping. -/
private theorem peak_value (hf : Rigidity.Consistent F) (hc : Rigidity.UnderCFL F 1)
    (hr : 0 < R) {u : ℝ} (hu : 0 < u) (hut : u ≤ K / (2 * R)) (hur : u ≤ R)
    (hδ : R * shift R K ≤ u ^ 2 / 2) :
    perturb F R (shift R K) K u (-u) = u ^ 2 / 2 + R * u - R * shift R K := by
  have hF : F u (-u) ≤ u ^ 2 :=
    Shock.diagonal_upper (Shock.axes hf hc) (Shock.slots hc) hu.le
  have hK := (le_div_iff₀' (mul_pos two_pos hr)).mp hut
  have hd : 0 ≤ shift R K := div_nonneg (sq_nonneg _) (mul_nonneg (by norm_num) hr.le)
  have hs := mul_le_mul_of_nonneg_right hur hu.le
  simp only [perturb, Peak.G, neg_neg, max_eq_left hu.le, max_self, min_self]
  rw [min_eq_left (by linarith only [hK, hs, mul_nonneg hr.le hd, sq_nonneg u])]
  exact max_eq_right (by linarith only [hF, hs, hδ])

/-- Constant triples at the two endpoints trap every updated slope. -/
private theorem slope_step {H : ℝ → ℝ → ℝ} {P : ℤ → ℝ}
    (hl : 0 < lam) (h0 : 0 ≤ c)
    (mono : ∀ u v : Triple ℝ, inBox lam c u → inBox lam c v → ordered u v →
      update H lam u ≤ update H lam v)
    (hp : ∀ j, lam * |D P j| ≤ c) (j : ℤ) : lam * |D (T H lam P) j| ≤ c := by
  let s := c / lam
  have interval (x : ℝ) : lam * |x| ≤ c ↔ -s ≤ x ∧ x ≤ s := by
    rw [← le_div_iff₀' hl, abs_le]
  have hneg : -s ≤ s := neg_le_self (div_nonneg h0 hl.le)
  have lo := (interval (-s)).mpr ⟨le_rfl, hneg⟩
  have hi := (interval s).mpr ⟨hneg, le_rfl⟩
  have bound (i : ℤ) := (interval _).mp (hp i)
  have fixed (x : ℝ) : update H lam (x, x, x) = x := by simp [update]
  let row := (D P (j - 1), D P j, D P (j + 1))
  have hb : inBox lam c row := ⟨hp _, hp _, hp _⟩
  rw [D_T, interval]
  exact ⟨(fixed (-s)).symm.le.trans (mono (-s, -s, -s) row ⟨lo, lo, lo⟩ hb
      ⟨(bound _).1, (bound _).1, (bound _).1⟩),
    (mono row (s, s, s) hb ⟨hi, hi, hi⟩
      ⟨(bound _).2, (bound _).2, (bound _).2⟩).trans (fixed s).le⟩

variable (hf : Rigidity.Consistent F) (hc : Rigidity.UnderCFL F 1)
    (hl : 0 < lam) (hk : 0 < K) (hcap : K < (1 / lam) ^ 2)
include hf hc hl hk hcap

/-- At the transition the isolated peak drops exactly to zero. -/
theorem peak_at_cutoff :
    let R := 1 / lam
    let a := K ^ 2 / (16 * R ^ 4)
    let H := perturb F R (shift R K) K
    T H lam (Peak.peak (R * Real.sqrt (2 * a))) 0 = 0 := by
  intro R a H
  let w := R * Real.sqrt (2 * a)
  have hr : 0 < R := one_div_pos.mpr hl
  obtain ⟨ha, he, hwt, ht⟩ := cutoff_spec hr hk hcap
  have hw : 0 < w := mul_pos hr (Real.sqrt_pos_of_pos ha)
  have hv : H w (-w) = R * w := by
    rw [show H w (-w) = _ from peak_value hf hc hr hw hwt.le (hwt.trans ht).le he.ge]
    linarith only [he]
  have hz : w - lam * H w (-w) = 0 := by
    rw [hv, ← mul_assoc, show lam * R = 1 from mul_one_div_cancel hl.ne', one_mul, sub_self]
  simpa [T, D, Peak.peak, w] using hz

/-- An explicit failure in every larger box, even when c exceeds one. -/
theorem peak_above (h0 : 0 ≤ c) (hbig : 2 * (K ^ 2 / (16 * (1 / lam) ^ 4)) < c ^ 2) :
    let R := 1 / lam
    let H := perturb F R (shift R K) K
    let u := min (c * R) (K / (2 * R))
    0 < u ∧ u ≤ c * R ∧ lam * u < 1 ∧ (∀ j, 0 ≤ Peak.peak u j) ∧
      (∀ j, lam * |D (Peak.peak u) j| ≤ c) ∧ T H lam (Peak.peak u) 0 < 0 := by
  intro R H u
  let a := K ^ 2 / (16 * R ^ 4)
  let w := R * Real.sqrt (2 * a)
  have hr : 0 < R := one_div_pos.mpr hl
  obtain ⟨ha, he, hwt, ht⟩ := cutoff_spec hr hk hcap
  have hw : 0 < w := mul_pos hr (Real.sqrt_pos_of_pos ha)
  have hwu : w < u := by
    apply lt_min _ hwt
    rw [mul_comm c]
    exact mul_lt_mul_of_pos_left (lt_of_not_ge (mt (Real.le_sqrt h0 ha.le).mp hbig.not_ge)) hr
  have hu := hw.trans hwu
  have huc : u ≤ c * R := min_le_left _ _
  have hut : u ≤ K / (2 * R) := min_le_right _ _
  have hur := hut.trans_lt ht
  have hδ : R * shift R K < u ^ 2 / 2 := by
    rw [← he]
    exact (div_lt_div_iff_of_pos_right two_pos).mpr ((sq_lt_sq₀ hw.le hu.le).mpr hwu)
  refine ⟨hu, huc, (lt_div_iff₀' hl).mp hur, Peak.peak_lower hu, ?_, ?_⟩
  · intro j
    rw [← le_div_iff₀' hl, ← mul_one_div]
    exact (Peak.peak_slopes hu j).trans huc
  · have hv : R * u < H u (-u) := by
      rw [show H u (-u) = _ from peak_value hf hc hr hu hut hur.le hδ.le]
      linarith only [hδ]
    rw [mul_comm, mul_one_div, div_lt_iff₀' hl] at hv
    simpa [T, D, Peak.peak] using sub_neg.mpr hv

/-- Exact preservation of every lower bound on every nonnegative slope box. -/
theorem good_iff (h0 : 0 ≤ c) :
    let R := 1 / lam
    let H := perturb F R (shift R K) K
    let a := K ^ 2 / (16 * R ^ 4)
    Good H lam c ↔ c ^ 2 ≤ 2 * a := by
  intro R H a
  constructor
  · intro good
    by_contra! hbig
    obtain ⟨_, _, _, hp, hs, loss⟩ := peak_above hf hc hl hk hcap h0 hbig
    exact loss.not_ge ((good _ hs 0).mpr hp 0)
  · intro hsmall P hp b
    let w := R * Real.sqrt (2 * a)
    have hr : 0 < R := one_div_pos.mpr hl
    obtain ⟨ha, he, hwt, ht⟩ := cutoff_spec hr hk hcap
    have slope (i : ℤ) : |D P i| ≤ w := by
      have h := (le_div_iff₀' hl).mpr (hp i)
      rw [← mul_one_div, mul_comm c] at h
      exact h.trans (mul_le_mul_of_nonneg_left ((Real.le_sqrt h0 ha.le).mpr hsmall) hr.le)
    have cost (j : ℤ) := flux_bounds hf hc hl (hwt.trans ht).le he.le (slope j) (slope (j + 1))
    constructor
    · exact fun h j => (h j).trans (sub_le_self _ (cost j).1)
    · intro h j
      apply le_sub_comm.mpr
      apply (cost j).2.trans
      simp only [size, D, add_sub_cancel_right, neg_sub]
      have hz := sub_nonneg.mpr (h j)
      exact max_le (max_le (sub_le_sub_left (h _) _) hz) (max_le (sub_le_sub_left (h _) _) hz)

/-- Compare the three closed boxes for the same H. Only UnderCFL varies the ratio. -/
theorem fixed_thresholds :
    let R := 1 / lam
    let H := perturb F R (shift R K) K
    let a := K ^ 2 / (16 * R ^ 4)
    let r := root F R K / R
    0 < r ∧ r < 2 * a ∧ 2 * a < Real.sqrt (2 * a) ∧ Real.sqrt (2 * a) < 1 ∧
      ∀ c : ℝ, 0 ≤ c →
        (Rigidity.UnderCFL H c ↔ c ≤ r) ∧
        (Good H lam c ↔ c ≤ Real.sqrt (2 * a)) ∧
        ((∀ u v : Triple ℝ, inBox lam c u → inBox lam c v → ordered u v →
          update H lam u ≤ update H lam v) ↔ c ≤ 1) := by
  intro R H a r
  have hr : 0 < R := one_div_pos.mpr hl
  obtain ⟨_, ha, hhi, hlo, _, _, _, sharp⟩ := radius_bounds hf hc hr hk hcap
  obtain ⟨ha2, _, hwt, ht⟩ := cutoff_spec hr hk hcap
  have h1 : Real.sqrt (2 * a) < 1 :=
    lt_of_mul_lt_mul_left ((hwt.trans ht).trans_eq (mul_one R).symm) hr.le
  have hs : 2 * a < Real.sqrt (2 * a) := by
    have h := mul_lt_mul_of_pos_right h1 (Real.sqrt_pos_of_pos ha2)
    rwa [← sq, Real.sq_sqrt ha2.le, one_mul] at h
  refine ⟨ha.trans_le (sub_nonneg.mp hlo), hhi, hs, h1, ?_⟩
  intro c h0
  refine ⟨sharp c h0, (good_iff hf hc hl hk hcap h0).trans (Real.le_sqrt h0 ha2.le).symm, ?_⟩
  simpa only [le_refl, true_or, and_true] using box_iff hf hc hl hk hcap hl h0

/-- Requiring preservation at every natural iterate gives the same cutoff. -/
theorem iterate_iff (h0 : 0 ≤ c) :
    let R := 1 / lam
    let H := perturb F R (shift R K) K
    let a := K ^ 2 / (16 * R ^ 4)
    (∀ P : ℤ → ℝ, (∀ j, lam * |D P j| ≤ c) → ∀ (n : ℕ) (b : ℝ),
      (∀ j, b ≤ (T H lam)^[n] P j) ↔ ∀ j, b ≤ P j) ↔ c ≤ Real.sqrt (2 * a) := by
  intro R H a
  obtain ⟨_, _, _, h1, boxes⟩ := fixed_thresholds hf hc hl hk hcap
  obtain ⟨_, good, mono⟩ := boxes c h0
  constructor
  · exact fun h => good.mp (fun P hp b => h P hp 1 b)
  · intro h P hp n b
    have step := good.mpr h
    have ord := mono.mpr (h.trans h1.le)
    induction n generalizing P with
    | zero => rfl
    | succ n ih =>
      rw [Function.iterate_succ_apply]
      exact (ih _ (slope_step hl h0 ord hp)).trans (step P hp b)

end NumSpec.Primitive.Threshold
