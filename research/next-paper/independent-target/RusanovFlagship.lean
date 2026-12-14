import Generated.U7Gluing
-- `Generated.U7Gluing` is the generated gluing file of schemes/burgers-rusanov.json, byte for byte as
-- `tools/sign_cover.py emit-gluing` writes it (bbdf8f3c127850ddda07.lean, the record in
-- benchmark/sign_cover/lean_gluing_results.json), compiled to an .olean by run.sh in this folder.

/-!
# The flagship theorem against an independently written target

`IndependentTarget.target` below was written by a separate model session that saw only the paper's Setting and
Proposition paragraphs (README in this folder: prompt, inputs, model). It is pasted verbatim from
`codex_target.lean`, between `noncomputable section` and `end`, which only let Lean accept `def`s on `ℝ`.

`flagship_independent` proves that target from the generated `u7_monotone3`. The bridge is algebra only:
`√(x^2) = |x|`, `√((|x| - |y|)^2) = ||x| - |y||`, `|x| + |y| + ||x| - |y|| = 2 max |x| |y|`, and
`λ|u| ≤ 1/3 ↔ 0 ≤ -λu + 1/3 ∧ 0 ≤ λu + 1/3` (one direction is used).
-/

open PhysVerify PhysVerify.Scheme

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

namespace W9

/-- The generated flux writes `√((√(x^2) - √(y^2))^2)`; after `√(z^2) = |z|` this is `||x| - |y||`. -/
theorem abs_sub_abs_eq (x y : ℝ) : |(|x| - |y|)| = 2 * max |x| |y| - |x| - |y| := by
  rcases le_total |x| |y| with h | h
  · rw [max_eq_right h, abs_of_nonpos (by linarith)]; ring
  · rw [max_eq_left h, abs_of_nonneg (by linarith)]; ring

/-- The target's box condition gives the generated one: its six linear inequalities, two per value. -/
theorem box_of (lam u : ℝ) (hlam : 0 < lam) (hu : lam * |u| ≤ 1 / 3) :
    0 ≤ (-1 : ℝ) * lam * u + (1 : ℝ) / 3 ∧ 0 ≤ lam * u + (1 : ℝ) / 3 := by
  have h1 := mul_le_mul_of_nonneg_left (le_abs_self u) hlam.le
  have h2 := mul_le_mul_of_nonneg_left (neg_abs_le u) hlam.le
  constructor <;> nlinarith

end W9

theorem flagship_independent : IndependentTarget.target := by
  intro lam hlam a b d a' b' d' hu hv ha hb hd
  obtain ⟨hu1, hu2, hu3⟩ := hu
  obtain ⟨hv1, hv2, hv3⟩ := hv
  have h := u7_monotone3 lam hlam a b d a' b' d'
    (W9.box_of lam a hlam hu1) (W9.box_of lam b hlam hu2) (W9.box_of lam d hlam hu3)
    (W9.box_of lam a' hlam hv1) (W9.box_of lam b' hlam hv2) (W9.box_of lam d' hlam hv3) ha hb hd
  simp only [Real.sqrt_sq_eq_abs, W9.abs_sub_abs_eq] at h
  convert h using 1 <;>
    simp only [IndependentTarget.H, IndependentTarget.F, IndependentTarget.f, IndependentTarget.M] <;> ring

#print axioms flagship_independent
