namespace NumSpec.Fan

open Language (Atom Linear Quadratic Resolved)
open Rays (Line Quad linear quadratic blend)
open Sectors (generators)

/-- Four axis values, four diagonal values and one mixed coefficient per cone.
    The first argument of A selects the L axis (true) or R axis (false). -/
structure Table where
  A : Bool → Bool → ℚ
  D : Bool → Bool → ℚ
  B : Bool → Bool → Bool → ℚ

private def signed (s : Bool) (f : Flux) : Flux := if s then f else .scale (-1) f

private def pos (f : Flux) : Flux := .max f (.sub .L .L)

/-- The excess of a signed coordinate over the magnitude of the other, clipped at zero. -/
def axisHat (first s : Bool) : Flux :=
  if first then pos (.sub (signed s .L) (.abs .R))
  else pos (.sub (signed s .R) (.abs .L))

/-- The minimum of the two signed positive parts, written using negation and max. -/
def diagonalHat (i j : Bool) : Flux :=
  .scale (-1) (.max (.scale (-1) (pos (signed i .L))) (.scale (-1) (pos (signed j .R))))

private theorem signed_atom (s : Bool) {f : Flux} (h : Atom f) : Atom (signed s f) := by
  cases s
  · exact .neg h
  · exact h

theorem axisHat_linear (first s : Bool) : Linear (axisHat first s) := by
  cases first
  · exact .posSub (signed_atom s .R) (.abs .L)
  · exact .posSub (signed_atom s .L) (.abs .R)

theorem diagonalHat_atom (i j : Bool) : Atom (diagonalHat i j) :=
  .neg (.max (.neg (.max (signed_atom i .L) .zero)) (.neg (.max (signed_atom j .R) .zero)))

private def sumBool (f : Bool → Flux) : Flux := .add (f false) (f true)

private def sumPair (f : Bool → Bool → Flux) : Flux := sumBool fun i => sumBool (f i)

private def axes (t : Table) : Flux :=
  sumPair fun a s => .scale (t.A a s) (.square (axisHat a s))

private def diagonals (t : Table) : Flux :=
  sumPair fun i j => .scale (t.D i j) (.square (diagonalHat i j))

private def mixed (t : Table) : Flux :=
  sumPair fun i j => sumBool fun first =>
    .scale (t.B i j first) (.mul (axisHat first (if first then i else j)) (diagonalHat i j))

/-- Each ray contributes its squared hat once. Each cone contributes one product. -/
def compile (t : Table) : Flux := .add (.add (axes t) (diagonals t)) (mixed t)

private theorem sumBool_mem {f : Bool → Flux} (h : ∀ i, Quadratic (f i)) :
    Quadratic (sumBool f) := .add (h false) (h true)

private theorem sumPair_mem {f : Bool → Bool → Flux} (h : ∀ i j, Quadratic (f i j)) :
    Quadratic (sumPair f) := sumBool_mem fun i => sumBool_mem (h i)

theorem compile_mem (t : Table) : Quadratic (compile t) :=
  .add (.add
    (sumPair_mem fun a s => .scale (t.A a s) (.square (axisHat_linear a s)))
    (sumPair_mem fun i j => .scale (t.D i j) (.square (.atom (diagonalHat_atom i j)))))
    (sumPair_mem fun i j => sumBool_mem fun first => .scale (t.B i j first)
      (.mul (axisHat_linear first (if first then i else j)) (.atom (diagonalHat_atom i j))))

theorem compile_resolved (t : Table) : Resolved (compile t) := (compile_mem t).resolved

theorem linear_axisHat : ∀ i j first a s : Bool,
    linear (generators i j first).1 (generators i j first).2 (axisHat a s) =
      some (if a = first ∧ s = (if first then i else j) then 1 else 0, 0) := by
  decide +kernel

theorem linear_diagonalHat : ∀ i j first u v : Bool,
    linear (generators i j first).1 (generators i j first).2 (diagonalHat u v) =
      some (0, if u = i ∧ v = j then 1 else 0) := by
  decide +kernel

-- Reduce each sum using only the index of its contributing term.
private theorem quadratic_sumBool {p q : Line} {f : Bool → Flux} (b : Bool) (c : Quad)
    (h : ∀ k, quadratic p q (f k) = some (if k = b then c else (0, 0, 0))) :
    quadratic p q (sumBool f) = some c := by
  cases b <;> simp [sumBool, quadratic, Rays.both, h]

private theorem quadratic_sumPair {p q : Line} {f : Bool → Bool → Flux} (a b : Bool) (c : Quad)
    (h : ∀ u v, quadratic p q (f u v) = some (if u = a ∧ v = b then c else (0, 0, 0))) :
    quadratic p q (sumPair f) = some c := by
  apply quadratic_sumBool a
  intro u
  apply quadratic_sumBool b
  intro v
  rw [h]
  by_cases hv : v = b <;> simp [hv]

private theorem quadratic_axes (t : Table) (i j first : Bool) :
    quadratic (generators i j first).1 (generators i j first).2 (axes t) =
      some (t.A first (if first then i else j), 0, 0) := by
  apply quadratic_sumPair first (if first then i else j)
  intro a s
  by_cases h : a = first ∧ s = (if first then i else j)
  · rcases h with ⟨rfl, rfl⟩
    simp [quadratic, linear_axisHat, Rays.product]
  · simp [quadratic, linear_axisHat, Rays.product, h]

private theorem quadratic_diagonals (t : Table) (i j first : Bool) :
    quadratic (generators i j first).1 (generators i j first).2 (diagonals t) =
      some (0, 0, t.D i j) := by
  apply quadratic_sumPair i j
  intro u v
  by_cases h : u = i ∧ v = j
  · rcases h with ⟨rfl, rfl⟩
    simp [quadratic, linear_diagonalHat, Rays.product]
  · simp [quadratic, linear_diagonalHat, Rays.product, h]

private theorem quadratic_mixed (t : Table) (i j first : Bool) :
    quadratic (generators i j first).1 (generators i j first).2 (mixed t) =
      some (0, t.B i j first, 0) := by
  apply quadratic_sumPair i j
  intro u v
  apply quadratic_sumBool first
  intro a
  by_cases h : u = i ∧ v = j
  · rcases h with ⟨rfl, rfl⟩
    by_cases ha : a = first
    · subst a
      simp [quadratic, linear_axisHat, linear_diagonalHat, Rays.both, Rays.product]
    · simp [quadratic, linear_axisHat, linear_diagonalHat, Rays.both, Rays.product, ha]
  · simp [quadratic, linear_axisHat, linear_diagonalHat, Rays.both, Rays.product, h]

/-- Exact output of the rational evaluator, in the basis x², xy, y². -/
theorem quadratic_compile (t : Table) (i j first : Bool) :
    quadratic (generators i j first).1 (generators i j first).2 (compile t) =
      some (t.A first (if first then i else j), t.B i j first, t.D i j) := by
  simp [compile, quadratic, Rays.both, quadratic_axes, quadratic_diagonals, quadratic_mixed]

/-- The formula holds on both bounding rays and at the origin as well as in the interior. -/
theorem eval_compile (t : Table) (i j first : Bool) {x y : ℝ} (hx : 0 ≤ x) (hy : 0 ≤ y) :
    eval (blend x y (generators i j first).1) (blend x y (generators i j first).2) (compile t) =
      (t.A first (if first then i else j) : ℝ) * x ^ 2 + (t.B i j first : ℝ) * x * y +
        (t.D i j : ℝ) * y ^ 2 := by
  rw [Rays.quadratic_sound hx hy (quadratic_compile t i j first)]
  unfold Rays.form
  ring

private def sample : Table where
  A first s := if first then (if s then 3/2 else -2) else (if s then 4 else -1/2)
  D i j := if i = j then 1 else -1/3
  B i j first := if i && !j then (if first then -5/2 else 7/4) else 2

/-- Both magnitude orders at weights (3, 2), plus forward and reversed sector checks. -/
theorem sample_checks :
    eval (5 : ℚ) (-2) (compile sample) = -17/6 ∧
    eval (2 : ℚ) (-5) (compile sample) = 14/3 ∧
    Sectors.polynomial (compile sample) false true false true = some (3/2, -5/2, -1/3) ∧
    Sectors.polynomial (compile sample) true false true true = some (1/2, -7/4, 1/3) := by
  decide +kernel

#print axioms axisHat_linear
#print axioms diagonalHat_atom
#print axioms compile_mem
#print axioms compile_resolved
#print axioms linear_axisHat
#print axioms linear_diagonalHat
#print axioms quadratic_compile
#print axioms eval_compile
#print axioms sample_checks

end NumSpec.Fan
