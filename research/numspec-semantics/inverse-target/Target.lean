import Mathlib

namespace IndependentInverse

-- The opening numerical illustration, including agreement on the axes and
-- diagonals, is omitted. The three observations below are at a general scale.

abbrev Flux := ℝ → ℝ → ℝ

noncomputable def physicalFlux (x : ℝ) : ℝ := x ^ 2 / 2

def IsConsistent (F : Flux) : Prop :=
  ∀ x : ℝ, F x x = physicalFlux x

noncomputable def update (F : Flux) (lam l x r : ℝ) : ℝ :=
  x + lam * (F l x - F x r)

def InBox (radius l x r : ℝ) : Prop :=
  (-radius ≤ l ∧ l ≤ radius) ∧
  (-radius ≤ x ∧ x ≤ radius) ∧
  (-radius ≤ r ∧ r ≤ radius)

def ComponentwiseMonotoneOnBox (H : ℝ → ℝ → ℝ → ℝ) (radius : ℝ) : Prop :=
  ∀ l x r l' x' r' : ℝ,
    InBox radius l x r → InBox radius l' x' r' →
    l ≤ l' → x ≤ x' → r ≤ r' →
    H l x r ≤ H l' x' r'

def SupportsCFL (F : Flux) (c : ℝ) : Prop :=
  0 < c ∧
  ∀ lam : ℝ, 0 < lam →
    ComponentwiseMonotoneOnBox (update F lam) (c / lam)

def FitsObservations (F : Flux) (t a b z : ℝ) : Prop :=
  F t 0 = (1 + a) * t ^ 2 / 2 ∧
  F 0 (-t) = (1 + b) * t ^ 2 / 2 ∧
  F (-t) t = -z * t ^ 2 / 2

def Attainable (t a b z c : ℝ) : Prop :=
  ∃ F : Flux, IsConsistent F ∧ FitsObservations F t a b z ∧ SupportsCFL F c

def JointBounds (a b z c : ℝ) : Prop :=
  let d := 1 / c - 1
  (0 ≤ a ∧ a ≤ d) ∧ (0 ≤ b ∧ b ≤ d) ∧ 0 ≤ z ∧ a + b + z ≤ 2 * d

def FeasibilityEquivalence : Prop :=
  ∀ t a b z c : ℝ, 0 < t → 0 < c →
    (Attainable t a b z c ↔ JointBounds a b z c)

noncomputable def optimalCFL (a b z : ℝ) : ℝ :=
  1 / (1 + max (max a b) ((a + b + z) / 2))

def AttainedOptimalValue : Prop :=
  ∀ t a b z : ℝ, 0 < t → 0 ≤ a → 0 ≤ b → 0 ≤ z →
    Attainable t a b z (optimalCFL a b z) ∧
    ∀ c : ℝ, Attainable t a b z c → c ≤ optimalCFL a b z

-- I interpret “piecewise quadratic” as a finite partition with a polynomial
-- of total degree at most two on each piece. No shape for the pieces is specified.
def IsPiecewiseQuadratic (F : Flux) : Prop :=
  ∃ (n : ℕ) (piece : ℝ → ℝ → Fin n),
    ∀ i : Fin n, ∃ A B C D E G : ℝ, ∀ x y : ℝ, piece x y = i →
      F x y = A * x ^ 2 + B * x * y + C * y ^ 2 + D * x + E * y + G

def SimultaneousAttainment : Prop :=
  ∀ a b z : ℝ, 0 ≤ a → 0 ≤ b → 0 ≤ z →
    ∃ F : Flux, IsPiecewiseQuadratic F ∧ IsConsistent F ∧
      SupportsCFL F (optimalCFL a b z) ∧
      ∀ t : ℝ, 0 < t → FitsObservations F t a b z

def InverseCFL : Prop :=
  FeasibilityEquivalence ∧ AttainedOptimalValue ∧ SimultaneousAttainment

end IndependentInverse
