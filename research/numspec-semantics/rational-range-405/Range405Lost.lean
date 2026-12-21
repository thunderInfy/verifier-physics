namespace NumSpec.Edge

private theorem r405LostWidth {g w : ℤ} (factor : g = 1 ∨ g = 2)
    (wp : 0 < w) (width : w ∣ 4*g^2) :
    w ∣ g^2 ∨ w = 2*g^2 ∨ w = 4*g^2 := by
  obtain ⟨j, hj⟩ : ∃ j : ℕ, g^2 = 2^j := by
    rcases factor with rfl | rfl
    · exact ⟨0, by norm_num⟩
    · exact ⟨2, rfl⟩
  rw [hj] at width ⊢
  have pow : w ∣ 2^(j+2) := by rw [pow_add, mul_comm]; exact width
  have hd : w.natAbs ∣ 2^(j+2) := Int.natAbs_dvd_natAbs.mpr pow
  obtain ⟨i, hi, hw⟩ := (Nat.dvd_prime_pow Nat.prime_two).mp hd
  have eq : w = 2^i := by
    rw [← abs_of_pos wp, ← Int.natCast_natAbs, hw]
    norm_cast
  rw [eq]
  rcases (show i ≤ j ∨ i = j+1 ∨ i = j+2 by omega) with h | rfl | rfl
  · exact Or.inl (pow_dvd_pow _ h)
  · right; left; rw [pow_succ, mul_comm]
  · right; right; rw [pow_add, mul_comm]; norm_num

private theorem r405LostUnit (k e w x : ℤ) :
    range424Error k e 1 1 1 w x = k*e*x^2 - range424Round w (k*e*x^2) := by
  have fixed (z : ℤ) := compactDyadic_424_fixed (by decide : (0 : ℤ) < 1) (one_dvd z)
  simp only [range424Error, fixed, mul_assoc]

-- At width 2*g² the two endpoints are ties with even central quotient 2*t.
private theorem r405LostRound {g w y t : ℤ} (factor : g = 1 ∨ g = 2)
    (wide : w = 2*g^2 ∨ w = 4*g^2)
    (lo : -g^2 ≤ y - 4*g^2*t) (hi : y - 4*g^2*t ≤ g^2) :
    range424Round w y = 4*g^2*t := by
  rcases factor with rfl | rfl <;> rcases wide with rfl | rfl <;>
    norm_num [range424Round] at lo hi ⊢ <;> split <;> omega

private theorem r405LostError {k e g w s x u : ℤ} (factor : g = 1 ∨ g = 2)
    (wide : w = 2*g^2 ∨ w = 4*g^2) (sign : s = -1 ∨ s = 1)
    (res : 4 ∣ k*e - s) (hx : x = g*u) :
    range424Error k e 1 1 1 w x = s*g^2*(u%2) ∧
    4*g^2 ∣ k*e*x^2 - range424Error k e 1 1 1 w x := by
  have sq : 4 ∣ u^2 - u%2 := by
    refine ⟨(u/2)^2 + (u%2)*(u/2), ?_⟩
    rw [show u^2 = (u%2 + 2*(u/2))^2 by rw [Int.emod_add_mul_ediv]]
    rcases (show u%2 = 0 ∨ u%2 = 1 by omega) with h | h <;> rw [h] <;> ring
  obtain ⟨q, hq⟩ := res
  obtain ⟨v, hv⟩ := sq
  let t := q*u^2 + s*v
  have eq : k*e*x^2 - 4*g^2*t = s*g^2*(u%2) := by
    rw [hx, show k*e = s + 4*q by omega, show u%2 = u^2 - 4*v by omega]
    unfold t
    ring
  have bounds : -g^2 ≤ k*e*x^2 - 4*g^2*t ∧ k*e*x^2 - 4*g^2*t ≤ g^2 := by
    rw [eq]
    rcases factor with rfl | rfl <;> rcases sign with rfl | rfl <;> norm_num <;> omega
  rw [r405LostUnit, r405LostRound factor wide bounds.1 bounds.2]
  exact ⟨eq, t, by ring⟩

theorem compactDyadic_405_lost {k e g w X n G : ℤ}
    (odd : k % 2 = 1) (side : e = -1 ∨ e = 1) (factor : g = 1 ∨ g = 2)
    (dx : g ∣ X) (dn : g ∣ n)
    (wp : 0 < w) (width : w ∣ 4*g^2)
    (align : 2^82 ∣ G+k*e*((X+n)^2-X^2))
    (bad : ¬ (G < 0 ↔
      G + (range424Error k e 1 1 1 w (X+n) - range424Error k e 1 1 1 w X) < 0)) :
    G = -g^2 ∧
    G + (range424Error k e 1 1 1 w (X+n) - range424Error k e 1 1 1 w X) = 0 ∧
    2*g^2 ∣ w ∧ ¬ 2*g ∣ n := by
  rcases r405LostWidth factor wp width with small | wide
  · have zero (x : ℤ) (hx : g ∣ x) : range424Error k e 1 1 1 w x = 0 := by
      have div := dvd_trans small (pow_dvd_pow_of_dvd hx 2)
      rw [r405LostUnit, compactDyadic_424_fixed wp (dvd_mul_of_dvd_right div (k*e)), sub_self]
    rw [zero _ (dvd_add dx dn), zero _ dx, sub_zero, add_zero] at bad
    exact (bad Iff.rfl).elim
  have parity : (k*e)%2 = 1 := by rcases side with rfl | rfl <;> omega
  obtain ⟨s, sign, res⟩ : ∃ s : ℤ, (s = -1 ∨ s = 1) ∧ 4 ∣ k*e - s := by
    by_cases h : (k*e)%4 = 1
    · exact ⟨1, Or.inr rfl, by omega⟩
    · exact ⟨-1, Or.inl rfl, by omega⟩
  obtain ⟨u, hu⟩ := dx
  obtain ⟨v, hv⟩ := dn
  obtain ⟨ex, rx⟩ := r405LostError factor wide sign res hu
  obtain ⟨ey, ry⟩ := r405LostError factor wide sign res
    (show X+n = g*(u+v) by rw [hu, hv, mul_add])
  have mesh : 4*g^2 ∣ (2:ℤ)^82 := by rcases factor with rfl | rfl <;> norm_num
  have corrected : 4*g^2 ∣
      G + (range424Error k e 1 1 1 w (X+n) - range424Error k e 1 1 1 w X) := by
    convert dvd_sub (dvd_trans mesh align) (dvd_sub ry rx) using 1
    ring
  have step : ¬ 2*g ∣ n := by
    rintro ⟨z, hz⟩
    have vz : v = 2*z := by
      apply mul_left_cancel₀ (show g ≠ 0 by omega)
      rw [← hv, hz]
      ring
    rw [ey, ex, show (u+v)%2 = u%2 by omega, sub_self, add_zero] at bad
    exact bad Iff.rfl
  have dw : 2*g^2 ∣ w := by
    rcases wide with rfl | rfl
    · exact dvd_refl _
    · exact ⟨2, by ring⟩
  -- Both errors use the same signed residue, so their difference is at most g² in magnitude.
  rw [← and_assoc]
  refine ⟨?_, dw, step⟩
  rw [ey, ex] at bad corrected ⊢
  rcases factor with rfl | rfl <;> rcases sign with rfl | rfl <;>
    norm_num at bad corrected ⊢ <;> omega

end NumSpec.Edge
