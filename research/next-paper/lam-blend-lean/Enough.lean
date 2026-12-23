import Blend
import Mathlib.Analysis.Calculus.MeanValue

/-!
# The time-step limit is enough, and the exact shift
-/

namespace LamBlend
open Set

variable {lam w lo hi : ℝ} {f : ℝ → ℝ}

/-- With `lam |f'| ≤ 1` on the interval the predicted state lies between its two cells, so in the interval. -/
theorem mid_mem (h0 : 0 < lam) (hf : Differentiable ℝ f) (hs : ∀ u ∈ Icc lo hi, lam * |deriv f u| ≤ 1)
    {a b : ℝ} (ha : a ∈ Icc lo hi) (hb : b ∈ Icc lo hi) : mid lam f a b ∈ Icc lo hi := by
  have h := (convex_Icc lo hi).norm_image_sub_le_of_norm_deriv_le (f := f) (C := 1 / lam) (fun x _ => hf x)
    (fun x hx => by rw [Real.norm_eq_abs, le_div_iff₀ h0, mul_comm]; exact hs x hx) ha hb
  rw [Real.norm_eq_abs, Real.norm_eq_abs, div_mul_eq_mul_div, one_mul, le_div_iff₀ h0] at h
  have h1 : |lam * (f b - f a)| ≤ |b - a| := by rw [abs_mul, abs_of_pos h0, mul_comm]; exact h
  obtain ⟨h2, h3⟩ := abs_le.1 h1
  have h4 : mid lam f a b = (a + b - lam * (f b - f a)) / 2 := by simp only [mid]; ring
  rw [h4]
  obtain ⟨ha1, ha2⟩ := ha
  obtain ⟨hb1, hb2⟩ := hb
  rcases abs_cases (b - a) with ⟨h5, _⟩ | ⟨h5, _⟩ <;> rw [h5] at h2 h3 <;> constructor <;> linarith

/-- A function with a derivative that is nonnegative on the interval is nondecreasing there. -/
theorem monotoneOn_of_hasDerivAt {F F' : ℝ → ℝ} (h : ∀ x, HasDerivAt F (F' x) x)
    (hp : ∀ x ∈ Icc lo hi, 0 ≤ F' x) : MonotoneOn F (Icc lo hi) :=
  monotoneOn_of_deriv_nonneg (convex_Icc lo hi) (fun x _ => (h x).continuousAt.continuousWithinAt)
    (fun x _ => (h x).differentiableAt.differentiableWithinAt)
    (fun x hx => by rw [(h x).deriv]; exact hp x (interior_subset hx))

theorem enough (h0 : 0 < lam) (hw : 0 ≤ w) (hf : Differentiable ℝ f)
    (h : ∀ u ∈ Icc lo hi, lam * |deriv f u| ≤ 1 ∧ w * (1 + lam * |deriv f u|) ≤ 1) :
    MonotoneIn (Icc lo hi) (update lam w f) := by
  have key : ∀ u ∈ Icc lo hi, (-1 ≤ lam * deriv f u ∧ lam * deriv f u ≤ 1) ∧
      -(1 - w) ≤ w * (lam * deriv f u) ∧ w * (lam * deriv f u) ≤ 1 - w := by
    intro u hu
    obtain ⟨h1, h2⟩ := h u hu
    have e : lam * |deriv f u| = |lam * deriv f u| := by rw [abs_mul, abs_of_pos h0]
    rw [e] at h1 h2
    have h3 : |w * (lam * deriv f u)| ≤ 1 - w := by rw [abs_mul, abs_of_nonneg hw]; linarith
    exact ⟨abs_le.1 h1, abs_le.1 h3⟩
  have hm := fun a ha b hb => mid_mem h0 hf (fun u hu => (h u hu).1) (a := a) (b := b) ha hb
  refine ⟨fun b hb c _ => ?_, fun a ha c hc => ?_, fun a _ b hb => ?_⟩
  · refine monotoneOn_of_hasDerivAt (fun x => update_left h0 hf x b c) fun a ha => ?_
    obtain ⟨⟨h1, _⟩, _⟩ := key a ha
    obtain ⟨_, h2, _⟩ := key _ (hm a ha b hb)
    exact mul_nonneg (by linarith) (by linarith)
  · refine monotoneOn_of_hasDerivAt (fun x => update_middle h0 hf a x c) fun b hb => mul_nonneg hw ?_
    obtain ⟨⟨h1, h2⟩, _⟩ := key b hb
    obtain ⟨⟨_, hp⟩, _⟩ := key _ (hm b hb c hc)
    obtain ⟨⟨hq, _⟩, _⟩ := key _ (hm a ha b hb)
    nlinarith [mul_nonneg (by linarith : 0 ≤ 1 + lam * deriv f b) (sub_nonneg.2 hp),
      mul_nonneg (sub_nonneg.2 h2) (by linarith : 0 ≤ lam * deriv f (mid lam f a b) + 1)]
  · refine monotoneOn_of_hasDerivAt (fun x => update_right h0 hf a b x) fun c hc => ?_
    obtain ⟨⟨_, h1⟩, _⟩ := key c hc
    obtain ⟨_, _, h2⟩ := key _ (hm b hb c hc)
    exact mul_nonneg (by linarith) (by linarith)

/-- A constant derivative on the interval: `f` is affine there. -/
theorem affine_on {s : ℝ} (hf : Differentiable ℝ f) (h : ∀ u ∈ Icc lo hi, lam * deriv f u = s)
    {a b : ℝ} (ha : a ∈ Icc lo hi) (hb : b ∈ Icc lo hi) : lam * (f b - f a) = s * (b - a) := by
  have hd : ∀ x, HasDerivAt (fun x => lam * f x - s * x) (lam * deriv f x - s) x := fun x =>
    (((hf x).hasDerivAt.const_mul lam).sub ((hasDerivAt_id' x).const_mul s)).congr_deriv (by ring)
  have h1 := (convex_Icc lo hi).norm_image_sub_le_of_norm_deriv_le (C := 0) (fun x _ => (hd x).differentiableAt)
    (fun x hx => by rw [(hd x).deriv, h x hx, sub_self, norm_zero]) ha hb
  rw [zero_mul, norm_le_zero_iff] at h1
  linarith

/-- At speed +1 the scheme is the exact shift: the new value is the left cell. -/
theorem shift_right (h0 : 0 < lam) (hf : Differentiable ℝ f) (h : ∀ u ∈ Icc lo hi, lam * deriv f u = 1) :
    ∀ a ∈ Icc lo hi, ∀ b ∈ Icc lo hi, ∀ c ∈ Icc lo hi, update lam w f a b c = a := by
  have hg : ∀ a ∈ Icc lo hi, ∀ b ∈ Icc lo hi, flux lam w f a b = f a := by
    intro a ha b hb
    have h1 := affine_on hf h ha hb
    have h2 : mid lam f a b = a := by simp only [mid]; linarith
    have h3 : (b - a) / (2 * lam) = (f b - f a) / 2 := by field_simp; linarith
    rw [flux, h2, h3]; ring
  intro a ha b hb c hc
  rw [update, hg b hb c hc, hg a ha b hb]
  linarith [affine_on hf h ha hb]

/-- At speed -1 the new value is the right cell. -/
theorem shift_left (h0 : 0 < lam) (hf : Differentiable ℝ f) (h : ∀ u ∈ Icc lo hi, lam * deriv f u = -1) :
    ∀ a ∈ Icc lo hi, ∀ b ∈ Icc lo hi, ∀ c ∈ Icc lo hi, update lam w f a b c = c := by
  have hg : ∀ a ∈ Icc lo hi, ∀ b ∈ Icc lo hi, flux lam w f a b = f b := by
    intro a ha b hb
    have h1 := affine_on hf h ha hb
    have h2 : mid lam f a b = b := by simp only [mid]; linarith
    have h3 : (b - a) / (2 * lam) = (f a - f b) / 2 := by field_simp; linarith
    rw [flux, h2, h3]; ring
  intro a ha b hb c hc
  rw [update, hg b hb c hc, hg a ha b hb]
  linarith [affine_on hf h hb hc]

theorem enough_right (h0 : 0 < lam) (hf : Differentiable ℝ f) (h : ∀ u ∈ Icc lo hi, lam * deriv f u = 1) :
    MonotoneIn (Icc lo hi) (update lam w f) := by
  have hs := shift_right (w := w) h0 hf h
  refine ⟨fun b hb c hc x hx y hy hxy => ?_, fun a ha c hc x hx y hy _ => ?_, fun a ha b hb x hx y hy _ => ?_⟩
  · simpa only [hs x hx b hb c hc, hs y hy b hb c hc] using hxy
  · simp only [hs a ha x hx c hc, hs a ha y hy c hc, le_refl]
  · simp only [hs a ha b hb x hx, hs a ha b hb y hy, le_refl]

theorem enough_left (h0 : 0 < lam) (hf : Differentiable ℝ f) (h : ∀ u ∈ Icc lo hi, lam * deriv f u = -1) :
    MonotoneIn (Icc lo hi) (update lam w f) := by
  have hs := shift_left (w := w) h0 hf h
  refine ⟨fun b hb c hc x hx y hy _ => ?_, fun a ha c hc x hx y hy _ => ?_, fun a ha b hb x hx y hy hxy => ?_⟩
  · simp only [hs x hx b hb c hc, hs y hy b hb c hc, le_refl]
  · simp only [hs a ha x hx c hc, hs a ha y hy c hc, le_refl]
  · simpa only [hs a ha b hb x hx, hs a ha b hb y hy] using hxy

end LamBlend
