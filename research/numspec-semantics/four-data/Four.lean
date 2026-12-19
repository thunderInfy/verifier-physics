/-! Sharp CFL numbers for four prescribed Burgers observations. -/

namespace NumSpec.Rigidity.Four

open Sharp Joint

noncomputable section

def D (a b z : ℝ) := max (max a b) ((a + b + z) / 2)
def m (a b z : ℝ) := max z (|a - b| - 1)
def L (a b : ℝ) := max ((1 + a) / 2) ((1 + b) / 2)
def M (a b z k : ℝ) := max (1 + D a b z) (k + m a b z / 2)

variable {F : ℝ → ℝ → ℝ} {a b z k c t : ℝ}

/-- Use both center moves even when neither axis determines the radius. -/
private theorem upper (hc : 0 < c) (ht : 0 < t) (hf : Consistent F) (h : UnderCFL F c)
    (hv : Values F t a b z) (hk : F t (-t) = k * t ^ 2) :
    k + m a b z / 2 ≤ 1 / c := by
  have bp : |t| ≤ t := (abs_of_pos ht).le
  have bn : |-t| ≤ t := by rwa [abs_neg]
  have bz : |(0 : ℝ)| ≤ t := by simpa using ht.le
  have pos := (le_div_iff₀' hc).mpr (h.center hc ht bp bn bz bp ht.le)
  have neg := (le_div_iff₀' hc).mpr (h.center hc ht bp bn bn bz (neg_nonpos.mpr ht.le))
  have w := Fourth.upper_bound hc ht.le h hv
  have scale : t ^ 2 / c = 1 / c * t ^ 2 := by rw [div_mul_eq_mul_div, one_mul]
  rw [hf t, sub_zero, ← sq, scale] at pos
  rw [hf (-t), neg_sq, zero_sub, neg_neg, ← sq, scale] at neg
  rw [scale] at w
  have bound : m a b z ≤ 2 * (1 / c - k) := by
    refine max_le ?_ (sub_le_iff_le_add.mpr (abs_le.mpr ⟨?_, ?_⟩))
    all_goals
      apply le_of_mul_le_mul_right _ (pow_pos ht 2)
      linarith only [pos, neg, w, hv.1, hv.2.1, hk]
  linarith only [bound]

/-- Express the previous optimal endpoint in terms of the new upper bound. -/
private theorem endpoint (a b z : ℝ) :
    1 + D a b z - m a b z / 2 =
      (1 + a) / 2 + (1 + b) / 2 + min 1 (Fourth.slack a b z) / 2 := by
  have axis : 2 * max a b = a + b + |a - b| := by
    rcases le_total b a with h | h
    · rw [max_eq_left h, abs_of_nonneg (sub_nonneg.mpr h)]
      ring
    · rw [max_eq_right h, abs_of_nonpos (sub_nonpos.mpr h)]
      ring
  change _ = _ + min 1 (2 * D a b z - (a + b + z)) / 2
  unfold m
  rcases le_total (|a - b| - 1) z with h | h
  · have hd : D a b z ≤ (a + b + z + 1) / 2 :=
      max_le (by linarith only [axis, h]) (by linarith)
    rw [max_eq_left h, min_eq_right (by linarith only [hd])]
    ring
  · have hd : D a b z = max a b := max_eq_left (by linarith only [axis, h])
    rw [max_eq_right h, hd, min_eq_left (by linarith only [axis, h])]
    linarith only [axis]

private def addProduct (F : ℝ → ℝ → ℝ) (e p q : ℝ) := F p q + e * (P p * P (-q))

variable {e p q : ℝ}

private theorem unchanged (h : p ≤ 0 ∨ 0 ≤ q) : addProduct F e p q = F p q := by
  unfold addProduct
  rcases h with hp | hq
  · rw [show P p = 0 from max_eq_right hp, zero_mul, mul_zero, add_zero]
  · rw [show P (-q) = 0 from max_eq_right (neg_nonpos.mpr hq), mul_zero, mul_zero, add_zero]

private theorem product_center {s l r x y : ℝ} (hl : |l| ≤ s) (hr : |r| ≤ s) (hxy : x ≤ y) :
    P y * P (-r) - P x * P (-r) + P l * P (-x) - P l * P (-y) ≤ s * (y - x) := by
  have out := mul_le_mul_of_nonneg_left (P_le (show |-r| ≤ s by rwa [abs_neg]))
    (sub_nonneg.mpr (P_mono hxy))
  have inc := mul_le_mul_of_nonneg_right (P_le hl) (sub_nonneg.mpr (P_mono (neg_le_neg hxy)))
  rw [← split_increment x y]
  linarith only [out, inc]

/-- The product increases the reciprocal CFL bound by its coefficient. -/
private theorem addProduct_underCFL {d : ℝ} (hc : 0 < c) (hd : 0 < d) (he : 0 ≤ e)
    (inv : 1 / d = 1 / c + e) (h : UnderCFL F c) : UnderCFL (addProduct F e) d := by
  let f := addProduct F e
  have mono {p q p' q' : ℝ} (hp : p ≤ p') (hq : q' ≤ q) : f p q ≤ f p' q' :=
    add_le_add ((h.right_anti hc p hq).trans (h.left_mono hc q' hp))
      (mul_le_mul_of_nonneg_left (mul_le_mul (P_mono hp) (P_mono (neg_le_neg hq))
        (P_nonneg _) (P_nonneg _)) he)
  rintro lam hlam ⟨l, x, r⟩ ⟨l', y, r'⟩ ⟨hl, hx, hr⟩ ⟨_, hy, _⟩ ⟨hll, hxy, hrr⟩
  let s := d / lam
  have box {w : ℝ} (hw : lam * |w| ≤ d) : |w| ≤ s := (le_div_iff₀' hlam).mpr hw
  have loss : f y r - f x r + f l x - f l y ≤ 1 / d * (s * (y - x)) := by
    have base := (le_div_iff₀' hc).mpr
      (h.center hc (div_pos hd hlam) (box hl) (box hr) (box hx) (box hy) hxy)
    have extra := mul_le_mul_of_nonneg_left (product_center (box hl) (box hr) hxy) he
    rw [inv, add_mul, div_mul_eq_mul_div, one_mul]
    unfold f addProduct
    linarith only [base, extra]
  have total : f y r' - f l' y - (f x r - f l x) ≤ 1 / d * (s * (y - x)) := by
    linarith only [loss, mono hll (le_refl y), mono (le_refl y) hrr]
  have step := mul_le_mul_of_nonneg_left total hlam.le
  rw [mul_left_comm lam (1 / d), ← mul_assoc lam s, show lam * s = d from
    mul_div_cancel₀ d hlam.ne', ← mul_assoc, div_mul_cancel₀ _ hd.ne', one_mul] at step
  change x - lam * (f x r - f l x) ≤ y - lam * (f y r' - f l' y)
  linarith only [step]

theorem radius_pos (ha : 0 ≤ a) : 0 < 1 / M a b z k := by
  have hd : 0 ≤ D a b z := ha.trans ((le_max_left _ _).trans (le_max_left _ _))
  exact one_div_pos.mpr ((add_pos_of_pos_of_nonneg zero_lt_one hd).trans_le (le_max_left _ _))

private theorem le_radius (ha : 0 ≤ a) (hc : 0 < c) (hm : M a b z k ≤ 1 / c) :
    c ≤ 1 / M a b z k := by
  have hp : 0 < M a b z k := one_div_pos.mp (radius_pos ha)
  exact (le_div_iff₀' hp).mpr ((le_div_iff₀ hc).mp hm)

/-- One flux attains the radius and all four observations at every positive scale. -/
theorem simultaneous (ha : 0 ≤ a) (hb : 0 ≤ b) (hz : 0 ≤ z) (hl : L a b ≤ k) :
    ∃ F, Consistent F ∧ UnderCFL F (1 / M a b z k) ∧
      ∀ t : ℝ, 0 < t → Values F t a b z ∧ F t (-t) = k * t ^ 2 := by
  let u := 1 + D a b z - m a b z / 2
  have hu : L a b ≤ u := by
    have hs : 0 ≤ Fourth.slack a b z := by
      unfold Fourth.slack
      linarith only [le_max_right (max a b) ((a + b + z) / 2)]
    have hm := le_min zero_le_one hs
    rw [show u = _ from endpoint a b z]
    exact max_le (by linarith only [hb, hm]) (by linarith only [ha, hm])
  obtain ⟨F, hF⟩ := Fourth.simultaneous_coefficient ha hb hz (le_min hl hu)
    ((min_le_right k u).trans_eq (endpoint a b z))
  let e := k - min k u
  have he : 0 ≤ e := sub_nonneg.mpr (min_le_left _ _)
  have inv : 1 / (1 / M a b z k) = 1 / Fourth.radius a b z + e := by
    rw [one_div_one_div, Fourth.radius, one_div_one_div]
    change max (1 + D a b z) (k + m a b z / 2) = 1 + D a b z + (k - min k u)
    rcases le_total k u with h | h
    · rw [min_eq_left h, max_eq_left (le_sub_iff_add_le.mp h), sub_self, add_zero]
    · rw [min_eq_right h, max_eq_right (sub_le_iff_le_add.mp h)]
      unfold u
      ring
  obtain ⟨hf, hcfl, _⟩ := (hF 1 zero_lt_one).1
  refine ⟨addProduct F e, ?_, addProduct_underCFL (Fourth.radius_pos ha) (radius_pos ha)
    he inv hcfl, ?_⟩
  · intro x
    rw [unchanged (le_total x 0), hf x]
  · intro t ht
    obtain ⟨⟨_, _, hv, _⟩, hk⟩ := hF t ht
    constructor
    · unfold Values
      rw [unchanged (.inr le_rfl), unchanged (.inl le_rfl), unchanged (.inr ht.le)]
      exact hv
    · rw [addProduct, hk, neg_neg, show P t = t from max_eq_left ht.le]
      unfold e
      ring

private theorem restrict {d : ℝ} (h : UnderCFL F d) (hcd : c ≤ d) : UnderCFL F c := by
  intro lam hlam u v hu hv
  have box {w : Triple ℝ} (hw : inBox lam c w) : inBox lam d w :=
    ⟨hw.1.trans hcd, hw.2.1.trans hcd, hw.2.2.trans hcd⟩
  exact h lam hlam u v (box hu) (box hv)

/-- Exact feasibility at a prescribed positive CFL number and scale. -/
theorem exists_iff (hc : 0 < c) (ht : 0 < t) :
    (∃ F, Consistent F ∧ UnderCFL F c ∧ Values F t a b z ∧ F t (-t) = k * t ^ 2) ↔
      0 ≤ a ∧ 0 ≤ b ∧ 0 ≤ z ∧ L a b ≤ k ∧ M a b z k ≤ 1 / c := by
  constructor
  · rintro ⟨F, hf, h, hv, hk⟩
    obtain ⟨ha, hb, hz, hac, hbc, hsum⟩ := Joint.necessary hc ht hf h hv
    have hd : D a b z ≤ 1 / c - 1 := max_le (max_le hac hbc) (by linarith only [hsum])
    refine ⟨ha, hb, hz, ?_, max_le (by linarith only [hd]) (upper hc ht hf h hv hk)⟩
    obtain ⟨left, right⟩ := max_le_iff.mp (Fourth.lower_bound hc ht.le h hv)
    apply max_le
    all_goals
      apply le_of_mul_le_mul_right _ (pow_pos ht 2)
      linarith only [left, right, hk]
  · rintro ⟨ha, hb, hz, hl, hm⟩
    obtain ⟨F, hf, h, hv⟩ := simultaneous ha hb hz hl
    exact ⟨F, hf, restrict h (le_radius ha hc hm), hv t ht⟩

/-- The fourth coefficient ranges over a closed interval whenever the first three fit. -/
theorem interval_iff (hc : 0 < c) (ht : 0 < t) (h : Feasible (1 / c - 1) a b z) :
    (∃ F, Consistent F ∧ UnderCFL F c ∧ Values F t a b z ∧ F t (-t) = k * t ^ 2) ↔
      L a b ≤ k ∧ k ≤ 1 / c - m a b z / 2 := by
  obtain ⟨ha, hb, hz, hac, hbc, hsum⟩ := h
  have hd : D a b z ≤ 1 / c - 1 := max_le (max_le hac hbc) (by linarith only [hsum])
  have bound : 1 + D a b z ≤ 1 / c := by linarith only [hd]
  rw [exists_iff hc ht, M, max_le_iff, le_sub_iff_add_le]
  simp only [ha, hb, hz, bound, true_and]

theorem positive_iff (ht : 0 < t) :
    (∃ c : ℝ, 0 < c ∧ ∃ F, Consistent F ∧ UnderCFL F c ∧ Values F t a b z ∧
      F t (-t) = k * t ^ 2) ↔ 0 ≤ a ∧ 0 ≤ b ∧ 0 ≤ z ∧ L a b ≤ k := by
  constructor
  · rintro ⟨c, hc, h⟩
    obtain ⟨ha, hb, hz, hl, _⟩ := (exists_iff hc ht).mp h
    exact ⟨ha, hb, hz, hl⟩
  · rintro ⟨ha, hb, hz, hl⟩
    obtain ⟨F, hf, h, hv⟩ := simultaneous ha hb hz hl
    exact ⟨_, radius_pos ha, F, hf, h, hv t ht⟩

/-- Competitors need only match at the specified scale. -/
theorem radius_isGreatest (ht : 0 < t) (ha : 0 ≤ a) (hb : 0 ≤ b) (hz : 0 ≤ z)
    (hl : L a b ≤ k) :
    IsGreatest {c : ℝ | ∃ F, Consistent F ∧ UnderCFL F c ∧ Values F t a b z ∧
      F t (-t) = k * t ^ 2} (1 / M a b z k) := by
  obtain ⟨F, hf, h, hv⟩ := simultaneous ha hb hz hl
  refine ⟨⟨F, hf, h, hv t ht⟩, ?_⟩
  intro c hmatch
  rcases le_or_gt c 0 with hc | hc
  · exact hc.trans (radius_pos ha).le
  obtain ⟨_, _, _, _, hm⟩ := (exists_iff hc ht).mp hmatch
  exact le_radius ha hc hm

theorem two_radius :
    IsGreatest {c : ℝ | ∃ F, Consistent F ∧ UnderCFL F c ∧ Values F 1 (1/2) (1/2) 1 ∧
      F 1 (-1) = 2} (2/5) := by
  have result := radius_isGreatest (a := 1/2) (b := 1/2) (k := 2) zero_lt_one
    (by norm_num) (by norm_num) zero_le_one (by norm_num [L])
  norm_num [M, D, m, max_def] at result
  exact result

theorem three_halves_radius :
    IsGreatest {c : ℝ | ∃ F, Consistent F ∧ UnderCFL F c ∧ Values F 1 (1/2) (1/2) 1 ∧
      F 1 (-1) = 3/2} (1/2) := by
  have result := radius_isGreatest (a := 1/2) (b := 1/2) (k := 3/2) zero_lt_one
    (by norm_num) (by norm_num) zero_le_one (by norm_num [L])
  norm_num [M, D, m, max_def] at result
  exact result

theorem half_impossible :
    ¬ ∃ c : ℝ, 0 < c ∧ ∃ F, Consistent F ∧ UnderCFL F c ∧ Values F 1 (1/2) (1/2) 1 ∧
      F 1 (-1) = 1/2 := by
  have result := positive_iff (a := 1/2) (b := 1/2) (z := 1) (k := 1/2) zero_lt_one
  norm_num [L] at result ⊢
  exact result

end

end NumSpec.Rigidity.Four
