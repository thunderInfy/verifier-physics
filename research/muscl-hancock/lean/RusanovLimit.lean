import Mathlib.Data.Real.Basic
import Mathlib.Order.Interval.Set.Basic
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
# MUSCL-Hancock with the Rusanov flux on Burgers: the step limit

The definitions copy section 1 of research/muscl-hancock/RUSANOV_LIMIT.md. `halfSlope`, `rightFace`, `leftFace`, `step` and
`StaysInRange` are the same text as in GodunovLimit.lean; only `flux` differs. They are over any ordered field, so the
same definition is run on rationals (against blind/scheme.py) and reasoned about on reals.

The safe direction follows `flux_A.proof` in research/muscl-hancock/blind/answer.json; "step n" below is its numbered
step n. The failing data are those of section 2 of RUSANOV_LIMIT.md, not of step 14.
Check it with `lake env lean` from lean/. There is no lakefile entry: this file is not part of the PhysVerify library,
so it does not move the Lean key. The output is in RusanovLimit.check.txt.
-/

namespace MusclHancockRusanov

section Scheme
variable {K : Type*} [Field K] [LinearOrder K]

/-- Half slope `h` of the cell with value `w`, left neighbour `v`, right neighbour `u`: zero unless the two differences
have the same strict sign; otherwise that sign times half the least of `theta |w - v|`, `theta |u - w|`, `|u - v| / 2`. -/
def halfSlope (theta v w u : K) : K :=
  if 0 < w - v ∧ 0 < u - w then
    min (min (theta * (w - v)) (theta * (u - w))) ((u - v) / 2) / 2
  else if w - v < 0 ∧ u - w < 0 then
    -(min (min (theta * (v - w)) (theta * (w - u))) ((v - u) / 2) / 2)
  else 0

/-- Value at the right face of the cell, after the half step. -/
def rightFace (theta lam v w u : K) : K := w + halfSlope theta v w u * (1 - lam * w)

/-- Value at the left face of the cell, after the half step. -/
def leftFace (theta lam v w u : K) : K := w - halfSlope theta v w u * (1 + lam * w)

/-- Rusanov (local Lax-Friedrichs) flux of `u_t + (u^2/2)_x = 0`; `a` is the value left of the face, `b` the value right
of it. The wave speed is the larger absolute value of these two face values, taken after the half step, not of the cell
values. -/
def flux (a b : K) : K := (a ^ 2 + b ^ 2) / 4 - max |a| |b| * (b - a) / 2

/-- New value of the middle cell `w` of the stencil `a, v, w, u, z`. -/
def step (theta lam a v w u z : K) : K :=
  w - lam * (flux (rightFace theta lam v w u) (leftFace theta lam w u z)
           - flux (rightFace theta lam a v w) (leftFace theta lam v w u))

end Scheme

/-- At this `theta` and `lam`, every stencil with values in `[-1, 1]` keeps the new value between its own least and
greatest value. -/
def StaysInRange (theta lam : ℝ) : Prop :=
  ∀ a v w u z : ℝ, |a| ≤ 1 → |v| ≤ 1 → |w| ≤ 1 → |u| ≤ 1 → |z| ≤ 1 →
    min a (min v (min w (min u z))) ≤ step theta lam a v w u z ∧
    step theta lam a v w u z ≤ max a (max v (max w (max u z)))

/-- The exact step limit. At `theta = 2` it says that no positive step keeps the range. -/
def ExactLimit : Prop :=
  ∀ theta : ℝ, 1 ≤ theta → theta ≤ 2 →
    ∀ lam : ℝ, 0 < lam → (StaysInRange theta lam ↔ lam ≤ 2 / theta - 1)

/-! ## Mirror and scaling (steps 2 and 3) -/

theorem halfSlope_mirror (theta v w u : ℝ) : halfSlope theta (-u) (-w) (-v) = halfSlope theta v w u := by
  have e1 : -w - -u = u - w := by ring
  have e2 : -v - -w = w - v := by ring
  have e3 : -v - -u = u - v := by ring
  have e4 : -u - -w = w - u := by ring
  have e5 : -w - -v = v - w := by ring
  have e6 : -u - -v = v - u := by ring
  simp only [halfSlope, e1, e2, e3, e4, e5, e6, and_comm (a := 0 < u - w), and_comm (a := u - w < 0),
    min_comm (theta * (u - w)), min_comm (theta * (w - u))]

theorem flux_mirror (a b : ℝ) : flux (-b) (-a) = flux a b := by
  rw [flux, flux, abs_neg, abs_neg, max_comm]; ring

theorem step_mirror (theta lam a v w u z : ℝ) :
    step theta lam (-z) (-u) (-w) (-v) (-a) = -step theta lam a v w u z := by
  have hr : ∀ p q r : ℝ, rightFace theta lam (-r) (-q) (-p) = -leftFace theta lam p q r := by
    intro p q r; rw [rightFace, leftFace, halfSlope_mirror]; ring
  have hl : ∀ p q r : ℝ, leftFace theta lam (-r) (-q) (-p) = -rightFace theta lam p q r := by
    intro p q r; rw [rightFace, leftFace, halfSlope_mirror]; ring
  rw [step, step, hr, hr, hl, hl, flux_mirror, flux_mirror]; ring

theorem halfSlope_scale {c : ℝ} (hc : 0 < c) (theta v w u : ℝ) :
    halfSlope theta (c * v) (c * w) (c * u) = c * halfSlope theta v w u := by
  have e : ∀ p q : ℝ, c * p - c * q = c * (p - q) := fun p q => by ring
  have e1 : ∀ p : ℝ, theta * (c * p) = c * (theta * p) := fun p => by ring
  have e2 : ∀ p : ℝ, c * p / 2 = c * (p / 2) := fun p => by ring
  have hpos : ∀ p : ℝ, 0 < c * p ↔ 0 < p := fun p => mul_pos_iff_of_pos_left hc
  have hneg : ∀ p : ℝ, c * p < 0 ↔ p < 0 := fun p => by
    rw [← not_le, ← not_le, mul_nonneg_iff_of_pos_left hc]
  simp only [halfSlope, e, e1, e2, hpos, hneg, ← mul_min_of_nonneg _ _ hc.le]
  split_ifs <;> ring

theorem flux_scale {c : ℝ} (hc : 0 < c) (a b : ℝ) : flux (c * a) (c * b) = c ^ 2 * flux a b := by
  rw [flux, flux, abs_mul, abs_mul, abs_of_pos hc, ← mul_max_of_nonneg _ _ hc.le]; ring

/-- Step 2: on the data times `lam` the scheme runs with the step ratio 1. -/
theorem step_scale {lam : ℝ} (hl : 0 < lam) (theta a v w u z : ℝ) :
    step theta 1 (lam * a) (lam * v) (lam * w) (lam * u) (lam * z) = lam * step theta lam a v w u z := by
  have hr : ∀ p q r : ℝ, rightFace theta 1 (lam * p) (lam * q) (lam * r) = lam * rightFace theta lam p q r := by
    intro p q r; rw [rightFace, rightFace, halfSlope_scale hl]; ring
  have hf : ∀ p q r : ℝ, leftFace theta 1 (lam * p) (lam * q) (lam * r) = lam * leftFace theta lam p q r := by
    intro p q r; rw [leftFace, leftFace, halfSlope_scale hl]; ring
  rw [step, step, hr, hr, hf, hf, flux_scale hl, flux_scale hl]; ring

/-! ## Flux monotonicity (step 4, without derivatives) -/

/-- The flux when the speed is `a`, `-a`, `b` or `-b`. -/
theorem flux_left {a b : ℝ} (h : |b| ≤ a) : flux a b = (a ^ 2 + b ^ 2) / 4 - a * (b - a) / 2 := by
  rw [flux, abs_of_nonneg ((abs_nonneg b).trans h), max_eq_left h]

theorem flux_left_neg {a b : ℝ} (h : |b| ≤ -a) : flux a b = (a ^ 2 + b ^ 2) / 4 - -a * (b - a) / 2 := by
  rw [flux, abs_of_nonpos (by linarith [abs_nonneg b]), max_eq_left h]

theorem flux_right {a b : ℝ} (h : |a| ≤ b) : flux a b = (a ^ 2 + b ^ 2) / 4 - b * (b - a) / 2 := by
  rw [flux, abs_of_nonneg ((abs_nonneg a).trans h), max_eq_right h]

theorem flux_right_neg {a b : ℝ} (h : |a| ≤ -b) : flux a b = (a ^ 2 + b ^ 2) / 4 - -b * (b - a) / 2 := by
  rw [flux, abs_of_nonpos (by linarith [abs_nonneg a] : b ≤ 0), max_eq_right h]

/-- Step 4, first argument, where the speed is `|b|` at both ends. -/
theorem flux_mono_mid {a a' b : ℝ} (h : a ≤ a') (ha : |a| ≤ |b|) (ha' : |a'| ≤ |b|) : flux a b ≤ flux a' b := by
  rw [flux, flux, max_eq_right ha, max_eq_right ha']
  linarith [mul_nonneg (by linarith : 0 ≤ a' - a) (by linarith [neg_abs_le a] : 0 ≤ a + a' + 2 * |b|)]

/-- Where `a` and `a'` are at least `|b|`. -/
theorem flux_mono_high {a a' b : ℝ} (h : a ≤ a') (ha : |b| ≤ a) : flux a b ≤ flux a' b := by
  rw [flux_left ha, flux_left (ha.trans h)]
  linarith [mul_nonneg (by linarith : 0 ≤ a' - a) (by linarith [le_abs_self b, abs_nonneg b] : 0 ≤ 3 * (a + a') - 2 * b)]

/-- Where `a` and `a'` are at most `-|b|`. -/
theorem flux_mono_low {a a' b : ℝ} (h : a ≤ a') (ha' : |b| ≤ -a') : flux a b ≤ flux a' b := by
  rw [flux_left_neg (by linarith), flux_left_neg ha']
  linarith [mul_nonneg (by linarith : 0 ≤ a' - a) (by linarith [neg_abs_le b] : 0 ≤ 2 * b - (a + a'))]

theorem flux_mono_above {a a' b : ℝ} (h : a ≤ a') (ha : -|b| ≤ a) : flux a b ≤ flux a' b := by
  have hb := abs_nonneg b
  have eb : |(|b|)| = |b| := abs_abs b
  rcases le_total a |b| with h1 | h1
  · rcases le_total a' |b| with h2 | h2
    · exact flux_mono_mid h (abs_le.2 ⟨ha, h1⟩) (abs_le.2 ⟨ha.trans h, h2⟩)
    · exact (flux_mono_mid h1 (abs_le.2 ⟨ha, h1⟩) eb.le).trans (flux_mono_high h2 le_rfl)
  · exact flux_mono_high h h1

/-- Step 4, first argument: the three regions of step 4 joined at `-|b|` and `|b|`. -/
theorem flux_mono_left {a a' : ℝ} (b : ℝ) (h : a ≤ a') : flux a b ≤ flux a' b := by
  rcases le_total (-|b|) a with h1 | h1
  · exact flux_mono_above h h1
  · rcases le_total (-|b|) a' with h2 | h2
    · exact (flux_mono_low h1 (by rw [neg_neg])).trans (flux_mono_above h2 le_rfl)
    · exact flux_mono_low h (by linarith)

/-- Step 4, second argument, by reflection. -/
theorem flux_anti_right {b b' : ℝ} (a : ℝ) (h : b ≤ b') : flux a b' ≤ flux a b := by
  rw [← flux_mirror a b', ← flux_mirror a b]
  exact flux_mono_left _ (neg_le_neg h)

/-! ## At or below the limit: the inequalities on real numbers (steps 6 to 13), at step ratio 1

`M` is an upper bound of the middle three values and `w` is the middle one. -/

/-- Step 6. -/
theorem zero_slope {w M : ℝ} (hw : -1 ≤ w) (hwM : w ≤ M) (hM : M ≤ 1) : flux M w - flux w M ≤ M - w := by
  have e : flux M w - flux w M = max |M| |w| * (M - w) := by
    rw [flux, flux, max_comm |w| |M|]; ring
  rw [e]
  exact mul_le_of_le_one_left (by linarith)
    (max_le (abs_le.2 ⟨by linarith, hM⟩) (abs_le.2 ⟨hw, by linarith⟩))

/-- Steps 7 to 9: positive slope. `p` is the distance from `w` to its left face. -/
theorem pos_slope {w M p : ℝ} (hw : -1 ≤ w) (hwM : w ≤ M) (hM : M ≤ 1) (hp0 : 0 ≤ p) (hpd : p ≤ M - w)
    (hpw : w ≤ 0 → p ≤ (1 + w) * (M - w)) (hp1 : w ≤ 0 → p ≤ 1 + w) : flux w (w - p) - flux w M ≤ M - w := by
  have hd0 : 0 ≤ M - w := by linarith
  rcases le_total 0 w with h | h
  · -- step 9 with `n = 0`
    have hG : flux w M = (w ^ 2 + M ^ 2) / 4 - M * (M - w) / 2 := flux_right (by rwa [abs_of_nonneg h])
    have hp := mul_le_mul hpd hpd hp0 hd0
    have hd : (M - w) * (M - w) ≤ 1 * (M - w) := mul_le_mul_of_nonneg_right (by linarith) hd0
    rcases le_or_gt |w - p| w with h1 | h1
    · rw [flux_left h1, hG]
      linarith
    · have h2 : w ≤ p - w := by
        rcases abs_cases (w - p) with ⟨e, -⟩ | ⟨e, -⟩ <;> rw [e] at h1 <;> linarith
      rw [flux_right_neg (by rw [abs_of_nonneg h]; linarith), hG]
      linarith [mul_nonneg h hp0]
  · have hp := hpw h
    have hq := hp1 h
    have hn : 0 ≤ 1 + w := by linarith
    -- step 7, last line
    have hE : p * (-w + 3 * p / 4) ≤ (1 + w) * (M - w) * ((3 - w) / 4) :=
      mul_le_mul hp (by linarith) (by linarith) (mul_nonneg hn hd0)
    rw [flux_right_neg (by rw [abs_of_nonpos h]; linarith)]
    rcases le_total M (-w) with h1 | h1
    · -- step 8
      rw [flux_left_neg (abs_le.2 ⟨by linarith, h1⟩)]
      linarith [mul_le_mul_of_nonneg_left (by linarith : (3 - w) / 4 ≤ 1) (mul_nonneg hn hd0), mul_nonneg hd0 hd0]
    · -- step 9
      rw [flux_right (by rwa [abs_of_nonpos h])]
      linarith [mul_le_mul_of_nonneg_right (by linarith : M - w ≤ 1 - w) hd0,
        mul_nonneg hd0 (by linarith [sq_nonneg w] : 0 ≤ w ^ 2 - w)]

/-- Step 13, the case where the bound is tight as `lam` goes to 1. `H` is minus the half slope. -/
theorem neg_slope_tight {w M H : ℝ} (hw : 0 ≤ w) (hwM : w ≤ M) (hM : M ≤ 1) (hH : 0 ≤ H)
    (hp : H * (1 + w) ≤ M - w) (hs : H * (1 - w) ≤ 2 * w) :
    flux M (w + H * (1 + w)) - flux (w - H * (1 - w)) w ≤ M - w := by
  have hp0 : 0 ≤ H * (1 + w) := mul_nonneg hH (by linarith)
  have hs0 : 0 ≤ H * (1 - w) := mul_nonneg hH (by linarith)
  have hHw : 0 ≤ H * w := mul_nonneg hH hw
  rw [flux_left (abs_le.2 ⟨by linarith, by linarith⟩), flux_right (abs_le.2 ⟨by linarith, by linarith⟩)]
  -- `x q^2 <= 1/4`, times `d^2`
  have k1 := mul_le_mul hp hp hp0 (by linarith)
  have k2 := mul_nonneg (mul_nonneg hH hH) (sq_nonneg (1 - w))
  -- `q x <= 1`, times `d (1 - M)`
  have k3 := mul_nonneg (by linarith : 0 ≤ M - w - H * w) (by linarith : 0 ≤ 1 - M)
  have k4 := mul_nonneg hs0 (by linarith : 0 ≤ M - w)
  linarith

/-- Steps 10 to 13: negative slope. -/
theorem neg_slope {w M H : ℝ} (hw : -1 ≤ w) (hwM : w ≤ M) (hM : M ≤ 1) (hH : 0 ≤ H)
    (hp : H * (1 + w) ≤ M - w) (hs : H * (1 - w) ≤ M - w) :
    flux M (w + H * (1 + w)) - flux (w - H * (1 - w)) w ≤ M - w := by
  have hd0 : 0 ≤ M - w := by linarith
  have hs0 : 0 ≤ H * (1 - w) := mul_nonneg hH (by linarith)
  rcases le_total (H * (1 - w)) (2 * w) with h | h
  · exact neg_slope_tight (by linarith) hwM hM hH hp h
  have hU : flux M (w + H * (1 + w)) ≤ flux M w :=
    flux_anti_right M (by linarith [mul_nonneg hH (by linarith : 0 ≤ 1 + w)])
  have hV : flux (w - H * (1 - w)) w = ((w - H * (1 - w)) ^ 2 + w ^ 2) / 4 - -(w - H * (1 - w)) * (w - (w - H * (1 - w))) / 2 :=
    flux_left_neg (abs_le.2 ⟨by linarith, by linarith⟩)
  have hss := mul_le_mul hs hs hs0 hd0
  rcases le_total M (-w) with h1 | h1
  · -- step 11
    have e : flux M w = (M ^ 2 + w ^ 2) / 4 - -w * (w - M) / 2 := flux_right_neg (abs_le.2 ⟨by linarith, h1⟩)
    rw [e] at hU
    linarith [mul_le_mul_of_nonneg_right (by linarith : M - w ≤ 2) hd0]
  · -- step 12
    have e : flux M w = (M ^ 2 + w ^ 2) / 4 - M * (w - M) / 2 := flux_left (abs_le.2 ⟨by linarith, hwM⟩)
    rw [e] at hU
    linarith [mul_le_mul_of_nonneg_right hM hd0]

/-! ## Face bounds (step 5) and the safe direction, at step ratio 1

`r = theta / 2` and `c` bounds the scaled data; `r (1 + c) <= 1` is the step limit. -/

/-- The bounds on a half slope (step 3, last sentence). -/
theorem halfSlope_cases {theta : ℝ} (hth : 0 ≤ theta) (v w u : ℝ) :
    halfSlope theta v w u = 0 ∨
    (v < w ∧ w < u ∧ 0 ≤ halfSlope theta v w u ∧ halfSlope theta v w u ≤ theta / 2 * (w - v) ∧
      halfSlope theta v w u ≤ theta / 2 * (u - w) ∧ halfSlope theta v w u ≤ (u - v) / 4) ∨
    (w < v ∧ u < w ∧ halfSlope theta v w u ≤ 0 ∧ -halfSlope theta v w u ≤ theta / 2 * (v - w) ∧
      -halfSlope theta v w u ≤ theta / 2 * (w - u) ∧ -halfSlope theta v w u ≤ (v - u) / 4) := by
  have aux : ∀ p q s : ℝ, 0 < p → 0 < q → 0 < s → 0 ≤ min (min (theta * p) (theta * q)) (s / 2) / 2 ∧
      min (min (theta * p) (theta * q)) (s / 2) / 2 ≤ theta / 2 * p ∧
      min (min (theta * p) (theta * q)) (s / 2) / 2 ≤ theta / 2 * q ∧
      min (min (theta * p) (theta * q)) (s / 2) / 2 ≤ s / 4 := by
    intro p q s hp hq hs
    have h0 : 0 ≤ min (min (theta * p) (theta * q)) (s / 2) :=
      le_min (le_min (by positivity) (by positivity)) (by positivity)
    have h1 := min_le_left (min (theta * p) (theta * q)) (s / 2)
    have h2 := min_le_right (min (theta * p) (theta * q)) (s / 2)
    have h3 := min_le_left (theta * p) (theta * q)
    have h4 := min_le_right (theta * p) (theta * q)
    refine ⟨by linarith, by linarith, by linarith, by linarith⟩
  unfold halfSlope
  split_ifs with h1 h2
  · obtain ⟨a, b, c, d⟩ := aux (w - v) (u - w) (u - v) h1.1 h1.2 (by linarith [h1.1, h1.2])
    exact Or.inr (Or.inl ⟨by linarith [h1.1], by linarith [h1.2], a, b, c, d⟩)
  · obtain ⟨a, b, c, d⟩ := aux (v - w) (w - u) (v - u) (by linarith [h2.1]) (by linarith [h2.2])
      (by linarith [h2.1, h2.2])
    exact Or.inr (Or.inr ⟨by linarith [h2.1], by linarith [h2.2], by linarith, by linarith, by linarith,
      by linarith⟩)
  · exact Or.inl rfl

/-- Step 5: a displacement of at most `r (1 + c)` times the distance `d` to the neighbour is at most `d`. -/
theorem move_le {theta c h d y : ℝ} (hrc : theta / 2 * (1 + c) ≤ 1) (h0 : 0 ≤ h) (hd : 0 ≤ d)
    (hh : h ≤ theta / 2 * d) (hy0 : 0 ≤ y) (hy : y ≤ 1 + c) : h * y ≤ d := by
  have e1 := mul_le_mul hh hy hy0 (h0.trans hh)
  have e2 := mul_le_mul_of_nonneg_right hrc hd
  linarith

/-- Step 5: the right face of a cell is at most the larger of the cell and its right neighbour. -/
theorem rightFace_le {theta c v w u : ℝ} (h0 : 0 ≤ theta) (hrc : theta / 2 * (1 + c) ≤ 1) (hc1 : c ≤ 1)
    (hw : -c ≤ w) (hwc : w ≤ c) : rightFace theta 1 v w u ≤ max w u := by
  unfold rightFace
  rcases halfSlope_cases h0 v w u with h | h | h
  · rw [h]; linarith [le_max_left w u]
  · linarith [le_max_right w u, move_le hrc h.2.2.1 (by linarith [h.2.1] : 0 ≤ u - w) h.2.2.2.2.1
      (by linarith : 0 ≤ 1 - 1 * w) (by linarith)]
  · linarith [le_max_left w u, mul_nonneg (neg_nonneg.2 h.2.2.1) (by linarith : 0 ≤ 1 - 1 * w)]

/-- Step 5: the left face of a cell is at most the larger of the cell and its left neighbour. -/
theorem leftFace_le {theta c v w u : ℝ} (h0 : 0 ≤ theta) (hrc : theta / 2 * (1 + c) ≤ 1) (hc1 : c ≤ 1)
    (hw : -c ≤ w) (hwc : w ≤ c) : leftFace theta 1 v w u ≤ max v w := by
  unfold leftFace
  rcases halfSlope_cases h0 v w u with h | h | h
  · rw [h]; linarith [le_max_right v w]
  · linarith [le_max_right v w, mul_nonneg h.2.2.1 (by linarith : 0 ≤ 1 + 1 * w)]
  · linarith [le_max_left v w, move_le hrc (neg_nonneg.2 h.2.2.1) (by linarith [h.1] : 0 ≤ v - w) h.2.2.2.1
      (by linarith : 0 ≤ 1 + 1 * w) (by linarith)]

/-- Steps 5 to 13 put together: the upper bound at step ratio 1 for data in `[-c, c]`. -/
theorem upper_scaled {theta c M a v w u z : ℝ} (h0 : 0 ≤ theta) (hrc : theta / 2 * (1 + c) ≤ 1) (hc1 : c ≤ 1)
    (hMc : M ≤ c) (hv : -c ≤ v) (hw : -c ≤ w) (hu : -c ≤ u)
    (hvM : v ≤ M) (hwM : w ≤ M) (huM : u ≤ M) : step theta 1 a v w u z ≤ M := by
  have hP : rightFace theta 1 a v w ≤ max v w := rightFace_le h0 hrc hc1 hv (by linarith)
  have hQ : leftFace theta 1 w u z ≤ max w u := leftFace_le h0 hrc hc1 hu (by linarith)
  suffices flux (rightFace theta 1 a v w) (leftFace theta 1 v w u) -
      flux (rightFace theta 1 v w u) (leftFace theta 1 w u z) ≤ M - w by
    unfold step; linarith
  have hd : 0 ≤ M - w := by linarith
  rcases halfSlope_cases h0 v w u with h | h | h
  · -- step 6
    have eR : rightFace theta 1 v w u = w := by rw [rightFace, h]; ring
    have eL : leftFace theta 1 v w u = w := by rw [leftFace, h]; ring
    rw [eR, eL]
    linarith [flux_mono_left w (hP.trans (max_le hvM hwM)), flux_anti_right w (hQ.trans (max_le hwM huM)),
      zero_slope (by linarith : -1 ≤ w) hwM (by linarith)]
  · -- steps 7 to 9
    obtain ⟨hvw, hwu, hh, hh1, hh2, -⟩ := h
    rw [max_eq_right hvw.le] at hP
    have eL : leftFace theta 1 v w u = w - halfSlope theta v w u * (1 + w) := by rw [leftFace, one_mul]
    have hR : w ≤ rightFace theta 1 v w u := by
      unfold rightFace; linarith [mul_nonneg hh (by linarith : 0 ≤ 1 - 1 * w)]
    have hw1 : 0 ≤ 1 + w := by linarith
    have hr1 : halfSlope theta v w u ≤ M - w := by
      have := move_le (y := 1) hrc hh (by linarith : 0 ≤ u - w) hh2 zero_le_one (by linarith)
      linarith
    have hpd : halfSlope theta v w u * (1 + w) ≤ M - w := by
      linarith [move_le hrc hh (by linarith : 0 ≤ u - w) hh2 hw1 (by linarith)]
    have hpv : halfSlope theta v w u * (1 + w) ≤ 1 + w := by
      linarith [move_le hrc hh (by linarith : 0 ≤ w - v) hh1 hw1 (by linarith)]
    have hS := pos_slope (by linarith : -1 ≤ w) hwM (by linarith) (mul_nonneg hh hw1) hpd
      (fun _ => by linarith [mul_le_mul_of_nonneg_right hr1 hw1]) (fun _ => hpv)
    rw [← eL] at hS
    linarith [flux_mono_left (leftFace theta 1 v w u) hP, flux_mono_left (leftFace theta 1 w u z) hR,
      flux_anti_right w (hQ.trans (max_le hwM huM))]
  · -- steps 10 to 13
    obtain ⟨hwv, huw, hh, hh1, -, -⟩ := h
    rw [max_eq_left hwv.le] at hP
    rw [max_eq_left huw.le] at hQ
    have hH := neg_nonneg.2 hh
    have eL : leftFace theta 1 v w u = w + -halfSlope theta v w u * (1 + w) := by rw [leftFace]; ring
    have eR : rightFace theta 1 v w u = w - -halfSlope theta v w u * (1 - w) := by rw [rightFace]; ring
    have hS := neg_slope (by linarith : -1 ≤ w) hwM (by linarith) hH
      (by linarith [move_le hrc hH (by linarith : 0 ≤ v - w) hh1 (by linarith : 0 ≤ 1 + w) (by linarith)])
      (by linarith [move_le hrc hH (by linarith : 0 ≤ v - w) hh1 (by linarith : 0 ≤ 1 - w) (by linarith)])
    rw [← eL, ← eR] at hS
    linarith [flux_mono_left (leftFace theta 1 v w u) (hP.trans hvM), flux_anti_right (rightFace theta 1 v w u) hQ]

/-- The upper bound for the step as defined, by scaling. -/
theorem upper_of_le {theta lam M a v w u z : ℝ} (h1 : 1 ≤ theta) (hl : 0 < lam) (hle : lam ≤ 2 / theta - 1)
    (hM : M ≤ 1) (hv : -1 ≤ v) (hw : -1 ≤ w) (hu : -1 ≤ u)
    (hvM : v ≤ M) (hwM : w ≤ M) (huM : u ≤ M) : step theta lam a v w u z ≤ M := by
  have low : ∀ {x : ℝ}, -1 ≤ x → -lam ≤ lam * x := fun h => by linarith [mul_le_mul_of_nonneg_left h hl.le]
  have hth : 0 < theta := by linarith
  have hrc : theta / 2 * (1 + lam) ≤ 1 := by
    have h := mul_le_mul_of_nonneg_left hle hth.le
    have e : theta * (2 / theta - 1) = 2 - theta := by field_simp
    rw [e] at h; linarith
  have h := upper_scaled (a := lam * a) (v := lam * v) (w := lam * w) (u := lam * u) (z := lam * z) (M := lam * M)
    hth.le hrc (by linarith [mul_le_mul_of_nonneg_right h1 (by linarith : 0 ≤ 1 + lam)])
    (by linarith [mul_le_mul_of_nonneg_left hM hl.le])
    (low hv) (low hw) (low hu) (mul_le_mul_of_nonneg_left hvM hl.le)
    (mul_le_mul_of_nonneg_left hwM hl.le) (mul_le_mul_of_nonneg_left huM hl.le)
  rw [step_scale hl] at h
  exact le_of_mul_le_mul_left h hl

/-- Sufficiency (steps 5 to 13, and step 3 for the lower bound). -/
theorem safe_of_le {theta lam : ℝ} (h1 : 1 ≤ theta) (hl : 0 < lam) (hle : lam ≤ 2 / theta - 1) :
    StaysInRange theta lam := by
  intro a v w u z ha hv hw hu hz
  rw [abs_le] at ha hv hw hu hz
  constructor
  · have h := upper_of_le (a := -z) (v := -u) (w := -w) (u := -v) (z := -a)
      (M := -min a (min v (min w (min u z)))) h1 hl hle
      (by linarith [le_min ha.1 (le_min hv.1 (le_min hw.1 (le_min hu.1 hz.1)))])
      (by linarith) (by linarith) (by linarith)
      (neg_le_neg (by simp)) (neg_le_neg (by simp)) (neg_le_neg (by simp))
    rw [step_mirror] at h
    linarith
  · exact upper_of_le h1 hl hle (max_le ha.2 (max_le hv.2 (max_le hw.2 (max_le hu.2 hz.2))))
      hv.1 hw.1 hu.1 (by simp) (by simp) (by simp)

/-! ## Above the limit the range is left: explicit data (section 2 of RUSANOV_LIMIT.md) -/

theorem halfSlope_left_eq (theta w u : ℝ) : halfSlope theta w w u = 0 := by simp [halfSlope]

/-- The data `1, 1, 1, 1 - e, 1 - 2 theta e` with `e = delta / (2 lam)`, `delta = lam - (2 / theta - 1)`: the new value is
`1 + theta^2 delta^4 / (256 lam)`. -/
theorem step_failing {theta lam delta e : ℝ} (h1 : 1 ≤ theta) (hl : 0 < lam) (hd : delta = lam - (2 / theta - 1))
    (hd0 : 0 < delta) (he : e = delta / (2 * lam)) :
    step theta lam 1 1 1 (1 - e) (1 - 2 * theta * e) = 1 + theta ^ 2 * delta ^ 4 / (256 * lam) := by
  have hth : 0 < theta := by linarith
  have he0 : 0 < e := by rw [he]; positivity
  have hte : e ≤ theta * e := by linarith [mul_le_mul_of_nonneg_right h1 he0.le]
  have hslope : halfSlope theta 1 (1 - e) (1 - 2 * theta * e) = -(theta * e / 2) := by
    have e1 : (1 : ℝ) - (1 - e) = e := by ring
    have e2 : 1 - e - (1 - 2 * theta * e) = 2 * (theta * e) - e := by ring
    have e3 : (1 - (1 - 2 * theta * e)) / 2 = theta * e := by ring
    have e4 : theta * e ≤ theta * (2 * (theta * e) - e) := mul_le_mul_of_nonneg_left (by linarith) hth.le
    rw [halfSlope, if_neg (fun hc => by linarith [hc.1]), if_pos ⟨by linarith, by linarith⟩, e1, e2, e3,
      min_eq_left e4, min_self]
  have hQ : leftFace theta lam 1 (1 - e) (1 - 2 * theta * e) = 1 + theta * delta ^ 2 / (8 * lam) := by
    have h2 : lam = delta + (2 / theta - 1) := by linarith
    have h3 : theta * (lam + 1 - delta) = 2 := by rw [h2]; field_simp; ring
    have h4 : lam * e = delta / 2 := by rw [he]; field_simp
    have h5 : theta * delta ^ 2 / (8 * lam) = theta * e * delta / 4 := by rw [he]; field_simp; ring
    rw [leftFace, hslope, h5]
    linear_combination (e / 2) * h3 - (theta * e / 2) * h4
  have hq : 0 ≤ theta * delta ^ 2 / (8 * lam) := by positivity
  have eP : rightFace theta lam 1 1 1 = 1 := by rw [rightFace, halfSlope_left_eq]; ring
  have eR : rightFace theta lam 1 1 (1 - e) = 1 := by rw [rightFace, halfSlope_left_eq]; ring
  have eL : leftFace theta lam 1 1 (1 - e) = 1 := by rw [leftFace, halfSlope_left_eq]; ring
  rw [step, eP, eR, eL, hQ, flux_right (by rw [abs_one]; linarith), flux_right (by rw [abs_one])]
  field_simp
  ring

/-- Necessity. One family of data covers every `lam` above the limit. -/
theorem not_safe_of_gt {theta lam : ℝ} (h1 : 1 ≤ theta) (h2 : theta ≤ 2) (hl : 0 < lam) (h : 2 / theta - 1 < lam) :
    ¬ StaysInRange theta lam := by
  intro hs
  have hth : 0 < theta := by linarith
  obtain ⟨delta, hd⟩ : ∃ delta, delta = lam - (2 / theta - 1) := ⟨_, rfl⟩
  obtain ⟨e, he⟩ : ∃ e, e = delta / (2 * lam) := ⟨_, rfl⟩
  have hd0 : 0 < delta := by linarith
  have hT : 1 ≤ 2 / theta := by rwa [le_div_iff₀ hth, one_mul]
  have he0 : 0 < e := by rw [he]; positivity
  have he1 : e ≤ 1 / 2 := by rw [he, div_le_iff₀ (by linarith)]; linarith
  have hte : theta * e ≤ 1 := by linarith [mul_le_mul h2 he1 he0.le zero_le_two]
  have hte0 : 0 < theta * e := mul_pos hth he0
  have hmax : max 1 (max 1 (max 1 (max (1 - e) (1 - 2 * theta * e)))) ≤ (1 : ℝ) :=
    max_le le_rfl (max_le le_rfl (max_le le_rfl (max_le (by linarith) (by linarith))))
  have := (hs 1 1 1 (1 - e) (1 - 2 * theta * e) (by norm_num) (by norm_num) (by norm_num)
    (abs_le.2 ⟨by linarith, by linarith⟩) (abs_le.2 ⟨by linarith, by linarith⟩)).2.trans hmax
  rw [step_failing h1 hl hd hd0 he] at this
  have : 0 < theta ^ 2 * delta ^ 4 / (256 * lam) := by positivity
  linarith

/-- The step limit: the statement `ExactLimit`, with no hypothesis added. -/
theorem exact_limit : ExactLimit := fun _ h1 h2 _ hl =>
  ⟨fun hs => not_lt.1 fun h => not_safe_of_gt h1 h2 hl h hs, safe_of_le h1 hl⟩

/-! ## Controls: two altered statements, each proved false from explicit data -/

/-- Control 1: `ExactLimit` with `2 / theta - 1 + 1 / 100` for `2 / theta - 1`. -/
def AlteredLimit : Prop :=
  ∀ theta : ℝ, 1 ≤ theta → theta ≤ 2 →
    ∀ lam : ℝ, 0 < lam → (StaysInRange theta lam ↔ lam ≤ 2 / theta - 1 + 1 / 100)

/-- `theta = 2`, `lam = 1/200`: the new value is above the maximum -1/2 of the data. -/
theorem altered_step :
    step (2 : ℝ) (1 / 200) (-1) (-5 / 8) (-1 / 2) (-1 / 2) (-1 / 2) = -1 / 2 + 1 / 5242880000 := by
  norm_num [step, flux, rightFace, leftFace, halfSlope, abs_of_neg]

/-- The altered limit allows `lam = 1/200` at `theta = 2`. -/
theorem altered_allows : (1 / 200 : ℝ) ≤ 2 / 2 - 1 + 1 / 100 := by norm_num

theorem not_alteredLimit : ¬ AlteredLimit := by
  intro h
  have := ((h 2 (by norm_num) le_rfl (1 / 200) (by norm_num)).2 altered_allows (-1) (-5 / 8) (-1 / 2) (-1 / 2) (-1 / 2)
    (by norm_num) (by norm_num [abs_le]) (by norm_num [abs_le]) (by norm_num [abs_le]) (by norm_num [abs_le])).2
  rw [altered_step] at this
  norm_num at this

end MusclHancockRusanov

/-! Control 2: the wave speed is taken from the left value only, `|a|` for `max |a| |b|`; everything that depends on the
flux is a copy. -/

namespace MusclHancockRusanovAltered
open MusclHancockRusanov (rightFace leftFace)

noncomputable def flux (a b : ℝ) : ℝ := (a ^ 2 + b ^ 2) / 4 - |a| * (b - a) / 2

noncomputable def step (theta lam a v w u z : ℝ) : ℝ :=
  w - lam * (flux (rightFace theta lam v w u) (leftFace theta lam w u z)
           - flux (rightFace theta lam a v w) (leftFace theta lam v w u))

def StaysInRange (theta lam : ℝ) : Prop :=
  ∀ a v w u z : ℝ, |a| ≤ 1 → |v| ≤ 1 → |w| ≤ 1 → |u| ≤ 1 → |z| ≤ 1 →
    min a (min v (min w (min u z))) ≤ step theta lam a v w u z ∧
    step theta lam a v w u z ≤ max a (max v (max w (max u z)))

def ExactLimit : Prop :=
  ∀ theta : ℝ, 1 ≤ theta → theta ≤ 2 →
    ∀ lam : ℝ, 0 < lam → (StaysInRange theta lam ↔ lam ≤ 2 / theta - 1)

/-- `theta = 1`, `lam = 1/2`: `1/8` below the minimum 0 of the data. -/
theorem altered_step : step 1 (1 / 2) 0 0 0 1 1 = -1 / 8 := by
  norm_num [step, flux, rightFace, leftFace, MusclHancockRusanov.halfSlope]

/-- With the right wave speed the same data give `1/8`, inside `[0, 1]`. -/
theorem right_step : MusclHancockRusanov.step (1 : ℝ) (1 / 2) 0 0 0 1 1 = 1 / 8 := by
  norm_num [MusclHancockRusanov.step, MusclHancockRusanov.flux, rightFace, leftFace, MusclHancockRusanov.halfSlope]

/-- `lam = 1/2` is within the limit at `theta = 1`. -/
theorem limit_allows : (1 / 2 : ℝ) ≤ 2 / 1 - 1 := by norm_num

theorem not_exactLimit : ¬ ExactLimit := by
  intro h
  have := ((h 1 le_rfl (by norm_num) (1 / 2) (by norm_num)).2 limit_allows 0 0 0 1 1
    (by norm_num) (by norm_num) (by norm_num) (by norm_num) (by norm_num)).1
  rw [altered_step] at this
  norm_num at this

end MusclHancockRusanovAltered

#print axioms MusclHancockRusanov.exact_limit
#print axioms MusclHancockRusanov.not_alteredLimit
#print axioms MusclHancockRusanovAltered.not_exactLimit
