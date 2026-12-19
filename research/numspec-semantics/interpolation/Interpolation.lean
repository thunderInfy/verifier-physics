/-! Exact CFL radius and relative loss of a positive-part Burgers interpolant. -/

namespace NumSpec.Rigidity.Interpolation

open Sharp (P E)

noncomputable section

def R (p q : ℝ) := P p * P (-q)
def Q (p q : ℝ) := P (-p) * P q
def G (p q : ℝ) := P (p - P q) ^ 2
def H (p q : ℝ) := P (-q - P (-p)) ^ 2

def I (A B C W p q : ℝ) :=
  E p q + (A - 1/2) * (G p q - R p q) + (B - 1/2) * (H p q - R p q) +
    C * Q p q + (W - 1) * R p q

def Matches (F : ℝ → ℝ → ℝ) (A B C W : ℝ) : Prop :=
  F 1 0 = A ∧ F 0 (-1) = B ∧ F (-1) 1 = C ∧ F 1 (-1) = W

theorem consistent (A B C W : ℝ) : Consistent (I A B C W) := by
  intro x
  have diag (u : ℝ) : P (u - P u) = 0 := max_eq_right (sub_nonpos.mpr (le_max_left _ _))
  have prod : P x * P (-x) = 0 := by
    rcases le_total x 0 with hx | hx
    · rw [show P x = 0 from max_eq_right hx, zero_mul]
    · rw [show P (-x) = 0 from max_eq_right (neg_nonpos.mpr hx), mul_zero]
  simp [I, R, Q, G, H, Sharp.E_consistent x, diag, prod, mul_comm (P (-x)) (P x)]

theorem observations (A B C W : ℝ) : Matches (I A B C W) A B C W := by
  norm_num [Matches, I, G, H, R, Q, E, P, max_def]

def Admissible (A B C W : ℝ) : Prop :=
  1/2 ≤ A ∧ 1/2 ≤ B ∧ C ≤ 0 ∧ max A B ≤ W

def a (A : ℝ) := 2 * A - 1
def b (B : ℝ) := 2 * B - 1
def z (C : ℝ) := -2 * C
def h (A B W : ℝ) := W - A - B
def d (A B : ℝ) := |A - B|
def J (A B C W : ℝ) := W + d A B - C
def M (A B C W : ℝ) := Four.M (a A) (b B) (z C) W

variable {A B C W c : ℝ}

private theorem slice (A B C W : ℝ) {p : ℝ} (hp : 0 ≤ p) :
    I A B C W p (-1) = B + A * p ^ 2 + h A B W * p := by
  simp [I, E, G, H, R, Q, P, max_eq_left hp, max_eq_right (neg_nonpos.mpr hp), h]
  ring

/-- The minimizer on the positive half-axis witnesses failure of left monotonicity. -/
theorem negative_h_loss (hA : 1/2 ≤ A) (hh : h A B W < 0) :
    let p := (A + B - W) / (2 * A)
    0 < p ∧ I A B C W 0 (-1) - I A B C W p (-1) = A * p ^ 2 := by
  intro p
  unfold h at hh
  have hp : 0 < p := div_pos (by linarith) (by linarith)
  refine ⟨hp, ?_⟩
  rw [slice _ _ _ _ hp.le, (observations A B C W).2.1]
  have eq : 2 * A * p = A + B - W := mul_div_cancel₀ _ (by linarith : 2 * A ≠ 0)
  unfold h
  linarith only [congrArg (· * p) eq]

private theorem h_nonneg (hA : 1/2 ≤ A) (hc : 0 < c) (hf : UnderCFL (I A B C W) c) :
    0 ≤ h A B W := by
  by_contra! hh
  obtain ⟨hp, loss⟩ := negative_h_loss (C := C) hA hh
  have dec := (mul_pos (by linarith : 0 < A) (pow_pos hp 2)).trans_eq loss.symm
  exact (sub_pos.mp dec).not_ge (hf.left_mono hc (-1) hp.le)

private theorem axis (A B : ℝ) : 2 * max A B = A + B + d A B := by
  unfold d
  rcases le_total B A with h | h
  · rw [max_eq_left h, abs_of_nonneg (sub_nonneg.mpr h)]
    ring
  · rw [max_eq_right h, abs_of_nonpos (sub_nonpos.mpr h)]
    ring

private theorem split_J (A B C W : ℝ) :
    J A B C W = 2 * max A B + h A B W + -C := by
  rw [axis, J, h]
  ring

private theorem base_pos (hA : 1/2 ≤ A) (B : ℝ) : 0 < 2 * max A B := by
  linarith only [hA, le_max_left A B]

private theorem J_pos (ok : Admissible A B C W) : 0 < J A B C W := by
  obtain ⟨hA, _, hC, hW⟩ := ok
  unfold J d
  linarith only [hA, hC, hW, le_max_left A B, abs_nonneg (A - B)]

/-- Negating the transpose just exchanges the two neighbors in the update. -/
private def swap (F : ℝ → ℝ → ℝ) (p q : ℝ) := -F q p

private theorem swap_underCFL {F : ℝ → ℝ → ℝ} (hf : UnderCFL F c) : UnderCFL (swap F) c := by
  rintro lam hlam ⟨l, x, r⟩ ⟨l', y, r'⟩ ⟨hl, hx, hr⟩ ⟨hl', hy, hr'⟩ ⟨ol, ox, or'⟩
  have cmp := hf lam hlam (r, x, l) (r', y, l')
    ⟨hr, hx, hl⟩ ⟨hr', hy, hl'⟩ ⟨or', ox, ol⟩
  simpa only [update, swap, neg_sub_neg] using cmp

private def base (A B : ℝ) := Joint.flux (2 * max A B - 1) (a A) (b B) 0

private theorem base_underCFL (hA : 1/2 ≤ A) (hB : 1/2 ≤ B) :
    UnderCFL (base A B) (1 / (2 * max A B)) := by
  have hp := one_div_pos.mpr (base_pos hA B)
  have feas : Joint.Feasible (1 / (1 / (2 * max A B)) - 1) (a A) (b B) 0 := by
    rw [one_div_one_div]
    unfold Joint.Feasible a b
    repeat' constructor
    all_goals linarith only [hA, hB, le_max_left A B, le_max_right A B]
  have hf := Joint.flux_underCFL hp feas
  rw [one_div_one_div] at hf
  exact hf

private theorem decompose (A B C W : ℝ) :
    I A B C W = swap (Four.addProduct (swap (Four.addProduct (base A B) (h A B W))) (-C)) := by
  funext p q
  have hu : 0 ≤ 2 * max A B - 1 - (2 * A - 1) := by linarith only [le_max_left A B]
  simp only [swap, Four.addProduct, base, Joint.flux, min_eq_left hu, Joint.H, Joint.G,
    I, G, H, R, Q, h, a, b]
  ring

private theorem at_radius (ok : Admissible A B C W) (hh : 0 ≤ h A B W) :
    UnderCFL (I A B C W) (1 / J A B C W) := by
  have hp := one_div_pos.mpr (J_pos ok)
  obtain ⟨hA, hB, hC, _⟩ := ok
  have mid := one_div_pos.mpr (add_pos_of_pos_of_nonneg (base_pos hA B) hh)
  have first := Four.addProduct_underCFL (one_div_pos.mpr (base_pos hA B)) mid hh
    (by rw [one_div_one_div, one_div_one_div]) (base_underCFL hA hB)
  rw [decompose]
  exact swap_underCFL (Four.addProduct_underCFL mid hp (neg_nonneg.mpr hC)
    (by rw [one_div_one_div, one_div_one_div, split_J]) (swap_underCFL first))

private theorem mixed (A B C W : ℝ) {p : ℝ} (hp : 0 ≤ p) :
    I A B C W (-1) p = C * p := by
  have hn : -1 - p ≤ 0 := by linarith
  simp [I, E, G, H, R, Q, P, max_eq_left hp, max_eq_right (neg_nonpos.mpr hp),
    max_eq_right hn, max_eq_right (show -p - 1 ≤ 0 by linarith)]

/-- The center loss with both neighbors fixed at -1 approaches the full bound. -/
private theorem center_bound (hc : 0 < c) (hf : UnderCFL (I A B C W) c)
    {ε : ℝ} (he : 0 < ε) (he1 : ε ≤ 1) :
    W + A - B - C - A * ε ≤ 1 / c := by
  have hx := sub_nonneg.mpr he1
  have hy : 1 - ε ≤ 1 := sub_le_self _ he.le
  have hn : |(-1 : ℝ)| ≤ 1 := by norm_num
  have cmp := (le_div_iff₀' hc).mpr (hf.center hc zero_lt_one hn hn
    ((abs_of_nonneg hx).le.trans hy) (abs_one.le) hy)
  rw [slice _ _ _ _ zero_le_one, slice _ _ _ _ hx, mixed _ _ _ _ hx,
    mixed _ _ _ _ zero_le_one, one_mul, sub_sub_cancel, h] at cmp
  apply le_of_mul_le_mul_right _ he
  rw [div_mul_eq_mul_div, one_mul]
  linarith only [cmp]

private theorem upper_left (hA : 1/2 ≤ A) (hc : 0 < c) (hf : UnderCFL (I A B C W) c) :
    W + A - B - C ≤ 1 / c := by
  by_contra! bad
  let ε := min 1 ((W + A - B - C - 1 / c) / (2 * A))
  have pos : 0 < 2 * A := by linarith
  have he : 0 < ε := lt_min zero_lt_one (div_pos (sub_pos.mpr bad) pos)
  have small := (le_div_iff₀ pos).mp (show ε ≤ _ from min_le_right _ _)
  linarith only [bad, small, center_bound hc hf he (min_le_left _ _)]

private theorem upper (ok : Admissible A B C W) (hc : 0 < c) (hf : UnderCFL (I A B C W) c) :
    J A B C W ≤ 1 / c := by
  unfold J d
  rcases le_total B A with hab | hab
  · rw [abs_of_nonneg (sub_nonneg.mpr hab)]
    linarith only [upper_left ok.1 hc hf]
  · have symm : reflect (I A B C W) = I B A C W := by
      funext p q
      simp only [reflect, I, R, Q, G, H, E, neg_neg]
      ring
    have hr := hf.reflect
    rw [symm] at hr
    rw [abs_of_nonpos (sub_nonpos.mpr hab)]
    linarith only [upper_left ok.2.1 hc hr]

theorem underCFL_iff (ok : Admissible A B C W) (hc : 0 < c) :
    UnderCFL (I A B C W) c ↔ 0 ≤ h A B W ∧ c ≤ 1 / J A B C W := by
  constructor
  · intro hf
    exact ⟨h_nonneg ok.1 hc hf, (le_div_iff₀' (J_pos ok)).mpr ((le_div_iff₀ hc).mp
      (upper ok hc hf))⟩
  · rintro ⟨hh, hle⟩
    exact Four.restrict (at_radius ok hh) hle

theorem radius_isGreatest (ok : Admissible A B C W) (hh : 0 ≤ h A B W) :
    IsGreatest {c : ℝ | UnderCFL (I A B C W) c} (1 / J A B C W) := by
  refine ⟨at_radius ok hh, ?_⟩
  intro c hf
  rcases le_or_gt c 0 with hn | hc
  · exact hn.trans (one_div_pos.mpr (J_pos ok)).le
  exact ((underCFL_iff ok hc).mp hf).2

private theorem unit_iff (F : ℝ → ℝ → ℝ) (A B C W : ℝ) :
    (Joint.Values F 1 (a A) (b B) (z C) ∧ F 1 (-1) = W * 1 ^ 2) ↔ Matches F A B C W := by
  simp only [Joint.Values, Matches, a, b, z, one_pow, mul_one]
  constructor
  · rintro ⟨⟨hA, hB, hC⟩, hW⟩
    exact ⟨by linarith, by linarith, by linarith, hW⟩
  · rintro ⟨hA, hB, hC, hW⟩
    exact ⟨⟨by linarith, by linarith, by linarith⟩, hW⟩

private theorem M_pos (ok : Admissible A B C W) : 0 < M A B C W := by
  have ha : 0 ≤ a A := by unfold a; linarith only [ok.1]
  exact one_div_pos.mp (Four.radius_pos ha)

/-- The optimum allows arbitrary real fluxes matching just the four unit observations. -/
theorem optimum_isGreatest (ok : Admissible A B C W) :
    IsGreatest {c : ℝ | ∃ F, Consistent F ∧ UnderCFL F c ∧ Matches F A B C W}
      (1 / M A B C W) := by
  obtain ⟨hA, hB, hC, hW⟩ := ok
  have hl : Four.L (a A) (b B) ≤ W := by
    unfold Four.L a b
    apply max_le
    · linarith only [le_max_left A B, hW]
    · linarith only [le_max_right A B, hW]
  have opt := Four.radius_isGreatest (z := z C) zero_lt_one
    (by unfold a; linarith) (by unfold b; linarith) (by unfold z; linarith) hl
  simpa only [M, unit_iff] using opt

/-- Expand the two nested maxima in the general optimum by testing an upper bound. -/
private theorem M_le_iff (hh : 0 ≤ h A B W) (x : ℝ) :
    M A B C W ≤ x ↔ 2 * max A B ≤ x ∧ W - C ≤ x ∧ W + d A B - 1/2 ≤ x := by
  have scaled : |a A - b B| = 2 * d A B := by
    rw [show a A - b B = 2 * (A - B) by unfold a b; ring, abs_mul,
      abs_of_pos (by norm_num : (0 : ℝ) < 2), d]
  rw [M, Four.M, Four.D, Four.m, scaled, max_le_iff, ← le_sub_iff_add_le', ← le_sub_iff_add_le',
    max_le_iff, max_le_iff, div_le_iff₀ (by norm_num), div_le_iff₀ (by norm_num), max_le_iff]
  unfold a b z
  unfold h at hh
  constructor
  · rintro ⟨⟨⟨ha, hb⟩, _⟩, hz, hd⟩
    exact ⟨by rw [max_def]; split <;> linarith, by linarith, by linarith⟩
  · rintro ⟨hab, hw, hd⟩
    refine ⟨⟨⟨?_, ?_⟩, ?_⟩, ?_, ?_⟩
    all_goals linarith only [hab, hw, hd, hh, le_max_left A B, le_max_right A B]

theorem reciprocal_loss (hh : 0 ≤ h A B W) :
    J A B C W - M A B C W = min (d A B) (min (h A B W - C) (1/2 - C)) := by
  have bound (g : ℝ) : g ≤ J A B C W - M A B C W ↔
      g ≤ min (d A B) (min (h A B W - C) (1/2 - C)) := by
    rw [le_sub_comm, M_le_iff hh, le_min_iff, le_min_iff, J, axis, h]
    constructor
    all_goals
      rintro ⟨h₁, h₂, h₃⟩
      exact ⟨by linarith, by linarith, by linarith⟩
  exact le_antisymm ((bound _).mp le_rfl) ((bound _).mpr le_rfl)

/-- Exactly when the interpolant works at the greatest radius of any match. -/
theorem optimal_iff (ok : Admissible A B C W) (hh : 0 ≤ h A B W) :
    UnderCFL (I A B C W) (1 / M A B C W) ↔ A = B ∨ (h A B W = 0 ∧ C = 0) := by
  rw [underCFL_iff ok (one_div_pos.mpr (M_pos ok)), and_iff_right hh,
    one_div_le_one_div (M_pos ok) (J_pos ok), ← sub_nonpos, reciprocal_loss hh,
    min_le_iff, min_le_iff, d, abs_nonpos_iff, sub_eq_zero]
  have hC := ok.2.2.1
  constructor
  · rintro (heq | ht | ht)
    · exact Or.inl heq
    · exact Or.inr ⟨by linarith, by linarith⟩
    · linarith
  · rintro (heq | ⟨hz, hc⟩)
    · exact Or.inl heq
    · exact Or.inr (Or.inl (by linarith only [hz, hc]))

theorem three_mul_bound (ok : Admissible A B C W) (hh : 0 ≤ h A B W) :
    2 * J A B C W + 1 ≤ 3 * M A B C W := by
  have bounds := (reciprocal_loss (C := C) hh).le
  rw [le_min_iff, le_min_iff] at bounds
  have hd : d A B ≤ A + B - 1 := by
    apply abs_le.mpr
    constructor <;> linarith only [ok.1, ok.2.1]
  have lower : 1 + 2 * d A B + (h A B W - C) ≤ J A B C W := by
    unfold h J
    linarith only [hd]
  linarith only [lower, bounds.1, bounds.2.1]

theorem relative_bound (ok : Admissible A B C W) (hh : 0 ≤ h A B W) :
    (2/3) * (1 / M A B C W) < 1 / J A B C W := by
  rw [mul_one_div, div_lt_div_iff₀ (M_pos ok) (J_pos ok)]
  linarith only [three_mul_bound ok hh]

theorem family {t : ℝ} (ht : 0 ≤ t) :
    Admissible (t + 1/2) (1/2) (-t) (t + 1) ∧ h (t + 1/2) (1/2) (t + 1) = 0 ∧
    J (t + 1/2) (1/2) (-t) (t + 1) = 1 + 3 * t ∧
    M (t + 1/2) (1/2) (-t) (t + 1) = 1 + 2 * t := by
  have ok : Admissible (t + 1/2) (1/2) (-t) (t + 1) :=
    ⟨by linarith, le_rfl, neg_nonpos.mpr ht, max_le (by linarith) (by linarith)⟩
  have hh : h (t + 1/2) (1/2) (t + 1) = 0 := by unfold h; ring
  have hd : d (t + 1/2) (1/2) = t := by rw [d, add_sub_cancel_right, abs_of_nonneg ht]
  have hj : J (t + 1/2) (1/2) (-t) (t + 1) = 1 + 3 * t := by rw [J, hd]; ring
  refine ⟨ok, hh, hj, ?_⟩
  have gap := reciprocal_loss (C := -t) hh.ge
  rw [hj, hh, hd, zero_sub, neg_neg, min_eq_left (by linarith : t ≤ 1/2 - -t), min_self] at gap
  linarith only [gap]

theorem sharpness (r : ℝ) (hr : 2/3 < r) :
    ∃ A B C W : ℝ, Admissible A B C W ∧ 0 ≤ h A B W ∧
      1 / J A B C W < r * (1 / M A B C W) := by
  let t := 1 / (3 * r - 2)
  have hp : 0 < 3 * r - 2 := by linarith
  have ht : 0 < t := one_div_pos.mpr hp
  have eq : t * (3 * r - 2) = 1 := div_mul_cancel₀ _ hp.ne'
  obtain ⟨ok, hh, hj, hm⟩ := family ht.le
  refine ⟨_, _, _, _, ok, hh.ge, ?_⟩
  rw [mul_one_div, div_lt_div_iff₀ (J_pos ok) (M_pos ok), hj, hm]
  linarith only [eq, hr]

theorem separation :
    IsGreatest {c : ℝ | UnderCFL (I 1 (1/2) (-(1/2)) (3/2)) c} (2/5) ∧
    IsGreatest {c : ℝ | ∃ F, Consistent F ∧ UnderCFL F c ∧ Matches F 1 (1/2) (-(1/2)) (3/2)}
      (1/2) := by
  have ok : Admissible 1 (1/2) (-(1/2)) (3/2) := by norm_num [Admissible, max_def]
  have actual := radius_isGreatest ok (by norm_num [h])
  have opt := optimum_isGreatest ok
  norm_num [J, d] at actual
  norm_num [M, a, b, z, Four.M, Four.D, Four.m, max_def] at opt
  exact ⟨actual, opt⟩

end

end NumSpec.Rigidity.Interpolation
