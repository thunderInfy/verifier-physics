namespace NumSpec.Edge

private theorem r405FactorDepth {X n : ℤ} {m : ℕ}
    (miss : ¬ (2^(m+1) ∣ X ∧ 2^(m+1) ∣ n)) :
    ∃ d : ℕ, d ≤ m ∧ 2^d ∣ X ∧ 2^d ∣ n ∧ ¬ (2^(d+1) ∣ X ∧ 2^(d+1) ∣ n) := by
  induction m with
  | zero => exact ⟨0, le_rfl, by simp, by simp, miss⟩
  | succ m ih =>
    by_cases h : 2^(m+1) ∣ X ∧ 2^(m+1) ∣ n
    · exact ⟨m+1, le_rfl, h.1, h.2, miss⟩
    obtain ⟨d, le, rest⟩ := ih h
    exact ⟨d, Nat.le_succ_of_le le, rest⟩

-- An index missing the next factor must retain at least 106-d denominator bits.
private theorem r405FactorBound {u : Triple ℚ} {e Z z Y : ℤ} {d : ℕ}
    (cu : CompactDyadicStates u) (hu : u = range423State e Z z Y)
    (miss : ¬ 2^(d+1) ∣ Z) : |Z| < 2^d*10^32 := by
  have hx : MarginState ((Z : ℚ)/2^106) := r57A cu (by
    rw [hu, range423State]
    split <;> simp)
  generalize he : (Z : ℚ)/2^106 = x at hx
  obtain ⟨j, hj⟩ := hx.2.2
  have cross : Z*2^j = x.num*2^106 := by
    have eq := he.trans (Rat.num_div_den x).symm
    rw [hj, Nat.cast_pow, Nat.cast_ofNat, div_eq_div_iff (by positivity) (by positivity)] at eq
    exact_mod_cast eq
  have depth : 106 ≤ d+j := by
    by_contra! low
    obtain ⟨k, hk⟩ := pow_dvd_pow (2 : ℤ) (by omega : d+1+j ≤ 106)
    apply miss
    refine ⟨x.num*k, mul_right_cancel₀ (by positivity : (2 : ℤ)^j ≠ 0) ?_⟩
    rw [cross, hk, pow_add _ (d+1) j]
    ring
  have cap := hx.1
  rw [← Nat.cast_lt (α := ℤ), Int.natCast_natAbs, Nat.cast_pow, Nat.cast_ofNat] at cap
  apply (mul_lt_mul_iff_left₀ (by positivity : (0 : ℤ) < 2^j)).mp
  calc
    |Z| * 2^j = |x.num| * 2^106 := by
      simpa only [abs_mul, abs_of_pos (by positivity : (0 : ℤ) < 2^j),
        abs_of_pos (by positivity : (0 : ℤ) < 2^106)] using congrArg abs cross
    _ < 10^32*2^106 := mul_lt_mul_of_pos_right cap (by positivity)
    _ ≤ 10^32*2^(d+j) := mul_le_mul_of_nonneg_left
      (pow_le_pow_right₀ (by decide) depth) (by positivity)
    _ = 2^d*10^32*2^j := by rw [pow_add]; ring

private theorem r405FactorGrid {u : Triple ℚ} {e X z Y P : ℤ} {d : ℕ}
    (hu : u = range423State e X (z*P) (Y*P)) (dx : 2^d ∣ X) (dp : 2^d ∣ P) :
    ∀ x ∈ [u.1, u.2.1, u.2.2], ∃ Z : ℤ, x = (Z : ℚ)/2^106 ∧ 2^d ∣ Z := by
  have dz := dvd_mul_of_dvd_right dp z
  have dy := dvd_mul_of_dvd_right dp Y
  rw [hu, range423State]
  split <;> simp only [List.mem_cons, List.not_mem_nil, or_false] <;>
    rintro x (rfl | rfl | rfl) <;> exact ⟨_, rfl, by assumption⟩

theorem compactDyadic_405_factor {u v : Triple ℚ} {e X n z Y z' Y' P : ℤ}
    (cu : CompactDyadicStates u) (cv : CompactDyadicStates v)
    (hu : u = range423State e X (z*P) (Y*P))
    (hv : v = range423State e (X+n) (z'*P) (Y'*P))
    (grid : 2^82 ∣ P) (np : 0 ≤ n) (nu : n < 2^46)
    (miss : ¬ (2^13 ∣ X ∧ 2^13 ∣ n)) :
    ∃ d : ℕ, d ≤ 12 ∧ 2^d ∣ X ∧ 2^d ∣ n ∧
      ¬ (2^(d+1) ∣ X ∧ 2^(d+1) ∣ n) ∧
      (|X| < 2^d*10^32 ∨ |X+n| < 2^d*10^32) ∧
      0 < 100*X+125*2^d*2^106 ∧
      (∀ x ∈ [u.1, u.2.1, u.2.2], ∃ Z : ℤ, x = (Z : ℚ)/2^106 ∧ 2^d ∣ Z) ∧
      (∀ x ∈ [v.1, v.2.1, v.2.2], ∃ Z : ℤ, x = (Z : ℚ)/2^106 ∧ 2^d ∣ Z) := by
  obtain ⟨d, le, dx, dn, nextMiss⟩ := r405FactorDepth (m := 12) miss
  have dp : 2^d ∣ P := (pow_dvd_pow (2 : ℤ) (by omega : d ≤ 82)).trans grid
  have bound : |X| < 2^d*10^32 ∨ |X+n| < 2^d*10^32 := by
    by_cases h : 2^(d+1) ∣ X
    · right
      apply r405FactorBound cv hv
      intro both
      exact nextMiss ⟨h, by simpa using dvd_sub both h⟩
    · exact Or.inl (r405FactorBound cu hu h)
  refine ⟨d, le, dx, dn, nextMiss, bound, ?_, r405FactorGrid hu dx dp,
    r405FactorGrid hv (dvd_add dx dn) dp⟩
  have one : (1 : ℤ) ≤ 2^d := one_le_pow₀ (by decide)
  have size : |X| < 2^d*10^32+2^46 := by
    rcases bound with small | small
    · exact small.trans (lt_add_of_pos_right _ (by positivity))
    · calc
        |X| = |X+n-n| := by rw [add_sub_cancel_right]
        _ ≤ |X+n|+|n| := abs_sub _ _
        _ < _ := add_lt_add small (by rwa [abs_of_nonneg np])
  linarith only [one, (abs_lt.mp size).1]

end NumSpec.Edge
