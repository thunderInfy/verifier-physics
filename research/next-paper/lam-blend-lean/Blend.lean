import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Analysis.Calculus.ContDiff.Deriv

/-!
# The blend of Richtmyer and Lax-Friedrichs, and its derivatives

The scheme for u_t + f(u)_x = 0 with `lam` = dt/dx and a constant weight `w`: 0 is Lax-Friedrichs, 1/2 is FORCE, 1 is
Richtmyer. `MonotoneIn S H` says that `H` is nondecreasing in each of its three states, the other two held fixed.
-/

namespace LamBlend
open Set

/-- The predicted state of Richtmyer's scheme between the cells `a` and `b`. -/
noncomputable def mid (lam : ℝ) (f : ℝ → ℝ) (a b : ℝ) : ℝ := (a + b) / 2 - lam / 2 * (f b - f a)

/-- The numerical flux: `w` times Richtmyer's flux plus `1 - w` times that of Lax-Friedrichs. -/
noncomputable def flux (lam w : ℝ) (f : ℝ → ℝ) (a b : ℝ) : ℝ :=
  w * f (mid lam f a b) + (1 - w) * ((f a + f b) / 2 - (b - a) / (2 * lam))

/-- The new value of the cell `b` with the neighbours `a` (left) and `c` (right). -/
noncomputable def update (lam w : ℝ) (f : ℝ → ℝ) (a b c : ℝ) : ℝ :=
  b - lam * (flux lam w f b c - flux lam w f a b)

/-- `H` is nondecreasing in each argument on `S`, the other two held fixed in `S`. -/
def MonotoneIn (S : Set ℝ) (H : ℝ → ℝ → ℝ → ℝ) : Prop :=
  (∀ b ∈ S, ∀ c ∈ S, MonotoneOn (fun a => H a b c) S) ∧
  (∀ a ∈ S, ∀ c ∈ S, MonotoneOn (fun b => H a b c) S) ∧
  (∀ a ∈ S, ∀ b ∈ S, MonotoneOn (fun c => H a b c) S)

variable {lam w : ℝ} {f : ℝ → ℝ}

theorem mid_left (hf : Differentiable ℝ f) (a b : ℝ) :
    HasDerivAt (fun x => mid lam f x b) ((1 + lam * deriv f a) / 2) a := by
  have h := (((hasDerivAt_id' a).add_const b).div_const 2).sub
    (((hf a).hasDerivAt.const_sub (f b)).const_mul (lam / 2))
  exact h.congr_deriv (by ring)

theorem mid_right (hf : Differentiable ℝ f) (a b : ℝ) :
    HasDerivAt (fun x => mid lam f a x) ((1 - lam * deriv f b) / 2) b := by
  have h := (((hasDerivAt_id' b).const_add a).div_const 2).sub
    (((hf b).hasDerivAt.sub_const (f a)).const_mul (lam / 2))
  exact h.congr_deriv (by ring)

/-- `lam` times the derivative of the flux in its left state. -/
theorem flux_left (h0 : 0 < lam) (hf : Differentiable ℝ f) (a b : ℝ) :
    HasDerivAt (fun x => lam * flux lam w f x b)
      ((1 + lam * deriv f a) / 2 * (w * (lam * deriv f (mid lam f a b)) + (1 - w))) a := by
  have hm := HasDerivAt.comp a (hf (mid lam f a b)).hasDerivAt (mid_left (lam := lam) hf a b)
  have h := ((hm.const_mul w).add ((((hf a).hasDerivAt.add_const (f b)).div_const 2).sub
    (((hasDerivAt_id' a).const_sub b).div_const (2 * lam)) |>.const_mul (1 - w))).const_mul lam
  exact h.congr_deriv (by field_simp; ring)

/-- `lam` times the derivative of the flux in its right state. -/
theorem flux_right (h0 : 0 < lam) (hf : Differentiable ℝ f) (a b : ℝ) :
    HasDerivAt (fun x => lam * flux lam w f a x)
      (-((1 - lam * deriv f b) / 2 * (1 - w - w * (lam * deriv f (mid lam f a b))))) b := by
  have hm := HasDerivAt.comp b (hf (mid lam f a b)).hasDerivAt (mid_right (lam := lam) hf a b)
  have h := ((hm.const_mul w).add ((((hf b).hasDerivAt.const_add (f a)).div_const 2).sub
    (((hasDerivAt_id' b).sub_const a).div_const (2 * lam)) |>.const_mul (1 - w))).const_mul lam
  exact h.congr_deriv (by field_simp; ring)

theorem update_left (h0 : 0 < lam) (hf : Differentiable ℝ f) (a b c : ℝ) :
    HasDerivAt (fun x => update lam w f x b c)
      ((1 + lam * deriv f a) / 2 * (w * (lam * deriv f (mid lam f a b)) + (1 - w))) a := by
  have h := ((flux_left (w := w) h0 hf a b).const_sub (lam * flux lam w f b c)).const_sub b
  refine (h.congr_deriv (by ring)).congr_of_eventuallyEq (.of_forall fun x => ?_)
  simp only [update]; ring

theorem update_right (h0 : 0 < lam) (hf : Differentiable ℝ f) (a b c : ℝ) :
    HasDerivAt (fun x => update lam w f a b x)
      ((1 - lam * deriv f c) / 2 * (1 - w - w * (lam * deriv f (mid lam f b c)))) c := by
  have h := ((flux_right (w := w) h0 hf b c).sub_const (lam * flux lam w f a b)).const_sub b
  refine (h.congr_deriv (by ring)).congr_of_eventuallyEq (.of_forall fun x => ?_)
  simp only [update]; ring

theorem update_middle (h0 : 0 < lam) (hf : Differentiable ℝ f) (a b c : ℝ) :
    HasDerivAt (fun x => update lam w f a x c)
      (w * (1 - (1 + lam * deriv f b) / 2 * (lam * deriv f (mid lam f b c))
        + (1 - lam * deriv f b) / 2 * (lam * deriv f (mid lam f a b)))) b := by
  have h := (hasDerivAt_id' b).sub ((flux_left (w := w) h0 hf b c).sub (flux_right (w := w) h0 hf a b))
  refine (h.congr_deriv (by ring)).congr_of_eventuallyEq (.of_forall fun x => ?_)
  simp only [update, Pi.sub_apply]; ring

theorem mid_self (u : ℝ) : mid lam f u u = u := by simp only [mid]; ring

end LamBlend
