import Mathlib.Data.Real.Basic
import Mathlib.Tactic.NormNum
import Mathlib.Tactic.Ring

/-! Rational counterexamples for three-point Burgers monotonicity claims. -/

namespace NumSpec

/-- A total, scalar expression in the two states of one interface. -/
inductive Flux where
  | lit (q : ℚ)
  | L
  | R
  | add (x y : Flux)
  | sub (x y : Flux)
  | mul (x y : Flux)
  | square (x : Flux)
  | scale (q : ℚ) (x : Flux)
  | abs (x : Flux)
  | max (x y : Flux)

structure Claim where
  flux : Flux
  bound : ℚ

abbrev Triple (α : Type) := α × α × α

structure Witness where
  lam : ℚ
  u : Triple ℚ
  v : Triple ℚ

section Semantics
variable {α : Type} [Field α] [LinearOrder α] [IsStrictOrderedRing α]

/-- Instantiate at ℝ for the claim and at ℚ for the executable check. -/
def eval (p q : α) : Flux → α
  | .lit r => r
  | .L => p
  | .R => q
  | .add x y => eval p q x + eval p q y
  | .sub x y => eval p q x - eval p q y
  | .mul x y => eval p q x * eval p q y
  | .square x => (eval p q x) ^ 2
  | .scale r x => r * eval p q x
  | .abs x => |eval p q x|
  | .max x y => max (eval p q x) (eval p q y)

/-- Each call evaluates the whole flux at both interfaces of this triple. -/
def H (f : Flux) (lam : α) (u : Triple α) : α :=
  let (a, b, d) := u
  b - lam * (eval b d f - eval a b f)

abbrev inBox (lam c : α) (u : Triple α) : Prop :=
  lam * |u.1| ≤ c ∧ lam * |u.2.1| ≤ c ∧ lam * |u.2.2| ≤ c

abbrev ordered (u v : Triple α) : Prop :=
  u.1 ≤ v.1 ∧ u.2.1 ≤ v.2.1 ∧ u.2.2 ≤ v.2.2

end Semantics

def MonotoneUnderCFL (f : Flux) (c : ℝ) : Prop :=
  ∀ lam : ℝ, 0 < lam → ∀ u v : Triple ℝ,
    inBox lam c u → inBox lam c v → ordered u v → H f lam u ≤ H f lam v

def Claim.holds (s : Claim) : Prop := MonotoneUnderCFL s.flux s.bound

def check (s : Claim) (w : Witness) : Bool :=
  decide (0 < w.lam ∧ inBox w.lam s.bound w.u ∧ inBox w.lam s.bound w.v ∧
    ordered w.u w.v ∧ H s.flux w.lam w.v < H s.flux w.lam w.u)

noncomputable def toReal (u : Triple ℚ) : Triple ℝ :=
  (u.1, u.2.1, u.2.2)

theorem eval_cast (p q : ℚ) (f : Flux) :
    eval (p : ℝ) (q : ℝ) f = (eval p q f : ℚ) := by
  induction f <;> simp [eval, *]

theorem H_cast (f : Flux) (lam : ℚ) (u : Triple ℚ) :
    H f (lam : ℝ) (toReal u) = (H f lam u : ℚ) := by
  rcases u with ⟨a, b, d⟩
  simp [H, toReal, eval_cast]

/-- The Boolean recognizes exactly the real violations at the supplied rational points. -/
theorem check_iff (s : Claim) (w : Witness) :
    check s w = true ↔
      0 < (w.lam : ℝ) ∧
      inBox (w.lam : ℝ) (s.bound : ℝ) (toReal w.u) ∧
      inBox (w.lam : ℝ) (s.bound : ℝ) (toReal w.v) ∧
      ordered (toReal w.u) (toReal w.v) ∧
      H s.flux (w.lam : ℝ) (toReal w.v) < H s.flux (w.lam : ℝ) (toReal w.u) := by
  rw [H_cast, H_cast]
  simp only [check, decide_eq_true_eq, inBox, ordered, toReal]
  norm_cast

theorem sound (s : Claim) (w : Witness) (h : check s w = true) : ¬ s.holds := by
  obtain ⟨hpos, hu, hv, huv, hdrop⟩ := (check_iff s w).mp h
  intro mono
  exact (not_lt_of_ge (mono _ hpos _ _ hu hv huv)) hdrop

#print axioms sound

end NumSpec

namespace NumSpec.Paper

/-- The numerical flux in local.json, parameterized for the negative controls. -/
def rusanov (p q speed : Flux) : Flux :=
  .sub (.scale (1/4) (.add (.square p) (.square q)))
       (.scale (1/2) (.mul speed (.sub q p)))

def localFlux : Flux := rusanov .L .R (.max (.abs .L) (.abs .R))

def spec : Claim := ⟨localFlux, 1/2⟩

def witness : Witness :=
  ⟨1, (-2/5, 2/5, -2/5), (-2/5, 1/2, -2/5)⟩

theorem values :
    H spec.flux witness.lam witness.u = 2/25 ∧
    H spec.flux witness.lam witness.v = 1/20 := by decide +kernel

theorem accepted : check spec witness = true := by decide +kernel

theorem refuted : ¬ spec.holds := sound spec witness accepted

-- Replay the same data with a smaller box, reversed slots, or speed fixed at 2/5.
example : check { spec with bound := 1/3 } witness = false := by decide +kernel
example : check { spec with flux := rusanov .R .L (.max (.abs .R) (.abs .L)) }
    witness = false := by decide +kernel
example : check { spec with flux := rusanov .L .R (.lit (2/5)) }
    witness = false := by decide +kernel

-- Doubling the ratio requires halving the states to keep the same CFL numbers.
example : check spec { witness with lam := 2 } = false := by decide +kernel
example : check spec ⟨2, (-1/5, 1/5, -1/5), (-1/5, 1/4, -1/5)⟩ = true := by decide +kernel

-- Nonpositive step ratios, each box separately, wrong order, and no strict drop.
example : check spec { witness with lam := 0 } = false := by decide +kernel
example : check spec ⟨-1, (0, 0, 0), (1, 0, 0)⟩ = false := by decide +kernel
example : check spec { witness with u := (-2/5, -2, -2/5) } = false := by decide +kernel
example : check spec { witness with v := (-2/5, 3/5, -2/5) } = false := by decide +kernel
example : check spec ⟨1, (0, 1/4, 0), (0, 0, 0)⟩ = false := by decide +kernel
example : check spec { witness with v := witness.u } = false := by decide +kernel

#print axioms accepted
#print axioms refuted

end NumSpec.Paper
