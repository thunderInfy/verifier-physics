import Faces
import LeftCells
import LongStatement

/-!
# No CFL limit protects a run on a longer row of cells

Theorem 3 of research/milestone-sw/ROE_RUN.md: Theorems 1 and 2 on a row with `a` more cells on the left and `b` more
on the right. The cells are `0, ..., a + b + 1`, and cell `a` is the one that empties. At every face both Roe speeds
stay at most 0, so cell `a` runs as in `Faces.lean`. The CFL number is that of the whole row.
-/

namespace OneStep

/-- The velocity of a state, with its sign changed. -/
noncomputable def vel (U : State) : ℝ := -U.2 / U.1

/-- The set `K` of the note: positive depth, and fast to the left. -/
def Fast (U : State) : Prop := 0 < U.1 ∧ 9 / 5 + 2 * √U.1 ≤ vel U

theorem Fast.form {U : State} (h : Fast U) : ∃ r v, 0 < r ∧ 9 / 5 + 2 * r ≤ v ∧ U = (r ^ 2, -(r ^ 2 * v)) := by
  obtain ⟨x, m⟩ := U
  obtain ⟨h1, h2⟩ := h
  have h1 : 0 < x := h1
  refine ⟨√x, vel (x, m), Real.sqrt_pos.2 h1, h2, ?_⟩
  rw [Real.sq_sqrt h1.le, vel, Prod.mk.injEq]
  refine ⟨rfl, ?_⟩
  field_simp

theorem vel_form {r : ℝ} (v : ℝ) (hr : 0 < r) : vel (r ^ 2, -(r ^ 2 * v)) = v := by
  simp only [vel, neg_neg]
  field_simp

theorem speed_fast {U : State} (h : Fast U) : p.speedAt 1 U = vel U + √U.1 := by
  have : 0 < vel U := by linarith [h.2, Real.sqrt_nonneg U.1]
  obtain ⟨x, m⟩ := U
  rw [speed_eq, one_mul, ← abs_of_pos this, vel, neg_div, abs_neg]

theorem speed_right : p.speedAt 1 (1, 1 / 10) = 11 / 10 := by
  rw [speed_eq, one_mul, Real.sqrt_one, abs_of_pos (by norm_num)]
  norm_num

/-- The numerical flux between `U` and `V` is the flux of `V`. -/
def Upwind (U V : State) : Prop := p.numericalFlux.1.value (pairEnv 1 U V) = V.2 ∧
  p.numericalFlux.2.value (pairEnv 1 U V) = V.2 ^ 2 / V.1 + 1 * V.1 ^ 2 / 2

theorem upwind_self (U : State) : Upwind U U := flux_self 1 U.1 U.2

theorem upwind_fast {U V : State} (hU : Fast U) (hV : Fast V) : Upwind U V := by
  obtain ⟨r, v, hr, hv, rfl⟩ := hU.form
  obtain ⟨s, z, hs, hz, rfl⟩ := hV.form
  refine flux_upwind one_pos (by positivity) (by positivity) ?_
  have hb : cRoe 1 (r ^ 2) (s ^ 2) ^ 2 = (r ^ 2 + s ^ 2) / 2 := by
    rw [cRoe, Real.sq_sqrt (by positivity), one_mul]
  have h := fast_face hr hs hv hz (Real.sqrt_nonneg _) hb
  have e : uRoe (r ^ 2) (-(r ^ 2 * v)) (s ^ 2) (-(s ^ 2 * z)) = -((r * v + s * z) / (r + s)) := by
    rw [uRoe, Real.sqrt_sq hr.le, Real.sqrt_sq hs.le]
    field_simp
    ring
  have h' : cRoe 1 (r ^ 2) (s ^ 2) ≤ (r * v + s * z) / (r + s) := (le_div_iff₀ (by positivity)).2 h
  rw [e]
  linarith

/-- One step of a cell when both of its faces take the flux of the state on their right. -/
noncomputable def pull (lam : ℝ) (U V : State) : State := (U.1 - lam * (V.2 - U.2),
  U.2 - lam * (V.2 ^ 2 / V.1 + 1 * V.1 ^ 2 / 2 - (U.2 ^ 2 / U.1 + 1 * U.1 ^ 2 / 2)))

theorem update_pull {T U V : State} (h1 : Upwind T U) (h2 : Upwind U V) (lam : ℝ) :
    p.update 1 lam T U V = pull lam U V := by
  rw [Problem.update, h1.1, h1.2, h2.1, h2.2, pull]

/-- A fast cell with a fast neighbour stays fast, and its velocity stays below `B`. -/
theorem pull_fast {U V : State} {lam : ℝ} (hU : Fast U) (hV : Fast V) (hl : 0 < lam)
    (h1 : lam * p.speedAt 1 U ≤ 1 / 2) (h2 : lam * p.speedAt 1 V ≤ 1 / 2) : Fast (pull lam U V) ∧
      ∀ B, vel U ≤ B → 9 / 8 * vel V ≤ B → vel (pull lam U V) ≤ B := by
  rw [speed_fast hU] at h1
  rw [speed_fast hV] at h2
  obtain ⟨r, v, hr, hv, rfl⟩ := hU.form
  obtain ⟨s, z, hs, hz, rfl⟩ := hV.form
  rw [vel_form v hr] at h1 ⊢
  rw [vel_form z hs] at h2 ⊢
  simp only [Real.sqrt_sq hr.le] at h1
  simp only [Real.sqrt_sq hs.le] at h2
  have hz0 : 0 < z := by linarith
  have hlv : lam * v ≤ 1 / 2 := by linarith [mul_pos hl hr]
  obtain ⟨X, hX⟩ : ∃ X, X = r ^ 2 * (1 - lam * v) + lam * (s ^ 2 * z) := ⟨_, rfl⟩
  have hX0 : 0 < X := by
    have : 0 < 1 - lam * v := by linarith
    rw [hX]
    positivity
  obtain ⟨m, hm⟩ : ∃ m, m = r ^ 2 * v +
    lam * (s ^ 2 * z ^ 2 + (s ^ 2) ^ 2 / 2 - r ^ 2 * v ^ 2 - (r ^ 2) ^ 2 / 2) := ⟨_, rfl⟩
  have e : pull lam (r ^ 2, -(r ^ 2 * v)) (s ^ 2, -(s ^ 2 * z)) = (X, -m) := by
    rw [pull, hX, hm, Prod.mk.injEq]
    constructor
    · ring
    · field_simp
      ring
  rw [e]
  refine ⟨⟨hX0, ?_⟩, fun B hB hB' => ?_⟩
  · have := fast_step hr hs hv hz hl h1 h2 (Real.sqrt_pos.2 hX0) (by rw [Real.sq_sqrt hX0.le, hX])
    rw [Real.sq_sqrt hX0.le, ← hm] at this
    rw [vel, neg_neg, le_div_iff₀ hX0]
    exact this
  · have := fast_velocity (r := r) hs hz hl (by linarith) hB hB'
    rw [← hm, ← hX] at this
    rw [vel, neg_neg, div_le_iff₀ hX0]
    exact this

/-- What every state of a run has before cell `a` is empty. -/
structure Good (a : ℕ) (W : Row) : Prop where
  cell : Region (W a).1 (-(W a).2)
  fast : ∀ i ≤ a, Fast (W i)
  slow : ∀ i ≤ a, vel (W i) ≤ (9 / 8) ^ (a - i) * vel (W a)
  right : ∀ i, a < i → W i = (1, 1 / 10)

theorem good_start (a : ℕ) : Good a (rowStart a) := by
  have left : ∀ i ≤ a, rowStart a i = (1 / 4, -7 / 10) := fun i hi => if_pos hi
  have ev : vel (1 / 4, -7 / 10) = 14 / 5 := by norm_num [vel]
  refine ⟨?_, fun i hi => ?_, fun i hi => ?_, fun i hi => if_neg (by omega)⟩
  · rw [left a le_rfl]
    convert region_start using 1
    norm_num
  · rw [left i hi]
    refine ⟨by norm_num, ?_⟩
    rw [ev]
    linarith [region_start.root.2.1]
  · rw [left i hi, left a le_rfl, ev]
    linarith [one_le_pow₀ (by norm_num : (1 : ℝ) ≤ 9 / 8) (n := a - i)]

namespace Good
variable {a : ℕ} {W : Row} (h : Good a W)
include h

theorem depth_pos (i : ℕ) : 0 < (W i).1 := by
  rcases le_or_gt i a with hi | hi
  · exact (h.fast i hi).1
  · rw [h.right i hi]
    exact one_pos

/-- At every face the flux is that of the state on the right. -/
theorem left_face (i : ℕ) : Upwind (leftOf W i) (W i) := by
  rcases le_or_gt i a with hi | hi
  · exact upwind_fast (h.fast _ ((Nat.sub_le i 1).trans hi)) (h.fast i hi)
  · rw [leftOf, h.right i hi]
    rcases (Nat.le_sub_one_of_lt hi).eq_or_lt with e | hi'
    · have := middle_face h.cell
      rw [neg_neg] at this
      rw [← e]
      exact flux_upwind one_pos h.cell.1 one_pos this
    · rw [h.right _ hi']
      exact upwind_self _

theorem right_face (b i : ℕ) : Upwind (W i) (rightOf (a + b + 2) W i) := by
  rcases le_or_gt i a with hi | hi
  · have := h.left_face (i + 1)
    rwa [rightOf, min_eq_left (by omega)]
  · rw [rightOf, h.right i hi, h.right _ (by omega)]
    exact upwind_self _

theorem step_eq (b i : ℕ) (lam : ℝ) :
    p.rowStep 1 (a + b + 2) lam W i = pull lam (W i) (rightOf (a + b + 2) W i) :=
  update_pull (h.left_face i) (h.right_face b i) lam

/-- Cell `a` runs as in the row of two cells. -/
theorem step_cell (b : ℕ) (lam : ℝ) : p.rowStep 1 (a + b + 2) lam W a =
    ((W a).1 - lam * (-(W a).2 + 1 / 10),
      -(-(W a).2 - lam * ((-(W a).2) ^ 2 / (W a).1 + (W a).1 ^ 2 / 2 - 51 / 100))) := by
  rw [h.step_eq, rightOf, min_eq_left (by omega), h.right _ a.lt_succ_self, pull, Prod.mk.injEq]
  constructor <;> ring

theorem step_right (b : ℕ) (lam : ℝ) {i : ℕ} (hi : a < i) : p.rowStep 1 (a + b + 2) lam W i = (1, 1 / 10) := by
  rw [h.step_eq, rightOf, h.right i hi, h.right _ (by omega), pull]
  simp

/-- Every speed of the row is at most a fixed multiple of the velocity of cell `a`. -/
theorem speed_le (i : ℕ) : p.speedAt 1 (W i) ≤ 3 / 2 * (9 / 8) ^ a * vel (W a) := by
  have hv : 8 / 5 < vel (W a) := h.cell.velocity_gt
  rcases le_or_gt i a with hi | hi
  · have h1 := (h.fast i hi).2
    have h2 : (9 / 8 : ℝ) ^ (a - i) ≤ (9 / 8) ^ a := pow_le_pow_right₀ (by norm_num) (Nat.sub_le a i)
    have h3 := mul_le_mul_of_nonneg_right h2 (by linarith : 0 ≤ vel (W a))
    rw [speed_fast (h.fast i hi)]
    linarith [h.slow i hi]
  · have h1 := mul_le_mul_of_nonneg_right (one_le_pow₀ (by norm_num : (1 : ℝ) ≤ 9 / 8) (n := a))
      (by linarith : 0 ≤ vel (W a))
    rw [h.right i hi, speed_right]
    linarith

/-- One step keeps all of this while the depth of cell `a` is positive. -/
theorem next (b : ℕ) {lam : ℝ} (hl : 0 < lam) (hcfl : ∀ i < a + b + 2, lam * p.speedAt 1 (W i) ≤ 1 / 2)
    (hx : 0 < (p.rowStep 1 (a + b + 2) lam W a).1) : Good a (p.rowStep 1 (a + b + 2) lam W) := by
  have hc := h.cell
  have hcfl_a := hcfl a (by omega)
  rw [speed_fast (h.fast a le_rfl)] at hcfl_a
  have cell' : Region (p.rowStep 1 (a + b + 2) lam W a).1 (-(p.rowStep 1 (a + b + 2) lam W a).2) := by
    rw [h.step_cell] at hx ⊢
    rw [neg_neg]
    exact hc.next hl hcfl_a hx
  -- cell `a` gets faster
  have grow : vel (W a) ≤ vel (p.rowStep 1 (a + b + 2) lam W a) := by
    rw [h.step_cell] at hx ⊢
    have hx0 := hc.1
    have hp0 := hc.p_pos
    have hx4 := hc.2.1
    simp only [vel, neg_neg] at hx ⊢
    generalize (W a).1 = x at *
    generalize -(W a).2 = m at *
    rw [div_le_div_iff₀ hx0 hx]
    have e : (m - lam * (m ^ 2 / x + x ^ 2 / 2 - 51 / 100)) * x - m * (x - lam * (m + 1 / 10)) =
        lam * (m / 10 + x * (51 / 100 - x ^ 2 / 2)) := by
      field_simp
      ring
    have h1 : 0 < 51 / 100 - x ^ 2 / 2 := by linarith [mul_le_mul hx4 hx4 hx0.le (by norm_num)]
    have h2 : 0 < lam * (m / 10 + x * (51 / 100 - x ^ 2 / 2)) := by positivity
    linarith
  have left : ∀ i < a, Fast (p.rowStep 1 (a + b + 2) lam W i) ∧
      vel (p.rowStep 1 (a + b + 2) lam W i) ≤ (9 / 8) ^ (a - i) * vel (W a) := by
    intro i hi
    obtain ⟨h1, h2⟩ := pull_fast (h.fast i hi.le) (h.fast (i + 1) hi) hl (hcfl i (by omega)) (hcfl (i + 1) (by omega))
    rw [h.step_eq, rightOf, min_eq_left (by omega)]
    refine ⟨h1, h2 _ (h.slow i hi.le) ?_⟩
    have h3 := h.slow (i + 1) hi
    rw [show a - i = a - (i + 1) + 1 by omega, pow_succ]
    linarith
  refine ⟨cell', fun i hi => ?_, fun i hi => ?_, fun i hi => h.step_right b lam hi⟩ <;>
    rcases hi.eq_or_lt with rfl | hi
  · refine ⟨hx, le_trans ?_ grow⟩
    have : √(p.rowStep 1 (i + b + 2) lam W i).1 ≤ √(W i).1 := by
      refine Real.sqrt_le_sqrt ?_
      rw [h.step_cell]
      have := mul_pos hl (by linarith [hc.p_pos] : 0 < -(W i).2 + 1 / 10)
      change (W i).1 - lam * (-(W i).2 + 1 / 10) ≤ (W i).1
      linarith
    linarith [(h.fast i le_rfl).2]
  · exact (left i hi).1
  · simp
  · exact (left i hi).2.trans (mul_le_mul_of_nonneg_left grow (by positivity))

theorem definedRow (b : ℕ) : p.DefinedRow 1 (a + b + 2) W := fun _ _ =>
  ⟨defined_cell (h.depth_pos _) one_pos, defined_cell (h.depth_pos _) one_pos, defined_cell (h.depth_pos _) one_pos,
    defined_pair (h.depth_pos _) (h.depth_pos _) one_pos, defined_pair (h.depth_pos _) (h.depth_pos _) one_pos⟩

end Good

/-- A run stays good as long as cell `a` has a positive depth and the CFL numbers are at most `1 / 2`. -/
theorem good_run {a b : ℕ} {lam : ℕ → ℝ} {k : ℕ}
    (hc : ∀ j < k, 0 < lam j ∧ ∀ i < a + b + 2,
      lam j * p.speedAt 1 (p.rowRun 1 (a + b + 2) lam (rowStart a) j i) ≤ 1 / 2)
    (hd : ∀ j ≤ k, 0 < (p.rowRun 1 (a + b + 2) lam (rowStart a) j a).1) :
    Good a (p.rowRun 1 (a + b + 2) lam (rowStart a) k) := by
  induction k with
  | zero => exact good_start a
  | succ k ih =>
    have h := ih (fun j hj => hc j (by omega)) (fun j hj => hd j (by omega))
    exact h.next b (hc k (by omega)).1 (hc k (by omega)).2 (hd (k + 1) le_rfl)

/-- **Theorem 2 on a longer row**: any run from our start empties cell `a`, if every step has a CFL number in
`(0, 1 / 2]` on its own input, and at least `c > 0` from step `N` on. The CFL number is `lam k` times the largest speed
of the row, so it is at least `c` when that holds for one cell. -/
theorem long_run_ends {a b : ℕ} {lam : ℕ → ℝ} {c : ℝ} {N : ℕ} (hc : 0 < c)
    (h : ∀ k, (∀ j ≤ k, 0 < (p.rowRun 1 (a + b + 2) lam (rowStart a) j a).1) → 0 < lam k ∧
      (∀ i < a + b + 2, lam k * p.speedAt 1 (p.rowRun 1 (a + b + 2) lam (rowStart a) k i) ≤ 1 / 2) ∧
      (N ≤ k → ∃ i < a + b + 2, c ≤ lam k * p.speedAt 1 (p.rowRun 1 (a + b + 2) lam (rowStart a) k i))) :
    ∃ k, (p.rowRun 1 (a + b + 2) lam (rowStart a) k a).1 ≤ 0 := by
  by_contra hn
  simp only [not_exists, not_le] at hn
  have H := fun k => h k fun j _ => hn j
  have good := fun k => good_run (k := k) (fun j _ => ⟨(H j).1, (H j).2.1⟩) fun j _ => hn j
  have next := fun k => (good k).step_cell b (lam k)
  have speed := fun k => speed_fast ((good k).fast a le_rfl)
  have hD : (0 : ℝ) < 3 / 2 * (9 / 8) ^ a := by positivity
  obtain ⟨k, hk⟩ := recurrence_ends (x := fun k => (p.rowRun 1 (a + b + 2) lam (rowStart a) k a).1)
    (p := fun k => -(p.rowRun 1 (a + b + 2) lam (rowStart a) k a).2) (lam := lam) (N := N)
    (c := c / (3 / 2 * (9 / 8) ^ a)) (good 0).cell (fun k => (H k).1) (fun k => congrArg Prod.fst (next k))
    (fun k _ => neg_eq_iff_eq_neg.2 (congrArg Prod.snd (next k)))
    (fun k => by have := (H k).2.1 a (by omega); rwa [speed k] at this) (div_pos hc hD) (fun k hk => by
      obtain ⟨i, -, hi⟩ := (H k).2.2 hk
      have h1 := hi.trans (mul_le_mul_of_nonneg_left ((good k).speed_le i) (H k).1.le)
      rw [div_le_iff₀ hD]
      refine h1.trans ?_
      have h2 := mul_nonneg (mul_nonneg (H k).1.le (good k).cell.root.1.le) hD.le
      rw [vel]
      linarith)
  exact absurd hk (not_le.2 (hn k))

/-- The first `k` steps of a run depend only on the first `k` step sizes. -/
theorem rowRun_congr {n k : ℕ} {lam lam' : ℕ → ℝ} (W : Row) (h : ∀ j < k, lam j = lam' j) :
    p.rowRun 1 n lam W k = p.rowRun 1 n lam' W k := by
  induction k with
  | zero => rfl
  | succ k ih => rw [Problem.rowRun, Problem.rowRun, ih fun j hj => h j (by omega), h k (by omega)]

/-- The run from our start whose step from `W` is `c / S W`. -/
noncomputable def follow (n a : ℕ) (c : ℝ) (S : Row → ℝ) : ℕ → Row
  | 0 => rowStart a
  | k + 1 => p.rowStep 1 n (c / S (follow n a c S k)) (follow n a c S k)

theorem follow_eq (n a : ℕ) (c : ℝ) (S : Row → ℝ) (k : ℕ) :
    p.rowRun 1 n (fun j => c / S (follow n a c S j)) (rowStart a) k = follow n a c S k := by
  induction k with
  | zero => rfl
  | succ k ih => rw [Problem.rowRun, ih, follow]

/-- The start is wet at every face. -/
theorem pair_start (a : ℕ) {i j : ℕ} (hij : i ≤ j) : p.Pair 1 (rowStart a i) (rowStart a j) := by
  have e : √(1 / 4 : ℝ) = 1 / 2 := by
    rw [Real.sqrt_eq_iff_mul_self_eq (by norm_num) (by norm_num)]
    norm_num
  unfold rowStart
  split_ifs with h1 h2 h2
  · simp only [pair_iff, one_mul, e]
    norm_num
  · simp only [pair_iff, one_mul, Real.sqrt_one, e]
    norm_num
  · omega
  · simp only [pair_iff, one_mul, Real.sqrt_one]
    norm_num

/-- **No CFL limit protects a whole run on a longer row** of `a + b + 2` cells: `a + 1` cells hold the state on the left
and `b + 1` cells the one on the right. Every step has a CFL number of at most `C` in every cell of its own input, every
input has positive depths and is defined, and the last step makes the depth of cell `a` negative. -/
theorem no_cfl_limit_on_a_row : ∃ p : Problem, readProblem bytes = some p ∧ ∀ a b : ℕ,
    p.PositiveRow 1 (a + b + 2) (rowStart a) ∧ p.DefinedRow 1 (a + b + 2) (rowStart a) ∧
    p.PairRow 1 (a + b + 2) (rowStart a) ∧
    ∀ C : ℝ, 0 < C → ∃ (n : ℕ) (lam : ℕ → ℝ),
      (∀ k ≤ n, 0 < lam k ∧
        (∀ i < a + b + 2, lam k * p.speedAt 1 (p.rowRun 1 (a + b + 2) lam (rowStart a) k i) ≤ C ∧
          0 < (p.rowRun 1 (a + b + 2) lam (rowStart a) k i).1) ∧
        p.DefinedRow 1 (a + b + 2) (p.rowRun 1 (a + b + 2) lam (rowStart a) k)) ∧
      (p.rowRun 1 (a + b + 2) lam (rowStart a) (n + 1) a).1 < 0 := by
  refine ⟨p, reads, fun a b => ⟨fun i _ => (positive_iff _ _ _).2 ⟨(good_start a).depth_pos i, one_pos⟩,
    (good_start a).definedRow b, fun i hi => ⟨pair_start a (Nat.sub_le i 1), pair_start a (by omega)⟩, ?_⟩⟩
  intro C hC
  -- half of the allowed CFL number; the last step takes all of it
  obtain ⟨c, hc, hc2, hcC⟩ : ∃ c : ℝ, 0 < c ∧ c ≤ 1 / 2 ∧ 2 * c ≤ C :=
    ⟨min C (1 / 2) / 2, by positivity, by linarith [min_le_right C (1 / 2)], by linarith [min_le_left C (1 / 2)]⟩
  -- the largest speed of a row
  have largest : ∀ W : Row, ∃ s, (∀ i < a + b + 2, p.speedAt 1 (W i) ≤ s) ∧
      ∃ i < a + b + 2, p.speedAt 1 (W i) = s := by
    intro W
    obtain ⟨i, hi, h⟩ := Finset.exists_max_image (Finset.range (a + b + 2)) (fun i => p.speedAt 1 (W i))
      ⟨0, Finset.mem_range.2 (by omega)⟩
    exact ⟨_, fun j hj => h j (Finset.mem_range.2 hj), i, Finset.mem_range.1 hi, rfl⟩
  choose S hS hS' using largest
  obtain ⟨mu, hmu⟩ : ∃ mu : ℕ → ℝ, mu = fun k => c / S (follow (a + b + 2) a c S k) := ⟨_, rfl⟩
  obtain ⟨w, hw⟩ : ∃ w : ℕ → Row, w = p.rowRun 1 (a + b + 2) mu (rowStart a) := ⟨_, rfl⟩
  have mu_eq : ∀ k, mu k = c / S (w k) := fun k => by rw [hw, hmu, follow_eq]
  -- a step from a state where cell `a` is not empty has CFL number `c`
  have spec : ∀ k, 0 < (w k a).1 → 0 < mu k ∧ mu k * S (w k) = c := by
    intro k hk
    have h1 : 0 < p.speedAt 1 (w k a) := by
      rw [show w k a = ((w k a).1, (w k a).2) from rfl, speed_eq, one_mul]
      exact add_pos_of_nonneg_of_pos (abs_nonneg _) (Real.sqrt_pos.2 hk)
    have h2 := h1.trans_le (hS (w k) a (by omega))
    rw [mu_eq]
    exact ⟨div_pos hc h2, div_mul_cancel₀ _ h2.ne'⟩
  have cfl : ∀ k, 0 < (w k a).1 → ∀ i < a + b + 2, mu k * p.speedAt 1 (w k i) ≤ c := fun k hk i hi =>
    (mul_le_mul_of_nonneg_left (hS (w k) i hi) (spec k hk).1.le).trans (spec k hk).2.le
  have ends : ∃ k, (w k a).1 ≤ 0 := by
    rw [hw] at spec cfl ⊢
    refine long_run_ends (N := 0) hc fun k hk => ⟨(spec k (hk k le_rfl)).1,
      fun i hi => (cfl k (hk k le_rfl) i hi).trans hc2, fun _ => ?_⟩
    obtain ⟨i, hi, e⟩ := hS' (p.rowRun 1 (a + b + 2) mu (rowStart a) k)
    exact ⟨i, hi, by rw [e, (spec k (hk k le_rfl)).2]⟩
  -- the step that empties cell `a`
  classical
  obtain ⟨n, hn, last⟩ : ∃ n, (∀ k ≤ n, 0 < (w k a).1) ∧ (w (n + 1) a).1 ≤ 0 := by
    obtain ⟨n, e⟩ : ∃ n, Nat.find ends = n + 1 := by
      refine Nat.exists_eq_succ_of_ne_zero fun h0 => ?_
      have := Nat.find_spec ends
      rw [h0, hw] at this
      exact absurd this (not_le.2 ((good_start a).depth_pos a))
    refine ⟨n, fun k hk => not_le.1 (Nat.find_min ends (by omega)), ?_⟩
    rw [← e]
    exact Nat.find_spec ends
  have good : ∀ k ≤ n, Good a (w k) := by
    intro k hk
    rw [hw] at spec cfl hn ⊢
    exact good_run (fun j hj => ⟨(spec j (hn j (by omega))).1, fun i hi => (cfl j (hn j (by omega)) i hi).trans hc2⟩)
      fun j hj => hn j (hj.trans hk)
  obtain ⟨lam, hlam⟩ : ∃ lam : ℕ → ℝ, lam = fun k => if k = n then 2 * mu n else mu k := ⟨_, rfl⟩
  have lam_n : lam n = 2 * mu n := by simp [hlam]
  have run : ∀ k ≤ n, p.rowRun 1 (a + b + 2) lam (rowStart a) k = w k := fun k hk => by
    rw [hw]
    exact rowRun_congr _ fun j hj => by simp [hlam, (hj.trans_le hk).ne]
  refine ⟨n, lam, fun k hk => ?_, ?_⟩
  · have h1 := (spec k (hn k hk)).1
    have h2 : 0 < lam k ∧ lam k ≤ 2 * mu k := by
      rcases hk.eq_or_lt with rfl | hk
      · rw [lam_n]
        exact ⟨by linarith, le_rfl⟩
      · have : lam k = mu k := by simp [hlam, hk.ne]
        rw [this]
        exact ⟨h1, by linarith⟩
    rw [run k hk]
    refine ⟨h2.1, fun i hi => ⟨?_, (good k hk).depth_pos i⟩, (good k hk).definedRow b⟩
    have h3 : 0 ≤ p.speedAt 1 (w k i) := by
      rw [show w k i = ((w k i).1, (w k i).2) from rfl, speed_eq]
      positivity
    linarith [mul_le_mul_of_nonneg_right h2.2 h3, cfl k (hn k hk) i hi]
  · have h := good n le_rfl
    have h1 := (spec n (hn n le_rfl)).1
    have e : w (n + 1) = p.rowStep 1 (a + b + 2) (mu n) (w n) := by rw [hw, Problem.rowRun]
    rw [e, h.step_cell] at last
    rw [Problem.rowRun, run n le_rfl, h.step_cell, lam_n]
    have last : (w n a).1 - mu n * (-(w n a).2 + 1 / 10) ≤ 0 := last
    change (w n a).1 - 2 * mu n * (-(w n a).2 + 1 / 10) < 0
    linarith [mul_pos h1 (by linarith [h.cell.p_pos] : 0 < -(w n a).2 + 1 / 10)]

#print axioms long_run_ends
#print axioms no_cfl_limit_on_a_row
end OneStep
