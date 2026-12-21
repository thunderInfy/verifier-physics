namespace NumSpec.Edge

private theorem r57QuotSquare {x : ℤ} (sq : 5 ∣ x*x) : 5 ∣ x := by
  rw [Int.dvd_iff_emod_eq_zero, Int.mul_emod] at sq
  have cases : x%5 = 0 ∨ x%5 = 1 ∨ x%5 = 2 ∨ x%5 = 3 ∨ x%5 = 4 := by omega
  rw [Int.dvd_iff_emod_eq_zero]
  rcases cases with h | h | h | h | h
  · exact h
  all_goals rw [h] at sq
  all_goals contradiction

-- Modulo five the square of n is the only surviving term.
private theorem r57QuotFive {u n e : ℤ} (side : e = -1 ∨ e = 1)
    (dvd : 25 ∣ 32*(5*(u*u) + e*(5*(u*n) + n*n))) : 5 ∣ u := by
  have hn : 5 ∣ n*n := by
    rcases side with rfl | rfl <;> omega
  obtain ⟨t, rfl⟩ := r57QuotSquare hn
  rw [show 5*(u*(5*t)) + 5*t*(5*t) = 25*(u*t + t*t) by ring, mul_left_comm e 25] at dvd
  apply r57QuotSquare
  omega

private theorem r57QuotSeven {u n e : ℤ} (side : e = -1 ∨ e = 1)
    (dvd : 7 ∣ 5*(u*u) + e*(5*(u*n) + n*n)) : 7 ∣ u := by
  let q := fun (s x y : ℤ) => 5*(x*x) + s*(5*(x*y) + y*y)
  have rows : (List.range 7).all (fun i => (List.range 7).all fun j =>
      decide ((7 ∣ q (-1) i j ∨ 7 ∣ q 1 i j) → (i : ℤ) = 0)) = true := by
    decide +kernel
  have row := List.all_eq_true.mp rows (u%7).toNat (List.mem_range.mpr (by omega))
  have test := of_decide_eq_true
    (List.all_eq_true.mp row (n%7).toNat (List.mem_range.mpr (by omega)))
  rw [Int.toNat_of_nonneg (by omega), Int.toNat_of_nonneg (by omega)] at test
  have reduce (x y a b : ℤ) : 7 ∣ q e (x+7*a) (y+7*b) - q e x y := by
    refine ⟨5*a*(2*x+7*a) + e*(5*(a*y+b*x+7*a*b)+b*(2*y+7*b)), ?_⟩
    unfold q
    ring
  have diff := reduce (u%7) (n%7) (u/7) (n/7)
  rw [Int.emod_add_mul_ediv, Int.emod_add_mul_ediv] at diff
  have small : 7 ∣ q e (u%7) (n%7) := (dvd_sub_right dvd).mp diff
  rw [Int.dvd_iff_emod_eq_zero]
  apply test
  rcases side with rfl | rfl
  · exact Or.inl small
  · exact Or.inr small

theorem compactDyadic_57_quotient {k M P h n e j Z X A β W G : ℤ}
    (step : (k = 5 ∧ M = 1) ∨ (k = 7 ∧ M = 2))
    (scale : M*P = 2^106) (side : e = -1 ∨ e = 1)
    (ha : A = 160*M^2*h*P + 5*k*Z + 32*M^2*n)
    (hb : β = 5*k*j - 16*M^2*P)
    (hw : W = A*(h*P+e*n)+2*n*h*β+10*k*h^2*X)
    (zero : W = 0) (update : k ∣ G - 32*(M*P)^2*h*P) :
    k ∣ h ∧ k ∣ G := by
  let u := h*P
  have residue : 5*k ∣ 32*M^2*(5*(u*u) + e*(5*(u*n) + n*n)) := by
    refine ⟨-(Z*(u+e*n) + 2*n*h*j + 2*h^2*X), ?_⟩
    rw [← sub_eq_zero, ← zero, hw, ha, hb]
    unfold u
    ring
  have hu : k ∣ u := by
    rcases step with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩
    · exact r57QuotFive side residue
    · apply r57QuotSeven (n := n) side
      norm_num at residue
      omega
  have scaled : k ∣ h * 2^106 := by
    rw [← scale, mul_left_comm]
    exact dvd_mul_of_dvd_right hu M
  have hh : k ∣ h := by
    rw [Int.dvd_iff_emod_eq_zero, Int.mul_emod] at scaled
    rcases step with ⟨rfl, _⟩ | ⟨rfl, _⟩ <;> norm_num at scaled <;> omega
  exact ⟨hh, (dvd_sub_left (dvd_mul_of_dvd_left (dvd_mul_of_dvd_right hh _) P)).mp update⟩

end NumSpec.Edge
