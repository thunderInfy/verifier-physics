import Mathlib.Data.Real.Basic

noncomputable section

namespace IndependentTargetFull

def f (u : ℝ) : ℝ := u ^ 2 / 2

def M (p q : ℝ) : ℝ := max |p| |q|

def F (p q : ℝ) : ℝ :=
  (1 / 2 : ℝ) * (f p + f q) - (1 / 2 : ℝ) * M p q * (q - p)

def H (lam : ℝ) (u : ℝ × ℝ × ℝ) : ℝ :=
  let (a, b, d) := u
  b - lam * (F b d - F a b)

def cflBox (lam c : ℝ) : Set (ℝ × ℝ × ℝ) :=
  {u | lam * |u.1| ≤ c ∧ lam * |u.2.1| ≤ c ∧ lam * |u.2.2| ≤ c}

-- In both parts we spell out u ≤ v by comparing each of the three coordinates,
-- exactly as required by the componentwise order in the Setting.
def componentwiseLE (u v : ℝ × ℝ × ℝ) : Prop :=
  u.1 ≤ v.1 ∧ u.2.1 ≤ v.2.1 ∧ u.2.2 ≤ v.2.2

-- We state monotonicity directly as the Setting's implication for any two
-- points in the box, with the same componentwise comparison as in part (ii).
def target_i : Prop :=
  ∀ c : ℝ, 0 < c → c ≤ 1 / 3 →
    ∀ lam : ℝ, 0 < lam →
      ∀ u v : ℝ × ℝ × ℝ,
        u ∈ cflBox lam c → v ∈ cflBox lam c →
        componentwiseLE u v → H lam u ≤ H lam v

def target_ii : Prop :=
  ∀ c : ℝ, 0 < c → c > 1 / 3 →
    ∀ lam : ℝ, 0 < lam →
      ∃ u v : ℝ × ℝ × ℝ,
        componentwiseLE u v ∧ u ∈ cflBox lam c ∧ v ∈ cflBox lam c ∧
        H lam v < H lam u

end IndependentTargetFull

end

namespace RusanovPilot
open IndependentTargetFull

def Step (lam c : ℝ) : Prop :=
  ∀ u v : ℝ × ℝ × ℝ, u ∈ cflBox lam c → v ∈ cflBox lam c →
    componentwiseLE u v → H lam u ≤ H lam v

def Positive : Prop := ∀ lam : ℝ, 0 < lam → Step lam (1/3)

def Sharp : Prop := ∀ c : ℝ, 0 ≤ c → ∀ lam : ℝ, 0 < lam →
  (Step lam c ↔ c ≤ 1/3)

def Pair : Prop :=
  let u : ℝ × ℝ × ℝ := (-2/5, 2/5, -2/5)
  let v : ℝ × ℝ × ℝ := (-2/5, 1/2, -2/5)
  u ∈ cflBox 1 (1/2) ∧ v ∈ cflBox 1 (1/2) ∧
    componentwiseLE u v ∧ H 1 v < H 1 u

end RusanovPilot
