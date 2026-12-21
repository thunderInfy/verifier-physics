namespace NumSpec.Edge

private theorem r405DivisorGap {x y : Nat} {e z : ℤ} (side : e = -1 ∨ e = 1)
    (h : (x : ℤ) - y = e*z) : gap405 x y = z.natAbs := by
  unfold gap405
  rcases side with rfl | rfl <;> simp at h <;> omega

private theorem r405DivisorEq {n w i r : Nat} {H V e g : ℤ}
    (side : e = -1 ∨ e = 1) (factor : g = 1 ∨ g = 2)
    (height : ((gap405 r 18000000 / 5 : Nat) : ℤ) = H)
    (ht : (r : ℤ) - 18000000 = 5*e*H) (hv : (i : ℤ) - w = e*V) :
    divisor405 n w i r g.toNat =
      Int.gcd (32*(2^106)^2*H*2^83+g)
        (5*g*(H*2^83+e*n)-g*V*(2^83)^2-32*e*(2^106)^2*(n : ℤ)^2) := by
  have hg : (g.toNat : ℤ) = g := by omega
  unfold divisor405 Int.gcd
  refine congrArg₂ Nat.gcd ?_ ?_
  · refine (Int.natAbs_natCast _).symm.trans (congrArg Int.natAbs ?_)
    push_cast at height ⊢
    rw [height, hg]
  · apply r405DivisorGap side
    push_cast
    rw [hg, sub_eq_iff_eq_add.mp ht, sub_eq_iff_eq_add.mp hv]
    rcases side with rfl | rfl <;> ring

theorem compactDyadic_405_divisor {n w i r : Nat} {H V e g : ℤ}
    (hp : 0 < H) (vn : V ≠ 0) (side : e = -1 ∨ e = 1) (factor : g = 1 ∨ g = 2)
    (ht : (r : ℤ) - 18000000 = 5*e*H)
    (hv : (i : ℤ) - w = e*V)
    (ok : accept405 5444518 n w i r = true)
    (large : 5444518 ≤ Int.gcd (32*(2^106)^2*H*2^83+g)
      (5*g*(H*2^83+e*n)-g*V*(2^83)^2-32*e*(2^106)^2*(n : ℤ)^2)) :
    False := by
  have guards : i ≠ w ∧ r ≠ 18000000 ∧ r % 5 = 0 ∧
      ((gap405 r 18000000 / 5 : Nat) : ℤ) = H := by
    unfold gap405
    rcases side with rfl | rfl <;> norm_num at ht hv <;> omega
  obtain ⟨hi, hr, hm, height⟩ := guards
  simp [accept405, hi, hr, hm] at ok
  have small : divisor405 n w i r g.toNat < 5444518 := by
    rcases factor with rfl | rfl
    · exact ok.1
    · exact ok.2
  rw [r405DivisorEq side factor height ht hv] at small
  exact (Nat.not_lt_of_ge large) small

end NumSpec.Edge
