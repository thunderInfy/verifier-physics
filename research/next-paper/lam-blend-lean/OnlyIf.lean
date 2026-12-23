import Enough
import Mathlib.Topology.Order.IntermediateValue

/-!
# Nothing more is monotone, and the main theorem
-/

namespace LamBlend
open Set

variable {lam w lo hi : ℝ} {f : ℝ → ℝ}

/-- A nondecreasing function on an interval has a derivative `≥ 0` at each of its points, the end points included. -/
theorem nonneg_of_monotoneOn {F : ℝ → ℝ} {F' u : ℝ} (hI : lo < hi) (hu : u ∈ Icc lo hi)
    (hm : MonotoneOn F (Icc lo hi)) (h : HasDerivAt F F' u) : 0 ≤ F' := by
  rw [← h.hasDerivWithinAt.derivWithin (uniqueDiffOn_Icc hI u hu)]
  exact hm.derivWithin_nonneg

/-- What the three derivatives at `a = b = c = u` say about `s = lam f'(u)`. -/
theorem at_point (h0 : 0 < lam) (hw : 0 ≤ w) (hw1 : w ≤ 1) (hf : Differentiable ℝ f) (hI : lo < hi)
    (hm : MonotoneIn (Icc lo hi) (update lam w f)) {u : ℝ} (hu : u ∈ Icc lo hi) :
    |lam * deriv f u| ≤ 1 ∧ (w * (1 + |lam * deriv f u|) ≤ 1 ∨ |lam * deriv f u| = 1) := by
  have ha := nonneg_of_monotoneOn hI hu (hm.1 u hu u hu) (update_left h0 hf u u u)
  have hb := nonneg_of_monotoneOn hI hu (hm.2.1 u hu u hu) (update_middle h0 hf u u u)
  have hc := nonneg_of_monotoneOn hI hu (hm.2.2 u hu u hu) (update_right h0 hf u u u)
  rw [mid_self] at ha hb hc
  generalize lam * deriv f u = s at ha hb hc ⊢
  have h1 : |s| ≤ 1 := by
    rcases hw.eq_or_lt with rfl | hpos
    · exact abs_le.2 ⟨by linarith, by linarith⟩
    · have h2 : 0 ≤ w * (1 - s ^ 2) := by linarith
      have h3 := nonneg_of_mul_nonneg_right h2 hpos
      exact abs_le.2 ⟨by nlinarith, by nlinarith⟩
  refine ⟨h1, ?_⟩
  by_cases hs : |s| = 1
  · exact .inr hs
  have hlt := lt_of_le_of_ne h1 hs
  obtain ⟨h2, h3⟩ := abs_lt.1 hlt
  have h4 := nonneg_of_mul_nonneg_right ha (by linarith)
  have h5 := nonneg_of_mul_nonneg_right hc (by linarith)
  left
  rcases abs_cases s with ⟨h6, _⟩ | ⟨h6, _⟩ <;> rw [h6] <;> linarith

theorem only_if (h0 : 0 < lam) (hw : 0 ≤ w) (hw1 : w ≤ 1) (hf : ContDiff ℝ 1 f) (hI : lo < hi)
    (hm : MonotoneIn (Icc lo hi) (update lam w f)) :
    (∀ u ∈ Icc lo hi, lam * |deriv f u| ≤ 1 ∧ w * (1 + lam * |deriv f u|) ≤ 1) ∨
      (∀ u ∈ Icc lo hi, lam * deriv f u = 1) ∨ (∀ u ∈ Icc lo hi, lam * deriv f u = -1) := by
  have hd : Differentiable ℝ f := hf.differentiable one_ne_zero
  have hp := fun u hu => at_point h0 hw hw1 hd hI hm (u := u) hu
  have hs : Continuous fun u => lam * deriv f u := (hf.continuous_deriv le_rfl).const_mul lam
  have e : ∀ u, lam * |deriv f u| = |lam * deriv f u| := fun u => by rw [abs_mul, abs_of_pos h0]
  simp only [e]
  by_cases hall : ∀ u ∈ Icc lo hi, w * (1 + |lam * deriv f u|) ≤ 1
  · exact .inl fun u hu => ⟨(hp u hu).1, hall u hu⟩
  right
  push Not at hall
  obtain ⟨v, hv, hv1⟩ := hall
  have hv2 : |lam * deriv f v| = 1 := (hp v hv).2.resolve_left hv1.not_ge
  have hw2 : 1 < 2 * w := by rw [hv2] at hv1; linarith
  have hw0 : 0 < w := by linarith
  -- no value of |lam f'| lies strictly between (1 - w)/w and 1, and 1/(2w) does
  have hone : ∀ u ∈ Icc lo hi, |lam * deriv f u| = 1 := by
    intro u hu
    by_contra hne
    have hu1 := (hp u hu).2.resolve_right hne
    have ht : 1 / (2 * w) ∈ Icc |lam * deriv f u| |lam * deriv f v| := by
      rw [hv2]
      constructor
      · rw [le_div_iff₀ (by linarith)]; linarith
      · rw [div_le_iff₀ (by linarith)]; linarith
    obtain ⟨x, hx, hxt⟩ := isPreconnected_Icc.intermediate_value hu hv hs.abs.continuousOn ht
    have hxt : |lam * deriv f x| = 1 / (2 * w) := hxt
    have h1 : w * (1 / (2 * w)) = 1 / 2 := by field_simp
    rcases (hp x hx).2 with h | h
    · rw [hxt, mul_add, h1] at h; linarith
    · rw [h] at hxt; rw [← hxt] at h1; linarith
  -- one sign, as 0 is not a value
  by_contra hcon
  push Not at hcon
  obtain ⟨⟨x, hx, hx1⟩, y, hy, hy1⟩ := hcon
  have hx2 := ((abs_eq zero_le_one).1 (hone x hx)).resolve_left hx1
  have hy2 := ((abs_eq zero_le_one).1 (hone y hy)).resolve_right hy1
  obtain ⟨z, hz, hz0⟩ := isPreconnected_Icc.intermediate_value hx hy hs.continuousOn
    (show (0 : ℝ) ∈ Icc (lam * deriv f x) (lam * deriv f y) by rw [hx2, hy2]; constructor <;> norm_num)
  have hz0 : lam * deriv f z = 0 := hz0
  have := hone z hz
  rw [hz0, abs_zero] at this
  exact zero_ne_one this

/-- The scheme is monotone on `[lo, hi]` exactly under the time-step limit, or when it is an exact shift there. -/
theorem monotone_iff (lam w lo hi : ℝ) (f : ℝ → ℝ) (h0 : 0 < lam) (hw : 0 ≤ w) (hw1 : w ≤ 1)
    (hf : ContDiff ℝ 1 f) (hI : lo < hi) :
    MonotoneIn (Icc lo hi) (update lam w f) ↔
      (∀ u ∈ Icc lo hi, lam * |deriv f u| ≤ 1 ∧ w * (1 + lam * |deriv f u|) ≤ 1) ∨
      (∀ u ∈ Icc lo hi, lam * deriv f u = 1) ∨
      (∀ u ∈ Icc lo hi, lam * deriv f u = -1) := by
  have hd : Differentiable ℝ f := hf.differentiable one_ne_zero
  refine ⟨only_if h0 hw hw1 hf hI, ?_⟩
  rintro (h | h | h)
  · exact enough h0 hw hd h
  · exact enough_right h0 hd h
  · exact enough_left h0 hd h

end LamBlend
