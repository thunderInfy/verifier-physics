namespace NumSpec.Edge

/-- The lower endpoint pays for the row. The upper endpoint bounds all
branch magnitudes and gives tighter flux bounds in the final two rows. -/
private theorem center214_table {M T : ℚ} (ht : 0 < T)
    (lo : 17/100 * T ≤ M) (hi : M ≤ 1234/1000 * T) :
    ∃ U A : ℚ, 0 ≤ U ∧ 0 ≤ A ∧
      5*U/4 + A + 1/1000 ≤ 13/8 * (M / T) ∧
      U ≤ 1/2 ∧ (∃ k : ℤ, (2 : ℚ)^k = 4*U) ∧
      1004/1000 * M^2 ≤ 4*U*T^2 ∧
      (3*U ≤ A ∨
       (A = 7/8 ∧ 751/1000 * M^2 ≤ 49/50*T^2) ∨
       (A = 9/8 ∧ 751/1000 * M^2 ≤ 23/20*T^2)) := by
  have sq {b : ℚ} (h : M ≤ b*T) : M^2 ≤ b^2*T^2 := by
    rw [← mul_pow]
    exact pow_le_pow_left₀ (by linarith only [lo, ht]) h 2
  have nn := sq_nonneg T
  rcases le_total M (38/100*T) with h₁ | l₂
  · refine ⟨1/16, 3/16, by decide +kernel, by decide +kernel, ?_, by decide +kernel, ⟨-2, by decide +kernel⟩, ?_,
      Or.inl (by decide +kernel)⟩
    · rw [← mul_div_assoc (13/8 : ℚ) M T, le_div_iff₀ ht]
      linarith only [lo, ht]
    · linarith only [sq h₁, nn]
  rcases le_total M (70/100*T) with h₂ | l₃
  · refine ⟨1/8, 3/8, by decide +kernel, by decide +kernel, ?_, by decide +kernel, ⟨-1, by decide +kernel⟩, ?_,
      Or.inl (by decide +kernel)⟩
    · rw [← mul_div_assoc (13/8 : ℚ) M T, le_div_iff₀ ht]
      linarith only [l₂, ht]
    · linarith only [sq h₂, nn]
  rcases le_total M (99/100*T) with h₃ | l₄
  · refine ⟨1/4, 3/4, by decide +kernel, by decide +kernel, ?_, by decide +kernel, ⟨0, by decide +kernel⟩, ?_,
      Or.inl (by decide +kernel)⟩
    · rw [← mul_div_assoc (13/8 : ℚ) M T, le_div_iff₀ ht]
      linarith only [l₃, ht]
    · linarith only [sq h₃, nn]
  rcases le_total M (114/100*T) with h₄ | l₅
  · refine ⟨1/2, 7/8, by decide +kernel, by decide +kernel, ?_, by decide +kernel, ⟨1, by decide +kernel⟩, ?_,
      Or.inr (Or.inl ⟨rfl, ?_⟩)⟩
    · rw [← mul_div_assoc (13/8 : ℚ) M T, le_div_iff₀ ht]
      linarith only [l₄, ht]
    · linarith only [sq h₄, nn]
    · linarith only [sq h₄, nn]
  refine ⟨1/2, 9/8, by decide +kernel, by decide +kernel, ?_, by decide +kernel, ⟨1, by decide +kernel⟩, ?_,
    Or.inr (Or.inr ⟨rfl, ?_⟩)⟩
  · rw [← mul_div_assoc (13/8 : ℚ) M T, le_div_iff₀ ht]
    linarith only [l₅, ht]
  · linarith only [sq hi, nn]
  · linarith only [sq hi, nn]

/-- The width w is uniform below its power-of-two cap, including the cap. -/
private theorem center214_cap {p : ℕ} (hp : 214 ≤ p)
    (err : ∀ {x : ℚ} {k : ℤ}, |x| ≤ (2 : ℚ)^k →
      |RN p x - x| ≤ (2 : ℚ)^(k - (p : ℤ) - 1))
    {w : ℚ} (k : ℤ) (hw : (2 : ℚ)^k = 4*w)
    {z : ℚ} (hz : |z| ≤ 4*w*((2 : ℚ)^106)^2) :
    |RN p z - z| ≤ w/2 := by
  have two : (2 : ℚ) ≠ 0 := by decide
  have cap : |z| ≤ (2 : ℚ)^(k + 212) := by
    rw [zpow_add₀ two, hw, show (2 : ℚ)^(212 : ℤ) = ((2 : ℚ)^106)^2 by decide +kernel]
    exact hz
  refine (err cap).trans ?_
  calc
    (2 : ℚ)^(k + 212 - (p : ℤ) - 1) ≤ (2 : ℚ)^(k + (-3)) :=
      zpow_le_zpow_right₀ (by decide) (by omega)
    _ = w/2 := by rw [zpow_add₀ two, hw]; norm_num; ring

/-- Keep both orders of the subtraction in one interval estimate. -/
private theorem center214_interval {p : ℕ} {x y l h : ℚ}
    (xl : l ≤ x) (xh : x ≤ h) (yl : l ≤ y) (yh : y ≤ h)
    (ex : |RN p x - x| ≤ 1/4) (ey : |RN p y - y| ≤ 1/4) :
    |RN p x - RN p y| ≤ h - l + 1/2 := by
  obtain ⟨xl', xh'⟩ := abs_le.mp ex
  obtain ⟨yl', yh'⟩ := abs_le.mp ey
  exact abs_le.mpr ⟨by linarith only [xl, yh, xl', yh'], by linarith only [yl, xh, yl', xh']⟩

private theorem center214_sum {p : ℕ} {x y a b c A : ℚ}
    (ex : |RN p x - x| ≤ a) (ey : |RN p y - y| ≤ b)
    (ed : |RN p (RN p x - RN p y) - (RN p x - RN p y)| ≤ c)
    (budget : a + b + c ≤ A/2) :
    |RN p (RN p x - RN p y) - (x-y)| ≤ A/2 := by
  have inputs : |RN p x - RN p y - (x-y)| ≤ a + b := by
    rw [show RN p x - RN p y - (x-y) = (RN p x - x) - (RN p y - y) by ring]
    exact (abs_sub _ _).trans (add_le_add ex ey)
  refine (abs_sub_le _ (RN p x - RN p y) _).trans ?_
  exact (add_le_add ed inputs).trans (by rwa [add_comm])

private theorem center214_difference {p : ℕ} {R S U A : ℚ}
    (hr : 250 ≤ R) (hs : 100 ≤ S) (hu : U ≤ 1/2)
    (size : 1004/1000 * R ≤ 4*U*S)
    (rows : 3*U ≤ A ∨ (A = 7/8 ∧ 751/1000 * R ≤ 49/50*S) ∨
      (A = 9/8 ∧ 751/1000 * R ≤ 23/20*S))
    (base : ∀ {z : ℚ}, |z| ≤ 4*U*S → |RN p z - z| ≤ U/2)
    (quarter : ∀ {z : ℚ}, |z| ≤ S/4 → |RN p z - z| ≤ 1/32)
    (half : ∀ {z : ℚ}, |z| ≤ S/2 → |RN p z - z| ≤ 1/16)
    (full : ∀ {z : ℚ}, |z| ≤ S → |RN p z - z| ≤ 1/8)
    (x y : ℚ) (xl : -(251/1000)*R ≤ x) (xh : x ≤ 751/1000*R)
    (yl : -(251/1000)*R ≤ y) (yh : y ≤ 751/1000*R) :
    |RN p (RN p x - RN p y) - (x-y)| ≤ A/2 := by
  have input {z : ℚ} (l : -(251/1000)*R ≤ z) (h : z ≤ 751/1000*R) :
      |RN p z - z| ≤ U/2 :=
    base (abs_le.mpr ⟨by linarith only [l, size, hr], by linarith only [h, size, hr]⟩)
  have ex := input xl xh
  have ey := input yl yh
  have ex' : |RN p x - x| ≤ 1/4 := ex.trans (by linarith only [hu])
  have ey' : |RN p y - y| ≤ 1/4 := ey.trans (by linarith only [hu])
  have ed := base ((center214_interval xl xh yl yh ex' ey').trans
    (by linarith only [size, hr]))
  rcases rows with coarse | late
  · exact center214_sum ex ey ed (by linarith only [coarse])
  -- The negative endpoint is at least -S/2 since 4 * 251 = 1004.
  have neg : -(S/2) ≤ -(251/1000)*R := by
    linarith only [size, mul_le_mul_of_nonneg_right hu (show 0 ≤ S by linarith only [hs])]
  have pos {z : ℚ} (l : -(251/1000)*R ≤ z) (h : ¬ |z| ≤ S/2) : S/2 ≤ z := by
    exact le_of_not_ge fun hz => h (abs_le.mpr ⟨neg.trans l, hz⟩)
  have ed' : |RN p (RN p x - RN p y) - (RN p x - RN p y)| ≤ 1/4 :=
    ed.trans (by linarith only [hu])
  rcases late with ⟨rfl, top⟩ | ⟨rfl, top⟩
  · have fx := full (z := x) (abs_le.mpr
      ⟨by linarith only [neg, xl, hs], by linarith only [xh, top, hs]⟩)
    have fy := full (z := y) (abs_le.mpr
      ⟨by linarith only [neg, yl, hs], by linarith only [yh, top, hs]⟩)
    by_cases sx : |x| ≤ S/2
    · exact center214_sum (half sx) fy ed' (by decide +kernel)
    by_cases sy : |y| ≤ S/2
    · exact center214_sum fx (half sy) ed' (by decide +kernel)
    have d := center214_interval (pos xl sx) xh (pos yl sy) yh ex' ey'
    exact center214_sum fx fy (half (d.trans (by linarith only [top, hs]))) (by decide +kernel)
  · by_cases sx : |x| ≤ S/2
    · exact center214_sum (half sx) ey' ed' (by decide +kernel)
    by_cases sy : |y| ≤ S/2
    · exact center214_sum ex' (half sy) ed' (by decide +kernel)
    have px := pos xl sx
    have py := pos yl sy
    have d := center214_interval px xh py yh ex' ey'
    have fd := full (d.trans (by linarith only [top, hs]))
    by_cases fx : |x| ≤ S
    · exact center214_sum (full fx) ey' fd (by decide +kernel)
    by_cases fy : |y| ≤ S
    · exact center214_sum ex' (full fy) fd (by decide +kernel)
    have lx : S ≤ x := le_of_not_ge fun h => fx (abs_le.mpr ⟨by linarith only [px, hs], h⟩)
    have ly : S ≤ y := le_of_not_ge fun h => fy (abs_le.mpr ⟨by linarith only [py, hs], h⟩)
    have narrow := center214_interval lx xh ly yh ex' ey'
    exact center214_sum ex' ey' (quarter (narrow.trans (by linarith only [top, hs])))
      (by decide +kernel)

/-- Absolute rounding budgets conditional on a power-of-two error estimate. -/
theorem center214_widths {p : ℕ} (hp : 214 ≤ p)
    (err : ∀ {x : ℚ} {k : ℤ}, |x| ≤ (2 : ℚ)^k →
      |RN p x - x| ≤ (2 : ℚ)^(k - (p : ℤ) - 1))
    {M : ℚ} (lo : 17/100 * (2 : ℚ)^106 ≤ M) (hi : M ≤ 1234/1000 * (2 : ℚ)^106) :
    ∃ U A : ℚ, 0 ≤ U ∧ 0 ≤ A ∧
      5*U/4 + A + 1/1000 ≤ 13/8 * (M / (2 : ℚ)^106) ∧
      (∀ z : ℚ, |z| ≤ 1001/1000 * M^2 → |RN p z - z| ≤ U/2) ∧
      (∀ x y : ℚ,
        -(251/1000)*M^2 ≤ x → x ≤ 751/1000*M^2 →
        -(251/1000)*M^2 ≤ y → y ≤ 751/1000*M^2 →
        |RN p (RN p x - RN p y) - (x-y)| ≤ A/2) := by
  obtain ⟨U, A, u, a, budget, hu, ⟨k, hk⟩, size, rows⟩ :=
    center214_table (by decide +kernel) lo hi
  have base {z : ℚ} := center214_cap hp err k hk (z := z)
  have hr : 250 ≤ M^2 := le_trans (by decide +kernel)
    (pow_le_pow_left₀ (by decide +kernel) lo 2)
  refine ⟨U, A, u, a, budget, ?_, ?_⟩
  · intro z hz
    exact base (by linarith only [hz, size, hr])
  refine center214_difference hr (by decide +kernel) hu size rows @base ?_ ?_ ?_
  · intro z hz
    exact (center214_cap hp err (w := 1/16) (-2) (by decide +kernel)
      (hz.trans (by decide +kernel))).trans (by decide +kernel)
  · intro z hz
    exact (center214_cap hp err (w := 1/8) (-1) (by decide +kernel)
      (hz.trans (by decide +kernel))).trans (by decide +kernel)
  · intro z hz
    exact (center214_cap hp err (w := 1/4) 0 (by decide +kernel)
      (hz.trans (by decide +kernel))).trans (by decide +kernel)

end NumSpec.Edge
