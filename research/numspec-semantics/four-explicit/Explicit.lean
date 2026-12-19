/-! An explicit optimal Burgers flux for four normalized observations. -/

namespace NumSpec.Rigidity.Explicit

open Sharp Four

noncomputable section

def cap (a b z : ℝ) := 1 + D a b z - m a b z / 2

def lowered (a b z γ p q : ℝ) :=
  Joint.flux (D a b z) a b z p q - γ * min (P p) (P (-q)) ^ 2

def K (p q : ℝ) := (P (-q) ^ 2 - P (P (-q) - P p) ^ 2) / 2

def raised (d a b z δ p q : ℝ) := Joint.flux d a b z p q + δ * K p q

/-- Match j at the best radius for the first three observations. -/
def core (a b z j : ℝ) :=
  let total := (1 + a) / 2 + (1 + b) / 2
  if j ≤ total then lowered a b z (total - j)
  else if b ≤ a then raised (D a b z) a b z (2 * (j - total))
  else reflect (raised (D a b z) b a z (2 * (j - total)))

/-- All branch decisions depend only on the four parameters. -/
def flux (a b z k p q : ℝ) :=
  let j := min k (cap a b z)
  core a b z j p q + (k - j) * (P p * P (-q))

variable {a b z j k γ p q p' q' t : ℝ}

private theorem unchanged (h : p ≤ 0 ∨ 0 ≤ q) :
    lowered a b z γ p q = Joint.flux (D a b z) a b z p q := by
  unfold lowered
  rcases h with hp | hq
  · rw [show P p = 0 from max_eq_right hp, min_eq_left (P_nonneg _)]
    ring
  · rw [show P (-q) = 0 from max_eq_right (neg_nonpos.mpr hq), min_eq_right (P_nonneg _)]
    ring

private theorem shock (hp : 0 ≤ p) (hq : q ≤ 0) :
    lowered a b z γ p q =
      ((1 + a) / 2 - γ) * P p ^ 2 + ((1 + b) / 2 - γ) * P (-q) ^ 2 +
        γ * max (P p) (P (-q)) ^ 2 := by
  rw [lowered, Fourth.shock hp hq]
  unfold Fourth.U
  rcases le_total (P p) (P (-q)) with h | h
  · rw [min_eq_left h, max_eq_right h]
    ring
  · rw [min_eq_right h, max_eq_left h]
    ring

private theorem outer (base : UnderCFL (Joint.flux (D a b z) a b z) (Fourth.radius a b z))
    (ha : 0 ≤ a) (hg : 0 ≤ γ) (hga : γ ≤ (1 + a) / 2) (hgb : γ ≤ (1 + b) / 2)
    (hp : p ≤ p') (hq : q' ≤ q) :
    lowered a b z γ p q ≤ lowered a b z γ p' q' := by
  have hc : 0 < Fourth.radius a b z := Fourth.radius_pos ha
  have mono {x y u v : ℝ} (hx : x ≤ y) (hu : v ≤ u) :
      Joint.flux (D a b z) a b z x u ≤ Joint.flux (D a b z) a b z y v :=
    (base.right_anti hc x hu).trans (base.left_mono hc v hx)
  by_cases outside : p' ≤ 0 ∨ 0 ≤ q'
  · have first : p ≤ 0 ∨ 0 ≤ q := outside.imp (hp.trans ·) (·.trans hq)
    rw [unchanged first, unchanged outside]
    exact mono hp hq
  obtain ⟨hp', hq'⟩ := not_or.mp outside
  have pos := le_of_not_ge hp'
  have neg := le_of_not_ge hq'
  have inside {x y : ℝ} (hx : 0 ≤ x) (hy : y ≤ 0) (hx' : x ≤ p') (hy' : q' ≤ y) :
      lowered a b z γ x y ≤ lowered a b z γ p' q' := by
    rw [shock hx hy, shock pos neg]
    exact add_le_add (add_le_add
      (mul_le_mul_of_nonneg_left (P_sq_mono hx') (sub_nonneg.mpr hga))
      (mul_le_mul_of_nonneg_left (P_sq_mono (neg_le_neg hy')) (sub_nonneg.mpr hgb)))
      (mul_le_mul_of_nonneg_left (pow_le_pow_left₀ ((P_nonneg x).trans (le_max_left _ _))
        (max_le_max (P_mono hx') (P_mono (neg_le_neg hy'))) 2) hg)
  -- Enter the shock quadrant through an axis where the correction vanishes.
  rcases le_total p 0 with h | h
  · apply le_trans _ (inside le_rfl neg pos le_rfl)
    rw [unchanged (.inl h), unchanged (.inl le_rfl)]
    exact mono h hq
  rcases le_total 0 q with g | g
  · apply le_trans _ (inside pos le_rfl le_rfl neg)
    rw [unchanged (.inr g), unchanged (.inr le_rfl)]
    exact mono hp g
  exact inside h g hp hq

private theorem lowered_underCFL (ha : 0 ≤ a) (hb : 0 ≤ b) (hz : 0 ≤ z)
    (hg : 0 ≤ γ) (hga : γ ≤ (1 + a) / 2) (hgb : γ ≤ (1 + b) / 2) :
    UnderCFL (lowered a b z γ) (Fourth.radius a b z) := by
  have hc : 0 < Fourth.radius a b z := Fourth.radius_pos ha
  have hd : 1 / Fourth.radius a b z - 1 = D a b z := by
    rw [Fourth.radius, one_div_one_div, add_comm, add_sub_cancel_right]
    rfl
  have feasible : Joint.Feasible (1 / Fourth.radius a b z - 1) a b z := by
    rw [hd]
    exact ⟨ha, hb, hz, (le_max_left _ _).trans (le_max_left _ _),
      (le_max_right _ _).trans (le_max_left _ _),
      by unfold D; linarith only [le_max_right (max a b) ((a + b + z) / 2)]⟩
  have base := Joint.flux_underCFL hc feasible
  rw [hd] at base
  have inc {x y u v : ℝ} (hx : x ≤ y) (hu : v ≤ u) :
      min (P x) (P (-u)) ^ 2 ≤ min (P y) (P (-v)) ^ 2 :=
    pow_le_pow_left₀ (le_min (P_nonneg _) (P_nonneg _))
      (min_le_min (P_mono hx) (P_mono (neg_le_neg hu))) 2
  rintro lam hlam ⟨l, x, r⟩ ⟨l', y, r'⟩ ⟨hl, hx, hr⟩ ⟨_, hy, _⟩ ⟨hll, hxy, hrr⟩
  let f := lowered a b z γ
  have step : update f lam (l, x, r) ≤ update f lam (l, y, r) := by
    have center := base lam hlam (l, x, r) (l, y, r)
      ⟨hl, hx, hr⟩ ⟨hl, hy, hr⟩ ⟨le_rfl, hxy, le_rfl⟩
    have cmp := sub_le_sub (inc hxy (le_refl r)) (inc (le_refl l) hxy)
    simp only [update, f, lowered] at center ⊢
    linarith only [center, mul_le_mul_of_nonneg_left cmp (mul_nonneg hlam.le hg)]
  apply step.trans
  exact sub_le_sub_left (mul_le_mul_of_nonneg_left (sub_le_sub
    (outer base ha hg hga hgb (le_refl y) hrr)
    (outer base ha hg hga hgb hll (le_refl y))) hlam.le) y

private theorem core_match (ha : 0 ≤ a) (hb : 0 ≤ b) (hz : 0 ≤ z)
    (hl : L a b ≤ j) (hu : j ≤ cap a b z) (ht : 0 < t) :
    let f := core a b z j
    Consistent f ∧ UnderCFL f (Fourth.radius a b z) ∧ Joint.Values f t a b z ∧
      f t (-t) = j * t ^ 2 := by
  let total := (1 + a) / 2 + (1 + b) / 2
  dsimp only [core]
  rcases le_or_gt j total with h | h
  · rw [if_pos h]
    obtain ⟨left, right⟩ := max_le_iff.mp hl
    refine ⟨?_, lowered_underCFL ha hb hz (sub_nonneg.mpr h)
      (by linarith only [right]) (by linarith only [left]), ?_, ?_⟩
    · intro x
      rw [unchanged (le_total x 0), Joint.flux_consistent _ _ _ _ x]
    · unfold Joint.Values
      rw [unchanged (.inr le_rfl), unchanged (.inl le_rfl), unchanged (.inr ht.le)]
      exact Joint.flux_values _ _ _ _ ht.le
    · rw [lowered, Fourth.shock ht.le (neg_nonpos.mpr ht.le), neg_neg, min_self]
      simp only [Fourth.U, P, max_eq_left ht.le]
      ring
  rw [if_neg (not_le.mpr h)]
  let δ := 2 * (j - total)
  have hd : 0 < δ := mul_pos (by norm_num) (sub_pos.mpr h)
  have bound : δ ≤ min 1 (Fourth.slack a b z) := by
    rw [cap, Four.endpoint] at hu
    unfold δ total
    linarith only [hu]
  obtain ⟨h1, hs⟩ := le_min_iff.mp bound
  change δ ≤ 2 * D a b z - (a + b + z) at hs
  have axis : D a b z = max a b := by
    rcases le_total ((a + b + z) / 2) (max a b) with hm | hm
    · exact max_eq_left hm
    · rw [D, max_eq_right hm] at hs
      linarith only [hs, hd]
  change Consistent _ ∧ UnderCFL _ (1 / (1 + D a b z)) ∧ _
  rw [axis] at hs ⊢
  by_cases hab : b ≤ a
  · rw [if_pos hab, max_eq_left hab]
    rw [max_eq_left hab] at hs
    obtain ⟨hf, hc, hv, eq⟩ := Fourth.raised_match ha hb hz hd.le h1
      (by linarith only [hs]) ht
    refine ⟨hf, hc, hv, eq.trans ?_⟩
    unfold δ total
    ring
  · have hba := le_of_not_ge hab
    rw [if_neg hab, max_eq_right hba]
    rw [max_eq_right hba] at hs
    obtain ⟨hf, hc, hv, eq⟩ := Fourth.raised_match hb ha hz hd.le h1
      (by linarith only [hs]) ht
    refine ⟨hf.reflect, hc.reflect, ?_, ?_⟩
    · simp only [Joint.Values, reflect, neg_zero, neg_neg]
      exact ⟨hv.2.1, hv.1, hv.2.2⟩
    · rw [reflect, neg_neg]
      apply eq.trans
      unfold δ total
      ring

/-- The same explicit flux attains the sharp radius at every positive scale. -/
theorem flux_spec (ha : 0 ≤ a) (hb : 0 ≤ b) (hz : 0 ≤ z) (hl : L a b ≤ k) :
    Consistent (flux a b z k) ∧ UnderCFL (flux a b z k) (1 / M a b z k) ∧
      ∀ t : ℝ, 0 < t → Joint.Values (flux a b z k) t a b z ∧
        flux a b z k t (-t) = k * t ^ 2 := by
  let j := min k (cap a b z)
  have hj : L a b ≤ j := by
    have hs : 0 ≤ Fourth.slack a b z := by
      unfold Fourth.slack
      linarith only [le_max_right (max a b) ((a + b + z) / 2)]
    have hm := le_min zero_le_one hs
    refine le_min hl ?_
    rw [cap, Four.endpoint]
    exact max_le (by linarith only [hb, hm]) (by linarith only [ha, hm])
  have match_j {s : ℝ} (hs : 0 < s) := core_match ha hb hz hj (min_le_right _ _) hs
  have he : 0 ≤ k - j := sub_nonneg.mpr (min_le_left _ _)
  have inv : 1 / (1 / M a b z k) = 1 / Fourth.radius a b z + (k - j) := by
    rw [one_div_one_div, Fourth.radius, one_div_one_div]
    change max (1 + D a b z) (k + m a b z / 2) = 1 + D a b z + (k - min k (cap a b z))
    rcases le_total k (cap a b z) with h | h
    · rw [min_eq_left h, max_eq_left (le_sub_iff_add_le.mp h), sub_self, add_zero]
    · rw [min_eq_right h, max_eq_right (sub_le_iff_le_add.mp h)]
      unfold cap
      ring
  obtain ⟨hf, hc, _⟩ := match_j zero_lt_one
  let f := Four.addProduct (core a b z j) (k - j)
  change Consistent f ∧ UnderCFL f _ ∧ ∀ t : ℝ, 0 < t → Joint.Values f t a b z ∧ f t (-t) = _
  refine ⟨?_, Four.addProduct_underCFL (Fourth.radius_pos ha) (Four.radius_pos ha) he inv hc, ?_⟩
  · intro x
    unfold f
    rw [Four.unchanged (le_total x 0), hf x]
  · intro t ht
    obtain ⟨_, _, hv, hk⟩ := match_j ht
    constructor
    · unfold Joint.Values f
      rw [Four.unchanged (.inr le_rfl), Four.unchanged (.inl le_rfl), Four.unchanged (.inr ht.le)]
      exact hv
    · unfold f
      rw [Four.addProduct, hk, neg_neg, show P t = t from max_eq_left ht.le]
      ring

/-- Full weighted correction and the sector correction differ off the four rays. -/
theorem asymmetric :
    flux 2 0 1 (3/2) (1/2) (-1) = 3/4 ∧
    Fourth.optimalFlux 2 0 1 1 (1/2) (-1) = 1/2 := by
  have hp : (0 : ℝ) ≤ 1/2 := by norm_num
  have hq : (-1 : ℝ) ≤ 0 := by norm_num
  norm_num [flux, core, cap, D, m, lowered, Fourth.optimalFlux, Fourth.T, Fourth.radius,
    Fourth.shock hp hq, Fourth.correction, Fourth.U, P, max_def, min_def]

end

end NumSpec.Rigidity.Explicit
