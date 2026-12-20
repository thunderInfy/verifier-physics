namespace NumSpec.Edge

/-- The first grid point strictly above a rational bound. -/
def compactGuardNext (c : ℚ) : ℚ := ((⌊2^215 * c⌋ : ℚ) + 1) / 2^215

/-- The exact safety limit for compact dyadic states with arbitrary rational steps. -/
def compactStateLimit : ℚ := (10:ℚ)^32 / (3*10^32 - 2)

private theorem guardGrid_scaled {x : ℚ} {k : ℕ} (dy : DyadicField x)
    (size : x.den < 2^(k+1)) : ∃ n : ℤ, (2:ℚ)^k * x = (n : ℚ) := by
  obtain ⟨j, hj⟩ := dy
  rw [hj] at size
  have le : j ≤ k := Nat.le_of_lt_succ ((pow_lt_pow_iff_right₀ (by decide : 1 < 2)).mp size)
  obtain ⟨n, hn⟩ := margin_grid (x := x) (d := 2^k) (by rw [hj]; exact pow_dvd_pow _ le)
  rw [Nat.cast_pow, Nat.cast_ofNat, mul_comm] at hn
  exact ⟨n, hn⟩

/-- Even for a signed step, each scaled box product is an integer. -/
theorem compactDyadic_guard_product {r x : ℚ} (hr : CompactDyadicStep r) (hx : MarginState x) :
    ∃ n : ℤ, 2^215 * (r * |x|) = (n : ℚ) := by
  obtain ⟨i, hi⟩ := guardGrid_scaled (k := 109) hr.2.2 (hr.2.1.trans_le (by decide))
  obtain ⟨j, hj⟩ := guardGrid_scaled (k := 106) hx.2.2 (hx.2.1.trans_le (by decide))
  refine ⟨i * |j|, ?_⟩
  rw [show 215 = 109 + 106 by decide, pow_add, mul_mul_mul_comm, hi, Int.cast_mul,
    Int.cast_abs, ← hj, abs_mul, abs_of_pos (by positivity : (0:ℚ) < 2^106)]

/-- The floor determines every coordinate comparison, including at a grid point. -/
theorem compactDyadic_inBox_iff {r c d : ℚ} {u : Triple ℚ}
    (hr : CompactDyadicStep r) (hu : CompactDyadicStates u)
    (same : ⌊2^215 * c⌋ = ⌊2^215 * d⌋) : inBox r c u ↔ inBox r d u := by
  have coord (x : ℚ) (mem : x ∈ [u.1, u.2.1, u.2.2]) : r * |x| ≤ c ↔ r * |x| ≤ d := by
    obtain ⟨n, hn⟩ := compactDyadic_guard_product hr
      (x := x) ⟨(hu.1 x mem).1, (hu.1 x mem).2, hu.2 x mem⟩
    have pos : (0:ℚ) < 2^215 := by positivity
    rw [← mul_le_mul_iff_right₀ pos, hn, ← Int.le_floor, same, Int.le_floor, ← hn,
      mul_le_mul_iff_right₀ pos]
  exact and_congr (coord _ (by simp)) (and_congr (coord _ (by simp)) (coord _ (by simp)))

/-- Only the two box guards read the bound in either check. -/
theorem compactDyadic_guard_verdicts (f : Flux) (p : ℕ) {w : Witness}
    (hw : CompactDyadicWitness w) {c d : ℚ} (same : ⌊2^215 * c⌋ = ⌊2^215 * d⌋) :
    check ⟨f,c⟩ w = check ⟨f,d⟩ w ∧
    checkRounded p ⟨f,c⟩ w = checkRounded p ⟨f,d⟩ w := by
  have left := compactDyadic_inBox_iff hw.1 hw.2.1 same
  have right := compactDyadic_inBox_iff hw.1 hw.2.2 same
  constructor <;> apply Bool.eq_iff_iff.mpr <;>
    simp only [check, checkRounded, decide_eq_true_eq, left, right]

private theorem guardGrid_floor {a c : ℚ} (lo : a ≤ c) (hi : c < compactGuardNext a) :
    ⌊2^215 * c⌋ = ⌊2^215 * a⌋ := by
  have pos : (0:ℚ) < 2^215 := by positivity
  exact Int.floor_eq_iff.mpr ⟨(Int.floor_le _).trans (mul_le_mul_of_nonneg_left lo pos.le),
    (lt_div_iff₀' pos).mp hi⟩

/-- A passing box with a positive step forces the bound nonnegative and the triple zero. -/
private theorem guardGrid_zero {r c : ℚ} {u : Triple ℚ} (hr : CompactDyadicStep r)
    (hu : CompactDyadicStates u) (pos : 0 < r) (hi : c < 1/2^215) (box : inBox r c u) :
    u = (0,0,0) := by
  have lo : 0 ≤ c := (mul_nonneg pos.le (abs_nonneg _)).trans box.1
  have same := guardGrid_floor lo (by simpa [compactGuardNext] using hi)
  have b := (compactDyadic_inBox_iff hr hu same).mp box
  have zero {x : ℚ} (h : r * |x| ≤ 0) : x = 0 :=
    abs_eq_zero.mp (le_antisymm ((mul_le_mul_iff_right₀ pos).mp (by rwa [mul_zero]))
      (abs_nonneg _))
  exact Prod.ext (zero b.1) (Prod.ext (zero b.2.1) (zero b.2.2))

/-- Both strict-drop tests fail below the first positive guard value. -/
theorem compactDyadic_below_grid_false (f : Flux) (p : ℕ) {w : Witness}
    (hw : CompactDyadicWitness w) {c : ℚ} (hi : c < 1/2^215) :
    check ⟨f,c⟩ w = false ∧ checkRounded p ⟨f,c⟩ w = false := by
  have eq (pos : 0 < w.lam) (bu : inBox w.lam c w.u) (bv : inBox w.lam c w.v) : w.u = w.v :=
    (guardGrid_zero hw.1 hw.2.1 pos hi bu).trans (guardGrid_zero hw.1 hw.2.2 pos hi bv).symm
  simp only [check, checkRounded, decide_eq_false_iff_not]
  constructor <;> rintro ⟨pos, bu, bv, _, drop⟩ <;> rw [eq pos bu bv] at drop <;>
    exact lt_irrefl _ drop

/-- The first positive grid value occurs as a box threshold. -/
theorem compactDyadic_guard_unit :
    let r : ℚ := 1/2^109
    let u : Triple ℚ := (1/2^106,0,0)
    CompactDyadicStep r ∧ CompactDyadicStates u ∧ ∀ c : ℚ, inBox r c u ↔ 1/2^215 ≤ c := by
  dsimp only
  refine ⟨⟨by decide +kernel, by decide +kernel, 109, by decide +kernel⟩,
    ⟨by decide +kernel, ?_⟩, ?_⟩
  · intro x hx
    simp only [List.mem_cons, List.not_mem_nil, or_false, or_self] at hx
    rcases hx with rfl | rfl
    · exact ⟨106, by decide +kernel⟩
    · exact ⟨0, by decide +kernel⟩
  · intro c
    have product : (1:ℚ)/2^109 * |1/2^106| = 1/2^215 := by decide +kernel
    simp only [inBox, product, abs_zero, mul_zero, and_self]
    exact ⟨And.left, fun h => ⟨h, le_trans (by positivity) h⟩⟩

/-- There is a nonempty interval above the state limit in the same grid cell. -/
theorem compactStateLimit_lt_next : compactStateLimit < compactGuardNext compactStateLimit :=
  (lt_div_iff₀' (by positivity : (0:ℚ) < 2^215)).mpr (Int.lt_floor_add_one _)

/-- The compact-step classification extends up to the next grid point, excluded. -/
theorem compactDyadic_verdict_to_grid_iff {p : ℕ} (hp : 1 ≤ p) (c : ℚ)
    (lo : 1/4 ≤ c) (hi : c < compactGuardNext compactStateLimit) :
    (∀ w : Witness, CompactDyadicWitness w →
      checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w) ↔ 214 ≤ p := by
  rcases le_or_gt c compactStateLimit with h | h
  · exact compactDyadic_verdict_to_limit_iff hp c lo h
  rw [← compactDyadic_verdict_to_limit_iff hp compactStateLimit (by decide +kernel) le_rfl]
  apply forall_congr'
  intro w
  apply forall_congr'
  intro hw
  obtain ⟨e, r⟩ := compactDyadic_guard_verdicts Paper.localFlux p hw (guardGrid_floor h.le hi)
  rw [e, r]

/-- In the open interval, unrestricted rational steps rule out every uniform precision. -/
theorem compactDyadic_step_domains {c : ℚ} (lo : compactStateLimit < c)
    (hi : c < compactGuardNext compactStateLimit) :
    (∀ w : Witness, CompactDyadicWitness w →
      checkRounded 214 ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w) ∧
    ¬ (∃ p : ℕ, 1 ≤ p ∧ ∀ w : Witness, CompactDyadicStates w.u → CompactDyadicStates w.v →
      checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w) := by
  have quarter : 1/4 ≤ compactStateLimit := by decide +kernel
  exact ⟨(compactDyadic_verdict_to_grid_iff (by decide : 1 ≤ 214) c
    (quarter.trans lo.le) hi).mpr le_rfl, fun h =>
      lo.not_ge ((compactDyadic_states_exists_precision_iff c).mp h)⟩

end NumSpec.Edge
