import NotebookRuns
import Mathlib.Analysis.SpecialFunctions.Log.Deriv

/-!
# The CFL bound of Godunov runs of Burgers' equation from one jump, under an idealised step control

Steps 4, 5, 7 and 8 of the argument in research/milestone-burgers/NOTEBOOK_RUNS_STATEMENT.md, built on NotebookRuns.lean.
The run is `windowRun L R lam (jump a b j)`: cells `L..R`, end cells copied outwards, `a` in the cells `i ≤ j`, `b` in
the cells `i > j`, and `lam k` = (time step)/(cell width) at step `k`. `M = max |a| |b|`. The step control is `Control`.

* step 5, a shock `a > b`: `lam k * M ≤ 1` on every grid, `shock_cfl`
* step 7, the tail of linear upwind: `upwind_tail`, `upwind_tail_chernoff`
* step 8, a rarefaction `a < b` on a grid that satisfies an explicit inequality: `rarefaction_cfl`,
  `rarefaction_cfl_mirror`
* step 8 on all fine grids, for `kappa < 1`: `rarefaction_cfl_fine`. The bound on the cell width is chosen before the
  grid, the window, the steps and their number. `rarefaction_cfl_fine_false` shows that `kappa < 1` cannot be weakened to
  `kappa ≤ 1`
* the run on the window is then the whole-line run there: `shock_window`, `rarefaction_window`,
  `rarefaction_window_mirror`, `rarefaction_window_fine`
* the hypotheses can be met: `control_const`, `shock_example`, `rarefaction_fine_example`

Not covered: steps 9 and 10 of the note (convergence), that PyClaw's step control satisfies `Control`, and floating
point. All is over the real numbers.

Checked by check_notebook_cfl.py, which records the run in NotebookCfl.check.json. Not part of the PhysVerify library.
-/

namespace BurgersGodunov

/-! ## The step control -/

/-- The idealised step control, for the `n` steps used, on cells of width `dx`.

`first` is the bound on the first attempt, (time step) ≤ `kappa * dx / s` with `s` the largest `|cell|` of the window one
step earlier, written without the division. It is an ASSUMPTION about the solver: PyClaw may lengthen a step by up to
`1e-14 * t` to land on an output time, and that is left out here. -/
structure Control (a b kappa T dx : ℝ) (L R j : ℤ) (lam : ℕ → ℝ) (n : ℕ) : Prop where
  /-- no step is negative -/
  nonneg : ∀ k < n, 0 ≤ lam k
  /-- the step was accepted -/
  accepted : ∀ k < n, ∀ i, L ≤ i → i ≤ R → lam k * |windowRun L R lam (jump a b j) k i| ≤ 1
  /-- the first attempt at step `k + 1` uses the cells at step `k` -/
  first : ∀ k, k + 1 < n → ∀ i, L ≤ i → i ≤ R → lam (k + 1) * |windowRun L R lam (jump a b j) k i| ≤ kappa
  /-- the steps add up to at most `T` -/
  time : ∑ k ∈ Finset.range n, lam k * dx ≤ T

/-! ## Step 5: a shock -/

/-- **Shock.** For `a > b` with `a ≤ 0` or `b ≥ 0`, accepted steps satisfy `lam k * M ≤ 1`, on every grid. -/
theorem shock_cfl {a b M : ℝ} {lam : ℕ → ℝ} {L R j : ℤ} (hL : L ≤ j) (hR : j < R) (hM : M = max |a| |b|) (hab : b < a)
    (hE : a ≤ 0 ∨ 0 ≤ b) (n : ℕ) (hlam : ∀ k < n, 0 ≤ lam k)
    (hacc : ∀ k < n, ∀ i, L ≤ i → i ≤ R → lam k * |windowRun L R lam (jump a b j) k i| ≤ 1) :
    ∀ k < n, lam k * M ≤ 1 := by
  have ha : |a| ≤ M := hM ▸ le_max_left _ _
  have hb : |b| ≤ M := hM ▸ le_max_right _ _
  intro k
  induction k using Nat.strong_induction_on with
  | _ k ih =>
    intro hk
    have hl : ∀ m < k, 0 ≤ lam m := fun m hm => hlam m (hm.trans hk)
    have hc : ∀ m < k, lam m * M ≤ 1 := fun m hm => ih m hm (hm.trans hk)
    have eq := windowRun_eq_run hL hR ha hb hE k hl hc
    rcases le_or_gt a 0 with h | h
    · have h1 := hacc k hk R (by omega) le_rfl
      rw [eq R (by omega) le_rfl, run_right_eq ha hb h (hab.trans_le h) k hl hc R hR] at h1
      rwa [hM, max_eq_right (by rw [abs_of_nonpos h, abs_of_neg (hab.trans_le h)]; linarith)]
    · have hb0 := hE.resolve_left (not_le.mpr h)
      have h1 := hacc k hk L le_rfl (by omega)
      rw [eq L le_rfl (by omega), run_left_eq ha hb h hb0 k hl hc L hL] at h1
      rwa [hM, max_eq_left (by rw [abs_of_nonneg hb0, abs_of_pos h]; exact hab.le)]

/-! ## Step 7: the tail of linear upwind -/

/-- The tail with the sum of the ratios itself in the exponent. -/
theorem upwind_le_exp_sum {nu : ℕ → ℝ} {J theta : ℝ} (hJ : 0 ≤ J) (hth : 0 ≤ theta) (n : ℕ)
    (h0 : ∀ k < n, 0 ≤ nu k) (h1 : ∀ k < n, nu k ≤ 1) :
    ∀ i : ℕ, 1 ≤ i → upwind nu J n i ≤
      J * Real.exp ((∑ k ∈ Finset.range n, nu k) * (Real.exp theta - 1) - theta * i) := by
  have e1 : 0 ≤ Real.exp theta - 1 := by linarith [Real.add_one_le_exp theta]
  induction n with
  | zero => exact fun i _ => mul_nonneg hJ (Real.exp_pos _).le
  | succ n ih =>
    intro i hi
    have ih := ih (fun k hk => h0 k (hk.trans n.lt_succ_self)) fun k hk => h1 k (hk.trans n.lt_succ_self)
    have n0 := h0 n n.lt_succ_self
    have n1 := h1 n n.lt_succ_self
    have s0 : 0 ≤ ∑ k ∈ Finset.range n, nu k :=
      Finset.sum_nonneg fun k hk => h0 k ((Finset.mem_range.mp hk).trans n.lt_succ_self)
    set S := ∑ k ∈ Finset.range n, nu k with hS
    -- the inflow value obeys the bound of the cell to the left
    have left : (if i = 1 then J else upwind nu J n (i - 1)) ≤
        J * Real.exp (S * (Real.exp theta - 1) - theta * i) * Real.exp theta := by
      rw [mul_assoc, ← Real.exp_add]
      split_ifs with h
      · subst h
        refine le_mul_of_one_le_right hJ (Real.one_le_exp ?_)
        push_cast
        linarith [mul_nonneg s0 e1]
      · refine (ih (i - 1) (by omega)).trans_eq ?_
        rw [Nat.cast_sub hi]
        congr 2
        push_cast
        ring
    have grow : 1 + nu n * (Real.exp theta - 1) ≤ Real.exp (nu n * (Real.exp theta - 1)) := by
      linarith [Real.add_one_le_exp (nu n * (Real.exp theta - 1))]
    have y0 : 0 ≤ J * Real.exp (S * (Real.exp theta - 1) - theta * i) := mul_nonneg hJ (Real.exp_pos _).le
    have split : J * Real.exp ((∑ k ∈ Finset.range (n + 1), nu k) * (Real.exp theta - 1) - theta * i) =
        J * Real.exp (S * (Real.exp theta - 1) - theta * i) * Real.exp (nu n * (Real.exp theta - 1)) := by
      rw [Finset.sum_range_succ, mul_assoc, ← Real.exp_add]
      congr 2
      ring
    rw [split]
    simp only [upwind]
    have g1 := mul_le_mul_of_nonneg_left (ih i hi) (sub_nonneg.mpr n1)
    have g2 := mul_le_mul_of_nonneg_left left n0
    have g3 := mul_le_mul_of_nonneg_left grow y0
    linarith

/-- **Tail.** Linear upwind from 0 with the inflow value `J`, after steps whose ratios add up to at most `m`. -/
theorem upwind_tail {nu : ℕ → ℝ} {J theta m : ℝ} (hJ : 0 ≤ J) (hth : 0 ≤ theta) (n : ℕ)
    (h0 : ∀ k < n, 0 ≤ nu k) (h1 : ∀ k < n, nu k ≤ 1) (hm : ∑ k ∈ Finset.range n, nu k ≤ m) (i : ℕ) (hi : 1 ≤ i) :
    upwind nu J n i ≤ J * Real.exp (m * (Real.exp theta - 1) - theta * i) := by
  have e1 : 0 ≤ Real.exp theta - 1 := by linarith [Real.add_one_le_exp theta]
  refine (upwind_le_exp_sum hJ hth n h0 h1 i hi).trans (mul_le_mul_of_nonneg_left (Real.exp_le_exp.mpr ?_) hJ)
  linarith [mul_le_mul_of_nonneg_right hm e1]

/-- **Tail, the note's form**, for `i > m`: `theta = log (i / m)` in `upwind_tail`. -/
theorem upwind_tail_chernoff {nu : ℕ → ℝ} {J m : ℝ} (hJ : 0 ≤ J) (n : ℕ)
    (h0 : ∀ k < n, 0 ≤ nu k) (h1 : ∀ k < n, nu k ≤ 1) (hm : ∑ k ∈ Finset.range n, nu k ≤ m) (i : ℕ) (hi : 1 ≤ i)
    (him : m < i) : upwind nu J n i ≤ J * Real.exp (-((i - m) ^ 2 / (i + m))) := by
  have i0 : (0 : ℝ) < i := by exact_mod_cast hi
  have m0 : 0 ≤ m := (Finset.sum_nonneg fun k hk => h0 k (Finset.mem_range.mp hk)).trans hm
  rcases m0.eq_or_lt with rfl | m0
  · refine (upwind_tail hJ zero_le_one n h0 h1 hm i hi).trans_eq ?_
    congr 2
    field_simp
    ring
  · have x0 : 0 ≤ (i - m) / m := div_nonneg (by linarith) m0.le
    have hx : 1 + (i - m) / m = i / m := by field_simp; ring
    have hlog := Real.le_log_one_add_of_nonneg x0
    rw [hx] at hlog
    have hth : 0 ≤ Real.log (i / m) := Real.log_nonneg (by rw [← hx]; linarith)
    refine (upwind_tail hJ hth n h0 h1 hm i hi).trans (mul_le_mul_of_nonneg_left (Real.exp_le_exp.mpr ?_) hJ)
    rw [Real.exp_log (div_pos i0 m0)]
    have h2 := mul_le_mul_of_nonneg_right hlog i0.le
    have e : m * (i / m - 1) - 2 * ((i - m) / m) / ((i - m) / m + 2) * i = -((i - m) ^ 2 / (i + m)) := by
      have : (i : ℝ) + m ≠ 0 := by positivity
      have h3 : (i - m) / m + 2 = (i + m) / m := by field_simp; ring
      rw [h3]
      field_simp
      ring
    linarith

/-! ## Step 8: a rarefaction -/

/-- Steps 4 and 8, the induction. `e` is a window cell that starts at size `M`. If, as long as the steps before `k`
satisfy the bound, `|cell e|` is at least `kappa * M` at step `k`, then all steps satisfy the bound. -/
theorem cfl_of_end_cell {a b kappa T dx M : ℝ} {lam : ℕ → ℝ} {L R j e : ℤ} {n : ℕ} (hk : 0 < kappa)
    (hc : Control a b kappa T dx L R j lam n) (he : L ≤ e) (he' : e ≤ R) (start : |jump a b j e| = M)
    (stay : ∀ k < n, (∀ m < k, lam m * M ≤ 1) → kappa * M ≤ |windowRun L R lam (jump a b j) k e|) :
    ∀ k < n, lam k * M ≤ 1 := by
  intro k
  induction k using Nat.strong_induction_on with
  | _ k ih =>
    intro hkn
    rcases k with _ | k
    · have h := hc.accepted 0 hkn e he he'
      rwa [windowRun, start] at h
    · have h1 := stay k (by omega) fun m hm => ih m (by omega) (by omega)
      have h2 := (mul_le_mul_of_nonneg_left h1 (hc.nonneg _ hkn)).trans (hc.first k hkn e he he')
      refine le_of_mul_le_mul_left ?_ hk
      linarith

/-- The linear upwind bound of step 6 at step `k`, estimated with the tail of step 7. -/
theorem upwind_control_le {a b kappa T dx M eta theta J C : ℝ} {lam : ℕ → ℝ} {L R j : ℤ} {n k : ℕ} (hdx : 0 < dx)
    (hc : Control a b kappa T dx L R j lam n) (heta : 0 < eta) (hetaM : eta < M) (hth : 0 ≤ theta) (hJ : 0 ≤ J)
    (hk : k < n) (hcfl : ∀ m < k, lam m * M ≤ 1) (i : ℕ) (hi : 1 ≤ i)
    (grid : J * Real.exp ((M - eta / 2) * T / dx * (Real.exp theta - 1) - theta * i) ≤ C) :
    upwind (fun k => lam k * (M - eta / 2)) J k i ≤ C := by
  have hl : ∀ m < k, 0 ≤ lam m := fun m hm => hc.nonneg m (hm.trans hk)
  have sp : 0 ≤ M - eta / 2 := by linarith
  refine (upwind_tail hJ hth k (fun m hm => mul_nonneg (hl m hm) sp) (fun m hm => ?_) ?_ i hi).trans grid
  · linarith [hcfl m hm, mul_nonneg (hl m hm) heta.le]
  · have part : ∑ m ∈ Finset.range k, lam m * dx ≤ T :=
      (Finset.sum_le_sum_of_subset_of_nonneg (Finset.range_mono hk.le) fun m hm _ =>
        mul_nonneg (hc.nonneg m (Finset.mem_range.mp hm)) hdx.le).trans hc.time
    rw [← Finset.sum_mul] at part ⊢
    rw [le_div_iff₀ hdx]
    linarith [mul_le_mul_of_nonneg_left part sp]

/-- **Rarefaction, explicit grid**, for `a < b = M`. The cells right of the jump in the window are `R - j`. -/
theorem rarefaction_cfl {a b kappa T dx M eta theta : ℝ} {lam : ℕ → ℝ} {L R j : ℤ} {n : ℕ} (hL : L ≤ j) (hR : j < R)
    (hM : M = max |a| |b|) (hab : a < b) (hbM : b = M) (hdx : 0 < dx) (hk0 : 0 < kappa) (heta : 0 < eta)
    (hetaM : eta < (1 - kappa) * M) (hth : 0 ≤ theta) (hc : Control a b kappa T dx L R j lam n)
    (grid : max (M - max a 0 - eta) 0 *
      Real.exp ((M - eta / 2) * T / dx * (Real.exp theta - 1) - theta * (R - j)) ≤ (1 - kappa) * M - eta) :
    ∀ k < n, lam k * M ≤ 1 := by
  have ha : |a| ≤ M := hM ▸ le_max_left _ _
  have hb : |b| ≤ M := hM ▸ le_max_right _ _
  have M0 : 0 ≤ M := (abs_nonneg a).trans ha
  have hetaM' : eta < M := by linarith [mul_nonneg hk0.le M0]
  refine cfl_of_end_cell hk0 hc (by omega) le_rfl (by rw [jump_right hR, hbM, abs_of_nonneg M0]) ?_
  intro k hk hcfl
  have hl : ∀ m < k, 0 ≤ lam m := fun m hm => hc.nonneg m (hm.trans hk)
  obtain ⟨i, hi⟩ : ∃ i : ℕ, R = j + i := ⟨(R - j).toNat, by omega⟩
  have hi1 : 1 ≤ i := by omega
  have cast : ((i : ℕ) : ℝ) = (R : ℝ) - j := by rw [hi]; push_cast; ring
  rw [← cast] at grid
  have h1 := rarefaction_le (j := j) ha hab hbM heta hetaM' k hl hcfl i hi1
  have h2 := upwind_control_le hdx hc heta hetaM' hth (le_max_right _ _) hk hcfl i hi1 grid
  have h3 := (le_max_left _ _).trans (h1.trans h2)
  rw [windowRun_eq_run hL hR ha hb (Or.inr (M0.trans_eq hbM.symm)) k hl hcfl R (by omega) le_rfl]
  rw [← hi] at h3
  exact le_trans (by linarith) (le_abs_self _)

/-- **Rarefaction, explicit grid, mirror**, for `a < b` and `-a = M`. The cells left of the jump are `j + 1 - L`. -/
theorem rarefaction_cfl_mirror {a b kappa T dx M eta theta : ℝ} {lam : ℕ → ℝ} {L R j : ℤ} {n : ℕ} (hL : L ≤ j)
    (hR : j < R) (hM : M = max |a| |b|) (hab : a < b) (haM : -a = M) (hdx : 0 < dx) (hk0 : 0 < kappa) (heta : 0 < eta)
    (hetaM : eta < (1 - kappa) * M) (hth : 0 ≤ theta) (hc : Control a b kappa T dx L R j lam n)
    (grid : max (M - max (-b) 0 - eta) 0 *
      Real.exp ((M - eta / 2) * T / dx * (Real.exp theta - 1) - theta * (j + 1 - L)) ≤ (1 - kappa) * M - eta) :
    ∀ k < n, lam k * M ≤ 1 := by
  have ha : |a| ≤ M := hM ▸ le_max_left _ _
  have hb : |b| ≤ M := hM ▸ le_max_right _ _
  have M0 : 0 ≤ M := (abs_nonneg a).trans ha
  have hetaM' : eta < M := by linarith [mul_nonneg hk0.le M0]
  refine cfl_of_end_cell hk0 hc le_rfl (by omega) (by rw [jump_left hL, ← abs_neg, haM, abs_of_nonneg M0]) ?_
  intro k hk hcfl
  have hl : ∀ m < k, 0 ≤ lam m := fun m hm => hc.nonneg m (hm.trans hk)
  obtain ⟨i, hi⟩ : ∃ i : ℕ, L = j + 1 - i := ⟨(j + 1 - L).toNat, by omega⟩
  have hi1 : 1 ≤ i := by omega
  have cast : ((i : ℕ) : ℝ) = (j : ℝ) + 1 - L := by rw [hi]; push_cast; ring
  rw [← cast] at grid
  have h1 := rarefaction_le_mirror (j := j) hb hab haM heta hetaM' k hl hcfl i hi1
  have h2 := upwind_control_le hdx hc heta hetaM' hth (le_max_right _ _) hk hcfl i hi1 grid
  have h3 := (le_max_left _ _).trans (h1.trans h2)
  rw [windowRun_eq_run hL hR ha hb (Or.inl (by linarith)) k hl hcfl L le_rfl (by omega)]
  rw [← hi] at h3
  exact le_trans (by linarith) (neg_le_abs _)

/-! ## Step 8 on all fine grids -/

/-- The inequality of `rarefaction_cfl` holds on all fine grids: `eta`, `theta` and `D0` come before the cell width `dx`
and the number of cells `r`. -/
theorem exists_grid_size {M kappa T d : ℝ} (hM : 0 < M) (hk1 : kappa < 1) (hd : 0 < d)
    (hT : T * M * (1 + kappa) / 2 < d) :
    ∃ eta theta D0 : ℝ, 0 < eta ∧ eta < (1 - kappa) * M ∧ 0 ≤ theta ∧ 0 < D0 ∧
      ∀ J dx r : ℝ, 0 ≤ J → J ≤ M → 0 < dx → dx ≤ D0 → d - dx ≤ r * dx →
        J * Real.exp ((M - eta / 2) * T / dx * (Real.exp theta - 1) - theta * r) ≤ (1 - kappa) * M - eta := by
  have q0 : 0 < (1 - kappa) * M := mul_pos (by linarith) hM
  -- eta: a little below (1 - kappa) M, so that the speed M - eta/2 does not reach d within T
  obtain ⟨del, del0, del1, del2⟩ : ∃ del : ℝ, 0 < del ∧ del < (1 - kappa) * M ∧
      del * |T| ≤ d - T * M * (1 + kappa) / 2 := by
    have t0 := abs_nonneg T
    have g0 : 0 < d - T * M * (1 + kappa) / 2 := by linarith
    refine ⟨min ((1 - kappa) * M / 2) ((d - T * M * (1 + kappa) / 2) / (|T| + 1)), by positivity,
      (min_le_left _ _).trans_lt (by linarith), ?_⟩
    refine (mul_le_mul_of_nonneg_right (min_le_right _ _) t0).trans ?_
    rw [div_mul_eq_mul_div, div_le_iff₀ (by linarith)]
    linarith
  set A := (M - ((1 - kappa) * M - del) / 2) * T with hA
  have hAd : A < d := by
    have h1 := mul_le_mul_of_nonneg_left (le_abs_self T) del0.le
    have e : A = T * M * (1 + kappa) / 2 + del * T / 2 := by rw [hA]; ring
    linarith
  -- theta: small, so that exp theta - 1 is close to theta
  obtain ⟨theta, th0, hc0⟩ : ∃ theta : ℝ, 0 < theta ∧ 0 < theta * d - A * (Real.exp theta - 1) := by
    have a0 := abs_nonneg A
    have g0 : 0 < d - A := by linarith
    have t0 : 0 < min 1 ((d - A) / (|A| + 1)) := by positivity
    refine ⟨min 1 ((d - A) / (|A| + 1)), t0, ?_⟩
    have t1 : min 1 ((d - A) / (|A| + 1)) ≤ 1 := min_le_left _ _
    have t2 := min_le_right 1 ((d - A) / (|A| + 1))
    rw [le_div_iff₀ (by linarith)] at t2
    generalize min 1 ((d - A) / (|A| + 1)) = t at t0 t1 t2 ⊢
    have ex := (abs_le.mp (Real.abs_exp_sub_one_sub_id_le (x := t) (by rwa [abs_of_pos t0]))).2
    have ex0 : 0 ≤ Real.exp t - 1 := by linarith [Real.add_one_le_exp t]
    rcases le_or_gt A 0 with h | h
    · linarith [mul_nonneg (neg_nonneg.mpr h) ex0, mul_pos t0 hd]
    · rw [abs_of_pos h] at t2
      have h1 := mul_le_mul_of_nonneg_left ex h.le
      have h2 := mul_le_mul_of_nonneg_left t2 t0.le
      have h3 := mul_pos t0 t0
      nlinarith
  set c := theta * d - A * (Real.exp theta - 1) with hc
  have e0 := Real.exp_pos theta
  refine ⟨(1 - kappa) * M - del, theta, del * c / (M * Real.exp theta), by linarith, by linarith, th0.le,
    by positivity, ?_⟩
  intro J dx r hJ hJM hdx hD hr
  rw [sub_sub_cancel]
  have expo : A / dx * (Real.exp theta - 1) - theta * r ≤ theta - c / dx := by
    have h1 := mul_le_mul_of_nonneg_left hr th0.le
    have e : theta - c / dx - (A / dx * (Real.exp theta - 1) - theta * r) =
        (theta * (r * dx) - theta * (d - dx)) / dx := by
      rw [hc]
      field_simp
      ring
    linarith [div_nonneg (sub_nonneg.mpr h1) hdx.le]
  have small : Real.exp (theta - c / dx) ≤ Real.exp theta * (dx / c) := by
    rw [sub_eq_add_neg, Real.exp_add, Real.exp_neg, ← inv_div c dx]
    refine mul_le_mul_of_nonneg_left (inv_anti₀ (by positivity) ?_) e0.le
    linarith [Real.add_one_le_exp (c / dx)]
  calc J * Real.exp (A / dx * (Real.exp theta - 1) - theta * r)
      ≤ M * (Real.exp theta * (dx / c)) :=
        mul_le_mul hJM ((Real.exp_le_exp.mpr expo).trans small) (Real.exp_pos _).le hM.le
    _ = dx * (M * Real.exp theta) / c := by ring
    _ ≤ del := by
        rw [div_le_iff₀ hc0]
        exact (le_div_iff₀ (by positivity)).mp hD

/-- **Rarefaction, fine grids**, for `a < b` and `kappa < 1`. `d` is the distance from the jump to the right end if
`b = M`, to the left end if `-a = M`, up to one cell. `D0` depends on `a, b, kappa, T, d` only: it is chosen before the
cell width, the window, the steps and their number. -/
theorem rarefaction_cfl_fine {a b kappa T d M : ℝ} (hM : M = max |a| |b|) (hab : a < b) (hk0 : 0 < kappa)
    (hk1 : kappa < 1) (hd : 0 < d) (hT : T * M * (1 + kappa) / 2 < d) :
    ∃ D0 > 0, ∀ dx : ℝ, 0 < dx → dx ≤ D0 → ∀ L j R : ℤ, L ≤ j → j < R →
      (b = M ∧ d - dx ≤ (R - j) * dx ∨ -a = M ∧ d - dx ≤ (j + 1 - L) * dx) →
      ∀ (lam : ℕ → ℝ) (n : ℕ), Control a b kappa T dx L R j lam n → ∀ k < n, lam k * M ≤ 1 := by
  have ha : |a| ≤ M := hM ▸ le_max_left _ _
  have hb : |b| ≤ M := hM ▸ le_max_right _ _
  have M0 : 0 < M := by linarith [(abs_le.mp ha).1, (abs_le.mp hb).2]
  obtain ⟨eta, theta, D0, heta, hetaM, hth, hD0, grid⟩ := exists_grid_size M0 hk1 hd hT
  have J1 : ∀ x : ℝ, max (M - max x 0 - eta) 0 ≤ M := fun x =>
    max_le (by linarith [le_max_right x 0]) M0.le
  refine ⟨D0, hD0, fun dx hdx hD L j R hL hR hend lam n hc => ?_⟩
  rcases hend with ⟨hbM, hr⟩ | ⟨haM, hr⟩
  · exact rarefaction_cfl hL hR hM hab hbM hdx hk0 heta hetaM hth hc
      (grid _ dx _ (le_max_right _ _) (J1 a) hdx hD hr)
  · exact rarefaction_cfl_mirror hL hR hM hab haM hdx hk0 heta hetaM hth hc
      (grid _ dx _ (le_max_right _ _) (J1 (-b)) hdx hD hr)

/-! ## The run on the window is the whole-line run -/

/-- **Window, shock.** -/
theorem shock_window {a b : ℝ} {lam : ℕ → ℝ} {L R j : ℤ} (hL : L ≤ j) (hR : j < R) (hab : b < a)
    (hE : a ≤ 0 ∨ 0 ≤ b) (n : ℕ) (hlam : ∀ k < n, 0 ≤ lam k)
    (hacc : ∀ k < n, ∀ i, L ≤ i → i ≤ R → lam k * |windowRun L R lam (jump a b j) k i| ≤ 1) :
    ∀ i, L ≤ i → i ≤ R → windowRun L R lam (jump a b j) n i = run lam (jump a b j) n i :=
  windowRun_eq_run hL hR (le_max_left _ _) (le_max_right _ _) hE n hlam (shock_cfl hL hR rfl hab hE n hlam hacc)

/-- **Window, rarefaction, explicit grid**, for `a < b = M`. -/
theorem rarefaction_window {a b kappa T dx M eta theta : ℝ} {lam : ℕ → ℝ} {L R j : ℤ} {n : ℕ} (hL : L ≤ j) (hR : j < R)
    (hM : M = max |a| |b|) (hab : a < b) (hbM : b = M) (hdx : 0 < dx) (hk0 : 0 < kappa) (heta : 0 < eta)
    (hetaM : eta < (1 - kappa) * M) (hth : 0 ≤ theta) (hc : Control a b kappa T dx L R j lam n)
    (grid : max (M - max a 0 - eta) 0 *
      Real.exp ((M - eta / 2) * T / dx * (Real.exp theta - 1) - theta * (R - j)) ≤ (1 - kappa) * M - eta) :
    ∀ i, L ≤ i → i ≤ R → windowRun L R lam (jump a b j) n i = run lam (jump a b j) n i :=
  windowRun_eq_run hL hR (hM ▸ le_max_left _ _) (hM ▸ le_max_right _ _)
    (Or.inr (by rw [hbM, hM]; exact (abs_nonneg a).trans (le_max_left _ _))) n hc.nonneg
    (rarefaction_cfl hL hR hM hab hbM hdx hk0 heta hetaM hth hc grid)

/-- **Window, rarefaction, explicit grid, mirror**, for `a < b` and `-a = M`. -/
theorem rarefaction_window_mirror {a b kappa T dx M eta theta : ℝ} {lam : ℕ → ℝ} {L R j : ℤ} {n : ℕ} (hL : L ≤ j)
    (hR : j < R) (hM : M = max |a| |b|) (hab : a < b) (haM : -a = M) (hdx : 0 < dx) (hk0 : 0 < kappa) (heta : 0 < eta)
    (hetaM : eta < (1 - kappa) * M) (hth : 0 ≤ theta) (hc : Control a b kappa T dx L R j lam n)
    (grid : max (M - max (-b) 0 - eta) 0 *
      Real.exp ((M - eta / 2) * T / dx * (Real.exp theta - 1) - theta * (j + 1 - L)) ≤ (1 - kappa) * M - eta) :
    ∀ i, L ≤ i → i ≤ R → windowRun L R lam (jump a b j) n i = run lam (jump a b j) n i :=
  windowRun_eq_run hL hR (hM ▸ le_max_left _ _) (hM ▸ le_max_right _ _)
    (Or.inl (by linarith [(abs_nonneg a).trans (hM ▸ le_max_left _ _ : |a| ≤ M)])) n hc.nonneg
    (rarefaction_cfl_mirror hL hR hM hab haM hdx hk0 heta hetaM hth hc grid)

/-- **Window, rarefaction, fine grids.** The quantifiers are those of `rarefaction_cfl_fine`. -/
theorem rarefaction_window_fine {a b kappa T d M : ℝ} (hM : M = max |a| |b|) (hab : a < b) (hk0 : 0 < kappa)
    (hk1 : kappa < 1) (hd : 0 < d) (hT : T * M * (1 + kappa) / 2 < d) :
    ∃ D0 > 0, ∀ dx : ℝ, 0 < dx → dx ≤ D0 → ∀ L j R : ℤ, L ≤ j → j < R →
      (b = M ∧ d - dx ≤ (R - j) * dx ∨ -a = M ∧ d - dx ≤ (j + 1 - L) * dx) →
      ∀ (lam : ℕ → ℝ) (n : ℕ), Control a b kappa T dx L R j lam n →
        ∀ i, L ≤ i → i ≤ R → windowRun L R lam (jump a b j) n i = run lam (jump a b j) n i := by
  obtain ⟨D0, hD0, h⟩ := rarefaction_cfl_fine hM hab hk0 hk1 hd hT
  refine ⟨D0, hD0, fun dx hdx hD L j R hL hR hend lam n hc => ?_⟩
  have M0 : 0 ≤ M := (abs_nonneg a).trans (hM ▸ le_max_left _ _)
  have hE : a ≤ 0 ∨ 0 ≤ b := by
    rcases hend with ⟨hbM, _⟩ | ⟨haM, _⟩
    · exact Or.inr (M0.trans_eq hbM.symm)
    · exact Or.inl (by linarith)
  exact windowRun_eq_run hL hR (hM ▸ le_max_left _ _) (hM ▸ le_max_right _ _) hE n hc.nonneg
    (h dx hdx hD L j R hL hR hend lam n hc)

/-! ## `kappa = 1` is not enough for a rarefaction -/

/-- The run on the window at step `n` reads the ratios `lam k` for `k < n` only. -/
theorem windowRun_congr {L R : ℤ} {lam lam' : ℕ → ℝ} (u : ℤ → ℝ) (n : ℕ) (h : ∀ k < n, lam k = lam' k) :
    windowRun L R lam u n = windowRun L R lam' u n := by
  induction n with
  | zero => rfl
  | succ n ih => simp only [windowRun, ih fun k hk => h k (hk.trans n.lt_succ_self), h n n.lt_succ_self]

/-- With a positive constant ratio, the `i`-th cell right of the jump is below `b = M` from step `i` on. -/
theorem run_lt {a M c : ℝ} {j : ℤ} (ha : 0 < a) (haM : a < M) (hc : 0 < c) (hcM : c * M ≤ 1) (n : ℕ) :
    ∀ i : ℕ, i ≤ n → run (fun _ => c) (jump a M j) n (j + i) < M := by
  have M0 : 0 < M := ha.trans haM
  have ha' : |a| ≤ M := by rw [abs_of_pos ha]; exact haM.le
  have hM' : |M| ≤ M := (abs_of_pos M0).le
  have left : ∀ n : ℕ, run (fun _ => c) (jump a M j) n j = a := fun n =>
    run_left_eq ha' hM' ha M0.le n (fun _ _ => hc.le) (fun _ _ => hcM) j le_rfl
  induction n with
  | zero =>
    intro i hi
    obtain rfl : i = 0 := by omega
    rw [Nat.cast_zero, add_zero, left]
    exact haM
  | succ n ih =>
    intro i hi
    rcases i with _ | i
    · rw [Nat.cast_zero, add_zero, left]
      exact haM
    · have pos := run_right_nonneg (j := j) ha' hM' M0.le n (fun _ _ => hc.le) (fun _ _ => hcM)
      have hp := ih i (by omega)
      have p0 : 0 ≤ run (fun _ => c) (jump a M j) n (j + i) := by
        rcases i with _ | i
        · rw [Nat.cast_zero, add_zero, left]
          exact ha.le
        · exact pos _ (by omega)
      have q0 := pos (j + (i + 1 : ℕ)) (by omega)
      have r0 := pos (j + (i + 1 : ℕ) + 1) (by omega)
      have qM := (abs_le.mp (abs_run_le_used (abs_jump_le ha' hM' j) n (fun _ _ => hc.le) (fun _ _ => hcM)
        (j + (i + 1 : ℕ)))).2
      simp only [run, step, update]
      rw [show j + ((i + 1 : ℕ) : ℤ) - 1 = j + i by push_cast; ring, F_of_right_nonneg r0, F_of_right_nonneg q0,
        max_eq_left q0, max_eq_left p0]
      generalize run (fun _ => c) (jump a M j) n (j + i) = p at *
      generalize run (fun _ => c) (jump a M j) n (j + (i + 1 : ℕ)) = q at *
      have h1 : 0 < c * ((M - p) * (M + p)) := mul_pos hc (mul_pos (by linarith) (by linarith))
      have h2 : 0 ≤ (M - q) * (2 - c * (M + q)) :=
        mul_nonneg (by linarith) (by linarith [mul_le_mul_of_nonneg_left qM hc.le])
      linarith

/-- **`rarefaction_cfl_fine` is false for `kappa = 1`.** Data (1, 2), `T = 1/2`, `d = 2`, so `T * M * (1 + kappa) / 2 = 1`
is below `d`. There are grids as fine as one likes, with steps that satisfy the control, and a step with `lam k * M > 1`:
once small steps have brought the last cell below `M`, the next first attempt may be 1 / (last cell). -/
theorem rarefaction_cfl_fine_false :
    ∀ D0 > 0, ∃ dx : ℝ, 0 < dx ∧ dx ≤ D0 ∧ ∃ (R : ℤ) (lam : ℕ → ℝ) (n : ℕ), 0 < R ∧ 2 - dx ≤ (R - (0 : ℤ)) * dx ∧
      Control 1 2 1 (1 / 2) dx 0 R 0 lam n ∧ ∃ k < n, 1 < lam k * 2 := by
  intro D0 hD0
  have dx0 : 0 < min D0 (1 / 4) := by positivity
  have dx1 : min D0 (1 / 4) ≤ 1 / 4 := min_le_right _ _
  refine ⟨min D0 (1 / 4), dx0, min_le_left _ _, ?_⟩
  generalize min D0 (1 / 4) = dx at dx0 dx1
  obtain ⟨N, hN⟩ := exists_nat_ge (2 / dx)
  rw [div_le_iff₀ dx0] at hN
  have N0 : 0 < N := by
    rcases Nat.eq_zero_or_pos N with rfl | h
    · norm_num at hN
    · exact h
  have N0' : (0 : ℝ) < N := by exact_mod_cast N0
  -- N + 1 small steps c, then one step 1 / v, with v the last cell after N steps
  set c : ℝ := 1 / (4 * (N + 1)) with hc
  have c0 : 0 < c := by positivity
  have c1 : c * 2 ≤ 1 := by
    rw [hc, div_mul_eq_mul_div, div_le_one (by positivity)]
    linarith
  have h1 : |(1 : ℝ)| ≤ 2 := by norm_num
  have h2 : |(2 : ℝ)| ≤ 2 := by norm_num
  have l0 : ∀ k : ℕ, (0 : ℝ) ≤ (fun _ : ℕ => c) k := fun _ => c0.le
  have l1 : ∀ k : ℕ, (fun _ : ℕ => c) k * 2 ≤ 1 := fun _ => c1
  have hLR : (0 : ℤ) ≤ N := by omega
  have loc := windowRun_local_cfl (a := 1) (b := 2) (j := 0) hLR h1 h2 l0 l1
  have rng := fun n => windowRun_mem_range (a := 1) (b := 2) (j := 0) hLR n (fun k _ => l0 k) fun k _ => loc k
  rw [min_eq_left (by norm_num : (1 : ℝ) ≤ 2), max_eq_right (by norm_num : (1 : ℝ) ≤ 2)] at rng
  have eq := windowRun_eq_run (j := 0) (L := 0) (R := N) le_rfl (by omega) h1 h2 (Or.inr (by norm_num)) N
    (fun k _ => l0 k) fun k _ => l1 k
  set v := windowRun 0 N (fun _ => c) (jump 1 2 0) N N with hv
  have v1 : 1 ≤ v := (rng N N hLR le_rfl).1
  have v2 : v < 2 := by
    rw [hv, eq N hLR le_rfl]
    have h := run_lt (j := 0) one_pos one_lt_two c0 c1 N N le_rfl
    rwa [zero_add] at h
  have top : ∀ i : ℤ, 0 ≤ i → i ≤ N → windowRun 0 N (fun _ => c) (jump 1 2 0) N i ≤ v := by
    intro i hi hi'
    rw [hv, eq i hi hi', eq N hLR le_rfl]
    exact monotone_int_of_le_succ (run_mono_cell (j := 0) h1 h2 (by norm_num) N (fun k _ => l0 k) fun k _ => l1 k) hi'
  have top' : ∀ i : ℤ, 0 ≤ i → i ≤ N → windowRun 0 N (fun _ => c) (jump 1 2 0) (N + 1) i ≤ v := by
    intro i _ _
    have lo : ∀ i : ℤ, 0 ≤ max 0 (min i (N : ℤ)) := fun i => le_max_left _ _
    have hi : ∀ i : ℤ, max 0 (min i (N : ℤ)) ≤ N := fun i => max_le hLR (min_le_right _ _)
    have cell := fun i : ℤ => (⟨(rng N _ (lo i) (hi i)).1, top _ (lo i) (hi i)⟩ :
      extend 0 N (windowRun 0 N (fun _ => c) (jump 1 2 0) N) i ∈ Set.Icc 1 v)
    exact (update_mem_range c0.le (loc N _ (lo _) (hi _)) (loc N _ (lo _) (hi _)) (loc N _ (lo _) (hi _))
      (cell (i - 1)) (cell i) (cell (i + 1))).2
  have small : ∀ n i, n ≤ N + 1 → 0 ≤ i → i ≤ (N : ℤ) →
      windowRun 0 N (fun k => if k ≤ N then c else 1 / v) (jump 1 2 0) n i =
        windowRun 0 N (fun _ => c) (jump 1 2 0) n i := fun n i hn _ _ =>
    congrFun (windowRun_congr _ n fun k hk => if_pos (by omega)) i
  have size : ∀ n i, 0 ≤ i → i ≤ (N : ℤ) → |windowRun 0 N (fun _ => c) (jump 1 2 0) n i| =
      windowRun 0 N (fun _ => c) (jump 1 2 0) n i := fun n i hi hi' =>
    abs_of_nonneg (zero_le_one.trans (rng n i hi hi').1)
  have v0 : 0 < v := by linarith
  have last : ∀ x : ℝ, x ≤ v → 1 / v * x ≤ 1 := fun x hx => by
    rw [div_mul_eq_mul_div, one_mul, div_le_one v0]
    exact hx
  refine ⟨N, fun k => if k ≤ N then c else 1 / v, N + 2, by omega, ?_, ⟨?_, ?_, ?_, ?_⟩, N + 1, by omega, ?_⟩
  · push_cast
    linarith
  · intro k _
    dsimp only
    split_ifs
    · exact c0.le
    · positivity
  · intro k hk i hi hi'
    rw [small k i (by omega) hi hi']
    split_ifs with h
    · exact loc k i hi hi'
    · obtain rfl : k = N + 1 := by omega
      rw [size _ i hi hi']
      exact last _ (top' i hi hi')
  · intro k hk i hi hi'
    rw [small k i (by omega) hi hi']
    split_ifs with h
    · exact loc k i hi hi'
    · obtain rfl : k = N := by omega
      rw [size _ i hi hi']
      exact last _ (top i hi hi')
  · have s : ∑ k ∈ Finset.range (N + 1), (if k ≤ N then c else 1 / v) * dx = 1 / 4 * dx := by
      rw [Finset.sum_congr rfl fun k hk => by rw [if_pos (Nat.lt_succ_iff.mp (Finset.mem_range.mp hk))],
        Finset.sum_const, Finset.card_range, nsmul_eq_mul, hc]
      push_cast
      field_simp
    rw [Finset.sum_range_succ, s, if_neg (by omega)]
    have h := mul_le_mul_of_nonneg_right ((div_le_one v0).mpr v1) dx0.le
    linarith
  · dsimp only
    rw [if_neg (by omega), div_mul_eq_mul_div, one_mul, one_lt_div v0]
    exact v2

/-! ## The hypotheses can be met -/

/-- A constant ratio `c` with `c * M ≤ kappa ≤ 1` satisfies the control for every number of steps that the total time
allows, on every window. -/
theorem control_const {a b kappa T dx M c : ℝ} {L R j : ℤ} (hLR : L ≤ R) (hM : M = max |a| |b|) (hc : 0 ≤ c)
    (hcM : c * M ≤ kappa) (hk1 : kappa ≤ 1) (n : ℕ) (hT : n * (c * dx) ≤ T) :
    Control a b kappa T dx L R j (fun _ => c) n := by
  have ha : |a| ≤ M := hM ▸ le_max_left _ _
  have hb : |b| ≤ M := hM ▸ le_max_right _ _
  have loc := windowRun_local_cfl (j := j) hLR ha hb (fun _ : ℕ => hc) (fun _ => hcM.trans hk1)
  refine ⟨fun _ _ => hc, fun k _ => loc k, fun k _ i hi hi' => ?_, by simpa using hT⟩
  have h := windowRun_mem_range hLR k (fun _ _ => hc) (fun m _ => loc m) i hi hi'
  exact (mul_le_mul_of_nonneg_left (abs_le.mpr ⟨(le_min (abs_le.mp ha).1 (abs_le.mp hb).1).trans h.1,
    h.2.trans (max_le (abs_le.mp ha).2 (abs_le.mp hb).2)⟩) hc).trans hcM

/-- The shock (2, 1) on 200 cells of width 1/100, `T = 1/2`, `kappa = 9/10`: the ratio 9/20 satisfies the control for
every `n ≤ 111`, which is every `n` that the total time allows. -/
theorem shock_example (n : ℕ) (hn : n ≤ 111) :
    Control 2 1 (9 / 10) (1 / 2) (1 / 100) (-99) 100 0 (fun _ => 9 / 20) n ∧
      ∀ i, -99 ≤ i → i ≤ 100 →
        windowRun (-99) 100 (fun _ => 9 / 20) (jump 2 1 0) n i = run (fun _ => 9 / 20) (jump 2 1 0) n i := by
  have hn' : (n : ℝ) ≤ 111 := by exact_mod_cast hn
  have c : Control 2 1 (9 / 10) (1 / 2) (1 / 100) (-99) 100 0 (fun _ => 9 / 20) n :=
    control_const (M := 2) (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num) n (by linarith)
  exact ⟨c, shock_window (by norm_num) (by norm_num) (by norm_num) (Or.inr (by norm_num)) n c.nonneg c.accepted⟩

/-- For `rarefaction_cfl_fine`: below every `D0` there is a grid that is long enough on both sides, on which the ratio
`kappa / M` satisfies the control for every `n` that the total time allows, and the total time allows at least `N` steps,
with `N` as large as one likes. -/
theorem rarefaction_fine_example {a b kappa T d M : ℝ} (hM : M = max |a| |b|) (hab : a < b) (hk0 : 0 < kappa)
    (hk1 : kappa ≤ 1) (hT : 0 < T) :
    ∀ D0 > 0, ∀ N : ℕ, ∃ dx : ℝ, 0 < dx ∧ dx ≤ D0 ∧ ∃ L j R : ℤ, L ≤ j ∧ j < R ∧
      d - dx ≤ (R - j) * dx ∧ d - dx ≤ (j + 1 - L) * dx ∧ 0 < kappa / M ∧ N * (kappa / M * dx) ≤ T ∧
      ∀ n : ℕ, n * (kappa / M * dx) ≤ T → Control a b kappa T dx L R j (fun _ => kappa / M) n := by
  intro D0 hD0 N
  have M0 : 0 < M := by
    have ha : |a| ≤ M := hM ▸ le_max_left _ _
    have hb : |b| ≤ M := hM ▸ le_max_right _ _
    linarith [(abs_le.mp ha).1, (abs_le.mp hb).2]
  have c0 : 0 < kappa / M := div_pos hk0 M0
  have dx0 : 0 < min D0 (T / ((N + 1) * (kappa / M))) := by positivity
  have dx1 := min_le_right D0 (T / ((N + 1) * (kappa / M)))
  refine ⟨min D0 (T / ((N + 1) * (kappa / M))), dx0, min_le_left _ _, ?_⟩
  generalize min D0 (T / ((N + 1) * (kappa / M))) = dx at dx0 dx1
  rw [le_div_iff₀ (by positivity)] at dx1
  obtain ⟨r, hr⟩ := exists_nat_ge (d / dx)
  rw [div_le_iff₀ dx0] at hr
  refine ⟨-r, 0, r + 1, by omega, by omega, ?_, ?_, c0, by linarith [mul_pos c0 dx0], fun n hn =>
    control_const (by omega) hM c0.le (div_mul_cancel₀ _ M0.ne').le hk1 n hn⟩
  · push_cast
    linarith
  · push_cast
    linarith

#print axioms shock_cfl
#print axioms upwind_tail
#print axioms upwind_tail_chernoff
#print axioms rarefaction_cfl
#print axioms rarefaction_cfl_mirror
#print axioms rarefaction_cfl_fine
#print axioms shock_window
#print axioms rarefaction_window
#print axioms rarefaction_window_mirror
#print axioms rarefaction_window_fine
#print axioms rarefaction_cfl_fine_false
#print axioms control_const
#print axioms shock_example
#print axioms rarefaction_fine_example

end BurgersGodunov
