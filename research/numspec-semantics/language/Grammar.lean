namespace NumSpec.Language

open Rays (Line linear quadratic both neg selectMax)
open Sectors (generators)

/-- Atoms stay in a fixed chain of five lines on each cone. -/
inductive Atom : Flux → Prop where
  | L : Atom .L
  | R : Atom .R
  | zero : Atom (.sub .L .L)
  | neg {a} : Atom a → Atom (.scale (-1) a)
  | abs {a} : Atom a → Atom (.abs a)
  | max {a b} : Atom a → Atom b → Atom (.max a b)

/-- A positive part may compare a difference of two atoms with zero. -/
inductive Linear : Flux → Prop where
  | atom {a} : Atom a → Linear a
  | posSub {a b} : Atom a → Atom b → Linear (.max (.sub a b) (.sub .L .L))
  | add {a b} : Linear a → Linear b → Linear (.add a b)
  | sub {a b} : Linear a → Linear b → Linear (.sub a b)
  | scale (k : ℚ) {a} : Linear a → Linear (.scale k a)

/-- Homogeneous quadratic syntax supported by the sector evaluator. -/
inductive Quadratic : Flux → Prop where
  | mul {a b} : Linear a → Linear b → Quadratic (.mul a b)
  | square {a} : Linear a → Quadratic (.square a)
  | add {a b} : Quadratic a → Quadratic b → Quadratic (.add a b)
  | sub {a b} : Quadratic a → Quadratic b → Quadratic (.sub a b)
  | scale (k : ℚ) {a} : Quadratic a → Quadratic (.scale k a)

inductive AtomLine : Line → Prop where
  | bottom : AtomLine (-1, -1)
  | lower : AtomLine (0, -1)
  | zero : AtomLine (0, 0)
  | upper : AtomLine (0, 1)
  | top : AtomLine (1, 1)

variable {p q a b : Line} {f : Flux}

theorem AtomLine.comparable (ha : AtomLine a) (hb : AtomLine b) :
    (a.1 ≤ b.1 ∧ a.2 ≤ b.2) ∨ (b.1 ≤ a.1 ∧ b.2 ≤ a.2) := by
  cases ha <;> cases hb <;> decide

private theorem AtomLine.negated (ha : AtomLine a) : AtomLine (neg a) := by
  cases ha <;> simp [neg] <;> constructor

private theorem AtomLine.select (ha : AtomLine a) (hb : AtomLine b) :
    ∃ c, selectMax a b = some c ∧ AtomLine c := by
  unfold selectMax
  split
  · exact ⟨b, rfl, hb⟩
  · next h =>
      rw [if_pos ((ha.comparable hb).resolve_left h)]
      exact ⟨a, rfl, ha⟩

private theorem AtomLine.posSub (ha : AtomLine a) (hb : AtomLine b) :
    ∃ c, selectMax (a.1 - b.1, a.2 - b.2) (0, 0) = some c := by
  unfold selectMax
  rcases ha.comparable hb with ⟨h₁, h₂⟩ | ⟨h₁, h₂⟩
  · rw [if_pos (And.intro (sub_nonpos.mpr h₁) (sub_nonpos.mpr h₂))]
    exact ⟨_, rfl⟩
  · rw [if_pos (And.intro (sub_nonneg.mpr h₁) (sub_nonneg.mpr h₂))]
    split <;> exact ⟨_, rfl⟩

theorem generator_lines (i j first : Bool) :
    AtomLine (generators i j first).1 ∧ AtomLine (generators i j first).2 := by
  cases first <;> cases i <;> cases j <;> constructor <;> constructor

/-- The hypotheses on the inputs are symmetric, so this covers swapped inputs too. -/
theorem Atom.lines (hf : Atom f) (hp : AtomLine p) (hq : AtomLine q) :
    ∃ a, linear p q f = some a ∧ AtomLine a := by
  induction hf with
  | L => exact ⟨p, rfl, hp⟩
  | R => exact ⟨q, rfl, hq⟩
  | zero => exact ⟨_, by simp [linear, both], .zero⟩
  | neg _ ih =>
    obtain ⟨a, ha, h⟩ := ih
    exact ⟨_, by simp [linear, ha, Rays.neg], h.negated⟩
  | abs _ ih =>
    obtain ⟨a, ha, h⟩ := ih
    simpa only [linear, ha, Option.bind_some] using h.select h.negated
  | max _ _ ih ig =>
    obtain ⟨a, ha, h⟩ := ih
    obtain ⟨b, hb, k⟩ := ig
    simpa only [linear, ha, hb, Option.bind_some] using h.select k

theorem Linear.lines (hf : Linear f) (hp : AtomLine p) (hq : AtomLine q) :
    ∃ a, linear p q f = some a := by
  induction hf with
  | atom h =>
    obtain ⟨a, ha, _⟩ := h.lines hp hq
    exact ⟨a, ha⟩
  | posSub h k =>
    obtain ⟨a, ha, ha'⟩ := h.lines hp hq
    obtain ⟨b, hb, hb'⟩ := k.lines hp hq
    simpa [linear, both, ha, hb] using ha'.posSub hb'
  | add _ _ ih ig | sub _ _ ih ig =>
    obtain ⟨a, ha⟩ := ih
    obtain ⟨b, hb⟩ := ig
    simp [linear, both, ha, hb]
  | scale _ _ ih =>
    obtain ⟨a, ha⟩ := ih
    simp [linear, ha]

theorem Quadratic.forms (hf : Quadratic f) (hp : AtomLine p) (hq : AtomLine q) :
    ∃ c, quadratic p q f = some c := by
  induction hf with
  | mul h k =>
    obtain ⟨a, ha⟩ := h.lines hp hq
    obtain ⟨b, hb⟩ := k.lines hp hq
    simp [quadratic, both, ha, hb]
  | square h =>
    obtain ⟨a, ha⟩ := h.lines hp hq
    simp [quadratic, ha]
  | add _ _ ih ig | sub _ _ ih ig =>
    obtain ⟨a, ha⟩ := ih
    obtain ⟨b, hb⟩ := ig
    simp [quadratic, both, ha, hb]
  | scale _ _ ih =>
    obtain ⟨a, ha⟩ := ih
    simp [quadratic, ha]

theorem Quadratic.resolved (hf : Quadratic f) : Resolved f := by
  intro rev i j first
  have pair (d : Line) : ∃ u v, d = (u, v) := ⟨d.1, d.2, rfl⟩
  obtain ⟨hp, hq⟩ := generator_lines i j first
  cases rev
  · obtain ⟨c, hc⟩ := hf.forms hp hq
    simp [Sectors.coefficients, Sectors.polynomial, hc]
    exact pair _
  · obtain ⟨c, hc⟩ := hf.forms hq hp
    simp [Sectors.coefficients, Sectors.polynomial, hc]
    exact pair _

#print axioms AtomLine.comparable
#print axioms Atom.lines
#print axioms Linear.lines
#print axioms Quadratic.forms
#print axioms Quadratic.resolved

end NumSpec.Language
