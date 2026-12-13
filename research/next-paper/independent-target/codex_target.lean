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
