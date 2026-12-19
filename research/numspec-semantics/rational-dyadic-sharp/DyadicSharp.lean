namespace NumSpec.Edge

private theorem sharp_state {q : ℚ} (hq : q.num.natAbs < 10^32) :
    |q| ≤ ((10^32 - 1 : ℕ) : ℚ) := by
  rw [abs_fraction]
  have pos : (1 : ℚ) ≤ q.den := by exact_mod_cast q.den_pos
  exact (div_le_self (Nat.cast_nonneg _) pos).trans
    (Nat.cast_le.mpr (Nat.le_sub_one_of_lt hq))

private theorem sharp_flux {M x y : ℚ} (hx : |x| ≤ M) (hy : |y| ≤ M) :
    |eval x y Paper.localFlux| ≤ 3 * M^2 / 2 := by
  have nonneg := (abs_nonneg x).trans hx
  have squares : |x^2 + y^2| ≤ M^2 + M^2 := by
    apply (abs_add_le _ _).trans
    rw [abs_pow, abs_pow]
    exact add_le_add (pow_le_pow_left₀ (abs_nonneg _) hx _)
      (pow_le_pow_left₀ (abs_nonneg _) hy _)
  have loss : |max |x| |y| * (y-x)| ≤ M * (M+M) := by
    rw [abs_mul, abs_of_nonneg (le_max_of_le_left (abs_nonneg x))]
    exact mul_le_mul (max_le hx hy) ((abs_sub _ _).trans (add_le_add hy hx))
      (abs_nonneg _) nonneg
  simp only [Paper.localFlux, Paper.rusanov, eval, Rat.cast_id]
  apply (abs_sub _ _).trans
  rw [abs_mul, abs_mul (1/2 : ℚ), abs_of_nonneg (by norm_num : (0 : ℚ) ≤ 1/4),
    abs_of_nonneg (by norm_num : (0 : ℚ) ≤ 1/2)]
  exact (add_le_add (mul_le_mul_of_nonneg_left squares (by norm_num : (0 : ℚ) ≤ 1/4))
    (mul_le_mul_of_nonneg_left loss (by norm_num : (0 : ℚ) ≤ 1/2))).trans_eq (by ring)

private theorem sharp_scaled {x : ℚ} {n : ℤ} {k C : ℕ}
    (repr : x * 2^k = n) (size : |x| ≤ C) : n.natAbs ≤ C * 2^k := by
  have bound : (n.natAbs : ℚ) ≤ C * 2^k := by
    rw [Nat.cast_natAbs, Int.cast_abs, ← repr, abs_mul,
      abs_of_pos (pow_pos (by decide : (0 : ℚ) < 2) k)]
    exact mul_le_mul_of_nonneg_right size (by positivity)
  exact_mod_cast bound

/-- Keep the reduced step denominator so the product numerator uses only r.num. -/
private theorem sharp_finish {p : ℕ} (hp : 538 ≤ p) {r b d : ℚ}
    (hr : CompactDyadicStep r) (center : DyadicBound 106 107 b)
    (diff : DyadicBound 214 216 d)
    (hb : |b| ≤ ((10^32 - 1 : ℕ) : ℚ)) (hd : |d| ≤ 3 * ((10^32 - 1 : ℕ) : ℚ)^2) :
    RN p (r*d) = r*d ∧ RN p (b - r*d) = b - r*d := by
  let M : ℕ := 10^32 - 1
  obtain ⟨k, hk⟩ := hr.2.2
  have small : 2^k < (2 : ℕ)^110 := hk ▸ hr.2.1.trans (by decide : 10^33 < 2^110)
  have hk' : k < 110 := (pow_lt_pow_iff_right₀ (by decide : 1 < 2)).mp small
  have step := (eq_div_iff (by exact_mod_cast r.den_ne_zero)).mp (Rat.num_div_den r).symm
  rw [hk, Nat.cast_pow, Nat.cast_ofNat] at step
  let j := 214 + k
  obtain ⟨m, hm⟩ := diff.2
  obtain ⟨B, hB⟩ := (center.widen (show 106 ≤ j by unfold j; omega) le_rfl).2
  let a := r.num * m
  have ha : r*d * 2^j = (a : ℚ) := by
    unfold j a
    rw [pow_add, mul_comm ((2 : ℚ)^214), mul_mul_mul_comm, step, hm, Int.cast_mul]
  have mb := sharp_scaled (C := 3 * M^2) hm (by exact_mod_cast hd)
  have ab : a.natAbs ≤ (10^33 - 1) * (3 * M^2 * 2^214) := by
    rw [show a = r.num * m from rfl, Int.natAbs_mul]
    exact Nat.mul_le_mul (Nat.le_sub_one_of_lt hr.1) mb
  have hj : j ≤ 323 := by unfold j; omega
  have scale := Nat.pow_le_pow_right (by decide : 0 < 2) hj
  have Bb := (sharp_scaled hB hb).trans (Nat.mul_le_mul_left M scale)
  have total : B.natAbs + a.natAbs < 2^p := by
    apply (Nat.add_le_add Bb ab).trans_lt
    apply lt_of_lt_of_le _ (Nat.pow_le_pow_right (by decide) hp)
    decide +kernel
  have fixed (x : ℚ) (n : ℤ) (repr : x * 2^j = n) (bound : n.natAbs < 2^p) :
      RN p x = x := by
    rw [(eq_div_iff (by positivity : (2 : ℚ)^j ≠ 0)).mpr repr]
    exact RN_fixed_scaled_int (by omega) n j bound
  exact ⟨fixed _ a ha ((Nat.le_add_left _ _).trans_lt total),
    fixed _ (B-a) (by rw [sub_mul, hB, ha, Int.cast_sub])
      ((Int.natAbs_sub_le _ _).trans_lt total)⟩

/-- Sharp for uniform equality of updates, without any checker guards. -/
theorem compactDyadic_update_iff (p : ℕ) :
    (∀ (r : ℚ) (u : Triple ℚ), CompactDyadicStep r → CompactDyadicStates u →
      HRounded p Paper.localFlux r u = H Paper.localFlux r u) ↔ 538 ≤ p := by
  constructor
  · intro all
    by_contra! low
    obtain ⟨states, num, den, step, ha, hb, hc⟩ := dyadicLower_fields
    apply dyadicLower_ne low (all _ _ ⟨num, den, 0, step⟩ ⟨states, ?_⟩)
    intro q hq
    simp only [List.mem_cons, List.not_mem_nil, or_false] at hq
    rcases hq with rfl | rfl | rfl
    · exact ⟨106, ha⟩
    · exact ⟨0, hb⟩
    · exact ⟨0, hc⟩
  · intro hp r u hr hu
    have fixed := RN_fixed_scaled_int (p := p) (by omega)
    obtain ⟨a, b, c⟩ := dyadic_state_bounds hu
    obtain ⟨right, fr⟩ := dyadic_localFlux p fixed (by omega) b c
    obtain ⟨left, fl⟩ := dyadic_localFlux p fixed (by omega) a b
    have diff := fr.sub fl
    have ha := sharp_state (hu.1 u.1 (by simp)).1
    have hb := sharp_state (hu.1 u.2.1 (by simp)).1
    have hc := sharp_state (hu.1 u.2.2 (by simp)).1
    have size := (abs_sub _ _).trans (add_le_add (sharp_flux hb hc) (sharp_flux ha hb))
    obtain ⟨change, result⟩ := sharp_finish hp hr b diff hb (size.trans_eq (by ring))
    simp only [HRounded, H, right, left, diff.round fixed (by omega), change, result]

theorem compactDyadic_verdict {p : ℕ} (hp : 538 ≤ p) (c : ℚ) {w : Witness}
    (hw : CompactDyadicWitness w) :
    checkRounded p ⟨Paper.localFlux, c⟩ w = check ⟨Paper.localFlux, c⟩ w := by
  have update := (compactDyadic_update_iff p).mpr hp w.lam
  simp only [checkRounded, check, update w.u hw.1 hw.2.1, update w.v hw.1 hw.2.2]

theorem compactDyadic_sound {p : ℕ} (hp : 538 ≤ p) (c : ℚ) {w : Witness}
    (hw : CompactDyadicWitness w) (hit : checkRounded p ⟨Paper.localFlux, c⟩ w = true) :
    ¬ (Claim.mk Paper.localFlux c).holds := by
  rw [compactDyadic_verdict hp c hw] at hit
  exact sound _ w hit

end NumSpec.Edge
