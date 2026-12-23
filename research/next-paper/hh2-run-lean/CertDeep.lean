import CertClosing

/-!
# Polynomial inequalities for case 2

Each inequality is a sum of products of its hypotheses, which are given to `linarith`. `times hcc` multiplies
`2 c^2 = 1 + t^2`. The products were found by a numerical linear program; Lean checks the identity exactly.
-/

namespace OneStep

/-- The gap of the first wave to the left cell is the larger one (for `t ≤ 2`). -/
theorem cert_2_gap {t c : ℝ} (t1 : 0 ≤ t - 1) (c1 : 0 ≤ c - 1) (cb : 0 ≤ 2 * c - 1 - t)
    (hcc : 2 * c ^ 2 = 1 + t ^ 2) :
    0 ≤ 1 - c * (2 - t) := by
  linarith [t1, mul_nonneg t1 c1, mul_nonneg t1 cb, mul_nonneg c1 cb, times hcc (1)]

/-- The first wave runs to the left, `a = -w ≤ 0`. -/
theorem cert_2a_neg {t c a e W : ℝ} (t1 : 0 ≤ t - 1) (tc : 0 ≤ t - c) (cb : 0 ≤ 2 * c - 1 - t) (w : 0 ≤ -a)
    (m0 : 0 ≤ a + c) (h : 0 ≤ a - t * e - 1 + 2 * c) (w0 : 0 ≤ W - 1) (w1 : 0 ≤ W - 1 - 2 * a - 2 * t * e)
    (hcc : 2 * c ^ 2 = 1 + t ^ 2) :
    0 ≤ c * W - (a + c) * (c * (1 - t ^ 2) + t * (1 + t) * e) := by
  linarith [w, w0, mul_nonneg t1 w0, mul_nonneg cb w0, mul_nonneg w w0, mul_nonneg m0 h, mul_nonneg m0 w1,
    mul_nonneg (mul_nonneg t1 t1) m0, mul_nonneg (mul_nonneg t1 w) m0, mul_nonneg (mul_nonneg t1 m0) h,
    mul_nonneg (mul_nonneg cb cb) m0, mul_nonneg (mul_nonneg (mul_nonneg t1 t1) t1) m0,
    mul_nonneg (mul_nonneg (mul_nonneg t1 t1) cb) m0, mul_nonneg (mul_nonneg (mul_nonneg t1 tc) cb) m0,
    times hcc (1), times hcc (a), times hcc (c), times hcc (t), times hcc (t*a), times hcc (t*c), times hcc (t^2)]

/-- The first wave runs to the left, `a ≥ 0`, and `q = t e ≤ 2c - 1`. -/
theorem cert_2a_pos {t c a q : ℝ} (t1 : 0 ≤ t - 1) (tc : 0 ≤ t - c) (c1 : 0 ≤ c - 1) (cb : 0 ≤ 2 * c - 1 - t)
    (a0 : 0 ≤ a) (hq : 0 ≤ 2 * c - 1 - q) (hcc : 2 * c ^ 2 = 1 + t ^ 2) :
    0 ≤ c - 2 * t * c * (q - t * a) + (c - a) * (1 + t) * (c * (t - 1) + q) := by
  linarith [t1, mul_nonneg t1 t1, mul_nonneg t1 hq, mul_nonneg a0 hq, mul_nonneg (mul_nonneg t1 t1) t1,
    mul_nonneg (mul_nonneg t1 t1) a0, mul_nonneg (mul_nonneg t1 c1) hq, mul_nonneg (mul_nonneg t1 a0) hq,
    mul_nonneg (mul_nonneg cb cb) cb, mul_nonneg (mul_nonneg cb cb) a0,
    mul_nonneg (mul_nonneg (mul_nonneg t1 t1) t1) t1, mul_nonneg (mul_nonneg (mul_nonneg t1 t1) t1) c1,
    mul_nonneg (mul_nonneg (mul_nonneg t1 t1) t1) a0, mul_nonneg (mul_nonneg (mul_nonneg t1 t1) c1) cb,
    mul_nonneg (mul_nonneg (mul_nonneg t1 t1) c1) a0, mul_nonneg (mul_nonneg (mul_nonneg t1 tc) cb) a0,
    times hcc (1), times hcc (a), times hcc (c), times hcc (t), times hcc (t*a), times hcc (t^2)]

/-- The first wave runs to the left and the second is fixed; `t e = 2c - 1 + q`, `a = q + r`. -/
theorem cert_2a_fixed {t c q r : ℝ} (t1 : 0 ≤ t - 1) (tc : 0 ≤ t - c) (c1 : 0 ≤ c - 1) (cb : 0 ≤ 2 * c - 1 - t)
    (q0 : 0 ≤ q) (r0 : 0 ≤ r) (hv : 0 ≤ 2 * c - 1 + q - t * q - t * r) (hcc : 2 * c ^ 2 = 1 + t ^ 2) :
    0 ≤ (4 * c - 2 - r) ^ 2 * (1 + t) * (c * (t - 1) + 2 * c - 1 + q) + 4 * c * (3 * c - 2 + q) -
      8 * c * t * (2 * c - 1 + q - t * q - t * r) * (3 * c - 2 + q) := by
  linarith [t1, q0, r0, mul_nonneg t1 t1, mul_nonneg t1 q0, mul_nonneg t1 r0, mul_nonneg r0 r0, mul_nonneg hv hv,
    mul_nonneg (mul_nonneg t1 t1) t1, mul_nonneg (mul_nonneg t1 t1) q0, mul_nonneg (mul_nonneg t1 t1) r0,
    mul_nonneg (mul_nonneg t1 q0) q0, mul_nonneg (mul_nonneg t1 q0) r0, mul_nonneg (mul_nonneg t1 r0) r0,
    mul_nonneg (mul_nonneg c1 hv) hv, mul_nonneg (mul_nonneg cb cb) cb, mul_nonneg (mul_nonneg cb hv) hv,
    mul_nonneg (mul_nonneg q0 r0) r0, mul_nonneg (mul_nonneg (mul_nonneg t1 t1) t1) t1,
    mul_nonneg (mul_nonneg (mul_nonneg t1 t1) t1) q0, mul_nonneg (mul_nonneg (mul_nonneg t1 t1) t1) r0,
    mul_nonneg (mul_nonneg (mul_nonneg t1 t1) q0) q0, mul_nonneg (mul_nonneg (mul_nonneg t1 t1) q0) r0,
    mul_nonneg (mul_nonneg (mul_nonneg t1 t1) r0) r0, mul_nonneg (mul_nonneg (mul_nonneg t1 cb) cb) r0,
    mul_nonneg (mul_nonneg (mul_nonneg t1 cb) r0) hv, mul_nonneg (mul_nonneg (mul_nonneg t1 q0) r0) r0,
    mul_nonneg (mul_nonneg (mul_nonneg cb cb) q0) r0, mul_nonneg (mul_nonneg (mul_nonneg cb cb) q0) hv,
    mul_nonneg (mul_nonneg (mul_nonneg cb cb) r0) hv,
    mul_nonneg (mul_nonneg (mul_nonneg (mul_nonneg t1 t1) t1) t1) t1,
    mul_nonneg (mul_nonneg (mul_nonneg (mul_nonneg t1 t1) t1) t1) c1,
    mul_nonneg (mul_nonneg (mul_nonneg (mul_nonneg t1 t1) t1) t1) q0,
    mul_nonneg (mul_nonneg (mul_nonneg (mul_nonneg t1 t1) t1) t1) r0,
    mul_nonneg (mul_nonneg (mul_nonneg (mul_nonneg t1 t1) t1) c1) q0,
    mul_nonneg (mul_nonneg (mul_nonneg (mul_nonneg t1 t1) t1) c1) r0,
    mul_nonneg (mul_nonneg (mul_nonneg (mul_nonneg t1 t1) t1) q0) q0,
    mul_nonneg (mul_nonneg (mul_nonneg (mul_nonneg t1 t1) t1) q0) r0,
    mul_nonneg (mul_nonneg (mul_nonneg (mul_nonneg t1 t1) c1) q0) q0,
    mul_nonneg (mul_nonneg (mul_nonneg (mul_nonneg t1 t1) cb) cb) cb,
    mul_nonneg (mul_nonneg (mul_nonneg (mul_nonneg t1 t1) cb) q0) r0,
    mul_nonneg (mul_nonneg (mul_nonneg (mul_nonneg t1 tc) cb) q0) q0,
    mul_nonneg (mul_nonneg (mul_nonneg (mul_nonneg t1 cb) cb) r0) r0,
    mul_nonneg (mul_nonneg (mul_nonneg (mul_nonneg tc cb) cb) r0) r0,
    mul_nonneg (mul_nonneg (mul_nonneg (mul_nonneg c1 c1) cb) cb) cb,
    mul_nonneg (mul_nonneg (mul_nonneg (mul_nonneg c1 cb) cb) cb) cb,
    mul_nonneg (mul_nonneg (mul_nonneg (mul_nonneg cb cb) cb) cb) q0,
    mul_nonneg (mul_nonneg (mul_nonneg (mul_nonneg cb cb) cb) cb) r0, times hcc (1), times hcc (r),
    times hcc (r^2), times hcc (q), times hcc (q*r), times hcc (q^2), times hcc (c), times hcc (c*r),
    times hcc (c*r^2), times hcc (c*q), times hcc (c^2), times hcc (c^2*r), times hcc (c^2*q), times hcc (c^3),
    times hcc (t), times hcc (t*r), times hcc (t*r^2), times hcc (t*q), times hcc (t*q*r), times hcc (t*q^2),
    times hcc (t*c), times hcc (t*c*r), times hcc (t*c*q), times hcc (t*c^2), times hcc (t^2), times hcc (t^2*r),
    times hcc (t^2*q), times hcc (t^2*c), times hcc (t^3)]

end OneStep
