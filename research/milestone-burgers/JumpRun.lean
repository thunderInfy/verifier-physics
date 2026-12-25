import ShockRate

/-!
# PyClaw's run from one jump: Statement N as one theorem

`FanRate.lean` and `ShockRate.lean` bound the error of `windowRun`, for steps with `lam k * |cell| ≤ 1`, against the
exact solution whose jump starts on a cell face. This file adds the three steps between that and a PyClaw run, over the
real numbers:

* `pyRun_eq_windowRun`: PyClaw's first-order step with the entropy fix and `extrap` ghost cells, transcribed from its
  source, is `windowRun`
* `accepted_of_pyAccepted`: if PyClaw's own Courant number, which looks at the means `|(l + r) / 2|` at the interfaces,
  is at most 1 at every step, then `lam k * |cell| ≤ 1` on every window cell, if the starting cells are sorted. It needs
  neither `a ≤ 0` nor `b ≥ 0`. `pyAccepted_iff` is the two-sided form
* `jumpSolution_shift`: moving the exact solution by `d` changes it by at most `|a - b| |d|` in `L1`, over any window
* `pyclaw_jump_bound`: Statement N of NOTEBOOK_RUNS_STATEMENT.md, with these three steps inside
* `pyAccepted_of_fixed`: with a step ratio `lam * max |a| |b| ≤ 1` the Courant number is at most 1 at every step

PyClaw rejects a step when its Courant number is above the setting `cfl_max` (`pyclaw/solver.py`, `accept_reject_step`).
So a step it accepts has a Courant number of at most 1 if `cfl_max ≤ 1`, and that is all the bound uses. The converse, that
PyClaw accepts every step with a Courant number of at most 1, needs `cfl_max = 1` (or more).

Not covered: that the transcription matches the Python source, floating-point numbers, that the fan and the shock are the
entropy solutions of Burgers' equation (standard, not proved here), `a > 0 > b`. The transcription was read against the
source (line numbers below) and tested, not proved: transcription_check/transcription.json compares the step and the
Courant number with PyClaw's solver lines on 3,120 exhaustive and 2,000 random cases in exact fractions, with 0
differences. Those lines ran on a small stand-in for NumPy arrays, not on NumPy. The full driver and the state and CFL
cache classes were not run.

Checked by check_jump_run.py, which records the run in JumpRun.check.json. Not part of the PhysVerify library.
-/

namespace BurgersGodunov

open MeasureTheory intervalIntegral Finset

/-! ## PyClaw's step, transcribed

Sources, under `physverify/solvers/vendor/clawpack/`: `riemann/burgers_1D_py.py` (the Riemann solver, `efix` on),
`pyclaw/classic/solver.py` (the step, `order = 1`, no capacity function) and `pyclaw/solver.py` (the ghost cells). -/

/-- The speed at an interface: `burgers_1D_py.py` line 47. -/
noncomputable def pySpeed (l r : ℝ) : ℝ := 1 / 2 * (r + l)

/-- `amdq` at an interface: `burgers_1D_py.py` lines 46, 49-51, and 55-57 for the entropy fix. -/
noncomputable def amdq (l r : ℝ) : ℝ := if l < 0 ∧ 0 < r then -(1 / 2) * l ^ 2 else min (pySpeed l r) 0 * (r - l)

/-- `apdq` at an interface: `burgers_1D_py.py` lines 46, 49, 50, 52, and 55, 56, 58 for the entropy fix. -/
noncomputable def apdq (l r : ℝ) : ℝ := if l < 0 ∧ 0 < r then 1 / 2 * r ^ 2 else max (pySpeed l r) 0 * (r - l)

/-- The window `[L, R]` with `extrap` ghost cells: copies of the first and the last cell (`pyclaw/solver.py` lines
458-460 and 499-501). PyClaw has two on each side; here there is one for every index outside. -/
def ghosts (L R : ℤ) (q : ℤ → ℝ) (i : ℤ) : ℝ := if i < L then q L else if R < i then q R else q i

/-- One step at `dtdx = dt / dx`: `classic/solver.py` line 343 (`apdq` of the interface on the left), then line 344
(`amdq` of the interface on the right). -/
noncomputable def pyStep (L R : ℤ) (dtdx : ℝ) (q : ℤ → ℝ) (i : ℤ) : ℝ :=
  ghosts L R q i - dtdx * apdq (ghosts L R q (i - 1)) (ghosts L R q i) -
    dtdx * amdq (ghosts L R q i) (ghosts L R q (i + 1))

/-- The run with the step ratios `lam 0, lam 1, ...`. -/
noncomputable def pyRun (L R : ℤ) (lam : ℕ → ℝ) (u : ℤ → ℝ) : ℕ → ℤ → ℝ
  | 0 => u
  | n + 1 => pyStep L R (lam n) (pyRun L R lam u n)

/-- PyClaw's Courant number of a step: `classic/solver.py` lines 347-351. Interface `i` lies between the cells `i` and
`i + 1`. The code's slice has `R - L + 3` interfaces: one between the two left ghost cells, the two between a ghost cell
and an end cell, and all inner ones. -/
noncomputable def pyCfl (L R : ℤ) (dtdx : ℝ) (q : ℤ → ℝ) : ℝ :=
  (Icc (L - 2) R).fold max 0 fun i =>
    max (dtdx * pySpeed (ghosts L R q i) (ghosts L R q (i + 1)))
      (-dtdx * pySpeed (ghosts L R q i) (ghosts L R q (i + 1)))

/-- None of the first `n` steps goes back in time (a zero step is allowed), and each has a Courant number of at most 1.
Steps with `dt ≥ 0` that PyClaw accepts satisfy this if `cfl_max ≤ 1`. The limit here is 1, not `cfl_max`. -/
def PyAccepted (L R : ℤ) (lam : ℕ → ℝ) (u : ℤ → ℝ) (n : ℕ) : Prop :=
  ∀ k < n, 0 ≤ lam k ∧ pyCfl L R (lam k) (pyRun L R lam u k) ≤ 1

theorem amdq_eq (l r : ℝ) : amdq l r = F l r - l ^ 2 / 2 := by
  rw [amdq, pySpeed, F_eq_max]
  split_ifs with h
  · rw [max_eq_right h.1.le, min_eq_right h.2.le]; norm_num; ring
  · rcases le_total 0 l with hl | hl <;> rcases le_total 0 r with hr | hr
    · rw [max_eq_left hl, min_eq_right hr, min_eq_right (by linarith), max_eq_left (by nlinarith [sq_nonneg l])]; ring
    · rw [max_eq_left hl, min_eq_left hr]
      rcases le_total 0 (r + l) with hs | hs
      · rw [min_eq_right (by linarith), max_eq_left (by nlinarith)]; ring
      · rw [min_eq_left (by linarith), max_eq_right (by nlinarith)]; ring
    · have : l = 0 ∨ r = 0 := by
        by_contra hc
        push Not at hc
        exact h ⟨lt_of_le_of_ne hl hc.1, lt_of_le_of_ne hr (Ne.symm hc.2)⟩
      rcases this with e | e
      · subst e; rw [min_eq_right (by linarith), min_eq_right hr]; norm_num
      · subst e; rw [min_eq_left (by linarith), max_eq_right hl]; norm_num; ring
    · rw [max_eq_right hl, min_eq_left hr, min_eq_left (by linarith), max_eq_right (by nlinarith)]; ring

theorem apdq_eq (l r : ℝ) : apdq l r = r ^ 2 / 2 - F l r := by
  have h : amdq l r + apdq l r = r ^ 2 / 2 - l ^ 2 / 2 := by
    rw [amdq, apdq]
    split_ifs
    · ring
    · rw [← add_mul, min_add_max, pySpeed]; ring
  linarith [amdq_eq l r]

theorem ghosts_eq_extend {L R : ℤ} (hLR : L ≤ R) (q : ℤ → ℝ) : ghosts L R q = extend L R q := by
  funext i
  unfold ghosts extend
  split_ifs with h1 h2
  · rw [min_eq_left (by omega), max_eq_left (by omega)]
  · rw [min_eq_right (by omega), max_eq_right (by omega)]
  · rw [min_eq_left (by omega), max_eq_right (by omega)]

theorem pyStep_eq {L R : ℤ} (hLR : L ≤ R) (lam : ℝ) (q : ℤ → ℝ) : pyStep L R lam q = step F lam (extend L R q) := by
  funext i
  rw [pyStep, ghosts_eq_extend hLR, amdq_eq, apdq_eq, step, update]
  ring

/-- **The transcribed run is `windowRun`.** -/
theorem pyRun_eq_windowRun {L R : ℤ} (hLR : L ≤ R) (lam : ℕ → ℝ) (u : ℤ → ℝ) (n : ℕ) :
    pyRun L R lam u n = windowRun L R lam u n := by
  induction n with
  | zero => rfl
  | succ n ih => rw [pyRun, ih, pyStep_eq hLR, windowRun]

/-! ## A Courant number of at most 1 bounds every cell -/

theorem pyCfl_le_one_iff {L R : ℤ} {lam : ℝ} (hlam : 0 ≤ lam) (q : ℤ → ℝ) :
    pyCfl L R lam q ≤ 1 ↔
      ∀ i, L - 2 ≤ i → i ≤ R → lam * |pySpeed (ghosts L R q i) (ghosts L R q (i + 1))| ≤ 1 := by
  rw [pyCfl, Finset.fold_max_le]
  have key : ∀ s : ℝ, max (lam * s) (-lam * s) = lam * |s| := fun s => by
    rw [neg_mul, ← abs_eq_max_neg, abs_mul, abs_of_nonneg hlam]
  simp only [key, mem_Icc]
  exact ⟨fun h i h1 h2 => h.2 i ⟨h1, h2⟩, fun h => ⟨zero_le_one, fun i hi => h i hi.1 hi.2⟩⟩

theorem extend_left {L R : ℤ} (hLR : L ≤ R) (q : ℤ → ℝ) {i : ℤ} (hi : i ≤ L) : extend L R q i = q L := by
  rw [extend, min_eq_left (hi.trans hLR), max_eq_left hi]

theorem extend_right {L R : ℤ} (hLR : L ≤ R) (q : ℤ → ℝ) {i : ℤ} (hi : R ≤ i) : extend L R q i = q R := by
  rw [extend, min_eq_right hi, max_eq_right hLR]

/-- In sorted cells with copied ends the Courant number sees the largest cell: it is an end cell, and the ghost cell
there is its copy. -/
theorem cells_of_pyCfl {L R : ℤ} (hLR : L ≤ R) {lam : ℝ} (hlam : 0 ≤ lam) {q : ℤ → ℝ}
    (hq : Monotone (extend L R q) ∨ Antitone (extend L R q)) (h : pyCfl L R lam q ≤ 1) :
    lam * max |q L| |q R| ≤ 1 ∧ ∀ i, |extend L R q i| ≤ max |q L| |q R| := by
  rw [pyCfl_le_one_iff hlam, ghosts_eq_extend hLR] at h
  have hl := h (L - 1) (by omega) (by omega)
  have hr := h R (by omega) le_rfl
  rw [extend_left hLR q (by omega), extend_left hLR q (by omega), pySpeed,
    show 1 / 2 * (q L + q L) = q L by ring] at hl
  rw [extend_right hLR q le_rfl, extend_right hLR q (by omega), pySpeed,
    show 1 / 2 * (q R + q R) = q R by ring] at hr
  refine ⟨by rcases max_choice |q L| |q R| with e | e <;> rw [e] <;> assumption, fun i => ?_⟩
  have e1 := extend_left hLR q (min_le_right i L)
  have e2 := extend_right hLR q (le_max_right i R)
  rcases hq with m | m
  · have h1 := m (min_le_left i L)
    have h2 := m (le_max_left i R)
    rw [e1] at h1
    rw [e2] at h2
    exact abs_le_max_abs_abs h1 h2
  · have h1 := m (min_le_left i L)
    have h2 := m (le_max_left i R)
    rw [e1] at h1
    rw [e2] at h2
    rw [max_comm]
    exact abs_le_max_abs_abs h2 h1

theorem extend_sorted {L R : ℤ} {q : ℤ → ℝ} (h : Monotone q ∨ Antitone q) :
    Monotone (extend L R q) ∨ Antitone (extend L R q) := by
  have c : Monotone fun i : ℤ => max L (min i R) := fun x y hxy => max_le_max_left _ (min_le_min_right _ hxy)
  exact h.imp (fun m => m.comp c) (fun m => m.comp_monotone c)

/-- A step keeps sorted cells sorted. -/
theorem step_sorted {lam K : ℝ} {p : ℤ → ℝ} (hlam : 0 ≤ lam) (hK : lam * K ≤ 1) (hp : ∀ i, |p i| ≤ K)
    (h : Monotone p ∨ Antitone p) : Monotone (step F lam p) ∨ Antitone (step F lam p) := by
  refine h.imp (fun m => ?_) (fun m => ?_)
  · intro x y hxy
    exact update_mono hlam hK (hp x) (hp y) (m (by omega)) (m hxy) (m (by omega))
  · intro x y hxy
    exact update_mono hlam hK (hp y) (hp x) (m (by omega)) (m hxy) (m (by omega))

/-- **PyClaw's Courant number of at most 1 implies the condition of the rate theorems**, from sorted cells. That the cells
are still sorted at step `k` uses the Courant numbers of the steps before `k` only. -/
theorem accepted_of_pyAccepted {L R : ℤ} (hLR : L ≤ R) {lam : ℕ → ℝ} {u : ℤ → ℝ} (hu : Monotone u ∨ Antitone u) {n : ℕ}
    (h : PyAccepted L R lam u n) : Accepted L R lam u n := by
  have sorted : ∀ k ≤ n, Monotone (windowRun L R lam u k) ∨ Antitone (windowRun L R lam u k) := by
    intro k
    induction k with
    | zero => exact fun _ => hu
    | succ k ih =>
      intro hk
      have hs := extend_sorted (L := L) (R := R) (ih (by omega))
      obtain ⟨h0, h1⟩ := h k (by omega)
      rw [pyRun_eq_windowRun hLR] at h1
      obtain ⟨c1, c2⟩ := cells_of_pyCfl hLR h0 hs h1
      exact step_sorted h0 c1 c2 hs
  intro k hk
  obtain ⟨h0, h1⟩ := h k hk
  rw [pyRun_eq_windowRun hLR] at h1
  obtain ⟨c1, c2⟩ := cells_of_pyCfl hLR h0 (extend_sorted (sorted k hk.le)) h1
  refine ⟨h0, fun i l r => ?_⟩
  have := c2 i
  rw [extend_of_mem l r] at this
  exact (mul_le_mul_of_nonneg_left this h0).trans c1

/-- The other direction needs no sorting: a mean is at most the larger of the two cells. -/
theorem pyAccepted_of_accepted {L R : ℤ} (hLR : L ≤ R) {lam : ℕ → ℝ} {u : ℤ → ℝ} {n : ℕ} (h : Accepted L R lam u n) :
    PyAccepted L R lam u n := by
  intro k hk
  obtain ⟨h0, h1⟩ := h k hk
  refine ⟨h0, ?_⟩
  rw [pyRun_eq_windowRun hLR, pyCfl_le_one_iff h0, ghosts_eq_extend hLR]
  intro i _ _
  have c := fun i : ℤ => h1 (max L (min i R)) (le_max_left _ _) (max_le hLR (min_le_right _ _))
  have t := abs_add_le (extend L R (windowRun L R lam u k) (i + 1)) (extend L R (windowRun L R lam u k) i)
  rw [pySpeed, abs_mul, abs_of_pos (by norm_num : (0 : ℝ) < 1 / 2)]
  have c1 : lam k * |extend L R (windowRun L R lam u k) i| ≤ 1 := c i
  have c2 : lam k * |extend L R (windowRun L R lam u k) (i + 1)| ≤ 1 := c (i + 1)
  have := mul_le_mul_of_nonneg_left t h0
  linarith

theorem pyAccepted_iff {L R : ℤ} (hLR : L ≤ R) {lam : ℕ → ℝ} {u : ℤ → ℝ} (hu : Monotone u ∨ Antitone u) {n : ℕ} :
    PyAccepted L R lam u n ↔ Accepted L R lam u n :=
  ⟨accepted_of_pyAccepted hLR hu, pyAccepted_of_accepted hLR⟩

theorem jump_sorted (a b : ℝ) (j : ℤ) : Monotone (jump a b j) ∨ Antitone (jump a b j) := by
  rcases le_total a b with h | h
  · refine Or.inl fun x y hxy => ?_
    unfold jump
    split_ifs <;> first | exact le_rfl | exact h | omega
  · refine Or.inr fun x y hxy => ?_
    unfold jump
    split_ifs <;> first | exact le_rfl | exact h | omega

/-- **Fixed steps.** If `lam * max |a| |b| ≤ 1`, the Courant number is at most 1 at every step of the run from the
jump. PyClaw then accepts every step if `cfl_max = 1`; with a smaller `cfl_max` it may reject one. -/
theorem pyAccepted_of_fixed {L R : ℤ} (hLR : L ≤ R) {a b lam : ℝ} (hlam : 0 ≤ lam) (h : lam * max |a| |b| ≤ 1) (j : ℤ)
    (n : ℕ) : PyAccepted L R (fun _ => lam) (jump a b j) n := by
  refine pyAccepted_of_accepted hLR fun k _ => ⟨hlam, ?_⟩
  suffices H : ∀ k, (Monotone (windowRun L R (fun _ => lam) (jump a b j) k) ∨
      Antitone (windowRun L R (fun _ => lam) (jump a b j) k)) ∧
      ∀ i, |windowRun L R (fun _ => lam) (jump a b j) k i| ≤ max |a| |b| from
    fun i _ _ => (mul_le_mul_of_nonneg_left ((H k).2 i) hlam).trans h
  intro k
  induction k with
  | zero => exact ⟨jump_sorted a b j, abs_jump_le (le_max_left _ _) (le_max_right _ _) j⟩
  | succ k ih =>
    have hp : ∀ i, |extend L R (windowRun L R (fun _ => lam) (jump a b j) k) i| ≤ max |a| |b| := fun i => ih.2 _
    refine ⟨step_sorted hlam h hp (extend_sorted ih.1), fun i => ?_⟩
    have K0 : abs (max |a| |b|) ≤ max |a| |b| := (abs_of_nonneg ((abs_nonneg a).trans (le_max_left _ _))).le
    have K1 : abs (-max |a| |b|) ≤ max |a| |b| := (abs_neg _).trans_le K0
    have const : ∀ c : ℝ, update F lam c c c = c := fun c => by rw [update]; ring
    have lo := update_mono hlam h K1 (hp i) (abs_le.mp (hp (i - 1))).1 (abs_le.mp (hp i)).1 (abs_le.mp (hp (i + 1))).1
    have hi := update_mono hlam h (hp i) K0 (abs_le.mp (hp (i - 1))).2 (abs_le.mp (hp i)).2 (abs_le.mp (hp (i + 1))).2
    rw [const] at lo hi
    exact abs_le.mpr ⟨lo, hi⟩

/-! ## A jump that does not start on a face -/

theorem shift_right_le {g : ℝ → ℝ} (hg : Monotone g) {m M : ℝ} (hm : ∀ x, m ≤ g x) (hM : ∀ x, g x ≤ M) (A B : ℝ) {e : ℝ}
    (he : 0 ≤ e) : ∫ x in A..B, (g (x + e) - g x) ≤ (M - m) * e := by
  have I : ∀ x y, IntervalIntegrable g volume x y := fun _ _ => hg.intervalIntegrable
  have hs : Monotone fun x => g (x + e) := fun x y h => hg (by linarith)
  rw [integral_sub hs.intervalIntegrable (I _ _), integral_comp_add_right,
    integral_interval_sub_interval_comm (I _ _) (I _ _) (I _ _), integral_symm A (A + e), integral_symm B (B + e)]
  have h1 := integral_mono_on (by linarith : B ≤ B + e) (I _ _) _root_.intervalIntegrable_const fun x _ => hM x
  have h2 := integral_mono_on (by linarith : A ≤ A + e) _root_.intervalIntegrable_const (I _ _) fun x _ => hm x
  rw [intervalIntegral.integral_const, smul_eq_mul] at h1 h2
  linarith

theorem shift_mono {g : ℝ → ℝ} (hg : Monotone g) {m M : ℝ} (hm : ∀ x, m ≤ g x) (hM : ∀ x, g x ≤ M) (A B d : ℝ) :
    ∫ x in A..B, |g x - g (x - d)| ≤ (M - m) * |d| := by
  rcases le_total 0 d with h | h
  · have e : (fun x => |g x - g (x - d)|) = fun x => g (x - d + d) - g (x - d) := by
      funext x
      rw [sub_add_cancel, abs_of_nonneg (sub_nonneg.mpr (hg (by linarith)))]
    rw [e, integral_comp_sub_right (fun y => g (y + d) - g y), abs_of_nonneg h]
    exact shift_right_le hg hm hM _ _ h
  · have e : (fun x => |g x - g (x - d)|) = fun x => g (x + -d) - g x := by
      funext x
      rw [← sub_eq_add_neg, abs_sub_comm, abs_of_nonneg (sub_nonneg.mpr (hg (by linarith)))]
    rw [e, abs_of_nonpos h]
    exact shift_right_le hg hm hM _ _ (by linarith)

theorem fan_mem {a b : ℝ} (hab : a ≤ b) (t x : ℝ) : a ≤ fan a b t x ∧ fan a b t x ≤ b := by
  unfold fan
  split_ifs
  · exact ⟨le_max_left _ _, max_le hab (min_le_left _ _)⟩
  · exact ⟨le_rfl, hab⟩
  · exact ⟨hab, le_rfl⟩

theorem shock_mem {a b : ℝ} (hab : b ≤ a) (t x : ℝ) : b ≤ shock a b t x ∧ shock a b t x ≤ a := by
  unfold shock
  split_ifs
  · exact ⟨hab, le_rfl⟩
  · exact ⟨le_rfl, hab⟩

/-- **Moving the jump.** Over any window the exact solution and its copy moved by `d` differ by at most `|a - b| |d|`. -/
theorem jumpSolution_shift (a b t A B d : ℝ) :
    ∫ x in A..B, |jumpSolution a b t x - jumpSolution a b t (x - d)| ≤ |a - b| * |d| := by
  unfold jumpSolution
  split_ifs with h
  · rw [abs_sub_comm a b, abs_of_pos (sub_pos.mpr h)]
    exact shift_mono (fan_mono h.le t) (fun x => (fan_mem h.le t x).1) (fun x => (fan_mem h.le t x).2) A B d
  · have h' := not_lt.mp h
    rw [abs_of_nonneg (sub_nonneg.mpr h')]
    have := shift_mono (shock_anti h' t).neg (fun x => neg_le_neg (shock_mem h' t x).2)
      (fun x => neg_le_neg (shock_mem h' t x).1) A B d
    simp only [neg_sub_neg] at this
    simp only [abs_sub_comm (shock a b t _) (shock a b t (_ - d))]
    linarith

/-- The cells of the window put together. -/
theorem sum_cells {g : ℝ → ℝ} (hg : ∀ x y, IntervalIntegrable g volume x y) (dx : ℝ) (L j : ℤ) (m : ℕ) :
    ∑ i ∈ Icc L (L + m), ∫ x in (((i : ℝ) - j - 1) * dx)..(((i : ℝ) - j) * dx), g x =
      ∫ x in (((L : ℝ) - j - 1) * dx)..(((L : ℝ) + m - j) * dx), g x := by
  induction m with
  | zero => simp
  | succ m ih =>
    have e : Icc L (L + ((m + 1 : ℕ) : ℤ)) = insert (L + m + 1) (Icc L (L + (m : ℤ))) := by
      ext i
      simp only [mem_insert, mem_Icc]
      omega
    rw [e, sum_insert (by simp), ih, add_comm]
    push_cast
    rw [show ((L : ℝ) + m + 1 - j - 1) * dx = ((L : ℝ) + m - j) * dx by ring,
      show ((L : ℝ) + (m + 1) - j) * dx = ((L : ℝ) + m + 1 - j) * dx by ring]
    exact integral_add_adjacent_intervals (hg _ _) (hg _ _)

theorem jumpSolution_diff_integrable (a b t d x y : ℝ) :
    IntervalIntegrable (fun x => |jumpSolution a b t x - jumpSolution a b t (x - d)|) volume x y := by
  have I : ∀ x y, IntervalIntegrable (jumpSolution a b t) volume x y := fun x y => by
    unfold jumpSolution
    split_ifs with h
    · exact (fan_mono h.le t).intervalIntegrable
    · exact (shock_anti (not_lt.mp h) t).intervalIntegrable
  have J := (I (x - d) (y - d)).comp_sub_right d
  rw [sub_add_cancel, sub_add_cancel] at J
  exact ((I x y).sub J).abs

theorem jumpSolution_shift_integrable (a b t d c x y : ℝ) :
    IntervalIntegrable (fun x => |c - jumpSolution a b t (x - d)|) volume x y := by
  have J := (jumpSolution_integrable a b t c (x - d) (y - d)).comp_sub_right d
  rwa [sub_add_cancel, sub_add_cancel] at J

/-- The window error against the exact solution moved by `d`. -/
theorem l1Dist_shift {L R : ℤ} (hLR : L ≤ R) (j : ℤ) {dx : ℝ} (hdx : 0 < dx) (a b t d : ℝ) (v : ℤ → ℝ) :
    l1Dist L j R dx (fun x => jumpSolution a b t (x - d)) v ≤ l1Dist L j R dx (jumpSolution a b t) v + |a - b| * |d| := by
  obtain ⟨m, rfl⟩ := Int.le.dest hLR
  have total := jumpSolution_shift a b t (((L : ℝ) - j - 1) * dx) (((L : ℝ) + m - j) * dx) d
  rw [← sum_cells (jumpSolution_diff_integrable a b t d) dx L j m] at total
  refine le_trans ?_ (add_le_add_right total _)
  unfold l1Dist
  rw [← sum_add_distrib]
  refine sum_le_sum fun i _ => ?_
  have le : ((i : ℝ) - j - 1) * dx ≤ ((i : ℝ) - j) * dx := mul_le_mul_of_nonneg_right (by linarith) hdx.le
  rw [← integral_add (jumpSolution_integrable a b t _ _ _) (jumpSolution_diff_integrable a b t d _ _)]
  exact integral_mono_on le (jumpSolution_shift_integrable a b t d _ _ _)
    ((jumpSolution_integrable a b t _ _ _).add (jumpSolution_diff_integrable a b t d _ _)) fun x _ => abs_sub_le _ _ _

/-! ## The theorem -/

/-- Every time from the start to the end of the last step lies in some step `m`. At the last time `m = n` serves. -/
theorem step_at_time {dx t : ℝ} {lam : ℕ → ℝ} (n : ℕ) (h0 : 0 ≤ t) (h1 : t ≤ dx * ∑ k ∈ range n, lam k) :
    ∃ m ≤ n, dx * ∑ k ∈ range m, lam k ≤ t ∧ t ≤ dx * ∑ k ∈ range (min (m + 1) n), lam k := by
  induction n with
  | zero => exact ⟨0, le_rfl, by simpa using h0, by simpa using h1⟩
  | succ n ih =>
    rcases le_total t (dx * ∑ k ∈ range n, lam k) with h | h
    · obtain ⟨m, hm, l, r⟩ := ih h
      rcases hm.lt_or_eq with e | e
      · exact ⟨m, by omega, l, by rwa [min_eq_left (by omega)] at r ⊢⟩
      · subst e
        rw [min_eq_right (by omega)] at r
        have : t = dx * ∑ k ∈ range m, lam k := le_antisymm r l
        rcases le_total t (dx * ∑ k ∈ range (m + 1), lam k) with h' | h'
        · exact ⟨m, by omega, l, by rwa [min_self]⟩
        · exact ⟨m + 1, le_rfl, h', by rwa [min_eq_right (by omega)]⟩
    · exact ⟨n, by omega, h, by rwa [min_self]⟩

/-- The bound with the coordinate 0 on the starting face, between the cells `j` and `j + 1`, and the exact jump at `d`. -/
theorem face_bound {L j R : ℤ} {a b dx t d : ℝ} {lam : ℕ → ℝ} (hL : L ≤ j) (hR : j < R) (hab : a ≠ b)
    (hE : a ≤ 0 ∨ 0 ≤ b) (hdx : 0 < dx) {e : ℝ} (hd : |d| ≤ dx / 2 + e) {n m : ℕ} (hacc : PyAccepted L R lam (jump a b j) n)
    (hm : m ≤ n) (h1 : dx * ∑ k ∈ range m, lam k ≤ t) (h2 : t ≤ dx * ∑ k ∈ range (min (m + 1) n), lam k) :
    l1Dist L j R dx (fun x => jumpSolution a b t (x - d)) (pyRun L R lam (jump a b j) m) ≤
      |a - b| * (√(max |a| |b| * t * dx) + 3 / 2 * dx + e) := by
  have hLR : L ≤ R := by omega
  have acc := accepted_of_pyAccepted hLR (jump_sorted a b j) hacc
  rw [pyRun_eq_windowRun hLR]
  have core : l1Dist L j R dx (jumpSolution a b t) (windowRun L R lam (jump a b j) m) ≤
      |a - b| * (√(max |a| |b| * t * dx) + dx) := by
    rcases hm.lt_or_eq with c | c
    · rw [min_eq_left (by omega)] at h2
      have acc' : Accepted L R lam (jump a b j) (m + 1) := fun k hk => acc k (by omega)
      rcases lt_or_gt_of_ne hab with h | h
      · rw [jumpSolution, if_pos h, ← l1Error_eq_l1Dist, abs_sub_comm a b, abs_of_pos (sub_pos.mpr h)]
        exact fan_rate_between hL hR h hdx m acc' h1 h2
      · rw [jumpSolution, if_neg h.not_gt, abs_of_pos (sub_pos.mpr h)]
        exact shock_rate_between hL hR h hE hdx m acc' h1 h2
    · subst c
      rw [min_eq_right (by omega)] at h2
      have r := jump_rate hL hR hab hE hdx m acc
      rw [le_antisymm h1 h2] at r
      exact r.trans (mul_le_mul_of_nonneg_left (by linarith) (abs_nonneg _))
  have s := l1Dist_shift hLR j hdx a b t d (windowRun L R lam (jump a b j) m)
  have := mul_le_mul_of_nonneg_left hd (abs_nonneg (a - b))
  linarith

/-- The grid data of a jump at `x0`: cell `i` covers `X + i dx` to `X + (i + 1) dx`; it holds `a` if its centre is left
of `x0`, `b` if right of it, and one of the two if the centre is `x0`. -/
def JumpData (L R : ℤ) (X dx a b x0 : ℝ) (u : ℤ → ℝ) : Prop :=
  ∀ i, L ≤ i → i ≤ R → (X + (i + 1 / 2) * dx < x0 → u i = a) ∧ (x0 < X + (i + 1 / 2) * dx → u i = b) ∧
    (u i = a ∨ u i = b)

/-- The same with a doubt `e` about the side: a cell whose centre is within `e` of `x0` may hold either value. -/
def JumpDataNear (L R : ℤ) (X dx a b x0 e : ℝ) (u : ℤ → ℝ) : Prop :=
  ∀ i, L ≤ i → i ≤ R → (X + (i + 1 / 2) * dx < x0 - e → u i = a) ∧ (x0 + e < X + (i + 1 / 2) * dx → u i = b) ∧
    (u i = a ∨ u i = b)

/-- Such data are a jump at a face within `dx / 2 + e` of `x0`, if only one centre can be in doubt. -/
theorem JumpDataNear.face {L R : ℤ} {X dx a b x0 e : ℝ} {u : ℤ → ℝ} (h : JumpDataNear L R X dx a b x0 e u) (hab : a ≠ b)
    (hdx : 0 < dx) (he : 2 * e < dx) (hLR : L ≤ R) (hL : u L = a) (hR : u R = b) :
    ∃ j, L ≤ j ∧ j < R ∧ (∀ i, L ≤ i → i ≤ R → u i = jump a b j i) ∧ |x0 - (X + (j + 1) * dx)| ≤ dx / 2 + e := by
  obtain ⟨j, ⟨h1, h2, h3⟩, top⟩ := Int.exists_greatest_of_bdd (P := fun i => L ≤ i ∧ i ≤ R ∧ u i = a)
    ⟨R, fun i hi => hi.2.1⟩ ⟨L, le_rfl, hLR, hL⟩
  have jR : j < R := lt_of_le_of_ne h2 fun c => hab (by rw [← h3, c, hR])
  have c1 : X + ((j : ℝ) + 1 / 2) * dx ≤ x0 + e := by
    by_contra hc
    exact hab (h3.symm.trans ((h j h1 h2).2.1 (not_le.mp hc)))
  have c2 : x0 - e ≤ X + (((j + 1 : ℤ) : ℝ) + 1 / 2) * dx := by
    by_contra hc
    have := top (j + 1) ⟨by omega, by omega, (h (j + 1) (by omega) (by omega)).1 (not_le.mp hc)⟩
    omega
  refine ⟨j, h1, jR, fun i l r => ?_, ?_⟩
  · rcases le_or_gt i j with c | c
    · rw [jump_left c]
      rcases c.lt_or_eq with c | c
      · refine (h i l r).1 ?_
        have : (i : ℝ) + 1 ≤ j := by exact_mod_cast c
        have := mul_le_mul_of_nonneg_right this hdx.le
        linarith
      · rw [c, h3]
    · rw [jump_right c]
      exact (h i l r).2.2.resolve_left fun ha => absurd (top i ⟨l, r, ha⟩) (by omega)
  · push_cast at c2
    rw [abs_le]
    constructor <;> linarith

theorem ghosts_congr {L R : ℤ} (hLR : L ≤ R) {u v : ℤ → ℝ} (h : ∀ i, L ≤ i → i ≤ R → u i = v i) :
    ghosts L R u = ghosts L R v := by
  funext i
  unfold ghosts
  split_ifs
  · exact h L le_rfl hLR
  · exact h R hLR le_rfl
  · exact h i (by omega) (by omega)

/-- The run reads only the window cells of its starting data. -/
theorem pyRun_congr {L R : ℤ} (hLR : L ≤ R) {u v : ℤ → ℝ} (lam : ℕ → ℝ) (h : ∀ i, L ≤ i → i ≤ R → u i = v i) (n : ℕ) :
    ∀ i, L ≤ i → i ≤ R → pyRun L R lam u n i = pyRun L R lam v n i := by
  induction n with
  | zero => exact h
  | succ n ih =>
    intro i _ _
    simp only [pyRun, pyStep, ghosts_congr hLR ih]

/-- Statement N with a doubt `e < dx / 2` about which centre is left of `x0`. The report uses it when `x0` is within
rounding of a centre; `e = 0` is `pyclaw_jump_bound`. -/
theorem pyclaw_jump_bound_near {L R : ℤ} {X dx a b x0 e t : ℝ} {u : ℤ → ℝ} {lam : ℕ → ℝ} (hdx : 0 < dx) (hab : a ≠ b)
    (hE : a ≤ 0 ∨ 0 ≤ b) (hLR : L ≤ R) (he : 2 * e < dx) (hu : JumpDataNear L R X dx a b x0 e u) (hL : u L = a)
    (hR : u R = b) {n m : ℕ} (hacc : PyAccepted L R lam u n) (hm : m ≤ n) (h1 : dx * ∑ k ∈ range m, lam k ≤ t)
    (h2 : t ≤ dx * ∑ k ∈ range (min (m + 1) n), lam k) :
    ∑ i ∈ Icc L R, ∫ x in (X + i * dx)..(X + (i + 1) * dx), |pyRun L R lam u m i - jumpSolution a b t (x - x0)| ≤
      |a - b| * (√(max |a| |b| * t * dx) + 3 / 2 * dx + e) := by
  obtain ⟨j, j1, j2, hj, hd⟩ := hu.face hab hdx he hLR hL hR
  have acc : PyAccepted L R lam (jump a b j) n := fun k hk => by
    refine ⟨(hacc k hk).1, ?_⟩
    have := (hacc k hk).2
    rwa [pyCfl, ghosts_congr hLR (pyRun_congr hLR lam hj k)] at this
  refine le_of_eq_of_le ?_ (face_bound j1 j2 hab hE hdx hd acc hm h1 h2)
  refine sum_congr rfl fun i hi => ?_
  obtain ⟨l, r⟩ := mem_Icc.mp hi
  rw [pyRun_congr hLR lam hj m i l r]
  have s := integral_comp_add_right (a := ((i : ℝ) - j - 1) * dx) (b := ((i : ℝ) - j) * dx)
    (fun x => |pyRun L R lam (jump a b j) m i - jumpSolution a b t (x - x0)|) (X + (j + 1) * dx)
  rw [show ((i : ℝ) - j - 1) * dx + (X + (j + 1) * dx) = X + i * dx by ring,
    show ((i : ℝ) - j) * dx + (X + (j + 1) * dx) = X + (i + 1) * dx by ring] at s
  rw [← s]
  refine integral_congr fun x _ => ?_
  simp only
  rw [show x + (X + (j + 1) * dx) - x0 = x - (x0 - (X + (j + 1) * dx)) by ring]

/-- **Statement N.** PyClaw's first-order run with the entropy fix and `extrap` ghost cells, over the real numbers, on
the cells `L, ..., R` of width `dx`, the first point of cell `i` being `X + i dx`. It starts from one jump `a | b` at
`x0`, `a ≠ b`, `a ≤ 0` or `b ≥ 0`, with at least one cell on each side. If none of the first `n` steps goes back
in time and each has a Courant number of at most 1 (so for steps PyClaw accepts with `cfl_max ≤ 1`), then at
every time `t` from step `m` to the next (`m = n`: at the last time) the `L1` distance over the window from the values
of step `m` to the exact fan or shock from `x0` is at most `|a - b| (√(M t dx) + (3/2) dx)`,
`M = max |a| |b|`. By `step_at_time` this covers every `t` from 0 to the end of the last step. -/
theorem pyclaw_jump_bound {L R : ℤ} {X dx a b x0 t : ℝ} {u : ℤ → ℝ} {lam : ℕ → ℝ} (hdx : 0 < dx) (hab : a ≠ b)
    (hE : a ≤ 0 ∨ 0 ≤ b) (hLR : L ≤ R) (hu : JumpData L R X dx a b x0 u) (hL : u L = a) (hR : u R = b) {n m : ℕ}
    (hacc : PyAccepted L R lam u n) (hm : m ≤ n) (h1 : dx * ∑ k ∈ range m, lam k ≤ t)
    (h2 : t ≤ dx * ∑ k ∈ range (min (m + 1) n), lam k) :
    ∑ i ∈ Icc L R, ∫ x in (X + i * dx)..(X + (i + 1) * dx), |pyRun L R lam u m i - jumpSolution a b t (x - x0)| ≤
      |a - b| * (√(max |a| |b| * t * dx) + 3 / 2 * dx) := by
  have near : JumpDataNear L R X dx a b x0 0 u := fun i l r => by simpa only [sub_zero, add_zero] using hu i l r
  have := pyclaw_jump_bound_near hdx hab hE hLR (by linarith) near hL hR hacc hm h1 h2
  rwa [add_zero] at this

/-- The hypotheses can be met with steps that move the cells: the jump from `2` to `1` at `1.2` on three unit cells, with
the ratios `1/2, 1/2, 1/4`. `1.2` is not a face; the grid data jump at the face `1`. -/
theorem pyclaw_jump_example : ∃ lam : ℕ → ℝ, JumpData 0 2 0 1 2 1 (6 / 5) (jump 2 1 0) ∧
    PyAccepted 0 2 lam (jump 2 1 0) 3 ∧ (∀ k < 3, 0 < lam k) ∧ pyRun 0 2 lam (jump 2 1 0) 1 1 = 7 / 4 := by
  obtain ⟨lam, h, e, -⟩ := shock_rate_example
  refine ⟨lam, fun i h0 h1 => ?_, pyAccepted_of_accepted (by norm_num) fun k hk => ⟨(h k hk).1.le, (h k hk).2⟩,
    fun k hk => (h k hk).1, by rw [pyRun_eq_windowRun (by norm_num), e]⟩
  interval_cases i <;> norm_num [jump]

/-! ## Axioms -/

#print axioms amdq_eq
#print axioms apdq_eq
#print axioms pyRun_eq_windowRun
#print axioms accepted_of_pyAccepted
#print axioms pyAccepted_iff
#print axioms pyAccepted_of_fixed
#print axioms jumpSolution_shift
#print axioms step_at_time
#print axioms JumpDataNear.face
#print axioms pyclaw_jump_bound_near
#print axioms pyclaw_jump_bound
#print axioms pyclaw_jump_example

end BurgersGodunov
