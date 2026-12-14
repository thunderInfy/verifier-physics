import Generated.U7Gluing
import Generated.RusanovSharp
-- `Generated.U7Gluing` is the generated gluing file of schemes/burgers-rusanov.json, byte for byte as
-- `tools/sign_cover.py emit-gluing` writes it (bbdf8f3c127850ddda07.lean, recorded as accepted in
-- benchmark/sign_cover/lean_gluing_results.json); it proves `u7_monotone3` (c = 1/3, every λ > 0).
-- `Generated.RusanovSharp` is the file `physverify.parametric` checks for
-- parametric/burgers-rusanov-monotone-sharp.json, theorem texts equal to its record (emit_sharp.py); it proves
-- `s0_monotonicity_sharp` (every c > 1/3 fails at SOME λ > 0). run.sh in this folder compiles both, unmodified.

/-!
# Both parts of the Rusanov proposition against an independently written target

`IndependentTargetFull.target_i` and `target_ii` were written by a clean-room model session that saw only the
paper's Setting and Proposition paragraphs (README in this folder). They are pasted verbatim from `target.lean`,
between `noncomputable section` and `end`, which only let Lean accept `def`s on `ℝ`.

* `full_i` proves part (i) (every 0 < c ≤ 1/3, every λ > 0) from the generated `u7_monotone3`: the box of c sits
  inside the box of 1/3, then the same algebraic bridge as `flagship_independent` (../RusanovFlagship.lean).
* `full_ii` proves part (ii) (every c > 1/3, every λ > 0, a violating pair) from the generated
  `s0_monotonicity_sharp`, which gives the violation at some λ₀ only. The bridge to every λ is ours: the flux is
  homogeneous of degree 2 (`F (s p) (s q) = s² F p q` for s > 0), so `H_λ (s w) = s · H_{λ s} w`, and
  `λ |s x| = λ₀ |x|` with s = λ₀ / λ. Scaling the generated pair by λ₀ / λ moves it into the box of λ and keeps the
  order and the strict decrease.
-/

open PhysVerify PhysVerify.Scheme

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

namespace W9Full

open IndependentTargetFull

/-- Copied from `W9.abs_sub_abs_eq` (../RusanovFlagship.lean). The generated flux writes `√((√(x^2) - √(y^2))^2)`;
after `√(z^2) = |z|` this is `||x| - |y||`. -/
theorem abs_sub_abs_eq (x y : ℝ) : |(|x| - |y|)| = 2 * max |x| |y| - |x| - |y| := by
  rcases le_total |x| |y| with h | h
  · rw [max_eq_right h, abs_of_nonpos (by linarith)]; ring
  · rw [max_eq_left h, abs_of_nonneg (by linarith)]; ring

/-- Copied from `W9.box_of` (../RusanovFlagship.lean): the target's box condition at 1/3 gives the generated one. -/
theorem box_of (lam u : ℝ) (hlam : 0 < lam) (hu : lam * |u| ≤ 1 / 3) :
    0 ≤ (-1 : ℝ) * lam * u + (1 : ℝ) / 3 ∧ 0 ≤ lam * u + (1 : ℝ) / 3 := by
  have h1 := mul_le_mul_of_nonneg_left (le_abs_self u) hlam.le
  have h2 := mul_le_mul_of_nonneg_left (neg_abs_le u) hlam.le
  constructor <;> nlinarith

/-- The other direction, at any bound c: the generated box at λ₀ and c, for x, puts `s x` (s = λ₀ / λ) in the
target's box at λ and c. -/
theorem scaled_box (lam lam0 c x : ℝ) (hlam : 0 < lam) (hlam0 : 0 < lam0)
    (h : 0 ≤ c + ((-1 : ℝ) * lam0 * x) ∧ 0 ≤ c + (lam0 * x)) : lam * |lam0 / lam * x| ≤ c := by
  have hs : lam * (lam0 / lam) = lam0 := by field_simp
  rw [abs_mul, abs_of_pos (div_pos hlam0 hlam), ← mul_assoc, hs, ← abs_of_pos hlam0, ← abs_mul]
  exact abs_le.mpr ⟨by linarith [h.2], by linarith [h.1]⟩

/-- The flux is homogeneous of degree 2 under positive scaling. -/
theorem F_smul (s p q : ℝ) (hs : 0 < s) : F (s * p) (s * q) = s ^ 2 * F p q := by
  simp only [F, f, M, abs_mul, abs_of_pos hs, ← mul_max_of_nonneg _ _ hs.le]
  ring

/-- Hence the update scales: `H_λ (s w) = s · H_{λ s} w` for s > 0. -/
theorem H_smul (lam s a b d : ℝ) (hs : 0 < s) :
    H lam (s * a, s * b, s * d) = s * H (lam * s) (a, b, d) := by
  simp only [H, F_smul s _ _ hs]
  ring

end W9Full

open IndependentTargetFull in
/-- Part (i), every 0 < c ≤ 1/3 and every λ > 0, from the generated `u7_monotone3` (c = 1/3). -/
theorem full_i : IndependentTargetFull.target_i := by
  intro c _hc0 hc lam hlam u v hu hv huv
  obtain ⟨a, b, d⟩ := u
  obtain ⟨a', b', d'⟩ := v
  obtain ⟨hu1, hu2, hu3⟩ := hu
  obtain ⟨hv1, hv2, hv3⟩ := hv
  obtain ⟨ha, hb, hd⟩ := huv
  have h := u7_monotone3 lam hlam a b d a' b' d'
    (W9Full.box_of lam a hlam (hu1.trans hc)) (W9Full.box_of lam b hlam (hu2.trans hc))
    (W9Full.box_of lam d hlam (hu3.trans hc)) (W9Full.box_of lam a' hlam (hv1.trans hc))
    (W9Full.box_of lam b' hlam (hv2.trans hc)) (W9Full.box_of lam d' hlam (hv3.trans hc)) ha hb hd
  simp only [Real.sqrt_sq_eq_abs, W9Full.abs_sub_abs_eq] at h
  convert h using 1 <;> simp only [H, F, f, M] <;> ring

open IndependentTargetFull in
/-- Part (ii), every c > 1/3 and every λ > 0, from the generated `s0_monotonicity_sharp` (some λ₀ > 0) and the
scaling lemmas above. -/
theorem full_ii : IndependentTargetFull.target_ii := by
  intro c _hc0 hc lam hlam
  by_contra hno
  apply s0_monotonicity_sharp c hc
  intro lam0 hlam0 a b d a' b' d' ha hb hd ha' hb' hd' hab hbb hdd
  by_contra hle
  rw [not_le] at hle
  simp only [Real.sqrt_sq_eq_abs, W9Full.abs_sub_abs_eq] at hle
  have hs : 0 < lam0 / lam := div_pos hlam0 hlam
  have hls : lam * (lam0 / lam) = lam0 := by field_simp
  apply hno
  refine ⟨(lam0 / lam * a, lam0 / lam * b, lam0 / lam * d), (lam0 / lam * a', lam0 / lam * b', lam0 / lam * d'),
    ⟨?_, ?_, ?_⟩, ⟨?_, ?_, ?_⟩, ⟨?_, ?_, ?_⟩, ?_⟩
  · exact mul_le_mul_of_nonneg_left hab hs.le
  · exact mul_le_mul_of_nonneg_left hbb hs.le
  · exact mul_le_mul_of_nonneg_left hdd hs.le
  · exact W9Full.scaled_box lam lam0 c a hlam hlam0 ha
  · exact W9Full.scaled_box lam lam0 c b hlam hlam0 hb
  · exact W9Full.scaled_box lam lam0 c d hlam hlam0 hd
  · exact W9Full.scaled_box lam lam0 c a' hlam hlam0 ha'
  · exact W9Full.scaled_box lam lam0 c b' hlam hlam0 hb'
  · exact W9Full.scaled_box lam lam0 c d' hlam hlam0 hd'
  · rw [W9Full.H_smul lam _ _ _ _ hs, W9Full.H_smul lam _ _ _ _ hs, hls]
    refine mul_lt_mul_of_pos_left ?_ hs
    convert hle using 1 <;> simp only [H, F, f, M] <;> ring

#print axioms full_i
#print axioms full_ii
