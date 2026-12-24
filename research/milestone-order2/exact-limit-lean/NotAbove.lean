import Enough
import Mathlib.Algebra.BigOperators.Fin
import Mathlib.Tactic.FinCases

/-!
# Above `nu |u j| = 1 - P/8` both properties fail, and the two-way statements

`sharp_fails` is the computation on the six cells `[1, 1, 1 - e, B, B, B]`, for any limiter function whose value at the
one ratio that matters is known. The five named limiters give that value.
-/

namespace OrderTwoLimit

open PhysVerify.Harten PhysVerify.BurgersOrder2

variable {α : Type*} [Field α] [LinearOrder α]

/-- The five limiters: PyClaw's Python entries 1 to 4 and the textbook superbee. -/
inductive NamedLimiter
  | minmod
  | pyclawPySuperbee
  | vanLeer
  | mc
  | superbee

/-- The limiter's function. -/
def NamedLimiter.phi : NamedLimiter → α → α
  | .minmod => PhysVerify.BurgersOrder2.minmod
  | .pyclawPySuperbee => OrderTwoLimit.pyclawPySuperbee
  | .vanLeer => OrderTwoLimit.vanLeer
  | .mc => PhysVerify.BurgersOrder2.mc
  | .superbee => OrderTwoLimit.superbee

/-- The slope bound `P`: 1 for minmod, 2 for the others. -/
def NamedLimiter.P : NamedLimiter → α
  | .minmod => 1
  | _ => 2

/-- The slope bound `P` of PyClaw's limiters: 1 for minmod, 2 for the others. -/
def PyClawLimiter.P : PyClawLimiter → α
  | .minmod => 1
  | _ => 2

/-- PyClaw's Python limiters among the five. -/
def PyClawLimiter.named : PyClawLimiter → NamedLimiter
  | .minmod => .minmod
  | .superbeePy => .pyclawPySuperbee
  | .vanLeer => .vanLeer
  | .mc => .mc

/-- `[1, 1, 1 - e, B, B, B]` with `e = nu - (1 - P/8)` and `B = 1/nu - 1`. -/
def sharpData (P nu : α) : ZMod 6 → α :=
  ![1, 1, 1 - (nu - (1 - P / 8)), 1 / nu - 1, 1 / nu - 1, 1 / nu - 1]

/-- The step with the entropy fix off or on. -/
def namedStep {N : ℕ} (lim : NamedLimiter) (efix : Bool) : α → (ZMod N → α) → ZMod N → α :=
  if efix = true then burgersStepFix lim.phi else burgersStep lim.phi

variable [IsStrictOrderedRing α]

omit [IsStrictOrderedRing α] in
/-- On data without a negative cell the entropy fix does nothing. -/
lemma fix_eq_of_nonneg {N : ℕ} (φ : α → α) (ν : α) (u : ZMod N → α) (hu : ∀ j, 0 ≤ u j) :
    burgersStepFix φ ν u = burgersStep φ ν u := by
  funext i
  have h : ∀ j, ¬ (u j < 0 ∧ 0 < u (j + 1)) := fun j h => absurd h.1 (not_lt.mpr (hu j))
  unfold burgersStepFix burgersStep fixPlus fixMinus
  rw [if_neg (h _), if_neg (h _), sub_add_cancel]

/-! ### The six cells -/

/-- Cell 2 of `[1, 1, 1 - e, B, B, B]` after one step. -/
lemma sharp_two (φ : α → α) (h0 : φ 0 = 0) {ν e B q : α} (hB : ν * (1 + B) = 1) (hB0 : 0 ≤ B) (he : e < 1)
    (hq : φ ((1 - e - 1) / (B - (1 - e))) * (B - (1 - e)) = -(q * e)) (u : ZMod 6 → α)
    (hu : u = ![1, 1, 1 - e, B, B, B]) :
    burgersStep φ ν u 2 = 1 + e * (ν * (1 - e / 2) + (1 - (ν * e) ^ 2) / 8 * q - 1) := by
  have i1 : (2 - 1 : ZMod 6) = 1 := rfl
  have i2 : (1 - 1 : ZMod 6) = 0 := rfl
  have i3 : (2 + 1 : ZMod 6) = 3 := rfl
  have i4 : (1 + 1 : ZMod 6) = 2 := rfl
  have u0 : u 0 = 1 := by rw [hu]; rfl
  have u1 : u 1 = 1 := by rw [hu]; rfl
  have u2 : u 2 = 1 - e := by rw [hu]; rfl
  have u3 : u 3 = B := by rw [hu]; rfl
  have s1 : 0 < (1 + (1 - e)) / 2 := by linarith
  have s2 : 0 < (1 - e + B) / 2 := by linarith
  have hs : ν * ((1 - e + B) / 2) = (1 - ν * e) / 2 := by linear_combination hB / 2
  simp only [burgersStep, bCorr, bRatio, bSpeed, i1, i2, i3, i4, u0, u1, u2, u3, if_pos s1, if_pos s2,
    max_eq_left s1.le, min_eq_right s2.le, abs_of_pos s2, sub_self, zero_div, h0, hq, hs]
  ring

omit [IsStrictOrderedRing α] in
/-- Cell 4 does not move. -/
lemma sharp_four (φ : α → α) {ν a b c B : α} (u : ZMod 6 → α) (hu : u = ![a, b, c, B, B, B]) :
    burgersStep φ ν u 4 = B := by
  have i1 : (4 - 1 : ZMod 6) = 3 := rfl
  have i2 : (4 + 1 : ZMod 6) = 5 := rfl
  have i3 : (3 + 1 : ZMod 6) = 4 := rfl
  have u3 : u 3 = B := by rw [hu]; rfl
  have u4 : u 4 = B := by rw [hu]; rfl
  have u5 : u 5 = B := by rw [hu]; rfl
  simp only [burgersStep, bCorr, i1, i2, i3, u3, u4, u5, sub_self, mul_zero, add_zero, sub_zero]

/-- On six cyclic cells the total variation is at least twice the difference of two cells. -/
lemma tv_six (v : ZMod 6 → α) : 2 * (v 2 - v 4) ≤ TV v := by
  have h : TV v = |v 1 - v 0| + |v 2 - v 1| + |v 3 - v 2| + |v 4 - v 3| + |v 5 - v 4| + |v 0 - v 5| :=
    Fin.sum_univ_six (M := α) (fun i : ZMod 6 => |v (i + 1) - v i|)
  rw [h]
  linarith [le_abs_self (v 1 - v 0), le_abs_self (v 2 - v 1), neg_abs_le (v 3 - v 2), neg_abs_le (v 4 - v 3),
    le_abs_self (v 5 - v 4), le_abs_self (v 0 - v 5)]

lemma tv_sharp {e B : α} (he : 0 ≤ e) (heB : B ≤ 1 - e) (u : ZMod 6 → α) (hu : u = ![1, 1, 1 - e, B, B, B]) :
    TV u = 2 * (1 - B) := by
  have h : TV u = |u 1 - u 0| + |u 2 - u 1| + |u 3 - u 2| + |u 4 - u 3| + |u 5 - u 4| + |u 0 - u 5| :=
    Fin.sum_univ_six (M := α) (fun i : ZMod 6 => |u (i + 1) - u i|)
  have u0 : u 0 = 1 := by rw [hu]; rfl
  have u1 : u 1 = 1 := by rw [hu]; rfl
  have u2 : u 2 = 1 - e := by rw [hu]; rfl
  have u3 : u 3 = B := by rw [hu]; rfl
  have u4 : u 4 = B := by rw [hu]; rfl
  have u5 : u 5 = B := by rw [hu]; rfl
  rw [h, u0, u1, u2, u3, u4, u5, abs_of_nonpos (show 1 - e - 1 ≤ 0 by linarith),
    abs_of_nonpos (show B - (1 - e) ≤ 0 by linarith), abs_of_nonneg (show 0 ≤ 1 - B by linarith)]
  simp only [sub_self, abs_zero]
  ring

/-- If the bracket of `sharp_two` is positive, both properties fail. -/
lemma sharp_fails (φ : α → α) (h0 : φ 0 = 0) {ν e B q : α} (hB : ν * (1 + B) = 1) (hB0 : 0 ≤ B) (he0 : 0 < e)
    (heB : B ≤ 1 - e) (he : e < 1) (hq : φ ((1 - e - 1) / (B - (1 - e))) * (B - (1 - e)) = -(q * e))
    (hpos : 1 < ν * (1 - e / 2) + (1 - (ν * e) ^ 2) / 8 * q) (u : ZMod 6 → α)
    (hu : u = ![1, 1, 1 - e, B, B, B]) :
    ¬ InRange u (burgersStep φ ν u) ∧ ¬ TV (burgersStep φ ν u) ≤ TV u := by
  have h2 := sharp_two φ h0 hB hB0 he hq u hu
  have h4 := sharp_four φ (ν := ν) u hu
  have hgt : 1 < burgersStep φ ν u 2 := by
    rw [h2]
    linarith [mul_pos he0 (sub_pos.mpr hpos)]
  constructor
  · intro h
    have h := (h 2).2
    have u1 : u (2 - 1) = 1 := by rw [hu]; rfl
    have u2 : u 2 = 1 - e := by rw [hu]; rfl
    have u3 : u (2 + 1) = B := by rw [hu]; rfl
    rw [u1, u2, u3, max_eq_left (max_le (by linarith) (by linarith))] at h
    exact absurd h (not_le.mpr hgt)
  · have h := tv_six (burgersStep φ ν u)
    rw [tv_sharp he0.le heB u hu, not_le]
    rw [h4] at h
    linarith

/-! ### The five limiters -/

theorem NamedLimiter.inClass (lim : NamedLimiter) : LimiterClass (lim.phi : α → α) lim.P := by
  cases lim
  · refine ⟨one_pos, one_le_two, fun r hr => ?_, fun r _ => le_max_left _ _, fun r _ => ?_, fun r hr => ?_⟩
    · exact max_eq_left ((min_le_right _ _).trans hr)
    · exact max_le zero_le_two ((min_le_left _ _).trans one_le_two)
    · exact max_le (by simpa [NamedLimiter.P] using hr.le) ((min_le_right _ _).trans (one_mul r).ge)
  · refine ⟨two_pos, le_rfl, fun r hr => ?_, fun r _ => le_max_left _ _, fun r _ => ?_, fun r hr => ?_⟩
    · exact max_eq_left ((min_le_right _ _).trans (by linarith))
    · exact max_le zero_le_two ((min_le_left _ _).trans one_le_two)
    · exact max_le (by simp only [NamedLimiter.P]; linarith) (min_le_right _ _)
  · refine ⟨two_pos, le_rfl, fun r hr => if_neg (not_lt.mpr hr), fun r hr => ?_, fun r hr => ?_, fun r hr => ?_⟩ <;>
      simp only [NamedLimiter.phi, OrderTwoLimit.vanLeer, NamedLimiter.P, if_pos hr]
    · positivity
    · rw [div_le_iff₀ (by linarith)]; linarith
    · rw [div_le_iff₀ (by linarith)]; nlinarith
  · refine ⟨two_pos, le_rfl, fun r hr => ?_, fun r _ => le_max_left _ _, fun r _ => ?_, fun r hr => ?_⟩
    · exact max_eq_left ((min_le_left _ _).trans ((min_le_left _ _).trans (by linarith)))
    · exact max_le zero_le_two (min_le_right _ _)
    · exact max_le (by simp only [NamedLimiter.P]; linarith) ((min_le_left _ _).trans (min_le_left _ _))
  · refine ⟨two_pos, le_rfl, fun r hr => ?_, fun r _ => le_max_left _ _, fun r _ => ?_, fun r hr => ?_⟩
    · exact max_eq_left (max_le ((min_le_right _ _).trans (by linarith)) ((min_le_right _ _).trans hr))
    · exact max_le zero_le_two (max_le ((min_le_left _ _).trans one_le_two) (min_le_left _ _))
    · refine max_le ?_ (max_le (min_le_right _ _) ((min_le_right _ _).trans ?_)) <;>
        simp only [NamedLimiter.P] <;> linarith

/-- Four of the five limiters are `P r` on `0 < r <= 1/3`; van Leer is `2r/(1 + r)`. -/
lemma phi_small (lim : NamedLimiter) {r : α} (h0 : 0 < r) (h1 : r ≤ 1 / 3) :
    lim.phi r = lim.P * r ∨ (lim.P : α) = 2 ∧ lim.phi r = 2 * r / (1 + r) := by
  cases lim
  · left
    simp only [NamedLimiter.phi, NamedLimiter.P, PhysVerify.BurgersOrder2.minmod]
    rw [min_eq_right (by linarith), max_eq_right h0.le, one_mul]
  · left
    simp only [NamedLimiter.phi, NamedLimiter.P, OrderTwoLimit.pyclawPySuperbee]
    rw [min_eq_right (by linarith), max_eq_right (by linarith)]
  · right
    exact ⟨rfl, if_pos h0⟩
  · left
    simp only [NamedLimiter.phi, NamedLimiter.P, PhysVerify.BurgersOrder2.mc]
    rw [min_eq_left (show 2 * r ≤ (1 + r) / 2 by linarith), min_eq_left (by linarith), max_eq_right (by linarith)]
  · left
    simp only [NamedLimiter.phi, NamedLimiter.P, OrderTwoLimit.superbee]
    rw [min_eq_right (show 2 * r ≤ 1 by linarith), min_eq_right (show r ≤ 2 by linarith),
      max_eq_left (show r ≤ 2 * r by linarith), max_eq_right (by linarith)]

/-- The bracket of `sharp_two` for a limiter that is `P r` at the ratio. -/
lemma bracket_linear {nu P e : α} (he : e = nu - (1 - P / 8)) (h0 : 0 < nu) (h1 : nu ≤ 1) (hP0 : 0 ≤ P) (hP2 : P ≤ 2)
    (he0 : 0 < e) (he1 : e ≤ 1 / 4) : 1 < nu * (1 - e / 2) + (1 - (nu * e) ^ 2) / 8 * P := by
  have h2 : nu * e ≤ e := mul_le_of_le_one_left he0.le h1
  have h3 : 0 < nu * e := mul_pos h0 he0
  have h4 : (nu * e) ^ 2 ≤ e * (1 / 4) := by
    rw [sq]; exact mul_le_mul h2 (h2.trans he1) h3.le he0.le
  have h5 : (nu * e) ^ 2 * P ≤ e * (1 / 4) * 2 := mul_le_mul h4 hP2 hP0 (by positivity)
  linarith only [h5, h2, he, he0]

/-- The bracket of `sharp_two` for van Leer. -/
lemma bracket_vanLeer {nu B e : α} (he : e = nu - (1 - 2 / 8)) (h0 : 0 < nu) (h1 : nu ≤ 1)
    (he0 : 0 < e) (he1 : e ≤ 1 / 4) (hB : B ≤ 1 / 3) :
    1 < nu * (1 - e / 2) + (1 - (nu * e) ^ 2) / 8 * (2 - 2 * e / (1 - B)) := by
  have hB3 : 0 < 1 - B := by linarith
  have h2 : nu * e ≤ e := mul_le_of_le_one_left he0.le h1
  have h3 : 0 < nu * e := mul_pos h0 he0
  have h4 : (nu * e) ^ 2 ≤ e * (1 / 4) := by
    rw [sq]; exact mul_le_mul h2 (h2.trans he1) h3.le he0.le
  have h5 : 2 * e / (1 - B) ≤ 3 * e := by
    rw [div_le_iff₀ hB3]
    linarith only [mul_le_mul_of_nonneg_left hB he0.le]
  have h6 : 0 ≤ (nu * e) ^ 2 * (2 * e / (1 - B)) := by positivity
  linarith only [h5, h2, he, he0, h4, h6]

/-- Not above: for `1 - P/8 < nu <= 1` the six cells `sharpData` have `|u j| <= 1`, with 1 attained, and both
properties fail, with the entropy fix off and on. -/
theorem not_above (lim : NamedLimiter) {nu : α} (h0 : 1 - lim.P / 8 < nu) (h1 : nu ≤ 1) :
    (∀ j, |sharpData lim.P nu j| ≤ 1) ∧ (∃ j, |sharpData lim.P nu j| = 1) ∧
    (¬ InRange (sharpData lim.P nu) (burgersStep lim.phi nu (sharpData lim.P nu)) ∧
      ¬ TV (burgersStep lim.phi nu (sharpData lim.P nu)) ≤ TV (sharpData lim.P nu)) ∧
    (¬ InRange (sharpData lim.P nu) (burgersStepFix lim.phi nu (sharpData lim.P nu)) ∧
      ¬ TV (burgersStepFix lim.phi nu (sharpData lim.P nu)) ≤ TV (sharpData lim.P nu)) := by
  have hc := lim.inClass (α := α)
  have hP0 := hc.P_pos
  have hP2 := hc.P_le_two
  obtain ⟨u, hu⟩ : ∃ u, u = sharpData lim.P nu := ⟨_, rfl⟩
  rw [← hu]
  unfold sharpData at hu
  obtain ⟨e, he⟩ : ∃ e, e = nu - (1 - lim.P / 8) := ⟨_, rfl⟩
  obtain ⟨B, hB⟩ : ∃ B, B = 1 / nu - 1 := ⟨_, rfl⟩
  rw [← he, ← hB] at hu
  have hnu : 3 / 4 < nu := by linarith
  have hnu0 : 0 < nu := by linarith
  have hBnu : nu * (1 + B) = 1 := by rw [hB]; field_simp; ring
  have hB0 : 0 ≤ B := by
    by_contra h
    nlinarith
  have he0 : 0 < e := by linarith
  have he1 : e ≤ 1 / 4 := by linarith
  -- `B <= (4/3)(1 - nu) <= 1/3 - (4/3) e`
  have hB1 : B ≤ 4 / 3 * (1 - nu) := by nlinarith
  have hB2 : B ≤ 1 / 3 - 4 / 3 * e := by linarith
  have hw : 0 < 1 - B - e := by linarith
  have hnn : ∀ j, 0 ≤ u j := by
    intro j
    rw [hu]
    fin_cases j
    exacts [zero_le_one, zero_le_one, (by linarith : 0 ≤ 1 - e), hB0, hB0, hB0]
  have hle : ∀ j, u j ≤ 1 := by
    intro j
    rw [hu]
    fin_cases j
    exacts [le_rfl, le_rfl, (by linarith : 1 - e ≤ 1), (by linarith : B ≤ 1), (by linarith : B ≤ 1),
      (by linarith : B ≤ 1)]
  have hr : (1 - e - 1) / (B - (1 - e)) = e / (1 - B - e) := by
    rw [← neg_div_neg_eq]; congr 1 <;> ring
  have hr0 : 0 < e / (1 - B - e) := div_pos he0 hw
  have hr1 : e / (1 - B - e) ≤ 1 / 3 := by rw [div_le_iff₀ hw]; linarith
  have main : ¬ InRange u (burgersStep lim.phi nu u) ∧ ¬ TV (burgersStep lim.phi nu u) ≤ TV u := by
    rcases phi_small lim hr0 hr1 with h | ⟨h2, h⟩
    · refine sharp_fails lim.phi (hc.zero 0 le_rfl) (q := lim.P) hBnu hB0 he0 (by linarith) (by linarith) ?_ ?_ u hu
      · rw [hr, h]
        field_simp
        ring
      · exact bracket_linear he hnu0 h1 hP0.le hP2 he0 he1
    · have hB3 : 0 < 1 - B := by linarith
      refine sharp_fails lim.phi (hc.zero 0 le_rfl) (q := 2 - 2 * e / (1 - B)) hBnu hB0 he0 (by linarith)
        (by linarith) ?_ ?_ u hu
      · rw [hr, h]
        have h3 : 1 + e / (1 - B - e) = (1 - B) / (1 - B - e) := by field_simp; ring
        rw [h3]
        field_simp
        ring
      · rw [h2] at he
        exact bracket_vanLeer he hnu0 h1 he0 he1 (by linarith)
  refine ⟨fun j => ?_, ⟨0, ?_⟩, main, ?_⟩
  · rw [abs_of_nonneg (hnn j)]
    exact hle j
  · have : u 0 = 1 := by rw [hu]; rfl
    rw [this, abs_one]
  · rw [fix_eq_of_nonneg _ _ u hnn]
    exact main

/-! ### The two-way statements -/

lemma named_enough {N : ℕ} [NeZero N] (lim : NamedLimiter) (efix : Bool) {nu : α} (hnu : 0 ≤ nu) (u : ZMod N → α)
    (hu : ∀ j, nu * |u j| ≤ 1 - lim.P / 8) :
    InRange u (namedStep lim efix nu u) ∧ TV (namedStep lim efix nu u) ≤ TV u := by
  cases efix
  · exact enough lim.inClass hnu u hu
  · exact enough_fix lim.inClass hnu u hu

/-- Above the limit there are a mesh ratio and six cells within the bound on which both properties fail. -/
lemma named_fails (lim : NamedLimiter) (efix : Bool) {lam : α} (h : 1 - lim.P / 8 < lam) :
    ∃ (nu : α) (u : ZMod 6 → α), 0 < nu ∧ (∀ j, nu * |u j| ≤ lam) ∧
      ¬ InRange u (namedStep lim efix nu u) ∧ ¬ TV (namedStep lim efix nu u) ≤ TV u := by
  have hP0 := (lim.inClass (α := α)).P_pos
  have hP2 := (lim.inClass (α := α)).P_le_two
  have h1 : 1 - lim.P / 8 < min lam 1 := lt_min h (by linarith)
  have hpos : 0 < min lam 1 := by linarith
  obtain ⟨a, -, b, c⟩ := not_above lim h1 (min_le_right _ _)
  refine ⟨min lam 1, sharpData lim.P (min lam 1), hpos, fun j => ?_, ?_⟩
  · exact (mul_le_of_le_one_right hpos.le (a j)).trans (min_le_left _ _)
  · cases efix
    · exact b
    · exact c

lemma named_range_iff (lim : NamedLimiter) (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (namedStep lim efix nu u)) ↔ lam ≤ 1 - lim.P / 8 := by
  constructor
  · intro h
    by_contra hl
    obtain ⟨nu, u, h0, h1, h2, -⟩ := named_fails lim efix (not_le.mp hl)
    exact h2 (h 6 nu u h0 h1)
  · intro h N _ nu u h0 hu
    exact (named_enough lim efix h0.le u fun j => (hu j).trans h).1

lemma named_tv_iff (lim : NamedLimiter) (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (namedStep lim efix nu u) ≤ TV u) ↔ lam ≤ 1 - lim.P / 8 := by
  constructor
  · intro h
    by_contra hl
    obtain ⟨nu, u, h0, h1, -, h2⟩ := named_fails lim efix (not_le.mp hl)
    exact h2 (h 6 nu u h0 h1)
  · intro h N _ nu u h0 hu
    exact (named_enough lim efix h0.le u fun j => (hu j).trans h).2

lemma pyclawStep_named {N : ℕ} (lim : PyClawLimiter) (efix : Bool) :
    (pyclawStep lim efix : α → (ZMod N → α) → ZMod N → α) = namedStep lim.named efix := by
  cases efix
  · rw [pyclawStep_false]; cases lim <;> rfl
  · rw [pyclawStep_true]; cases lim <;> rfl

omit [LinearOrder α] [IsStrictOrderedRing α] in
lemma named_P (lim : PyClawLimiter) : (lim.named.P : α) = lim.P := by cases lim <;> rfl

/-- Headline, the range: PyClaw's order-2 step keeps every new cell between its three old cells, on all periodic data
with `nu |u j| <= lam`, exactly when `lam <= 1 - P/8`. -/
theorem pyclaw_range_iff (lim : PyClawLimiter) (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (pyclawStep lim efix nu u)) ↔ lam ≤ 1 - lim.P / 8 := by
  simp only [pyclawStep_named, ← named_P]
  exact named_range_iff lim.named efix lam

/-- Headline, the total variation. -/
theorem pyclaw_tv_iff (lim : PyClawLimiter) (efix : Bool) (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (pyclawStep lim efix nu u) ≤ TV u) ↔ lam ≤ 1 - lim.P / 8 := by
  simp only [pyclawStep_named, ← named_P]
  exact named_tv_iff lim.named efix lam

/-- Textbook superbee, entropy fix off, the range. -/
theorem superbee_range_iff (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (burgersStep superbee nu u)) ↔ lam ≤ 1 - 2 / 8 :=
  named_range_iff .superbee false lam

/-- Textbook superbee, entropy fix off, the total variation. -/
theorem superbee_tv_iff (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (burgersStep superbee nu u) ≤ TV u) ↔ lam ≤ 1 - 2 / 8 :=
  named_tv_iff .superbee false lam

/-- Textbook superbee, entropy fix on, the range. -/
theorem superbee_fix_range_iff (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      InRange u (burgersStepFix superbee nu u)) ↔ lam ≤ 1 - 2 / 8 :=
  named_range_iff .superbee true lam

/-- Textbook superbee, entropy fix on, the total variation. -/
theorem superbee_fix_tv_iff (lam : α) :
    (∀ (N : ℕ) [NeZero N] (nu : α) (u : ZMod N → α), 0 < nu → (∀ j, nu * |u j| ≤ lam) →
      TV (burgersStepFix superbee nu u) ≤ TV u) ↔ lam ≤ 1 - 2 / 8 :=
  named_tv_iff .superbee true lam

end OrderTwoLimit
