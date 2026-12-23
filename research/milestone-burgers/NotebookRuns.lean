import VariableDt

/-!
# Signs, inflow, window and rarefaction bound for Godunov runs of Burgers' equation from one jump

Steps 1, 2, 3 and 6 of the argument in research/milestone-burgers/NOTEBOOK_RUNS_STATEMENT.md, and a range lemma. The
data are `jump a b j`: `a` in the cells `i ≤ j`, `b` in the cells `i > j`. `run lam u n` is the run on the whole line of
VariableDt.lean, with the ratio `lam k` = (time step)/(cell width) at step `k`.

* step 1, signs: `run_right_nonneg`, `run_left_nonpos`
* step 2, inflow: `run_left_eq`, `run_right_eq`
* step 3, the run on a window with copied end cells is the whole-line run there: `windowRun_eq_run`;
  `windowRun_ne_run` shows for one `a > 0 > b` that the hypothesis `a ≤ 0 ∨ 0 ≤ b` cannot be dropped
* step 6, a rarefaction against linear upwind: `run_mono_cell`, `rarefaction_le`, `rarefaction_le_mirror`
* range under the local CFL condition: `windowRun_mem_range`, `windowRun_no_sign_change`

In every theorem about step `n` the hypotheses on `lam` are for the steps `k < n` only, those that were used.
The theorems named `..._example` and `windowRun_local_cfl` show that the hypotheses can be met.

Not covered: steps 4, 5 and 7 to 10 of the note (what the step control gives, the solution of the linear scheme, the
CFL bound for rarefactions, convergence), PyClaw, and floating point. All is over the real numbers.

Checked by check_notebook_runs.py, which records the run in NotebookRuns.check.json. Not part of the PhysVerify library.
-/

namespace BurgersGodunov

/-! ## Definitions -/

/-- One jump: `a` in the cells `i ≤ j`, `b` in the cells `i > j`. -/
noncomputable def jump (a b : ℝ) (j i : ℤ) : ℝ := if i ≤ j then a else b

/-- The cells of the window `[L, R]`, with the end cells copied to all cells outside. -/
def extend (L R : ℤ) (w : ℤ → ℝ) (i : ℤ) : ℝ := w (max L (min i R))

/-- The run on the window `[L, R]`: each step first copies the end cells outwards, then applies `step`. Only its values
at `L ≤ i ≤ R` mean anything; the others are overwritten by `extend` before they are read. -/
noncomputable def windowRun (L R : ℤ) (lam : ℕ → ℝ) (u : ℤ → ℝ) : ℕ → ℤ → ℝ
  | 0 => u
  | n + 1 => step F (lam n) (extend L R (windowRun L R lam u n))

/-- Linear upwind at the ratios `nu n`, on the cells `i ≥ 1`, from 0, with the inflow value `J`. The value at `i = 0`
is not used. -/
noncomputable def upwind (nu : ℕ → ℝ) (J : ℝ) : ℕ → ℕ → ℝ
  | 0, _ => 0
  | n + 1, i => (1 - nu n) * upwind nu J n i + nu n * (if i = 1 then J else upwind nu J n (i - 1))

theorem jump_left {a b : ℝ} {j i : ℤ} (h : i ≤ j) : jump a b j i = a := if_pos h

theorem jump_right {a b : ℝ} {j i : ℤ} (h : j < i) : jump a b j i = b := if_neg (not_le.mpr h)

theorem abs_jump_le {a b M : ℝ} (ha : |a| ≤ M) (hb : |b| ≤ M) (j i : ℤ) : |jump a b j i| ≤ M := by
  unfold jump
  split_ifs <;> assumption

theorem extend_of_mem {L R i : ℤ} (hL : L ≤ i) (hR : i ≤ R) (w : ℤ → ℝ) : extend L R w i = w i := by
  rw [extend, min_eq_left hR, max_eq_right hL]

/-! ## The flux by signs, and the mirror x → -x, u → -u -/

theorem F_of_right_nonneg {l r : ℝ} (hr : 0 ≤ r) : F l r = (max l 0) ^ 2 / 2 := by
  rw [F_eq_max, min_eq_right hr, max_eq_left (by simp)]

theorem F_of_left_nonpos {l r : ℝ} (hl : l ≤ 0) : F l r = (min r 0) ^ 2 / 2 := by
  rw [F_eq_max, max_eq_right hl, max_eq_right (by simpa using sq_nonneg (min r 0))]

theorem F_neg (l r : ℝ) : F (-r) (-l) = F l r := by
  have h1 : max (-r) 0 = -min r 0 := by rw [← neg_zero, max_neg_neg, neg_zero]
  have h2 : min (-l) 0 = -max l 0 := by rw [← neg_zero, min_neg_neg, neg_zero]
  rw [F_eq_max, F_eq_max, h1, h2, neg_sq, neg_sq, max_comm]

/-- The mirror image of a run is the run of the mirror image. -/
theorem run_mirror (lam : ℕ → ℝ) (u : ℤ → ℝ) (c : ℤ) (n : ℕ) :
    ∀ i, run lam (fun i => -u (c - i)) n i = -run lam u n (c - i) := by
  induction n with
  | zero => exact fun i => rfl
  | succ n ih =>
    intro i
    simp only [run, step, update, ih, F_neg]
    rw [show c - (i - 1) = c - i + 1 by ring, show c - (i + 1) = c - i - 1 by ring]
    ring

theorem jump_mirror (a b : ℝ) (j : ℤ) : jump (-b) (-a) j = fun i => -jump a b j (2 * j + 1 - i) := by
  funext i
  rcases le_or_gt i j with h | h
  · rw [jump_left h, jump_right (by omega)]
  · rw [jump_right h, jump_left (by omega)]

/-- The mirror for one jump: cell `i` of the run from `(a, b)` is minus cell `2 j + 1 - i` of the run from `(-b, -a)`. -/
theorem run_jump_mirror (lam : ℕ → ℝ) (a b : ℝ) (j : ℤ) (n : ℕ) (i : ℤ) :
    run lam (jump a b j) n i = -run lam (jump (-b) (-a) j) n (2 * j + 1 - i) := by
  rw [jump_mirror, run_mirror, neg_neg, sub_sub_cancel]

/-! ## Bounds that use the steps `k < n` only -/

/-- `abs_run_le` with the hypotheses for the used steps only. -/
theorem abs_run_le_used {M : ℝ} {lam : ℕ → ℝ} {u : ℤ → ℝ} (hu : ∀ i, |u i| ≤ M) (n : ℕ)
    (hlam : ∀ k < n, 0 ≤ lam k) (hcfl : ∀ k < n, lam k * M ≤ 1) : ∀ i, |run lam u n i| ≤ M := by
  induction n with
  | zero => exact hu
  | succ n ih =>
    exact abs_step_le (ih (fun k hk => hlam k (hk.trans n.lt_succ_self)) fun k hk => hcfl k (hk.trans n.lt_succ_self))
      (hlam n n.lt_succ_self) (hcfl n n.lt_succ_self)

/-! ## Step 1: signs -/

/-- **Signs.** If `b ≥ 0`, the cells right of the jump stay `≥ 0`. -/
theorem run_right_nonneg {a b M : ℝ} {lam : ℕ → ℝ} {j : ℤ} (ha : |a| ≤ M) (hb : |b| ≤ M) (hb0 : 0 ≤ b) (n : ℕ)
    (hlam : ∀ k < n, 0 ≤ lam k) (hcfl : ∀ k < n, lam k * M ≤ 1) :
    ∀ i, j < i → 0 ≤ run lam (jump a b j) n i := by
  induction n with
  | zero => exact fun i hi => hb0.trans_eq (jump_right hi).symm
  | succ n ih =>
    intro i hi
    have hlam' : ∀ k < n, 0 ≤ lam k := fun k hk => hlam k (hk.trans n.lt_succ_self)
    have hcfl' : ∀ k < n, lam k * M ≤ 1 := fun k hk => hcfl k (hk.trans n.lt_succ_self)
    have q0 := ih hlam' hcfl' i hi
    have r0 := ih hlam' hcfl' (i + 1) (by omega)
    have qM := (abs_le.mp (abs_run_le_used (abs_jump_le ha hb j) n hlam' hcfl' i)).2
    simp only [run, step, update]
    generalize run lam (jump a b j) n i = q at *
    rw [F_of_right_nonneg r0, F_of_right_nonneg q0, max_eq_left q0]
    have l0 := hlam n n.lt_succ_self
    have h1 : lam n * q ≤ 1 := (mul_le_mul_of_nonneg_left qM l0).trans (hcfl n n.lt_succ_self)
    have h2 := mul_le_mul_of_nonneg_right h1 q0
    have h3 := mul_nonneg l0 (sq_nonneg (max (run lam (jump a b j) n (i - 1)) 0))
    linarith

/-- **Signs, mirror.** If `a ≤ 0`, the cells left of the jump stay `≤ 0`. -/
theorem run_left_nonpos {a b M : ℝ} {lam : ℕ → ℝ} {j : ℤ} (ha : |a| ≤ M) (hb : |b| ≤ M) (ha0 : a ≤ 0) (n : ℕ)
    (hlam : ∀ k < n, 0 ≤ lam k) (hcfl : ∀ k < n, lam k * M ≤ 1) :
    ∀ i, i ≤ j → run lam (jump a b j) n i ≤ 0 := by
  intro i hi
  rw [run_jump_mirror]
  exact neg_nonpos.mpr (run_right_nonneg (by rwa [abs_neg]) (by rwa [abs_neg]) (neg_nonneg.mpr ha0) n hlam hcfl _
    (by omega))

/-! ## Step 2: inflow -/

/-- **Inflow.** If `a > 0` and `b ≥ 0`, the cells left of the jump keep the value `a`. -/
theorem run_left_eq {a b M : ℝ} {lam : ℕ → ℝ} {j : ℤ} (ha : |a| ≤ M) (hb : |b| ≤ M) (ha0 : 0 < a) (hb0 : 0 ≤ b) (n : ℕ)
    (hlam : ∀ k < n, 0 ≤ lam k) (hcfl : ∀ k < n, lam k * M ≤ 1) :
    ∀ i, i ≤ j → run lam (jump a b j) n i = a := by
  induction n with
  | zero => exact fun i hi => jump_left hi
  | succ n ih =>
    intro i hi
    have hlam' : ∀ k < n, 0 ≤ lam k := fun k hk => hlam k (hk.trans n.lt_succ_self)
    have hcfl' : ∀ k < n, lam k * M ≤ 1 := fun k hk => hcfl k (hk.trans n.lt_succ_self)
    have r0 : 0 ≤ run lam (jump a b j) n (i + 1) := by
      rcases le_or_gt (i + 1) j with h | h
      · exact ha0.le.trans_eq (ih hlam' hcfl' _ h).symm
      · exact run_right_nonneg ha hb hb0 n hlam' hcfl' _ h
    simp only [run, step, update]
    rw [ih hlam' hcfl' i hi, ih hlam' hcfl' (i - 1) (by omega), F_of_right_nonneg r0, F_of_right_nonneg ha0.le]
    ring

/-- **Inflow, mirror.** If `a ≤ 0` and `b < 0`, the cells right of the jump keep the value `b`. -/
theorem run_right_eq {a b M : ℝ} {lam : ℕ → ℝ} {j : ℤ} (ha : |a| ≤ M) (hb : |b| ≤ M) (ha0 : a ≤ 0) (hb0 : b < 0) (n : ℕ)
    (hlam : ∀ k < n, 0 ≤ lam k) (hcfl : ∀ k < n, lam k * M ≤ 1) :
    ∀ i, j < i → run lam (jump a b j) n i = b := by
  intro i hi
  rw [run_jump_mirror, run_left_eq (M := M) (by rwa [abs_neg]) (by rwa [abs_neg]) (neg_pos.mpr hb0)
    (neg_nonneg.mpr ha0) n hlam hcfl _ (by omega), neg_neg]

/-! ## Step 3: the window -/

/-- **Window.** If `a ≤ 0` or `b ≥ 0`, and the jump is inside the window, the run on the window with copied end cells is
the whole-line run there. Nothing is assumed about the number of steps or the size of the window. -/
theorem windowRun_eq_run {a b M : ℝ} {lam : ℕ → ℝ} {L R j : ℤ} (hL : L ≤ j) (hR : j < R) (ha : |a| ≤ M) (hb : |b| ≤ M)
    (hab : a ≤ 0 ∨ 0 ≤ b) (n : ℕ) (hlam : ∀ k < n, 0 ≤ lam k) (hcfl : ∀ k < n, lam k * M ≤ 1) :
    ∀ i, L ≤ i → i ≤ R → windowRun L R lam (jump a b j) n i = run lam (jump a b j) n i := by
  induction n with
  | zero => exact fun _ _ _ => rfl
  | succ n ih =>
    intro i hi hi'
    have hlam' : ∀ k < n, 0 ≤ lam k := fun k hk => hlam k (hk.trans n.lt_succ_self)
    have hcfl' : ∀ k < n, lam k * M ≤ 1 := fun k hk => hcfl k (hk.trans n.lt_succ_self)
    have ih := ih hlam' hcfl'
    have pos := fun h : 0 ≤ b => run_right_nonneg (j := j) ha hb h n hlam' hcfl'
    have neg := fun h : a ≤ 0 => run_left_nonpos (j := j) ha hb h n hlam' hcfl'
    -- the flux at the right face of each window cell, the right end included
    have right : F (extend L R (windowRun L R lam (jump a b j) n) i)
        (extend L R (windowRun L R lam (jump a b j) n) (i + 1)) =
        F (run lam (jump a b j) n i) (run lam (jump a b j) n (i + 1)) := by
      rw [extend_of_mem hi hi', ih i hi hi']
      rcases hi'.lt_or_eq with h | rfl
      · rw [extend_of_mem (by omega) (by omega), ih _ (by omega) (by omega)]
      · rw [extend, min_eq_right (by omega), max_eq_right hi, ih i hi le_rfl]
        rcases le_or_gt 0 b with h | h
        · rw [F_of_right_nonneg (pos h i hR), F_of_right_nonneg (pos h (i + 1) (by omega))]
        · have eq := run_right_eq (j := j) ha hb (hab.resolve_right (not_le.mpr h)) h n hlam' hcfl'
          rw [eq i hR, eq (i + 1) (by omega)]
    -- the flux at the left face of each window cell, the left end included
    have left : F (extend L R (windowRun L R lam (jump a b j) n) (i - 1))
        (extend L R (windowRun L R lam (jump a b j) n) i) =
        F (run lam (jump a b j) n (i - 1)) (run lam (jump a b j) n i) := by
      rw [extend_of_mem hi hi', ih i hi hi']
      rcases hi.lt_or_eq with h | rfl
      · rw [extend_of_mem (by omega) (by omega), ih _ (by omega) (by omega)]
      · rw [extend, max_eq_left (by omega), ih L le_rfl hi']
        rcases le_or_gt a 0 with h | h
        · rw [F_of_left_nonpos (neg h L hL), F_of_left_nonpos (neg h (L - 1) (by omega))]
        · have eq := run_left_eq (j := j) ha hb h (hab.resolve_left (not_le.mpr h)) n hlam' hcfl'
          rw [eq L hL, eq (L - 1) (by omega)]
    simp only [windowRun, run, step, update]
    rw [right, left, extend_of_mem hi hi', ih i hi hi']

/-- The hypothesis `a ≤ 0 ∨ 0 ≤ b` of `windowRun_eq_run` cannot be dropped: `a = 2`, `b = -1`, `M = 2`, `lam = 1/2`,
the window of the two cells 0 and 1, two steps. In cell 1 the whole-line run has 1/2, the window run 47/64. -/
theorem windowRun_ne_run :
    run (fun _ => 1 / 2) (jump 2 (-1) 0) 2 1 = 1 / 2 ∧
      windowRun 0 1 (fun _ => 1 / 2) (jump 2 (-1) 0) 2 1 = 47 / 64 := by
  constructor <;>
    norm_num [run, windowRun, extend, step, update, jump, F_eq_max, max_def, min_def]

/-! ## Range under the local CFL condition -/

/-- One update stays between the least and the largest of its three cells, if each satisfies the CFL condition. -/
theorem update_mem_range {lam m K p q r : ℝ} (hlam : 0 ≤ lam) (cp : lam * |p| ≤ 1) (cq : lam * |q| ≤ 1)
    (cr : lam * |r| ≤ 1) (hp : p ∈ Set.Icc m K) (hq : q ∈ Set.Icc m K) (hr : r ∈ Set.Icc m K) :
    update F lam p q r ∈ Set.Icc m K := by
  have flat : ∀ k, update F lam k k k = k := fun k => by simp only [update]; ring
  set s := max |p| (max |q| |r|) with hs
  have a : |p| ≤ s := le_max_left _ _
  have b : |q| ≤ s := (le_max_left _ _).trans (le_max_right _ _)
  have c : |r| ≤ s := (le_max_right _ _).trans (le_max_right _ _)
  have cs : lam * s ≤ 1 := by
    rw [hs, mul_max_of_nonneg _ _ hlam, mul_max_of_nonneg _ _ hlam]
    exact max_le cp (max_le cq cr)
  have lo := update_mono hlam cs (b := min p (min q r))
    (abs_le.mpr ⟨le_min (abs_le.mp a).1 (le_min (abs_le.mp b).1 (abs_le.mp c).1),
      (min_le_left _ _).trans (abs_le.mp a).2⟩) b
    (min_le_left p (min q r)) ((min_le_right _ _).trans (min_le_left _ _)) ((min_le_right p _).trans (min_le_right q r))
  have hi := update_mono hlam cs (b' := max p (max q r)) b
    (abs_le.mpr ⟨(abs_le.mp a).1.trans (le_max_left _ _),
      max_le (abs_le.mp a).2 (max_le (abs_le.mp b).2 (abs_le.mp c).2)⟩)
    (le_max_left p (max q r)) ((le_max_left _ _).trans (le_max_right _ _)) ((le_max_right q r).trans (le_max_right p _))
  rw [flat] at lo hi
  exact ⟨(le_min hp.1 (le_min hq.1 hr.1)).trans lo, hi.trans (max_le hp.2 (max_le hq.2 hr.2))⟩

/-- **Range.** If at each used step every window cell satisfies `lam k * |cell| ≤ 1`, all window cells stay between
`min a b` and `max a b`. No bound `M` and no sign is assumed. -/
theorem windowRun_mem_range {a b : ℝ} {lam : ℕ → ℝ} {L R j : ℤ} (hLR : L ≤ R) (n : ℕ) (hlam : ∀ k < n, 0 ≤ lam k)
    (hcfl : ∀ k < n, ∀ i, L ≤ i → i ≤ R → lam k * |windowRun L R lam (jump a b j) k i| ≤ 1) :
    ∀ i, L ≤ i → i ≤ R → windowRun L R lam (jump a b j) n i ∈ Set.Icc (min a b) (max a b) := by
  induction n with
  | zero =>
    intro i _ _
    simp only [windowRun, jump]
    split_ifs
    · exact ⟨min_le_left _ _, le_max_left _ _⟩
    · exact ⟨min_le_right _ _, le_max_right _ _⟩
  | succ n ih =>
    intro i _ _
    have ih := ih (fun k hk => hlam k (hk.trans n.lt_succ_self)) fun k hk => hcfl k (hk.trans n.lt_succ_self)
    have c := hcfl n n.lt_succ_self
    have lo : ∀ i : ℤ, L ≤ max L (min i R) := fun i => le_max_left _ _
    have hi : ∀ i : ℤ, max L (min i R) ≤ R := fun i => max_le hLR (min_le_right _ _)
    exact update_mem_range (hlam n n.lt_succ_self) (c _ (lo _) (hi _)) (c _ (lo _) (hi _)) (c _ (lo _) (hi _))
      (ih _ (lo _) (hi _)) (ih _ (lo _) (hi _)) (ih _ (lo _) (hi _))

/-- **No sign change.** For `a, b ≥ 0` or `a, b ≤ 0`, no two neighbouring cells `l`, `r` of the window run, the copied
ones included, satisfy `l < 0 < r`. -/
theorem windowRun_no_sign_change {a b : ℝ} {lam : ℕ → ℝ} {L R j : ℤ} (hLR : L ≤ R)
    (hab : (0 ≤ a ∧ 0 ≤ b) ∨ (a ≤ 0 ∧ b ≤ 0)) (n : ℕ) (hlam : ∀ k < n, 0 ≤ lam k)
    (hcfl : ∀ k < n, ∀ i, L ≤ i → i ≤ R → lam k * |windowRun L R lam (jump a b j) k i| ≤ 1) (i : ℤ) :
    ¬(extend L R (windowRun L R lam (jump a b j) n) i < 0 ∧
      0 < extend L R (windowRun L R lam (jump a b j) n) (i + 1)) := by
  have h : ∀ i, extend L R (windowRun L R lam (jump a b j) n) i ∈ Set.Icc (min a b) (max a b) := fun i =>
    windowRun_mem_range hLR n hlam hcfl _ (le_max_left _ _) (max_le hLR (min_le_right _ _))
  rintro ⟨hl, hr⟩
  rcases hab with ⟨ha, hb⟩ | ⟨ha, hb⟩
  · exact absurd ((le_min ha hb).trans (h i).1) (not_le.mpr hl)
  · exact absurd ((h (i + 1)).2.trans (max_le ha hb)) (not_le.mpr hr)

/-- The local condition of the last two theorems can be met at every step: `lam k * M ≤ 1` is enough. -/
theorem windowRun_local_cfl {a b M : ℝ} {lam : ℕ → ℝ} {L R j : ℤ} (hLR : L ≤ R) (ha : |a| ≤ M) (hb : |b| ≤ M)
    (hlam : ∀ k, 0 ≤ lam k) (hcfl : ∀ k, lam k * M ≤ 1) (n : ℕ) :
    ∀ i, L ≤ i → i ≤ R → lam n * |windowRun L R lam (jump a b j) n i| ≤ 1 := by
  induction n using Nat.strong_induction_on with
  | _ n ih =>
    intro i hi hi'
    have h := windowRun_mem_range hLR n (fun k _ => hlam k) ih i hi hi'
    have hM := abs_le.mpr ⟨(le_min (abs_le.mp ha).1 (abs_le.mp hb).1).trans h.1,
      h.2.trans (max_le (abs_le.mp ha).2 (abs_le.mp hb).2)⟩
    exact (mul_le_mul_of_nonneg_left hM (hlam n)).trans (hcfl n)

/-! ## Step 6: a rarefaction against linear upwind -/

/-- For `a ≤ b` the run is non-decreasing in the cell index. -/
theorem run_mono_cell {a b M : ℝ} {lam : ℕ → ℝ} {j : ℤ} (ha : |a| ≤ M) (hb : |b| ≤ M) (hab : a ≤ b) (n : ℕ)
    (hlam : ∀ k < n, 0 ≤ lam k) (hcfl : ∀ k < n, lam k * M ≤ 1) :
    ∀ i, run lam (jump a b j) n i ≤ run lam (jump a b j) n (i + 1) := by
  induction n with
  | zero =>
    intro i
    simp only [run]
    rcases le_or_gt i j with h | h
    · rw [jump_left h]
      rcases le_or_gt (i + 1) j with h' | h'
      · rw [jump_left h']
      · rwa [jump_right h']
    · rw [jump_right h, jump_right (by omega)]
  | succ n ih =>
    intro i
    have hlam' : ∀ k < n, 0 ≤ lam k := fun k hk => hlam k (hk.trans n.lt_succ_self)
    have hcfl' : ∀ k < n, lam k * M ≤ 1 := fun k hk => hcfl k (hk.trans n.lt_succ_self)
    have ih := ih hlam' hcfl'
    have bd := abs_run_le_used (abs_jump_le ha hb j) n hlam' hcfl'
    have h1 := ih (i - 1)
    rw [show i - 1 + 1 = i + 1 - 1 by ring] at h1
    exact update_mono (hlam n n.lt_succ_self) (hcfl n n.lt_succ_self) (bd i) (bd (i + 1)) h1 (ih i) (ih (i + 1))

/-- One cell of step 6: `p ≤ q` are the values of the left cell and of the cell itself, both in `[0, M]`. -/
theorem excess_step_le {M eta lam p q : ℝ} (heta : 0 < eta) (hetaM : eta < M) (hlam : 0 ≤ lam) (hcfl : lam * M ≤ 1)
    (hp : 0 ≤ p) (hpq : p ≤ q) (hq : q ≤ M) :
    max (M - (q - lam * (q ^ 2 / 2 - p ^ 2 / 2)) - eta) 0 ≤
      (1 - lam * (M - eta / 2)) * max (M - q - eta) 0 + lam * (M - eta / 2) * max (M - p - eta) 0 := by
  have nu0 : 0 ≤ lam * (M - eta / 2) := mul_nonneg hlam (by linarith)
  have nu1 : 0 ≤ 1 - lam * (M - eta / 2) := by linarith [mul_nonneg hlam heta.le]
  have yq : 0 ≤ max (M - q - eta) 0 := le_max_right _ _
  have yp : 0 ≤ max (M - p - eta) 0 := le_max_right _ _
  refine max_le ?_ (add_nonneg (mul_nonneg nu1 yq) (mul_nonneg nu0 yp))
  -- the update is q - θ (q - p)
  set th := lam * ((q + p) / 2) with hth
  have th0 : 0 ≤ th := mul_nonneg hlam (by linarith)
  have th1 : th ≤ 1 := (mul_le_mul_of_nonneg_left (by linarith) hlam).trans hcfl
  have e : lam * (q ^ 2 / 2 - p ^ 2 / 2) = th * (q - p) := by rw [hth]; ring
  rw [e]
  rcases le_or_gt (M - eta) p with h | h
  · have := mul_le_mul_of_nonneg_right th1 (sub_nonneg.mpr hpq)
    linarith [mul_nonneg nu1 yq, mul_nonneg nu0 yp]
  · have hnu : th ≤ lam * (M - eta / 2) := mul_le_mul_of_nonneg_left (by linarith) hlam
    have hy : max (M - q - eta) 0 ≤ max (M - p - eta) 0 := max_le_max_right 0 (by linarith)
    have h1 := mul_le_mul_of_nonneg_left (le_max_left (M - q - eta) 0) (sub_nonneg.mpr th1)
    have h2 := mul_le_mul_of_nonneg_left (le_max_left (M - p - eta) 0) th0
    have h3 := mul_le_mul_of_nonneg_right hnu (sub_nonneg.mpr hy)
    linarith

/-- **Rarefaction, one-sided bound** for `a < b = M`: in the `i`-th cell right of the jump, `M - U - eta` is at most the
linear upwind solution at the speed `M - eta / 2`. -/
theorem rarefaction_le {a b M eta : ℝ} {lam : ℕ → ℝ} {j : ℤ} (ha : |a| ≤ M) (hab : a < b) (hbM : b = M)
    (heta : 0 < eta) (hetaM : eta < M) (n : ℕ) (hlam : ∀ k < n, 0 ≤ lam k) (hcfl : ∀ k < n, lam k * M ≤ 1) :
    ∀ i : ℕ, 1 ≤ i → max (M - run lam (jump a b j) n (j + i) - eta) 0 ≤
      upwind (fun k => lam k * (M - eta / 2)) (max (M - max a 0 - eta) 0) n i := by
  have hM : 0 < M := heta.trans hetaM
  have hb0 : 0 ≤ b := hM.le.trans_eq hbM.symm
  have hb : |b| ≤ M := by rw [abs_of_nonneg hb0, hbM]
  induction n with
  | zero =>
    intro i hi
    simp only [run, upwind]
    rw [jump_right (by omega), hbM]
    exact max_le (by linarith) le_rfl
  | succ n ih =>
    intro i hi
    have hlam' : ∀ k < n, 0 ≤ lam k := fun k hk => hlam k (hk.trans n.lt_succ_self)
    have hcfl' : ∀ k < n, lam k * M ≤ 1 := fun k hk => hcfl k (hk.trans n.lt_succ_self)
    have ih := ih hlam' hcfl'
    have l0 := hlam n n.lt_succ_self
    have l1 := hcfl n n.lt_succ_self
    have pos := run_right_nonneg (j := j) ha hb hb0 n hlam' hcfl'
    have mono := run_mono_cell (j := j) ha hb hab.le n hlam' hcfl' (j + i - 1)
    rw [sub_add_cancel] at mono
    have q0 := pos (j + i) (by omega)
    have qM := (abs_le.mp (abs_run_le_used (abs_jump_le ha hb j) n hlam' hcfl' (j + i))).2
    have nu0 : 0 ≤ lam n * (M - eta / 2) := mul_nonneg l0 (by linarith)
    have nu1 : 0 ≤ 1 - lam n * (M - eta / 2) := by linarith [mul_nonneg l0 heta.le]
    -- the left cell counts through its positive part only
    have key := excess_step_le heta hetaM l0 l1 (le_max_right (run lam (jump a b j) n (j + i - 1)) 0)
      (max_le mono q0) qM
    have inflow : max (M - max (run lam (jump a b j) n (j + i - 1)) 0 - eta) 0 ≤
        if i = 1 then max (M - max a 0 - eta) 0
        else upwind (fun k => lam k * (M - eta / 2)) (max (M - max a 0 - eta) 0) n (i - 1) := by
      split_ifs with h
      · subst h
        rw [show j + ((1 : ℕ) : ℤ) - 1 = j by push_cast; ring]
        rcases le_or_gt a 0 with h | h
        · rw [max_eq_right (run_left_nonpos ha hb h n hlam' hcfl' j le_rfl), max_eq_right h]
        · rw [run_left_eq ha hb h hb0 n hlam' hcfl' j le_rfl]
      · have h' := ih (i - 1) (by omega)
        rw [show j + ((i - 1 : ℕ) : ℤ) = j + i - 1 by omega] at h'
        rwa [max_eq_left (pos (j + i - 1) (by omega))]
    have r0 := pos (j + i + 1) (by omega)
    simp only [run, step, update, upwind]
    rw [F_of_right_nonneg r0, F_of_right_nonneg q0, max_eq_left q0]
    exact key.trans (add_le_add (mul_le_mul_of_nonneg_left (ih i hi) nu1) (mul_le_mul_of_nonneg_left inflow nu0))

/-- **Rarefaction, mirror**, for `a < b` and `-a = M`: the `i`-th cell left of the jump. -/
theorem rarefaction_le_mirror {a b M eta : ℝ} {lam : ℕ → ℝ} {j : ℤ} (hb : |b| ≤ M) (hab : a < b) (haM : -a = M)
    (heta : 0 < eta) (hetaM : eta < M) (n : ℕ) (hlam : ∀ k < n, 0 ≤ lam k) (hcfl : ∀ k < n, lam k * M ≤ 1) :
    ∀ i : ℕ, 1 ≤ i → max (M + run lam (jump a b j) n (j + 1 - i) - eta) 0 ≤
      upwind (fun k => lam k * (M - eta / 2)) (max (M - max (-b) 0 - eta) 0) n i := by
  intro i hi
  have h := rarefaction_le (j := j) (by rwa [abs_neg]) (neg_lt_neg hab) haM heta hetaM n hlam hcfl i hi
  rwa [run_jump_mirror, show 2 * j + 1 - (j + 1 - (i : ℤ)) = j + i by ring, ← sub_eq_add_neg]

/-! ## The hypotheses can be met

`M = 2` and `lam = 1/2` at every step, for every number of steps `n`. -/

/-- Steps 1 to 3 at the data (2, 1), and their mirrors at (-1, -2). -/
theorem signs_inflow_window_example (n : ℕ) :
    (∀ i, 0 < i → 0 ≤ run (fun _ => 1 / 2) (jump 2 1 0) n i) ∧
    (∀ i, i ≤ 0 → run (fun _ => 1 / 2) (jump 2 1 0) n i = 2) ∧
    (∀ i, i ≤ 0 → run (fun _ => 1 / 2) (jump (-1) (-2) 0) n i ≤ 0) ∧
    (∀ i, 0 < i → run (fun _ => 1 / 2) (jump (-1) (-2) 0) n i = -2) ∧
    (∀ i, -3 ≤ i → i ≤ 5 → windowRun (-3) 5 (fun _ => 1 / 2) (jump 2 1 0) n i = run (fun _ => 1 / 2) (jump 2 1 0) n i) := by
  have h1 : |(1 : ℝ)| ≤ 2 := by norm_num
  have h2 : |(2 : ℝ)| ≤ 2 := by norm_num
  have h1' : |(-1 : ℝ)| ≤ 2 := by norm_num
  have h2' : |(-2 : ℝ)| ≤ 2 := by norm_num
  have l0 : ∀ k < n, (0 : ℝ) ≤ (fun _ : ℕ => (1 / 2 : ℝ)) k := fun _ _ => by norm_num
  have l1 : ∀ k < n, (fun _ : ℕ => (1 / 2 : ℝ)) k * 2 ≤ 1 := fun _ _ => by norm_num
  exact ⟨run_right_nonneg h2 h1 (by norm_num) n l0 l1, run_left_eq h2 h1 (by norm_num) (by norm_num) n l0 l1,
    run_left_nonpos h1' h2' (by norm_num) n l0 l1, run_right_eq h1' h2' (by norm_num) (by norm_num) n l0 l1,
    windowRun_eq_run (by norm_num) (by norm_num) h2 h1 (Or.inr (by norm_num)) n l0 l1⟩

/-- Step 6 at the data (-1, 2) with `eta = 1/10`, and its mirror at (-2, 1). Here `J = 19/10`. -/
theorem rarefaction_example (n i : ℕ) (hi : 1 ≤ i) :
    max (2 - run (fun _ => 1 / 2) (jump (-1) 2 0) n (0 + i) - 1 / 10) 0 ≤
      upwind (fun _ => 1 / 2 * (2 - 1 / 10 / 2)) (max (2 - max (-1) 0 - 1 / 10) 0) n i ∧
    max (2 + run (fun _ => 1 / 2) (jump (-2) 1 0) n (0 + 1 - i) - 1 / 10) 0 ≤
      upwind (fun _ => 1 / 2 * (2 - 1 / 10 / 2)) (max (2 - max (-1) 0 - 1 / 10) 0) n i :=
  ⟨rarefaction_le (lam := fun _ => 1 / 2) (by norm_num) (by norm_num) rfl (by norm_num) (by norm_num) n
      (fun _ _ => by norm_num) (fun _ _ => by norm_num) i hi,
    rarefaction_le_mirror (lam := fun _ => 1 / 2) (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num) n
      (fun _ _ => by norm_num) (fun _ _ => by norm_num) i hi⟩

/-- Range and signs on the window at the data (1, 2). -/
theorem range_example (n : ℕ) (i : ℤ) :
    (-3 ≤ i → i ≤ 5 → windowRun (-3) 5 (fun _ => 1 / 2) (jump 1 2 0) n i ∈ Set.Icc (min 1 2) (max 1 2)) ∧
    ¬(extend (-3) 5 (windowRun (-3) 5 (fun _ => 1 / 2) (jump 1 2 0) n) i < 0 ∧
      0 < extend (-3) 5 (windowRun (-3) 5 (fun _ => 1 / 2) (jump 1 2 0) n) (i + 1)) := by
  have l0 : ∀ k : ℕ, (0 : ℝ) ≤ (fun _ : ℕ => (1 / 2 : ℝ)) k := fun _ => by norm_num
  have c := windowRun_local_cfl (a := 1) (b := 2) (M := 2) (L := -3) (R := 5) (j := 0) (by norm_num) (by norm_num)
    (by norm_num) l0 (fun _ => by norm_num)
  exact ⟨windowRun_mem_range (by norm_num) n (fun k _ => l0 k) (fun k _ => c k) i,
    windowRun_no_sign_change (by norm_num) (Or.inl ⟨by norm_num, by norm_num⟩) n (fun k _ => l0 k) (fun k _ => c k) i⟩

#print axioms run_right_nonneg
#print axioms run_left_nonpos
#print axioms run_left_eq
#print axioms run_right_eq
#print axioms windowRun_eq_run
#print axioms windowRun_ne_run
#print axioms windowRun_mem_range
#print axioms windowRun_no_sign_change
#print axioms windowRun_local_cfl
#print axioms run_mono_cell
#print axioms rarefaction_le
#print axioms rarefaction_le_mirror
#print axioms signs_inflow_window_example
#print axioms rarefaction_example
#print axioms range_example

end BurgersGodunov
