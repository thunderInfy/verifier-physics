namespace NumSpec.Edge

theorem compactDyadic_405_residue {N H V e : ℤ}
    (odd : N % 2 = 1) (side : e = -1 ∨ e = 1)
    (dv : N^2 ∣ V*(2^83)^2-5*(H*2^83+e*N)) :
    N^2 ∣ 5*e*H - e*V*2^83 + 5*N*((N+1)/2)^83 := by
  have cop : Int.gcd (N^2) (2^83) = 1 := by
    rw [Int.gcd_eq_natAbs_gcd_natAbs, Int.natAbs_pow, Int.natAbs_pow]
    have hn : Odd N.natAbs := by
      rw [Nat.odd_iff]
      omega
    exact (Nat.coprime_two_right.mpr hn).pow 2 83
  have base : 1 ≡ 2*((N+1)/2) [ZMOD N] := by
    rw [Int.modEq_iff_dvd, show 2*((N+1)/2)-1 = N by omega]
  have diff : N ∣ (2*((N+1)/2))^83 - 1 := by
    simpa only [one_pow] using Int.modEq_iff_dvd.mp (base.pow 83)
  have correction : N^2 ∣ N*(2^83*((N+1)/2)^83-1) := by
    rw [sq, ← mul_pow]
    exact mul_dvd_mul (dvd_refl N) diff
  refine Int.dvd_of_dvd_mul_right_of_gcd_one ?_ cop
  rw [show 2^83 * (5*e*H - e*V*2^83 + 5*N*((N+1)/2)^83) =
      -e * (V*(2^83)^2-5*(H*2^83+e*N)) + 5*(N*(2^83*((N+1)/2)^83-1)) by
    rcases side with rfl | rfl <;> ring]
  exact dvd_add (dvd_mul_of_dvd_right dv _) (dvd_mul_of_dvd_right correction _)

theorem compactDyadic_405_common_divisor {k N H V e g : ℤ}
    (kl : 5444518 ≤ k) (hp : 0 < H) (factor : g = 1 ∨ g = 2)
    (first : k ∣ 32*(2^106)^2*H*2^83+g)
    (second : k ∣ 5*g*(H*2^83+e*N)-g*V*(2^83)^2-32*e*(2^106)^2*N^2) :
    5444518 ≤ Int.gcd (32*(2^106)^2*H*2^83+g)
      (5*g*(H*2^83+e*N)-g*V*(2^83)^2-32*e*(2^106)^2*N^2) := by
  have pos : 0 < 32*(2^106)^2*H*2^83+g :=
    add_pos (mul_pos (mul_pos (by decide) hp) (by decide)) (by omega)
  have bound := Int.le_of_dvd
    (Int.natCast_pos.mpr (Int.gcd_pos_of_ne_zero_left _ pos.ne'))
    (Int.dvd_coe_gcd first second)
  omega

end NumSpec.Edge
