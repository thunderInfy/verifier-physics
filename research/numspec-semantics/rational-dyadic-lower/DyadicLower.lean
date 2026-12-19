namespace NumSpec.Edge

def dyadicLowerStep : ℚ := 10^33 - 1

def dyadicLowerTriple : Triple ℚ :=
  let M : ℚ := 10^32 - 1
  (-1 / 2^106, M, -M)

theorem dyadicLower_fields :
    CompactStates dyadicLowerTriple ∧ dyadicLowerStep.num.natAbs < 10^33 ∧
    dyadicLowerStep.den < 10^33 ∧ dyadicLowerStep.den = 1 ∧
    dyadicLowerTriple.1.den = 2^106 ∧ dyadicLowerTriple.2.1.den = 1 ∧
    dyadicLowerTriple.2.2.den = 1 := by
  decide +kernel

theorem dyadicLower_exact :
    let q := H Paper.localFlux dyadicLowerStep dyadicLowerTriple
    q.den = 2^214 ∧ q.num < 0 ∧ q.num % 2 = 1 ∧ 2^537 < |q.num| ∧ |q.num| < 2^538 := by
  decide +kernel

/-- A carry can produce index 2^p, even at precision zero. -/
private theorem dyadicLower_index (p : ℕ) (t : ℚ) :
    ∃ i k : ℤ, |i| ≤ 2^p ∧ RN p t = (i : ℚ) * 2^k := by
  by_cases ht : t = 0
  · exact ⟨0, 0, by simp, by simp [RN, ht]⟩
  let k := binaryExponent t + 1 - (p : ℤ)
  let h := (2 : ℚ)^k
  have two : (0 : ℚ) < 2 := by norm_num
  have hh : 0 < h := zpow_pos two k
  have scaled : |t / h| < (2 : ℚ)^p := by
    rw [abs_div, abs_of_pos hh, div_lt_iff₀ hh]
    unfold h k
    rw [← zpow_natCast, ← zpow_add₀ two.ne', add_sub_cancel]
    exact (binaryExponent_bounds t ht).2
  let i := nearestEvenInt (t / h)
  refine ⟨i, k, ?_, by rw [RN, if_neg ht]⟩
  have dist : |t / h - (i : ℚ)| ≤ 1/2 :=
    (nearestEvenInt_spec _).elim le_of_lt (fun he => he.1.le)
  have strict : |(i : ℚ)| < (2 : ℚ)^p + 1 := by
    calc
      _ = |t / h - (t / h - (i : ℚ))| := by rw [sub_sub_cancel]
      _ ≤ |t / h| + |t / h - (i : ℚ)| := abs_sub _ _
      _ < _ := add_lt_add scaled (dist.trans_lt (by norm_num))
  have bound : |i| < (2 : ℤ)^p + 1 := by exact_mod_cast strict
  omega

/-- After clearing a dyadic denominator, a positive shift forces evenness. -/
private theorem dyadicLower_shift {i n j : ℤ} (hi : |i| < |n|) (hn : n % 2 = 1) :
    (i : ℚ) * 2^j ≠ (n : ℚ) := by
  intro he
  have two : (1 : ℚ) < 2 := by norm_num
  rcases le_or_gt j 0 with hj | hj
  · have small : (2 : ℚ)^j ≤ 1 := by
      simpa using zpow_le_zpow_right₀ two.le hj
    have lt : |(i : ℚ)| < |(n : ℚ)| := by exact_mod_cast hi
    apply lt.not_ge
    rw [← he, abs_mul, abs_of_pos (zpow_pos (by norm_num : (0 : ℚ) < 2) j)]
    exact mul_le_of_le_one_right (abs_nonneg _) small
  · let a := (j - 1).toNat
    have ha : j = (a : ℤ) + 1 := by
      unfold a
      omega
    rw [ha, zpow_add_one₀ (by norm_num : (2 : ℚ) ≠ 0),
      zpow_natCast, ← mul_assoc] at he
    have even : i * 2^a * 2 = n := by exact_mod_cast he
    omega

private theorem dyadicLower_RN_ne {p : ℕ} (hp : p < 538) (t q : ℚ)
    (hd : q.den = 2^214) (odd : q.num % 2 = 1) (large : 2^537 < |q.num|) :
    RN p t ≠ q := by
  obtain ⟨i, k, hi, hrepr⟩ := dyadicLower_index p t
  have hpow : (2 : ℤ)^p ≤ 2^537 := pow_le_pow_right₀ (by norm_num) (by omega)
  intro he
  apply dyadicLower_shift (j := k + 214) ((hi.trans hpow).trans_lt large) odd
  calc
    (i : ℚ) * 2^(k + 214) = i * 2^k * (2 : ℚ)^214 := by
      rw [zpow_add₀ (by norm_num : (2 : ℚ) ≠ 0), ← mul_assoc]
      rfl
    _ = q * q.den := by rw [← hrepr, he, hd, Nat.cast_pow, Nat.cast_ofNat]
    _ = q.num := (eq_div_iff (by exact_mod_cast q.den_ne_zero)).mp (Rat.num_div_den q).symm

/-- The last rounding alone excludes the exact local update below 538 bits. -/
theorem dyadicLower_ne {p : ℕ} (hp : p < 538) :
    HRounded p Paper.localFlux dyadicLowerStep dyadicLowerTriple ≠
    H Paper.localFlux dyadicLowerStep dyadicLowerTriple := by
  obtain ⟨hd, _, odd, large, _⟩ := dyadicLower_exact
  unfold HRounded
  exact dyadicLower_RN_ne hp _ _ hd odd large

end NumSpec.Edge
