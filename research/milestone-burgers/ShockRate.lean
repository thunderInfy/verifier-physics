import FanRate
import NotebookCfl

/-!
# The rate of the window run towards the shock

The first-order Godunov run of `NotebookRuns.lean`, from one jump `a > b` with `a ≤ 0` or `b ≥ 0`, against the exact
shock: the twin of `FanRate.lean`. The only thing assumed of a step is that it was accepted: `0 ≤ lam k` and
`lam k * |cell| ≤ 1` on the window.

* `shock_rate`: the `L1` error is at most `(a - b) √(M t_n dx)`, on every grid and at every step
* `shock_rate_between`: the same between two steps, with `(a - b) dx` added
* `shock_limit`: one mesh width serves every grid, window, sequence of accepted steps and step up to a time `T`
* `jump_rate`: one inequality for the fan (`a < b`) and the shock (`a > b`), with `|a - b|`

The proof, for `a > b ≥ 0`. The cells right of the jump, `w 0 = a, w 1, w 2, ...`, decrease from `a` to `b`. Read them
as a distribution: the share `(w i - w (i + 1)) / (a - b)` of the levels between `b` and `a` has passed exactly `i`
cells. The exact shock has every level at the same place `y`. `shockEnergy` is `a - b` times the mean squared distance
of the two, written as a sum over cells, so no integral over the levels is needed. One step adds at most
`lam (a + b) / 2 * (a - b)` to it. The `L1` distance is at most `a - b` times the mean distance, and Cauchy-Schwarz
gives the square root. The case `b < a ≤ 0` is the mirror image.

Not covered: that the shock is the entropy solution of Burgers' equation (standard, not proved here), `a > 0 > b`,
PyClaw's code, floating-point numbers.

Checked by check_shock_rate.py, which records the run in ShockRate.check.json. Not part of the PhysVerify library.
-/

namespace BurgersGodunov

open MeasureTheory intervalIntegral Finset

/-! ## The exact shock -/

/-- The exact shock at time `t`: `a` up to the place `(a + b) / 2 * t`, `b` after it. The jump starts at `x = 0`. -/
noncomputable def shock (a b t x : ℝ) : ℝ := if x ≤ (a + b) / 2 * t then a else b

theorem shock_anti {a b : ℝ} (hab : b ≤ a) (t : ℝ) : Antitone (shock a b t) := by
  intro x y h
  unfold shock
  split_ifs with h1 h2
  · exact le_rfl
  · exact absurd (h.trans h1) h2
  · exact hab
  · exact le_rfl

theorem shock_scale {dx : ℝ} (hdx : 0 < dx) (a b s x : ℝ) : shock a b (dx * s) (dx * x) = shock a b s x := by
  unfold shock
  rw [show (a + b) / 2 * (dx * s) = dx * ((a + b) / 2 * s) by ring]
  simp only [mul_le_mul_iff_right₀ hdx]

/-- The mirror image of the shock, except at the place of the shock itself. -/
theorem shock_mirror {a b t x : ℝ} (hx : x ≠ (a + b) / 2 * t) : shock (-b) (-a) t (-x) = -shock a b t x := by
  unfold shock
  rw [show (-b + -a) / 2 * t = -((a + b) / 2 * t) by ring]
  rcases lt_or_gt_of_ne hx with h | h
  · rw [if_neg (by linarith), if_pos h.le]
  · rw [if_pos (by linarith), if_neg (not_le.mpr h)]

/-! ## The cells right of the jump -/

/-- The cells right of the jump after `n` steps, for `a > b ≥ 0`: `w 0 = a` is the last cell left of it. -/
structure ShockCells (a b : ℝ) (w : ℕ → ℝ) (n : ℕ) : Prop where
  first : w 0 = a
  anti : ∀ i, w (i + 1) ≤ w i
  low : ∀ i, b ≤ w i
  far : ∀ i, n < i → w i = b

theorem ShockCells.high {a b : ℝ} {w : ℕ → ℝ} {n : ℕ} (h : ShockCells a b w n) (i : ℕ) : w i ≤ a := by
  induction i with
  | zero => exact h.first.le
  | succ i ih => exact (h.anti i).trans ih

/-- One step moves a cell up, and at most to the old value of the cell on its left. -/
theorem shock_update {a lam p q : ℝ} (hlam : 0 ≤ lam) (hcfl : lam * a ≤ 1) (hq : 0 ≤ q) (hqp : q ≤ p) (hp : p ≤ a) :
    q ≤ q + lam / 2 * (p ^ 2 - q ^ 2) ∧ q + lam / 2 * (p ^ 2 - q ^ 2) ≤ p := by
  have k1 : 0 ≤ lam * ((p - q) * (p + q)) := mul_nonneg hlam (mul_nonneg (by linarith) (by linarith))
  have k2 : lam * ((p + q) / 2) ≤ 1 := (mul_le_mul_of_nonneg_left (by linarith) hlam).trans hcfl
  have k3 := mul_nonneg (sub_nonneg.mpr hqp) (sub_nonneg.mpr k2)
  constructor <;> linarith

theorem ShockCells.step {a b lam : ℝ} {w w' : ℕ → ℝ} {n : ℕ} (h : ShockCells a b w n) (hb : 0 ≤ b) (hlam : 0 ≤ lam)
    (hcfl : lam * a ≤ 1) (h0 : w' 0 = a) (hs : ∀ i, w' (i + 1) = w (i + 1) + lam / 2 * (w i ^ 2 - w (i + 1) ^ 2)) :
    ShockCells a b w' (n + 1) := by
  have u := fun i => shock_update hlam hcfl (hb.trans (h.low (i + 1))) (h.anti i) (h.high i)
  simp only [← hs] at u
  have hba : b ≤ a := h.first ▸ h.low 0
  refine ⟨h0, fun i => ?_, fun i => ?_, fun i hi => ?_⟩
  · cases i with
    | zero => rw [h0, ← h.first]; exact (u 0).2
    | succ i => exact (u (i + 1)).2.trans (u i).1
  · cases i with
    | zero => rwa [h0]
    | succ i => exact (h.low _).trans (u i).1
  · cases i with
    | zero => omega
    | succ i => rw [hs, h.far i (by omega), h.far (i + 1) (by omega)]; ring

/-- One step of the whole-line run, right of the jump. -/
theorem run_cell_succ {a b : ℝ} {lam : ℕ → ℝ} {j : ℤ} (hb : 0 ≤ b) (hab : b < a) (n : ℕ) (hlam : ∀ k < n, 0 ≤ lam k)
    (hcfl : ∀ k < n, lam k * a ≤ 1) (i : ℕ) :
    run lam (jump a b j) (n + 1) (j + (i + 1 : ℕ)) = run lam (jump a b j) n (j + (i + 1 : ℕ)) +
      lam n / 2 * (run lam (jump a b j) n (j + i) ^ 2 - run lam (jump a b j) n (j + (i + 1 : ℕ)) ^ 2) := by
  have ha : |a| ≤ a := (abs_of_pos (hb.trans_lt hab)).le
  have hb' : |b| ≤ a := by rw [abs_of_nonneg hb]; exact hab.le
  have nn := run_right_nonneg (j := j) ha hb' hb n hlam hcfl
  have p : 0 ≤ run lam (jump a b j) n (j + i) := by
    cases i with
    | zero => rw [run_left_eq ha hb' (hb.trans_lt hab) hb n hlam hcfl _ (by simp)]; exact (hb.trans_lt hab).le
    | succ i => exact nn _ (by omega)
  have q := nn (j + (i + 1 : ℕ)) (by omega)
  have r := nn (j + (i + 1 : ℕ) + 1) (by omega)
  have e : j + ((i + 1 : ℕ) : ℤ) - 1 = j + i := by push_cast; ring
  simp only [run, BurgersGodunov.step, update, e]
  rw [F_of_right_nonneg q, F_of_right_nonneg r, max_eq_left p, max_eq_left q]
  ring

theorem run_shockCells {a b : ℝ} {lam : ℕ → ℝ} {j : ℤ} (hb : 0 ≤ b) (hab : b < a) (n : ℕ) (hlam : ∀ k < n, 0 ≤ lam k)
    (hcfl : ∀ k < n, lam k * a ≤ 1) : ShockCells a b (fun i : ℕ => run lam (jump a b j) n (j + i)) n := by
  induction n with
  | zero =>
    have z : ∀ i : ℕ, 0 < i → run lam (jump a b j) 0 (j + i) = b := fun i hi => jump_right (by omega)
    have f : run lam (jump a b j) 0 (j + (0 : ℕ)) = a := jump_left (by simp)
    refine ⟨f, fun i => ?_, fun i => ?_, fun i hi => z i hi⟩
    · rcases Nat.eq_zero_or_pos i with h | h
      · subst h; exact (z 1 one_pos).trans_le (hab.le.trans_eq f.symm)
      · exact ((z (i + 1) (by omega)).trans (z i h).symm).le
    · rcases Nat.eq_zero_or_pos i with h | h
      · subst h; exact hab.le.trans_eq f.symm
      · exact (z i h).symm.le
  | succ n ih =>
    have l := fun k hk => hlam k (Nat.lt_succ_of_lt hk)
    have c := fun k hk => hcfl k (Nat.lt_succ_of_lt hk)
    refine (ih l c).step hb (hlam n n.lt_succ_self) (hcfl n n.lt_succ_self) ?_ (run_cell_succ hb hab n l c)
    exact run_left_eq (abs_of_pos (hb.trans_lt hab)).le (by rw [abs_of_nonneg hb]; exact hab.le) (hb.trans_lt hab) hb
      (n + 1) hlam hcfl _ (by simp)

/-! ## The energy -/

/-- `a - b` times the mean squared distance, over the levels between `b` and `a`, of the number of cells a level has
passed from the place `y`, in units of one cell. It is a sum by parts, with
`2 i + 1 - 2 y = (i + 1 - y)² - (i - y)²`. -/
def shockEnergy (N : ℕ) (a b : ℝ) (w : ℕ → ℝ) (y : ℝ) : ℝ :=
  ∑ i ∈ range N, (w (i + 1) - b) * (2 * i + 1 - 2 * y) + (a - b) * y ^ 2

theorem sum_squares_by_parts (b : ℝ) (w : ℕ → ℝ) (m : ℕ) :
    ∑ i ∈ range m, (w i ^ 2 - w (i + 1) ^ 2) * (2 * i + 1) =
      w 0 ^ 2 - b ^ 2 + 2 * ∑ i ∈ range m, (w (i + 1) ^ 2 - b ^ 2) - (2 * m + 1) * (w m ^ 2 - b ^ 2) := by
  induction m with
  | zero => simp
  | succ m ih => rw [sum_range_succ, sum_range_succ, ih]; push_cast; ring

/-- **One step** adds at most `lam (a + b) / 2 * (a - b)` to the energy. The last cell `N` is still at `b`, so nothing
leaves on the right. -/
theorem shock_energy_step {N : ℕ} {a b lam y : ℝ} {w w' : ℕ → ℝ} (hlam : 0 ≤ lam) (hab : b ≤ a) (h0 : w 0 = a)
    (hN : w N = b) (hlow : ∀ i, b ≤ w i) (hhigh : ∀ i, w i ≤ a)
    (hs : ∀ i, w' (i + 1) = w (i + 1) + lam / 2 * (w i ^ 2 - w (i + 1) ^ 2)) :
    shockEnergy N a b w' (y + lam * ((a + b) / 2)) ≤ shockEnergy N a b w y + lam * ((a + b) / 2) * (a - b) := by
  have parts := sum_squares_by_parts b w N
  have tele : ∑ i ∈ range N, (w i ^ 2 - w (i + 1) ^ 2) = a ^ 2 - b ^ 2 := by
    rw [sum_range_sub' fun i => w i ^ 2, h0, hN]
  rw [hN, h0] at parts
  -- each cell value lies between b and a, so (w - b) (a - w) is nonnegative
  have mean : ∑ i ∈ range N, (w (i + 1) ^ 2 - b ^ 2) ≤ (a + b) * ∑ i ∈ range N, (w (i + 1) - b) := by
    rw [mul_sum]
    refine sum_le_sum fun i _ => ?_
    have := mul_nonneg (sub_nonneg.mpr (hlow (i + 1))) (sub_nonneg.mpr (hhigh (i + 1)))
    linarith
  have e : ∀ (z : ℝ), ∑ i ∈ range N, (w (i + 1) - b) * (2 * i + 1 - 2 * z) =
      ∑ i ∈ range N, (w (i + 1) - b) * (2 * i + 1) - 2 * z * ∑ i ∈ range N, (w (i + 1) - b) := by
    intro z
    rw [mul_sum, ← sum_sub_distrib]
    exact sum_congr rfl fun i _ => by ring
  have e' : ∀ (z : ℝ), ∑ i ∈ range N, (w' (i + 1) - b) * (2 * i + 1 - 2 * z) =
      ∑ i ∈ range N, (w (i + 1) - b) * (2 * i + 1 - 2 * z) +
        lam / 2 * ∑ i ∈ range N, (w i ^ 2 - w (i + 1) ^ 2) * (2 * i + 1) -
          lam * z * ∑ i ∈ range N, (w i ^ 2 - w (i + 1) ^ 2) := by
    intro z
    rw [mul_sum, mul_sum, ← sum_add_distrib, ← sum_sub_distrib]
    exact sum_congr rfl fun i _ => by rw [hs]; ring
  unfold shockEnergy
  rw [e', e, e, parts, tele]
  have k1 := mul_le_mul_of_nonneg_left mean hlam
  have k2 : 0 ≤ (a - b) * (lam * ((a + b) / 2)) ^ 2 := mul_nonneg (sub_nonneg.mpr hab) (sq_nonneg _)
  linarith

/-- The energy after `n` steps, over any number `N ≥ n` of cells. -/
theorem shock_energy {a b : ℝ} {lam : ℕ → ℝ} {j : ℤ} (hb : 0 ≤ b) (hab : b < a) (n N : ℕ) (hN : n ≤ N)
    (hlam : ∀ k < n, 0 ≤ lam k) (hcfl : ∀ k < n, lam k * a ≤ 1) :
    shockEnergy N a b (fun i : ℕ => run lam (jump a b j) n (j + i)) ((a + b) / 2 * ∑ k ∈ range n, lam k) ≤
      (a - b) * ((a + b) / 2 * ∑ k ∈ range n, lam k) := by
  induction n with
  | zero =>
    have z : ∀ i : ℕ, run lam (jump a b j) 0 (j + (i + 1 : ℕ)) = b := fun i => jump_right (by omega)
    simp only [shockEnergy, z]
    simp
  | succ n ih =>
    have l := fun k hk => hlam k (Nat.lt_succ_of_lt hk)
    have c := fun k hk => hcfl k (Nat.lt_succ_of_lt hk)
    have h := run_shockCells (j := j) hb hab n l c
    have s := shock_energy_step (N := N) (y := (a + b) / 2 * ∑ k ∈ range n, lam k) (hlam n n.lt_succ_self) hab.le
      h.first (h.far N (by omega)) h.low h.high (w' := fun i : ℕ => run lam (jump a b j) (n + 1) (j + i))
      (run_cell_succ hb hab n l c)
    have i := ih (by omega) l c
    rw [sum_range_succ, mul_add, mul_comm ((a + b) / 2) (lam n)]
    linarith

/-! ## The area between the cells and the shock -/

/-- The area in the cell `(i, i + 1)`: up to the shock the cell value is compared with `a`, after it with `b`. The part
of the cell that the shock has passed is `passed y i 1`, with `y` the place of the shock. -/
theorem shock_cell_area {a b w s : ℝ} (hbw : b ≤ w) (hwa : w ≤ a) (i : ℕ) :
    ∫ x in (i : ℝ)..(i + 1), |w - shock a b s x| =
      (a - w) * passed ((a + b) / 2 * s) i 1 + (w - b) * (1 - passed ((a + b) / 2 * s) i 1) := by
  set y := (a + b) / 2 * s with hy
  set p := passed y i 1 with hp
  have p0 : 0 ≤ p := le_max_left _ _
  have p1 : p ≤ 1 := max_le zero_le_one (min_le_right _ _)
  have l : ∀ x ∈ Set.uIoc (i : ℝ) (i + p), |w - shock a b s x| = a - w := by
    intro x hx
    rw [Set.uIoc_of_le (by linarith)] at hx
    have : x ≤ y := by
      by_contra hc
      have : p ≤ max 0 (y - i) := max_le_max le_rfl ((min_le_left _ _).trans_eq (by ring))
      rcases le_max_iff.mp this with h | h <;> linarith [hx.1, hx.2]
    rw [shock, if_pos this, abs_sub_comm, abs_of_nonneg (by linarith)]
  have r : ∀ x ∈ Set.uIoc ((i : ℝ) + p) (i + 1), |w - shock a b s x| = w - b := by
    intro x hx
    rw [Set.uIoc_of_le (by linarith)] at hx
    have : ¬x ≤ y := by
      intro hc
      have : x - i ≤ p := (le_min (by linarith) (by linarith [hx.2])).trans (le_max_right _ _)
      linarith [hx.1]
    rw [shock, if_neg this, abs_of_nonneg (by linarith)]
  have I := fun u v => ((_root_.intervalIntegrable_const (c := w)).sub
    (shock_anti (hbw.trans hwa) s).intervalIntegrable).abs (μ := volume) (a := u) (b := v)
  rw [← integral_add_adjacent_intervals (I i (i + p)) (I (i + p) (i + 1)),
    integral_congr_ae (g := fun _ => a - w) (Filter.Eventually.of_forall l),
    integral_congr_ae (g := fun _ => w - b) (Filter.Eventually.of_forall r), intervalIntegral.integral_const,
    intervalIntegral.integral_const, smul_eq_mul, smul_eq_mul]
  ring

/-- From one cell to the next, the distance to the place `y` changes by the part after `y` less the part before it. -/
theorem dist_succ (y : ℝ) (i : ℕ) : |((i + 1 : ℕ) : ℝ) - y| - |(i : ℝ) - y| = 1 - 2 * passed y i 1 := by
  push_cast
  rw [passed, one_mul]
  rcases le_total y i with h | h
  · rw [abs_of_nonneg (by linarith), abs_of_nonneg (by linarith), min_eq_left (by linarith), max_eq_left (by linarith)]
    ring
  · rw [abs_of_nonpos (by linarith : (i : ℝ) - y ≤ 0)]
    rcases le_total y (i + 1) with h' | h'
    · rw [abs_of_nonneg (by linarith), min_eq_left (by linarith), max_eq_right (by linarith)]; ring
    · rw [abs_of_nonpos (by linarith), min_eq_right (by linarith), max_eq_right zero_le_one]; ring

/-- A nonnegative cost `q i` for each level that has passed `i` cells has a nonnegative sum, here by parts. -/
theorem levels_nonneg {b : ℝ} {w q : ℕ → ℝ} (ha : ∀ i, w (i + 1) ≤ w i) (hq : ∀ i, 0 ≤ q i) (m : ℕ) :
    (w m - b) * q m ≤ ∑ i ∈ range m, (w (i + 1) - b) * (q (i + 1) - q i) + (w 0 - b) * q 0 := by
  induction m with
  | zero => simp
  | succ m ih =>
    rw [sum_range_succ]
    have := mul_nonneg (sub_nonneg.mpr (ha m)) (hq m)
    linarith

/-- Cauchy-Schwarz: the area over all cells is at most the root of the energy. -/
theorem shock_area_le {N : ℕ} {a b y K : ℝ} {w : ℕ → ℝ} (hab : b < a) (hy : 0 ≤ y) (h0 : w 0 = a)
    (ha : ∀ i, w (i + 1) ≤ w i) (hN : b ≤ w N) (hK : shockEnergy N a b w y ≤ (a - b) * K) :
    ∑ i ∈ range N, ((a - w (i + 1)) * passed y i 1 + (w (i + 1) - b) * (1 - passed y i 1)) ≤ (a - b) * √K := by
  set A := ∑ i ∈ range N, ((a - w (i + 1)) * passed y i 1 + (w (i + 1) - b) * (1 - passed y i 1)) with hA
  have d : 0 < a - b := sub_pos.mpr hab
  by_contra hc
  have A0 : 0 ≤ A := (mul_nonneg d.le (Real.sqrt_nonneg K)).trans (not_le.mp hc).le
  -- the area is at most the mean distance
  have h1 : A ≤ ∑ i ∈ range N, (w (i + 1) - b) * (|((i + 1 : ℕ) : ℝ) - y| - |(i : ℝ) - y|) + (a - b) * y := by
    have s : ∑ i ∈ range N, passed y i 1 ≤ y := by
      rw [sum_passed (by linarith : 0 ≤ 1 * y), fanLevel, one_mul]
      exact min_le_left _ _
    have := mul_le_mul_of_nonneg_left s d.le
    refine le_trans (le_of_eq ?_) (add_le_add_right this _)
    rw [hA, mul_sum, ← sum_add_distrib]
    exact sum_congr rfl fun i _ => by rw [dist_succ]; ring
  -- the square of (distance - c) is nonnegative for each level, with c the mean of the area
  set c := A / (a - b) with hcdef
  have c0 : 0 ≤ c := div_nonneg A0 d.le
  have hAc : A = c * (a - b) := by rw [hcdef]; field_simp
  have h2 := (mul_nonneg (sub_nonneg.mpr hN) (sq_nonneg _)).trans
    (levels_nonneg (b := b) (q := fun i : ℕ => (|(i : ℝ) - y| - c) ^ 2) ha (fun i => sq_nonneg _) N)
  have e : ∑ i ∈ range N, (w (i + 1) - b) * ((|((i + 1 : ℕ) : ℝ) - y| - c) ^ 2 - (|(i : ℝ) - y| - c) ^ 2) =
      ∑ i ∈ range N, (w (i + 1) - b) * (2 * i + 1 - 2 * y) -
        2 * c * ∑ i ∈ range N, (w (i + 1) - b) * (|((i + 1 : ℕ) : ℝ) - y| - |(i : ℝ) - y|) := by
    rw [mul_sum, ← sum_sub_distrib]
    refine sum_congr rfl fun i _ => ?_
    have s1 := sq_abs (((i + 1 : ℕ) : ℝ) - y)
    have s2 := sq_abs ((i : ℝ) - y)
    have : (((i + 1 : ℕ) : ℝ) - y) ^ 2 - ((i : ℝ) - y) ^ 2 = 2 * i + 1 - 2 * y := by push_cast; ring
    rw [← this, ← s1, ← s2]
    ring
  have z : (|((0 : ℕ) : ℝ) - y| - c) ^ 2 = y ^ 2 - 2 * c * y + c ^ 2 := by
    rw [Nat.cast_zero, zero_sub, abs_neg, abs_of_nonneg hy]; ring
  simp only [z] at h2
  rw [e, h0] at h2
  unfold shockEnergy at hK
  have h3 := mul_le_mul_of_nonneg_left h1 (by linarith : 0 ≤ 2 * c)
  have h4 : (a - b) * c ^ 2 ≤ (a - b) * K := by
    rw [hAc] at h3
    linarith
  have h5 := Real.le_sqrt_of_sq_le (le_of_mul_le_mul_left h4 d)
  have h6 := mul_le_mul_of_nonneg_left h5 d.le
  rw [hAc] at hc
  exact hc (by linarith)

/-! ## The L1 error against any exact solution -/

/-- The `L1` distance on the window between cell values `v` and a function `f`. As in `l1Error`, the jump is at `x = 0`
and the cell `i` is the interval from `(i - j - 1) dx` to `(i - j) dx`. -/
noncomputable def l1Dist (L j R : ℤ) (dx : ℝ) (f : ℝ → ℝ) (v : ℤ → ℝ) : ℝ :=
  ∑ i ∈ Icc L R, ∫ x in (((i : ℝ) - j - 1) * dx)..(((i : ℝ) - j) * dx), |v i - f x|

/-- For the fan it is the error of `FanRate.lean`. -/
theorem l1Error_eq_l1Dist (L j R : ℤ) (dx a b t : ℝ) (v : ℤ → ℝ) :
    l1Error L j R dx a b t v = l1Dist L j R dx (fan a b t) v := rfl

/-- The integrals in `l1Dist` exist for the shock (Lean gives an integral that does not exist the value 0). For the fan
this is `l1Error_integrable`. -/
theorem shock_integrable {a b : ℝ} (hab : b ≤ a) (t c x y : ℝ) :
    IntervalIntegrable (fun x => |c - shock a b t x|) volume x y :=
  ((_root_.intervalIntegrable_const (c := c)).sub (shock_anti hab t).intervalIntegrable).abs

theorem l1Dist_shock_scale {dx : ℝ} (hdx : 0 < dx) (L j R : ℤ) (a b s : ℝ) (v : ℤ → ℝ) :
    l1Dist L j R dx (shock a b (dx * s)) v = dx * l1Dist L j R 1 (shock a b s) v := by
  unfold l1Dist
  rw [mul_sum]
  refine sum_congr rfl fun i _ => ?_
  have h := intervalIntegral.mul_integral_comp_mul_left (a := (i : ℝ) - j - 1) (b := (i : ℝ) - j)
    (f := fun x => |v i - shock a b (dx * s) x|) dx
  simp only [shock_scale hdx] at h
  rw [mul_one, mul_one, h, mul_comm dx ((i : ℝ) - j - 1), mul_comm dx ((i : ℝ) - j)]

/-- A sum over a window, as one over its mirror image. -/
theorem sum_reflect (c L R : ℤ) (g : ℤ → ℝ) : ∑ i ∈ Icc L R, g i = ∑ i ∈ Icc (c - R) (c - L), g (c - i) := by
  refine sum_nbij' (fun i => c - i) (fun i => c - i) ?_ ?_ ?_ ?_ ?_
  · intro i hi; simp only [mem_Icc] at *; omega
  · intro i hi; simp only [mem_Icc] at *; omega
  · intro i _; dsimp only; omega
  · intro i _; dsimp only; omega
  · intro i _; congr 1; dsimp only; omega

/-- The error of a window run is that of its mirror image. -/
theorem l1Dist_mirror {L j R : ℤ} (hLR : L ≤ R) (a b s : ℝ) (lam : ℕ → ℝ) (n : ℕ) :
    l1Dist L j R 1 (shock a b s) (windowRun L R lam (jump a b j) n) =
      l1Dist (2 * j + 1 - R) j (2 * j + 1 - L) 1 (shock (-b) (-a) s)
        (windowRun (2 * j + 1 - R) (2 * j + 1 - L) lam (jump (-b) (-a) j) n) := by
  unfold l1Dist
  simp only [mul_one]
  rw [sum_reflect (2 * j + 1)]
  refine sum_congr rfl fun i _ => ?_
  have h1 : (((2 * j + 1 - i : ℤ) : ℝ)) - j - 1 = -((i : ℝ) - j) := by push_cast; ring
  have h2 : (((2 * j + 1 - i : ℤ) : ℝ)) - j = -((i : ℝ) - j - 1) := by push_cast; ring
  rw [h1, h2, ← intervalIntegral.integral_comp_neg]
  have hne : ∀ᵐ x : ℝ, x ≠ (-b + -a) / 2 * s := by simp [ae_iff, measure_singleton]
  refine integral_congr_ae ?_
  filter_upwards [hne] with x hx _
  have := shock_mirror hx
  rw [neg_neg, neg_neg] at this
  rw [windowRun_jump_mirror hLR, this, ← abs_neg]
  congr 1
  ring

/-! ## The rate -/

/-- What acceptance gives for `a > b ≥ 0`: the ratios satisfy `lam k * a ≤ 1`, and the window has the values of the
whole-line run. -/
theorem shock_accepted {L j R : ℤ} {a b : ℝ} {lam : ℕ → ℝ} (hL : L ≤ j) (hR : j < R) (hab : b < a) (hb : 0 ≤ b) (n : ℕ)
    (hacc : Accepted L R lam (jump a b j) n) :
    (∀ k < n, 0 ≤ lam k) ∧ (∀ k < n, lam k * a ≤ 1) ∧
      ∀ i, L ≤ i → i ≤ R → windowRun L R lam (jump a b j) n i = run lam (jump a b j) n i := by
  have l := fun k hk => (hacc k hk).1
  have c := fun k hk => (hacc k hk).2
  have M : a = max |a| |b| := by
    rw [abs_of_nonneg hb, abs_of_pos (hb.trans_lt hab), max_eq_left hab.le]
  exact ⟨l, shock_cfl hL hR M hab (Or.inr hb) n l c, shock_window hL hR hab (Or.inr hb) n l c⟩

/-- Theorem 1 in units of one cell, for `a > b ≥ 0`. -/
theorem unit_shock_rate_right {L j R : ℤ} {a b : ℝ} {lam : ℕ → ℝ} (hL : L ≤ j) (hR : j < R) (hab : b < a) (hb : 0 ≤ b)
    (n : ℕ) (hacc : Accepted L R lam (jump a b j) n) :
    l1Dist L j R 1 (shock a b (∑ k ∈ range n, lam k)) (windowRun L R lam (jump a b j) n) ≤
      (a - b) * √((a + b) / 2 * ∑ k ∈ range n, lam k) := by
  obtain ⟨l, c, eq⟩ := shock_accepted hL hR hab hb n hacc
  have a0 := hb.trans_lt hab
  have y0 : 0 ≤ (a + b) / 2 * ∑ k ∈ range n, lam k := mul_nonneg (by linarith) hacc.sum_nonneg
  set s := ∑ k ∈ range n, lam k with hs
  have h := run_shockCells (j := j) hb hab n l c
  set N := max (R - j).toNat (n + 1) with hNdef
  have en := shock_energy (j := j) hb hab n N (by omega) l c
  rw [← hs] at en
  unfold l1Dist
  simp only [mul_one]
  rw [sum_window hL hR]
  -- the cells on the left have the exact value
  have left : ∑ i ∈ Icc L j, ∫ x in ((i : ℝ) - j - 1)..((i : ℝ) - j),
      |windowRun L R lam (jump a b j) n i - shock a b s x| = 0 := by
    refine sum_eq_zero fun i hi => ?_
    rw [mem_Icc] at hi
    rw [eq i hi.1 (by omega), run_left_eq (abs_of_pos a0).le (by rw [abs_of_nonneg hb]; exact hab.le) a0 hb n l c i
      hi.2]
    refine (integral_congr_ae (g := fun _ => (0 : ℝ)) (Filter.Eventually.of_forall fun x hx => ?_)).trans (by simp)
    rw [Set.uIoc_of_le (by linarith)] at hx
    have hj : (i : ℝ) ≤ j := by exact_mod_cast hi.2
    rw [shock, if_pos (by linarith [hx.2]), sub_self, abs_zero]
  rw [left, zero_add, sum_right j R fun i => ∫ x in ((i : ℝ) - j - 1)..((i : ℝ) - j),
    |windowRun L R lam (jump a b j) n i - shock a b s x|]
  have e2 : ∀ m : ℕ, ((j + m + 1 : ℤ) : ℝ) - j = m + 1 := fun m => by push_cast; ring
  simp only [e2, add_sub_cancel_right]
  have area := shock_area_le hab y0 h.first h.anti (h.low N) en
  -- the window has at most the error of the first `N` cells on the line
  refine le_trans ?_ area
  refine (sum_congr rfl fun i hi => ?_).trans_le (sum_le_sum_of_subset_of_nonneg
    (range_mono (le_max_left (R - j).toNat (n + 1))) fun i _ _ => ?_)
  · have hi := mem_range.mp hi
    rw [eq _ (by omega) (by omega), show j + (i : ℤ) + 1 = j + ((i + 1 : ℕ) : ℤ) by push_cast; ring]
    exact shock_cell_area (h.low (i + 1)) (h.high (i + 1)) i
  · have p0 : 0 ≤ passed ((a + b) / 2 * s) i 1 := le_max_left _ _
    have p1 : passed ((a + b) / 2 * s) i 1 ≤ 1 := max_le zero_le_one (min_le_right _ _)
    exact add_nonneg (mul_nonneg (sub_nonneg.mpr (h.high (i + 1))) p0)
      (mul_nonneg (sub_nonneg.mpr (h.low (i + 1))) (sub_nonneg.mpr p1))

/-- Theorem 1 in units of one cell. -/
theorem unit_shock_rate {L j R : ℤ} {a b : ℝ} {lam : ℕ → ℝ} (hL : L ≤ j) (hR : j < R) (hab : b < a)
    (hE : a ≤ 0 ∨ 0 ≤ b) (n : ℕ) (hacc : Accepted L R lam (jump a b j) n) :
    l1Dist L j R 1 (shock a b (∑ k ∈ range n, lam k)) (windowRun L R lam (jump a b j) n) ≤
      (a - b) * √(max |a| |b| * ∑ k ∈ range n, lam k) := by
  have ha := (abs_le.mp (le_max_left |a| |b|))
  have hb := (abs_le.mp (le_max_right |a| |b|))
  have root : ∀ m ≤ max |a| |b|, (a - b) * √(m * ∑ k ∈ range n, lam k) ≤
      (a - b) * √(max |a| |b| * ∑ k ∈ range n, lam k) := fun m hm =>
    mul_le_mul_of_nonneg_left (Real.sqrt_le_sqrt (mul_le_mul_of_nonneg_right hm hacc.sum_nonneg)) (by linarith)
  rcases hE with h | h
  · rw [l1Dist_mirror (by omega)]
    refine (unit_shock_rate_right (by omega) (by omega) (by linarith) (by linarith) n
      (hacc.mirror (by omega))).trans ?_
    rw [show -b - -a = a - b by ring]
    exact root _ (by linarith)
  · exact (unit_shock_rate_right hL hR hab h n hacc).trans (root _ (by linarith))

/-- **Theorem 1.** The window run from a jump `a > b` with `a ≤ 0` or `b ≥ 0` stays within `(a - b) √(M t_n dx)` of the
exact shock, in the `L1` norm of the window, on every grid and at every step, if each used step was accepted.

The shock may have left the window: nothing is assumed about its place, because the error on the window is at most the
error on the whole line. -/
theorem shock_rate {L j R : ℤ} {a b dx : ℝ} {lam : ℕ → ℝ} (hL : L ≤ j) (hR : j < R) (hab : b < a) (hE : a ≤ 0 ∨ 0 ≤ b)
    (hdx : 0 < dx) (n : ℕ)
    (hacc : ∀ k < n, 0 ≤ lam k ∧ ∀ i, L ≤ i → i ≤ R → lam k * |windowRun L R lam (jump a b j) k i| ≤ 1) :
    l1Dist L j R dx (shock a b (dx * ∑ k ∈ range n, lam k)) (windowRun L R lam (jump a b j) n) ≤
      (a - b) * √(max |a| |b| * (dx * ∑ k ∈ range n, lam k) * dx) := by
  rw [l1Dist_shock_scale hdx, show max |a| |b| * (dx * ∑ k ∈ range n, lam k) * dx =
    dx ^ 2 * (max |a| |b| * ∑ k ∈ range n, lam k) by ring, Real.sqrt_mul (sq_nonneg _), Real.sqrt_sq hdx.le]
  have := mul_le_mul_of_nonneg_left (unit_shock_rate hL hR hab hE n hacc) hdx.le
  linarith

/-- **Theorem 3.** For a fixed jump and a fixed time `T`, one mesh width `D0` serves every grid, every window, every
sequence of accepted steps and every step up to `T`. -/
theorem shock_limit {a b : ℝ} (hab : b < a) (hE : a ≤ 0 ∨ 0 ≤ b) (T : ℝ) {ε : ℝ} (hε : 0 < ε) :
    ∃ D0 > 0, ∀ dx, 0 < dx → dx ≤ D0 → ∀ L j R : ℤ, L ≤ j → j < R → ∀ (lam : ℕ → ℝ) (n : ℕ),
      (∀ k < n, 0 ≤ lam k ∧ ∀ i, L ≤ i → i ≤ R → lam k * |windowRun L R lam (jump a b j) k i| ≤ 1) →
      dx * ∑ k ∈ range n, lam k ≤ T →
      l1Dist L j R dx (shock a b (dx * ∑ k ∈ range n, lam k)) (windowRun L R lam (jump a b j) n) < ε := by
  set M := max |a| |b|
  have hM : 0 ≤ M := (abs_nonneg a).trans (le_max_left _ _)
  set C := (a - b) ^ 2 * (M * max T 0) with hC
  have C0 : 0 ≤ C := mul_nonneg (sq_nonneg _) (mul_nonneg hM (le_max_right _ _))
  refine ⟨ε ^ 2 / (C + 1), by positivity, fun dx hdx hD L j R hL hR lam n hacc hT => ?_⟩
  refine (shock_rate hL hR hab hE hdx n hacc).trans_lt ?_
  have hs : 0 ≤ ∑ k ∈ range n, lam k := Accepted.sum_nonneg hacc
  set t := dx * ∑ k ∈ range n, lam k with ht
  have t0 : 0 ≤ t := mul_nonneg hdx.le hs
  refine lt_of_pow_lt_pow_left₀ 2 hε.le ?_
  rw [mul_pow, Real.sq_sqrt (mul_nonneg (mul_nonneg hM t0) hdx.le)]
  have k1 : (a - b) ^ 2 * (M * t * dx) ≤ C * dx := by
    have := mul_le_mul_of_nonneg_left (mul_le_mul_of_nonneg_right
      (mul_le_mul_of_nonneg_left (hT.trans (le_max_left T 0)) hM) hdx.le) (sq_nonneg (a - b))
    exact this.trans_eq (by rw [hC]; ring)
  have k2 := (le_div_iff₀ (by linarith : 0 < C + 1)).mp hD
  linarith

/-! ## Between two steps -/

/-- One accepted step moves the window by at most `a - b` in all, for `a > b ≥ 0`. -/
theorem shock_step_dist_right {L j R : ℤ} {a b : ℝ} {lam : ℕ → ℝ} (hL : L ≤ j) (hR : j < R) (hab : b < a) (hb : 0 ≤ b)
    (n : ℕ) (hacc : Accepted L R lam (jump a b j) (n + 1)) :
    ∑ i ∈ Icc L R, |windowRun L R lam (jump a b j) (n + 1) i - windowRun L R lam (jump a b j) n i| ≤ a - b := by
  obtain ⟨l', c', eq'⟩ := shock_accepted hL hR hab hb (n + 1) hacc
  obtain ⟨l, c, eq⟩ := shock_accepted hL hR hab hb n hacc.pred
  have a0 := hb.trans_lt hab
  have h := run_shockCells (j := j) hb hab n l c
  have ba : |b| ≤ a := by rw [abs_of_nonneg hb]; exact hab.le
  rw [sum_window hL hR]
  have left : ∑ i ∈ Icc L j, |windowRun L R lam (jump a b j) (n + 1) i - windowRun L R lam (jump a b j) n i| = 0 := by
    refine sum_eq_zero fun i hi => ?_
    rw [mem_Icc] at hi
    rw [eq i hi.1 (by omega), eq' i hi.1 (by omega), run_left_eq (abs_of_pos a0).le ba a0 hb n l c i hi.2,
      run_left_eq (abs_of_pos a0).le ba a0 hb _ l' c' i hi.2, sub_self, abs_zero]
  rw [left, zero_add, sum_right]
  set w := fun i : ℕ => run lam (jump a b j) n (j + i) with hw
  have one : ∀ i ∈ range (R - j).toNat, |windowRun L R lam (jump a b j) (n + 1) (j + i + 1) -
      windowRun L R lam (jump a b j) n (j + i + 1)| ≤ w i - w (i + 1) := by
    intro i hi
    have hi := mem_range.mp hi
    have u := shock_update (l' n n.lt_succ_self) (c' n n.lt_succ_self) (hb.trans (h.low (i + 1))) (h.anti i) (h.high i)
    rw [eq _ (by omega) (by omega), eq' _ (by omega) (by omega),
      show j + (i : ℤ) + 1 = j + ((i + 1 : ℕ) : ℤ) by push_cast; ring, run_cell_succ hb hab n l c i]
    rw [abs_of_nonneg (by linarith [u.1])]
    linarith [u.2]
  refine (sum_le_sum one).trans ?_
  rw [sum_range_sub', h.first]
  linarith [h.low (R - j).toNat]

/-- One accepted step moves the window by at most `a - b` in all. -/
theorem shock_step_dist {L j R : ℤ} {a b : ℝ} {lam : ℕ → ℝ} (hL : L ≤ j) (hR : j < R) (hab : b < a)
    (hE : a ≤ 0 ∨ 0 ≤ b) (n : ℕ) (hacc : Accepted L R lam (jump a b j) (n + 1)) :
    ∑ i ∈ Icc L R, |windowRun L R lam (jump a b j) (n + 1) i - windowRun L R lam (jump a b j) n i| ≤ a - b := by
  rcases hE with h | h
  · have r := shock_step_dist_right (L := 2 * j + 1 - R) (R := 2 * j + 1 - L) (j := j) (a := -b) (b := -a) (by omega)
      (by omega) (by linarith) (by linarith) n (hacc.mirror (by omega))
    rw [sum_reflect (2 * j + 1)]
    refine (sum_congr rfl fun i _ => ?_).trans_le (r.trans_eq (by ring))
    rw [windowRun_jump_mirror (by omega), windowRun_jump_mirror (by omega), ← abs_neg]
    congr 1
    ring
  · exact shock_step_dist_right hL hR hab h n hacc

theorem l1Dist_shock_triangle {a b dx : ℝ} (hab : b ≤ a) (hdx : 0 < dx) (L j R : ℤ) (t : ℝ) (v v' : ℤ → ℝ) :
    l1Dist L j R dx (shock a b t) v ≤ l1Dist L j R dx (shock a b t) v' + dx * ∑ i ∈ Icc L R, |v' i - v i| := by
  unfold l1Dist
  rw [mul_sum, ← sum_add_distrib]
  refine sum_le_sum fun i _ => ?_
  have le : ((i : ℝ) - j - 1) * dx ≤ ((i : ℝ) - j) * dx := mul_le_mul_of_nonneg_right (by linarith) hdx.le
  have I := fun c => shock_integrable hab t c (((i : ℝ) - j - 1) * dx) (((i : ℝ) - j) * dx)
  have K : IntervalIntegrable (fun _ : ℝ => |v' i - v i|) volume (((i : ℝ) - j - 1) * dx) (((i : ℝ) - j) * dx) :=
    _root_.intervalIntegrable_const
  have h := integral_mono_on le (I (v i)) ((I (v' i)).add K) fun x _ => by
    have := abs_sub_le (v i) (v' i) (shock a b t x)
    rw [abs_sub_comm (v i) (v' i)] at this
    linarith
  rw [integral_add (I (v' i)) K, intervalIntegral.integral_const, smul_eq_mul] at h
  linarith

/-- **Theorem 2.** The values of step `n`, kept until the next step, stay within `(a - b) (√(M t dx) + dx)` of the shock
at every time `t` from step `n` to step `n + 1`. -/
theorem shock_rate_between {L j R : ℤ} {a b dx t : ℝ} {lam : ℕ → ℝ} (hL : L ≤ j) (hR : j < R) (hab : b < a)
    (hE : a ≤ 0 ∨ 0 ≤ b) (hdx : 0 < dx) (n : ℕ)
    (hacc : ∀ k < n + 1, 0 ≤ lam k ∧ ∀ i, L ≤ i → i ≤ R → lam k * |windowRun L R lam (jump a b j) k i| ≤ 1)
    (h1 : dx * ∑ k ∈ range n, lam k ≤ t) (h2 : t ≤ dx * ∑ k ∈ range (n + 1), lam k) :
    l1Dist L j R dx (shock a b t) (windowRun L R lam (jump a b j) n) ≤ (a - b) * (√(max |a| |b| * t * dx) + dx) := by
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
  have r := shock_rate hL hR hab hE hdx (n + 1) acc
  rw [es] at r
  have d := mul_le_mul_of_nonneg_left (shock_step_dist hL hR hab hE n acc) hdx.le
  rw [run n le_rfl] at d
  have tri := l1Dist_shock_triangle hab.le hdx L j R t (windowRun L R lam (jump a b j) n)
    (windowRun L R mu (jump a b j) (n + 1))
  linarith

/-! ## Fan and shock in one inequality -/

/-- The exact solution from one jump: the fan if `a < b`, the shock if not. -/
noncomputable def jumpSolution (a b t : ℝ) : ℝ → ℝ := if a < b then fan a b t else shock a b t

theorem jumpSolution_integrable (a b t c x y : ℝ) :
    IntervalIntegrable (fun x => |c - jumpSolution a b t x|) volume x y := by
  unfold jumpSolution
  split_ifs with h
  · exact l1Error_integrable h.le t c x y
  · exact shock_integrable (not_lt.mp h) t c x y

/-- **The combined rate.** From one jump `a ≠ b` with `a ≤ 0` or `b ≥ 0`, the window run stays within
`|a - b| √(M t_n dx)` of the exact solution, on every grid and at every step, if each used step was accepted. (For a
fan, `fan_rate` does not need `a ≤ 0` or `b ≥ 0`.) -/
theorem jump_rate {L j R : ℤ} {a b dx : ℝ} {lam : ℕ → ℝ} (hL : L ≤ j) (hR : j < R) (hab : a ≠ b) (hE : a ≤ 0 ∨ 0 ≤ b)
    (hdx : 0 < dx) (n : ℕ)
    (hacc : ∀ k < n, 0 ≤ lam k ∧ ∀ i, L ≤ i → i ≤ R → lam k * |windowRun L R lam (jump a b j) k i| ≤ 1) :
    l1Dist L j R dx (jumpSolution a b (dx * ∑ k ∈ range n, lam k)) (windowRun L R lam (jump a b j) n) ≤
      |a - b| * √(max |a| |b| * (dx * ∑ k ∈ range n, lam k) * dx) := by
  rcases lt_or_gt_of_ne hab with h | h
  · rw [jumpSolution, if_pos h, ← l1Error_eq_l1Dist, abs_sub_comm, abs_of_pos (sub_pos.mpr h)]
    exact fan_rate hL hR h hdx n hacc
  · rw [jumpSolution, if_neg h.not_gt, abs_of_pos (sub_pos.mpr h)]
    exact shock_rate hL hR h hE hdx n hacc

/-! ## An example -/

/-- The hypotheses can be met with three steps that move the cells: the jump from `2` to `1` on the cells 0, 1, 2, with
the ratios `1/2, 1/2, 1/4`. Unlike in `fan_rate_example`, no example can have `lam k * max |a| |b| > 1`: for these
shocks acceptance implies `lam k * max |a| |b| ≤ 1` (`shock_cfl`). -/
theorem shock_rate_example : ∃ lam : ℕ → ℝ,
    (∀ k < 3, 0 < lam k ∧ ∀ i : ℤ, 0 ≤ i → i ≤ 2 → lam k * |windowRun 0 2 lam (jump 2 1 0) k i| ≤ 1) ∧
      windowRun 0 2 lam (jump 2 1 0) 1 1 = 7 / 4 ∧ windowRun 0 2 lam (jump 2 1 0) 2 1 = 127 / 64 ∧
      windowRun 0 2 lam (jump 2 1 0) 2 2 = 97 / 64 ∧ windowRun 0 2 lam (jump 2 1 0) 3 1 = 65279 / 32768 ∧
      windowRun 0 2 lam (jump 2 1 0) 3 2 = 881 / 512 := by
  refine ⟨fun k => if k = 2 then 1 / 4 else 1 / 2, ?_, ?_, ?_, ?_, ?_, ?_⟩
  · intro k hk
    interval_cases k <;> refine ⟨by norm_num, fun i h0 h1 => ?_⟩ <;> interval_cases i <;>
      norm_num [windowRun, extend, step, update, jump, F_eq_max, max_def, min_def, abs_le]
  all_goals norm_num [windowRun, extend, step, update, jump, F_eq_max, max_def, min_def]

/-! ## Axioms -/

#print axioms shock_energy_step
#print axioms shock_cell_area
#print axioms shock_area_le
#print axioms l1Error_eq_l1Dist
#print axioms shock_integrable
#print axioms shock_rate
#print axioms shock_rate_between
#print axioms shock_limit
#print axioms jumpSolution_integrable
#print axioms jump_rate
#print axioms shock_rate_example

end BurgersGodunov
