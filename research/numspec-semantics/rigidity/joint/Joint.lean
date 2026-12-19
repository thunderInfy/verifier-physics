/-! Joint attainability of the three Burgers defects. See replay.py for the module header. -/

namespace NumSpec.Rigidity.Joint

open Sharp

noncomputable section

def Values (F : ℝ → ℝ → ℝ) (t a b z : ℝ) : Prop :=
  F t 0 - t ^ 2 / 2 = a * t ^ 2 / 2 ∧
  F 0 (-t) - t ^ 2 / 2 = b * t ^ 2 / 2 ∧
  -F (-t) t = z * t ^ 2 / 2

def Feasible (d a b z : ℝ) : Prop :=
  0 ≤ a ∧ 0 ≤ b ∧ 0 ≤ z ∧ a ≤ d ∧ b ≤ d ∧ a + b + z ≤ 2 * d

variable {F : ℝ → ℝ → ℝ} {c d t a b z : ℝ}

theorem necessary (hc : 0 < c) (ht : 0 < t) (hf : Consistent F) (h : UnderCFL F c)
    (hv : Values F t a b z) : Feasible (1 / c - 1) a b z := by
  obtain ⟨ha, hb, hz⟩ := hv
  obtain ⟨pa, pb, pz⟩ := h.defects_nonneg hc hf ht.le
  have left := h.nonneg_bound hc hf ht.le le_rfl
  have right := h.nonpos_bound hc hf le_rfl (neg_nonpos.mpr ht.le)
  rw [abs_of_nonneg pa, abs_of_pos ht, abs_zero, max_eq_left ht.le] at left
  rw [neg_sq, abs_of_nonneg pb, abs_zero, abs_neg, abs_of_pos ht, max_eq_right ht.le] at right
  have total := h.defect_sum_le hc hf ht.le
  unfold Feasible
  repeat' constructor
  all_goals
    apply le_of_mul_le_mul_right _ (pow_pos ht 2)
    linarith only [ha, hb, hz, pa, pb, pz, left, right, total]

def G (p q : ℝ) := P (p - P q) ^ 2 / 2

/-- The two terms share the budget for the positive part of the center. -/
def H (a u p q : ℝ) := a * G p q - u * G q p

def flux (d a b z p q : ℝ) :=
  let u := min z (d - a)
  E p q + H a u p q + H b (z - u) (-q) (-p)

theorem flux_consistent (d a b z : ℝ) : Consistent (flux d a b z) := by
  intro x
  have diag (w : ℝ) : G w w = 0 := by
    simp [G, show P (w - P w) = 0 from max_eq_right (sub_nonpos.mpr (le_max_left _ _))]
  simp [flux, H, diag, E_consistent x]

theorem flux_values (d a b z : ℝ) (ht : 0 ≤ t) : Values (flux d a b z) t a b z := by
  have zero (p q : ℝ) (hp : p ≤ 0) : G p q = 0 := by
    have h : P (p - P q) = 0 := max_eq_right (sub_nonpos.mpr (hp.trans (P_nonneg q)))
    simp [G, h]
  have axis (q : ℝ) (hq : q ≤ 0) : G t q = t ^ 2 / 2 := by
    simp [G, P, max_eq_right hq, max_eq_left ht]
  have hn := neg_nonpos.mpr ht
  simp [Values, flux, H, zero 0 _ le_rfl, zero (-t) _ hn, axis 0 le_rfl, axis (-t) hn,
    E, P, max_eq_left ht, max_eq_right hn]
  repeat' constructor
  all_goals ring

variable {l r s x y u : ℝ}

private theorem G_mono (hx : x ≤ y) (hr : r ≤ l) : G x l ≤ G y r := by
  unfold G
  linarith only [P_sq_mono (sub_le_sub hx (P_mono hr))]

private theorem H_mono (ha : 0 ≤ a) (hu : 0 ≤ u) (hx : x ≤ y) (hr : r ≤ l) :
    H a u x l ≤ H a u y r :=
  sub_le_sub (mul_le_mul_of_nonneg_left (G_mono hx hr) ha)
    (mul_le_mul_of_nonneg_left (G_mono hr hx) hu)

/-- Keep the positive-part increment in the two shifted square estimates. -/
private theorem G_center (r : ℝ) (hl : |l| ≤ s) (hy : |y| ≤ s) (hxy : x ≤ y) :
    G y r - G x r + G l x - G l y ≤ s * (P y - P x) := by
  have out := shifted_sq (P_nonneg x) (P_mono hxy) (P_nonneg r)
  rw [clip_first y (P_nonneg r), clip_first x (P_nonneg r)] at out
  have inc := shifted_sq (sub_nonneg.mpr (P_le hy)) (sub_le_sub_left (P_mono hxy) s)
    (sub_nonneg.mpr ((le_abs_self l).trans hl))
  rw [show s - P x - (s - l) = l - P x by ring,
      show s - P y - (s - l) = l - P y by ring] at inc
  unfold G
  linarith only [out, inc]

private theorem H_center (ha : 0 ≤ a) (hu : 0 ≤ u) (hd : a + u ≤ d)
    (hl : |l| ≤ s) (hr : |r| ≤ s) (hy : |y| ≤ s) (hxy : x ≤ y) :
    H a u y r - H a u x r + H a u l x - H a u l y ≤ d * (s * (P y - P x)) := by
  have pos := mul_nonneg ((abs_nonneg y).trans hy) (sub_nonneg.mpr (P_mono hxy))
  unfold H
  linarith only [mul_le_mul_of_nonneg_left (G_center r hl hy hxy) ha,
    mul_le_mul_of_nonneg_left (G_center l hr hy hxy) hu, mul_le_mul_of_nonneg_right hd pos]

theorem flux_underCFL (hc : 0 < c) (h : Feasible (1 / c - 1) a b z) :
    UnderCFL (flux (1 / c - 1) a b z) c := by
  let d := 1 / c - 1
  let u := min z (d - a)
  let v := z - u
  obtain ⟨ha, hb, hz, had, hbd, hsum⟩ := h
  have hu : 0 ≤ u := le_min hz (sub_nonneg.mpr had)
  have hv : 0 ≤ v := sub_nonneg.mpr (min_le_left _ _)
  have hau : a + u ≤ d := by linarith only [show u ≤ d - a from min_le_right _ _]
  have hbv : b + v ≤ d := by
    have lower : b + z - d ≤ u := le_min (by linarith only [hbd]) (by linarith only [hsum])
    unfold v
    linarith only [lower]
  let f := flux d a b z
  have mono {p q p' q' : ℝ} (hp : p ≤ p') (hq : q' ≤ q) : f p q ≤ f p' q' := by
    have base : E p q ≤ E p' q' := by
      unfold E
      linarith only [P_sq_mono hp, P_sq_mono (neg_le_neg hq)]
    exact add_le_add (add_le_add base (H_mono ha hu hp hq))
      (H_mono hb hv (neg_le_neg hq) (neg_le_neg hp))
  rintro lam hlam ⟨l, x, r⟩ ⟨l', y, r'⟩ ⟨hl, hx, hr⟩ ⟨_, hy, _⟩ ⟨hll, hxy, hrr⟩
  let s := c / lam
  have box {w : ℝ} (hw : lam * |w| ≤ c) : |w| ≤ s := (le_div_iff₀' hlam).mpr hw
  have negBox {w : ℝ} (hw : lam * |w| ≤ c) : |-w| ≤ s := by rw [abs_neg]; exact box hw
  have pos := H_center ha hu hau (box hl) (box hr) (box hy) hxy
  have neg := H_center hb hv hbv (negBox hr) (negBox hl) (negBox hx) (neg_le_neg hxy)
  have loss : f y r - f x r + f l x - f l y ≤ 1 / c * (s * (y - x)) := by
    dsimp only [f, flux]
    have split := congrArg (fun w => d * (s * w)) (split_increment x y)
    unfold d at *
    linarith only [E_center l r (box hx) (box hy) hxy, pos, neg, split]
  have total : f y r' - f l' y - (f x r - f l x) ≤ 1 / c * (s * (y - x)) := by
    linarith only [loss, mono (le_refl y) hrr, mono hll (le_refl y)]
  have step := mul_le_mul_of_nonneg_left total hlam.le
  rw [mul_left_comm lam (1 / c), ← mul_assoc lam s, show lam * s = c from
    mul_div_cancel₀ c hlam.ne', ← mul_assoc, div_mul_cancel₀ _ hc.ne', one_mul] at step
  change x - lam * (f x r - f l x) ≤ y - lam * (f y r' - f l' y)
  linarith only [step]

/-- A single explicit flux realizes the whole triple at every nonnegative scale. -/
theorem simultaneous (hc : 0 < c) (h : Feasible (1 / c - 1) a b z) :
    let f := flux (1 / c - 1) a b z
    Consistent f ∧ UnderCFL f c ∧ ∀ t : ℝ, 0 ≤ t → Values f t a b z :=
  ⟨flux_consistent _ _ _ _, flux_underCFL hc h, fun _ => flux_values _ _ _ _⟩

/-- Observing at even one positive scale gives exactly the same region. -/
theorem exists_iff (hc : 0 < c) (ht : 0 < t) :
    (∃ F, Consistent F ∧ UnderCFL F c ∧ Values F t a b z) ↔ Feasible (1 / c - 1) a b z := by
  constructor
  · rintro ⟨F, hf, h, hv⟩
    exact necessary hc ht hf h hv
  · intro h
    obtain ⟨hf, hCFL, hv⟩ := simultaneous hc h
    exact ⟨_, hf, hCFL, hv t ht.le⟩

/-- The optimum is over all matching fluxes at the specified scale. -/
theorem radius_isGreatest (ht : 0 < t) (ha : 0 ≤ a) (hb : 0 ≤ b) (hz : 0 ≤ z) :
    IsGreatest {r : ℝ | ∃ F, Consistent F ∧ UnderCFL F r ∧ Values F t a b z}
      (1 / (1 + max (max a b) ((a + b + z) / 2))) := by
  let m := max (max a b) ((a + b + z) / 2)
  have hm : max (max a b) ((a + b + z) / 2) ≤ m := le_rfl
  obtain ⟨hab, hsum⟩ := max_le_iff.mp hm
  obtain ⟨ham, hbm⟩ := max_le_iff.mp hab
  have hp : 0 < 1 + m := add_pos_of_pos_of_nonneg zero_lt_one (ha.trans ham)
  have hc := one_div_pos.mpr hp
  refine ⟨(exists_iff hc ht).mpr ?_, ?_⟩
  · rw [one_div_one_div, add_comm (1 : ℝ), add_sub_cancel_right]
    exact ⟨ha, hb, hz, ham, hbm, by linarith only [hsum]⟩
  · intro r hr
    rcases le_or_gt r 0 with hn | hrpos
    · exact hn.trans hc.le
    obtain ⟨_, _, _, har, hbr, hzr⟩ := (exists_iff hrpos ht).mp hr
    have bound : m ≤ 1 / r - 1 := max_le (max_le har hbr) (by linarith only [hzr])
    exact (le_div_iff₀' hp).mpr ((le_div_iff₀ hrpos).mp (by linarith only [bound]))

end

end NumSpec.Rigidity.Joint
