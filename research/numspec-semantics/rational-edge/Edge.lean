namespace NumSpec.Edge

/-- Exactly one coordinate increases strictly, with both others fixed. -/
def OneCoord (x y : Triple ℚ) : Prop :=
  (x.1 < y.1 ∧ x.2.1 = y.2.1 ∧ x.2.2 = y.2.2) ∨
  (x.1 = y.1 ∧ x.2.1 < y.2.1 ∧ x.2.2 = y.2.2) ∨
  (x.1 = y.1 ∧ x.2.1 = y.2.1 ∧ x.2.2 < y.2.2)

private theorem ordered_of_one {x y : Triple ℚ} (h : OneCoord x y) : ordered x y := by
  rcases h with ⟨a, b, d⟩ | ⟨a, b, d⟩ | ⟨a, b, d⟩ <;> exact ⟨a.le, b.le, d.le⟩

/-- Follow the coordinate path in left, center, right order. -/
private def leg (s : Claim) (w : Witness) : Triple ℚ × Triple ℚ :=
  let p := (w.v.1, w.u.2.1, w.u.2.2)
  let q := (w.v.1, w.v.2.1, w.u.2.2)
  let h := H s.flux w.lam
  if h p < h w.u then (w.u, p)
  else if h q < h p then (p, q)
  else (q, w.v)

private theorem leg_spec (s : Claim) (w : Witness) (hw : check s w = true) :
    let e := leg s w
    inBox w.lam s.bound e.1 ∧ inBox w.lam s.bound e.2 ∧ OneCoord e.1 e.2 ∧
      H s.flux w.lam e.2 < H s.flux w.lam e.1 := by
  rcases w with ⟨r, ⟨a, b, d⟩, ⟨A, B, D⟩⟩
  simp only [check, decide_eq_true_eq, ordered, inBox] at hw
  obtain ⟨_, hu, hv, ⟨ha, hb, hd⟩, drop⟩ := hw
  have hp : inBox r s.bound (A, b, d) := ⟨hv.1, hu.2⟩
  have hq : inBox r s.bound (A, B, d) := ⟨hv.1, hv.2.1, hu.2.2⟩
  dsimp only [leg]
  split
  next left =>
    refine ⟨hu, hp, .inl ⟨ha.lt_of_ne ?_, rfl, rfl⟩, left⟩
    rintro rfl
    exact lt_irrefl _ left
  next left =>
    split
    next center =>
      refine ⟨hp, hq, .inr (.inl ⟨rfl, hb.lt_of_ne ?_, rfl⟩), center⟩
      rintro rfl
      exact lt_irrefl _ center
    next center =>
      have right := drop.trans_le ((le_of_not_gt left).trans (le_of_not_gt center))
      refine ⟨hq, hv, .inr (.inr ⟨rfl, rfl, hd.lt_of_ne ?_⟩), right⟩
      rintro rfl
      exact lt_irrefl _ right

/-- Largest absolute coordinate among both endpoints. -/
def m (x y : Triple ℚ) : ℚ :=
  max (max |x.1| (max |x.2.1| |x.2.2|)) (max |y.1| (max |y.2.1| |y.2.2|))

private theorem m_pos {f : Flux} {r : ℚ} {x y : Triple ℚ}
    (hd : H f r y < H f r x) : 0 < m x y := by
  by_contra! hm
  simp only [m, max_le_iff, abs_nonpos_iff] at hm
  obtain ⟨⟨ha, hb, hd₁⟩, ⟨hA, hB, hD⟩⟩ := hm
  have he : x = y := Prod.ext (ha.trans hA.symm)
    (Prod.ext (hb.trans hB.symm) (hd₁.trans hD.symm))
  exact hd.ne (congrArg (H f r) he.symm)

/-- For fixed endpoints, the two box constraints give one sharp upper bound. -/
theorem boxes_iff {x y : Triple ℚ} {r c : ℚ} (hr : 0 < r) (hm : 0 < m x y) :
    inBox r c x ∧ inBox r c y ↔ r ≤ c / m x y := by
  rw [le_div_iff₀ hm]
  simp only [m, mul_max_of_nonneg _ _ hr.le, max_le_iff, inBox]

private def imbalance (f : Flux) (x : Triple ℚ) : ℚ :=
  eval x.2.1 x.2.2 f - eval x.1 x.2.1 f

private theorem drop_iff (f : Flux) (r : ℚ) (x y : Triple ℚ) :
    H f r y < H f r x ↔ y.2.1 - x.2.1 < r * (imbalance f y - imbalance f x) := by
  rw [← sub_neg, show H f r y - H f r x =
      (y.2.1 - x.2.1) - r * (imbalance f y - imbalance f x) by
    simp only [H, imbalance]
    ring, sub_neg]

private theorem drop_mono {f : Flux} {x y : Triple ℚ} {r t : ℚ}
    (hr : 0 < r) (hrt : r ≤ t) (hxy : ordered x y) (hd : H f r y < H f r x) :
    H f t y < H f t x := by
  rw [drop_iff] at hd ⊢
  have hk : 0 < imbalance f y - imbalance f x := by
    apply lt_of_mul_lt_mul_left _ hr.le
    rw [mul_zero]
    exact (sub_nonneg.mpr hxy.2.1).trans_lt hd
  exact hd.trans_le (mul_le_mul_of_nonneg_right hrt hk.le)

/-- Keep the first dropping leg and use its largest admissible ratio. -/
def compress (s : Claim) (w : Witness) : Witness :=
  let e := leg s w
  ⟨s.bound / m e.1 e.2, e.1, e.2⟩

theorem compress_spec (s : Claim) (w : Witness) (hw : check s w = true) :
    let z := compress s w
    check s z = true ∧ OneCoord z.u z.v ∧ w.lam ≤ z.lam ∧
      0 < m z.u z.v ∧ z.lam = s.bound / m z.u z.v := by
  obtain ⟨hx, hy, he, hd⟩ := leg_spec s w hw
  rw [check, decide_eq_true_eq] at hw
  have hm := m_pos hd
  have hle := (boxes_iff hw.1 hm).mp ⟨hx, hy⟩
  have ht := hw.1.trans_le hle
  obtain ⟨hx', hy'⟩ := (boxes_iff ht hm).mpr le_rfl
  have ho := ordered_of_one he
  refine ⟨?_, he, hle, hm, rfl⟩
  rw [check, decide_eq_true_eq]
  exact ⟨ht, hx', hy', ho, drop_mono hw.1 hle ho hd⟩

theorem edge_complete (s : Claim) :
    (¬ s.holds) ↔ ∃ z : Witness, check s z = true ∧ OneCoord z.u z.v ∧
      0 < m z.u z.v ∧ z.lam = s.bound / m z.u z.v := by
  rw [check_complete]
  constructor
  · rintro ⟨w, hw⟩
    obtain ⟨hz, he, _, hm, hr⟩ := compress_spec s w hw
    exact ⟨compress s w, hz, he, hm, hr⟩
  · rintro ⟨z, hz, _⟩
    exact ⟨z, hz⟩

-- All three coordinates change in each input. Check the actual computed outputs.
example :
    let s : Claim := ⟨.scale (-1) .L, 1⟩
    let w : Witness := ⟨1/2, (0, 0, 0), (1, 1/4, 1)⟩
    let z := compress s w
    check s w = true ∧ check s z = true ∧
      z.u = (0, 0, 0) ∧ z.v = (1, 0, 0) ∧ z.lam = 1 := by decide +kernel

-- Both outer legs drop. The left one takes priority.
example :
    let s : Claim := ⟨.sub .R .L, 1⟩
    let w : Witness := ⟨1/2, (0, 0, 0), (1, 1/4, 1)⟩
    let z := compress s w
    check s w = true ∧ check s z = true ∧
      z.u = (0, 0, 0) ∧ z.v = (1, 0, 0) ∧ z.lam = 1 := by decide +kernel

-- The center leg discards the original right endpoint's coordinate of 2.
example :
    let s : Claim := ⟨.scale 4 .L, 1⟩
    let w : Witness := ⟨1/2, (0, 0, 0), (1/8, 1, 2)⟩
    let z := compress s w
    check s w = true ∧ check s z = true ∧
      z.u = (1/8, 0, 0) ∧ z.v = (1/8, 1, 0) ∧ z.lam = 1 := by decide +kernel

-- A tie on the left and a rise in the center leave the right leg.
example :
    let s : Claim := ⟨.R, 1⟩
    let w : Witness := ⟨1/2, (-2, 0, 0), (-3/2, 1/4, 1)⟩
    let z := compress s w
    check s w = true ∧ check s z = true ∧
      z.u = (-3/2, 1/4, 0) ∧ z.v = (-3/2, 1/4, 1) ∧ z.lam = 2/3 := by decide +kernel

end NumSpec.Edge
