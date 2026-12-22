namespace NumSpec.Edge

/-- The first value above 3/7 admitted by the proposal field limits. -/
def firstAboveThreeSevenths : ℚ :=
  42857142857142857142857142857140 / 99999999999999999999999999999993

theorem firstAboveThreeSevenths_unpacked :
    unpackProposal (proposalBytes firstAboveThreeSevenths) = some firstAboveThreeSevenths := by
  apply unpackProposal_proposalBytes <;> decide +kernel

theorem firstAboveThreeSevenths_table :
    localTable firstAboveThreeSevenths = some (12, 31) := by
  decide +kernel

private theorem firstAboveThreeSevenths_le_half : firstAboveThreeSevenths ≤ 1/2 := by
  decide +kernel

theorem firstAboveThreeSevenths_isLeast :
    IsLeast {c : ℚ | 3/7 < c ∧ ∃ arg, unpackProposal arg = some c} firstAboveThreeSevenths := by
  refine ⟨⟨by decide +kernel, _, firstAboveThreeSevenths_unpacked⟩, ?_⟩
  rintro c ⟨above, arg, decoded⟩
  refine le_trans ?_ (firstLegal_le decoded above fixed12_ok.1)
  decide +kernel

-- At depth 12 there are four magnitudes and six strictly increasing speed pairs.
private def shortSpeeds : List ℚ := [0, 1/3, 1/2, 1]

private theorem shortSpeed_mem {x z : ℚ} (hx : x ∈ levels 12) (hz : z ∈ levels 12) :
    speed x z ∈ shortSpeeds := by
  have cover : ∀ a ∈ levels 12, |a| ∈ shortSpeeds := by decide +kernel
  unfold speed
  rcases le_total |x| |z| with h | h
  · rw [max_eq_right h]
    exact cover z hz
  · rw [max_eq_left h]
    exact cover x hx

private theorem shortSpeed_pair :
    ∀ s ∈ shortSpeeds, ∀ t ∈ shortSpeeds, s < t → t < 2 * s → s = 1/3 ∧ t = 1/2 := by
  decide +kernel

-- A strict drop forces the correction term to exceed the entire base increment.
private theorem shortSpeed_force {r c d s t e : ℚ}
    (hr : 0 < r) (hc : c ≤ 1/2) (hd : 0 ≤ d)
    (hs : s ∈ shortSpeeds) (ht : t ∈ shortSpeeds)
    (hst : s ≤ t) (ht0 : 0 ≤ t) (box : r * t ≤ c)
    (lip : t - s ≤ d) (small : e ≤ 2 * s)
    (bad : d < r * (t * d + (t - s) * e)) :
    6/7 < r ∧ r ≤ 2 * c ∧ s < e := by
  have jump : t * d < (t - s) * e := by
    apply lt_of_not_ge
    intro low
    have twice : d < r * (t * d + t * d) :=
      bad.trans_le (mul_le_mul_of_nonneg_left (add_le_add le_rfl low) hr.le)
    rw [mul_add, ← mul_assoc] at twice
    linarith only [twice, mul_le_mul_of_nonneg_right (box.trans hc) hd]
  have ste : s < t := hst.lt_of_ne fun eq => by
    rw [eq, sub_self, zero_mul] at jump
    exact jump.not_ge (mul_nonneg ht0 hd)
  have te : t < e := by
    apply lt_of_not_ge
    intro low
    have h := (mul_le_mul_of_nonneg_left low (sub_nonneg.mpr hst)).trans
      (mul_le_mul_of_nonneg_right lip ht0)
    rw [mul_comm d t] at h
    exact jump.not_ge h
  have cap := mul_le_mul lip small (ht0.trans te.le) hd
  have scale : 1 < r * (t + 2 * s) := by
    refine lt_of_mul_lt_mul_right ?_ hd
    rw [one_mul, mul_assoc, add_mul, mul_comm (2 * s) d]
    exact bad.trans_le (mul_le_mul_of_nonneg_left (add_le_add le_rfl cap) hr.le)
  obtain ⟨rfl, rfl⟩ := shortSpeed_pair s hs t ht ste (te.trans_le small)
  exact ⟨by linarith only [scale], by linarith only [box], ste.trans te⟩

-- Orient the two speeds so that the smaller one bounds both terms of e.
private theorem shortSpeed_side {r c p q z : ℚ}
    (hr : 0 < r) (hc : c ≤ 1/2) (hp : p ∈ levels 12) (hq : q ∈ levels 12)
    (hz : z ∈ levels 12) (pq : p ≤ q)
    (bp : r * |p| ≤ c) (bq : r * |q| ≤ c) (bz : r * |z| ≤ c)
    (bad : q - p < r * (threeG q z - threeG p z)) :
    6/7 < r ∧ r ≤ 2 * c ∧ (q < 0 ∨ z < 0) := by
  have box {x : ℚ} (bx : r * |x| ≤ c) : r * speed x z ≤ c := by
    rw [speed, mul_max_of_nonneg _ _ hr.le]
    exact max_le bx bz
  have lip (x y : ℚ) : speed x z - speed y z ≤ |x - y| :=
    (max_sub_max_le_max |x| |z| |y| |z|).trans
      (max_le (abs_sub_abs_le_abs_sub x y) ((sub_self _).le.trans (abs_nonneg _)))
  have hd := sub_nonneg.mpr pq
  have sp := shortSpeed_mem hp hz
  have sq := shortSpeed_mem hq hz
  change q - p < r * (speed q z * (q - z) - speed p z * (p - z)) at bad
  rcases le_total (speed p z) (speed q z) with h | h
  · have diff := lip q p
    rw [abs_of_nonneg hd] at diff
    have pp := abs_le.mp (show |p| ≤ speed p z from le_max_left _ _)
    have pz := abs_le.mp (show |z| ≤ speed p z from le_max_right _ _)
    have eq : speed q z * (q - z) - speed p z * (p - z) =
        speed q z * (q - p) + (speed q z - speed p z) * (p - z) := by ring
    rw [eq] at bad
    obtain ⟨lo, hi, sign⟩ := shortSpeed_force hr hc hd sp sq h
      ((abs_nonneg q).trans (le_max_left _ _)) (box bq) diff
      (show p - z ≤ 2 * speed p z by linarith only [pp.2, pz.1]) bad
    exact ⟨lo, hi, Or.inr (by linarith only [sign, pp.2])⟩
  · have diff := lip p q
    rw [abs_sub_comm p q, abs_of_nonneg hd] at diff
    have qq := abs_le.mp (show |q| ≤ speed q z from le_max_left _ _)
    have qz := abs_le.mp (show |z| ≤ speed q z from le_max_right _ _)
    have eq : speed q z * (q - z) - speed p z * (p - z) =
        speed p z * (q - p) + (speed p z - speed q z) * (z - q) := by ring
    rw [eq] at bad
    obtain ⟨lo, hi, sign⟩ := shortSpeed_force hr hc hd sq sp h
      ((abs_nonneg p).trans (le_max_left _ _)) (box bp) diff
      (show z - q ≤ 2 * speed q z by linarith only [qz.2, qq.1]) bad
    exact ⟨lo, hi, Or.inl (by linarith only [sign, qz.2])⟩

private def hasNegative (t : Triple ℚ) : Prop :=
  t.1 < 0 ∨ t.2.1 < 0 ∨ t.2.2 < 0

private theorem shortSpeed_reduction {c : ℚ} {w : Witness} (hc : c ≤ 1/2)
    (ok : check ⟨Paper.localFlux, c⟩ w = true) (depth : witnessDepth w ≤ 12) :
    6/7 < w.lam ∧ w.lam ≤ 2 * c ∧ hasNegative w.u ∧ hasNegative w.v := by
  obtain ⟨hu, hv⟩ := (witnessDepth_le_iff w 12).mp depth
  rcases w with ⟨r, ⟨a, p, b⟩, ⟨A, q, B⟩⟩
  obtain ⟨_, hp, _⟩ := hu
  obtain ⟨hA, hq, hB⟩ := hv
  simp only [check, decide_eq_true_eq, inBox, ordered] at ok
  obtain ⟨hr, ⟨_, bp, _⟩, ⟨bA, bq, bB⟩, ⟨oa, pq, ob⟩, drop⟩ := ok
  -- Move both outer coordinates first. The center alone must still give a drop.
  have move : H Paper.localFlux r (a, p, b) ≤ H Paper.localFlux r (A, p, B) :=
    sub_le_sub_left (mul_le_mul_of_nonneg_left
      (sub_le_sub (local_anti _ ob) (local_mono _ oa)) hr.le) _
  have fall : H Paper.localFlux r (A, q, B) < H Paper.localFlux r (A, p, B) :=
    drop.trans_le move
  rw [← sub_neg, center_change] at fall
  have side : 6/7 < r ∧ r ≤ 2 * c ∧ (A < 0 ∨ q < 0 ∨ B < 0) := by
    rcases lt_or_ge (q - p) (r * (threeG q A - threeG p A)) with left | left
    · obtain ⟨lo, hi, sign⟩ := shortSpeed_side hr hc hp hq hA pq bp bq bA left
      exact ⟨lo, hi, sign.elim (fun h => Or.inr (Or.inl h)) Or.inl⟩
    · have right : q - p < r * (threeG q B - threeG p B) := by linarith only [fall, left]
      obtain ⟨lo, hi, sign⟩ := shortSpeed_side hr hc hp hq hB pq bp bq bB right
      exact ⟨lo, hi, Or.inr sign⟩
  obtain ⟨lo, hi, neg⟩ := side
  refine ⟨lo, hi, ?_, neg⟩
  change a < 0 ∨ p < 0 ∨ b < 0
  rcases neg with h | h | h
  · exact Or.inl (oa.trans_lt h)
  · exact Or.inr (Or.inl (pq.trans_lt h))
  · exact Or.inr (Or.inr (ob.trans_lt h))

-- With B the proposal denominator, the cross products give
-- B ≤ B * (7 * n - 6 * d) ≤ 2 * d. Both fields exceed the 31-digit limit.
private theorem stepFieldBounds_of_cross {n d : ℕ} (lo : 6 * d < n * 7)
    (hi : n * 99999999999999999999999999999993 ≤ 85714285714285714285714285714280 * d) :
    10^31 ≤ n ∧ 10^31 ≤ d := by
  omega

private theorem stepFieldBounds {r : ℚ}
    (lo : 6/7 < r) (hi : r ≤ 2 * firstAboveThreeSevenths) :
    10^31 ≤ r.num.natAbs ∧ 10^31 ≤ r.den := by
  have pos : 0 < r := lt_trans (by norm_num : (0 : ℚ) < 6/7) lo
  have repr := abs_fraction r
  rw [abs_of_pos pos] at repr
  have hd : 0 < (r.den : ℚ) := by exact_mod_cast r.pos
  have upper : r ≤ 85714285714285714285714285714280 / 99999999999999999999999999999993 :=
    hi.trans (by decide +kernel)
  rw [repr, div_lt_div_iff₀ (by decide : (0 : ℚ) < 7) hd] at lo
  have hB : (0 : ℚ) < 99999999999999999999999999999993 := by decide +kernel
  rw [repr, div_le_div_iff₀ hd hB] at upper
  apply stepFieldBounds_of_cross
  · exact_mod_cast lo
  · exact_mod_cast upper

/-- Each step field needs at least 32 decimal digits at this proposal and depth. -/
theorem firstAboveThreeSevenths_step_digits {w : Witness}
    (ok : check ⟨Paper.localFlux, firstAboveThreeSevenths⟩ w = true)
    (depth : witnessDepth w ≤ 12) :
    32 ≤ (Nat.toDigits 10 w.lam.num.natAbs).length ∧
    32 ≤ (Nat.toDigits 10 w.lam.den).length := by
  obtain ⟨lo, hi, _⟩ := shortSpeed_reduction firstAboveThreeSevenths_le_half ok depth
  obtain ⟨hn, hd⟩ := stepFieldBounds lo hi
  have digits {n : ℕ} (h : 10^31 ≤ n) : 32 ≤ (Nat.toDigits 10 n).length := by
    have tooShort := Nat.length_toDigits_le_iff (n := n) (by decide : 1 < 10)
      (by decide : 0 < 31)
    change 31 < (Nat.toDigits 10 n).length
    exact Nat.lt_of_not_ge fun small => h.not_gt (tooShort.mp small)
  exact ⟨digits hn, digits hd⟩

private theorem ratChars_min (x : ℚ) :
    5 ≤ (ratChars x).length ∧ (x < 0 → 6 ≤ (ratChars x).length) := by
  have num : 0 < (Nat.toDigits 10 x.num.natAbs).length := Nat.length_toDigits_pos
  have den : 0 < (Nat.toDigits 10 x.den).length := Nat.length_toDigits_pos
  constructor
  · unfold ratChars
    split <;> simp only [List.length_append, List.length_cons, List.length_nil] <;> omega
  · intro neg
    have sign : x.num < 0 := lt_of_not_ge fun h => neg.not_ge (Rat.num_nonneg.mp h)
    simp only [ratChars, if_pos sign, List.length_append, List.length_cons, List.length_nil]
    omega

private theorem tripleChars_min {t : Triple ℚ} (neg : hasNegative t) :
    20 ≤ (tripleChars t).length := by
  obtain ⟨a, aNeg⟩ := ratChars_min t.1
  obtain ⟨b, bNeg⟩ := ratChars_min t.2.1
  obtain ⟨d, dNeg⟩ := ratChars_min t.2.2
  simp only [tripleChars, List.length_append, List.length_cons, List.length_nil]
  rcases neg with h | h | h
  · have := aNeg h
    omega
  · have := bNeg h
    omega
  · have := dNeg h
    omega

private theorem firstAboveThreeSevenths_length {w : Witness}
    (ok : check ⟨Paper.localFlux, firstAboveThreeSevenths⟩ w = true)
    (depth : witnessDepth w ≤ 12) : 115 ≤ (certificateBytes 12 w).length := by
  obtain ⟨hn, hd⟩ := firstAboveThreeSevenths_step_digits ok depth
  have ratio : 67 ≤ (ratChars w.lam).length := by
    unfold ratChars
    split <;> simp only [List.length_append, List.length_cons, List.length_nil] <;> omega
  obtain ⟨_, _, negU, negV⟩ := shortSpeed_reduction firstAboveThreeSevenths_le_half ok depth
  have u := tripleChars_min negU
  have v := tripleChars_min negV
  -- The depth, outer brackets, three commas and final LF contribute eight bytes.
  have width : (Nat.toDigits 10 12).length = 2 := by decide +kernel
  simp only [certificateBytes, List.length_map, List.length_append, List.length_cons,
    List.length_nil, width]
  omega

/-- Every accepted submission at the first proposal above 3/7 uses at least 115 bytes,
including the final LF. -/
theorem replayPair_firstAboveThreeSevenths_lower {arg file : List ℕ} {N k : ℕ}
    (ok : replayPair arg file = some (firstAboveThreeSevenths, N, true, k)) :
    115 ≤ file.length := by
  obtain ⟨_, row, _, w, cert, _, checked, depth⟩ :=
    (replayPair_file_table_iff _ _ _ _ _).mp ok
  obtain ⟨rfl, rfl⟩ := Prod.mk.inj (Option.some.inj
    (row.symm.trans firstAboveThreeSevenths_table))
  rw [(unpackCertificate_iff _ _ _).mp cert]
  exact firstAboveThreeSevenths_length checked depth.le

/-- The least uniform certificate budget for decoded table hits, in bytes including LF. -/
theorem replayPair_file_budget_isLeast :
    IsLeast {m : ℕ | ∀ (arg : List ℕ) (c : ℚ) (N k : ℕ),
      unpackProposal arg = some c → localTable c = some (N, k) →
      ∃ file : List ℕ, file.length ≤ m ∧ replayPair arg file = some (c, N, true, k)} 115 := by
  constructor
  · intro arg c N k decoded row
    exact ⟨fixedFile N, replayPair_fixedFile_bound arg c N k decoded row⟩
  · intro m budget
    obtain ⟨file, size, ok⟩ := budget (proposalBytes firstAboveThreeSevenths)
      firstAboveThreeSevenths 12 31 firstAboveThreeSevenths_unpacked firstAboveThreeSevenths_table
    exact (replayPair_firstAboveThreeSevenths_lower ok).trans size

end NumSpec.Edge
