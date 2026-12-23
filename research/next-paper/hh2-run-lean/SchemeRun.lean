import Hh2Flux
import Kappa

/-!
# The run of the scheme, from the one-face inequality

`schemeUpdate`, `schemeStep`, `schemeRun` are `update`, `rowStep`, `rowRun` of ../roe-run-lean with `schemeFlux`, the flux
by cases, in the place of the formulas of a file. `schemeRun_pos` gets the whole run from `OneFace`, which
SchemeFace.lean proves. `rowRun_eq` says that the run of the file, computed in Lean, is the run of the scheme.
-/

namespace OneStep

/-- The speed `|u| + √(g h)` of a cell. -/
noncomputable def waveSpeed (g : ℝ) (U : State) : ℝ := |U.2 / U.1| + √(g * U.1)

/-- One step of the scheme for the cell `B` between `A` and `C`. -/
noncomputable def schemeUpdate (g lam : ℝ) (A B C : State) : State :=
  (B.1 - lam * ((schemeFlux g B C).1 - (schemeFlux g A B).1), B.2 - lam * ((schemeFlux g B C).2 - (schemeFlux g A B).2))

/-- One step of the scheme for a row of `n` cells with a copy of the end cell beyond each end. -/
noncomputable def schemeStep (g : ℝ) (n : ℕ) (lam : ℝ) (W : Row) : Row :=
  fun i => schemeUpdate g lam (leftOf W i) (W i) (rightOf n W i)

/-- **A run of the scheme**: the row before step `k`, when step `j` uses `lam j = dt/dx`. -/
noncomputable def schemeRun (g : ℝ) (n : ℕ) (lam : ℕ → ℝ) (W : Row) : ℕ → Row
  | 0 => W
  | k + 1 => schemeStep g n (lam k) (schemeRun g n lam W k)

/-- The one-face inequality: `S` bounds the speed in the two cells of the face. The left cell loses less than the first
bound through the face, the right cell less than the second. -/
def OneFace (g : ℝ) : Prop := ∀ (S : ℝ) (U V : State), 0 < U.1 → 0 < V.1 → waveSpeed g U ≤ S → waveSpeed g V ≤ S →
  (schemeFlux g U V).1 < U.1 * (kappa2 * S + (2 - kappa2) * (U.2 / U.1)) / 2 ∧
    -(schemeFlux g U V).1 < V.1 * (kappa2 * S - (2 - kappa2) * (V.2 / V.1)) / 2

/-- One step of one cell. -/
theorem schemeUpdate_pos {g lam S : ℝ} {A B C : State} (face : OneFace g) (hA : 0 < A.1) (hB : 0 < B.1) (hC : 0 < C.1)
    (hl : 0 < lam) (sA : waveSpeed g A ≤ S) (sB : waveSpeed g B ≤ S) (sC : waveSpeed g C ≤ S)
    (cfl : lam * S ≤ 1 / kappa2) : 0 < (schemeUpdate g lam A B C).1 := by
  have k : 0 < kappa2 := by linarith [nine_eighths_lt_kappa2]
  have loss : (schemeFlux g B C).1 - (schemeFlux g A B).1 < kappa2 * S * B.1 := by
    linarith [(face S B C hB hC sB sC).1, (face S A B hA hB sA sB).2]
  have h1 := mul_lt_mul_of_pos_left loss hl
  rw [le_div_iff₀ k] at cfl
  have h2 := mul_le_mul_of_nonneg_right cfl hB.le
  change 0 < B.1 - lam * _
  linarith

/-- One step of a row. The neighbours of a cell of the row are cells of the row. -/
theorem schemeStep_pos {g lam : ℝ} {n : ℕ} {W : Row} (face : OneFace g) (hW : ∀ i < n, 0 < (W i).1) (hl : 0 < lam)
    (cfl : ∀ i < n, lam * waveSpeed g (W i) ≤ 1 / kappa2) : ∀ i < n, 0 < (schemeStep g n lam W i).1 := by
  intro i hi
  have h1 : i - 1 < n := by omega
  have h2 : min (i + 1) (n - 1) < n := by omega
  have s : ∀ j < n, waveSpeed g (W j) ≤ 1 / kappa2 / lam := fun j hj => by
    rw [le_div_iff₀ hl, mul_comm]
    exact cfl j hj
  exact schemeUpdate_pos face (hW _ h1) (hW _ hi) (hW _ h2) hl (s _ h1) (s _ hi) (s _ h2)
    (mul_div_cancel₀ _ hl.ne').le

/-- The whole run, from the one-face inequality. -/
theorem schemeRun_pos {g : ℝ} {n : ℕ} {W : Row} (face : OneFace g) (hW : ∀ i < n, 0 < (W i).1) {N : ℕ} {lam : ℕ → ℝ}
    (cfl : ∀ k < N, 0 < lam k ∧ ∀ i < n, lam k * waveSpeed g (schemeRun g n lam W k i) ≤ 1 / kappa2) :
    ∀ k ≤ N, ∀ i < n, 0 < (schemeRun g n lam W k i).1 := by
  intro k
  induction k with
  | zero => exact fun _ => hW
  | succ k ih => exact fun hk => schemeStep_pos face (ih (by omega)) (cfl k hk).1 (cfl k hk).2

/-- The value of the formulas of the file at any face is the flux of the scheme. **Where `D = 0` this uses Lean's
convention `0/0 = 0`**, through `bytes_eq_scheme_zero_div_zero`; elsewhere it does not. -/
theorem bytes_value (g : ℝ) (U V : State) :
    (hh2.numericalFlux.1.value (pairEnv g U V), hh2.numericalFlux.2.value (pairEnv g U V)) = schemeFlux g U V := by
  by_cases h : q1 g U V = 0 ∨ q2 g U V = 0
  · exact bytes_eq_scheme_zero_div_zero h
  · obtain ⟨h1, h2⟩ := not_or.1 h
    rw [bytes_fst, bytes_snd, q1, q2, fix2_eq h1, fix2_eq h2]
    rfl

/-- The run of the file, with the values that Lean gives to its formulas, is the run of the scheme. -/
theorem rowRun_eq (g : ℝ) (n : ℕ) (lam : ℕ → ℝ) (W : Row) (k : ℕ) : hh2.rowRun g n lam W k = schemeRun g n lam W k := by
  induction k with
  | zero => rfl
  | succ k ih =>
    funext i
    change hh2.update g (lam k) _ _ _ = schemeUpdate g (lam k) _ _ _
    rw [ih, Problem.update, schemeUpdate, ← bytes_value, ← bytes_value]

/-- A wave of the face has `l = 0` and `d = 0`. There the formula of the file divides 0 by 0. -/
def ZeroWave (g : ℝ) (U V : State) : Prop :=
  (uBar U V - cBar g U V = 0 ∧ gap (uBar U V - cBar g U V) (vel U - √(g * U.1)) (vel V - √(g * V.1)) = 0) ∨
    (uBar U V + cBar g U V = 0 ∧ gap (uBar U V + cBar g U V) (vel U + √(g * U.1)) (vel V + √(g * V.1)) = 0)

/-- On a row of positive depths the formulas of the file are defined if and only if no face has a `ZeroWave`. -/
theorem definedRow_iff {g : ℝ} {n : ℕ} {W : Row} (hg : 0 < g) (hW : ∀ i < n, 0 < (W i).1) :
    hh2.DefinedRow g n W ↔ ∀ i < n, ¬ZeroWave g (leftOf W i) (W i) ∧ ¬ZeroWave g (W i) (rightOf n W i) := by
  refine forall_congr' fun i => forall_congr' fun hi => ?_
  have h1 : 0 < (leftOf W i).1 := hW _ (by omega)
  have h2 : 0 < (rightOf n W i).1 := hW _ (by omega)
  have h0 := hW i hi
  rw [ZeroWave, ZeroWave, not_or, not_or, ← defined_pair_iff hg h1 h0, ← defined_pair_iff hg h0 h2]
  exact ⟨fun h => ⟨h.2.2.2.1, h.2.2.2.2⟩,
    fun h => ⟨hh2_defined_cell hg h1, hh2_defined_cell hg h0, hh2_defined_cell hg h2, h.1, h.2⟩⟩

end OneStep
