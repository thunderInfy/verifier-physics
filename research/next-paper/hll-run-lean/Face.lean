import Flux
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Ring

/-!
# One face

`S` bounds `|u| + c` in the two cells of the face. Then the two speeds `p`, `q` of the flux lie in `[0, S]`, and the
depth flux `F` satisfies `-(S - uR) / 2 * hR <= F <= (S + uL) / 2 * hL`: a cell loses at most that much through a face.
The bounds are strict when the other cell gives something back.
-/

namespace OneStep

/-- Roe's mean speeds stay below `S`. Here `r = √g`, and `a`, `b` are the roots of the two depths. -/
theorem mean_le {r a b u v S : ℝ} (hr : 0 < r) (ha : 0 < a) (hb : 0 < b) (hu : |u| + r * a ≤ S)
    (hv : |v| + r * b ≤ S) : |(u * a + v * b) / (a + b)| + r * √((a ^ 2 + b ^ 2) / 2) ≤ S := by
  have hab : 0 < a + b := by positivity
  have h1 : |(u * a + v * b) / (a + b)| ≤ S - r * ((a ^ 2 + b ^ 2) / (a + b)) := by
    rw [abs_div, abs_of_pos hab, div_le_iff₀ hab]
    have e : (S - r * ((a ^ 2 + b ^ 2) / (a + b))) * (a + b) = (S - r * a) * a + (S - r * b) * b := by
      field_simp
      ring
    rw [e]
    calc |u * a + v * b| ≤ |u * a| + |v * b| := abs_add_le _ _
      _ = |u| * a + |v| * b := by rw [abs_mul, abs_mul, abs_of_pos ha, abs_of_pos hb]
      _ ≤ _ := add_le_add (mul_le_mul_of_nonneg_right (by linarith) ha.le)
        (mul_le_mul_of_nonneg_right (by linarith) hb.le)
  have h2 : √((a ^ 2 + b ^ 2) / 2) ≤ (a ^ 2 + b ^ 2) / (a + b) := by
    rw [Real.sqrt_le_left (by positivity), div_pow, div_le_div_iff₀ (by positivity) (by positivity)]
    nlinarith [mul_nonneg (by positivity : 0 ≤ a ^ 2 + b ^ 2) (sq_nonneg (a - b))]
  have := mul_le_mul_of_nonneg_left h2 hr.le
  linarith

/-- The same in the terms of the file. -/
theorem uBar_cBar_le {g S : ℝ} {U V : State} (hg : 0 < g) (hU : 0 < U.1) (hV : 0 < V.1)
    (sU : |vel U| + √(g * U.1) ≤ S) (sV : |vel V| + √(g * V.1) ≤ S) : |uBar U V| + cBar g U V ≤ S := by
  have ha := Real.sqrt_pos.2 hU
  have hb := Real.sqrt_pos.2 hV
  have qa := Real.sq_sqrt hU.le
  have qb := Real.sq_sqrt hV.le
  rw [Real.sqrt_mul hg.le] at sU sV
  have key := mean_le (Real.sqrt_pos.2 hg) ha hb sU sV
  have e1 : vel U * √U.1 = U.2 / √U.1 := by
    rw [vel, div_mul_eq_mul_div, div_eq_div_iff hU.ne' ha.ne', mul_assoc, ← sq, qa]
  have e2 : vel V * √V.1 = V.2 / √V.1 := by
    rw [vel, div_mul_eq_mul_div, div_eq_div_iff hV.ne' hb.ne', mul_assoc, ← sq, qb]
  rwa [e1, e2, qa, qb, ← Real.sqrt_mul hg.le, ← mul_div_assoc] at key

theorem toRight_le {g S : ℝ} {U V : State} (hg : 0 < g) (hU : 0 < U.1) (hV : 0 < V.1)
    (sU : |vel U| + √(g * U.1) ≤ S) (sV : |vel V| + √(g * V.1) ≤ S) : toRight g U V ≤ S := by
  have h := uBar_cBar_le hg hU hV sU sV
  refine max_le (max_le ?_ ?_) ?_
  · linarith [le_abs_self (uBar U V)]
  · linarith [le_abs_self (vel V)]
  · linarith [abs_nonneg (vel V), Real.sqrt_nonneg (g * V.1)]

theorem toLeft_le {g S : ℝ} {U V : State} (hg : 0 < g) (hU : 0 < U.1) (hV : 0 < V.1)
    (sU : |vel U| + √(g * U.1) ≤ S) (sV : |vel V| + √(g * V.1) ≤ S) : toLeft g U V ≤ S := by
  have h := uBar_cBar_le hg hU hV sU sV
  refine max_le (max_le ?_ ?_) ?_
  · linarith [neg_abs_le (uBar U V)]
  · linarith [neg_abs_le (vel U)]
  · linarith [abs_nonneg (vel V), Real.sqrt_nonneg (g * V.1)]

/-- `p (S - u) + q (S + u) - 2 p q >= 0` for `p`, `q` in `[0, S]` and `|u| <= S`. -/
theorem corners {p q u S : ℝ} (hS : 0 < S) (hp : 0 ≤ p) (hq : 0 ≤ q) (hpS : p ≤ S) (hqS : q ≤ S) (hu : |u| ≤ S) :
    0 ≤ p * (S - u) + q * (S + u) - 2 * p * q := by
  obtain ⟨h1, h2⟩ := abs_le.1 hu
  refine nonneg_of_mul_nonneg_right (a := S) ?_ hS
  have e : S * (p * (S - u) + q * (S + u) - 2 * p * q) = (S - u) * p * (S - q) + (S + u) * q * (S - p) := by ring
  rw [e]
  exact add_nonneg (mul_nonneg (mul_nonneg (by linarith) hp) (by linarith))
    (mul_nonneg (mul_nonneg (by linarith) hq) (by linarith))

/-- The most that the left cell loses through the face. Strict when `q > 0`. -/
theorem flux_upper {p q u v h k S : ℝ} (hS : 0 < S) (hp : 0 ≤ p) (hq : 0 ≤ q) (hpq : 0 < p + q) (hpS : p ≤ S)
    (hqS : q ≤ S) (hu : |u| ≤ S) (hh : 0 < h) (hk : 0 < k) (hv : v < p) :
    (p * (h * u) + q * (k * v) - p * q * (k - h)) / (p + q) ≤ (S + u) / 2 * h ∧
      (0 < q → (p * (h * u) + q * (k * v) - p * q * (k - h)) / (p + q) < (S + u) / 2 * h) := by
  have e : (S + u) / 2 * h * (p + q) - (p * (h * u) + q * (k * v) - p * q * (k - h)) =
      h * (p * (S - u) + q * (S + u) - 2 * p * q) / 2 + q * (k * (p - v)) := by ring
  have h1 := mul_nonneg hh.le (corners hS hp hq hpS hqS hu)
  have h2 : 0 < k * (p - v) := mul_pos hk (by linarith)
  constructor
  · rw [div_le_iff₀ hpq]
    linarith [mul_nonneg hq h2.le]
  · intro h0
    rw [div_lt_iff₀ hpq]
    linarith [mul_pos h0 h2]

/-- The most that the right cell loses through the face. Strict when `p > 0`. -/
theorem flux_lower {p q u v h k S : ℝ} (hS : 0 < S) (hp : 0 ≤ p) (hq : 0 ≤ q) (hpq : 0 < p + q) (hpS : p ≤ S)
    (hqS : q ≤ S) (hv : |v| ≤ S) (hh : 0 < h) (hk : 0 < k) (hu : -u < q) :
    -((S - v) / 2 * k) ≤ (p * (h * u) + q * (k * v) - p * q * (k - h)) / (p + q) ∧
      (0 < p → -((S - v) / 2 * k) < (p * (h * u) + q * (k * v) - p * q * (k - h)) / (p + q)) := by
  have e : (p * (h * u) + q * (k * v) - p * q * (k - h)) - -((S - v) / 2 * k) * (p + q) =
      k * (p * (S - v) + q * (S + v) - 2 * p * q) / 2 + p * (h * (u + q)) := by ring
  have h1 := mul_nonneg hk.le (corners hS hp hq hpS hqS hv)
  have h2 : 0 < h * (u + q) := mul_pos hh (by linarith)
  constructor
  · rw [le_div_iff₀ hpq]
    linarith [mul_nonneg hp h2.le]
  · intro h0
    rw [lt_div_iff₀ hpq]
    linarith [mul_pos h0 h2]

end OneStep
