
namespace NumSpec.Edge

-- The columns (p,q) and (P,B) have determinant of magnitude one.
-- Their sum already reaches the first excluded field size.
private abbrev NextGuard (t : ℚ) (p q P B : ℤ) : Prop :=
  t = (p : ℚ) / q ∧ 0 ≤ p ∧ 0 < q ∧ 0 < P ∧ 0 < B ∧
    q * P - p * B = 1 ∧ (10^32 ≤ P + p ∨ 10^32 ≤ B + q)

/-- A decoded proposal strictly above the floor must reach the next guard. -/
private theorem firstLegal_le {arg : List ℕ} {c t : ℚ} {p q P B : ℤ}
    (decoded : unpackProposal arg = some c) (above : t < c)
    (nextGuard : NextGuard t p q P B) : (P : ℚ) / B ≤ c := by
  obtain ⟨pos, num, den, _⟩ := (unpackProposal_iff _ _).mp decoded
  obtain ⟨floorEq, hp, hq, hP, hB, det, cap⟩ := nextGuard
  have hn : c.num < (10 : ℤ)^32 := by
    have h : (c.num.natAbs : ℤ) < 10^32 := by exact_mod_cast num
    rwa [Int.natAbs_of_nonneg (Rat.num_nonneg.mpr pos.le)] at h
  have hd : (c.den : ℤ) < 10^32 := by exact_mod_cast den
  have qpos : 0 < (q : ℚ) := by exact_mod_cast hq
  have Bpos : 0 < (B : ℚ) := by exact_mod_cast hB
  have dq : 0 < (c.den : ℚ) := by exact_mod_cast c.pos
  apply le_of_not_gt
  intro below
  rw [floorEq, ← Rat.num_div_den c, div_lt_div_iff₀ qpos dq] at above
  rw [← Rat.num_div_den c, div_lt_div_iff₀ dq Bpos] at below
  have left : 1 ≤ q * c.num - p * c.den := by
    rw [mul_comm q, le_sub_iff_add_le, add_comm, Int.add_one_le_iff]
    exact_mod_cast above
  have right : 1 ≤ P * (c.den : ℤ) - B * c.num := by
    rw [mul_comm B, le_sub_iff_add_le, add_comm, Int.add_one_le_iff]
    exact_mod_cast below
  -- Both coefficients of the proposal in this basis are positive integers.
  have lower (a b : ℤ) (ha : 0 ≤ a) (hb : 0 ≤ b) :
      a + b ≤ a * (q * c.num - p * c.den) + b * (P * c.den - B * c.num) := by
    simpa only [mul_one] using
      add_le_add (mul_le_mul_of_nonneg_left left ha) (mul_le_mul_of_nonneg_left right hb)
  rcases cap with capN | capD
  · apply hn.not_ge
    calc
      (10 : ℤ)^32 ≤ P + p := capN
      _ ≤ P * (q * c.num - p * c.den) + p * (P * c.den - B * c.num) := lower P p hP.le hp
      _ = (q * P - p * B) * c.num := by ring
      _ = c.num := by rw [det, one_mul]
  · apply hd.not_ge
    calc
      (10 : ℤ)^32 ≤ B + q := capD
      _ ≤ B * (q * c.num - p * c.den) + q * (P * c.den - B * c.num) := lower B q hB.le hq.le
      _ = (q * P - p * B) * c.den := by ring
      _ = (c.den : ℤ) := by rw [det, one_mul]

private theorem check_guard_mono {f : Flux} {a b : ℚ} {w : Witness}
    (le : a ≤ b) (ok : check ⟨f, a⟩ w = true) : check ⟨f, b⟩ w = true := by
  have widen {u : Triple ℚ} (h : inBox w.lam a u) : inBox w.lam b u :=
    ⟨h.1.trans le, h.2.1.trans le, h.2.2.trans le⟩
  rw [check, decide_eq_true_eq] at ok ⊢
  obtain ⟨pos, hu, hv, rest⟩ := ok
  exact ⟨pos, widen hu, widen hv, rest⟩

private abbrev FixedLimits (N : ℕ) (w : Witness) : Prop :=
  1 ≤ N ∧ N ≤ 64 ∧ CompactStates w.u ∧ CompactStates w.v ∧
    w.lam.num.natAbs < 10^33 ∧ w.lam.den < 10^33

-- Keep each closed computation in a separate declaration.
private abbrev FixedFacts (t : ℚ) (N : ℕ) (w : Witness) (p q P B : ℤ) : Prop :=
  NextGuard t p q P B ∧ (certificateBytes N w).length ≤ 115 ∧
    FixedLimits N w ∧ witnessDepth w = N ∧
    check ⟨Paper.localFlux, (P : ℚ) / B⟩ w = true

private def fixed4 : Witness :=
  ⟨99999999999999999999999999999999 / 99999999999999999999999999999998,
    (0, -1, 0), (0, 0, 0)⟩

private theorem fixed4_ok : FixedFacts 1 4 fixed4 1 1
    99999999999999999999999999999999 99999999999999999999999999999998 := by
  decide +kernel

private def fixed6 : Witness :=
  ⟨66666666666666666666666666666665 / 99999999999999999999999999999997,
    (0, -1, 0), (0, -1/2, 0)⟩

private theorem fixed6_ok : FixedFacts (2/3) 6 fixed6 2 3
    66666666666666666666666666666665 99999999999999999999999999999997 := by
  decide +kernel

private def fixed9 : Witness :=
  ⟨50000000000000000000000000000000 / 99999999999999999999999999999999,
    (1/2, -1, 1/2), (1/2, -1/2, 1/2)⟩

private theorem fixed9_ok : FixedFacts (1/2) 9 fixed9 1 2
    50000000000000000000000000000000 99999999999999999999999999999999 := by
  decide +kernel

private def fixed12 : Witness :=
  ⟨42857142857142857142857142857143 / 50000000000000000000000000000000,
    (1/3, -1/2, 1/3), (1/3, -1/3, 1/3)⟩

private theorem fixed12_ok : FixedFacts (3/7) 12 fixed12 3 7
    42857142857142857142857142857140 99999999999999999999999999999993 := by
  decide +kernel

private def fixed16 : Witness :=
  ⟨40000000000000000000000000000001 / 66666666666666666666666666666668,
    (1/2, -2/3, 1/2), (1/2, -1/2, 1/2)⟩

private theorem fixed16_ok : FixedFacts (2/5) 16 fixed16 2 5
    39999999999999999999999999999999 99999999999999999999999999999997 := by
  decide +kernel

private def fixed28 : Witness :=
  ⟨38461538461538461538461538461537 / 24999999999999999999999999999999,
    (1/5, -1/4, 1/5), (1/5, -1/5, 1/5)⟩

private theorem fixed28_ok : FixedFacts (5/13) 28 fixed28 5 13
    38461538461538461538461538461537 99999999999999999999999999999996 := by
  decide +kernel

private def fixed29 : Witness :=
  ⟨18750000000000000000000000000001 / 20000000000000000000000000000001,
    (1/3, -2/5, 1/3), (1/3, -1/3, 1/3)⟩

private theorem fixed29_ok : FixedFacts (3/8) 29 fixed29 3 8
    37499999999999999999999999999999 99999999999999999999999999999997 := by
  decide +kernel

private def fixed35 : Witness :=
  ⟨36000000000000000000000000000001 / 75000000000000000000000000000002,
    (2/3, -3/4, 2/3), (2/3, -2/3, 2/3)⟩

private theorem fixed35_ok : FixedFacts (9/25) 35 fixed35 9 25
    35999999999999999999999999999995 99999999999999999999999999999986 := by
  decide +kernel

private def fixed48 : Witness :=
  ⟨17857142857142857142857142857147 / 33333333333333333333333333333341,
    (3/5, -2/3, 3/5), (3/5, -3/5, 3/5)⟩

private theorem fixed48_ok : FixedFacts (5/14) 48 fixed48 5 14
    35714285714285714285714285714284 99999999999999999999999999999995 := by
  decide +kernel

private def fixed55 : Witness :=
  ⟨34883720930232558139534883720932 / 42857142857142857142857142857145,
    (2/5, -3/7, 2/5), (2/5, -2/5, 2/5)⟩

private theorem fixed55_ok : FixedFacts (15/43) 55 fixed55 15 43
    34883720930232558139534883720917 99999999999999999999999999999962 := by
  decide +kernel

private def fixed62 : Witness :=
  ⟨34782608695652173913043478260867 / 79999999999999999999999999999994,
    (3/4, -4/5, 3/4), (3/4, -3/4, 3/4)⟩

private theorem fixed62_ok : FixedFacts (8/23) 62 fixed62 8 23
    34782608695652173913043478260863 99999999999999999999999999999981 := by
  decide +kernel

/-- One canonical file per table depth, including the final LF. -/
def fixedFile : ℕ → List ℕ
  | 4 => certificateBytes 4 fixed4
  | 6 => certificateBytes 6 fixed6
  | 9 => certificateBytes 9 fixed9
  | 12 => certificateBytes 12 fixed12
  | 16 => certificateBytes 16 fixed16
  | 28 => certificateBytes 28 fixed28
  | 29 => certificateBytes 29 fixed29
  | 35 => certificateBytes 35 fixed35
  | 48 => certificateBytes 48 fixed48
  | 55 => certificateBytes 55 fixed55
  | 62 => certificateBytes 62 fixed62
  | _ => []

private def FixedReady (c : ℚ) (N : ℕ) : Prop :=
  (fixedFile N).length ≤ 115 ∧
    ∃ w, unpackCertificate (fixedFile N) = some (N, w) ∧ FixedLimits N w ∧
      check ⟨Paper.localFlux, c⟩ w = true ∧ witnessDepth w = N

private theorem fixedRow {arg : List ℕ} {c t : ℚ}
    (decoded : unpackProposal arg = some c) (above : t < c)
    {N : ℕ} {w : Witness} {p q P B : ℤ} (facts : FixedFacts t N w p q P B)
    (bytes : fixedFile N = certificateBytes N w) : FixedReady c N := by
  obtain ⟨adj, size, limits, depth, checked⟩ := facts
  have short : (fixedFile N).length ≤ 115 := by rwa [bytes]
  exact ⟨short, w, (unpackCertificate_iff _ _ _).mpr bytes, limits,
    check_guard_mono (firstLegal_le decoded above adj) checked, depth⟩

-- Only the strict lower endpoint of each table row is needed.
private theorem fixedFile_spec {arg : List ℕ} {c : ℚ} (decoded : unpackProposal arg = some c) :
    match localTable c with
    | none => True
    | some (N, _) => FixedReady c N := by
  unfold localTable
  by_cases h4 : 1 < c
  · rw [if_pos h4]
    exact fixedRow decoded h4 fixed4_ok rfl
  rw [if_neg h4]
  by_cases h6 : 2/3 < c
  · rw [if_pos h6]
    exact fixedRow decoded h6 fixed6_ok rfl
  rw [if_neg h6]
  by_cases h9 : 1/2 < c
  · rw [if_pos h9]
    exact fixedRow decoded h9 fixed9_ok rfl
  rw [if_neg h9]
  by_cases h12 : 3/7 < c
  · rw [if_pos h12]
    exact fixedRow decoded h12 fixed12_ok rfl
  rw [if_neg h12]
  by_cases h16 : 2/5 < c
  · rw [if_pos h16]
    exact fixedRow decoded h16 fixed16_ok rfl
  rw [if_neg h16]
  by_cases h28 : 5/13 < c
  · rw [if_pos h28]
    exact fixedRow decoded h28 fixed28_ok rfl
  rw [if_neg h28]
  by_cases h29 : 3/8 < c
  · rw [if_pos h29]
    exact fixedRow decoded h29 fixed29_ok rfl
  rw [if_neg h29]
  by_cases h35 : 9/25 < c
  · rw [if_pos h35]
    exact fixedRow decoded h35 fixed35_ok rfl
  rw [if_neg h35]
  by_cases h48 : 5/14 < c
  · rw [if_pos h48]
    exact fixedRow decoded h48 fixed48_ok rfl
  rw [if_neg h48]
  by_cases h55 : 15/43 < c
  · rw [if_pos h55]
    exact fixedRow decoded h55 fixed55_ok rfl
  rw [if_neg h55]
  by_cases h62 : 8/23 < c
  · rw [if_pos h62]
    exact fixedRow decoded h62 fixed62_ok rfl
  rw [if_neg h62]
  exact True.intro

/-- Every decoded table hit has a certificate of at most 115 bytes chosen by depth alone. -/
theorem replayPair_fixedFile_bound (arg : List ℕ) (c : ℚ) (N k : ℕ)
    (decoded : unpackProposal arg = some c) (row : localTable c = some (N, k)) :
    (fixedFile N).length ≤ 115 ∧ replayPair arg (fixedFile N) = some (c, N, true, k) := by
  have ready := fixedFile_spec decoded
  rw [row] at ready
  obtain ⟨size, cert⟩ := (show FixedReady c N from ready)
  exact ⟨size, (replayPair_file_table_iff _ _ _ _ _).mpr
    ⟨decoded, row, size.trans (by decide), cert⟩⟩

theorem replayPair_fixedFile_table_iff (arg : List ℕ) (c : ℚ) (N k : ℕ) :
    replayPair arg (fixedFile N) = some (c, N, true, k) ↔
      unpackProposal arg = some c ∧ localTable c = some (N, k) := by
  constructor
  · intro ok
    exact (replayPair_table_iff arg c N k).mp ⟨_, ok⟩
  · rintro ⟨decoded, row⟩
    exact (replayPair_fixedFile_bound arg c N k decoded row).2

end NumSpec.Edge
