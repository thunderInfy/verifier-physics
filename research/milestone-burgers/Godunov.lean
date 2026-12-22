import Mathlib.Algebra.BigOperators.Intervals
import Mathlib.Data.Real.Sqrt
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
# H2 to H6 for the Godunov flux of Burgers' equation, as one theorem

The hypotheses are those of research/milestone-burgers/CONVERGENCE_SCOPE.md, section 3. The box `[m, M]` and the step
ratio `lam` are quantified inside the theorem (`godunov_H2_to_H6`), so covering the CFL region is part of the proof:
there is no list of sign cells and no sampled `lam`.

What it is about:

* `F` is the `scheme.numerical_flux` string of the `godunov` row of specs/burgers.json, copied by hand here.
  GodunovSpec.lean.in replaces the copy by what Lean reads from the bytes of that file.
* The spec declares a numerical flux and no separate update. docs/spec-format.md gives the update such a row means,
  `u_i - lam (F(u_i, u_{i+1}) - F(u_{i-1}, u_i))`, and `update` below is that definition. So "the scheme is in flux
  form" is a definition here, not a result. Part 1 of the theorem is its consequence with content: over every
  finite window of cells the total changes only by the two end fluxes.
* Everything is over the real numbers. Nothing here is about floating point, PyClaw or convergence.

Checked with `lake env lean` from lean/. There is no lakefile entry: this file is not part of the PhysVerify library, so
it does not move the Lean key. The output is in Godunov.check.txt.
-/

namespace BurgersGodunov

/-- The Godunov flux as the spec writes it, with `sqrt (x^2)` for `|x|`. -/
noncomputable def F (uL uR : ℝ) : ℝ :=
  (((uL + √(uL ^ 2)) / 2 - (uR - √(uR ^ 2)) / 2 +
    √(((uL + √(uL ^ 2)) / 2 + (uR - √(uR ^ 2)) / 2) ^ 2)) / 2) ^ 2 / 2

/-- The update that a declared two-point flux `G` means (docs/spec-format.md). A definition, not a result. -/
def update (G : ℝ → ℝ → ℝ) (lam a b c : ℝ) : ℝ := b - lam * (G b c - G a b)

/-- One time step on the whole line. -/
def step (G : ℝ → ℝ → ℝ) (lam : ℝ) (u : ℤ → ℝ) (i : ℤ) : ℝ :=
  update G lam (u (i - 1)) (u i) (u (i + 1))

/-- The hypotheses H2 to H6 for the flux `G` of `u_t + (u^2/2)_x = 0`, on the box `[m, M]` at the ratio `lam`. -/
def HypothesesH2toH6 (G : ℝ → ℝ → ℝ) (m M lam : ℝ) : Prop :=
  -- H2: over the cells p, ..., p + n - 1 the total changes only by the two end fluxes
  (∀ (u : ℤ → ℝ) (p : ℤ) (n : ℕ),
    ∑ k ∈ Finset.range n, (step G lam u (p + k) - u (p + k)) =
      -(lam * (G (u (p + n - 1)) (u (p + n)) - G (u (p - 1)) (u p)))) ∧
  -- H3: consistency with u^2/2
  (∀ u, G u u = u ^ 2 / 2) ∧
  -- H4: Lipschitz on the box, with constant max |m| |M| for the larger of the two changes
  (∀ a ∈ Set.Icc m M, ∀ b ∈ Set.Icc m M, ∀ a' ∈ Set.Icc m M, ∀ b' ∈ Set.Icc m M,
    |G a b - G a' b'| ≤ max |m| |M| * max |a - a'| |b - b'|) ∧
  -- H5: the update is non-decreasing in each argument on the box
  (∀ a ∈ Set.Icc m M, ∀ b ∈ Set.Icc m M, ∀ c ∈ Set.Icc m M,
    ∀ a' ∈ Set.Icc m M, ∀ b' ∈ Set.Icc m M, ∀ c' ∈ Set.Icc m M,
    a ≤ a' → b ≤ b' → c ≤ c' → update G lam a b c ≤ update G lam a' b' c') ∧
  -- H6: from data in the box, every value at every step is in the box and satisfies the CFL bound
  (∀ u : ℤ → ℝ, (∀ i, u i ∈ Set.Icc m M) → ∀ (n : ℕ) (i : ℤ),
    (step G lam)^[n] u i ∈ Set.Icc m M ∧ lam * |(step G lam)^[n] u i| ≤ 1)

/-- The spec's formula is `max (max(uL, 0)^2) (min(uR, 0)^2) / 2`. -/
theorem F_eq_max (a b : ℝ) : F a b = max ((max a 0) ^ 2) ((min b 0) ^ 2) / 2 := by
  have ha : (a + |a|) / 2 = max a 0 := by
    rcases le_total 0 a with h | h
    · rw [abs_of_nonneg h, max_eq_left h]; ring
    · rw [abs_of_nonpos h, max_eq_right h]; ring
  have hb : (b - |b|) / 2 = min b 0 := by
    rcases le_total 0 b with h | h
    · rw [abs_of_nonneg h, min_eq_right h]; ring
    · rw [abs_of_nonpos h, min_eq_left h]; ring
  simp only [F, Real.sqrt_sq_eq_abs, ha, hb]
  have hp : 0 ≤ max a 0 := le_max_right _ _
  have hq : min b 0 ≤ 0 := min_le_right _ _
  generalize max a 0 = p at hp ⊢
  generalize min b 0 = q at hq ⊢
  rcases le_total 0 (p + q) with h | h
  · rw [abs_of_nonneg h, max_eq_left (by nlinarith)]; ring
  · rw [abs_of_nonpos h, max_eq_right (by nlinarith)]; ring

theorem F_diag (u : ℝ) : F u u = u ^ 2 / 2 := by
  rw [F_eq_max]
  rcases le_total 0 u with h | h
  · rw [max_eq_left h, min_eq_right h, max_eq_left (by simpa using sq_nonneg u)]
  · rw [max_eq_right h, min_eq_left h, max_eq_right (by simpa using sq_nonneg u)]

/-- `t ↦ t^2` has Lipschitz constant `2 K` on `[-K, K]`. -/
theorem abs_sq_sub_sq_le {K s t : ℝ} (hs : |s| ≤ K) (ht : |t| ≤ K) : |s ^ 2 - t ^ 2| ≤ 2 * K * |s - t| := by
  rw [show s ^ 2 - t ^ 2 = (s + t) * (s - t) by ring, abs_mul]
  exact mul_le_mul_of_nonneg_right (by linarith [abs_add_le s t]) (abs_nonneg _)

theorem abs_posPart_le (a : ℝ) : |max a 0| ≤ |a| := by
  simpa using abs_max_sub_max_le_abs a 0 0

theorem abs_negPart_le (b : ℝ) : |min b 0| ≤ |b| := by
  simpa using abs_min_sub_min_le_max b 0 0 0

theorem F_lipschitz {K a b a' b' : ℝ} (ha : |a| ≤ K) (hb : |b| ≤ K) (ha' : |a'| ≤ K) (hb' : |b'| ≤ K) :
    |F a b - F a' b'| ≤ K * max |a - a'| |b - b'| := by
  have hK : 0 ≤ K := (abs_nonneg a).trans ha
  have h1 := abs_sq_sub_sq_le ((abs_posPart_le a).trans ha) ((abs_posPart_le a').trans ha')
  have h2 := abs_sq_sub_sq_le ((abs_negPart_le b).trans hb) ((abs_negPart_le b').trans hb')
  have p1 : |max a 0 - max a' 0| ≤ max |a - a'| |b - b'| :=
    (abs_max_sub_max_le_abs a a' 0).trans (le_max_left _ _)
  have p2 : |min b 0 - min b' 0| ≤ max |a - a'| |b - b'| := by
    refine le_trans ?_ (le_max_right |a - a'| |b - b'|)
    simpa using abs_min_sub_min_le_max b 0 b' 0
  have q1 := h1.trans (mul_le_mul_of_nonneg_left p1 (by positivity : 0 ≤ 2 * K))
  have q2 := h2.trans (mul_le_mul_of_nonneg_left p2 (by positivity : 0 ≤ 2 * K))
  have h := (abs_max_sub_max_le_max ((max a 0) ^ 2) ((min b 0) ^ 2) ((max a' 0) ^ 2) ((min b' 0) ^ 2)).trans
    (max_le q1 q2)
  rw [F_eq_max, F_eq_max, ← sub_div, abs_div, abs_two]
  linarith

/-- `F` is non-decreasing in its first argument and non-increasing in its second, for all states. -/
theorem F_mono {a a' b b' : ℝ} (ha : a ≤ a') (hb : b' ≤ b) : F a b ≤ F a' b' := by
  rw [F_eq_max, F_eq_max]
  have hp : (max a 0) ^ 2 ≤ (max a' 0) ^ 2 :=
    pow_le_pow_left₀ (le_max_right _ _) (max_le_max_right 0 ha) 2
  have hq : (min b 0) ^ 2 ≤ (min b' 0) ^ 2 := by
    have h1 : min b' 0 ≤ min b 0 := min_le_min_right 0 hb
    have h2 : min b 0 ≤ 0 := min_le_right _ _
    nlinarith
  linarith [max_le_max hp hq]

/-- What the middle state can do: raising it from `b` to `b'` raises `F b' c` and lowers `F a b'` by at most
`K (b' - b)` together, not `K (b' - b)` each. This is why the bound is `lam K ≤ 1` and not `lam K ≤ 1/2`. -/
theorem F_middle {K a b b' c : ℝ} (hb : |b| ≤ K) (hb' : |b'| ≤ K) (h : b ≤ b') :
    (F b' c - F b c) + (F a b - F a b') ≤ K * (b' - b) := by
  have hp0 : 0 ≤ max b 0 := le_max_right _ _
  have hp : max b 0 ≤ max b' 0 := max_le_max_right 0 h
  have hpK : max b' 0 ≤ K := (le_abs_self _).trans ((abs_posPart_le b').trans hb')
  have hq0 : min b' 0 ≤ 0 := min_le_right _ _
  have hq : min b 0 ≤ min b' 0 := min_le_min_right 0 h
  have hqK : -min b 0 ≤ K := (neg_le_abs _).trans ((abs_negPart_le b).trans hb)
  have e : max b 0 + min b 0 = b := by rw [max_add_min, add_zero]
  have e' : max b' 0 + min b' 0 = b' := by rw [max_add_min, add_zero]
  -- each max grows by at most the growth of its changed entry
  have g1 : max ((max b' 0) ^ 2) ((min c 0) ^ 2) - max ((max b 0) ^ 2) ((min c 0) ^ 2) ≤
      (max b' 0) ^ 2 - (max b 0) ^ 2 := by
    rw [sub_le_iff_le_add]
    exact max_le (by linarith [le_max_left ((max b 0) ^ 2) ((min c 0) ^ 2)])
      (by nlinarith [le_max_right ((max b 0) ^ 2) ((min c 0) ^ 2)])
  have g2 : max ((max a 0) ^ 2) ((min b 0) ^ 2) - max ((max a 0) ^ 2) ((min b' 0) ^ 2) ≤
      (min b 0) ^ 2 - (min b' 0) ^ 2 := by
    rw [sub_le_iff_le_add]
    exact max_le (by nlinarith [le_max_left ((max a 0) ^ 2) ((min b' 0) ^ 2)])
      (by linarith [le_max_right ((max a 0) ^ 2) ((min b' 0) ^ 2)])
  have s1 : (max b' 0) ^ 2 - (max b 0) ^ 2 ≤ 2 * K * (max b' 0 - max b 0) := by nlinarith
  have s2 : (min b 0) ^ 2 - (min b' 0) ^ 2 ≤ 2 * K * (min b' 0 - min b 0) := by nlinarith
  have s : 2 * K * (max b' 0 - max b 0) + 2 * K * (min b' 0 - min b 0) = 2 * (K * (b' - b)) := by
    linear_combination (2 * K) * e' - (2 * K) * e
  simp only [F_eq_max]
  linarith

theorem update_mono {K lam a b c a' b' c' : ℝ} (hlam : 0 ≤ lam) (hcfl : lam * K ≤ 1)
    (hb : |b| ≤ K) (hb' : |b'| ≤ K) (h1 : a ≤ a') (h2 : b ≤ b') (h3 : c ≤ c') :
    update F lam a b c ≤ update F lam a' b' c' := by
  have mid := mul_le_mul_of_nonneg_left (F_middle (a := a) (c := c) hb hb' h2) hlam
  have cfl := mul_le_mul_of_nonneg_right hcfl (sub_nonneg.mpr h2)
  have left := mul_le_mul_of_nonneg_left (F_mono h1 (le_refl b')) hlam
  have right := mul_le_mul_of_nonneg_left (F_mono (le_refl b') h3) hlam
  simp only [update]
  linarith

/-- Flux form over a window, for every flux. -/
theorem sum_step (G : ℝ → ℝ → ℝ) (lam : ℝ) (u : ℤ → ℝ) (p : ℤ) (n : ℕ) :
    ∑ k ∈ Finset.range n, (step G lam u (p + k) - u (p + k)) =
      -(lam * (G (u (p + n - 1)) (u (p + n)) - G (u (p - 1)) (u p))) := by
  induction n with
  | zero => simp
  | succ n ih =>
    rw [Finset.sum_range_succ, ih]
    have e : p + ((n + 1 : ℕ) : ℤ) - 1 = p + n := by push_cast; ring
    have e' : p + ((n + 1 : ℕ) : ℤ) = p + n + 1 := by push_cast; ring
    rw [e, e']
    simp only [step, update]
    ring

theorem abs_le_of_mem {m M x : ℝ} (h : x ∈ Set.Icc m M) : |x| ≤ max |m| |M| :=
  abs_le_max_abs_abs h.1 h.2

/-- **H2 to H6 for Godunov's flux**, for every box `[m, M]` and every step ratio `lam > 0` with
`lam * max |m| |M| ≤ 1`. -/
theorem godunov_H2_to_H6 (m M lam : ℝ) (hmM : m ≤ M) (hlam : 0 < lam) (hcfl : lam * max |m| |M| ≤ 1) :
    HypothesesH2toH6 F m M lam := by
  have mono : ∀ a ∈ Set.Icc m M, ∀ b ∈ Set.Icc m M, ∀ c ∈ Set.Icc m M,
      ∀ a' ∈ Set.Icc m M, ∀ b' ∈ Set.Icc m M, ∀ c' ∈ Set.Icc m M,
      a ≤ a' → b ≤ b' → c ≤ c' → update F lam a b c ≤ update F lam a' b' c' :=
    fun _ _ _ hb _ _ _ _ _ hb' _ _ h1 h2 h3 =>
      update_mono hlam.le hcfl (abs_le_of_mem hb) (abs_le_of_mem hb') h1 h2 h3
  -- a constant state is kept, so monotonicity bounds one step by the constant states m and M
  have flat : ∀ k, update F lam k k k = k := fun k => by simp only [update]; ring
  have one : ∀ u : ℤ → ℝ, (∀ i, u i ∈ Set.Icc m M) → ∀ i, step F lam u i ∈ Set.Icc m M := by
    intro u hu i
    have hm : m ∈ Set.Icc m M := ⟨le_rfl, hmM⟩
    have hM : M ∈ Set.Icc m M := ⟨hmM, le_rfl⟩
    have lo := mono m hm m hm m hm _ (hu (i - 1)) _ (hu i) _ (hu (i + 1)) (hu _).1 (hu _).1 (hu _).1
    have hi := mono _ (hu (i - 1)) _ (hu i) _ (hu (i + 1)) M hM M hM M hM (hu _).2 (hu _).2 (hu _).2
    rw [flat] at lo hi
    exact ⟨lo, hi⟩
  have all : ∀ (n : ℕ) (u : ℤ → ℝ), (∀ i, u i ∈ Set.Icc m M) → ∀ i, (step F lam)^[n] u i ∈ Set.Icc m M := by
    intro n
    induction n with
    | zero => exact fun u hu i => hu i
    | succ n ih =>
      intro u hu i
      rw [Function.iterate_succ_apply]
      exact ih _ (one u hu) i
  exact ⟨sum_step F lam, F_diag,
    fun a ha b hb a' ha' b' hb' =>
      F_lipschitz (abs_le_of_mem ha) (abs_le_of_mem hb) (abs_le_of_mem ha') (abs_le_of_mem hb'),
    mono,
    fun u hu n i => ⟨all n u hu i,
      (mul_le_mul_of_nonneg_left (abs_le_of_mem (all n u hu i)) hlam.le).trans hcfl⟩⟩

#print axioms F_eq_max
#print axioms godunov_H2_to_H6

end BurgersGodunov
