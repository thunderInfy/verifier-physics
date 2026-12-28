import JumpRun

/-!
# The one-jump bound at the time asked for

`pyclaw_jump_bound_near` in `JumpRun.lean` bounds the `L1` error of PyClaw's run at a time `t` that its steps reach. A
run asked for the time `T` often ends a rounding error before or after it. This file carries the bound from `t` to `T`,
on either side:

* `jumpSolution_time`: over any window the exact solution at two times `s, t ≥ 0` differs by at most
  `|a - b| M |s - t|` in `L1`, `M = max |a| |b|`. It includes time 0, where the fan is the starting step
* `pyclaw_jump_bound_near_at`: under the hypotheses of `pyclaw_jump_bound_near` at `t`, and for any `T ≥ 0`, the error
  against the exact solution at `T` is at most `|a - b| (√(M t dx) + (3/2) dx + e + M |T - t|)`
* `pyclaw_jump_bound_at`: the same with `e = 0`, from `pyclaw_jump_bound`
* `jump_time_example_before`, `jump_time_example_after`: the hypotheses can be met with `t < T` and with `T < t`

The values are those of the run at `t`; nothing is computed at `T`. For a run that really stops early, `T - t` is not of
rounding size and the term `M |T - t|` is large: the theorem is still true, but it says little.

Not covered: floating-point numbers (`t` is the exact sum of the steps, and the cells are real numbers), that the
transcription `pyRun` matches PyClaw's program, that the fan and the shock are the entropy solutions of Burgers' equation
and the only ones (standard, not proved here), `a > 0 > b`. See the header of `JumpRun.lean`.

Checked by check_jump_time.py, which records the run in JumpTime.check.json. Not part of the PhysVerify library.
-/

namespace BurgersGodunov

open MeasureTheory intervalIntegral Finset

/-! ## The exact solution at two times

Shock: the jump moves by `(a + b) / 2 * (s - t)`. Fan, `s ≤ t`, `D = M (t - s)`: right of 0 the fan at `s` lies between
the fan at `t` and that fan moved left by `D`; left of 0, between the fan at `t` and that fan moved right by `D`. Each
half costs `D` times the part of `b - a` on its side of 0. -/

theorem fan_time_left {a b M s t x : ℝ} (hab : a ≤ b) (hM : -M ≤ a) (hs : 0 ≤ s) (hst : s ≤ t) (ht : 0 < t)
    (hx : x ≤ 0) : fan a b t (x - M * (t - s)) ≤ fan a b s x ∧ fan a b s x ≤ fan a b t x := by
  have low : ∀ y, y ≤ -M * t → fan a b t y ≤ fan a b s x := fun y hy => by
    refine le_trans (le_of_eq ?_) (fan_mem hab s x).1
    rw [fan, if_pos ht]
    exact max_eq_left ((min_le_right _ _).trans (((div_le_iff₀ ht).mpr hy).trans hM))
  rcases hs.eq_or_lt with h | h
  · subst h
    refine ⟨low _ (by linarith), ?_⟩
    rw [fan, if_neg (lt_irrefl _), if_pos hx]
    exact (fan_mem hab t x).1
  · constructor
    · rcases le_total x (-M * s) with c | c
      · exact low _ (by linarith)
      · rw [fan, fan, if_pos ht, if_pos h]
        refine max_le_max_left _ (min_le_min_left _ ?_)
        rw [div_le_div_iff₀ ht h]
        nlinarith [mul_nonneg (sub_nonneg.mpr hst) (sub_nonneg.mpr c)]
    · rw [fan, fan, if_pos ht, if_pos h]
      refine max_le_max_left _ (min_le_min_left _ ?_)
      rw [div_le_div_iff₀ h ht]
      nlinarith [mul_nonneg (sub_nonneg.mpr hst) (neg_nonneg.mpr hx)]

theorem fan_time_right {a b M s t x : ℝ} (hab : a ≤ b) (hM : b ≤ M) (hs : 0 ≤ s) (hst : s ≤ t) (ht : 0 < t)
    (hx : 0 < x) : fan a b t x ≤ fan a b s x ∧ fan a b s x ≤ fan a b t (x + M * (t - s)) := by
  have high : ∀ y, M * t ≤ y → fan a b s x ≤ fan a b t y := fun y hy => by
    refine (fan_mem hab s x).2.trans (le_of_eq ?_)
    rw [fan, if_pos ht, min_eq_left (hM.trans ((le_div_iff₀ ht).mpr hy)), max_eq_right hab]
  rcases hs.eq_or_lt with h | h
  · subst h
    refine ⟨?_, high _ (by linarith)⟩
    rw [fan.eq_def a b 0, if_neg (lt_irrefl _), if_neg hx.not_ge]
    exact (fan_mem hab t x).2
  · constructor
    · rw [fan, fan, if_pos ht, if_pos h]
      refine max_le_max_left _ (min_le_min_left _ ?_)
      rw [div_le_div_iff₀ ht h]
      nlinarith [mul_nonneg (sub_nonneg.mpr hst) hx.le]
    · rcases le_total (M * s) x with c | c
      · exact high _ (by linarith)
      · rw [fan, fan, if_pos ht, if_pos h]
        refine max_le_max_left _ (min_le_min_left _ ?_)
        rw [div_le_div_iff₀ h ht]
        nlinarith [mul_nonneg (sub_nonneg.mpr hst) (sub_nonneg.mpr c)]

theorem fan_time {a b s t A B : ℝ} (hab : a ≤ b) (hs : 0 ≤ s) (hst : s ≤ t) (hAB : A ≤ B) :
    ∫ x in A..B, |fan a b s x - fan a b t x| ≤ (b - a) * (max |a| |b| * (t - s)) := by
  rcases (hs.trans hst).eq_or_lt with h | ht
  · have : s = t := by linarith
    subst this
    simp
  set M := max |a| |b|
  have hMa : -M ≤ a := neg_le.mp ((neg_le_abs a).trans (le_max_left _ _))
  have hMb : b ≤ M := (le_abs_self b).trans (le_max_right _ _)
  have hD : 0 ≤ M * (t - s) := mul_nonneg ((abs_nonneg a).trans (le_max_left _ _)) (sub_nonneg.mpr hst)
  have mg := fan_mono hab t
  -- the fan at `t`, cut at its value at 0: `h` is its right half, `k` its left half
  set c := fan a b t 0
  set h : ℝ → ℝ := fun x => max (fan a b t x) c
  set k : ℝ → ℝ := fun x => min (fan a b t x) c
  have mh : Monotone h := fun x y l => max_le_max_right _ (mg l)
  have mk : Monotone k := fun x y l => min_le_min_right _ (mg l)
  have I : ∀ {g : ℝ → ℝ}, Monotone g → ∀ d, IntervalIntegrable (fun x => |g x - g (x - d)|) volume A B :=
    fun {g} m d => (m.intervalIntegrable.sub
      (show Monotone fun x => g (x - d) from fun x y l => m (by linarith)).intervalIntegrable).abs
  have b1 := shift_mono mh (m := c) (M := b) (fun x => le_max_right _ _)
    (fun x => max_le (fan_mem hab t x).2 (fan_mem hab t 0).2) A B (-(M * (t - s)))
  have b2 := shift_mono mk (m := a) (M := c) (fun x => le_min (fan_mem hab t x).1 (fan_mem hab t 0).1)
    (fun x => min_le_right _ _) A B (M * (t - s))
  rw [abs_neg, abs_of_nonneg hD] at b1
  rw [abs_of_nonneg hD] at b2
  have point : ∀ x, |fan a b s x - fan a b t x| ≤
      |h x - h (x - -(M * (t - s)))| + |k x - k (x - M * (t - s))| := fun x => by
    rcases le_or_gt x 0 with hx | hx
    · obtain ⟨l, r⟩ := fan_time_left hab hMa hs hst ht hx
      have e1 : k x = fan a b t x := min_eq_left (mg hx)
      have e2 : k (x - M * (t - s)) = fan a b t (x - M * (t - s)) := min_eq_left (mg (by linarith))
      refine le_trans ?_ (le_add_of_nonneg_left (abs_nonneg _))
      rw [e1, e2, abs_sub_comm, abs_of_nonneg (sub_nonneg.mpr r)]
      exact (sub_le_sub_left l _).trans (le_abs_self _)
    · obtain ⟨l, r⟩ := fan_time_right hab hMb hs hst ht hx
      have e1 : h x = fan a b t x := max_eq_left (mg hx.le)
      have e2 : h (x - -(M * (t - s))) = fan a b t (x + M * (t - s)) := by
        rw [sub_neg_eq_add]
        exact max_eq_left (mg (by linarith))
      refine le_trans ?_ (le_add_of_nonneg_right (abs_nonneg _))
      rw [e1, e2, abs_of_nonneg (sub_nonneg.mpr l), abs_sub_comm]
      exact (sub_le_sub_right r _).trans (le_abs_self _)
  have total := integral_mono_on hAB ((fan_mono hab s).intervalIntegrable.sub mg.intervalIntegrable).abs
    ((I mh _).add (I mk _)) fun x _ => point x
  rw [integral_add (I mh _) (I mk _)] at total
  linarith

/-- **The exact solution at two times.** Over any window the fan or shock from the jump `a | b` changes by at most
`|a - b| M |s - t|` in `L1` between the times `s, t ≥ 0`, `M = max |a| |b|`. -/
theorem jumpSolution_time (a b : ℝ) {s t A B : ℝ} (hs : 0 ≤ s) (ht : 0 ≤ t) (hAB : A ≤ B) :
    ∫ x in A..B, |jumpSolution a b s x - jumpSolution a b t x| ≤ |a - b| * (max |a| |b| * |s - t|) := by
  by_cases h : a < b
  · simp only [jumpSolution, if_pos h]
    rw [abs_sub_comm a b, abs_of_pos (sub_pos.mpr h)]
    rcases le_total s t with c | c
    · rw [abs_sub_comm s t, abs_of_nonneg (sub_nonneg.mpr c)]
      exact fan_time h.le hs c hAB
    · rw [abs_of_nonneg (sub_nonneg.mpr c)]
      simp only [abs_sub_comm (fan a b s _)]
      exact fan_time h.le ht c hAB
  · have e : ∀ x, jumpSolution a b t x = jumpSolution a b s (x - (a + b) / 2 * (t - s)) := fun x => by
      simp only [jumpSolution, if_neg h, shock]
      refine if_congr ?_ rfl rfl
      constructor <;> intro _ <;> linarith
    simp only [e]
    refine (jumpSolution_shift a b s A B _).trans (mul_le_mul_of_nonneg_left ?_ (abs_nonneg _))
    rw [abs_mul, abs_sub_comm t s]
    refine mul_le_mul_of_nonneg_right ?_ (abs_nonneg _)
    rw [abs_div, abs_two]
    linarith [abs_add_le a b, le_max_left |a| |b|, le_max_right |a| |b|]

/-! ## The bound at `T` -/

theorem jumpSolution_intervalIntegrable (a b t x y : ℝ) : IntervalIntegrable (jumpSolution a b t) volume x y := by
  unfold jumpSolution
  split_ifs with h
  · exact (fan_mono h.le t).intervalIntegrable
  · exact (shock_anti (not_lt.mp h) t).intervalIntegrable

/-- The window error of any cell values, moved from the time `t` to `T`. -/
theorem window_time {L R : ℤ} (hLR : L ≤ R) (X : ℝ) {dx : ℝ} (hdx : 0 < dx) (a b x0 : ℝ) {t T : ℝ} (ht : 0 ≤ t)
    (hT : 0 ≤ T) (v : ℤ → ℝ) :
    ∑ i ∈ Icc L R, ∫ x in (X + i * dx)..(X + (i + 1) * dx), |v i - jumpSolution a b T (x - x0)| ≤
      (∑ i ∈ Icc L R, ∫ x in (X + i * dx)..(X + (i + 1) * dx), |v i - jumpSolution a b t (x - x0)|) +
        |a - b| * (max |a| |b| * |T - t|) := by
  obtain ⟨m, rfl⟩ := Int.le.dest hLR
  have J : ∀ r x y, IntervalIntegrable (fun x => jumpSolution a b r (x - x0)) volume x y := fun r x y => by
    have := (jumpSolution_intervalIntegrable a b r (x - x0) (y - x0)).comp_sub_right x0
    rwa [sub_add_cancel, sub_add_cancel] at this
  have C : ∀ c r x y, IntervalIntegrable (fun x => |c - jumpSolution a b r (x - x0)|) volume x y := fun c r x y =>
    ((_root_.intervalIntegrable_const (c := c)).sub (J r x y)).abs
  have G : ∀ x y, IntervalIntegrable (fun x => |jumpSolution a b t x - jumpSolution a b T x|) volume x y := fun x y =>
    ((jumpSolution_intervalIntegrable a b t x y).sub (jumpSolution_intervalIntegrable a b T x y)).abs
  have D : ∀ x y, IntervalIntegrable (fun x => |jumpSolution a b t (x - x0) - jumpSolution a b T (x - x0)|) volume x y :=
    fun x y => ((J t x y).sub (J T x y)).abs
  have H : ∀ x y, IntervalIntegrable
      (fun x => |jumpSolution a b t (x + (X + dx - x0)) - jumpSolution a b T (x + (X + dx - x0))|) volume x y :=
    fun x y => by
      have := (G (x + (X + dx - x0)) (y + (X + dx - x0))).comp_add_right (X + dx - x0)
      rwa [add_sub_cancel_right, add_sub_cancel_right] at this
  have cells := sum_cells H dx L 0 m
  rw [integral_comp_add_right (fun x => |jumpSolution a b t x - jumpSolution a b T x|)] at cells
  have le : ((L : ℝ) - (0 : ℤ) - 1) * dx ≤ ((L : ℝ) + m - (0 : ℤ)) * dx :=
    mul_le_mul_of_nonneg_right (by linarith [(Nat.cast_nonneg m : (0 : ℝ) ≤ m)]) hdx.le
  have total := jumpSolution_time a b ht hT (add_le_add_left le (X + dx - x0))
  rw [← cells, abs_sub_comm t T] at total
  refine le_trans ?_ (add_le_add_right total _)
  rw [← sum_add_distrib]
  refine sum_le_sum fun i _ => ?_
  have s := integral_comp_add_right (a := ((i : ℝ) - (0 : ℤ) - 1) * dx) (b := ((i : ℝ) - (0 : ℤ)) * dx)
    (fun x => |jumpSolution a b t (x - x0) - jumpSolution a b T (x - x0)|) (X + dx)
  rw [show ((i : ℝ) - (0 : ℤ) - 1) * dx + (X + dx) = X + i * dx by push_cast; ring,
    show ((i : ℝ) - (0 : ℤ)) * dx + (X + dx) = X + (i + 1) * dx by push_cast; ring] at s
  simp only [← add_sub_assoc] at s ⊢
  rw [s, ← integral_add (C _ _ _ _) (D _ _)]
  exact integral_mono_on (by linarith) (C _ _ _ _) ((C _ _ _ _).add (D _ _)) fun x _ => abs_sub_le _ _ _

/-- **The bound at the time asked for.** The hypotheses are those of `pyclaw_jump_bound_near` at the time `t`, and
`T ≥ 0` on either side of `t`. The values of step `m` are compared with the exact solution at `T`. -/
theorem pyclaw_jump_bound_near_at {L R : ℤ} {X dx a b x0 e t T : ℝ} {u : ℤ → ℝ} {lam : ℕ → ℝ} (hdx : 0 < dx)
    (hab : a ≠ b) (hE : a ≤ 0 ∨ 0 ≤ b) (hLR : L ≤ R) (he : 2 * e < dx) (hu : JumpDataNear L R X dx a b x0 e u)
    (hL : u L = a) (hR : u R = b) {n m : ℕ} (hacc : PyAccepted L R lam u n) (hm : m ≤ n)
    (h1 : dx * ∑ k ∈ range m, lam k ≤ t) (h2 : t ≤ dx * ∑ k ∈ range (min (m + 1) n), lam k) (hT : 0 ≤ T) :
    ∑ i ∈ Icc L R, ∫ x in (X + i * dx)..(X + (i + 1) * dx), |pyRun L R lam u m i - jumpSolution a b T (x - x0)| ≤
      |a - b| * (√(max |a| |b| * t * dx) + 3 / 2 * dx + e + max |a| |b| * |T - t|) := by
  have ht : 0 ≤ t := (mul_nonneg hdx.le (sum_nonneg fun k hk => (hacc k ((mem_range.mp hk).trans_le hm)).1)).trans h1
  have w := window_time hLR X hdx a b x0 ht hT (pyRun L R lam u m)
  have := pyclaw_jump_bound_near hdx hab hE hLR he hu hL hR hacc hm h1 h2
  rw [mul_add]
  linarith

/-- The same for data without a doubt about the side, `e = 0`: `pyclaw_jump_bound` at the time asked for. -/
theorem pyclaw_jump_bound_at {L R : ℤ} {X dx a b x0 t T : ℝ} {u : ℤ → ℝ} {lam : ℕ → ℝ} (hdx : 0 < dx) (hab : a ≠ b)
    (hE : a ≤ 0 ∨ 0 ≤ b) (hLR : L ≤ R) (hu : JumpData L R X dx a b x0 u) (hL : u L = a) (hR : u R = b) {n m : ℕ}
    (hacc : PyAccepted L R lam u n) (hm : m ≤ n) (h1 : dx * ∑ k ∈ range m, lam k ≤ t)
    (h2 : t ≤ dx * ∑ k ∈ range (min (m + 1) n), lam k) (hT : 0 ≤ T) :
    ∑ i ∈ Icc L R, ∫ x in (X + i * dx)..(X + (i + 1) * dx), |pyRun L R lam u m i - jumpSolution a b T (x - x0)| ≤
      |a - b| * (√(max |a| |b| * t * dx) + 3 / 2 * dx + max |a| |b| * |T - t|) := by
  have near : JumpDataNear L R X dx a b x0 0 u := fun i l r => by simpa only [sub_zero, add_zero] using hu i l r
  have := pyclaw_jump_bound_near_at hdx hab hE hLR (by linarith) near hL hR hacc hm h1 h2 hT
  rwa [add_zero] at this

/-! ## Examples -/

/-- The hypotheses can be met with `t < T`: the run of `pyclaw_jump_example`, three steps from the jump `2 | 1` at `1.2`
on three unit cells, asked for a time `10⁻¹⁵` after its last. -/
theorem jump_time_example_before : ∃ (lam : ℕ → ℝ) (t T : ℝ), JumpData 0 2 0 1 2 1 (6 / 5) (jump 2 1 0) ∧
    jump 2 1 0 0 = 2 ∧ jump 2 1 0 2 = 1 ∧ PyAccepted 0 2 lam (jump 2 1 0) 3 ∧ 1 * ∑ k ∈ range 3, lam k ≤ t ∧
    t ≤ 1 * ∑ k ∈ range (min (3 + 1) 3), lam k ∧ 0 ≤ T ∧ t < T ∧ T - t = 1 / 10 ^ 15 ∧
    pyRun 0 2 lam (jump 2 1 0) 1 1 = 7 / 4 := by
  obtain ⟨lam, hu, hacc, pos, h⟩ := pyclaw_jump_example
  have s : 0 ≤ ∑ k ∈ range 3, lam k := sum_nonneg fun k hk => (pos k (mem_range.mp hk)).le
  refine ⟨lam, ∑ k ∈ range 3, lam k, (∑ k ∈ range 3, lam k) + 1 / 10 ^ 15, hu, by norm_num [jump], by norm_num [jump],
    hacc, by rw [one_mul], ?_, by positivity, by norm_num, by ring, h⟩
  rw [one_mul, min_eq_right (by norm_num)]

/-- And with `T < t`: the same run at the fixed ratio `1/2`, asked for a time `10⁻¹⁵` before its last. -/
theorem jump_time_example_after : ∃ (lam : ℕ → ℝ) (t T : ℝ), JumpData 0 2 0 1 2 1 (6 / 5) (jump 2 1 0) ∧
    jump 2 1 0 0 = 2 ∧ jump 2 1 0 2 = 1 ∧ PyAccepted 0 2 lam (jump 2 1 0) 3 ∧ 1 * ∑ k ∈ range 3, lam k ≤ t ∧
    t ≤ 1 * ∑ k ∈ range (min (3 + 1) 3), lam k ∧ 0 ≤ T ∧ T < t ∧ t - T = 1 / 10 ^ 15 := by
  obtain ⟨-, hu, -, -, -⟩ := pyclaw_jump_example
  refine ⟨fun _ => 1 / 2, 3 / 2, 3 / 2 - 1 / 10 ^ 15, hu, by norm_num [jump], by norm_num [jump],
    pyAccepted_of_fixed (by norm_num) (by norm_num) (by norm_num) 0 3, ?_, ?_, by norm_num, by norm_num, by ring⟩ <;>
    norm_num

/-! ## Axioms -/

#print axioms fan_time_left
#print axioms fan_time_right
#print axioms fan_time
#print axioms jumpSolution_time
#print axioms window_time
#print axioms pyclaw_jump_bound_near_at
#print axioms pyclaw_jump_bound_at
#print axioms jump_time_example_before
#print axioms jump_time_example_after

end BurgersGodunov
