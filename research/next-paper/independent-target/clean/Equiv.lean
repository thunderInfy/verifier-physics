import Mathlib

/-!
# The clean-room target is the same statement as the first one

`CleanTarget` is `clean/target.lean` (the blind target rewritten in the clean-room sandbox) pasted verbatim with
one textual change, its namespace `IndependentTarget` renamed to `CleanTarget` (both occurrences).
`IndependentTarget` is `../codex_target.lean` (the first blind target) pasted verbatim, as in
`../RusanovFlagship.lean`. Each sits between `noncomputable section` and `end`, which only let Lean accept `def`s
on `ℝ`. `clean_iff_first` shows that the two `target`s are the same proposition, so `flagship_independent`
(`../RusanovFlagship.lean`, proved from the generated `u7_monotone3`, `../run.log`) proves the clean target too.
-/

noncomputable section

namespace CleanTarget

def f (u : ℝ) : ℝ := u ^ 2 / 2

def M (p q : ℝ) : ℝ := max |p| |q|

def F (uL uR : ℝ) : ℝ :=
  (1 / 2 : ℝ) * (f uL + f uR) - (1 / 2 : ℝ) * M uL uR * (uR - uL)

def H (lam a b d : ℝ) : ℝ :=
  b - lam * (F b d - F a b)

def inBox (lam c a b d : ℝ) : Prop :=
  lam * |a| ≤ c ∧ lam * |b| ≤ c ∧ lam * |d| ≤ c

-- The three explicit inequalities express the paper's componentwise order
-- on the two triples (a, b, d) and (a', b', d') in the same CFL box.
def target : Prop :=
  ∀ (lam : ℝ), 0 < lam →
    ∀ (a b d a' b' d' : ℝ),
      inBox lam (1 / 3) a b d →
      inBox lam (1 / 3) a' b' d' →
      a ≤ a' → b ≤ b' → d ≤ d' →
      H lam a b d ≤ H lam a' b' d'

end CleanTarget

end

noncomputable section

namespace IndependentTarget

def f (u : ℝ) : ℝ := u ^ 2 / 2

def M (p q : ℝ) : ℝ := max |p| |q|

def F (uL uR : ℝ) : ℝ :=
  (1 / 2) * (f uL + f uR) - (1 / 2) * M uL uR * (uR - uL)

def H (lam a b d : ℝ) : ℝ :=
  b - lam * (F b d - F a b)

def inBox (lam c a b d : ℝ) : Prop :=
  lam * |a| ≤ c ∧ lam * |b| ≤ c ∧ lam * |d| ≤ c

-- We write the inequalities explicitly because the paper compares the two
-- triples coordinate by coordinate and requires both to lie in the box.
def target : Prop :=
  ∀ lam : ℝ, 0 < lam →
    ∀ a b d a' b' d' : ℝ,
      inBox lam (1 / 3) a b d →
      inBox lam (1 / 3) a' b' d' →
      a ≤ a' → b ≤ b' → d ≤ d' →
      H lam a b d ≤ H lam a' b' d'

end IndependentTarget

end

theorem clean_iff_first : CleanTarget.target ↔ IndependentTarget.target := Iff.rfl

#print axioms clean_iff_first
