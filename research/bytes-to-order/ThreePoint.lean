import OneSpec
import Mathlib.Analysis.Calculus.Taylor
import Mathlib.Analysis.Calculus.IteratedDeriv.Lemmas

/-!
# Moments decide the order of a linear three-point step

`three_point_defect` is the general lemma: a step `cL v(x-h) + c0 v(x) + cR v(x+h)` whose moments of degree 0 to `p`
are those of the shift by `-nu h` has a one-step error of `C h^(p+1)`. For `p = 2` the conditions are
`cL + c0 + cR = 1`, `cR - cL = -nu` and `cL + cR = nu^2`. `order_of_moments` puts it in the form of `Order`, and
`not_order_of_moment` is the converse for one wrong moment. No scheme is mentioned.
-/

namespace BytesToOrder
open Finset

/-- Taylor's theorem on both sides of `x`, for every degree `p`. -/
theorem taylor_bound {p : ℕ} {v : ℝ → ℝ} {M : ℝ} (hv : ContDiff ℝ (p+1) v)
    (bound : ∀ x, |iteratedDeriv (p+1) v x| ≤ M) (x t : ℝ) :
    |v (x + t) - ∑ k ∈ range (p+1), iteratedDeriv k v x / (Nat.factorial k : ℝ) * t^k| ≤
      M / (Nat.factorial (p+1) : ℝ) * |t|^(p+1) := by
  by_cases hz : x = x + t
  · have : t = 0 := by linarith
    subst this
    simp [sum_range_succ']
  obtain ⟨y, _, hy⟩ := taylor_mean_remainder_lagrange_iteratedDeriv (n := p) hz hv.contDiffOn
  have unique : UniqueDiffOn ℝ (Set.uIcc x (x+t)) := uniqueDiffOn_Icc (by grind)
  have poly : taylorWithinEval v p (Set.uIcc x (x+t)) x (x+t) =
      ∑ k ∈ range (p+1), iteratedDeriv k v x / (Nat.factorial k : ℝ) * t^k := by
    rw [taylor_within_apply]
    refine sum_congr rfl fun k hk => ?_
    have hk' : k ≤ p := Nat.lt_succ_iff.mp (mem_range.mp hk)
    rw [iteratedDerivWithin_eq_iteratedDeriv unique
      (hv.of_le (by exact_mod_cast Nat.le_succ_of_le hk' : (k : WithTop ℕ∞) ≤ p+1)).contDiffAt Set.left_mem_uIcc,
      add_sub_cancel_left, smul_eq_mul]
    ring
  rw [poly, add_sub_cancel_left] at hy
  rw [hy, abs_div, abs_mul, abs_pow,
    abs_of_nonneg (show 0 ≤ (Nat.factorial (p+1) : ℝ) by positivity), div_mul_eq_mul_div]
  exact div_le_div_of_nonneg_right
    (mul_le_mul_of_nonneg_right (bound y) (by positivity)) (by positivity)

theorem three_point_defect {p : ℕ} {cL c0 cR nu : ℝ}
    (moments : ∀ j ≤ p, cL * (-1)^j + c0 * 0^j + cR = (-nu)^j)
    {v : ℝ → ℝ} {M : ℝ} (hv : ContDiff ℝ (p+1) v) (bound : ∀ x, |iteratedDeriv (p+1) v x| ≤ M) :
    ∃ C, ∀ h x, 0 < h → |v (x - nu*h) - (cL * v (x-h) + c0 * v x + cR * v (x+h))| ≤ C * h^(p+1) := by
  let K := M / (Nat.factorial (p+1) : ℝ)
  refine ⟨K * |nu|^(p+1) + |cL| * K + |cR| * K, fun h x hh => ?_⟩
  let D (k : ℕ) := iteratedDeriv k v x / (Nat.factorial k : ℝ)
  let P (t : ℝ) := ∑ k ∈ range (p+1), D k * t^k
  let e (t : ℝ) := v (x + t) - P t
  have rem (t : ℝ) : |e t| ≤ K * |t|^(p+1) := taylor_bound hv bound x t
  have zero : e 0 = 0 := by simp [e, P, D, sum_range_succ']
  have cancel : P (-(nu*h)) = cL * P (-h) + c0 * P 0 + cR * P h := by
    simp only [P, mul_sum, ← sum_add_distrib]
    refine sum_congr rfl fun k hk => ?_
    have m := moments k (Nat.lt_succ_iff.mp (mem_range.mp hk))
    rw [show (0:ℝ)^k = 0^k * h^k by rw [← mul_pow, zero_mul], show -(nu*h) = (-nu) * h by ring,
      show -h = (-1) * h by ring, mul_pow, mul_pow, ← m]
    ring
  have split : v (x - nu*h) - (cL * v (x-h) + c0 * v x + cR * v (x+h)) =
      e (-(nu*h)) - cL * e (-h) - cR * e h := by
    have : v x = P 0 := by simpa [e, sub_eq_zero] using zero
    simp only [e, cancel, sub_eq_add_neg, this]
    ring
  have b1 := rem (-(nu*h))
  have b2 := mul_le_mul_of_nonneg_left (rem (-h)) (abs_nonneg cL)
  have b3 := mul_le_mul_of_nonneg_left (rem h) (abs_nonneg cR)
  rw [abs_neg, abs_mul, abs_of_pos hh, mul_pow] at b1
  rw [abs_neg, abs_of_pos hh, ← abs_mul] at b2
  rw [abs_of_pos hh, ← abs_mul] at b3
  rw [split]
  calc
    _ ≤ |e (-(nu*h))| + |cL * e (-h)| + |cR * e h| :=
      (abs_sub _ _).trans (add_le_add_left (abs_sub _ _) _)
    _ ≤ _ := by linarith

/-- The step is linear in its three values; its coefficients are its values at the unit vectors. -/
def Spec.Linear (s : Spec) : Prop :=
  ∀ lam l u r, s.step lam l u r = s.step lam 1 0 0 * l + s.step lam 0 1 0 * u + s.step lam 0 0 1 * r

/-- The moment of degree `j` of the step at `lam`. -/
noncomputable def Spec.moment (s : Spec) (lam : ℝ) (j : ℕ) : ℝ :=
  s.step lam 1 0 0 * (-1)^j + s.step lam 0 1 0 * 0^j + s.step lam 0 0 1

theorem order_of_moments {s : Spec} {p : ℕ} (linear : s.Linear)
    (moments : ∀ lam, lam ≠ 0 → ∀ j ≤ p, s.moment lam j = (-(s.a*lam))^j) : Order s p := by
  intro v M hv bound lam hlam
  obtain ⟨C, hC⟩ := three_point_defect (moments lam hlam) hv bound
  exact ⟨C, fun h x hh => by rw [linear]; exact hC h x hh⟩

/-- One wrong moment of degree `p` at one `lam` refutes order `p`, by `v x = x^p` at `x = 0`. -/
theorem not_order_of_moment {s : Spec} {p : ℕ} (hp : p ≠ 0) (linear : s.Linear) {lam : ℝ} (hlam : lam ≠ 0)
    (wrong : s.moment lam p ≠ (-(s.a*lam))^p) : ¬ Order s p := by
  intro order
  obtain ⟨C, hC⟩ := order (fun x => x^p) 0 (contDiff_id.pow p)
    (fun x => by rw [iteratedDeriv_pow]; simp) lam hlam
  let d := |(-(s.a*lam))^p - s.moment lam p|
  have hd : 0 < d := abs_pos.mpr (sub_ne_zero.mpr wrong.symm)
  have small (h : ℝ) (hh : 0 < h) : d ≤ C * h := by
    have b := hC h 0 hh
    have eq : (0 - s.a*lam*h)^p - s.step lam ((0-h)^p) (0^p) ((0+h)^p) =
        ((-(s.a*lam))^p - s.moment lam p) * h^p := by
      rw [linear, Spec.moment, show 0 - s.a*lam*h = -(s.a*lam) * h by ring, show 0 - h = (-1) * h by ring,
        zero_add, mul_pow, mul_pow, zero_pow hp]
      ring
    simp only [eq, abs_mul, abs_of_pos (pow_pos hh p)] at b
    rw [pow_succ, mul_comm (h^p) h, ← mul_assoc] at b
    exact le_of_mul_le_mul_right b (pow_pos hh p)
  have h1 := small (d / (2 * (|C| + 1))) (by positivity)
  have h2 : C * (d / (2 * (|C| + 1))) ≤ d / 2 := by
    rw [mul_div_assoc', div_le_div_iff₀ (by positivity) (by norm_num)]
    nlinarith [le_abs_self C, abs_nonneg C]
  linarith

end BytesToOrder
