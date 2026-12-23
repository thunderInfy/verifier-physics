import OnlyIf
import Mathlib.Analysis.Calculus.ContDiff.Operations
import Mathlib.Analysis.Calculus.Deriv.Pow

/-!
# The limit as a quotient, fixed weights, and Burgers
-/

namespace LamBlend
open Set

/-- For `0 < w` the first case of `monotone_iff` is `lam |f'| ≤ min(1, (1 - w)/w)`. -/
theorem limit_of_pos (lam w lo hi : ℝ) (f : ℝ → ℝ) (hw : 0 < w) :
    (∀ u ∈ Icc lo hi, lam * |deriv f u| ≤ 1 ∧ w * (1 + lam * |deriv f u|) ≤ 1) ↔
      ∀ u ∈ Icc lo hi, lam * |deriv f u| ≤ min 1 ((1 - w) / w) := by
  refine forall₂_congr fun u _ => ?_
  rw [le_min_iff, le_div_iff₀ hw]
  constructor <;> rintro ⟨h1, h2⟩ <;> exact ⟨h1, by linarith⟩

/-- For `w = 0` it is `lam |f'| ≤ 1`. -/
theorem limit_of_zero (lam lo hi : ℝ) (f : ℝ → ℝ) :
    (∀ u ∈ Icc lo hi, lam * |deriv f u| ≤ 1 ∧ (0 : ℝ) * (1 + lam * |deriv f u|) ≤ 1) ↔
      ∀ u ∈ Icc lo hi, lam * |deriv f u| ≤ 1 := by
  simp

/-- An exact shift has `lam |f'| = 1`. -/
theorem abs_of_shift {lam lo hi : ℝ} {f : ℝ → ℝ} (h0 : 0 < lam)
    (h : (∀ u ∈ Icc lo hi, lam * deriv f u = 1) ∨ (∀ u ∈ Icc lo hi, lam * deriv f u = -1)) :
    ∀ u ∈ Icc lo hi, lam * |deriv f u| = 1 := by
  intro u hu
  rw [← abs_of_pos h0, ← abs_mul]
  rcases h with h | h <;> rw [h u hu] <;> norm_num

/-- Lax-Friedrichs. -/
theorem lax_friedrichs (lam lo hi : ℝ) (f : ℝ → ℝ) (h0 : 0 < lam) (hf : ContDiff ℝ 1 f) (hI : lo < hi) :
    MonotoneIn (Icc lo hi) (update lam 0 f) ↔ ∀ u ∈ Icc lo hi, lam * |deriv f u| ≤ 1 := by
  rw [monotone_iff lam 0 lo hi f h0 le_rfl zero_le_one hf hI, limit_of_zero]
  exact ⟨fun h => h.elim id fun h u hu => (abs_of_shift h0 h u hu).le, .inl⟩

/-- FORCE. -/
theorem force (lam lo hi : ℝ) (f : ℝ → ℝ) (h0 : 0 < lam) (hf : ContDiff ℝ 1 f) (hI : lo < hi) :
    MonotoneIn (Icc lo hi) (update lam (1 / 2) f) ↔ ∀ u ∈ Icc lo hi, lam * |deriv f u| ≤ 1 := by
  rw [monotone_iff lam (1 / 2) lo hi f h0 (by norm_num) (by norm_num) hf hI]
  exact ⟨fun h => h.elim (fun h u hu => (h u hu).1) fun h u hu => (abs_of_shift h0 h u hu).le,
    fun h => .inl fun u hu => ⟨h u hu, by linarith [h u hu]⟩⟩

/-- Richtmyer. -/
theorem richtmyer (lam lo hi : ℝ) (f : ℝ → ℝ) (h0 : 0 < lam) (hf : ContDiff ℝ 1 f) (hI : lo < hi) :
    MonotoneIn (Icc lo hi) (update lam 1 f) ↔
      (∀ u ∈ Icc lo hi, deriv f u = 0) ∨
      (∀ u ∈ Icc lo hi, lam * deriv f u = 1) ∨
      (∀ u ∈ Icc lo hi, lam * deriv f u = -1) := by
  rw [monotone_iff lam 1 lo hi f h0 zero_le_one le_rfl hf hI]
  refine or_congr_left (forall₂_congr fun u _ => ⟨fun h => ?_, fun h => by rw [h]; norm_num⟩)
  have h1 : lam * |deriv f u| ≤ 0 := by linarith [h.2]
  exact abs_nonpos_iff.1 (nonpos_of_mul_nonpos_right h1 h0)

/-- The weight `1/(1 + c)` with a prescribed Courant number `c`. -/
theorem prescribed_courant (lam c lo hi : ℝ) (f : ℝ → ℝ) (h0 : 0 < lam) (hc : 0 < c) (hc1 : c ≤ 1)
    (hf : ContDiff ℝ 1 f) (hI : lo < hi) :
    MonotoneIn (Icc lo hi) (update lam (1 / (1 + c)) f) ↔
      (∀ u ∈ Icc lo hi, lam * |deriv f u| ≤ c) ∨
      (∀ u ∈ Icc lo hi, lam * deriv f u = 1) ∨
      (∀ u ∈ Icc lo hi, lam * deriv f u = -1) := by
  have h1 : 0 < 1 + c := by linarith
  rw [monotone_iff lam (1 / (1 + c)) lo hi f h0 (by positivity) (by rw [div_le_one h1]; linarith) hf hI]
  refine or_congr_left (forall₂_congr fun u _ => ?_)
  rw [one_div_mul_eq_div, div_le_one h1]
  exact ⟨fun h => by linarith [h.2], fun h => ⟨h.trans hc1, by linarith⟩⟩

/-- Burgers' equation on `[-M, M]`. -/
theorem burgers (lam w M : ℝ) (h0 : 0 < lam) (hw : 0 ≤ w) (hw1 : w ≤ 1) (hM : 0 < M) :
    MonotoneIn (Icc (-M) M) (update lam w fun u => u ^ 2 / 2) ↔ lam * M ≤ 1 ∧ w * (1 + lam * M) ≤ 1 := by
  have hf : ContDiff ℝ 1 fun u : ℝ => u ^ 2 / 2 := (contDiff_id.pow 2).div_const 2
  have hd : ∀ u : ℝ, deriv (fun u : ℝ => u ^ 2 / 2) u = u := fun u =>
    (((hasDerivAt_pow 2 u).div_const 2).congr_deriv (by norm_num)).deriv
  rw [monotone_iff lam w (-M) M _ h0 hw hw1 hf (by linarith)]
  simp only [hd]
  have hz : (0 : ℝ) ∈ Icc (-M) M := ⟨by linarith, hM.le⟩
  constructor
  · rintro (h | h | h)
    · simpa only [abs_of_pos hM] using h M ⟨by linarith, le_rfl⟩
    · exact absurd (h 0 hz) (by norm_num)
    · exact absurd (h 0 hz) (by norm_num)
  · rintro ⟨h1, h2⟩
    left
    intro u hu
    have h3 : lam * |u| ≤ lam * M := mul_le_mul_of_nonneg_left (abs_le.2 hu) h0.le
    exact ⟨h3.trans h1, (mul_le_mul_of_nonneg_left (by linarith) hw).trans h2⟩

end LamBlend
