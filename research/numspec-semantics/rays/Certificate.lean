/- Append after Evaluate.lean, with Mathlib.Tactic.Linarith imported. -/
namespace NumSpec.Rays

structure Certificate where
  radius : ℚ
  z : Triple ℚ
  l : Triple ℚ
  r : Triple ℚ

def balance (f : Flux) (z w : Triple ℚ) : Option Quad :=
  both minus (quadratic (z.1, w.1) (z.2.1, w.2.1) f)
    (quadratic (z.2.1, w.2.1) (z.2.2, w.2.2) f)

/-- Right ray minus left ray, each with incoming minus outgoing flux. -/
def delta (f : Flux) (d : Certificate) : Option Quad :=
  both minus (balance f d.z d.r) (balance f d.z d.l)

def check (f : Flux) (d : Certificate) : Bool :=
  match delta f d with
  | none => false
  | some a => decide (
      0 ≤ d.radius ∧ inBox 1 1 d.z ∧ inBox 1 1 d.l ∧ inBox 1 1 d.r ∧ ordered d.l d.r ∧
      a.1 = 0 ∧ a.2.1 < 0 ∧ d.r.2.1 - d.l.2.1 + d.radius * a.2.1 = 0)

noncomputable def state (x y : ℝ) (z w : Triple ℚ) : Triple ℝ :=
  (blend x y (z.1, w.1), blend x y (z.2.1, w.2.1), blend x y (z.2.2, w.2.2))

theorem balance_sound {x y : ℝ} (hx : 0 ≤ x) (hy : 0 ≤ y)
    {f : Flux} {z w : Triple ℚ} {a : Quad} (h : balance f z w = some a) (lam : ℝ) :
    H f lam (state x y z w) = blend x y (z.2.1, w.2.1) + lam * form x y a := by
  simp only [balance, both, Option.bind_eq_some_iff, Option.map_eq_some_iff] at h
  obtain ⟨u, hu, v, hv, rfl⟩ := h
  simp only [H, state, quadratic_sound hx hy hu, quadratic_sound hx hy hv]
  simp [form, minus]
  ring

/-- With weights s(1−t), st this is st times the center gap plus
    st · (λs) · (A + Bt), where A is the mixed coefficient and B = a₂ − A. -/
theorem difference {s t : ℝ} (hs : 0 ≤ s) (ht : 0 ≤ t) (ht' : t ≤ 1)
    {f : Flux} {d : Certificate} {a : Quad} (h : delta f d = some a) (hz : a.1 = 0)
    (lam : ℝ) :
    H f lam (state (s * (1-t)) (s*t) d.z d.r) - H f lam (state (s * (1-t)) (s*t) d.z d.l) =
    s*t * ((d.r.2.1 : ℝ) - d.l.2.1 + lam*s * (a.2.1 + ((a.2.2 : ℝ) - a.2.1)*t)) := by
  have hx := mul_nonneg hs (sub_nonneg.mpr ht')
  have hy := mul_nonneg hs ht
  simp only [delta, both, Option.bind_eq_some_iff, Option.map_eq_some_iff] at h
  obtain ⟨u, hu, v, hv, rfl⟩ := h
  have he : u.1 = v.1 := sub_eq_zero.mp hz
  rw [balance_sound hx hy hu, balance_sound hx hy hv]
  simp [form, minus, blend, he]
  ring

/-- The negative intercept dominates the linear correction for small t. -/
theorem small {gap R A c : ℝ} (hA : A < 0) (hR : gap + R*A = 0) (hc : R < c) (B : ℝ) :
    ∃ t : ℝ, 0 < t ∧ t ≤ 1 ∧ gap + c*(A + B*t) < 0 := by
  let m := -(gap + c*A)
  have hm : 0 < m := neg_pos.mpr (by linarith only [hR, mul_lt_mul_of_neg_right hc hA])
  let D := m + 1 + |c*B|
  have hD : m < D := by unfold D; linarith only [abs_nonneg (c*B)]
  have hpos := hm.trans hD
  let t := m / D
  have ht : 0 < t := div_pos hm hpos
  refine ⟨t, ht, (div_lt_iff₀ hpos |>.mpr (by simpa using hD)).le, ?_⟩
  have hlt : c*B < D := by unfold D; linarith only [le_abs_self (c*B), hm]
  have hprod : c*B*t < m :=
    (mul_lt_mul_of_pos_right hlt ht).trans_eq (mul_div_cancel₀ m hpos.ne')
  unfold m at hprod
  linarith only [hprod]

theorem state_box {x y lam c : ℝ} (hx : 0 ≤ x) (hy : 0 ≤ y) (hlam : 0 < lam)
    (hc : lam * (x + y) = c) {z w : Triple ℚ} (hz : inBox 1 1 z) (hw : inBox 1 1 w) :
    inBox lam c (state x y z w) := by
  simp only [inBox, one_mul] at hz hw
  have coord (a b : ℚ) (ha : |a| ≤ 1) (hb : |b| ≤ 1) :
      lam * |blend x y (a, b)| ≤ c := by
    rw [← hc]
    apply mul_le_mul_of_nonneg_left _ hlam.le
    have ha' : |(a : ℝ)| ≤ 1 := by exact_mod_cast ha
    have hb' : |(b : ℝ)| ≤ 1 := by exact_mod_cast hb
    apply (abs_add_le (x * (a : ℝ)) (y * (b : ℝ))).trans
    rw [abs_mul, abs_mul, abs_of_nonneg hx, abs_of_nonneg hy]
    exact add_le_add (mul_le_of_le_one_right hx ha') (mul_le_of_le_one_right hy hb')
  exact ⟨coord _ _ hz.1 hw.1, coord _ _ hz.2.1 hw.2.1, coord _ _ hz.2.2 hw.2.2⟩

theorem state_order {x y : ℝ} (hx : 0 ≤ x) (hy : 0 ≤ y) (z : Triple ℚ)
    {l r : Triple ℚ} (h : ordered l r) : ordered (state x y z l) (state x y z r) :=
  ⟨blend_le hx hy ⟨le_rfl, h.1⟩, blend_le hx hy ⟨le_rfl, h.2.1⟩,
    blend_le hx hy ⟨le_rfl, h.2.2⟩⟩

theorem sound {f : Flux} {d : Certificate} (h : check f d = true)
    (c : ℝ) (hc : (d.radius : ℝ) < c) (lam : ℝ) (hlam : 0 < lam) :
    ∃ u v : Triple ℝ, ordered u v ∧ inBox lam c u ∧ inBox lam c v ∧ H f lam v < H f lam u := by
  unfold check at h
  split at h
  · contradiction
  rename_i a ha
  obtain ⟨hr, hz, hl, hu, ho, hzero, hA, hR⟩ := of_decide_eq_true h
  have hr' : 0 ≤ (d.radius : ℝ) := by exact_mod_cast hr
  have hA' : (a.2.1 : ℝ) < 0 := by exact_mod_cast hA
  have hR' : (d.r.2.1 : ℝ) - d.l.2.1 + d.radius * (a.2.1 : ℝ) = 0 := by exact_mod_cast hR
  obtain ⟨t, ht, ht', hneg⟩ := small hA' hR' hc ((a.2.2 : ℝ) - a.2.1)
  let s := c / lam
  have hs : 0 < s := div_pos (hr'.trans_lt hc) hlam
  have he : lam * s = c := mul_div_cancel₀ c hlam.ne'
  have hsum : lam * (s * (1-t) + s*t) = c := by rw [← mul_add, sub_add_cancel, mul_one, he]
  have hx := mul_nonneg hs.le (sub_nonneg.mpr ht')
  have hy := mul_pos hs ht
  refine ⟨_, _, state_order hx hy.le d.z ho, state_box hx hy.le hlam hsum hz hl,
    state_box hx hy.le hlam hsum hz hu, ?_⟩
  rw [← sub_neg, difference hs.le ht.le ht' ha hzero, he]
  exact mul_neg_of_pos_of_neg hy hneg

#print axioms sound

end NumSpec.Rays
