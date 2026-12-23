import CertClosing

/-!
# Polynomial inequalities for case 3

Each inequality is a sum of products of its hypotheses, which are given to `linarith`. `times hcc` multiplies
`2 c^2 = 1 + t^2`. The products were found by a numerical linear program; Lean checks the identity exactly.
-/

namespace OneStep

/-- The first wave runs to the left with `a ≤ 0`; `e ≤ t`. -/
theorem cert_3b_neg {t c e W : ℝ} (t0 : 0 ≤ t) (t1 : 0 ≤ 1 - t) (cb : 0 ≤ 2 * c - 1 - t) (e0 : 0 ≤ e)
    (h : 0 ≤ t - e) (w0 : 0 ≤ W - 1) (w3 : 0 ≤ W - t - (1 + t) * e) (hcc : 2 * c ^ 2 = 1 + t ^ 2) :
    0 ≤ W - (c * (1 - t ^ 2) + t * (1 + t) * e) := by
  linarith [w0, w3, mul_nonneg t0 h, mul_nonneg t0 w3, mul_nonneg t1 w0, mul_nonneg (mul_nonneg t0 t0) h,
    mul_nonneg (mul_nonneg t1 t1) e0, mul_nonneg (mul_nonneg t1 cb) cb, times hcc (1), times hcc (t)]

/-- The first wave runs to the left with `a ≥ 0`, the second to the right. -/
theorem cert_3b_pos {t c a e : ℝ} (t0 : 0 ≤ t) (t1 : 0 ≤ 1 - t) (ct : 0 ≤ c - t) (c1 : 0 ≤ 1 - c)
    (cb : 0 ≤ 2 * c - 1 - t) (e0 : 0 ≤ e) (a0 : 0 ≤ a) (h1 : 0 ≤ a - e + t) (h2 : 0 ≤ 2 * c - t - a - e)
    (h3 : 0 ≤ c - a) (hcc : 2 * c ^ 2 = 1 + t ^ 2) :
    0 ≤ c * (1 + 2 * a + 2 * t * e) - (a + c) * (c * (1 - t ^ 2) + t * (1 + t) * e) := by
  linarith [t0, e0, a0, mul_nonneg t0 h1, mul_nonneg a0 h1, mul_nonneg (mul_nonneg t0 e0) h2,
    mul_nonneg (mul_nonneg t0 e0) h3, mul_nonneg (mul_nonneg t0 a0) h2, mul_nonneg (mul_nonneg t0 h1) h1,
    mul_nonneg (mul_nonneg t1 t1) cb, mul_nonneg (mul_nonneg (mul_nonneg t0 t0) t0) t0,
    mul_nonneg (mul_nonneg (mul_nonneg t0 t0) t0) h1, mul_nonneg (mul_nonneg (mul_nonneg t0 t0) t0) h2,
    mul_nonneg (mul_nonneg (mul_nonneg t0 t0) e0) h2, mul_nonneg (mul_nonneg (mul_nonneg t0 t0) a0) h2,
    mul_nonneg (mul_nonneg (mul_nonneg t0 t0) h1) h1, mul_nonneg (mul_nonneg (mul_nonneg t0 t1) t1) h2,
    mul_nonneg (mul_nonneg (mul_nonneg t0 t1) cb) cb, mul_nonneg (mul_nonneg (mul_nonneg t1 t1) t1) cb,
    mul_nonneg (mul_nonneg (mul_nonneg t1 t1) t1) e0, mul_nonneg (mul_nonneg (mul_nonneg t1 t1) c1) cb,
    mul_nonneg (mul_nonneg (mul_nonneg t1 t1) cb) h1, mul_nonneg (mul_nonneg (mul_nonneg t1 t1) h1) h3,
    mul_nonneg (mul_nonneg (mul_nonneg t1 cb) cb) h2, mul_nonneg (mul_nonneg (mul_nonneg t1 cb) cb) h3,
    mul_nonneg (mul_nonneg (mul_nonneg ct ct) cb) h1, mul_nonneg (mul_nonneg (mul_nonneg cb cb) cb) cb,
    times hcc (1), times hcc (e), times hcc (a), times hcc (c), times hcc (c*e), times hcc (c*a), times hcc (c^2),
    times hcc (t), times hcc (t*e), times hcc (t*a), times hcc (t*c), times hcc (t^2)]

/-- The first wave is fixed, `N = e + a ≥ 0`. -/
theorem cert_3c_pos {t c N : ℝ} (t0 : 0 ≤ t) (t1 : 0 ≤ 1 - t) (ct : 0 ≤ c - t) (c1 : 0 ≤ 1 - c)
    (cb : 0 ≤ 2 * c - 1 - t) (N0 : 0 ≤ N) (h : 0 ≤ 2 * c - t - N) (hcc : 2 * c ^ 2 = 1 + t ^ 2) :
    0 ≤ 9 / 2 * (2 * c - t) * (1 + 2 * N) - (N + 2 * c - t) ^ 2 * (3 - t) := by
  linarith [t0, mul_nonneg t0 t1, mul_nonneg t0 N0, mul_nonneg N0 h, mul_nonneg (mul_nonneg t0 t1) ct,
    mul_nonneg (mul_nonneg t0 t1) cb, mul_nonneg (mul_nonneg t0 cb) N0, mul_nonneg (mul_nonneg t0 N0) N0,
    mul_nonneg (mul_nonneg c1 c1) cb, mul_nonneg (mul_nonneg cb cb) cb, times hcc (1), times hcc (c),
    times hcc (t)]

/-- The first wave is fixed, `N = e + a ≤ 0`. -/
theorem cert_3c_neg {t c : ℝ} (t0 : 0 ≤ t) (t1 : 0 ≤ 1 - t) (cb : 0 ≤ 2 * c - 1 - t) (hcc : 2 * c ^ 2 = 1 + t ^ 2) :
    0 ≤ 9 / 2 - (1 + t) * (2 * c - t) := by
  linarith [t1, mul_nonneg t0 t1, mul_nonneg cb cb, times hcc (1)]

/-- The first wave is fixed, `a = 0` and `t ≤ e ≤ c`. -/
theorem cert_3c_zero {t c e W : ℝ} (t0 : 0 ≤ t) (t1 : 0 ≤ 1 - t) (ct : 0 ≤ c - t) (c1 : 0 ≤ 1 - c)
    (cb : 0 ≤ 2 * c - 1 - t) (h1 : 0 ≤ e - t) (h2 : 0 ≤ c - e) (w0 : 0 ≤ W - 1) (w3 : 0 ≤ W - t - (1 + t) * e)
    (hcc : 2 * c ^ 2 = 1 + t ^ 2) :
    0 ≤ 9 / 2 * c * W - (5 * c - t) * (c * (1 - t ^ 2) + t * (1 + t) * e) := by
  linarith [w0, w3, mul_nonneg t0 h2, mul_nonneg t0 w0, mul_nonneg t0 w3, mul_nonneg t1 h1,
    mul_nonneg (mul_nonneg t0 t0) w3, mul_nonneg (mul_nonneg t1 cb) w0, mul_nonneg (mul_nonneg cb cb) cb,
    mul_nonneg (mul_nonneg (mul_nonneg t0 t0) t0) t0, mul_nonneg (mul_nonneg (mul_nonneg t0 t0) t0) h2,
    mul_nonneg (mul_nonneg (mul_nonneg t0 t0) t0) w3, mul_nonneg (mul_nonneg (mul_nonneg t0 t0) t1) w0,
    mul_nonneg (mul_nonneg (mul_nonneg t0 t1) cb) w3, mul_nonneg (mul_nonneg (mul_nonneg t1 t1) t1) w0,
    mul_nonneg (mul_nonneg (mul_nonneg t1 t1) ct) h1, mul_nonneg (mul_nonneg (mul_nonneg t1 t1) cb) h1,
    mul_nonneg (mul_nonneg (mul_nonneg t1 c1) cb) w0, mul_nonneg (mul_nonneg (mul_nonneg t1 cb) cb) cb,
    mul_nonneg (mul_nonneg (mul_nonneg t1 cb) cb) h2, mul_nonneg (mul_nonneg (mul_nonneg ct cb) cb) h2,
    mul_nonneg (mul_nonneg (mul_nonneg c1 c1) cb) w0, mul_nonneg (mul_nonneg (mul_nonneg c1 c1) cb) w3,
    mul_nonneg (mul_nonneg (mul_nonneg cb cb) cb) w3, times hcc (1), times hcc (W), times hcc (e), times hcc (c),
    times hcc (c*W), times hcc (c*e), times hcc (c^2), times hcc (t), times hcc (t*W), times hcc (t*e),
    times hcc (t*c), times hcc (t*c*e), times hcc (t^2), times hcc (t^2*e)]

/-- The first wave runs to the left and the second is fixed. -/
theorem cert_3d {t c v : ℝ} (t0 : 0 ≤ t) (t1 : 0 ≤ 1 - t) (ct : 0 ≤ c - t) (c1 : 0 ≤ 1 - c) (cb : 0 ≤ 2 * c - 1 - t)
    (h1 : 0 ≤ v + t) (h2 : 0 ≤ t - v) (hcc : 2 * c ^ 2 = 1 + t ^ 2) :
    0 ≤ c - (2 * t ^ 2 * v * c - (1 + t) * t * (v + t) ^ 2 / 4 + (1 + t) * (c - 2 * t * c + t ^ 2) * (v + t) / 2) := by
  linarith [cb, h2, mul_nonneg t1 t1, mul_nonneg h1 h2, mul_nonneg h2 h2, mul_nonneg (mul_nonneg t0 h1) h2,
    mul_nonneg (mul_nonneg t1 t1) cb, mul_nonneg (mul_nonneg h1 h1) h1, mul_nonneg (mul_nonneg h2 h2) h2,
    mul_nonneg (mul_nonneg (mul_nonneg t0 t0) t0) h2, mul_nonneg (mul_nonneg (mul_nonneg t1 t1) t1) cb,
    mul_nonneg (mul_nonneg (mul_nonneg t1 t1) c1) cb, mul_nonneg (mul_nonneg (mul_nonneg t1 t1) cb) h2,
    mul_nonneg (mul_nonneg (mul_nonneg t1 ct) cb) h2, mul_nonneg (mul_nonneg (mul_nonneg ct cb) cb) h2,
    mul_nonneg (mul_nonneg (mul_nonneg c1 cb) cb) cb, mul_nonneg (mul_nonneg (mul_nonneg h1 h1) h1) h1,
    mul_nonneg (mul_nonneg (mul_nonneg h1 h1) h2) h2, mul_nonneg (mul_nonneg (mul_nonneg h1 h2) h2) h2,
    mul_nonneg (mul_nonneg (mul_nonneg h2 h2) h2) h2, times hcc (1), times hcc (v), times hcc (c), times hcc (c*v),
    times hcc (c^2), times hcc (t), times hcc (t*v), times hcc (t*c), times hcc (t^2)]

/-- Both waves are fixed, at the edge `N = 2c - t`. -/
theorem cert_3e_low {t c : ℝ} (t0 : 0 ≤ t) (t1 : 0 ≤ 1 - t) (c1 : 0 ≤ 1 - c) (cb : 0 ≤ 2 * c - 1 - t)
    (hcc : 2 * c ^ 2 = 1 + t ^ 2) :
    0 ≤ 9 / 8 * (1 + 2 * (2 * c - t)) - (2 * c - t) * (3 - t) := by
  linarith [t0, mul_nonneg t0 t1, mul_nonneg t0 cb, mul_nonneg c1 c1, times hcc (1)]

end OneStep
