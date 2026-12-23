import StateLimit
import Mathlib.Topology.Order.IntermediateValue
import Mathlib.Topology.Algebra.Monoid
import Mathlib.Topology.Instances.Real.Lemmas

/-!
# The limit is the real root of a cubic, and the final theorem

For `c` the root of `864 c^3 - 1161 c^2 + 738 c - 343`, the inequality `c * T(r) ≤ 1` is `bRoe r * Q ≥ N` with
`Q = 1 - c + c r^2` and `N = 2 c r (1 + r) - 1 - 2 r`. The two sides touch at `r = r0 c`, where `bRoe` is `b0 c`.
Both are polynomials in `c`, so each step is a polynomial identity modulo the cubic.
-/

namespace OneStep

/-- The cubic whose real root is the limit. -/
def cubic (c : ℝ) : ℝ := 864 * c ^ 3 - 1161 * c ^ 2 + 738 * c - 343

theorem cubic_strictMono {c d : ℝ} (h : c < d) : cubic c < cubic d := by
  have h1 : 0 < 864 * (d ^ 2 + d * c + c ^ 2) - 1161 * (d + c) + 738 := by
    linarith [sq_nonneg (d - c), sq_nonneg (d + c - 43 / 48)]
  have := mul_pos (sub_pos.2 h) h1
  rw [cubic, cubic]
  linarith

theorem exists_root : ∃ c, 1 / 2 < c ∧ cubic c = 0 := by
  have hf : ContinuousOn cubic (Set.Icc (1 / 2) 1) := by
    unfold cubic
    fun_prop
  obtain ⟨c, hc, e⟩ := intermediate_value_Icc (by norm_num : (1 / 2 : ℝ) ≤ 1) hf
    (show (0 : ℝ) ∈ Set.Icc _ _ by constructor <;> norm_num [cubic])
  refine ⟨c, lt_of_le_of_ne hc.1 ?_, e⟩
  rintro rfl
  norm_num [cubic] at e

/-- The place where the two sides touch. -/
noncomputable def r0 (c : ℝ) : ℝ := (576 * c ^ 2 - 486 * c + 274) / 175
/-- The value of `bRoe` there. -/
noncomputable def b0 (c : ℝ) : ℝ := (864 * c ^ 2 - 489 * c + 241) / 350

theorem r0_pos (c : ℝ) : 0 < r0 c := by
  rw [r0]
  linarith [sq_nonneg (24 * c - 81 / 8)]

theorem b0_pos (c : ℝ) : 0 < b0 c := by
  rw [b0]
  linarith [sq_nonneg (c - 489 / 1728)]

section root
variable {c : ℝ} (e : cubic c = 0)
include e

theorem b0_sq : 2 * b0 c ^ 2 = 1 + r0 c ^ 2 := by
  rw [cubic] at e
  rw [b0, r0]
  linear_combination (3 * (32 * c + 149) / 61250) * e

theorem bRoe_r0 : bRoe (r0 c) = b0 c := by
  rw [bRoe, Real.sqrt_eq_iff_mul_self_eq (by positivity) (b0_pos c).le]
  linarith [b0_sq e]

/-- At the root, the value 1 is reached. -/
theorem T_r0 : c * T (r0 c) = 1 := by
  rw [T, ← mul_div_assoc, div_eq_one_iff_eq (T_den_pos (r0_pos c)).ne', bRoe_r0 e]
  rw [cubic] at e
  rw [b0, r0]
  linear_combination (-(331776 * c ^ 4 - 301824 * c ^ 3 + 3492 * c ^ 2 + 112988 * c - 150625) / 10718750) * e

/-- The tangent of `bRoe` at `r0` against the other side: a double zero at `r0`, and a positive factor. -/
theorem tangent (r : ℝ) : (1 + r0 c * r) * (1 - c + c * r ^ 2) - 2 * b0 c * (2 * c * r * (1 + r) - 1 - 2 * r) =
    (r - r0 c) ^ 2 * (r0 c * c * r + (33 * c - 14) / 15) := by
  rw [cubic] at e
  rw [b0, r0]
  linear_combination (2 * (-331776 * c ^ 4 * r + 393984 * c ^ 3 * r + 201600 * c ^ 2 * r ^ 2 - 369252 * c ^ 2 * r
    - 221760 * c ^ 2 - 69300 * c * r ^ 2 + 33852 * c * r + 170310 * c - 21875 * r ^ 2 - 32750 * r - 109340)
    / 16078125) * e

theorem mul_T_le_at_root (hc : 1 / 2 < c) {r : ℝ} (hr : 0 < r) : c * T r ≤ 1 := by
  have hc1 : c < 1 := by
    by_contra h
    rcases (not_lt.1 h).lt_or_eq with h | h
    · have := cubic_strictMono h
      linarith [e, this, show cubic 1 = 98 by norm_num [cubic]]
    · rw [← h] at e
      norm_num [cubic] at e
  have hb := bRoe_pos r
  have h0 := b0_pos c
  have hr0 := r0_pos c
  have cs : 1 + r0 c * r ≤ 2 * b0 c * bRoe r := by
    refine le_of_sq_le_sq ?_ (by positivity)
    have : (2 * b0 c * bRoe r) ^ 2 = (1 + r0 c ^ 2) * (1 + r ^ 2) := by
      rw [← b0_sq e, ← bRoe_sq r]
      ring
    rw [this]
    linarith [sq_nonneg (r - r0 c)]
  have hQ : 0 ≤ 1 - c + c * r ^ 2 := by
    have : 0 ≤ c * r ^ 2 := by positivity
    linarith
  have h1 := mul_nonneg (sub_nonneg.2 cs) hQ
  have h2 : 0 ≤ (r - r0 c) ^ 2 * (r0 c * c * r + (33 * c - 14) / 15) :=
    mul_nonneg (sq_nonneg _) (add_nonneg (by positivity) (by linarith))
  rw [← tangent e] at h2
  rw [mul_T_le hr]
  have h3 : 0 ≤ 2 * b0 c * (bRoe r * (1 - c + c * r ^ 2) - (2 * c * r * (1 + r) - 1 - 2 * r)) := by linarith
  linarith [nonneg_of_mul_nonneg_right h3 (by linarith : 0 < 2 * b0 c)]

end root

/-- `sup T = 1 / c` for the root `c` of the cubic. -/
theorem mul_T_iff_cubic {c : ℝ} (hc : 0 < c) :
    (∀ r, 0 < r → c * T r ≤ 1) ↔ 864 * c ^ 3 - 1161 * c ^ 2 + 738 * c - 343 ≤ 0 := by
  change _ ↔ cubic c ≤ 0
  obtain ⟨d, hd, e⟩ := exists_root
  constructor
  · intro h
    by_contra hn
    have hdc : d < c := by
      by_contra h'
      rcases (not_lt.1 h').lt_or_eq with h' | h'
      · linarith [cubic_strictMono h']
      · rw [h'] at hn
        exact hn e.le
    have hT : 0 < T (r0 d) := by
      by_contra h'
      linarith [T_r0 e, mul_nonpos_of_nonneg_of_nonpos (by linarith : 0 ≤ d) (not_lt.1 h')]
    linarith [mul_lt_mul_of_pos_right hdc hT, h _ (r0_pos d), T_r0 e]
  · intro h r hr
    have hcd : c ≤ d := by
      by_contra h'
      linarith [cubic_strictMono (not_le.1 h')]
    rcases le_total 0 (T r) with hT | hT
    · exact (mul_le_mul_of_nonneg_right hcd hT).trans (mul_T_le_at_root e hd hr)
    · linarith [mul_nonpos_of_nonneg_of_nonpos hc.le hT]

theorem lowerBound_iff_cubic {c : ℝ} (hc : 0 < c) :
    p.LowerBound c ↔ 864 * c ^ 3 - 1161 * c ^ 2 + 738 * c - 343 ≤ 0 :=
  (lowerBound_iff hc).trans (mul_T_iff_cubic hc)

theorem failingCase_iff_cubic {c : ℝ} (hc : 0 < c) :
    p.FailingCase c ↔ 0 < 864 * c ^ 3 - 1161 * c ^ 2 + 738 * c - 343 := by
  rw [← not_le, ← mul_T_iff_cubic hc, failingCase_iff hc]
  constructor
  · rintro ⟨r, hr, h⟩ hn
    exact absurd h (not_lt.2 (hn r hr))
  · intro hn
    by_contra h
    exact hn fun r hr => not_lt.1 fun h1 => h ⟨r, hr, h1⟩

/-- **The exact state-CFL limit for the depth, about the problem that the reader gets from the bytes of the file.**
In this order: the middle cell alone; the limit is `1 / sup T`; two rational bounds; the limit is the root of a
cubic. -/
theorem result : ∃ p, readProblem bytes = some p ∧
    (∀ c, 0 < c → (∀ r, 0 < r → c * T r ≤ 1) → ∀ (g lam : ℝ) (U1 U2 U3 : State), p.Admissible g U1 U2 U3 →
      0 < lam → lam * p.speedAt g U2 ≤ c → 0 < p.step g lam U1 U2 U3) ∧
    (∀ c, 0 < c → ((p.LowerBound c ↔ ∀ r, 0 < r → c * T r ≤ 1) ∧
      (p.FailingCase c ↔ ∃ r, 0 < r ∧ 1 < c * T r))) ∧
    p.LowerBound (177 / 200) ∧ p.FailingCase (886 / 1000) ∧
    (∀ c, 0 < c → ((p.LowerBound c ↔ 864 * c ^ 3 - 1161 * c ^ 2 + 738 * c - 343 ≤ 0) ∧
      (p.FailingCase c ↔ 0 < 864 * c ^ 3 - 1161 * c ^ 2 + 738 * c - 343))) :=
  ⟨p, reads, fun _ hc0 hc _ _ _ _ _ adm hl h => middle_cell hc0 hc adm hl h,
    fun _ hc => ⟨lowerBound_iff hc, failingCase_iff hc⟩, safe_177_200, fails_886_1000,
    fun _ hc => ⟨lowerBound_iff_cubic hc, failingCase_iff_cubic hc⟩⟩

#print axioms result
end OneStep
