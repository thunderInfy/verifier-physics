namespace NumSpec.Edge

theorem compactDyadic_405_step {k : ℤ} {r : ℚ}
    (kl : 3 ≤ k) (ku : k ≤ 53687091) (hr : r = (k : ℚ)/2^109) :
    CompactDyadicStep r ∧ 0 < r := by
  obtain ⟨num, den, dy⟩ := r405HalveFraction hr
  refine ⟨⟨num.trans_lt (by omega), den.trans_lt (by decide), dy⟩, ?_⟩
  rw [hr]
  have hk : 0 < k := by omega
  positivity

private theorem r405AlignedIndex {d : ℕ} (depth : d ≤ 106) {X : ℤ} (grid : 2^d ∣ X) :
    ∃ n : ℤ, (X : ℚ)/2^106 * 2^(106-d) = (n : ℚ) := by
  obtain ⟨n, rfl⟩ := grid
  refine ⟨n, ?_⟩
  have scale : (2 : ℚ)^106 = 2^d * 2^(106-d) := by
    rw [← pow_add, Nat.add_sub_of_le depth]
  rw [Int.cast_mul, Int.cast_pow, Int.cast_ofNat, div_mul_eq_mul_div,
    div_eq_iff (by positivity), scale, mul_comm ((2 : ℚ)^d) (n : ℚ), mul_assoc]

theorem compactDyadic_405_aligned {p b d : ℕ} (hp : 405 ≤ p) (size : b ≤ 108)
    (depth : d ≤ 106) (bits : b+323 ≤ p+2*d)
    {u : Triple ℚ} {r c : ℚ} {e X z Y P : ℤ}
    (step : CompactDyadicStep r) (pos : 0 < r) (box : inBox r c u) (half : c ≤ 1/2)
    (hu : u = range423State e X (z*P) (Y*P))
    (bounds : |u.1| < 2^b ∧ |u.2.1| < 2^b ∧ |u.2.2| < 2^b)
    (small : 2^d ∣ X) (grid : 2^d ∣ P) :
    HRounded p Paper.localFlux r u = H Paper.localFlux r u := by
  have hx := r405AlignedIndex depth small
  have hz := r405AlignedIndex depth (dvd_mul_of_dvd_right grid z)
  have hy := r405AlignedIndex depth (dvd_mul_of_dvd_right grid Y)
  refine r405LocExact (j := 106-d) hp size (by omega) step pos box half
    ⟨bounds.1, ?_⟩ ⟨bounds.2.1, ?_⟩ ⟨bounds.2.2, ?_⟩
  all_goals
    rw [hu, range423State]
    split <;> assumption

theorem compactDyadic_405_unaligned {p : ℕ} (hp : 405 ≤ p)
    {u v : Triple ℚ} {r c : ℚ} {e X n z Y z' Y' P : ℤ}
    (step : CompactDyadicStep r) (pos : 0 < r) (half : c ≤ 1/2)
    (cu : CompactDyadicStates u) (cv : CompactDyadicStates v)
    (bu : inBox r c u) (bv : inBox r c v)
    (hu : u = range423State e X (z*P) (Y*P))
    (hv : v = range423State e (X+n) (z'*P) (Y'*P))
    (grid : 2^82 ∣ P)
    (bad : ¬ (H Paper.localFlux r v < H Paper.localFlux r u ↔
      HRounded p Paper.localFlux r v < HRounded p Paper.localFlux r u)) :
    ¬ (2^13 ∣ X ∧ 2^13 ∣ n) ∧
      (0 ≤ n → (n = 0 → 2^18 ∣ X) → 0 < n) := by
  have coarse : 2^13 ∣ P := dvd_trans (pow_dvd_pow _ (by decide : 13 ≤ 82)) grid
  have misaligned : ¬ (2^13 ∣ X ∧ 2^13 ∣ n) := by
    rintro ⟨hx, hn⟩
    obtain ⟨a, b, f⟩ := dyadic_state_bounds cu
    obtain ⟨a', b', f'⟩ := dyadic_state_bounds cv
    have eu := compactDyadic_405_aligned (b := 107) (d := 13) hp (by decide) (by decide)
      (by omega) step pos bu half hu ⟨a.1, b.1, f.1⟩ hx coarse
    have ev := compactDyadic_405_aligned (b := 107) (d := 13) hp (by decide) (by decide)
      (by omega) step pos bv half hv ⟨a'.1, b'.1, f'.1⟩ (dvd_add hx hn) coarse
    exact bad (by rw [ev, eu])
  refine ⟨misaligned, fun hn stationary => hn.lt_of_ne ?_⟩
  intro h
  exact misaligned ⟨dvd_trans (pow_dvd_pow _ (by decide : 13 ≤ 18)) (stationary h.symm),
    h ▸ dvd_zero _⟩

end NumSpec.Edge
