import Hh2Limit

/-!
# Positive depths, and no progress in time

Two cells of the same depth `h` with velocities `-V` and `V`, where `√(g h) < V`. One step of the scheme gives two cells
of this form again. With `d = V - √(g h)`, a step `lam` at a CFL number of at most 1 lowers `2 / d` by at least `lam`. So
the sum of all steps stays below `2 / d` of the start, although every depth stays positive. No limit on the CFL number
helps these starts. Nothing is said here about other starts.
-/

namespace OneStep

/-- The start: depth `h` in both cells, velocity `-V` in cell 0 and `V` in cell 1 (and in every cell after it). -/
def mirror (h V : ℝ) : Row := fun i => if i = 0 then (h, -(h * V)) else (h, h * V)

/-- The depth of both cells after one step. -/
def nextDepth (lam h V : ℝ) : ℝ := h * (1 - lam * V)

/-- The velocity of cell 1 after one step. -/
noncomputable def nextVel (g lam h V : ℝ) : ℝ := V + lam * (V ^ 2 - g * h) / (2 * (1 - lam * V))

/-- No jump: both components of the numerical flux are the flux. -/
theorem schemeFlux_self (g : ℝ) (U : State) : schemeFlux g U U = (U.2, U.2 ^ 2 / U.1 + g * U.1 ^ 2 / 2) := by
  refine Prod.ext (schemeFlux_same g U) ?_
  simp only [schemeFlux, strength1, strength2, sub_self, mul_zero, neg_zero, add_zero, zero_div, zero_mul]
  ring

theorem uBar_mirror (h V : ℝ) : uBar (h, -(h * V)) (h, h * V) = 0 := by
  simp only [uBar]
  ring

theorem cBar_mirror (g h m m' : ℝ) : cBar g (h, m) (h, m') = √(g * h) := by
  simp only [cBar]
  congr 1
  ring

/-- The flux between the two cells: no mass passes, and both waves are fixed. -/
theorem schemeFlux_mirror {g h V : ℝ} (hg : 0 < g) (hh : 0 < h) (hV : √(g * h) < V) :
    schemeFlux g (h, -(h * V)) (h, h * V) = (0, h * V ^ 2 / 2) := by
  have c0 : 0 < √(g * h) := Real.sqrt_pos.2 (mul_pos hg hh)
  have cc : √(g * h) ^ 2 = g * h := Real.sq_sqrt (mul_pos hg hh).le
  have v1 : vel (h, -(h * V)) = -V := by simp only [vel]; field_simp
  have v2 : vel (h, h * V) = V := by simp only [vel]; field_simp
  have V0 : 0 < V := c0.trans hV
  rw [schemeFlux, schemeQ1, schemeQ2, strength1, strength2, uBar_mirror, cBar_mirror, v1, v2]
  dsimp only
  generalize √(g * h) = c at *
  have q1 : fix2 (0 - c) (-V - c) (V - c) = (c ^ 2 / V + V) / 2 := by
    have e : gap (0 - c) (-V - c) (V - c) = V := by
      rw [gap, show 0 - c - (-V - c) = V by ring, show V - c - (0 - c) = V by ring, max_eq_right V0.le, max_self]
    rw [fix2, e, zero_sub, abs_neg, abs_of_pos c0, if_neg (not_le.2 hV), neg_sq]
  have q2 : fix2 (0 + c) (-V + c) (V + c) = (c ^ 2 / V + V) / 2 := by
    have e : gap (0 + c) (-V + c) (V + c) = V := by
      rw [gap, show 0 + c - (-V + c) = V by ring, show V + c - (0 + c) = V by ring, max_eq_right V0.le, max_self]
    rw [fix2, e, zero_add, abs_of_pos c0, if_neg (not_le.2 hV)]
  rw [q1, q2]
  refine Prod.ext ?_ ?_
  · dsimp only
    ring
  · dsimp only
    field_simp
    linear_combination (-4 * V * c) * cc

/-- **One step** of the two cells: the depths are equal again, and the velocities opposite. Both components. -/
theorem mirror_step {g h V lam : ℝ} {W : Row} (hg : 0 < g) (hh : 0 < h) (hV : √(g * h) < V) (hl : lam * V < 1)
    (h0 : W 0 = (h, -(h * V))) (h1 : W 1 = (h, h * V)) :
    schemeStep g 2 lam W 0 = (nextDepth lam h V, -(nextDepth lam h V * nextVel g lam h V)) ∧
      schemeStep g 2 lam W 1 = (nextDepth lam h V, nextDepth lam h V * nextVel g lam h V) := by
  have p : 1 - lam * V ≠ 0 := (sub_pos.2 hl).ne'
  have m : nextDepth lam h V * nextVel g lam h V = h * V - lam * (h * V ^ 2 + g * h ^ 2) / 2 := by
    rw [nextDepth, nextVel]
    field_simp
    ring
  rw [m]
  constructor
  · change schemeUpdate g lam (W 0) (W 0) (W 1) = _
    rw [h0, h1, schemeUpdate, schemeFlux_self, schemeFlux_mirror hg hh hV]
    refine Prod.ext ?_ ?_
    · dsimp only [nextDepth]
      ring
    · dsimp only
      field_simp
      ring
  · change schemeUpdate g lam (W 0) (W 1) (W 1) = _
    rw [h0, h1, schemeUpdate, schemeFlux_self, schemeFlux_mirror hg hh hV]
    refine Prod.ext ?_ ?_
    · dsimp only [nextDepth]
      ring
    · dsimp only
      field_simp
      ring

/-- What one step does to `d = V - √(g h)`: `2 / d` falls by at least `lam`. -/
theorem gap_grows {g h V lam : ℝ} (hg : 0 < g) (hh : 0 < h) (hV : √(g * h) < V) (l0 : 0 < lam)
    (cfl : lam * (V + √(g * h)) ≤ 1) : lam * V < 1 ∧ 0 < nextDepth lam h V ∧
      √(g * nextDepth lam h V) < nextVel g lam h V ∧
      lam + 2 / (nextVel g lam h V - √(g * nextDepth lam h V)) ≤ 2 / (V - √(g * h)) := by
  have c0 : 0 < √(g * h) := Real.sqrt_pos.2 (mul_pos hg hh)
  have cc : √(g * h) ^ 2 = g * h := Real.sq_sqrt (mul_pos hg hh).le
  have less : √(g * nextDepth lam h V) ≤ √(g * h) := by
    refine Real.sqrt_le_sqrt (mul_le_mul_of_nonneg_left ?_ hg.le)
    have := mul_pos hh (mul_pos l0 (c0.trans hV))
    rw [nextDepth]
    linarith
  have vel_eq : nextVel g lam h V = V + lam * (V ^ 2 - √(g * h) ^ 2) / (2 * (1 - lam * V)) := by rw [nextVel, cc]
  rw [vel_eq]
  generalize √(g * nextDepth lam h V) = c' at *
  generalize √(g * h) = c at *
  have lc := mul_pos l0 c0
  have p : 0 < 1 - lam * V := by linarith
  have d0 : 0 < V - c := by linarith
  have ld : 0 < 2 - lam * (V - c) := by linarith
  have grow : 2 * (V - c) / (2 - lam * (V - c)) ≤ V + lam * (V ^ 2 - c ^ 2) / (2 * (1 - lam * V)) - c := by
    have e : V + lam * (V ^ 2 - c ^ 2) / (2 * (1 - lam * V)) - c - 2 * (V - c) / (2 - lam * (V - c)) =
        lam * (V - c) * (4 * c + lam * (V - c) ^ 2) / (2 * (1 - lam * V) * (2 - lam * (V - c))) := by
      have x := div_mul_cancel₀ (lam * (V ^ 2 - c ^ 2)) (mul_pos two_pos p).ne'
      have y := div_mul_cancel₀ (2 * (V - c)) ld.ne'
      rw [eq_div_iff (mul_pos (mul_pos two_pos p) ld).ne']
      linear_combination (2 - lam * (V - c)) * x - 2 * (1 - lam * V) * y
    have : 0 ≤ lam * (V - c) * (4 * c + lam * (V - c) ^ 2) / (2 * (1 - lam * V) * (2 - lam * (V - c))) := by positivity
    linarith
  have low : 0 < 2 * (V - c) / (2 - lam * (V - c)) := by positivity
  refine ⟨by linarith, mul_pos hh p, by linarith, ?_⟩
  have h2 := div_le_div_of_nonneg_left (zero_le_two (α := ℝ)) low (grow.trans (sub_le_sub_left less _))
  have h3 : 2 / (2 * (V - c) / (2 - lam * (V - c))) = 2 / (V - c) - lam := by field_simp
  linarith

theorem waveSpeed_mirror {g h V : ℝ} (hh : 0 < h) (hV : √(g * h) < V) :
    waveSpeed g (h, -(h * V)) = V + √(g * h) ∧ waveSpeed g (h, h * V) = V + √(g * h) := by
  have V0 : 0 ≤ V := (Real.sqrt_nonneg _).trans hV.le
  have e1 : -(h * V) / h = -V := by field_simp
  have e2 : h * V / h = V := by field_simp
  simp only [waveSpeed, e1, e2, abs_neg, abs_of_nonneg V0, and_self]

/-- The row is two cells of the form of the start, with `2 / d` at most `b`. -/
def Apart (g b : ℝ) (W : Row) : Prop := ∃ h V : ℝ, 0 < h ∧ √(g * h) < V ∧ 2 / (V - √(g * h)) ≤ b ∧
  W 0 = (h, -(h * V)) ∧ W 1 = (h, h * V)

theorem Apart.step {g b lam : ℝ} {W : Row} (hg : 0 < g) (a : Apart g b W) (l0 : 0 < lam)
    (cfl : lam * waveSpeed g (W 0) ≤ 1) : Apart g (b - lam) (schemeStep g 2 lam W) := by
  obtain ⟨h, V, hh, hV, hb, h0, h1⟩ := a
  rw [h0, (waveSpeed_mirror hh hV).1] at cfl
  obtain ⟨a1, a2, a3, a4⟩ := gap_grows hg hh hV l0 cfl
  exact ⟨_, _, a2, a3, by linarith, mirror_step hg hh hV a1 h0 h1⟩

theorem Apart.pos {g b : ℝ} {W : Row} (a : Apart g b W) : 0 < b ∧ ∀ i < 2, 0 < (W i).1 := by
  obtain ⟨h, V, hh, hV, hb, h0, h1⟩ := a
  refine ⟨(div_pos two_pos (sub_pos.2 hV)).trans_le hb, fun i hi => ?_⟩
  obtain rfl | rfl : i = 0 ∨ i = 1 := by omega
  · rwa [h0]
  · rwa [h1]

/-- The form of the start holds during the whole run, and the steps taken so far come off the bound. -/
theorem apart_run {g h V : ℝ} (hg : 0 < g) (hh : 0 < h) (hV : √(g * h) < V) {N : ℕ} {lam : ℕ → ℝ}
    (cfl : ∀ k < N, 0 < lam k ∧ ∀ i < 2, lam k * waveSpeed g (schemeRun g 2 lam (mirror h V) k i) ≤ 1) :
    ∀ k ≤ N, Apart g (2 / (V - √(g * h)) - ∑ j ∈ Finset.range k, lam j) (schemeRun g 2 lam (mirror h V) k) := by
  intro k
  induction k with
  | zero => exact fun _ => ⟨h, V, hh, hV, by simp, rfl, rfl⟩
  | succ k ih =>
    intro hk
    rw [Finset.sum_range_succ, ← sub_sub]
    exact (ih (by omega)).step hg (cfl k hk).1 ((cfl k hk).2 0 two_pos)

/-- **The run stands still.** Two cells of depth `h` with velocities `-V` and `V`, where `√(g h) < V`; any number of steps
at CFL numbers of at most 1. The sum of the steps `lam k = dt/dx` is less than `2 / (V - √(g h))`. The time of the run is
`dx` times this sum, so no run from this start reaches the time `2 dx / (V - √(g h))`. Every depth is positive. -/
theorem hh2_run_stalls (g h V : ℝ) (hg : 0 < g) (hh : 0 < h) (hV : √(g * h) < V) (N : ℕ) (lam : ℕ → ℝ)
    (cfl : ∀ k < N, 0 < lam k ∧ ∀ i < 2, lam k * waveSpeed g (schemeRun g 2 lam (mirror h V) k i) ≤ 1) :
    ∑ k ∈ Finset.range N, lam k < 2 / (V - √(g * h)) ∧
      ∀ k ≤ N, ∀ i < 2, 0 < (schemeRun g 2 lam (mirror h V) k i).1 :=
  ⟨sub_pos.1 (apart_run hg hh hV cfl N le_rfl).pos.1, fun k hk => (apart_run hg hh hV cfl k hk).pos.2⟩

theorem mirror_pos {h : ℝ} (hh : 0 < h) (V : ℝ) (i : ℕ) : 0 < (mirror h V i).1 := by
  unfold mirror
  split_ifs <;> exact hh

theorem one_div_kappa2_lt_one : 1 / kappa2 < 1 := one_div_kappa2.2.2.trans (by norm_num)

/-- **Both at once, at the limit of `hh2_scheme_run_positive`**: these starts satisfy the hypotheses of that theorem, so
every depth stays positive, and the time of the run, `dx` times the sum, stays below a bound that depends only on the
start. -/
theorem hh2_positive_and_stalls (g h V : ℝ) (hg : 0 < g) (hh : 0 < h) (hV : √(g * h) < V) (N : ℕ) (lam : ℕ → ℝ)
    (cfl : ∀ k < N, 0 < lam k ∧ ∀ i < 2, lam k * waveSpeed g (schemeRun g 2 lam (mirror h V) k i) ≤ 1 / kappa2) :
    (∀ k ≤ N, ∀ i < 2, 0 < (schemeRun g 2 lam (mirror h V) k i).1) ∧
      ∑ k ∈ Finset.range N, lam k < 2 / (V - √(g * h)) :=
  ⟨hh2_scheme_run_positive g 2 (mirror h V) hg (fun i _ => mirror_pos hh V i) N lam cfl,
    (hh2_run_stalls g h V hg hh hV N lam fun k hk =>
      ⟨(cfl k hk).1, fun i hi => ((cfl k hk).2 i hi).trans one_div_kappa2_lt_one.le⟩).1⟩

/-- The row before step `k` when every step has the CFL number `C` in cell 0. -/
noncomputable def rowAt (g C : ℝ) (W : Row) : ℕ → Row
  | 0 => W
  | k + 1 => schemeStep g 2 (C / waveSpeed g (rowAt g C W k 0)) (rowAt g C W k)

/-- **No limit on the CFL number helps.** From every such start and for every `C` in `(0, 1]` there is a run of infinitely
many steps, each with the CFL number `C` exactly in both cells. Every depth is positive, and the time never passes `dx`
times `2 / (V - √(g h))`. The limit `1 / kappa2` of `hh2_scheme_run_positive` is less than 1. -/
theorem hh2_stalls_at_every_cfl (g h V : ℝ) (hg : 0 < g) (hh : 0 < h) (hV : √(g * h) < V) (C : ℝ) (C0 : 0 < C)
    (C1 : C ≤ 1) : ∃ lam : ℕ → ℝ,
      (∀ k, 0 < lam k ∧ ∀ i < 2, lam k * waveSpeed g (schemeRun g 2 lam (mirror h V) k i) = C) ∧
      (∀ k, ∀ i < 2, 0 < (schemeRun g 2 lam (mirror h V) k i).1) ∧
      ∀ N, ∑ k ∈ Finset.range N, lam k < 2 / (V - √(g * h)) := by
  obtain ⟨lam, hlam⟩ : ∃ lam : ℕ → ℝ, lam = fun k => C / waveSpeed g (rowAt g C (mirror h V) k 0) := ⟨_, rfl⟩
  have run : ∀ k, schemeRun g 2 lam (mirror h V) k = rowAt g C (mirror h V) k := fun k => by
    induction k with
    | zero => rfl
    | succ k ih => rw [schemeRun, rowAt, ih, hlam]
  have exact_of : ∀ {b : ℝ} (k : ℕ), Apart g b (schemeRun g 2 lam (mirror h V) k) →
      0 < lam k ∧ ∀ i < 2, lam k * waveSpeed g (schemeRun g 2 lam (mirror h V) k i) = C := by
    rintro b k ⟨h', V', hh', hV', -, e0, e1⟩
    obtain ⟨s0, s1⟩ := waveSpeed_mirror hh' hV'
    have s : 0 < V' + √(g * h') := by linarith [Real.sqrt_nonneg (g * h')]
    have l : lam k = C / (V' + √(g * h')) := by rw [hlam]; dsimp only; rw [← run, e0, s0]
    rw [l]
    refine ⟨div_pos C0 s, fun i hi => ?_⟩
    obtain rfl | rfl : i = 0 ∨ i = 1 := by omega
    · rw [e0, s0, div_mul_cancel₀ _ s.ne']
    · rw [e1, s1, div_mul_cancel₀ _ s.ne']
  have form : ∀ k, ∃ b, Apart g b (schemeRun g 2 lam (mirror h V) k) := fun k => by
    induction k with
    | zero => exact ⟨_, h, V, hh, hV, le_rfl, rfl, rfl⟩
    | succ k ih =>
      obtain ⟨b, a⟩ := ih
      obtain ⟨l0, e⟩ := exact_of k a
      exact ⟨_, a.step hg l0 ((e 0 two_pos).trans_le C1)⟩
  have cfl : ∀ k, 0 < lam k ∧ ∀ i < 2, lam k * waveSpeed g (schemeRun g 2 lam (mirror h V) k i) = C := fun k =>
    exact_of k (form k).choose_spec
  exact ⟨lam, cfl, fun k => (form k).choose_spec.pos.2, fun N => (hh2_run_stalls g h V hg hh hV N lam
    fun k _ => ⟨(cfl k).1, fun i hi => ((cfl k).2 i hi).trans_le C1⟩).1⟩

/-! ## The run of the file -/

/-- Two equal cells that are not at the critical speed: no wave has `l = 0`. -/
theorem no_zeroWave_self {g : ℝ} {U : State} (hU : 0 < U.1) (h : √(g * U.1) < |vel U|) : ¬ZeroWave g U U := by
  have hs : 0 < √U.1 := Real.sqrt_pos.2 hU
  have e1 : uBar U U = vel U := by
    have := Real.sq_sqrt hU.le
    simp only [uBar, vel]
    rw [div_eq_div_iff (by positivity) hU.ne']
    field_simp
    linear_combination (-U.2) * this
  have e2 : cBar g U U = √(g * U.1) := cBar_mirror g U.1 U.2 U.2
  rw [ZeroWave, e1, e2]
  have := Real.sqrt_nonneg (g * U.1)
  rintro (⟨k, -⟩ | ⟨k, -⟩)
  · rw [sub_eq_zero.1 k, abs_of_nonneg this] at h
    exact h.false
  · rw [eq_neg_of_add_eq_zero_left k, abs_neg, abs_of_nonneg this] at h
    exact h.false

theorem Apart.defined {g b : ℝ} {W : Row} (hg : 0 < g) (a : Apart g b W) : hh2.DefinedRow g 2 W := by
  refine (definedRow_iff hg a.pos.2).2 ?_
  obtain ⟨h, V, hh, hV, -, h0, h1⟩ := a
  have V0 : 0 ≤ V := (Real.sqrt_nonneg _).trans hV.le
  have c0 : 0 < √(g * h) := Real.sqrt_pos.2 (mul_pos hg hh)
  have s0 : ¬ZeroWave g (W 0) (W 0) := by
    rw [h0]
    refine no_zeroWave_self hh ?_
    rwa [show vel (h, -(h * V)) = -V by simp only [vel]; field_simp, abs_neg, abs_of_nonneg V0]
  have s1 : ¬ZeroWave g (W 1) (W 1) := by
    rw [h1]
    refine no_zeroWave_self hh ?_
    rwa [show vel (h, h * V) = V by simp only [vel]; field_simp, abs_of_nonneg V0]
  have s : ¬ZeroWave g (W 0) (W 1) := by
    rw [h0, h1, ZeroWave, uBar_mirror, cBar_mirror]
    rintro (⟨k, -⟩ | ⟨k, -⟩) <;> linarith
  intro i hi
  obtain rfl | rfl : i = 0 ∨ i = 1 := by omega
  · exact ⟨s0, s⟩
  · exact ⟨s, s1⟩

/-- **The same for the formulas of the file, and here they are defined at every step.** No wave of these rows has `l = 0`,
because `√(g h) < V`. So no convention about division by 0 enters, unlike in `hh2_run_positive`. -/
theorem hh2_file_stalls : ∃ p : Problem, readProblem hh2Bytes = some p ∧
    ∀ g h V : ℝ, 0 < g → 0 < h → √(g * h) < V → ∀ (N : ℕ) (lam : ℕ → ℝ),
      (∀ k < N, 0 < lam k ∧ ∀ i < 2, lam k * p.speedAt g (p.rowRun g 2 lam (mirror h V) k i) ≤ 1) →
      ∑ k ∈ Finset.range N, lam k < 2 / (V - √(g * h)) ∧
        ∀ k ≤ N, (∀ i < 2, 0 < (p.rowRun g 2 lam (mirror h V) k i).1) ∧
          p.DefinedRow g 2 (p.rowRun g 2 lam (mirror h V) k) := by
  refine ⟨hh2, hh2_reads, fun g h V hg hh hV N lam cfl => ?_⟩
  have cfl' : ∀ k < N, 0 < lam k ∧ ∀ i < 2, lam k * waveSpeed g (schemeRun g 2 lam (mirror h V) k i) ≤ 1 :=
    fun k hk => ⟨(cfl k hk).1, fun i hi => by
      have := (cfl k hk).2 i hi
      rwa [hh2_speed_eq, rowRun_eq] at this⟩
  refine ⟨(hh2_run_stalls g h V hg hh hV N lam cfl').1, fun k hk => ?_⟩
  rw [rowRun_eq]
  have a := apart_run hg hh hV cfl' k hk
  exact ⟨a.pos.2, a.defined hg⟩

/-! ## The first fix, from the same start -/

/-- One step with the first fix: the velocities do not change. -/
theorem hh1_mirror_step {g h V lam : ℝ} {W : Row} (hg : 0 < g) (hh : 0 < h) (hV : √(g * h) < V)
    (h0 : W 0 = (h, -(h * V))) (h1 : W 1 = (h, h * V)) :
    hh1.rowStep g 2 lam W 0 = (nextDepth lam h V, -(nextDepth lam h V * V)) ∧
      hh1.rowStep g 2 lam W 1 = (nextDepth lam h V, nextDepth lam h V * V) := by
  have c0 : 0 < √(g * h) := Real.sqrt_pos.2 (mul_pos hg hh)
  have v1 : vel (h, -(h * V)) = -V := by simp only [vel]; field_simp
  have v2 : vel (h, h * V) = V := by simp only [vel]; field_simp
  have same : ∀ U : State, hh1.numericalFlux.1.value (pairEnv g U U) = U.2 ∧
      hh1.numericalFlux.2.value (pairEnv g U U) = U.2 ^ 2 / U.1 + g * U.1 ^ 2 / 2 := fun U => by
    rw [flux_fst, flux_snd]
    simp only [strength1, strength2, sub_self, mul_zero, neg_zero, add_zero, zero_div, zero_mul]
    constructor <;> ring
  have mid : hh1.numericalFlux.1.value (pairEnv g (h, -(h * V)) (h, h * V)) = 0 ∧
      hh1.numericalFlux.2.value (pairEnv g (h, -(h * V)) (h, h * V)) = g * h ^ 2 / 2 := by
    rw [flux_fst, flux_snd, q1, q2, strength1, strength2, uBar_mirror, cBar_mirror, v1, v2]
    generalize √(g * h) = c at *
    have e1 : fixedSpeed (0 - c) (-V - c) (V - c) = V := by
      rw [fixedSpeed, show 0 - c - (-V - c) = V by ring, show V - c - (0 - c) = V by ring, zero_sub, abs_neg,
        abs_of_pos c0, max_eq_right hV.le, max_self]
    have e2 : fixedSpeed (0 + c) (-V + c) (V + c) = V := by
      rw [fixedSpeed, show 0 + c - (-V + c) = V by ring, show V + c - (0 + c) = V by ring, zero_add,
        abs_of_pos c0, max_eq_right hV.le, max_self]
    rw [e1, e2]
    constructor
    · dsimp only
      ring
    · dsimp only
      field_simp
      ring
  constructor
  · change hh1.update g lam (W 0) (W 0) (W 1) = _
    rw [h0, h1, Problem.update, (same _).1, (same _).2, mid.1, mid.2]
    refine Prod.ext ?_ ?_
    · dsimp only [nextDepth]
      ring
    · dsimp only [nextDepth]
      field_simp
      ring
  · change hh1.update g lam (W 0) (W 1) (W 1) = _
    rw [h0, h1, Problem.update, (same _).1, (same _).2, mid.1, mid.2]
    refine Prod.ext ?_ ?_
    · dsimp only [nextDepth]
      ring
    · dsimp only [nextDepth]
      field_simp
      ring

/-- **The first fix does not stall from these starts.** With one constant step `lam` at a CFL number of at most 1 at the
start, every later step has a CFL number of at most 1 too and every depth is positive. After `N` steps the time is `dx`
times `N * lam`, which has no bound. -/
theorem hh1_same_start (g h V lam : ℝ) (hg : 0 < g) (hh : 0 < h) (hV : √(g * h) < V) (l0 : 0 < lam)
    (cfl : lam * (V + √(g * h)) ≤ 1) : ∀ k, ∀ i < 2, 0 < (hh1.rowRun g 2 (fun _ => lam) (mirror h V) k i).1 ∧
      lam * hh1.speedAt g (hh1.rowRun g 2 (fun _ => lam) (mirror h V) k i) ≤ 1 := by
  have V0 : 0 < V := (Real.sqrt_nonneg _).trans_lt hV
  have p : 0 < 1 - lam * V := by
    have := mul_pos l0 (Real.sqrt_pos.2 (mul_pos hg hh))
    linarith
  have form : ∀ k, ∃ x, 0 < x ∧ x ≤ h ∧ hh1.rowRun g 2 (fun _ => lam) (mirror h V) k 0 = (x, -(x * V)) ∧
      hh1.rowRun g 2 (fun _ => lam) (mirror h V) k 1 = (x, x * V) := fun k => by
    induction k with
    | zero => exact ⟨h, hh, le_rfl, rfl, rfl⟩
    | succ k ih =>
      obtain ⟨x, x0, xh, e0, e1⟩ := ih
      have less : √(g * x) < V := (Real.sqrt_le_sqrt (mul_le_mul_of_nonneg_left xh hg.le)).trans_lt hV
      refine ⟨nextDepth lam x V, mul_pos x0 p, ?_, hh1_mirror_step hg x0 less e0 e1⟩
      have := mul_pos x0 (mul_pos l0 V0)
      rw [nextDepth]
      linarith
  intro k i hi
  obtain ⟨x, x0, xh, e0, e1⟩ := form k
  have le : √(g * x) ≤ √(g * h) := Real.sqrt_le_sqrt (mul_le_mul_of_nonneg_left xh hg.le)
  have bound := (mul_le_mul_of_nonneg_left (add_le_add_right le V) l0.le).trans cfl
  obtain ⟨s0, s1⟩ := waveSpeed_mirror x0 (le.trans_lt hV)
  obtain rfl | rfl : i = 0 ∨ i = 1 := by omega
  · rw [e0, speed_eq]
    exact ⟨x0, (congrArg (lam * ·) s0).trans_le bound⟩
  · rw [e1, speed_eq]
    exact ⟨x0, (congrArg (lam * ·) s1).trans_le bound⟩

end OneStep
