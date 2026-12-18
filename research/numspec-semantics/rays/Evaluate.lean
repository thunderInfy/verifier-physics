/- Append after Checker.lean. The two weights need not sum to one. -/
namespace NumSpec.Rays

abbrev Line := ℚ × ℚ
abbrev Quad := Triple ℚ

def neg (a : Line) : Line := (-a.1, -a.2)

/-- A tie at either end can resolve in either direction. -/
def selectMax (a b : Line) : Option Line :=
  if a.1 ≤ b.1 ∧ a.2 ≤ b.2 then some b
  else if b.1 ≤ a.1 ∧ b.2 ≤ a.2 then some a
  else none

def both {α β : Type} (f : α → α → β) (a b : Option α) : Option β :=
  a.bind fun u => b.map (f u)

def linear (p q : Line) : Flux → Option Line
  | .L => some p
  | .R => some q
  | .add f g => both (fun a b => (a.1 + b.1, a.2 + b.2)) (linear p q f) (linear p q g)
  | .sub f g => both (fun a b => (a.1 - b.1, a.2 - b.2)) (linear p q f) (linear p q g)
  | .scale k f => (linear p q f).map fun a => (k * a.1, k * a.2)
  | .abs f => (linear p q f).bind fun a => selectMax a (neg a)
  | .max f g => (linear p q f).bind fun a => (linear p q g).bind (selectMax a)
  | _ => none

/-- Coefficients of x², xy and y², without a factor of two in the basis. -/
def product (a b : Line) : Quad :=
  (a.1 * b.1, a.1 * b.2 + a.2 * b.1, a.2 * b.2)

def minus (a b : Quad) : Quad := (a.1 - b.1, a.2.1 - b.2.1, a.2.2 - b.2.2)

def quadratic (p q : Line) : Flux → Option Quad
  | .mul f g => both product (linear p q f) (linear p q g)
  | .square f => (linear p q f).map fun a => product a a
  | .add f g => both (fun a b => (a.1 + b.1, a.2.1 + b.2.1, a.2.2 + b.2.2))
      (quadratic p q f) (quadratic p q g)
  | .sub f g => both minus (quadratic p q f) (quadratic p q g)
  | .scale k f => (quadratic p q f).map fun a => (k * a.1, k * a.2.1, k * a.2.2)
  | _ => none

noncomputable def blend (x y : ℝ) (a : Line) : ℝ := x * a.1 + y * a.2
noncomputable def form (x y : ℝ) (a : Quad) : ℝ :=
  x ^ 2 * a.1 + x * y * a.2.1 + y ^ 2 * a.2.2

section
variable {x y : ℝ} (hx : 0 ≤ x) (hy : 0 ≤ y)
include hx hy

theorem blend_le {a b : Line} (h : a.1 ≤ b.1 ∧ a.2 ≤ b.2) :
    blend x y a ≤ blend x y b :=
  add_le_add (mul_le_mul_of_nonneg_left (Rat.cast_le.mpr h.1) hx)
    (mul_le_mul_of_nonneg_left (Rat.cast_le.mpr h.2) hy)

theorem selectMax_sound {a b d : Line} (h : selectMax a b = some d) :
    max (blend x y a) (blend x y b) = blend x y d := by
  unfold selectMax at h
  split at h
  · cases h
    exact max_eq_right (blend_le hx hy ‹_›)
  split at h
  · cases h
    exact max_eq_left (blend_le hx hy ‹_›)
  contradiction

theorem linear_sound {p q a : Line} {f : Flux} (h : linear p q f = some a) :
    eval (blend x y p) (blend x y q) f = blend x y a := by
  induction f generalizing a <;>
    simp only [linear, both, Option.bind_eq_some_iff, Option.map_eq_some_iff,
      Option.some.injEq, reduceCtorEq] at h
  case L | R => cases h; rfl
  case add ih ig | sub ih ig =>
    obtain ⟨u, hu, v, hv, rfl⟩ := h
    rw [eval, ih hu, ig hv]
    simp [blend]
    ring
  case scale ih =>
    obtain ⟨u, hu, rfl⟩ := h
    rw [eval, ih hu]
    simp [blend]
    ring
  case abs ih =>
    obtain ⟨u, hu, hd⟩ := h
    rw [eval, ih hu, abs_eq_max_neg, ← selectMax_sound hx hy hd]
    simp [blend, neg, add_comm]
  case max ih ig =>
    obtain ⟨u, hu, v, hv, hd⟩ := h
    rw [eval, ih hu, ig hv]
    exact selectMax_sound hx hy hd

theorem quadratic_sound {p q : Line} {a : Quad} {f : Flux} (h : quadratic p q f = some a) :
    eval (blend x y p) (blend x y q) f = form x y a := by
  induction f generalizing a <;>
    simp only [quadratic, both, Option.bind_eq_some_iff, Option.map_eq_some_iff,
      reduceCtorEq] at h
  case mul =>
    obtain ⟨u, hu, v, hv, rfl⟩ := h
    rw [eval, linear_sound hx hy hu, linear_sound hx hy hv]
    simp [blend, form, product]
    ring
  case square =>
    obtain ⟨u, hu, rfl⟩ := h
    rw [eval, linear_sound hx hy hu]
    simp [blend, form, product]
    ring
  case add ih ig | sub ih ig =>
    obtain ⟨u, hu, v, hv, rfl⟩ := h
    rw [eval, ih hu, ig hv]
    simp [form, minus]
    ring
  case scale ih =>
    obtain ⟨u, hu, rfl⟩ := h
    rw [eval, ih hu]
    simp [form]
    ring

end
end NumSpec.Rays
