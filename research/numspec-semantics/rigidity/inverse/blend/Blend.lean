/-! Real blends of local Rusanov and the inverse solver output. See replay.py. -/

namespace NumSpec.Rigidity.Blend

noncomputable section

def L (p q : ℝ) := eval p q Paper.localFlux
def G (p q : ℝ) := eval p q (Inverse.candidate (3/4) (3/4) (-1/2))
def F (α p q : ℝ) := (1 - α) * L p q + α * G p q

def radius (α : ℝ) := if 0 ≤ α ∧ α ≤ 1 then 1 / (3 - α) else 0

theorem G_eq_joint (p q : ℝ) : G p q = Joint.flux 1 (1/2) (1/2) 1 p q := by
  unfold G Inverse.candidate
  rw [Inverse.eval_compile]
  norm_num [Inverse.axis, Inverse.mixed, Inverse.budget, max_def]

private theorem local_formula (p q : ℝ) :
    L p q = (p ^ 2 + q ^ 2) / 4 - max |p| |q| * (q - p) / 2 := by
  simp [L, Paper.localFlux, Paper.rusanov, eval]
  ring

private theorem joint_formula (p q : ℝ) :
    G p q = Sharp.E p q + (Joint.G p q - Joint.G q p) / 2 +
      (Joint.G (-q) (-p) - Joint.G (-p) (-q)) / 2 := by
  rw [G_eq_joint]
  norm_num [Joint.flux, Joint.H, min_def]
  ring

variable {p q x b α c lam : ℝ}

private theorem nonneg_agree (hp : 0 ≤ p) (hq : 0 ≤ q) : G p q = L p q := by
  rw [joint_formula, local_formula, abs_of_nonneg hp, abs_of_nonneg hq]
  simp only [Joint.G, Sharp.E, Sharp.P, max_eq_left hp, max_eq_left hq,
    max_eq_right (neg_nonpos.mpr hp), max_eq_right (neg_nonpos.mpr hq), sub_zero]
  rcases le_total p q with h | h
  · rw [max_eq_right h, max_eq_right (sub_nonpos.mpr h), max_eq_left (sub_nonneg.mpr h)]
    ring
  · rw [max_eq_left h, max_eq_left (sub_nonneg.mpr h), max_eq_right (sub_nonpos.mpr h)]
    ring

theorem same_sign (h : 0 ≤ p * q) : G p q = L p q := by
  rcases mul_nonneg_iff.mp h with ⟨hp, hq⟩ | ⟨hp, hq⟩
  · exact nonneg_agree hp hq
  have reflected := nonneg_agree (neg_nonneg.mpr hq) (neg_nonneg.mpr hp)
  rw [joint_formula, local_formula] at reflected ⊢
  simp only [Sharp.E, neg_neg, neg_sq, abs_neg, max_comm |q| |p|] at reflected ⊢
  linarith only [reflected]

private theorem joint_mixed (hp : 0 ≤ p) (hq : 0 ≤ q) :
    G p (-q) = 3 * (p ^ 2 + q ^ 2) / 4 ∧ G (-p) q = -(p ^ 2 + q ^ 2) / 4 := by
  rw [joint_formula, joint_formula]
  simp only [Joint.G, Sharp.E, Sharp.P, neg_neg, max_eq_left hp, max_eq_left hq,
    max_eq_right (neg_nonpos.mpr hp), max_eq_right (neg_nonpos.mpr hq), sub_zero,
    max_eq_right (sub_nonpos.mpr ((neg_nonpos.mpr hp).trans hq)),
    max_eq_right (sub_nonpos.mpr ((neg_nonpos.mpr hq).trans hp))]
  constructor <;> ring

/-- The two signs of the correction, with p and q denoting magnitudes. -/
theorem mixed (hp : 0 ≤ p) (hq : 0 ≤ q) :
    G p (-q) - L p (-q) = -(min p q * (max p q - min p q)) / 2 ∧
    G (-p) q - L (-p) q = min p q * (max p q - min p q) / 2 := by
  obtain ⟨h₁, h₂⟩ := joint_mixed hp hq
  rw [h₁, h₂, local_formula, local_formula, abs_neg, abs_neg,
    abs_of_nonneg hp, abs_of_nonneg hq]
  rcases le_total p q with h | h
  · rw [min_eq_left h, max_eq_right h]
    constructor <;> ring
  · rw [min_eq_right h, max_eq_left h]
    constructor <;> ring

/-- Includes both axes and both diagonals at every scale. -/
theorem agreement (α : ℝ) (h : 0 ≤ p * q ∨ |p| = |q|) : F α p q = L p q := by
  have eq : G p q = L p q := by
    rcases h with h | h
    · exact same_sign h
    rcases abs_eq_abs.mp h with rfl | rfl
    · exact same_sign (mul_self_nonneg _)
    rcases le_total 0 q with hq | hq
    · simpa [sub_eq_zero] using (mixed hq hq).2
    · simpa [sub_eq_zero] using (mixed (neg_nonneg.mpr hq) (neg_nonneg.mpr hq)).1
  rw [F, eq]
  ring

theorem consistent (α : ℝ) : Consistent (F α) := by
  intro p
  rw [agreement α (.inr rfl), local_formula]
  ring

/-- Move the center from x to b with both neighboring states fixed at −x. -/
theorem center_change (α lam : ℝ) (hx : 0 ≤ x) (hxb : x ≤ b) :
    update (F α) lam (-x, b, -x) - update (F α) lam (-x, x, -x) =
      (b - x) * (1 - lam * (b + (2 - α) * x)) := by
  have hb := hx.trans hxb
  simp only [update, F, (joint_mixed hb hx).1, (joint_mixed hx hb).2,
    (joint_mixed hx hx).1, (joint_mixed hx hx).2, local_formula, abs_neg,
    abs_of_nonneg hx, abs_of_nonneg hb, max_eq_left hxb, max_eq_right hxb, max_self]
  ring

private theorem endpoints : UnderCFL L (1/3) ∧ UnderCFL G (1/2) := by
  constructor
  · obtain ⟨d, _, hr, cert⟩ := Inverse.Examples.local_third
    apply (underCFL_eval_iff Paper.localFlux _).mpr
    apply ((Center.sharp cert).1 _ (by norm_num)).mpr
    rw [hr]
    norm_num
  · obtain ⟨d, _, hs⟩ := Inverse.synthesize_complete (x := 3/4) (y := 3/4) (w := -1/2)
      (by decide +kernel) (by decide +kernel) (by decide +kernel)
    have hr : (d.radius : ℝ) = 1/2 := by
      rw [show d.radius = 1/2 from hs.radius.trans (by decide +kernel)]
      norm_num
    rw [← hr]
    exact hs.monotone

def Step (α lam c : ℝ) : Prop :=
  ∀ u v : Triple ℝ, inBox lam c u → inBox lam c v → ordered u v →
    update (F α) lam u ≤ update (F α) lam v

private theorem interpolate (ha : 0 ≤ α) (ha' : α ≤ 1) (hl : 0 < lam)
    (hc : c ≤ 1 / (3 - α)) : Step α lam c := by
  have hk : 0 < 3 - α := by linarith
  have fit {t : ℝ} (ht : 0 < t) {u : Triple ℝ} (hu : inBox lam c u) :
      inBox (lam * (3 - α) / t) (1 / t) u := by
    have point {z : ℝ} (hz : lam * |z| ≤ c) : lam * (3 - α) / t * |z| ≤ 1 / t := by
      rw [div_mul_eq_mul_div, mul_right_comm lam]
      exact div_le_div_of_nonneg_right ((le_div_iff₀ hk).mp (hz.trans hc)) ht.le
    exact ⟨point hu.1, point hu.2.1, point hu.2.2⟩
  intro u v hu hv huv
  have cmpL := endpoints.1 (lam * (3 - α) / 3) (div_pos (mul_pos hl hk) (by norm_num)) u v
    (fit (by norm_num) hu) (fit (by norm_num) hv) huv
  have cmpG := endpoints.2 (lam * (3 - α) / 2) (div_pos (mul_pos hl hk) (by norm_num)) u v
    (fit (by norm_num) hu) (fit (by norm_num) hv) huv
  -- Clear the common denominator of the two convex weights.
  apply le_of_mul_le_mul_left _ hk
  rcases u with ⟨a, y, d⟩
  rcases v with ⟨a', y', d'⟩
  simp only [update, F] at cmpL cmpG ⊢
  linarith only [mul_le_mul_of_nonneg_left cmpL
    (mul_nonneg (show (0 : ℝ) ≤ 3 by norm_num) (sub_nonneg.mpr ha')),
    mul_le_mul_of_nonneg_left cmpG (mul_nonneg (show (0 : ℝ) ≤ 2 by norm_num) ha)]

private theorem box (hl : 0 < lam) (top : lam * b = c) (hx : 0 ≤ x) (hxb : x ≤ b) :
    lam * |x| ≤ c ∧ lam * |-x| ≤ c := by
  rw [abs_neg, abs_of_nonneg hx, and_self]
  exact (mul_le_mul_of_nonneg_left hxb hl.le).trans_eq top

private theorem center_bound (ha : α ≤ 1) (hl : 0 < lam) (mono : Step α lam c) :
    c ≤ 1 / (3 - α) := by
  by_contra! hc
  have hk : 0 < 3 - α := by linarith
  let b := c / lam
  let t := 1 / (3 - α) / lam
  let x := (b + t) / 2
  have ht : 0 < t := div_pos (one_div_pos.mpr hk) hl
  have htb : t < b := div_lt_div_of_pos_right hc hl
  have htx : t < x := by unfold x; linarith
  have hxb : x < b := by unfold x; linarith
  have hx := (ht.trans htx).le
  have top : lam * b = c := mul_div_cancel₀ c hl.ne'
  obtain ⟨xp, xn⟩ := box hl top hx hxb.le
  have bp := (box hl top (hx.trans hxb.le) le_rfl).1
  have cmp := mono (-x, x, -x) (-x, b, -x) ⟨xn, xp, xn⟩ ⟨xn, bp, xn⟩
    ⟨le_rfl, hxb.le, le_rfl⟩
  have high := (div_lt_iff₀ hk).mp ((div_lt_iff₀' hl).mp htx)
  have neg : 1 - lam * (b + (2 - α) * x) < 0 := by
    linarith only [high, mul_lt_mul_of_pos_left hxb hl]
  have drop := mul_neg_of_pos_of_neg (sub_pos.mpr hxb) neg
  rw [← center_change α lam hx hxb.le] at drop
  exact cmp.not_gt (sub_neg.mp drop)

-- The same interior displacement construction works for either side move.
private theorem displacement {s n d : ℝ} (hs : 0 < s) (hn : 0 < n) (hnd : n < d) :
    ∃ y, 0 < y ∧ y < s ∧ d * y = n * s := by
  have hd := hn.trans hnd
  exact ⟨n * s / d, div_pos (mul_pos hn hs) hd,
    (div_lt_iff₀' hd).mpr (mul_lt_mul_of_pos_right hnd hs), mul_div_cancel₀ _ hd.ne'⟩

private theorem left_failure (ha : α < 0) (hl : 0 < lam) (hc : 0 < c) : ¬ Step α lam c := by
  intro mono
  let s := c / lam
  have hs : 0 < s := div_pos hc hl
  have top : lam * s = c := mul_div_cancel₀ c hl.ne'
  obtain ⟨y, hy, hys, eq⟩ :=
    displacement hs (neg_pos.mpr ha) (show -α < 1 - 2 * α by linarith)
  have hx := (sub_pos.mpr hys).le
  have hxs := sub_le_self s hy.le
  obtain ⟨sp, sn⟩ := box hl top hs.le le_rfl
  have xn := (box hl top hx hxs).2
  have z := (box hl top le_rfl hs.le).1
  have cmp := mono (-s, s, 0) (-(s - y), s, 0) ⟨sn, sp, z⟩ ⟨xn, sp, z⟩
    ⟨neg_le_neg hxs, le_rfl, le_rfl⟩
  have change : 4 * (F α (-(s - y)) s - F α (-s) s) =
      y * ((1 - 2 * α) * y + 2 * α * s) := by
    simp only [F, (joint_mixed hx hs.le).2, (joint_mixed hs.le hs.le).2, local_formula,
      abs_neg, abs_of_nonneg hx, abs_of_nonneg hs.le, max_eq_right hxs, max_self]
    ring
  rw [eq] at change
  have drop : F α (-(s - y)) s < F α (-s) s := by
    linarith only [change, mul_neg_of_pos_of_neg hy (mul_neg_of_neg_of_pos ha hs)]
  simp only [update] at cmp
  linarith only [cmp, mul_lt_mul_of_pos_left drop hl]

private theorem right_failure (ha : 1 < α) (hl : 0 < lam) (hc : 0 < c) : ¬ Step α lam c := by
  intro mono
  let s := c / lam
  have hs : 0 < s := div_pos hc hl
  have top : lam * s = c := mul_div_cancel₀ c hl.ne'
  obtain ⟨y, hy, hys, eq⟩ :=
    displacement hs (sub_pos.mpr ha) (show α - 1 < 1 + 2 * α by linarith)
  have sp := (box hl top hs.le le_rfl).1
  have yn := (box hl top hy.le hys.le).2
  have z := (box hl top le_rfl hs.le).1
  have cmp := mono (0, s, -y) (0, s, 0) ⟨z, sp, yn⟩ ⟨z, sp, z⟩
    ⟨le_rfl, le_rfl, neg_nonpos.mpr hy.le⟩
  have change : 4 * (F α s (-y) - F α s 0) =
      y * ((1 + 2 * α) * y + 2 * (1 - α) * s) := by
    have g0 : G s 0 = 3 * (s ^ 2 + 0 ^ 2) / 4 := by
      simpa using (joint_mixed hs.le (le_refl 0)).1
    simp only [F, (joint_mixed hs.le hy.le).1, g0, local_formula,
      abs_neg, abs_of_nonneg hy.le, abs_of_nonneg hs.le, abs_zero,
      max_eq_left hys.le, max_eq_left hs.le]
    ring
  rw [eq] at change
  have drop : F α s (-y) < F α s 0 := by
    linarith only [change, mul_pos hy (mul_pos (sub_pos.mpr ha) hs)]
  simp only [update] at cmp
  linarith only [cmp, mul_lt_mul_of_pos_left drop hl]

/-- Sharp even when the positive step ratio is fixed in advance. -/
theorem step_iff (α : ℝ) (hc : 0 ≤ c) (hl : 0 < lam) :
    Step α lam c ↔ c ≤ radius α := by
  unfold radius
  split
  next h => exact ⟨center_bound h.2 hl, interpolate h.1 h.2 hl⟩
  next h =>
    constructor
    · intro mono
      by_contra! pos
      exact h ⟨le_of_not_gt (fun ha => left_failure ha hl pos mono),
        le_of_not_gt (fun ha => right_failure ha hl pos mono)⟩
    · intro hz
      have eq := le_antisymm hz hc
      subst c
      have singleton (w : Triple ℝ) (hw : inBox lam 0 w) : w = (0, 0, 0) := by
        simpa [inBox, ← le_div_iff₀' hl, Prod.ext_iff] using hw
      intro u v hu hv _
      rw [singleton u hu, singleton v hv]

theorem underCFL_iff (α : ℝ) (hc : 0 ≤ c) :
    UnderCFL (F α) c ↔ c ≤ radius α :=
  ⟨fun h => (step_iff α hc zero_lt_one).mp (h 1 zero_lt_one),
   fun h _ hl => (step_iff α hc hl).mpr h⟩

def u := toReal Paper.witness.u
def v := toReal Paper.witness.v

theorem paper_inputs :
    (Paper.witness.lam : ℝ) = 1 ∧ (Paper.spec.bound : ℝ) = 1/2 ∧
    u = (-2/5, 2/5, -2/5) ∧ v = (-2/5, 1/2, -2/5) := by
  norm_num [u, v, toReal, Paper.witness, Paper.spec]

theorem paper_box : ordered u v ∧ inBox 1 (1/2) u ∧ inBox 1 (1/2) v := by
  rw [paper_inputs.2.2.1, paper_inputs.2.2.2]
  norm_num [ordered, inBox, abs_of_pos, abs_of_neg]

theorem paper_values (α : ℝ) :
    update (F α) 1 u = 2/25 ∧ update (F α) 1 v = 1/20 + α/25 := by
  rw [paper_inputs.2.2.1, paper_inputs.2.2.2, neg_div]
  have base : update (F α) 1 (-(2/5), 2/5, -(2/5)) = 2/25 := by
    simp only [update, agreement α (.inr (abs_neg (2/5))),
      agreement α (.inr (abs_neg (2/5)).symm), local_formula]
    norm_num [abs_of_pos, abs_of_neg, max_def]
  have change := center_change α 1 (x := 2/5) (b := 1/2) (by norm_num) (by norm_num)
  exact ⟨base, by linarith only [base, change]⟩

theorem paper_transition (α : ℝ) :
    (update (F α) 1 v < update (F α) 1 u ↔ α < 3/4) ∧
    (update (F α) 1 v = update (F α) 1 u ↔ α = 3/4) := by
  rw [(paper_values α).1, (paper_values α).2]
  constructor <;> constructor <;> intro h <;> linarith

theorem optimizer_values : update G 1 u = 2/25 ∧ update G 1 v = 9/100 := by
  have eq : F 1 = G := by funext p q; simp [F]
  have hv := paper_values 1
  rw [eq] at hv
  exact ⟨hv.1, hv.2.trans (by norm_num)⟩

/-- The pair has stopped refuting, yet the same box still fails at the same step. -/
theorem paper_gap (lo : 3/4 ≤ α) (hi : α < 1) :
    update (F α) 1 u ≤ update (F α) 1 v ∧ ¬ Step α 1 (1/2) := by
  refine ⟨le_of_not_gt (fun h => lo.not_gt ((paper_transition α).1.mp h)), ?_⟩
  rw [step_iff α (by norm_num) zero_lt_one, radius, if_pos ⟨by linarith, hi.le⟩,
    le_div_iff₀ (by linarith : 0 < 3 - α)]
  linarith

/-- The separate constant-speed control differs on an axis for every α. -/
theorem frozen_control (α : ℝ) :
    let f := Paper.rusanov .L .R (.lit (2/5))
    H f 1 v = 7/50 ∧ eval (1 : ℝ) 0 f ≠ F α 1 0 := by
  dsimp only
  rw [paper_inputs.2.2.2, agreement α (p := 1) (q := 0) (.inl (by norm_num)), local_formula]
  norm_num [H, Paper.rusanov, eval, max_def]

end

end NumSpec.Rigidity.Blend
