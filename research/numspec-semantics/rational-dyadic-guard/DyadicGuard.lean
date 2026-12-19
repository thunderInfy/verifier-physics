namespace NumSpec.Edge

private theorem guard_widen {r c C : ℚ} {u : Triple ℚ}
    (box : inBox r c u) (h : c ≤ C) : inBox r C u :=
  ⟨box.1.trans h, box.2.1.trans h, box.2.2.trans h⟩

/-- Vary only the two neighbors. At either endpoint both speeds equal S. -/
private theorem guard_range {r a b d S : ℚ} (pos : 0 < r) (small : r*S ≤ 1/2)
    (ha : |a| ≤ S) (hb : |b| ≤ S) (hd : |d| ≤ S) :
    |H Paper.localFlux r (a,b,d)| ≤ S := by
  have compare {x y z t : ℚ} (hx : x ≤ y) (hz : z ≤ t) :
      H Paper.localFlux r (x,b,z) ≤ H Paper.localFlux r (y,b,t) :=
    sub_le_sub_left (mul_le_mul_of_nonneg_left
      (sub_le_sub (local_anti b hz) (local_mono b hx)) pos.le) b
  have endpoint (z : ℚ) (hz : |z| = S) :
      H Paper.localFlux r (z,b,z) = b + r*S*(z-b) := by
    simp only [H, local_formula, speed, hz, max_eq_left hb, max_eq_right hb]
    ring
  have nonneg := (abs_nonneg b).trans hb
  have weight : 0 ≤ 1 - r*S := by linarith
  obtain ⟨al, au⟩ := abs_le.mp ha
  obtain ⟨bl, bu⟩ := abs_le.mp hb
  obtain ⟨dl, du⟩ := abs_le.mp hd
  refine abs_le.mpr ⟨le_trans ?_ (compare al dl), le_trans (compare au du) ?_⟩
  · rw [endpoint (-S) (by rw [abs_neg, abs_of_nonneg nonneg])]
    linarith only [mul_nonneg weight (sub_nonneg.mpr bl)]
  · rw [endpoint S (abs_of_nonneg nonneg)]
    linarith only [mul_nonneg weight (sub_nonneg.mpr bu)]

private theorem guard_sizes {r : ℚ} {u : Triple ℚ} (hu : CompactDyadicStates u)
    (pos : 0 < r) (box : inBox r (1/2) u) :
    |r * (eval u.2.1 u.2.2 Paper.localFlux - eval u.1 u.2.1 Paper.localFlux)| < 2^107 ∧
    |H Paper.localFlux r u| < 2^107 := by
  let S := max |u.1| (max |u.2.1| |u.2.2|)
  have ha : |u.1| ≤ S := le_max_left _ _
  have hb : |u.2.1| ≤ S := le_max_of_le_right (le_max_left _ _)
  have hd : |u.2.2| ≤ S := le_max_of_le_right (le_max_right _ _)
  have nonneg := (abs_nonneg _).trans ha
  have bound : S ≤ ((10^32 - 1 : ℕ) : ℚ) :=
    max_le (sharp_state (hu.1 _ (by simp)).1)
      (max_le (sharp_state (hu.1 _ (by simp)).1) (sharp_state (hu.1 _ (by simp)).1))
  have small : r*S ≤ 1/2 := by
    unfold S
    rw [mul_max_of_nonneg _ _ pos.le, mul_max_of_nonneg _ _ pos.le]
    exact max_le box.1 (max_le box.2.1 box.2.2)
  have fits : 3*S/2 < 2^107 := by
    apply lt_of_le_of_lt (div_le_div_of_nonneg_right
      (mul_le_mul_of_nonneg_left bound (by decide : (0 : ℚ) ≤ 3)) (by decide : (0 : ℚ) ≤ 2))
    decide +kernel
  constructor
  · have diff := (abs_sub _ _).trans (add_le_add (sharp_flux hb hd) (sharp_flux ha hb))
    rw [abs_mul, abs_of_pos pos]
    apply (mul_le_mul_of_nonneg_left diff pos.le).trans_lt
    apply lt_of_le_of_lt _ fits
    linarith only [mul_le_mul_of_nonneg_right small nonneg]
  · exact (guard_range pos small ha hb hd).trans_lt (by linarith only [nonneg, fits])

theorem compactDyadic_guarded_update {p : ℕ} (hp : 430 ≤ p) {r : ℚ} {u : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u)
    (pos : 0 < r) (box : inBox r (1/2) u) :
    HRounded p Paper.localFlux r u = H Paper.localFlux r u := by
  have fixed := RN_fixed_scaled_int (p := p) (by omega)
  obtain ⟨a, b, d⟩ := dyadic_state_bounds hu
  obtain ⟨right, fr⟩ := dyadic_localFlux p fixed (by omega) b d
  obtain ⟨left, fl⟩ := dyadic_localFlux p fixed (by omega) a b
  have diff := fr.sub fl
  obtain ⟨hc, hh⟩ := guard_sizes hu pos box
  have change : DyadicBound 323 107 _ := ⟨hc, ((dyadic_step_bound hr).mul diff).2⟩
  have result : DyadicBound 323 107 (H Paper.localFlux r u) :=
    ⟨hh, ((b.widen (by decide : 106 ≤ 323) le_rfl).sub change).2⟩
  unfold H at result
  simp only [HRounded, H, right, left, diff.round fixed hp, change.round fixed hp,
    result.round fixed hp]

def dyadicGuardStep : ℚ := 1 / 2^109

def dyadicGuardTriple : Triple ℚ :=
  let M : ℚ := 10^32 - 1
  (M, M, -1 / 2^106)

theorem dyadicGuard_fields :
    CompactStates dyadicGuardTriple ∧ dyadicGuardStep.num.natAbs < 10^33 ∧
    dyadicGuardStep.den < 10^33 ∧ dyadicGuardStep.den = 2^109 ∧
    dyadicGuardTriple.1.den = 1 ∧ dyadicGuardTriple.2.1.den = 1 ∧
    dyadicGuardTriple.2.2.den = 2^106 ∧ 0 < dyadicGuardStep ∧
    inBox dyadicGuardStep (1/3) dyadicGuardTriple := by
  decide +kernel

theorem dyadicGuard_exact :
    let q := H Paper.localFlux dyadicGuardStep dyadicGuardTriple
    q.den = 2^323 ∧ q.num % 2 = 1 ∧ 2^429 < q.num ∧ q.num < 2^430 := by
  decide +kernel

/-- The last rounding alone excludes this in-box update, even at precision zero. -/
theorem dyadicGuard_ne {p : ℕ} (hp : p < 430) :
    HRounded p Paper.localFlux dyadicGuardStep dyadicGuardTriple ≠
    H Paper.localFlux dyadicGuardStep dyadicGuardTriple := by
  let q := H Paper.localFlux dyadicGuardStep dyadicGuardTriple
  obtain ⟨hd, odd, large, _⟩ := dyadicGuard_exact
  suffices ∀ t, RN p t ≠ q by exact this _
  intro t he
  obtain ⟨i, k, hi, hrepr⟩ := dyadicLower_index p t
  have hpow : (2 : ℤ)^p ≤ 2^429 := pow_le_pow_right₀ (by norm_num) (by omega)
  have lt : |i| < |q.num| := ((hi.trans hpow).trans_lt large).trans_le (le_abs_self _)
  apply dyadicLower_shift (j := k + 323) lt odd
  calc
    (i : ℚ) * 2^(k + 323) = i * 2^k * (2 : ℚ)^323 := by
      rw [zpow_add₀ (by norm_num : (2 : ℚ) ≠ 0), ← mul_assoc]
      rfl
    _ = q * q.den := by rw [← hrepr, he, hd, Nat.cast_pow, Nat.cast_ofNat]
    _ = q.num := (eq_div_iff (by exact_mod_cast q.den_ne_zero)).mp (Rat.num_div_den q).symm

theorem compactDyadic_guarded_iff (p : ℕ) {c : ℚ} (lo : 1/3 ≤ c) (hi : c ≤ 1/2) :
    (∀ (r : ℚ) (u : Triple ℚ), CompactDyadicStep r → CompactDyadicStates u →
      0 < r → inBox r c u → HRounded p Paper.localFlux r u = H Paper.localFlux r u) ↔
    430 ≤ p := by
  constructor
  · intro all
    by_contra! low
    obtain ⟨states, num, den, step, ha, hb, hd, pos, box⟩ := dyadicGuard_fields
    apply dyadicGuard_ne low
      (all _ _ ⟨num, den, 109, step⟩ ⟨states, ?_⟩ pos (guard_widen box lo))
    intro q hq
    simp only [List.mem_cons, List.not_mem_nil, or_false] at hq
    rcases hq with rfl | rfl | rfl
    · exact ⟨0, ha⟩
    · exact ⟨0, hb⟩
    · exact ⟨106, hd⟩
  · intro hp r u hr hu pos box
    exact compactDyadic_guarded_update hp hr hu pos (guard_widen box hi)

theorem compactDyadic_guarded_verdict {p : ℕ} (hp : 430 ≤ p) {c : ℚ} (hi : c ≤ 1/2)
    {w : Witness} (hw : CompactDyadicWitness w) :
    checkRounded p ⟨Paper.localFlux, c⟩ w = check ⟨Paper.localFlux, c⟩ w := by
  apply Bool.eq_iff_iff.mpr
  simp only [checkRounded, check, decide_eq_true_iff]
  refine and_congr_right fun pos => and_congr_right fun bu =>
    and_congr_right fun bv => and_congr_right fun _ => ?_
  rw [compactDyadic_guarded_update hp hw.1 hw.2.1 pos (guard_widen bu hi),
    compactDyadic_guarded_update hp hw.1 hw.2.2 pos (guard_widen bv hi)]

end NumSpec.Edge
