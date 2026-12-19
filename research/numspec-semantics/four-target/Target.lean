import Mathlib

namespace IndependentFour

def Consistent (F : ℝ → ℝ → ℝ) : Prop :=
  ∀ x : ℝ, F x x = x ^ 2 / 2

def Observations (F : ℝ → ℝ → ℝ) (t A B C W : ℝ) : Prop :=
  F t 0 = A ∧ F 0 (-t) = B ∧ F (-t) t = C ∧ F t (-t) = W

noncomputable def H (F : ℝ → ℝ → ℝ) (stepRatio l x r : ℝ) : ℝ :=
  x + stepRatio * (F l x - F x r)

def MonotoneUpdates (F : ℝ → ℝ → ℝ) (c : ℝ) : Prop :=
  ∀ stepRatio : ℝ, 0 < stepRatio →
    let I := Set.Icc (-c / stepRatio) (c / stepRatio)
    ∀ l₁ x₁ r₁ l₂ x₂ r₂ : ℝ,
      l₁ ∈ I → x₁ ∈ I → r₁ ∈ I →
      l₂ ∈ I → x₂ ∈ I → r₂ ∈ I →
      l₁ ≤ l₂ → x₁ ≤ x₂ → r₁ ≤ r₂ →
      H F stepRatio l₁ x₁ r₁ ≤ H F stepRatio l₂ x₂ r₂

def Attains (F : ℝ → ℝ → ℝ) (t A B C W c : ℝ) : Prop :=
  0 < c ∧ Consistent F ∧ Observations F t A B C W ∧ MonotoneUpdates F c

def Attainable (t A B C W c : ℝ) : Prop :=
  ∃ F : ℝ → ℝ → ℝ, Attains F t A B C W c

def DataConditions (t A B C W : ℝ) : Prop :=
  A ≥ t ^ 2 / 2 ∧ B ≥ t ^ 2 / 2 ∧ C ≤ 0 ∧ W ≥ max A B

noncomputable def M (t A B C W : ℝ) : ℝ :=
  max (max (2 * A) (2 * B))
    (max (A + B - C) (max (W - C) (W + |A - B| - t ^ 2 / 2)))

def FourObservationClaim : Prop :=
  ∀ t A B C W : ℝ, 0 < t →
    ((∃ c : ℝ, Attainable t A B C W c) ↔ DataConditions t A B C W) ∧
    (DataConditions t A B C W →
      let upper := t ^ 2 / M t A B C W
      {c : ℝ | Attainable t A B C W c} = Set.Ioc 0 upper ∧
      ∃ F : ℝ → ℝ → ℝ, Attains F t A B C W upper ∧
        ∀ s : ℝ, 0 < s →
          let k := (s / t) ^ 2
          Observations F s (k * A) (k * B) (k * C) (k * W))

end IndependentFour
