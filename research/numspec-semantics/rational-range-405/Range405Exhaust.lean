namespace NumSpec.Edge

theorem compactDyadic_405_exhaust {N H V e g : ℤ}
    (nl : 61447 < N) (nu : N < 1600000) (odd : N % 2 = 1)
    (hp : 0 < H) (hu : H < 3600000) (vn : V ≠ 0)
    (vs : 1800000000 * |V| ≤ N^2)
    (side : e = -1 ∨ e = 1) (factor : g = 1 ∨ g = 2)
    (residue : N^2 ∣ 5*e*H - e*V*2^83 + 5*N*((N+1)/2)^83)
    (large : 5444518 ≤ Int.gcd (32*(2^106)^2*H*2^83+g)
      (5*g*(H*2^83+e*N)-g*V*(2^83)^2-32*e*(2^106)^2*N^2)) :
    False := by
  let j := ((N - 61449) / 2).toNat
  have hj : j < 769276 := by omega
  have index : 61449 + 2*j = N.toNat := by omega
  have row := compactDyadic_405_rows hj
  rw [index] at row
  unfold row405 visit405 at row
  obtain ⟨i, hi, hv, hit, ht⟩ := compactDyadic_405_residue_hit nl hp hu vs side residue
  have hn : 0 < N.toNat := by omega
  have hm := Nat.mul_pos hn hn
  have ok := compactDyadic_405_interval (Nat.mod_lt _ hm) (Nat.mod_lt _ hm) row hi hit
  refine compactDyadic_405_divisor hp vn side factor ht hv ok ?_
  rwa [Int.toNat_of_nonneg (by omega : 0 ≤ N)]

end NumSpec.Edge
