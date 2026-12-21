namespace NumSpec.Edge

-- The inner remainder is at most m, so the natural subtraction casts exactly.
private theorem r405ResidueCast {m : ℕ} (hm : 0 < m) (p i x : ℕ) :
    ((((p % m)*i + (18000000 + (m - x % m)) % m) % m : ℕ) : ℤ) =
      ((p : ℤ)*i + 18000000 - x) % m := by
  rw [Nat.add_mod_mod, ← Nat.mod_add_mod, Nat.mod_mul_mod, Nat.mod_add_mod,
    Int.natCast_emod, Int.natCast_add, Int.natCast_mul, Int.natCast_add,
    Int.ofNat_sub (Nat.mod_lt x hm).le, Int.natCast_emod]
  rw [← add_assoc, ← add_sub_assoc, Int.sub_emod_emod, add_sub_right_comm,
    Int.add_emod_right]
  rfl

theorem compactDyadic_405_residue_hit {N H V e : ℤ}
    (nl : 61447 < N) (hp : 0 < H) (hu : H < 3600000)
    (vs : 1800000000 * |V| ≤ N^2) (side : e = -1 ∨ e = 1)
    (residue : N^2 ∣ 5*e*H - e*V*2^83 + 5*N*((N+1)/2)^83) :
    let n := N.toNat
    let m := n*n
    let w := m/1800000000
    let b := (18000000 + (m - (5*n*((n+1)/2)^83 + w*2^83) % m)) % m
    ∃ i : Nat, i ≤ 2*w ∧ (i : ℤ)-w = e*V ∧
      ((2^83 % m)*i+b)%m < 36000001 ∧
      ((((2^83 % m)*i+b)%m : ℕ) : ℤ) - 18000000 = 5*e*H := by
  intro n m w b
  have hn : (n : ℤ) = N := Int.toNat_of_nonneg (by omega)
  have hm : (m : ℤ) = N^2 := by rw [show m = n*n from rfl, Int.natCast_mul, hn, sq]
  have large : 36000001 < (m : ℤ) := by
    rw [hm, sq]
    exact lt_of_lt_of_le (by decide : (36000001 : ℤ) < 61447*61447)
      (mul_self_le_mul_self (by decide) nl.le)
  have hw : |V| ≤ (w : ℤ) := by
    rw [show w = m/1800000000 from rfl, Int.natCast_ediv, hm]
    exact (Int.le_ediv_iff_mul_le (by decide)).2 (by rw [mul_comm]; exact vs)
  have hv : -(w : ℤ) ≤ e*V ∧ e*V ≤ (w : ℤ) := by
    obtain ⟨lo, hi⟩ := abs_le.mp hw
    rcases side with rfl | rfl <;> simp only [neg_one_mul, one_mul] <;> omega
  let i := (e*V + w).toNat
  have hi : (i : ℤ) = e*V + w := Int.toNat_of_nonneg (by omega)
  have ht : 0 < 18000000 + 5*e*H ∧ 18000000 + 5*e*H < 36000001 := by
    rcases side with rfl | rfl <;> simp only [mul_neg, mul_one, neg_mul] <;> omega
  have hit : ((((2^83 % m)*i+b)%m : ℕ) : ℤ) = 18000000 + 5*e*H := by
    dsimp only [b]
    rw [r405ResidueCast (by omega)]
    push_cast
    rw [hn, hi]
    symm
    refine (Int.emod_eq_of_lt ht.1.le (ht.2.trans large)).symm.trans ?_
    apply Int.emod_eq_emod_iff_emod_sub_eq_zero.mpr
    apply Int.emod_eq_zero_of_dvd
    rw [hm]
    obtain ⟨q, hq⟩ := residue
    refine ⟨q, ?_⟩
    rw [← hq]
    ring
  exact ⟨i, by omega, by omega, by omega, by omega⟩

end NumSpec.Edge
