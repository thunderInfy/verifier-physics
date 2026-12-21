namespace NumSpec.Edge

private theorem r424Endpoint_width {p : ℕ} {b c : ℤ}
    (safe : ∀ x : ℤ, |x-c| ≤ 2^368 → range424Band p b x) :
    0 < b ∧ b ∣ 32 := by
  have h := safe c (by rw [sub_self, abs_zero]; positivity)
  exact ⟨h.1, h.2.1⟩

-- Keep the rounded face opaque when orienting the subtraction.
private theorem r424Endpoint_faces {p : ℕ} (hp : 424 ≤ p)
    {u : Triple ℚ} {e z X Y a f : ℤ}
    (hu : CompactDyadicStates u) (hz : 64 ∣ z) (hy : 64 ∣ Y)
    (cap : z < 2*2^212) (dx : |X| ≤ z) (dy : |Y| ≤ z)
    (mid : u.2.1 = (z : ℚ)/2^106)
    (side : (e = -1 ∧ u.1 = (X : ℚ)/2^106 ∧ u.2.2 = (Y : ℚ)/2^106) ∨
      (e = 1 ∧ u.1 = (Y : ℚ)/2^106 ∧ u.2.2 = (X : ℚ)/2^106))
    (sum : range424Band p a (z^2+X^2))
    (face : range424Band p f (range424Sum a z X - 2*z*(e*(X-z)))) :
    evalRounded p u.2.1 u.2.2 Paper.localFlux - evalRounded p u.1 u.2.1 Paper.localFlux =
      (↑(e*(range424Face e a f z X - range424Far e z Y) : ℤ) : ℚ)/2^214 ∧
    eval u.2.1 u.2.2 Paper.localFlux - eval u.1 u.2.1 Paper.localFlux =
      (↑(e*(X^2-Y^2)+2*z*(2*z-X-Y) : ℤ) : ℚ)/2^214 := by
  have left : MarginState u.1 := r57A hu (by simp)
  have middle : MarginState u.2.1 := r57A hu (by simp)
  have right : MarginState u.2.2 := r57A hu (by simp)
  rcases side with ⟨rfl, hx, hy'⟩ | ⟨rfl, hy', hx⟩
  · have A := compactDyadic_424_flux hp (s := -1) (S := range424Sum a z X)
      (F := range424Face (-1) a f z X) left middle (.inl ⟨rfl, hx, mid⟩) hz cap dx
      (.inr ⟨a, f, sum, rfl, face, rfl⟩)
    have B := compactDyadic_424_flux hp (s := -(-1)) (S := z^2+Y^2) (F := range424Far (-1) z Y)
      middle right (.inr ⟨by decide, mid, hy'⟩) hz cap dy (.inl ⟨hy, rfl, rfl⟩)
    constructor
    · rw [A.1, B.1]
      push_cast
      ring
    · rw [A.2, B.2]
      push_cast
      ring
  · have A := compactDyadic_424_flux hp (s := 1) (S := range424Sum a z X)
      (F := range424Face 1 a f z X) middle right (.inr ⟨rfl, mid, hx⟩) hz cap dx
      (.inr ⟨a, f, sum, rfl, face, rfl⟩)
    have B := compactDyadic_424_flux hp (s := -1) (S := z^2+Y^2) (F := range424Far 1 z Y)
      left middle (.inl ⟨rfl, hy', mid⟩) hz cap dy (.inl ⟨hy, rfl, rfl⟩)
    constructor
    · rw [A.1, B.1]
      push_cast
      ring
    · rw [A.2, B.2]
      push_cast
      ring

/-- At a compact endpoint, both updates have integer numerators at scale 2^323. -/
theorem compactDyadic_424_endpoint {p : ℕ} (hp : 424 ≤ p)
    {u : Triple ℚ} {r R : ℚ} {k q e z X Y a f d w l : ℤ}
    (kl : 3 ≤ k) (ku : k ≤ 102) (hr : r = (k : ℚ)/2^109)
    (hR : R = 16*2^106/(5*(k : ℚ))) (center : q = 16*(2^106)^2 / (5*k))
    (hu : CompactDyadicStates u) (hz : 64 ∣ z) (hy : 64 ∣ Y)
    (small : |X| ≤ 6*2^106) (dx : |X| ≤ z) (dy : |Y| ≤ z)
    (close : |(z : ℚ)/2^106 - R| ≤ 20000000)
    (far : |(-(Y : ℚ))/2^106 - R| ≤ 20000000)
    (mid : u.2.1 = (z : ℚ)/2^106)
    (side : (e = -1 ∧ u.1 = (X : ℚ)/2^106 ∧ u.2.2 = (Y : ℚ)/2^106) ∨
      (e = 1 ∧ u.1 = (Y : ℚ)/2^106 ∧ u.2.2 = (X : ℚ)/2^106))
    (ha : ∀ x : ℤ, |x-q^2| ≤ 2^368 → range424Band p a x)
    (hf : ∀ x : ℤ, |x-(1+2*e)*q^2| ≤ 2^368 → range424Band p f x)
    (hd : ∀ x : ℤ, |x-(6-e)*q^2| ≤ 2^368 → range424Band p d x)
    (hw : ∀ x : ℤ, |x-k*(6-e)*q^2| ≤ 2^368 → range424Band p w x)
    (hl : ∀ x : ℤ, |x-(32*(2^106)^2*q-k*(6-e)*q^2)| ≤ 2^368 → range424Band p l x)
    (dvd : l ∣ w) :
    2^323 * HRounded p Paper.localFlux r u = (range424Out k e a f d w z X Y : ℚ) ∧
    2^323 * H Paper.localFlux r u = (range424Exact k e z X Y : ℚ) := by
  have h : 3 ≤ p := by omega
  have sign : e = -1 ∨ e = 1 := side.imp And.left And.left
  have wa := r424Endpoint_width ha
  have wf := r424Endpoint_width hf
  have wd := r424Endpoint_width hd
  have ww := r424Endpoint_width hw
  have wl := r424Endpoint_width hl
  obtain ⟨lo, hi, nearZ, cap⟩ := compactDyadic_424_window kl ku center hR close
  obtain ⟨_, _, nearY, _⟩ := compactDyadic_424_window (z := -Y) kl ku center hR
    (by rw [Int.cast_neg]; exact far)
  -- Bound the integer inputs before relating any of them to rational rounding.
  obtain ⟨bs, bf, bd, bc, bo⟩ := compactDyadic_424_bounds
    (S := range424Sum a z X) (F := range424Face e a f z X)
    (D := range424Diff e a f d z X Y) (C := range424Corr k e a f d w z X Y)
    kl ku sign lo hi nearZ small nearY wa wf wd ww rfl rfl rfl rfl
  obtain ⟨rounded, exactDiff⟩ := r424Endpoint_faces hp hu hz hy cap dx dy mid side
    (ha _ bs) (hf _ bf)
  have scale : (2 : ℚ)^323 = 2^109 * 2^214 := pow_add 2 109 214
  have mul (D : ℤ) : (k : ℚ)/2^109 * ((D : ℚ)/2^214) = (↑(k*D : ℤ) : ℚ)/2^323 := by
    rw [div_mul_div_comm, Int.cast_mul, scale]
  have sub (C : ℤ) : (z : ℚ)/2^106 - (C : ℚ)/2^323 =
      (↑(32*(2^106)^2*z - C : ℤ) : ℚ)/2^323 := by
    rw [scale]
    push_cast
    ring
  have nz : (2 : ℚ)^323 ≠ 0 := by positivity
  constructor
  · have diff : RN p (↑(e*(range424Face e a f z X - range424Far e z Y) : ℤ) / 2^214) =
        (range424Diff e a f d z X Y : ℚ)/2^214 :=
      compactDyadic_424_band h (hd _ bd) 214
    have corr : RN p (↑(k * range424Diff e a f d z X Y : ℤ) / 2^323) =
        (range424Corr k e a f d w z X Y : ℚ)/2^323 :=
      compactDyadic_424_band h (hw _ bc) 323
    have grid := (compactDyadic_424_trace (k := k) (X := X) sign hz hy wa wf wd ww).1
    have final := compactDyadic_424_band h (hl (range424Out k e a f d w z X Y) bo) 323
    rw [compactDyadic_424_fixed wl.1 (dvd.trans grid)] at final
    change 2^323 * RN p (u.2.1 - RN p (r * RN p
      (evalRounded p u.2.1 u.2.2 Paper.localFlux - evalRounded p u.1 u.2.1 Paper.localFlux))) = _
    rw [rounded, diff, hr, mul, corr, mid, sub]
    unfold range424Out at final ⊢
    rw [final, mul_div_cancel₀ _ nz]
  · change 2^323 * (u.2.1 - r * (eval u.2.1 u.2.2 Paper.localFlux -
      eval u.1 u.2.1 Paper.localFlux)) = _
    rw [exactDiff, mid, hr, mul, sub, mul_div_cancel₀ _ nz, range424Exact]

end NumSpec.Edge
