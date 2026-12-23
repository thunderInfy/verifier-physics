import NotebookRuns
import Mathlib.Analysis.SpecialFunctions.Integrals.Basic
import Mathlib.MeasureTheory.Integral.Prod

/-!
# The rate of the window run towards the rarefaction fan

The first-order Godunov run of `NotebookRuns.lean`, from one jump `a < b`, against the exact fan. The only thing
assumed of a step is that it was accepted: `0 ≤ lam k` and `lam k * |cell| ≤ 1` on the window.

The proof does not compare neighbouring cells with the fan. It counts, for each level `v`, how many cells are below `v`
(`cellsBelow`) and how far the fan's level has gone (`fanLevel`), and shows that the integral over the levels of the
squared difference (`energy`) grows by at most `lam (b² - (max a 0)²) / 2` in a step. The `L1` distance is the integral
of the absolute difference (Tonelli), so Cauchy-Schwarz gives the square root.

Not covered: that the fan is the entropy solution of Burgers' equation (standard, not proved here), PyClaw's code,
floating-point numbers, shocks (`b < a`).
-/

namespace BurgersGodunov

open MeasureTheory intervalIntegral Finset

/-! ## Levels -/

/-- 1 at the levels above `w`, 0 at the others. -/
noncomputable def ind (w v : ℝ) : ℝ := if w < v then 1 else 0

/-- How many of the cells `1, ..., N` are below the level `v`. -/
noncomputable def cellsBelow (N : ℕ) (w : ℕ → ℝ) (v : ℝ) : ℝ := ∑ i ∈ range N, ind (w (i + 1)) v

/-- How far the level `v` of the fan has gone after the sum of ratios `s`, in cells, stopped at the window end `N`. -/
noncomputable def fanLevel (N : ℕ) (s v : ℝ) : ℝ := min (v * s) N

/-- The squared distance of the two, integrated over the levels from `w 0` to `b`. -/
noncomputable def energy (N : ℕ) (b : ℝ) (w : ℕ → ℝ) (s : ℝ) : ℝ :=
  ∫ v in (w 0)..b, (cellsBelow N w v - fanLevel N s v) ^ 2

theorem fanLevel_continuous (N : ℕ) (s : ℝ) : Continuous (fanLevel N s) := by unfold fanLevel; fun_prop

theorem ind_mono (w : ℝ) : Monotone (ind w) := by
  intro x y h
  unfold ind
  split_ifs with h1 h2
  · exact le_rfl
  · exact absurd (h1.trans_le h) h2
  · exact zero_le_one
  · exact le_rfl

theorem ind_mul_intervalIntegrable (w : ℝ) {g : ℝ → ℝ} (hg : Continuous g) (x y : ℝ) :
    IntervalIntegrable (fun v => ind w v * g v) volume x y :=
  (ind_mono w).intervalIntegrable.mul_continuousOn hg.continuousOn

theorem cellsBelow_intervalIntegrable (N : ℕ) (w : ℕ → ℝ) (x y : ℝ) :
    IntervalIntegrable (cellsBelow N w) volume x y := by
  refine Monotone.intervalIntegrable fun _ _ h => ?_
  exact sum_le_sum fun i _ => ind_mono _ h

theorem integral_ind_mul {c w b : ℝ} (hc : c ≤ w) (hb : w ≤ b) {g : ℝ → ℝ} (hg : Continuous g) :
    ∫ v in c..b, ind w v * g v = ∫ v in w..b, g v := by
  rw [← integral_add_adjacent_intervals (ind_mul_intervalIntegrable w hg c w) (ind_mul_intervalIntegrable w hg w b)]
  have h1 : ∫ v in c..w, ind w v * g v = 0 := by
    rw [integral_congr (g := fun _ => (0 : ℝ))]
    · simp
    · intro v hv
      rw [Set.uIcc_of_le hc] at hv
      simp [ind, not_lt.mpr hv.2]
  have h2 : ∫ v in w..b, ind w v * g v = ∫ v in w..b, g v := by
    refine integral_congr_ae (Filter.Eventually.of_forall fun v hv => ?_)
    rw [Set.uIoc_of_le hb] at hv
    simp [ind, hv.1]
  rw [h1, h2, zero_add]

/-- Sorted cells fill the levels from the first cell on, so the square of the count is a sum too. -/
theorem cellsBelow_sq {w : ℕ → ℝ} (v : ℝ) (N : ℕ) (hw : ∀ i < N, w i ≤ w (i + 1)) :
    cellsBelow N w v ^ 2 = ∑ i ∈ range N, ind (w (i + 1)) v * (2 * i + 1) := by
  have full : ∀ m, (∀ i < m, w i ≤ w (i + 1)) → w m < v → cellsBelow m w v = m := by
    intro m
    induction m with
    | zero => intro _ _; simp [cellsBelow]
    | succ m ih =>
      intro h hv
      have := ih (fun i hi => h i (hi.trans m.lt_succ_self)) ((h m m.lt_succ_self).trans_lt hv)
      rw [cellsBelow, sum_range_succ, ← cellsBelow, this, ind, if_pos hv]
      push_cast; ring
  induction N with
  | zero => simp [cellsBelow]
  | succ N ih =>
    have hw' : ∀ i < N, w i ≤ w (i + 1) := fun i hi => hw i (hi.trans N.lt_succ_self)
    rw [sum_range_succ, ← ih hw', cellsBelow, sum_range_succ, ← cellsBelow]
    by_cases h : w (N + 1) < v
    · rw [full N hw' ((hw N N.lt_succ_self).trans_lt h), ind, if_pos h]
      ring
    · rw [ind, if_neg h]
      ring

/-- The energy as one integral per cell. -/
theorem energy_eq {N : ℕ} {b : ℝ} {w : ℕ → ℝ} (s : ℝ) (hw : ∀ i < N, w i ≤ w (i + 1)) (h0 : ∀ i ≤ N, w 0 ≤ w i)
    (hb : ∀ i ≤ N, w i ≤ b) :
    energy N b w s = ∑ i ∈ range N, (∫ v in (w (i + 1))..b, (2 * i + 1 - 2 * fanLevel N s v)) +
      ∫ v in (w 0)..b, fanLevel N s v ^ 2 := by
  have cY := fanLevel_continuous N s
  have e : ∀ v, (cellsBelow N w v - fanLevel N s v) ^ 2 =
      ∑ i ∈ range N, ind (w (i + 1)) v * (2 * i + 1 - 2 * fanLevel N s v) + fanLevel N s v ^ 2 := by
    intro v
    rw [sub_sq, cellsBelow_sq v N hw, cellsBelow, mul_sum, sum_mul, ← sum_sub_distrib]
    congr 1
    exact sum_congr rfl fun i _ => by ring
  have int : ∀ i ∈ range N, IntervalIntegrable
      (fun v => ind (w (i + 1)) v * (2 * i + 1 - 2 * fanLevel N s v)) volume (w 0) b :=
    fun i _ => ind_mul_intervalIntegrable _ (by fun_prop) _ _
  simp only [energy, e]
  rw [integral_add (by simpa only [Finset.sum_fn] using IntervalIntegrable.sum (range N) int)
    ((cY.pow 2).intervalIntegrable _ _), integral_finset_sum int]
  congr 1
  refine sum_congr rfl fun i hi => ?_
  have hi := mem_range.mp hi
  exact integral_ind_mul (h0 _ hi) (hb _ hi) (g := fun v => 2 * i + 1 - 2 * fanLevel N s v) (by fun_prop)

/-- Summation by parts, for any continuous `y`: from one integral per cell to one per step between two cells. -/
theorem levels_by_parts {y : ℝ → ℝ} (hy : Continuous y) (b : ℝ) (w : ℕ → ℝ) (m : ℕ) :
    ∑ i ∈ range m, (∫ v in (w (i + 1))..b, (2 * i + 1 - 2 * y v)) + ∫ v in (w 0)..b, y v ^ 2 =
      ∑ i ∈ range m, (∫ v in (w i)..(w (i + 1)), (i - y v) ^ 2) + ∫ v in (w m)..b, (m - y v) ^ 2 := by
  induction m with
  | zero => simp
  | succ m ih =>
    have c1 : Continuous fun v => (m - y v) ^ 2 := by fun_prop
    have c2 : Continuous fun v => 2 * (m : ℝ) + 1 - 2 * y v := by fun_prop
    have h1 := integral_add_adjacent_intervals (c1.intervalIntegrable (w m) (w (m + 1)) (μ := volume))
      (c1.intervalIntegrable (w (m + 1)) b)
    have h2 := integral_add (c1.intervalIntegrable (w (m + 1)) b (μ := volume)) (c2.intervalIntegrable (w (m + 1)) b)
    have e : ∀ v, (((m + 1 : ℕ) : ℝ) - y v) ^ 2 = (m - y v) ^ 2 + (2 * m + 1 - 2 * y v) := fun v => by
      push_cast; ring
    rw [sum_range_succ, sum_range_succ]
    simp only [e]
    linarith

/-! ## One step -/

/-- The bathtub principle: the levels leave the cell from its upper end, and `g` is least there. -/
theorem bathtub {lam p q q' : ℝ} {g : ℝ → ℝ} (hg : Continuous g) (anti : Antitone g) (h1 : p ≤ q') (h2 : q' ≤ q)
    (h01 : ∀ v ∈ Set.Icc p q, 0 ≤ lam * v ∧ lam * v ≤ 1) (mass : ∫ v in p..q, lam * v = q - q') :
    ∫ v in q'..q, g v ≤ ∫ v in p..q, lam * v * g v := by
  set k := g q'
  have c1 : Continuous fun v => lam * v * (g v - k) := by fun_prop
  have c2 : Continuous fun v => lam * v * k := by fun_prop
  have lo : 0 ≤ ∫ v in p..q', lam * v * (g v - k) := integral_nonneg h1 fun v hv =>
    mul_nonneg (h01 v ⟨hv.1, hv.2.trans h2⟩).1 (sub_nonneg.mpr (anti hv.2))
  have hi : ∫ v in q'..q, (g v - k) ≤ ∫ v in q'..q, lam * v * (g v - k) := by
    refine integral_mono_on h2 ((hg.sub continuous_const).intervalIntegrable _ _) (c1.intervalIntegrable _ _) ?_
    intro v hv
    have a := (h01 v ⟨h1.trans hv.1, hv.2⟩).2
    have b := anti hv.1
    nlinarith
  have s := integral_add_adjacent_intervals (c1.intervalIntegrable p q' (μ := volume)) (c1.intervalIntegrable q' q)
  have t := integral_add (c1.intervalIntegrable p q (μ := volume)) (c2.intervalIntegrable p q)
  have e : ∀ v, lam * v * (g v - k) + lam * v * k = lam * v * g v := fun v => by ring
  simp only [e] at t
  rw [intervalIntegral.integral_mul_const, mass] at t
  rw [integral_sub (hg.intervalIntegrable _ _) (continuous_const.intervalIntegrable _ _), intervalIntegral.integral_const,
    smul_eq_mul] at hi
  linarith

/-- One level: with the share `t` it moves from `x` to `x + 1`, and the fan goes from `min y N` to `min (y + t) N`. -/
theorem level_step {x y t N : ℝ} (t0 : 0 ≤ t) (t1 : t ≤ 1) (hx : x + 1 ≤ N) :
    t * (2 * x + 1 - 2 * min (y + t) N) + (x - min (y + t) N) ^ 2 ≤ (x - min y N) ^ 2 + t := by
  rcases le_total (y + t) N with h | h
  · rw [min_eq_left h, min_eq_left (by linarith)]
    nlinarith [sq_nonneg t]
  · rw [min_eq_right h]
    rcases le_total y N with h' | h'
    · rw [min_eq_left h']
      -- the parabola in the fan's position has its minimum at `x + t ≤ N ≤ y + t`
      nlinarith [mul_nonneg (sub_nonneg.mpr h) (by linarith : 0 ≤ (N - (x + t)) + (y - x)), sq_nonneg t]
    · rw [min_eq_right h']
      nlinarith [mul_nonneg t0 (by linarith : 0 ≤ N - x)]

/-- **One step** raises the energy by at most `lam (b² - (w 0)²) / 2`. -/
theorem energy_step_le {N : ℕ} {b lam s : ℝ} {w w' : ℕ → ℝ} (hlam : 0 ≤ lam) (hs : 0 ≤ s) (hw0 : 0 ≤ w 0)
    (hw : ∀ i < N, w i ≤ w (i + 1)) (hb : ∀ i ≤ N, w i ≤ b) (hacc : ∀ i ≤ N, lam * w i ≤ 1) (h0 : w' 0 = w 0)
    (hstep : ∀ i < N, w' (i + 1) = w (i + 1) - lam * (w (i + 1) ^ 2 / 2 - w i ^ 2 / 2))
    (hw' : ∀ i < N, w' i ≤ w' (i + 1)) (hb' : ∀ i ≤ N, w' i ≤ b) (hlow : ∀ i < N, w i ≤ w' (i + 1)) :
    energy N b w' (s + lam) ≤ energy N b w s + lam * (b ^ 2 - w 0 ^ 2) / 2 := by
  have up : ∀ u : ℕ → ℝ, (∀ i < N, u i ≤ u (i + 1)) → ∀ i ≤ N, u 0 ≤ u i := by
    intro u hu i
    induction i with
    | zero => exact fun _ => le_rfl
    | succ i ih => exact fun hi => (ih (by omega)).trans (hu i hi)
  have pos : ∀ i ≤ N, 0 ≤ w i := fun i hi => hw0.trans (up w hw i hi)
  set y := fanLevel N s with hy
  set y' := fanLevel N (s + lam) with hy'
  have cy : Continuous y := fanLevel_continuous _ _
  have cy' : Continuous y' := fanLevel_continuous _ _
  have mono : Monotone y' := fun u v h =>
    min_le_min_right _ (mul_le_mul_of_nonneg_right h (add_nonneg hs hlam))
  have mass : ∀ i, ∫ v in (w i)..(w (i + 1)), lam * v = lam * (w (i + 1) ^ 2 / 2 - w i ^ 2 / 2) := fun i => by
    rw [intervalIntegral.integral_const_mul, integral_id]; ring
  -- the bathtub principle in each cell
  have cell : ∀ i ∈ range N, ∫ v in (w' (i + 1))..b, (2 * i + 1 - 2 * y' v) ≤
      (∫ v in (w i)..(w (i + 1)), lam * v * (2 * i + 1 - 2 * y' v)) +
        ∫ v in (w (i + 1))..b, (2 * i + 1 - 2 * y' v) := by
    intro i hi
    have hi := mem_range.mp hi
    have c : Continuous fun v => 2 * (i : ℝ) + 1 - 2 * y' v := by fun_prop
    have m0 : 0 ≤ lam * (w (i + 1) ^ 2 / 2 - w i ^ 2 / 2) :=
      mul_nonneg hlam (by nlinarith [hw i hi, pos i hi.le])
    rw [← integral_add_adjacent_intervals (c.intervalIntegrable (w' (i + 1)) (w (i + 1)) (μ := volume))
      (c.intervalIntegrable (w (i + 1)) b)]
    refine add_le_add (bathtub c (fun u v h => by linarith [mono h]) (hlow i hi) (by rw [hstep i hi]; linarith)
      (fun v hv => ⟨mul_nonneg hlam ((pos i hi.le).trans hv.1),
        (mul_le_mul_of_nonneg_left hv.2 hlam).trans (hacc _ hi)⟩) (by rw [mass, hstep i hi]; ring)) le_rfl
  -- each level
  have level : ∀ i ∈ range N, (∫ v in (w i)..(w (i + 1)), lam * v * (2 * i + 1 - 2 * y' v)) +
      ∫ v in (w i)..(w (i + 1)), (i - y' v) ^ 2 ≤
      (∫ v in (w i)..(w (i + 1)), (i - y v) ^ 2) + lam * (w (i + 1) ^ 2 / 2 - w i ^ 2 / 2) := by
    intro i hi
    have hi := mem_range.mp hi
    have hN : (i : ℝ) + 1 ≤ N := by exact_mod_cast hi
    have c1 : Continuous fun v => lam * v * (2 * (i : ℝ) + 1 - 2 * y' v) := by fun_prop
    have c2 : Continuous fun v => ((i : ℝ) - y' v) ^ 2 := by fun_prop
    have c3 : Continuous fun v => ((i : ℝ) - y v) ^ 2 := by fun_prop
    have c4 : Continuous fun v => lam * v := by fun_prop
    rw [← mass, ← integral_add (c1.intervalIntegrable _ _) (c2.intervalIntegrable _ _),
      ← integral_add (c3.intervalIntegrable _ _) (c4.intervalIntegrable _ _)]
    refine integral_mono_on (hw i hi) ((c1.add c2).intervalIntegrable _ _) ((c3.add c4).intervalIntegrable _ _) ?_
    intro v hv
    have h := level_step (x := i) (y := v * s) (mul_nonneg hlam ((pos i hi.le).trans hv.1))
      ((mul_le_mul_of_nonneg_left hv.2 hlam).trans (hacc _ hi)) hN
    rwa [show v * s + lam * v = v * (s + lam) by ring] at h
  -- the levels that have already left the window
  have top : ∫ v in (w N)..b, (N - y' v) ^ 2 ≤ ∫ v in (w N)..b, (N - y v) ^ 2 := by
    refine integral_mono_on (hb N le_rfl) (Continuous.intervalIntegrable (by fun_prop) _ _)
      (Continuous.intervalIntegrable (by fun_prop) _ _) ?_
    intro v hv
    have v0 := (pos N le_rfl).trans hv.1
    have a : y v ≤ y' v := min_le_min_right _ (mul_le_mul_of_nonneg_left (by linarith) v0)
    have b : y' v ≤ N := min_le_right _ _
    exact pow_le_pow_left₀ (by linarith) (by linarith) 2
  have tele : ∑ i ∈ range N, lam * (w (i + 1) ^ 2 / 2 - w i ^ 2 / 2) = lam * (w N ^ 2 / 2 - w 0 ^ 2 / 2) := by
    rw [← mul_sum, sum_range_sub fun i => w i ^ 2 / 2]
  have last : lam * (w N ^ 2 / 2 - w 0 ^ 2 / 2) ≤ lam * (b ^ 2 - w 0 ^ 2) / 2 := by
    have := mul_le_mul_of_nonneg_left (pow_le_pow_left₀ (pos N le_rfl) (hb N le_rfl) 2) hlam
    linarith
  have s1 := sum_le_sum cell
  have s2 := sum_le_sum level
  rw [sum_add_distrib] at s1
  rw [sum_add_distrib, sum_add_distrib, tele] at s2
  have p1 := levels_by_parts cy b w N
  have p2 := levels_by_parts cy' b w N
  rw [energy_eq (s + lam) hw' (up w' hw') hb', energy_eq s hw (up w hw) hb, h0]
  linarith

/-! ## The area between the cells and the fan -/

/-- The part of the cell `(i, i + 1)` that the level `v` of the fan has passed, between 0 and 1. -/
noncomputable def passed (s : ℝ) (i : ℕ) (v : ℝ) : ℝ := max 0 (min (v * s - i) 1)

theorem passed_continuous (s : ℝ) (i : ℕ) : Continuous (passed s i) := by unfold passed; fun_prop

theorem sum_passed {s v : ℝ} (h : 0 ≤ v * s) (N : ℕ) : ∑ i ∈ range N, passed s i v = fanLevel N s v := by
  induction N with
  | zero => simp [fanLevel, h]
  | succ N ih =>
    rw [sum_range_succ, ih, fanLevel, fanLevel, passed]
    push_cast
    rcases le_total (v * s) N with h1 | h1
    · rw [min_eq_left h1, min_eq_left (by linarith), min_eq_left (by linarith), max_eq_left (by linarith), add_zero]
    · rw [min_eq_right h1]
      rcases le_total (v * s) (N + 1) with h2 | h2
      · rw [min_eq_left h2, min_eq_left (by linarith), max_eq_right (by linarith)]; ring
      · rw [min_eq_right h2, min_eq_right (by linarith), max_eq_right zero_le_one]

/-- At one level the cells are all ahead of the fan or all behind it, so the distances add up without loss. -/
theorem sum_abs_level {w : ℕ → ℝ} {s v : ℝ} (N : ℕ) (hw : ∀ i < N, w i ≤ w (i + 1)) (h : 0 ≤ v * s) :
    ∑ i ∈ range N, |ind (w (i + 1)) v - passed s i v| = |cellsBelow N w v - fanLevel N s v| := by
  have up : ∀ k, ∀ i, i + k ≤ N → w i ≤ w (i + k) := by
    intro k
    induction k with
    | zero => exact fun i _ => le_rfl
    | succ k ih => exact fun i hi => (ih i (by omega)).trans (hw (i + k) (by omega))
  have p0 : ∀ i, 0 ≤ passed s i v := fun i => le_max_left _ _
  have p1 : ∀ i, passed s i v ≤ 1 := fun i => max_le zero_le_one (min_le_right _ _)
  rw [← sum_passed h, cellsBelow, ← sum_sub_distrib]
  by_cases H : ∃ m < N, w (m + 1) < v ∧ passed s m v < 1
  · obtain ⟨m, hm, hv, hp⟩ := H
    have hs : v * s < m + 1 := by
      by_contra hc
      rw [passed, min_eq_right (by linarith), max_eq_right zero_le_one] at hp
      exact lt_irrefl _ hp
    have nn : ∀ i ∈ range N, 0 ≤ ind (w (i + 1)) v - passed s i v := by
      intro i hi
      have hi := mem_range.mp hi
      unfold ind
      split_ifs with c
      · linarith [p1 i]
      · have : m < i := by
          by_contra hmi
          have := up (m - i) (i + 1) (by omega)
          rw [show i + 1 + (m - i) = m + 1 by omega] at this
          exact c (this.trans_lt hv)
        have : (m : ℝ) + 1 ≤ i := by exact_mod_cast this
        rw [passed, min_eq_left (by linarith), max_eq_left (by linarith), sub_zero]
    rw [abs_of_nonneg (sum_nonneg nn)]
    exact sum_congr rfl fun i hi => abs_of_nonneg (nn i hi)
  · push Not at H
    have np : ∀ i ∈ range N, ind (w (i + 1)) v - passed s i v ≤ 0 := by
      intro i hi
      unfold ind
      split_ifs with c
      · linarith [H i (mem_range.mp hi) c]
      · linarith [p0 i]
    rw [abs_of_nonpos (sum_nonpos np), ← sum_neg_distrib]
    exact sum_congr rfl fun i hi => abs_of_nonpos (np i hi)

/-- **The area in one cell, read along the levels** (Tonelli). `f` is the fan in the cell `(i, i + 1)`: it takes values
in `[c, b]`, and it is below the level `v` exactly up to the place `v s`. -/
theorem cell_area {c b s w : ℝ} {i : ℕ} {f : ℝ → ℝ} (hf : Measurable f) (hcw : c ≤ w) (hwb : w ≤ b)
    (hfm : ∀ x ∈ Set.Ioc (i : ℝ) (i + 1), f x ∈ Set.Icc c b)
    (hfl : ∀ x ∈ Set.Ioc (i : ℝ) (i + 1), ∀ v ∈ Set.Ioc c b, f x < v ↔ x < v * s) :
    ∫ x in (i : ℝ)..(i + 1), |w - f x| = ∫ v in c..b, |ind w v - passed s i v| := by
  have hcb := hcw.trans hwb
  have hi : (i : ℝ) ≤ i + 1 := by linarith
  -- at one place the distance is the measure of the levels between
  have e1 : ∀ x ∈ Set.Ioc (i : ℝ) (i + 1), |w - f x| = ∫ v in c..b, |ind w v - ind (f x) v| := by
    intro x hx
    obtain ⟨h1, h2⟩ := hfm x hx
    have key : ∀ p q : ℝ, c ≤ p → p ≤ q → q ≤ b → ∫ v in c..b, |ind p v - ind q v| = q - p := by
      intro p q hp hpq hq
      have e : ∀ v, |ind p v - ind q v| = ind p v * 1 - ind q v * 1 := by
        intro v
        rw [mul_one, mul_one]
        refine abs_of_nonneg (sub_nonneg.mpr ?_)
        unfold ind
        split_ifs with a b
        · exact le_rfl
        · exact absurd (hpq.trans_lt a) b
        · exact zero_le_one
        · exact le_rfl
      simp only [e]
      rw [integral_sub (ind_mul_intervalIntegrable p continuous_const _ _)
        (ind_mul_intervalIntegrable q continuous_const _ _),
        integral_ind_mul (g := fun _ => 1) hp (hpq.trans hq) continuous_const,
        integral_ind_mul (g := fun _ => 1) (hp.trans hpq) hq continuous_const]
      simp
    rcases le_total w (f x) with h | h
    · rw [key w (f x) hcw h h2, abs_of_nonpos (by linarith)]; ring
    · simp_rw [abs_sub_comm (ind w _)]
      rw [key (f x) w h1 h hwb, abs_of_nonneg (by linarith)]
  -- at one level the places between are the passed part of the cell, or the rest
  have e2 : ∀ v ∈ Set.Ioc c b, ∫ x in (i : ℝ)..(i + 1), |ind w v - ind (f x) v| = |ind w v - passed s i v| := by
    intro v hv
    set z := (i : ℝ) + passed s i v with hz
    have p0 : 0 ≤ passed s i v := le_max_left _ _
    have p1 : passed s i v ≤ 1 := max_le zero_le_one (min_le_right _ _)
    have a1 : (i : ℝ) ≤ z := by linarith
    have a2 : z ≤ i + 1 := by linarith
    have below : ∀ x, (i : ℝ) < x → x < z → ind (f x) v = 1 := by
      intro x h1 h2
      refine if_pos ((hfl x ⟨h1, h2.le.trans a2⟩ v hv).mpr ?_)
      by_contra hc
      have : passed s i v ≤ x - i := max_le (by linarith) ((min_le_left _ _).trans (by linarith))
      linarith
    have above : ∀ x ∈ Set.Ioc z ((i : ℝ) + 1), ind (f x) v = 0 := by
      intro x hx
      refine if_neg fun hc => ?_
      have := (hfl x ⟨a1.trans_lt hx.1, hx.2⟩ v hv).mp hc
      have h3 : x - i ≤ passed s i v := (le_min (by linarith) (by linarith [hx.2])).trans (le_max_right _ _)
      linarith [hx.1]
    have i1 : ∀ᵐ x : ℝ, x ∈ Set.uIoc (i : ℝ) z → |ind w v - 1| = |ind w v - ind (f x) v| := by
      have hne : ∀ᵐ x : ℝ, x ≠ z := by simp [ae_iff, measure_singleton]
      filter_upwards [hne] with x hx hm
      rw [Set.uIoc_of_le a1] at hm
      rw [below x hm.1 (lt_of_le_of_ne hm.2 hx)]
    have i2 : ∀ᵐ x : ℝ, x ∈ Set.uIoc z ((i : ℝ) + 1) → |ind w v - 0| = |ind w v - ind (f x) v| := by
      refine Filter.Eventually.of_forall fun x hm => ?_
      rw [Set.uIoc_of_le a2] at hm
      rw [above x hm]
    have j1 : IntervalIntegrable (fun x => |ind w v - ind (f x) v|) volume i z :=
      (_root_.intervalIntegrable_const (c := |ind w v - 1|)).congr_ae ((ae_restrict_iff' measurableSet_uIoc).mpr i1)
    have j2 : IntervalIntegrable (fun x => |ind w v - ind (f x) v|) volume z (i + 1) :=
      (_root_.intervalIntegrable_const (c := |ind w v - 0|)).congr_ae ((ae_restrict_iff' measurableSet_uIoc).mpr i2)
    rw [← integral_add_adjacent_intervals j1 j2, ← integral_congr_ae i1, ← integral_congr_ae i2, intervalIntegral.integral_const,
      intervalIntegral.integral_const, smul_eq_mul, smul_eq_mul, show z - i = passed s i v by rw [hz]; ring,
      show (i : ℝ) + 1 - z = 1 - passed s i v by rw [hz]; ring]
    unfold ind
    split_ifs
    · rw [abs_of_nonneg (by linarith : 0 ≤ 1 - passed s i v)]; simp
    · rw [zero_sub (passed s i v), abs_neg (passed s i v), abs_of_nonneg p0]; simp
  rw [integral_of_le hi, integral_of_le hcb]
  rw [setIntegral_congr_fun measurableSet_Ioc e1, ← setIntegral_congr_fun measurableSet_Ioc e2]
  simp only [integral_of_le hi, integral_of_le hcb]
  refine integral_integral_swap ?_
  have hm : Measurable (Function.uncurry fun x v => |ind w v - ind (f x) v|) := by
    have m1 : Measurable fun p : ℝ × ℝ => ind w p.2 :=
      Measurable.ite (measurableSet_lt measurable_const measurable_snd) measurable_const measurable_const
    have m2 : Measurable fun p : ℝ × ℝ => ind (f p.1) p.2 :=
      Measurable.ite (measurableSet_lt (hf.comp measurable_fst) measurable_snd) measurable_const measurable_const
    exact continuous_abs.measurable.comp (m1.sub m2)
  refine Integrable.of_bound hm.aestronglyMeasurable 1 (Filter.Eventually.of_forall fun p => ?_)
  simp only [Function.uncurry, Real.norm_eq_abs, abs_abs]
  unfold ind
  split_ifs <;> norm_num

/-- Cauchy-Schwarz on an interval, for a function and the constant 1. -/
theorem integral_abs_le_sqrt {c b K : ℝ} {g : ℝ → ℝ} (hcb : c < b) (h1 : IntervalIntegrable (fun v => |g v|) volume c b)
    (h2 : IntervalIntegrable (fun v => g v ^ 2) volume c b) (hK : ∫ v in c..b, g v ^ 2 ≤ (b - c) * K) :
    ∫ v in c..b, |g v| ≤ (b - c) * √K := by
  set A := ∫ v in c..b, |g v| with hA
  have d : 0 < b - c := sub_pos.mpr hcb
  set m := A / (b - c) with hm
  have hAm : A = m * (b - c) := by rw [hm]; field_simp
  have e : ∀ v, (|g v| - m) ^ 2 = g v ^ 2 - 2 * m * |g v| + m ^ 2 := fun v => by rw [← sq_abs (g v)]; ring
  have h : 0 ≤ ∫ v in c..b, (|g v| - m) ^ 2 := integral_nonneg hcb.le fun v _ => sq_nonneg _
  simp only [e] at h
  rw [integral_add (h2.sub (h1.const_mul _)) _root_.intervalIntegrable_const, integral_sub h2 (h1.const_mul _),
    intervalIntegral.integral_const_mul, intervalIntegral.integral_const, smul_eq_mul, ← hA, hAm] at h
  have : (b - c) * m ^ 2 ≤ (b - c) * K := by linarith
  have := Real.le_sqrt_of_sq_le (le_of_mul_le_mul_left this d)
  rw [hAm, mul_comm]
  exact mul_le_mul_of_nonneg_left this d.le

/-- The area over all cells is at most the root of the energy. -/
theorem area_le {N : ℕ} {b s K : ℝ} {w : ℕ → ℝ} {f : ℝ → ℝ} (hf : Measurable f) (hw0 : 0 ≤ w 0) (hwb : w 0 < b)
    (hs : 0 ≤ s) (hw : ∀ i < N, w i ≤ w (i + 1)) (hb : ∀ i ≤ N, w i ≤ b)
    (hfm : ∀ x, 0 < x → f x ∈ Set.Icc (w 0) b) (hfl : ∀ x, 0 < x → ∀ v ∈ Set.Ioc (w 0) b, f x < v ↔ x < v * s)
    (hK : energy N b w s ≤ (b - w 0) * K) :
    ∑ i ∈ range N, ∫ x in (i : ℝ)..(i + 1), |w (i + 1) - f x| ≤ (b - w 0) * √K := by
  have up : ∀ i ≤ N, w 0 ≤ w i := by
    intro i
    induction i with
    | zero => exact fun _ => le_rfl
    | succ i ih => exact fun hi => (ih (by omega)).trans (hw i hi)
  have p : ∀ (i : ℕ) (x : ℝ), x ∈ Set.Ioc (i : ℝ) (i + 1) → 0 < x := fun i x hx => i.cast_nonneg.trans_lt hx.1
  have e : ∀ i ∈ range N, ∫ x in (i : ℝ)..(i + 1), |w (i + 1) - f x| =
      ∫ v in (w 0)..b, |ind (w (i + 1)) v - passed s i v| := fun i hi =>
    have hi := mem_range.mp hi
    cell_area hf (up _ hi) (hb _ hi) (fun x hx => hfm x (p i x hx)) fun x hx => hfl x (p i x hx)
  have cY := fanLevel_continuous N s
  have iX := cellsBelow_intervalIntegrable N w (w 0) b
  have iD := iX.sub (cY.intervalIntegrable (w 0) b)
  rw [sum_congr rfl e, ← integral_finset_sum fun i _ =>
    ((ind_mono _).intervalIntegrable.sub ((passed_continuous s i).intervalIntegrable _ _)).abs]
  rw [integral_congr (g := fun v => |cellsBelow N w v - fanLevel N s v|)]
  · refine integral_abs_le_sqrt hwb iD.abs ?_ hK
    have e : ∀ v, (cellsBelow N w v - fanLevel N s v) ^ 2 =
        ∑ i ∈ range N, ind (w (i + 1)) v * (2 * i + 1 - 2 * fanLevel N s v) + fanLevel N s v ^ 2 := by
      intro v
      rw [sub_sq, cellsBelow_sq v N hw, cellsBelow, mul_sum, sum_mul, ← sum_sub_distrib]
      congr 1
      exact sum_congr rfl fun i _ => by ring
    simp only [e]
    refine IntervalIntegrable.add ?_ ((cY.pow 2).intervalIntegrable _ _)
    simpa only [Finset.sum_fn] using IntervalIntegrable.sum (range N) fun i _ =>
      ind_mul_intervalIntegrable (w (i + 1)) (g := fun v => 2 * i + 1 - 2 * fanLevel N s v) (by fun_prop) (w 0) b
  · intro v hv
    rw [Set.uIcc_of_le hwb.le] at hv
    exact sum_abs_level N hw (mul_nonneg (hw0.trans hv.1) hs)

/-! ## The cells to the right of the jump -/

/-- What acceptance keeps true when `0 < b`: to the left of the jump the positive part stays `max a 0`; to the right the
values are sorted between `max a 0` and `b`. -/
structure RightCells (L j R : ℤ) (a b : ℝ) (v : ℤ → ℝ) : Prop where
  left : ∀ i, L ≤ i → i ≤ j → max (v i) 0 = max a 0
  low : ∀ i, j < i → i ≤ R → max a 0 ≤ v i
  high : ∀ i, j < i → i ≤ R → v i ≤ b
  sorted : ∀ i, j < i → i < R → v i ≤ v (i + 1)

theorem RightCells.pred_le {L j R : ℤ} {a b : ℝ} {v : ℤ → ℝ} (h : RightCells L j R a b v) (hL : L ≤ j) {i : ℤ}
    (h1 : j < i) (h2 : i ≤ R) : max a 0 ≤ max (v (i - 1)) 0 ∧ max (v (i - 1)) 0 ≤ v i := by
  rcases eq_or_lt_of_le (show j ≤ i - 1 by omega) with e | e
  · rw [h.left (i - 1) (by omega) (by omega)]
    exact ⟨le_rfl, h.low i h1 h2⟩
  · have a1 := h.low (i - 1) e (by omega)
    have a2 := h.sorted (i - 1) e (by omega)
    rw [sub_add_cancel] at a2
    rw [max_eq_left ((le_max_right a 0).trans a1)]
    exact ⟨a1, a2⟩

/-- An accepted cell moves towards its left neighbour and does not pass it. -/
theorem right_update {lam p q : ℝ} (hlam : 0 ≤ lam) (hp : 0 ≤ p) (hpq : p ≤ q) (hacc : lam * q ≤ 1) :
    p ≤ q - lam * (q ^ 2 / 2 - p ^ 2 / 2) ∧ q - lam * (q ^ 2 / 2 - p ^ 2 / 2) ≤ q := by
  have h1 : lam * p ≤ lam * q := mul_le_mul_of_nonneg_left hpq hlam
  have h2 : 0 ≤ (q - p) * (1 - lam * (q + p) / 2) := mul_nonneg (by linarith) (by linarith)
  have h3 : 0 ≤ lam * (q ^ 2 / 2 - p ^ 2 / 2) := mul_nonneg hlam (by nlinarith)
  exact ⟨by linarith, by linarith⟩

/-- On the right cells the step is upwind: only the left neighbour enters. -/
theorem RightCells.step_eq {L j R : ℤ} {a b lam : ℝ} {v : ℤ → ℝ} (h : RightCells L j R a b v) (hL : L ≤ j) {i : ℤ}
    (h1 : j < i) (h2 : i ≤ R) :
    step F lam (extend L R v) i = v i - lam * (v i ^ 2 / 2 - max (v (i - 1)) 0 ^ 2 / 2) := by
  have c0 : 0 ≤ max a 0 := le_max_right _ _
  have q0 := c0.trans (h.low i h1 h2)
  have r0 : 0 ≤ extend L R v (i + 1) := by
    unfold extend
    exact c0.trans (h.low _ (by omega) (by omega))
  rw [step, update, extend_of_mem (show L ≤ i by omega) h2, extend_of_mem (show L ≤ i - 1 by omega) (by omega),
    F_of_right_nonneg r0, F_of_right_nonneg q0, max_eq_left q0]

/-- One accepted step keeps all of it. -/
theorem RightCells.step {L j R : ℤ} {a b lam : ℝ} {v : ℤ → ℝ} (h : RightCells L j R a b v) (hL : L ≤ j) (hR : j < R)
    (hlam : 0 ≤ lam) (hacc : ∀ i, L ≤ i → i ≤ R → lam * |v i| ≤ 1) :
    RightCells L j R a b (step F lam (extend L R v)) := by
  have c0 : 0 ≤ max a 0 := le_max_right _ _
  have move : ∀ i, j < i → i ≤ R →
      max (v (i - 1)) 0 ≤ BurgersGodunov.step F lam (extend L R v) i ∧
        BurgersGodunov.step F lam (extend L R v) i ≤ v i := by
    intro i h1 h2
    rw [h.step_eq hL h1 h2]
    exact right_update hlam (le_max_right _ _) (h.pred_le hL h1 h2).2
      ((mul_le_mul_of_nonneg_left (le_abs_self _) hlam).trans (hacc i (by omega) h2))
  refine ⟨?_, ?_, ?_, ?_⟩
  · intro i h1 h2
    set l := extend L R v (i - 1) with hl
    set r := extend L R v (i + 1) with hr
    have el : max l 0 = max a 0 := by
      rw [hl, extend]
      exact h.left _ (by omega) (by omega)
    have eq := h.left i h1 h2
    have er : max a 0 ≤ max r 0 := by
      rw [hr, extend]
      by_cases hc : i + 1 ≤ j
      · exact (h.left _ (by omega) (by omega)).ge
      · exact (h.low _ (by omega) (by omega)).trans (le_max_left _ _)
    rw [BurgersGodunov.step, update, extend_of_mem h1 (by omega), ← hl, ← hr]
    rcases lt_or_ge 0 a with ha | ha
    · rw [max_eq_left ha.le] at *
      have q : v i = a := by
        rcases le_total (v i) 0 with c | c
        · rw [max_eq_right c] at eq; linarith
        · rwa [max_eq_left c] at eq
      have r0 : 0 ≤ r := by
        by_contra c
        rw [max_eq_right (not_le.mp c).le] at er
        linarith
      rw [q, F_of_right_nonneg r0, F_of_right_nonneg ha.le, el, max_eq_left ha.le, sub_self, mul_zero, sub_zero,
        max_eq_left ha.le]
    · rw [max_eq_right ha] at *
      have q : v i ≤ 0 := (le_max_left _ _).trans eq.le
      have l0 : l ≤ 0 := (le_max_left _ _).trans el.le
      rw [F_of_left_nonpos q, F_of_left_nonpos l0, min_eq_left q]
      have c := hacc i h1 (by omega)
      rw [abs_of_nonpos q] at c
      have k1 : 0 ≤ lam * (min r 0 ^ 2 / 2) := mul_nonneg hlam (by positivity)
      have k2 : 0 ≤ -v i * (1 + lam * v i / 2) := mul_nonneg (by linarith) (by linarith)
      exact max_eq_right (by nlinarith)
  · exact fun i h1 h2 => (h.pred_le hL h1 h2).1.trans (move i h1 h2).1
  · exact fun i h1 h2 => (move i h1 h2).2.trans (h.high i h1 h2)
  · intro i h1 h2
    have k := (move (i + 1) (by omega) (by omega)).1
    rw [add_sub_cancel_right] at k
    exact (move i h1 h2.le).2.trans ((le_max_left _ _).trans k)

/-- The run up to step `n` is accepted: each used step has `0 ≤ lam k` and `lam k * |cell| ≤ 1` on the window. -/
def Accepted (L R : ℤ) (lam : ℕ → ℝ) (u : ℤ → ℝ) (n : ℕ) : Prop :=
  ∀ k < n, 0 ≤ lam k ∧ ∀ i, L ≤ i → i ≤ R → lam k * |windowRun L R lam u k i| ≤ 1

theorem Accepted.pred {L R : ℤ} {lam : ℕ → ℝ} {u : ℤ → ℝ} {n : ℕ} (h : Accepted L R lam u (n + 1)) :
    Accepted L R lam u n := fun k hk => h k (hk.trans n.lt_succ_self)

theorem Accepted.sum_nonneg {L R : ℤ} {lam : ℕ → ℝ} {u : ℤ → ℝ} {n : ℕ} (h : Accepted L R lam u n) :
    0 ≤ ∑ k ∈ range n, lam k := Finset.sum_nonneg fun k hk => (h k (mem_range.mp hk)).1

theorem rightCells_run {L j R : ℤ} {a b : ℝ} {lam : ℕ → ℝ} (hL : L ≤ j) (hR : j < R) (hab : a < b) (hb : 0 < b)
    (n : ℕ) (hacc : Accepted L R lam (jump a b j) n) : RightCells L j R a b (windowRun L R lam (jump a b j) n) := by
  induction n with
  | zero =>
    have e : ∀ i, j < i → jump a b j i = b := fun i h => if_neg (not_le.mpr h)
    refine ⟨fun i _ h => ?_, fun i h _ => ?_, fun i h _ => ?_, fun i h _ => ?_⟩
    · show max (jump a b j i) 0 = _
      rw [jump, if_pos h]
    · exact (max_le hab.le hb.le).trans (e i h).ge
    · exact (e i h).le
    · exact ((e i h).trans (e (i + 1) (by omega)).symm).le
  | succ n ih =>
    have h := hacc n n.lt_succ_self
    exact (ih hacc.pred).step hL hR h.1 h.2

/-- The cells from the jump to the right end, counted from 0, positive parts. Cell 0 is the last one on the left. -/
noncomputable def rightPart (j : ℤ) (v : ℤ → ℝ) (i : ℕ) : ℝ := max (v (j + i)) 0

/-- **The energy claim on the right cells**: accepted steps raise the energy of the run by at most
`lam (b² - (max a 0)²) / 2` each. -/
theorem right_energy_step {L j R : ℤ} {a b : ℝ} {lam : ℕ → ℝ} (hL : L ≤ j) (hR : j < R) (hab : a < b) (hb : 0 < b)
    (n : ℕ) (hacc : Accepted L R lam (jump a b j) (n + 1)) :
    energy (R - j).toNat b (rightPart j (windowRun L R lam (jump a b j) (n + 1))) (∑ k ∈ range (n + 1), lam k) ≤
      energy (R - j).toNat b (rightPart j (windowRun L R lam (jump a b j) n)) (∑ k ∈ range n, lam k) +
        lam n * (b ^ 2 - max a 0 ^ 2) / 2 := by
  have h := rightCells_run hL hR hab hb n hacc.pred
  have h' := rightCells_run hL hR hab hb (n + 1) hacc
  obtain ⟨hlam, ha⟩ := hacc n n.lt_succ_self
  have hN : ((R - j).toNat : ℤ) = R - j := Int.toNat_of_nonneg (by omega)
  have c0 : 0 ≤ max a 0 := le_max_right _ _
  have cb : max a 0 ≤ b := max_le hab.le hb.le
  have facts : ∀ v, RightCells L j R a b v → rightPart j v 0 = max a 0 ∧
      (∀ i < (R - j).toNat, rightPart j v (i + 1) = v (j + i + 1)) ∧
      (∀ i < (R - j).toNat, rightPart j v i ≤ rightPart j v (i + 1)) ∧ ∀ i ≤ (R - j).toNat, rightPart j v i ≤ b := by
    intro v hv
    have z : rightPart j v 0 = max a 0 := by simpa [rightPart] using hv.left j hL le_rfl
    have s : ∀ i < (R - j).toNat, rightPart j v (i + 1) = v (j + i + 1) := by
      intro i hi
      rw [rightPart, show j + ((i + 1 : ℕ) : ℤ) = j + i + 1 by push_cast; ring]
      exact max_eq_left (c0.trans (hv.low _ (by omega) (by omega)))
    refine ⟨z, s, fun i hi => ?_, fun i hi => ?_⟩
    · rw [s i hi]
      have := (hv.pred_le hL (i := j + i + 1) (by omega) (by omega)).2
      rwa [add_sub_cancel_right] at this
    · cases i with
      | zero => rw [z]; exact cb
      | succ i => rw [s i hi]; exact hv.high _ (by omega) (by omega)
  obtain ⟨z, s, m, u⟩ := facts _ h
  obtain ⟨z', s', m', u'⟩ := facts _ h'
  have stp : ∀ i < (R - j).toNat, rightPart j (windowRun L R lam (jump a b j) (n + 1)) (i + 1) =
      rightPart j (windowRun L R lam (jump a b j) n) (i + 1) -
        lam n * (rightPart j (windowRun L R lam (jump a b j) n) (i + 1) ^ 2 / 2 -
          rightPart j (windowRun L R lam (jump a b j) n) i ^ 2 / 2) := by
    intro i hi
    rw [s' i hi, s i hi]
    have := h.step_eq (lam := lam n) hL (i := j + i + 1) (by omega) (by omega)
    rw [add_sub_cancel_right] at this
    exact this
  have acc : ∀ i ≤ (R - j).toNat, lam n * rightPart j (windowRun L R lam (jump a b j) n) i ≤ 1 := by
    intro i hi
    refine (mul_le_mul_of_nonneg_left ?_ hlam).trans (ha (j + i) (by omega) (by omega))
    exact max_le (le_abs_self _) (abs_nonneg _)
  have w0 : ∀ i, 0 ≤ rightPart j (windowRun L R lam (jump a b j) n) i := fun i => le_max_right _ _
  have low : ∀ i < (R - j).toNat, rightPart j (windowRun L R lam (jump a b j) n) i ≤
      rightPart j (windowRun L R lam (jump a b j) (n + 1)) (i + 1) := by
    intro i hi
    rw [stp i hi]
    exact (right_update hlam (w0 i) (m i hi) (acc _ hi)).1
  have := energy_step_le hlam hacc.pred.sum_nonneg (w0 0) m u acc (z'.trans z.symm) stp m' u' low
  rw [sum_range_succ]
  rwa [z] at this

theorem right_energy {L j R : ℤ} {a b : ℝ} {lam : ℕ → ℝ} (hL : L ≤ j) (hR : j < R) (hab : a < b) (hb : 0 < b)
    (n : ℕ) (hacc : Accepted L R lam (jump a b j) n) :
    energy (R - j).toNat b (rightPart j (windowRun L R lam (jump a b j) n)) (∑ k ∈ range n, lam k) ≤
      (∑ k ∈ range n, lam k) * (b ^ 2 - max a 0 ^ 2) / 2 := by
  induction n with
  | zero =>
    have z : rightPart j (windowRun L R lam (jump a b j) 0) 0 = max a 0 := by
      show max (jump a b j (j + ((0 : ℕ) : ℤ))) 0 = _
      simp [jump]
    have e : ∀ i : ℕ, rightPart j (windowRun L R lam (jump a b j) 0) (i + 1) = b := by
      intro i
      show max (jump a b j (j + ((i + 1 : ℕ) : ℤ))) 0 = b
      rw [jump, if_neg (by push_cast; omega), max_eq_left hb.le]
    rw [energy, z, integral_congr (g := fun _ => (0 : ℝ))]
    · simp
    · intro v hv
      rw [Set.uIcc_of_le (max_le hab.le hb.le)] at hv
      have : cellsBelow (R - j).toNat (rightPart j (windowRun L R lam (jump a b j) 0)) v = 0 :=
        sum_eq_zero fun i _ => by rw [e, ind, if_neg (not_lt.mpr hv.2)]
      simp [this, fanLevel]
  | succ n ih =>
    have := right_energy_step hL hR hab hb n hacc
    have := ih hacc.pred
    rw [sum_range_succ] at *
    linarith

/-! ## The fan -/

/-- The exact fan from the jump `a < b` at `x = 0`; at `t = 0` the jump itself. -/
noncomputable def fan (a b t x : ℝ) : ℝ := if 0 < t then max a (min b (x / t)) else if x ≤ 0 then a else b

theorem fan_mono {a b : ℝ} (hab : a ≤ b) (t : ℝ) : Monotone (fan a b t) := by
  intro x y h
  unfold fan
  split_ifs with h1 h2 h3 h3
  · exact max_le_max_left _ (min_le_min_left _ (div_le_div_of_nonneg_right h h1.le))
  · exact le_rfl
  · exact hab
  · exact absurd (h.trans h3) h2
  · exact le_rfl

/-- The fan scales: `dx` cells and `dx` times are cells and sums of ratios. -/
theorem fan_scale {dx : ℝ} (hdx : 0 < dx) (a b s x : ℝ) : fan a b (dx * s) (dx * x) = fan a b s x := by
  have h1 : 0 < dx * s ↔ 0 < s := mul_pos_iff_of_pos_left hdx
  have h2 : dx * x ≤ 0 ↔ x ≤ 0 := by
    rw [← not_lt, ← not_lt, mul_pos_iff_of_pos_left hdx]
  simp only [fan, h1, h2, mul_div_mul_left _ _ hdx.ne']

/-- The mirror `x ↦ -x`, `u ↦ -u` takes fans to fans (off the jump). -/
theorem fan_mirror {a b : ℝ} (hab : a ≤ b) (s : ℝ) {x : ℝ} (hx : 0 < x) : fan a b s (-x) = -fan (-b) (-a) s x := by
  unfold fan
  split_ifs with h1 h2 h3 h3
  · rw [neg_div]
    rcases le_total (x / s) (-a) with h | h
    · rw [min_eq_right h]
      rcases le_total (-b) (x / s) with h' | h'
      · rw [max_eq_right h', min_eq_right (by linarith), max_eq_right (by linarith)]
      · rw [max_eq_left h', min_eq_left (by linarith), max_eq_right hab, neg_neg]
    · rw [min_eq_left h, max_eq_left ((min_le_right _ _).trans (by linarith) : min b (-(x / s)) ≤ a),
        max_eq_right (by linarith : -b ≤ -a), neg_neg]
  · linarith
  · rw [neg_neg]
  · linarith
  · linarith

/-! ## The area on the right cells -/

/-- When `b ≤ 0` nothing moves to the right of the jump. -/
theorem right_const {L j R : ℤ} {a b : ℝ} {lam : ℕ → ℝ} (hL : L ≤ j) (hR : j < R) (hab : a < b) (hb : b ≤ 0) (n : ℕ)
    (hacc : Accepted L R lam (jump a b j) n) :
    (∀ i, L ≤ i → i ≤ j → windowRun L R lam (jump a b j) n i ≤ 0) ∧
      ∀ i, j < i → i ≤ R → windowRun L R lam (jump a b j) n i = b := by
  induction n with
  | zero =>
    refine ⟨fun i _ h => ?_, fun i h _ => ?_⟩
    · show jump a b j i ≤ 0
      rw [jump, if_pos h]
      exact hab.le.trans hb
    · exact if_neg (not_le.mpr h)
  | succ n ih =>
    obtain ⟨h1, h2⟩ := ih hacc.pred
    obtain ⟨hlam, ha⟩ := hacc n n.lt_succ_self
    set v := windowRun L R lam (jump a b j) n
    have np : ∀ i, L ≤ i → i ≤ R → v i ≤ 0 := fun i l r => by
      by_cases c : i ≤ j
      · exact h1 i l c
      · exact (h2 i (by omega) r).trans_le hb
    refine ⟨fun i l r => ?_, fun i l r => ?_⟩
    · show step F (lam n) (extend L R v) i ≤ 0
      have q := h1 i l r
      have l0 : extend L R v (i - 1) ≤ 0 := np _ (by omega) (by omega)
      rw [step, update, extend_of_mem l (by omega), F_of_left_nonpos q, F_of_left_nonpos l0, min_eq_left q]
      have c := ha i l (by omega)
      rw [abs_of_nonpos q] at c
      have k1 : 0 ≤ lam n * (min (extend L R v (i + 1)) 0 ^ 2 / 2) := mul_nonneg hlam (by positivity)
      have k2 : 0 ≤ -v i * (1 + lam n * v i / 2) := mul_nonneg (by linarith) (by linarith)
      nlinarith
    · show step F (lam n) (extend L R v) i = b
      have l0 : extend L R v (i - 1) ≤ 0 := np _ (by omega) (by omega)
      have r0 : extend L R v (i + 1) = b := h2 _ (by omega) (by omega)
      rw [step, update, r0, extend_of_mem (by omega) r, h2 i l r, F_of_left_nonpos hb, F_of_left_nonpos l0]
      ring

/-- A sum over the right cells, counted from 0. -/
theorem sum_right (j R : ℤ) (g : ℤ → ℝ) :
    ∑ i ∈ Icc (j + 1) R, g i = ∑ m ∈ range (R - j).toNat, g (j + m + 1) := by
  refine sum_nbij' (fun i => (i - j - 1).toNat) (fun m => j + m + 1) ?_ ?_ ?_ ?_ ?_
  · intro i hi; simp only [mem_Icc, mem_range] at *; omega
  · intro m hm; simp only [mem_Icc, mem_range] at *; omega
  · intro i hi; rw [mem_Icc] at hi; dsimp only; omega
  · intro m hm; dsimp only; omega
  · intro i hi; rw [mem_Icc] at hi; congr 1; dsimp only; omega

/-- **Theorem 1 on the right cells**, in units of one cell. -/
theorem right_area {L j R : ℤ} {a b M : ℝ} {lam : ℕ → ℝ} (hL : L ≤ j) (hR : j < R) (hab : a < b) (haM : |a| ≤ M)
    (hbM : |b| ≤ M) (n : ℕ) (hacc : Accepted L R lam (jump a b j) n) :
    ∑ i ∈ Icc (j + 1) R, ∫ x in ((i : ℝ) - j - 1)..((i : ℝ) - j),
        |windowRun L R lam (jump a b j) n i - fan a b (∑ k ∈ range n, lam k) x| ≤
      (max b 0 - max a 0) * √(M * ∑ k ∈ range n, lam k) := by
  have hs := hacc.sum_nonneg
  set s := ∑ k ∈ range n, lam k
  rw [sum_right j R fun i => ∫ x in ((i : ℝ) - j - 1)..((i : ℝ) - j),
    |windowRun L R lam (jump a b j) n i - fan a b s x|]
  have e2 : ∀ m : ℕ, ((j + m + 1 : ℤ) : ℝ) - j = m + 1 := fun m => by push_cast; ring
  simp only [e2, add_sub_cancel_right]
  rcases lt_or_ge 0 b with hb | hb
  · have h := rightCells_run hL hR hab hb n hacc
    have en := right_energy hL hR hab hb n hacc
    have c0 : 0 ≤ max a 0 := le_max_right _ _
    have cb : max a 0 < b := max_lt hab hb
    set v := windowRun L R lam (jump a b j) n
    have z : rightPart j v 0 = max a 0 := by simpa [rightPart] using h.left j hL le_rfl
    have w : ∀ i < (R - j).toNat, rightPart j v (i + 1) = v (j + i + 1) := by
      intro i hi
      rw [rightPart, show j + ((i + 1 : ℕ) : ℤ) = j + i + 1 by push_cast; ring]
      exact max_eq_left (c0.trans (h.low _ (by omega) (by omega)))
    have m : ∀ i < (R - j).toNat, rightPart j v i ≤ rightPart j v (i + 1) := by
      intro i hi
      rw [w i hi]
      have := (h.pred_le hL (i := j + i + 1) (by omega) (by omega)).2
      rwa [add_sub_cancel_right] at this
    have u : ∀ i ≤ (R - j).toNat, rightPart j v i ≤ b := by
      intro i hi
      cases i with
      | zero => rw [z]; exact cb.le
      | succ i => rw [w i hi]; exact h.high _ (by omega) (by omega)
    have K : energy (R - j).toNat b (rightPart j v) s ≤ (b - rightPart j v 0) * (M * s) := by
      refine en.trans ?_
      rw [z]
      have k1 : max a 0 ≤ M := max_le ((le_abs_self a).trans haM) ((abs_nonneg a).trans haM)
      have k2 : b ≤ M := (le_abs_self b).trans hbM
      have k3 : 0 ≤ (b - max a 0) * s * (M - (b + max a 0) / 2) :=
        mul_nonneg (mul_nonneg (by linarith) hs) (by linarith)
      nlinarith
    have A := area_le (f := fan a b s) (fan_mono hab.le s).measurable (z ▸ c0) (z ▸ cb) hs m u ?_ ?_ K
    · rw [z] at A
      rw [max_eq_left hb.le]
      refine (sum_congr rfl fun i hi => ?_).trans_le A
      rw [w i (mem_range.mp hi)]
    · intro x hx
      rw [z]
      unfold fan
      split_ifs with h1 h2
      · exact ⟨max_le (le_max_left _ _) ((le_min hb.le (div_nonneg hx.le h1.le)).trans (le_max_right _ _)),
          max_le hab.le (min_le_left _ _)⟩
      · linarith
      · exact ⟨cb.le, le_rfl⟩
    · intro x hx y hy
      rw [z] at hy
      have ya : a < y := (le_max_left _ _).trans_lt hy.1
      unfold fan
      split_ifs with h1 h2
      · rw [← div_lt_iff₀ h1]
        constructor
        · intro q
          rcases min_lt_iff.mp ((le_max_right _ _).trans_lt q) with q | q
          · linarith [hy.2]
          · exact q
        · exact fun q => max_lt ya ((min_le_right _ _).trans_lt q)
      · linarith
      · rw [le_antisymm (not_lt.mp h1) hs, mul_zero]
        exact ⟨fun q => by linarith [hy.2], fun q => by linarith⟩
  · have h := (right_const hL hR hab hb n hacc).2
    rw [max_eq_right hb, max_eq_right (hab.le.trans hb), sub_self, zero_mul]
    refine (sum_eq_zero fun i hi => ?_).le
    have hi := mem_range.mp hi
    rw [h _ (by omega) (by omega)]
    refine (integral_congr_ae (g := fun _ => (0 : ℝ)) (Filter.Eventually.of_forall fun x hx => ?_)).trans (by simp)
    rw [Set.uIoc_of_le (by linarith)] at hx
    have x0 : 0 < x := i.cast_nonneg.trans_lt hx.1
    have : fan a b s x = b := by
      unfold fan
      split_ifs with h1 h2
      · rw [min_eq_left (hb.trans (div_pos x0 h1).le), max_eq_right hab.le]
      · linarith
      · rfl
    rw [this, sub_self, abs_zero]

/-! ## The mirror: the left cells -/

/-- The mirror image of a window run is the window run of the mirrored jump. -/
theorem windowRun_jump_mirror {L j R : ℤ} (hLR : L ≤ R) (a b : ℝ) (lam : ℕ → ℝ) (n : ℕ) (i : ℤ) :
    windowRun (2 * j + 1 - R) (2 * j + 1 - L) lam (jump (-b) (-a) j) n i =
      -windowRun L R lam (jump a b j) n (2 * j + 1 - i) := by
  induction n generalizing i with
  | zero =>
    show jump (-b) (-a) j i = -jump a b j (2 * j + 1 - i)
    rw [jump_mirror]
  | succ n ih =>
    show step F (lam n) (extend _ _ (windowRun (2 * j + 1 - R) (2 * j + 1 - L) lam (jump (-b) (-a) j) n)) i =
      -step F (lam n) (extend L R (windowRun L R lam (jump a b j) n)) (2 * j + 1 - i)
    have e : ∀ m, extend (2 * j + 1 - R) (2 * j + 1 - L)
        (windowRun (2 * j + 1 - R) (2 * j + 1 - L) lam (jump (-b) (-a) j) n) m =
          -extend L R (windowRun L R lam (jump a b j) n) (2 * j + 1 - m) := by
      intro m
      rw [extend, extend, ih]
      congr 2
      omega
    rw [step, step, update, update, e, e, e, F_neg, F_neg, show 2 * j + 1 - (i - 1) = 2 * j + 1 - i + 1 by ring,
      show 2 * j + 1 - (i + 1) = 2 * j + 1 - i - 1 by ring]
    ring

theorem Accepted.mirror {L j R : ℤ} {a b : ℝ} {lam : ℕ → ℝ} {n : ℕ} (hLR : L ≤ R)
    (h : Accepted L R lam (jump a b j) n) :
    Accepted (2 * j + 1 - R) (2 * j + 1 - L) lam (jump (-b) (-a) j) n := by
  intro k hk
  refine ⟨(h k hk).1, fun i h1 h2 => ?_⟩
  rw [windowRun_jump_mirror hLR, abs_neg]
  exact (h k hk).2 _ (by omega) (by omega)

/-- A sum over the left cells, as one over the right cells of the mirror image. -/
theorem sum_left (L j : ℤ) (g : ℤ → ℝ) :
    ∑ i ∈ Icc L j, g i = ∑ i ∈ Icc (j + 1) (2 * j + 1 - L), g (2 * j + 1 - i) := by
  refine sum_nbij' (fun i => 2 * j + 1 - i) (fun i => 2 * j + 1 - i) ?_ ?_ ?_ ?_ ?_
  · intro i hi; simp only [mem_Icc] at *; omega
  · intro i hi; simp only [mem_Icc] at *; omega
  · intro i _; dsimp only; omega
  · intro i _; dsimp only; omega
  · intro i _; congr 1; dsimp only; omega

theorem sum_window {L j R : ℤ} (hL : L ≤ j) (hR : j < R) (g : ℤ → ℝ) :
    ∑ i ∈ Icc L R, g i = ∑ i ∈ Icc L j, g i + ∑ i ∈ Icc (j + 1) R, g i := by
  rw [← sum_union]
  · congr 1
    ext i
    simp only [mem_union, mem_Icc]
    omega
  · rw [disjoint_left]
    intro i h1 h2
    rw [mem_Icc] at *
    omega

theorem positive_parts (a b : ℝ) : (max (-a) 0 - max (-b) 0) + (max b 0 - max a 0) = b - a := by
  have h : ∀ x : ℝ, max x 0 - max (-x) 0 = x := fun x => by
    rcases le_total x 0 with h | h
    · rw [max_eq_right h, max_eq_left (by linarith)]; ring
    · rw [max_eq_left h, max_eq_right (by linarith)]; ring
  linarith [h a, h b]

/-! ## The rate -/

/-- The `L1` distance on the window between cell values `v` and the fan at time `t`. The jump is at `x = 0`, and the
cell `i` is the interval from `(i - j - 1) dx` to `(i - j) dx`. -/
noncomputable def l1Error (L j R : ℤ) (dx a b t : ℝ) (v : ℤ → ℝ) : ℝ :=
  ∑ i ∈ Icc L R, ∫ x in (((i : ℝ) - j - 1) * dx)..(((i : ℝ) - j) * dx), |v i - fan a b t x|

/-- The integrals in `l1Error` exist (Lean gives an integral that does not exist the value 0). -/
theorem l1Error_integrable {a b : ℝ} (hab : a ≤ b) (t c x y : ℝ) :
    IntervalIntegrable (fun x => |c - fan a b t x|) volume x y :=
  ((_root_.intervalIntegrable_const (c := c)).sub (fan_mono hab t).intervalIntegrable).abs

theorem l1Error_scale {dx : ℝ} (hdx : 0 < dx) (L j R : ℤ) (a b s : ℝ) (v : ℤ → ℝ) :
    l1Error L j R dx a b (dx * s) v = dx * l1Error L j R 1 a b s v := by
  unfold l1Error
  rw [mul_sum]
  refine sum_congr rfl fun i _ => ?_
  have h := intervalIntegral.mul_integral_comp_mul_left (a := (i : ℝ) - j - 1) (b := (i : ℝ) - j)
    (f := fun x => |v i - fan a b (dx * s) x|) dx
  simp only [fan_scale hdx] at h
  rw [mul_one, mul_one, h, mul_comm dx ((i : ℝ) - j - 1), mul_comm dx ((i : ℝ) - j)]

/-- Theorem 1 in units of one cell. -/
theorem unit_rate {L j R : ℤ} {a b : ℝ} {lam : ℕ → ℝ} (hL : L ≤ j) (hR : j < R) (hab : a < b) (n : ℕ)
    (hacc : Accepted L R lam (jump a b j) n) :
    l1Error L j R 1 a b (∑ k ∈ range n, lam k) (windowRun L R lam (jump a b j) n) ≤
      (b - a) * √(max |a| |b| * ∑ k ∈ range n, lam k) := by
  have r := right_area hL hR hab (le_max_left _ _) (le_max_right _ _) n hacc
  have l := right_area (L := 2 * j + 1 - R) (R := 2 * j + 1 - L) (j := j) (a := -b) (b := -a) (M := max |a| |b|)
    (by omega) (by omega) (by linarith) (by rw [abs_neg]; exact le_max_right _ _)
    (by rw [abs_neg]; exact le_max_left _ _) n (hacc.mirror (by omega))
  unfold l1Error
  simp only [mul_one]
  rw [sum_window hL hR, sum_left, ← positive_parts a b, add_mul]
  refine add_le_add ((sum_congr rfl fun i hi => ?_).trans_le l) r
  rw [mem_Icc] at hi
  have h1 : (((2 * j + 1 - i : ℤ) : ℝ)) - j - 1 = -((i : ℝ) - j) := by push_cast; ring
  have h2 : (((2 * j + 1 - i : ℤ) : ℝ)) - j = -((i : ℝ) - j - 1) := by push_cast; ring
  rw [h1, h2, ← intervalIntegral.integral_comp_neg]
  refine integral_congr_ae (Filter.Eventually.of_forall fun x hx => ?_)
  rw [Set.uIoc_of_le (by linarith)] at hx
  have hj : (j : ℝ) + 1 ≤ i := by exact_mod_cast hi.1
  rw [windowRun_jump_mirror (by omega), fan_mirror hab.le _ (by linarith [hx.1] : 0 < x), ← abs_neg]
  congr 1
  ring

/-- **Theorem 1.** The window run from a jump `a < b` stays within `(b - a) √(M t_n dx)` of the exact fan, in the `L1`
norm of the window, on every grid and at every step, if each used step was accepted. -/
theorem fan_rate {L j R : ℤ} {a b dx : ℝ} {lam : ℕ → ℝ} (hL : L ≤ j) (hR : j < R) (hab : a < b) (hdx : 0 < dx) (n : ℕ)
    (hacc : ∀ k < n, 0 ≤ lam k ∧ ∀ i, L ≤ i → i ≤ R → lam k * |windowRun L R lam (jump a b j) k i| ≤ 1) :
    l1Error L j R dx a b (dx * ∑ k ∈ range n, lam k) (windowRun L R lam (jump a b j) n) ≤
      (b - a) * √(max |a| |b| * (dx * ∑ k ∈ range n, lam k) * dx) := by
  rw [l1Error_scale hdx, show max |a| |b| * (dx * ∑ k ∈ range n, lam k) * dx =
    dx ^ 2 * (max |a| |b| * ∑ k ∈ range n, lam k) by ring, Real.sqrt_mul (sq_nonneg _), Real.sqrt_sq hdx.le]
  have := mul_le_mul_of_nonneg_left (unit_rate hL hR hab n hacc) hdx.le
  linarith

/-- **Theorem 3.** For a fixed jump and a fixed time `T`, one mesh width `D0` serves every grid, every window, every
sequence of accepted steps and every step up to `T`. -/
theorem fan_limit {a b : ℝ} (hab : a < b) (T : ℝ) {ε : ℝ} (hε : 0 < ε) :
    ∃ D0 > 0, ∀ dx, 0 < dx → dx ≤ D0 → ∀ L j R : ℤ, L ≤ j → j < R → ∀ (lam : ℕ → ℝ) (n : ℕ),
      (∀ k < n, 0 ≤ lam k ∧ ∀ i, L ≤ i → i ≤ R → lam k * |windowRun L R lam (jump a b j) k i| ≤ 1) →
      dx * ∑ k ∈ range n, lam k ≤ T →
      l1Error L j R dx a b (dx * ∑ k ∈ range n, lam k) (windowRun L R lam (jump a b j) n) < ε := by
  set M := max |a| |b|
  have hM : 0 ≤ M := (abs_nonneg a).trans (le_max_left _ _)
  set C := (b - a) ^ 2 * (M * max T 0) with hC
  have C0 : 0 ≤ C := mul_nonneg (sq_nonneg _) (mul_nonneg hM (le_max_right _ _))
  refine ⟨ε ^ 2 / (C + 1), by positivity, fun dx hdx hD L j R hL hR lam n hacc hT => ?_⟩
  refine (fan_rate hL hR hab hdx n hacc).trans_lt ?_
  have hs : 0 ≤ ∑ k ∈ range n, lam k := Accepted.sum_nonneg hacc
  set t := dx * ∑ k ∈ range n, lam k with ht
  have t0 : 0 ≤ t := mul_nonneg hdx.le hs
  refine lt_of_pow_lt_pow_left₀ 2 hε.le ?_
  rw [mul_pow, Real.sq_sqrt (mul_nonneg (mul_nonneg hM t0) hdx.le)]
  have k1 : (b - a) ^ 2 * (M * t * dx) ≤ C * dx := by
    have := mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_right
      (mul_le_mul_of_nonneg_left (hT.trans (le_max_left T 0)) hM) hdx.le) (sq_nonneg (b - a))
    exact this.trans_eq (by rw [hC]; ring)
  have k2 := (le_div_iff₀ (by linarith : 0 < C + 1)).mp hD
  linarith

/-! ## Between two steps -/

/-- One accepted step moves the right cells by at most `max b 0 - max a 0` in all. -/
theorem right_step_dist {L j R : ℤ} {a b : ℝ} {lam : ℕ → ℝ} (hL : L ≤ j) (hR : j < R) (hab : a < b) (n : ℕ)
    (hacc : Accepted L R lam (jump a b j) (n + 1)) :
    ∑ i ∈ Icc (j + 1) R, |windowRun L R lam (jump a b j) (n + 1) i - windowRun L R lam (jump a b j) n i| ≤
      max b 0 - max a 0 := by
  rcases lt_or_ge 0 b with hb | hb
  · have h := rightCells_run hL hR hab hb n hacc.pred
    obtain ⟨hlam, ha⟩ := hacc n n.lt_succ_self
    rw [sum_right]
    set v := windowRun L R lam (jump a b j) n
    have c0 : 0 ≤ max a 0 := le_max_right _ _
    have z : rightPart j v 0 = max a 0 := by simpa [rightPart] using h.left j hL le_rfl
    have w : ∀ i < (R - j).toNat, rightPart j v (i + 1) = v (j + i + 1) := by
      intro i hi
      rw [rightPart, show j + ((i + 1 : ℕ) : ℤ) = j + i + 1 by push_cast; ring]
      exact max_eq_left (c0.trans (h.low _ (by omega) (by omega)))
    have one : ∀ i ∈ range (R - j).toNat, |windowRun L R lam (jump a b j) (n + 1) (j + i + 1) - v (j + i + 1)| ≤
        rightPart j v (i + 1) - rightPart j v i := by
      intro i hi
      have hi := mem_range.mp hi
      have e := h.step_eq (lam := lam n) hL (i := j + i + 1) (by omega) (by omega)
      have p := (h.pred_le hL (i := j + i + 1) (by omega) (by omega)).2
      have u := right_update hlam (le_max_right _ _) p
        ((mul_le_mul_of_nonneg_left (le_abs_self _) hlam).trans (ha _ (by omega) (by omega)))
      rw [← e, add_sub_cancel_right] at u
      change _ ≤ windowRun L R lam (jump a b j) (n + 1) (j + i + 1) ∧
        windowRun L R lam (jump a b j) (n + 1) (j + i + 1) ≤ _ at u
      rw [w i hi, abs_of_nonpos (by linarith [u.2]), rightPart]
      linarith [u.1]
    refine (sum_le_sum one).trans ?_
    rw [sum_range_sub, z, max_eq_left hb.le]
    obtain ⟨m, hm⟩ : ∃ m, (R - j).toNat = m + 1 := ⟨(R - j).toNat - 1, by omega⟩
    have : rightPart j v (R - j).toNat ≤ b := by
      rw [hm, w m (by omega)]
      exact h.high _ (by omega) (by omega)
    linarith
  · rw [max_eq_right hb, max_eq_right (hab.le.trans hb), sub_self]
    refine (sum_eq_zero fun i hi => ?_).le
    rw [mem_Icc] at hi
    rw [(right_const hL hR hab hb _ hacc).2 i (by omega) hi.2, (right_const hL hR hab hb _ hacc.pred).2 i (by omega) hi.2,
      sub_self, abs_zero]

/-- One accepted step moves the window by at most `b - a` in all. -/
theorem step_dist {L j R : ℤ} {a b : ℝ} {lam : ℕ → ℝ} (hL : L ≤ j) (hR : j < R) (hab : a < b) (n : ℕ)
    (hacc : Accepted L R lam (jump a b j) (n + 1)) :
    ∑ i ∈ Icc L R, |windowRun L R lam (jump a b j) (n + 1) i - windowRun L R lam (jump a b j) n i| ≤ b - a := by
  have r := right_step_dist hL hR hab n hacc
  have l := right_step_dist (L := 2 * j + 1 - R) (R := 2 * j + 1 - L) (j := j) (a := -b) (b := -a) (by omega)
    (by omega) (by linarith) n (hacc.mirror (by omega))
  rw [sum_window hL hR, sum_left, ← positive_parts a b]
  refine add_le_add ((sum_congr rfl fun i _ => ?_).trans_le l) r
  rw [windowRun_jump_mirror (by omega), windowRun_jump_mirror (by omega), ← abs_neg]
  congr 1
  ring

/-- Step `n` of the run uses only the ratios before it. -/
theorem windowRun_congr {L R : ℤ} {lam mu : ℕ → ℝ} (u : ℤ → ℝ) (n : ℕ) (h : ∀ k < n, lam k = mu k) :
    windowRun L R lam u n = windowRun L R mu u n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [windowRun, windowRun, ih fun k hk => h k (hk.trans n.lt_succ_self), h n n.lt_succ_self]

theorem l1Error_triangle {a b dx : ℝ} (hab : a ≤ b) (hdx : 0 < dx) (L j R : ℤ) (t : ℝ) (v v' : ℤ → ℝ) :
    l1Error L j R dx a b t v ≤ l1Error L j R dx a b t v' + dx * ∑ i ∈ Icc L R, |v' i - v i| := by
  unfold l1Error
  rw [mul_sum, ← sum_add_distrib]
  refine sum_le_sum fun i _ => ?_
  have le : ((i : ℝ) - j - 1) * dx ≤ ((i : ℝ) - j) * dx := mul_le_mul_of_nonneg_right (by linarith) hdx.le
  have I := fun c => l1Error_integrable hab t c (((i : ℝ) - j - 1) * dx) (((i : ℝ) - j) * dx)
  have K : IntervalIntegrable (fun _ : ℝ => |v' i - v i|) volume (((i : ℝ) - j - 1) * dx) (((i : ℝ) - j) * dx) :=
    _root_.intervalIntegrable_const
  have h := integral_mono_on le (I (v i)) ((I (v' i)).add K) fun x _ => by
    have := abs_sub_le (v i) (v' i) (fan a b t x)
    rw [abs_sub_comm (v i) (v' i)] at this
    linarith
  rw [integral_add (I (v' i)) K, intervalIntegral.integral_const, smul_eq_mul] at h
  linarith

/-- **Theorem 2.** The values of step `n`, kept until the next step, stay within `(b - a) (√(M t dx) + dx)` of the fan
at every time `t` from step `n` to step `n + 1`. -/
theorem fan_rate_between {L j R : ℤ} {a b dx t : ℝ} {lam : ℕ → ℝ} (hL : L ≤ j) (hR : j < R) (hab : a < b)
    (hdx : 0 < dx) (n : ℕ)
    (hacc : ∀ k < n + 1, 0 ≤ lam k ∧ ∀ i, L ≤ i → i ≤ R → lam k * |windowRun L R lam (jump a b j) k i| ≤ 1)
    (h1 : dx * ∑ k ∈ range n, lam k ≤ t) (h2 : t ≤ dx * ∑ k ∈ range (n + 1), lam k) :
    l1Error L j R dx a b t (windowRun L R lam (jump a b j) n) ≤ (b - a) * (√(max |a| |b| * t * dx) + dx) := by
  -- the shorter step that ends at `t` is accepted too
  set m := t / dx - ∑ k ∈ range n, lam k with hm
  have et : dx * (∑ k ∈ range n, lam k + m) = t := by rw [hm]; field_simp; ring
  have m0 : 0 ≤ m := by
    have : dx * 0 ≤ dx * m := by linarith
    exact le_of_mul_le_mul_left this hdx
  have m1 : m ≤ lam n := by
    rw [sum_range_succ] at h2
    have : dx * m ≤ dx * lam n := by linarith
    exact le_of_mul_le_mul_left this hdx
  set mu := Function.update lam n m with hmu
  have mun : mu n = m := Function.update_self _ _ _
  have muk : ∀ k < n, mu k = lam k := fun k hk => Function.update_of_ne hk.ne _ _
  have run : ∀ k ≤ n, windowRun L R mu (jump a b j) k = windowRun L R lam (jump a b j) k := fun k hk =>
    windowRun_congr _ k fun i hi => muk i (hi.trans_le hk)
  have acc : Accepted L R mu (jump a b j) (n + 1) := by
    intro k hk
    rw [run k (by omega)]
    rcases eq_or_lt_of_le (Nat.lt_succ_iff.mp hk) with e | e
    · subst e
      rw [mun]
      exact ⟨m0, fun i l r => (mul_le_mul_of_nonneg_right m1 (abs_nonneg _)).trans ((hacc k hk).2 i l r)⟩
    · rw [muk k e]
      exact hacc k hk
  have es : dx * ∑ k ∈ range (n + 1), mu k = t := by
    rw [sum_range_succ, mun, sum_congr rfl fun k hk => muk k (mem_range.mp hk), et]
  have r := fan_rate hL hR hab hdx (n + 1) acc
  rw [es] at r
  have d := mul_le_mul_of_nonneg_left (step_dist hL hR hab n acc) hdx.le
  rw [run n le_rfl] at d
  have tri := l1Error_triangle hab.le hdx L j R t (windowRun L R lam (jump a b j) n)
    (windowRun L R mu (jump a b j) (n + 1))
  linarith

/-! ## An example -/

/-- The hypotheses can be met with three steps that move the cells, also where `lam k * max |a| |b| ≤ 1` fails: the
jump from `-1` to `2` on two cells, with the ratios `1/2, 1, 2`. -/
theorem fan_rate_example : ∃ lam : ℕ → ℝ,
    (∀ k < 3, 0 < lam k ∧ ∀ i : ℤ, 0 ≤ i → i ≤ 1 → lam k * |windowRun 0 1 lam (jump (-1) 2 0) k i| ≤ 1) ∧
      1 < lam 1 * max |(-1 : ℝ)| |2| ∧ 1 < lam 2 * max |(-1 : ℝ)| |2| ∧
      windowRun 0 1 lam (jump (-1) 2 0) 3 0 = -255 / 1024 ∧ windowRun 0 1 lam (jump (-1) 2 0) 3 1 = 1 / 4 := by
  refine ⟨fun k => if k = 0 then 1 / 2 else if k = 1 then 1 else 2, ?_, ?_, ?_, ?_, ?_⟩
  · intro k hk
    interval_cases k <;> refine ⟨by norm_num, fun i h0 h1 => ?_⟩ <;> interval_cases i <;>
      norm_num [windowRun, extend, step, update, jump, F_eq_max, max_def, min_def, abs_le]
  · norm_num
  · norm_num
  all_goals norm_num [windowRun, extend, step, update, jump, F_eq_max, max_def, min_def]

/-! ## Axioms -/

#print axioms energy_step_le
#print axioms cell_area
#print axioms right_energy_step
#print axioms right_area
#print axioms windowRun_jump_mirror
#print axioms l1Error_integrable
#print axioms fan_rate
#print axioms fan_rate_between
#print axioms fan_limit
#print axioms fan_rate_example

end BurgersGodunov
