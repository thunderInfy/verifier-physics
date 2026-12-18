namespace NumSpec.Language

open Sectors (coefficients generators sign)
open Rays (blend form quadratic quadratic_sound)

/-- Every sector supplies slope coefficients, in both orientations. -/
def Resolved (f : Flux) : Prop :=
  ∀ rev i j first : Bool, ∃ u v : ℚ, coefficients f rev i j first = some (u, v)

/-- The weight of the axis generator is zero everywhere on the diagonal.
    Only the coefficient of the squared diagonal weight survives. -/
theorem Resolved.diagonal {f : Flux} (h : Resolved f) (i : Bool) (r : ℝ) (hr : 0 ≤ r) :
    eval (r * sign i) (r * sign i) f = r ^ 2 * (eval (sign i) (sign i) f : ℚ) := by
  obtain ⟨u, v, hv⟩ := h false i i true
  unfold coefficients at hv
  obtain ⟨c, hc, _⟩ := Option.map_eq_some_iff.mp hv
  have hq : quadratic (generators i i true).1 (generators i i true).2 f = some c := hc
  have ray (t : ℝ) (ht : 0 ≤ t) :
      eval (t * sign i) (t * sign i) f = t ^ 2 * c.2.2 := by
    simpa [blend, form, generators] using quadratic_sound (le_refl 0) ht hq
  have unit := ray 1 zero_le_one
  rw [one_mul, eval_cast, one_pow, one_mul] at unit
  rw [ray r hr, unit]

/-- Exact Burgers consistency on the resolved domain, using rational samples. -/
theorem Resolved.consistency_iff {f : Flux} (h : Resolved f) :
    (eval (1 : ℚ) 1 f = 1/2 ∧ eval (-1 : ℚ) (-1) f = 1/2) ↔
    ∀ x : ℝ, eval x x f = x ^ 2 / 2 := by
  constructor
  · rintro ⟨hp, hn⟩ x
    rcases le_total 0 x with hx | hx
    · have he := h.diagonal true |x| (abs_nonneg x)
      rw [show sign true = 1 from rfl, hp, abs_of_nonneg hx] at he
      norm_num at he
      rw [he]
      ring
    · have he := h.diagonal false |x| (abs_nonneg x)
      rw [show sign false = -1 from rfl, hn, abs_of_nonpos hx] at he
      norm_num at he
      rw [he]
      ring
  · intro hall
    have rational (q : ℚ) : eval q q f = q ^ 2 / 2 := by
      have he := hall q
      rw [eval_cast] at he
      exact_mod_cast he
    constructor <;> rw [rational] <;> norm_num

/-- A positive sample alone misses a sign error on the negative half-axis. -/
def signedSquare : Flux := .scale (1/2) (.mul .L (.abs .L))

theorem signedSquare_samples :
    eval (1 : ℚ) 1 signedSquare = 1/2 ∧ eval (-1 : ℚ) (-1) signedSquare = -1/2 := by
  decide +kernel

#print axioms Resolved.diagonal
#print axioms Resolved.consistency_iff
#print axioms signedSquare_samples

end NumSpec.Language
