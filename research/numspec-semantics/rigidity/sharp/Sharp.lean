/-! Exact extremizers for the quantitative bounds in Rigidity.lean. -/

namespace NumSpec.Rigidity.Sharp

noncomputable section

def P (z : ℝ) := max z 0

def E (p q : ℝ) := (P p ^ 2 + P (-q) ^ 2) / 2

def A (d p q : ℝ) := E p q + d * (P (p - P q) ^ 2 / 2)

def B (d p q : ℝ) := E p q - d * (P (-p) * P q)

variable {c s x y : ℝ}

private theorem P_nonneg (x : ℝ) : 0 ≤ P x := le_max_right _ _

private theorem P_mono : Monotone P := fun _ _ h => max_le_max h le_rfl

private theorem P_le (hx : |x| ≤ s) : P x ≤ s :=
  max_le ((le_abs_self x).trans hx) ((abs_nonneg x).trans hx)

private theorem P_split (x : ℝ) : P x - P (-x) = x := by
  rcases le_total 0 x with h | h
  · simp [P, max_eq_left h, max_eq_right (neg_nonpos.mpr h)]
  · simp [P, max_eq_right h, max_eq_left (neg_nonneg.mpr h)]

private theorem split_increment (x y : ℝ) :
    (P y - P x) + (P (-x) - P (-y)) = y - x := by
  linarith only [P_split x, P_split y]

private theorem P_increment (hxy : x ≤ y) : P y - P x ≤ y - x := by
  linarith only [split_increment x y, P_mono (neg_le_neg hxy)]

private theorem P_sq_mono (hxy : x ≤ y) : P x ^ 2 ≤ P y ^ 2 :=
  pow_le_pow_left₀ (P_nonneg x) (P_mono hxy) 2

private theorem sq_increment (hxy : x ≤ y) (hy : y ≤ s) :
    y ^ 2 - x ^ 2 ≤ 2 * s * (y - x) := by
  rw [sq_sub_sq]
  exact mul_le_mul_of_nonneg_right (by linarith) (sub_nonneg.mpr hxy)

private theorem E_center (a r : ℝ) (hx : |x| ≤ s) (hy : |y| ≤ s) (hxy : x ≤ y) :
    E y r - E x r + E a x - E a y ≤ s * (y - x) := by
  have pos := sq_increment (P_mono hxy) (P_le hy)
  have neg := sq_increment (P_mono (neg_le_neg hxy)) (P_le (by rwa [abs_neg] : |-x| ≤ s))
  unfold E
  linarith only [pos, neg, congrArg (s * ·) (split_increment x y)]

private theorem slack_nonneg (hc : 0 < c) (hc1 : c ≤ 1) : 0 ≤ 1 / c - 1 :=
  sub_nonneg.mpr ((one_le_div hc).mpr hc1)

/-- Both E and the unscaled correction have center loss at most s times the
increment. Compare outer states separately, then use (1 + d) λ s = 1. -/
private theorem perturb (hc : 0 < c) (hc1 : c ≤ 1) (G : ℝ → ℝ → ℝ)
    (outer : ∀ {p q p' q'}, p ≤ p' → q' ≤ q → G p q ≤ G p' q')
    (center : ∀ {s a r x y : ℝ}, |a| ≤ s → |r| ≤ s → |x| ≤ s → |y| ≤ s → x ≤ y →
      G y r - G x r + G a x - G a y ≤ s * (y - x)) :
    UnderCFL (fun p q => E p q + (1 / c - 1) * G p q) c := by
  let F := fun p q => E p q + (1 / c - 1) * G p q
  have hd := slack_nonneg hc hc1
  have mono {p q p' q' : ℝ} (hp : p ≤ p') (hq : q' ≤ q) : F p q ≤ F p' q' := by
    have base : E p q ≤ E p' q' := by
      unfold E
      linarith only [P_sq_mono hp, P_sq_mono (neg_le_neg hq)]
    exact add_le_add base (mul_le_mul_of_nonneg_left (outer hp hq) hd)
  rintro lam hl ⟨a, x, r⟩ ⟨b, y, u⟩ ⟨ha, hx, hr⟩ ⟨_, hy, _⟩ ⟨hab, hxy, hru⟩
  let s := c / lam
  have box {z : ℝ} (hz : lam * |z| ≤ c) : |z| ≤ s := (le_div_iff₀' hl).mpr hz
  have loss : F y r - F x r + F a x - F a y ≤ 1 / c * (s * (y - x)) := by
    have extra := center (box ha) (box hr) (box hx) (box hy) hxy
    unfold F
    linarith only [E_center a r (box hx) (box hy) hxy, mul_le_mul_of_nonneg_left extra hd]
  have total : F y u - F b y - (F x r - F a x) ≤ 1 / c * (s * (y - x)) := by
    linarith only [loss, mono (le_refl y) hru, mono hab (le_refl y)]
  have step := mul_le_mul_of_nonneg_left total hl.le
  rw [mul_left_comm lam (1 / c), ← mul_assoc lam s, show lam * s = c from
    mul_div_cancel₀ c hl.ne', ← mul_assoc, div_mul_cancel₀ _ hc.ne', one_mul] at step
  change x - lam * (F x r - F a x) ≤ y - lam * (F y u - F b y)
  linarith only [step]

/-- Clipping a nonnegative pair after a common shift can only reduce
the difference of their squares. -/
private theorem shifted_sq {a b w : ℝ} (ha : 0 ≤ a) (hab : a ≤ b) (hw : 0 ≤ w) :
    P (b - w) ^ 2 - P (a - w) ^ 2 ≤ b ^ 2 - a ^ 2 := by
  have clip {z : ℝ} (hz : 0 ≤ z) : P (z - w) ≤ z := max_le (sub_le_self z hw) hz
  have diff : P (b - w) - P (a - w) ≤ b - a := by
    linarith only [P_increment (sub_le_sub hab (le_refl w))]
  rw [sq_sub_sq, sq_sub_sq]
  exact mul_le_mul (add_le_add (clip (ha.trans hab)) (clip ha)) diff
    (sub_nonneg.mpr (P_mono (sub_le_sub hab (le_refl w)))) (add_nonneg (ha.trans hab) ha)

private theorem clip_first (x : ℝ) {w : ℝ} (hw : 0 ≤ w) : P (P x - w) = P (x - w) := by
  rcases le_total 0 x with h | h
  · rw [show P x = x from max_eq_left h]
  · rw [show P x = 0 from max_eq_right h]
    exact (max_eq_right (sub_nonpos.mpr hw)).trans (max_eq_right (sub_nonpos.mpr (h.trans hw))).symm

theorem A_underCFL (hc : 0 < c) (hc1 : c ≤ 1) : UnderCFL (A (1 / c - 1)) c := by
  apply perturb hc hc1 (fun p q => P (p - P q) ^ 2 / 2)
  · intro p q p' q' hp hq
    linarith only [P_sq_mono (sub_le_sub hp (P_mono hq))]
  intro s a r x y ha _ hx hy hxy
  have out := shifted_sq (P_nonneg x) (P_mono hxy) (P_nonneg r)
  rw [clip_first y (P_nonneg r), clip_first x (P_nonneg r)] at out
  have inc := shifted_sq (sub_nonneg.mpr (P_le hy)) (sub_le_sub_left (P_mono hxy) s)
    (sub_nonneg.mpr ((le_abs_self a).trans ha))
  rw [show s - P x - (s - a) = a - P x by ring,
      show s - P y - (s - a) = a - P y by ring] at inc
  have hs := (abs_nonneg x).trans hx
  linarith only [out, inc, mul_le_mul_of_nonneg_left (P_increment hxy) hs]

theorem B_underCFL (hc : 0 < c) (hc1 : c ≤ 1) : UnderCFL (B (1 / c - 1)) c := by
  suffices h : UnderCFL (fun p q => E p q + (1 / c - 1) * -(P (-p) * P q)) c by
    simpa only [B, mul_neg, sub_eq_add_neg] using h
  apply perturb hc hc1 (fun p q => -(P (-p) * P q))
  · intro p q p' q' hp hq
    exact neg_le_neg (mul_le_mul (P_mono (neg_le_neg hp)) (P_mono hq) (P_nonneg _) (P_nonneg _))
  intro s a r x y ha hr _ _ hxy
  have out := mul_le_mul_of_nonneg_right (P_le hr) (sub_nonneg.mpr (P_mono (neg_le_neg hxy)))
  have inc := mul_le_mul_of_nonneg_right (P_le (by rwa [abs_neg] : |-a| ≤ s))
    (sub_nonneg.mpr (P_mono hxy))
  linarith only [out, inc, congrArg (s * ·) (split_increment x y)]

theorem reflect_A_underCFL (hc : 0 < c) (hc1 : c ≤ 1) :
    UnderCFL (reflect (A (1 / c - 1))) c :=
  (A_underCFL hc hc1).reflect

private theorem E_consistent : Consistent E := by
  intro z
  rcases le_total 0 z with h | h
  · simp [E, P, max_eq_left h, max_eq_right (neg_nonpos.mpr h)]
  · simp [E, P, max_eq_right h, max_eq_left (neg_nonneg.mpr h)]

theorem A_consistent (d : ℝ) : Consistent (A d) := by
  intro z
  have diag : P (z - P z) = 0 := max_eq_right (sub_nonpos.mpr (le_max_left _ _))
  simp [A, diag, E_consistent z]

theorem reflect_A_consistent (d : ℝ) : Consistent (reflect (A d)) :=
  (A_consistent d).reflect

theorem B_consistent (d : ℝ) : Consistent (B d) := by
  intro z
  rw [B, E_consistent z]
  rcases le_total 0 z with h | h
  · simp [P, max_eq_right (neg_nonpos.mpr h)]
  · simp [P, max_eq_right h]

variable {d t : ℝ}

theorem A_error (hd : 0 ≤ d) (ht : 0 ≤ t) :
    |A d t 0 - t ^ 2 / 2| = d * t ^ 2 / 2 := by
  have eq : A d t 0 - t ^ 2 / 2 = d * t ^ 2 / 2 := by
    simp [A, E, P, max_eq_left ht]
    ring
  rw [eq, abs_of_nonneg (div_nonneg (mul_nonneg hd (sq_nonneg t)) (by norm_num))]

theorem reflect_A_error (hd : 0 ≤ d) (ht : 0 ≤ t) :
    |reflect (A d) 0 (-t) - (-t) ^ 2 / 2| = d * t ^ 2 / 2 := by
  simpa only [reflect, neg_neg, neg_zero, neg_sq] using A_error hd ht

theorem B_values (d : ℝ) (ht : 0 ≤ t) :
    B d t 0 = t ^ 2 / 2 ∧ B d 0 (-t) = t ^ 2 / 2 ∧ B d (-t) t = -(d * t ^ 2) := by
  simp [B, E, P, max_eq_left ht, max_eq_right (neg_nonpos.mpr ht), pow_two]

theorem B_error (hd : 0 ≤ d) (ht : 0 ≤ t) : |B d (-t) t| = d * t ^ 2 := by
  rw [(B_values d ht).2.2, abs_neg, abs_of_nonneg (mul_nonneg hd (sq_nonneg t))]

theorem B_defect_sum (d : ℝ) (ht : 0 ≤ t) :
    (B d t 0 - t ^ 2 / 2) + (B d 0 (-t) - t ^ 2 / 2) + (-B d (-t) t) = d * t ^ 2 := by
  obtain ⟨hl, hr, hm⟩ := B_values d ht
  simp [hl, hr, hm]

/-- Restrict the box for smaller radii. Above c the error bound would
force the reciprocal radius to increase. -/
private theorem exact_radius {F : ℝ → ℝ → ℝ} (hc : 0 < c) (h : UnderCFL F c)
    (upper : ∀ r : ℝ, 0 < r → UnderCFL F r → 1 / c ≤ 1 / r) (r : ℝ) :
    UnderCFL F r ↔ r ≤ c := by
  constructor
  · intro hr
    by_contra! hlt
    exact (one_div_lt_one_div_of_lt hc hlt).not_ge (upper r (hc.trans hlt) hr)
  · intro hrc lam hl u v hu hv huv
    have incl {w : Triple ℝ} (hw : inBox lam r w) : inBox lam c w :=
      ⟨hw.1.trans hrc, hw.2.1.trans hrc, hw.2.2.trans hrc⟩
    exact h lam hl u v (incl hu) (incl hv) huv

theorem A_radius (hc : 0 < c) (hc1 : c ≤ 1) (r : ℝ) :
    UnderCFL (A (1 / c - 1)) r ↔ r ≤ c := by
  apply exact_radius hc (A_underCFL hc hc1) _ r
  intro k hk h
  have bound := h.nonneg_bound hk (A_consistent _) zero_le_one le_rfl
  rw [A_error (slack_nonneg hc hc1) zero_le_one, abs_one, abs_zero, max_eq_left zero_le_one] at bound
  linarith only [bound]

theorem reflect_A_radius (hc : 0 < c) (hc1 : c ≤ 1) (r : ℝ) :
    UnderCFL (reflect (A (1 / c - 1))) r ↔ r ≤ c := by
  apply exact_radius hc (reflect_A_underCFL hc hc1) _ r
  intro k hk h
  have bound := h.nonpos_bound hk (reflect_A_consistent _) le_rfl (neg_nonpos.mpr zero_le_one)
  rw [reflect_A_error (slack_nonneg hc hc1) zero_le_one, abs_zero, abs_neg, abs_one,
    max_eq_right zero_le_one] at bound
  linarith only [bound]

theorem B_radius (hc : 0 < c) (hc1 : c ≤ 1) (r : ℝ) :
    UnderCFL (B (1 / c - 1)) r ↔ r ≤ c := by
  apply exact_radius hc (B_underCFL hc hc1) _ r
  intro k hk h
  have bound := h.mixed_bound hk (B_consistent _) (neg_nonpos.mpr zero_le_one) zero_le_one
  rw [B_error (slack_nonneg hc hc1) zero_le_one, abs_neg, abs_one, max_self] at bound
  linarith only [bound]

private theorem scale_bound (hd : 0 ≤ d) {p q : ℝ} (hp : |p| ≤ t) (hq : |q| ≤ t) :
    d * max |p| |q| ^ 2 ≤ d * t ^ 2 :=
  mul_le_mul_of_nonneg_left
    (pow_le_pow_left₀ ((abs_nonneg p).trans (le_max_left _ _)) (max_le hp hq) 2) hd

/-- The maximum ranges over both the flux and the pair in the closed region. -/
theorem nonneg_isGreatest (hc : 0 < c) (hc1 : c ≤ 1) (ht : 0 ≤ t) :
    IsGreatest {v : ℝ | ∃ (F : ℝ → ℝ → ℝ) (p q : ℝ), Consistent F ∧ UnderCFL F c ∧
      0 ≤ p ∧ 0 ≤ q ∧ |p| ≤ t ∧ |q| ≤ t ∧ |F p q - p ^ 2 / 2| = v}
      ((1 / c - 1) * t ^ 2 / 2) := by
  have hd := slack_nonneg hc hc1
  refine ⟨⟨A _, t, 0, A_consistent _, A_underCFL hc hc1, ht, le_rfl,
    (abs_of_nonneg ht).le, by simpa using ht, A_error hd ht⟩, ?_⟩
  rintro _ ⟨F, p, q, hf, h, hp, hq, bp, bq, rfl⟩
  exact (h.nonneg_bound hc hf hp hq).trans (by linarith only [scale_bound hd bp bq])

theorem nonpos_isGreatest (hc : 0 < c) (hc1 : c ≤ 1) (ht : 0 ≤ t) :
    IsGreatest {v : ℝ | ∃ (F : ℝ → ℝ → ℝ) (p q : ℝ), Consistent F ∧ UnderCFL F c ∧
      p ≤ 0 ∧ q ≤ 0 ∧ |p| ≤ t ∧ |q| ≤ t ∧ |F p q - q ^ 2 / 2| = v}
      ((1 / c - 1) * t ^ 2 / 2) := by
  have hd := slack_nonneg hc hc1
  refine ⟨⟨reflect (A _), 0, -t, reflect_A_consistent _, reflect_A_underCFL hc hc1,
    le_rfl, neg_nonpos.mpr ht, by simpa using ht, by rw [abs_neg, abs_of_nonneg ht],
    reflect_A_error hd ht⟩, ?_⟩
  rintro _ ⟨F, p, q, hf, h, hp, hq, bp, bq, rfl⟩
  exact (h.nonpos_bound hc hf hp hq).trans (by linarith only [scale_bound hd bp bq])

theorem mixed_isGreatest (hc : 0 < c) (hc1 : c ≤ 1) (ht : 0 ≤ t) :
    IsGreatest {v : ℝ | ∃ (F : ℝ → ℝ → ℝ) (p q : ℝ), Consistent F ∧ UnderCFL F c ∧
      p ≤ 0 ∧ 0 ≤ q ∧ |p| ≤ t ∧ |q| ≤ t ∧ |F p q| = v}
      ((1 / c - 1) * t ^ 2) := by
  have hd := slack_nonneg hc hc1
  refine ⟨⟨B _, -t, t, B_consistent _, B_underCFL hc hc1, neg_nonpos.mpr ht, ht,
    by rw [abs_neg, abs_of_nonneg ht], (abs_of_nonneg ht).le, B_error hd ht⟩, ?_⟩
  rintro _ ⟨F, p, q, hf, h, hp, hq, bp, bq, rfl⟩
  exact (h.mixed_bound hc hf hp hq).trans (scale_bound hd bp bq)

end

end NumSpec.Rigidity.Sharp
