namespace NumSpec.Sectors

def sign (pos : Bool) : ℚ := if pos then 1 else -1

def side (f : Flux) (rev : Bool) (p q : ℝ) : ℝ :=
  if rev then -(eval q p f) else eval p q f

def SectorBound (g : ℝ → ℝ → ℝ) (M : Bool → ℚ) : Prop :=
  ∀ (i j : Bool) (s a b y : ℝ), 0 ≤ a → a ≤ b → b ≤ s → 0 ≤ y → y ≤ s →
    (b ≤ y ∨ y ≤ a) →
    let d := (sign i : ℝ) * (g (sign i * b) (sign j * y) - g (sign i * a) (sign j * y))
    0 ≤ d ∧ d ≤ (M i : ℝ) * s * (b - a)

end NumSpec.Sectors
