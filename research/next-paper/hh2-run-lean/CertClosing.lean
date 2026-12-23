import Mathlib.Data.Real.Basic
import Mathlib.Tactic.Linarith

/-!
# Polynomial inequalities for case 1

Each inequality is a sum of products of its hypotheses, which are given to `linarith`. `times hcc` multiplies
`2 c^2 = 1 + t^2`. The products were found by a numerical linear program; Lean checks the identity exactly.
-/

namespace OneStep

theorem times {x y : ℝ} (h : x = y) (z : ℝ) : x * z = y * z := by rw [h]

/-- Both waves run to the left and none is fixed. -/
theorem cert_1_both {t c a e W : ℝ} (t0 : 0 ≤ t) (t1 : 0 ≤ 1 - t) (ct : 0 ≤ c - t) (cb : 0 ≤ 2 * c - 1 - t)
    (e0 : 0 ≤ -e) (w1 : 0 ≤ W - 1 - 2 * a - 2 * t * e) (h : 0 ≤ a - c) (hcc : 2 * c ^ 2 = 1 + t ^ 2) :
    0 ≤ W - 2 * a * (1 - t ^ 2) - 2 * t * (1 + t) * e := by
  linarith [t0, w1, mul_nonneg t0 t0, mul_nonneg (mul_nonneg t0 t0) t0, mul_nonneg (mul_nonneg t0 t0) e0,
    mul_nonneg (mul_nonneg t0 t0) h, mul_nonneg (mul_nonneg t1 t1) cb, mul_nonneg (mul_nonneg t1 cb) cb,
    mul_nonneg (mul_nonneg ct ct) cb, times hcc (1), times hcc (c), times hcc (t)]

/-- Only the first wave runs to the left; it is not fixed. -/
theorem cert_1_left {t c a e W : ℝ} (t0 : 0 ≤ t) (t1 : 0 ≤ 1 - t) (c1 : 0 ≤ 1 - c) (cb : 0 ≤ 2 * c - 1 - t)
    (e0 : 0 ≤ -e) (w0 : 0 ≤ W - 1) (w1 : 0 ≤ W - 1 - 2 * a - 2 * t * e) (w2 : 0 ≤ W - t - 2 * a - (t - 1) * e)
    (m0 : 0 ≤ a + c) (hcc : 2 * c ^ 2 = 1 + t ^ 2) :
    0 ≤ W - (a + c) * (1 - t ^ 2) := by
  linarith [w0, w2, mul_nonneg t0 w2, mul_nonneg t1 e0, mul_nonneg t1 w1, mul_nonneg (mul_nonneg t0 t0) m0,
    mul_nonneg (mul_nonneg t0 t1) t1, mul_nonneg (mul_nonneg t1 t1) e0, mul_nonneg (mul_nonneg t1 cb) cb,
    mul_nonneg (mul_nonneg c1 c1) c1, times hcc (1), times hcc (c), times hcc (t)]

/-- Only the first wave counts, fixed with the gap to the left cell. -/
theorem cert_1_fixL {t a e W : ℝ} (t0 : 0 ≤ t) (w0 : 0 ≤ W - 1) (w1 : 0 ≤ W - 1 - 2 * a - 2 * t * e)
    (m0 : 0 ≤ 1 + a + t * e) :
    0 ≤ W - (1 + a + t * e) / 2 * (1 - t ^ 2) := by
  linarith [w0, w1, mul_nonneg (mul_nonneg t0 t0) m0]

/-- Only the first wave counts, fixed with the gap to the right cell. -/
theorem cert_1_fixR {t c a e W : ℝ} (t0 : 0 ≤ t) (t1 : 0 ≤ 1 - t) (c1 : 0 ≤ 1 - c) (e0 : 0 ≤ -e) (w0 : 0 ≤ W - 1)
    (w1 : 0 ≤ W - 1 - 2 * a - 2 * t * e) (m0 : 0 ≤ a + e + 2 * c - t) :
    0 ≤ W - (a + e + 2 * c - t) / 2 * (1 - t ^ 2) := by
  linarith [e0, w0, w1, mul_nonneg t0 m0, mul_nonneg t1 e0, mul_nonneg t1 w0, mul_nonneg t1 w1,
    mul_nonneg (mul_nonneg t0 t0) m0, mul_nonneg (mul_nonneg t0 t1) t1, mul_nonneg (mul_nonneg c1 c1) c1]

/-- Both waves count, the first is fixed with the gap to the left cell. -/
theorem cert_1_fixL_both {t c a e W : ℝ} (t0 : 0 ≤ t) (t1 : 0 ≤ 1 - t) (cb : 0 ≤ 2 * c - 1 - t) (e0 : 0 ≤ -e)
    (w0 : 0 ≤ W - 1) (w1 : 0 ≤ W - 1 - 2 * a - 2 * t * e) (w2 : 0 ≤ W - t - 2 * a - (t - 1) * e) (h : 0 ≤ a - c) :
    0 ≤ W - ((1 + a + t * e) / 2 + a - c) * (1 - t ^ 2) := by
  linarith [cb, t0, w0, w2, mul_nonneg t0 t0, mul_nonneg t1 e0, mul_nonneg t1 w1, mul_nonneg (mul_nonneg t0 t0) t1,
    mul_nonneg (mul_nonneg t0 t0) w0, mul_nonneg (mul_nonneg t0 t0) h, mul_nonneg (mul_nonneg t0 t1) w1]

/-- Both waves count, the first is fixed with the gap to the right cell. -/
theorem cert_1_fixR_both {t c a e W : ℝ} (t0 : 0 ≤ t) (t1 : 0 ≤ 1 - t) (ct : 0 ≤ c - t) (cb : 0 ≤ 2 * c - 1 - t)
    (e0 : 0 ≤ -e) (w0 : 0 ≤ W - 1) (w1 : 0 ≤ W - 1 - 2 * a - 2 * t * e) (w2 : 0 ≤ W - t - 2 * a - (t - 1) * e)
    (h : 0 ≤ a - c) (hcc : 2 * c ^ 2 = 1 + t ^ 2) :
    0 ≤ W - ((a + e + 2 * c - t) / 2 + a - c) * (1 - t ^ 2) := by
  linarith [t0, w2, mul_nonneg t0 w0, mul_nonneg t0 w2, mul_nonneg t1 e0, mul_nonneg t1 w1,
    mul_nonneg (mul_nonneg t0 t0) t0, mul_nonneg (mul_nonneg t0 t0) h, mul_nonneg (mul_nonneg t1 t1) cb,
    mul_nonneg (mul_nonneg t1 t1) e0, mul_nonneg (mul_nonneg t1 t1) h, mul_nonneg (mul_nonneg t1 cb) cb,
    mul_nonneg (mul_nonneg ct ct) cb, times hcc (1), times hcc (c), times hcc (t)]

end OneStep
