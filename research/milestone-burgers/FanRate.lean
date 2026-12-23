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

end BurgersGodunov
