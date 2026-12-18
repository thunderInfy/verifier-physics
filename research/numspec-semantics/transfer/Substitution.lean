/- Append after rays/Evaluate.lean. -/
namespace NumSpec.Transfer

open Rays (Line Quad linear quadratic selectMax neg both product minus)

def Nonneg (U : Line) : Prop := 0 ≤ U.1 ∧ 0 ≤ U.2

/-- The rows give the old weights x = U₁ X + U₂ Y and y = V₁ X + V₂ Y. -/
def subLine (U V l : Line) : Line :=
  (l.1 * U.1 + l.2 * V.1, l.1 * U.2 + l.2 * V.2)

/-- Substitute in A x² + B xy + D y². The middle entry multiplies X Y. -/
def subQuad (U V : Line) (c : Quad) : Quad :=
  let (A, B, D) := c
  (A * U.1^2 + B * U.1 * V.1 + D * V.1^2,
   2*A * U.1 * U.2 + B * (U.1 * V.2 + U.2 * V.1) + 2*D * V.1 * V.2,
   A * U.2^2 + B * U.2 * V.2 + D * V.2^2)

section
variable {U V : Line} (hU : Nonneg U) (hV : Nonneg V)
include hU hV

private theorem subLine_le {a b : Line} (h : a.1 ≤ b.1 ∧ a.2 ≤ b.2) :
    (subLine U V a).1 ≤ (subLine U V b).1 ∧ (subLine U V a).2 ≤ (subLine U V b).2 :=
  ⟨add_le_add (mul_le_mul_of_nonneg_right h.1 hU.1) (mul_le_mul_of_nonneg_right h.2 hV.1),
   add_le_add (mul_le_mul_of_nonneg_right h.1 hU.2) (mul_le_mul_of_nonneg_right h.2 hV.2)⟩

/-- A new tie can change which branch is taken, but then both images coincide. -/
theorem selectMax_subst {a b d : Line} (h : selectMax a b = some d) :
    selectMax (subLine U V a) (subLine U V b) = some (subLine U V d) := by
  unfold selectMax at h ⊢
  split at h
  · cases h
    exact if_pos (subLine_le hU hV ‹_›)
  split at h
  · cases h
    have hba := subLine_le hU hV (a := b) (b := a) ‹_›
    rw [if_pos hba]
    split
    · rename_i hab
      exact congrArg some (Prod.ext (le_antisymm hba.1 hab.1) (le_antisymm hba.2 hab.2))
    rfl
  contradiction

theorem linear_subst {p q a : Line} {f : Flux} (h : linear p q f = some a) :
    linear (subLine U V p) (subLine U V q) f = some (subLine U V a) := by
  induction f generalizing a <;>
    simp only [linear, both, Option.bind_eq_some_iff, Option.map_eq_some_iff,
      Option.some.injEq, reduceCtorEq] at h
  case L | R => cases h; rfl
  case add ih ig | sub ih ig =>
    obtain ⟨u, hu, v, hv, rfl⟩ := h
    rw [linear, ih hu, ig hv]
    simp only [both, Option.bind_some, Option.map_some, Option.some.injEq, subLine,
      Prod.mk.injEq]
    constructor <;> ring
  case scale ih =>
    obtain ⟨u, hu, rfl⟩ := h
    rw [linear, ih hu]
    simp only [Option.map_some, Option.some.injEq, subLine, Prod.mk.injEq]
    constructor <;> ring
  case abs ih =>
    obtain ⟨u, hu, hd⟩ := h
    have hn : neg (subLine U V u) = subLine U V (neg u) := by
      simp [neg, subLine, add_comm]
    rw [linear, ih hu, Option.bind_some, hn]
    exact selectMax_subst hU hV hd
  case max ih ig =>
    obtain ⟨u, hu, v, hv, hd⟩ := h
    rw [linear, ih hu, ig hv]
    exact selectMax_subst hU hV hd

theorem quadratic_subst {p q : Line} {c : Quad} {f : Flux} (h : quadratic p q f = some c) :
    quadratic (subLine U V p) (subLine U V q) f = some (subQuad U V c) := by
  induction f generalizing c <;>
    simp only [quadratic, both, Option.bind_eq_some_iff, Option.map_eq_some_iff,
      reduceCtorEq] at h
  case mul =>
    obtain ⟨u, hu, v, hv, rfl⟩ := h
    rw [quadratic, linear_subst hU hV hu, linear_subst hU hV hv]
    simp only [both, Option.bind_some, Option.map_some, Option.some.injEq, product,
      subLine, subQuad, Prod.mk.injEq]
    exact ⟨by ring, by ring, by ring⟩
  case square =>
    obtain ⟨u, hu, rfl⟩ := h
    rw [quadratic, linear_subst hU hV hu]
    simp only [Option.map_some, Option.some.injEq, product, subLine, subQuad, Prod.mk.injEq]
    exact ⟨by ring, by ring, by ring⟩
  case add ih ig | sub ih ig =>
    obtain ⟨u, hu, v, hv, rfl⟩ := h
    rw [quadratic, ih hu, ig hv]
    simp only [both, Option.bind_some, Option.map_some, Option.some.injEq, minus, subQuad,
      Prod.mk.injEq]
    exact ⟨by ring, by ring, by ring⟩
  case scale ih =>
    obtain ⟨u, hu, rfl⟩ := h
    rw [quadratic, ih hu]
    simp only [Option.map_some, Option.some.injEq, subQuad, Prod.mk.injEq]
    exact ⟨by ring, by ring, by ring⟩

end

#print axioms selectMax_subst
#print axioms linear_subst
#print axioms quadratic_subst

end NumSpec.Transfer
