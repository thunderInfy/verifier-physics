/-! Infinite prefix and suffix bounds at a certified positive CFL. -/

namespace NumSpec.Primitive.Prefix

open Cumulative

noncomputable section

variable {F : ℝ → ℝ → ℝ} {c lam : ℝ} {u : ℤ → ℝ}

/-- Structural conclusions at time n, independent of the corner value. -/
structure Evolution (F : ℝ → ℝ → ℝ) (c lam : ℝ) (u : ℤ → ℝ) (n : ℕ) : Prop where
  summable : Summable ((S F lam)^[n] u)
  box : ∀ j, lam * |(S F lam)^[n] u j| ≤ c
  interface : Summable (g F ((S F lam)^[n] u))
  mass : (∑' j, (S F lam)^[n] u j) = ∑' j, u j
  primitive : P ((S F lam)^[n] u) = (T F lam)^[n] (P u)

section Certified

variable (h : Rigidity.UnderCFL F c) (hc : 0 < c) (hl : 0 < lam) (hf : Rigidity.Consistent F)
include h hc hl hf

/-- Outer monotonicity reduces the negative side to the mixed corner at radius M. -/
theorem abs_decrement {p q : ℝ} (hp : lam * |p| ≤ c) (hq : lam * |q| ≤ c) :
    |lam * F p q| ≤ max |p| |q| := by
  let M := max |p| |q|
  have bp : |p| ≤ M := le_max_left _ _
  have bq : |q| ≤ M := le_max_right _ _
  have hm := (abs_nonneg p).trans bp
  refine abs_le.mpr ⟨?_, (Corner.decrement_upper h hc hl hf hp hq).trans
    (max_le (max_le ((le_abs_self p).trans bp) ((neg_le_abs q).trans bq)) hm)⟩
  have box : lam * M ≤ c := by
    unfold M
    rw [mul_max_of_nonneg _ _ hl.le]
    exact max_le hp hq
  have cmp : F (-M) M ≤ F p q :=
    (h.left_mono hc M (abs_le.mp bp).1).trans (h.right_anti hc p (abs_le.mp bq).2)
  have mixed := h.mixed_bound hc hf (neg_nonpos.mpr hm) hm
  rw [abs_neg, abs_of_nonneg hm, max_self] at mixed
  have cost : (1 / c - 1) * M ^ 2 ≤ M ^ 2 / c := by
    rw [sub_mul, div_mul_eq_mul_div, one_mul]
    exact sub_le_self _ (sq_nonneg M)
  apply neg_le.mp
  rw [← mul_neg]
  calc
    _ ≤ lam * (M ^ 2 / c) := mul_le_mul_of_nonneg_left
      ((neg_le_neg cmp).trans ((neg_le_abs _).trans (mixed.trans cost))) hl.le
    _ ≤ M := by
      rw [← mul_div_assoc, div_le_iff₀ hc, sq, ← mul_assoc, mul_comm M c]
      exact mul_le_mul_of_nonneg_right box hm

theorem summable_g (hu : Summable u) (hb : ∀ j, lam * |u j| ≤ c) :
    Summable (g F u) := by
  have hv : Summable (fun j => u (j + 1)) := (Equiv.addRight (1 : ℤ)).summable_iff.mpr hu
  apply Summable.of_norm_bounded ((hu.abs.add hv.abs).mul_left lam⁻¹)
  intro j
  have bound := abs_decrement h hc hl hf (hb j) (hb (j + 1))
  rw [abs_mul, abs_of_pos hl] at bound
  rw [Real.norm_eq_abs, ← div_eq_inv_mul, le_div_iff₀ hl, mul_comm]
  exact bound.trans (max_le (le_add_of_nonneg_right (abs_nonneg _))
    (le_add_of_nonneg_left (abs_nonneg _)))

theorem iterate (hu : Summable u) (hb : ∀ j, lam * |u j| ≤ c) (n : ℕ) :
    Evolution F c lam u n := by
  have hp : Corner.AdmissibleAt c lam (P u) := by rwa [Corner.AdmissibleAt, D_P hu]
  induction n with
  | zero => exact ⟨hu, hb, summable_g h hc hl hf hu hb, rfl, rfl⟩
  | succ n ih =>
    have hv := summable_S ih.summable ih.interface lam
    have he : P (S F lam ((S F lam)^[n] u)) = (T F lam)^[n + 1] (P u) := by
      rw [P_S ih.summable ih.interface, ih.primitive, Function.iterate_succ_apply']
    have box := Corner.admissible_iterate h hc hl hp (n + 1)
    rw [← he, Corner.AdmissibleAt, D_P hv] at box
    refine ⟨?_, ?_, ?_, ?_, ?_⟩ <;> rw [Function.iterate_succ_apply']
    · exact hv
    · exact box
    · exact summable_g h hc hl hf hv box
    · exact (mass_S ih.summable ih.interface lam).trans ih.mass
    · exact he

/-- Every old lower bound persists, even if the step gains new bounds. -/
theorem lower_persists (hu : Summable u) (hb : ∀ j, lam * |u j| ≤ c)
    {r : ℝ} (hr : ∀ j, r ≤ P u j) (n : ℕ) : ∀ j, r ≤ P ((S F lam)^[n] u) j := by
  rw [(iterate h hc hl hf hu hb n).primitive]
  have hp : Corner.AdmissibleAt c lam (P u) := by rwa [Corner.AdmissibleAt, D_P hu]
  induction n with
  | zero => exact hr
  | succ n ih =>
    intro j
    have ha := Corner.admissible_iterate h hc hl hp n
    rw [Function.iterate_succ_apply', T, le_sub_comm]
    apply (Corner.decrement_upper h hc hl hf (ha j) (ha (j + 1))).trans
    simp only [D, add_sub_cancel_right, neg_sub]
    exact max_le (max_le (sub_le_sub_left (ih _) _) (sub_le_sub_left (ih _) _))
      (sub_nonneg.mpr (ih _))

end Certified

private theorem upper_iff (hu : Summable u) (r : ℝ) :
    (∀ j, Q u j ≤ r) ↔ ∀ j, (∑' i, u i) - r ≤ P u j := by
  simp only [Q_eq hu]
  constructor
  · intro h j
    simpa only [add_sub_cancel_right] using sub_le_comm.mp (h (j + 1))
  · exact fun h j => sub_le_comm.mpr (h (j - 1))

open Converse

/-- The left tail fixes the additive constant in the actual prefix. -/
theorem valley_data (c lam : ℝ) :
    let V := valley (lam / c)
    let u := D V
    Function.support u ⊆ ({-1, 0, 1, 2} : Set ℤ) ∧
      (∑' j, u j) = 0 ∧ ∀ j, P u j = V j - 2 * (c / lam) := by
  have off (j : ℤ) (hj : j ∉ ({-1, 0, 1, 2} : Finset ℤ)) : D (valley (lam / c)) j = 0 := by
    simp at hj
    simp [D_valley, hj]
  refine ⟨?_, ?_, ?_⟩
  · intro j hj
    by_contra h
    exact hj (off j (by simpa using h))
  · rw [tsum_eq_sum off]
    simp [D_valley]
  · intro j
    unfold P
    rw [tsum_eq_sum (s := ({-1, 0, 1, 2} : Finset ℤ)) (fun i hi => by simp [off i hi])]
    simp [D_valley, valley, one_div]
    split_ifs <;> first | omega | ring

/-- Equality of the two sets of real bounds at every finite time. -/
def Invariant (F : ℝ → ℝ → ℝ) (c lam : ℝ) : Prop :=
  ∀ u : ℤ → ℝ, Summable u → (∀ j, lam * |u j| ≤ c) → ∀ (n : ℕ) (r : ℝ),
    ((∀ j, r ≤ P ((S F lam)^[n] u) j) ↔ ∀ j, r ≤ P u j) ∧
    ((∀ j, Q ((S F lam)^[n] u) j ≤ r) ↔ ∀ j, Q u j ≤ r)

section Decision

variable (h : Rigidity.UnderCFL F c) (hc : 0 < c) (hl : 0 < lam) (hf : Rigidity.Consistent F)
include h hc hl hf

/-- A four-site row gains both the prefix bound b and the suffix bound -b. -/
theorem valley_witness (hne : F (-(c / lam)) (c / lam) ≠ 0) :
    let R := c / lam
    let V := valley (lam / c)
    let u := D V
    let b := min (-(lam * F (-R) R)) (R / 2) - 2 * R
    Summable u ∧ (∀ j, lam * |u j| ≤ c) ∧
      (∀ j, b ≤ P (S F lam u) j) ∧ ¬ (∀ j, b ≤ P u j) ∧
      (∀ j, Q (S F lam u) j ≤ -b) ∧ ¬ (∀ j, Q u j ≤ -b) := by
  let R := c / lam
  let V := valley (lam / c)
  let u := D V
  let b := min (-(lam * F (-R) R)) (R / 2) - 2 * R
  obtain ⟨ha, fin, _, after, before⟩ := Corner.valley_witness h hc hl hf hne
  obtain ⟨_, mass, pre⟩ := valley_data c lam
  have hu : Summable u := summable_of_hasFiniteSupport fin
  have hg := summable_g h hc hl hf hu ha
  have shift (j : ℤ) : P (S F lam u) j = T F lam V j - 2 * R := by
    rw [P_S hu hg, T, D_P hu, pre, T]
    ring
  have gain : ∀ j, b ≤ P (S F lam u) j := by
    intro j
    rw [shift]
    exact (sub_le_sub_iff_right (2 * R)).mpr (after j)
  have old : ¬ (∀ j, b ≤ P u j) := by
    intro hb
    apply before
    intro j
    exact (sub_le_sub_iff_right (2 * R)).mp ((hb j).trans_eq (pre j))
  refine ⟨hu, ha, gain, old, ?_, ?_⟩
  · rw [upper_iff (summable_S hu hg lam), mass_S hu hg, mass, zero_sub, neg_neg]
    exact gain
  · rw [upper_iff hu, mass, zero_sub, neg_neg]
    exact old

theorem corner_iff_prefix :
    F (-(c / lam)) (c / lam) = 0 ↔
      ∀ u : ℤ → ℝ, Summable u → (∀ j, lam * |u j| ≤ c) → ∀ r : ℝ,
        (∀ j, r ≤ P (S F lam u) j) ↔ ∀ j, r ≤ P u j := by
  constructor
  · intro hz u hu hb r
    rw [P_S hu (summable_g h hc hl hf hu hb)]
    exact Corner.lower_step h hc hl hf hz (by rwa [Corner.AdmissibleAt, D_P hu]) r
  · intro all
    by_contra hne
    obtain ⟨hu, hb, after, before, _, _⟩ := valley_witness h hc hl hf hne
    exact before ((all _ hu hb _).mp after)

theorem corner_iff_invariant :
    F (-(c / lam)) (c / lam) = 0 ↔ Invariant F c lam := by
  constructor
  · intro hz u hu hb n r
    have e := iterate h hc hl hf hu hb n
    have hp : Corner.AdmissibleAt c lam (P u) := by rwa [Corner.AdmissibleAt, D_P hu]
    have lower (a : ℝ) : (∀ j, a ≤ P ((S F lam)^[n] u) j) ↔ ∀ j, a ≤ P u j := by
      rw [e.primitive]
      exact Corner.lower_iterate h hc hl hf hz hp n a
    refine ⟨lower r, ?_⟩
    rw [upper_iff e.summable, upper_iff hu, e.mass]
    exact lower _
  · intro all
    exact (corner_iff_prefix h hc hl hf).mpr (fun u hu hb r => (all u hu hb 1 r).1)

theorem homogeneous_iff_invariant (hs : Corner.TwoHomogeneous F) :
    F (-1) 1 = 0 ↔ Invariant F c lam :=
  (Corner.unit_iff_corner hs (div_pos hc hl)).trans (corner_iff_invariant h hc hl hf)

end Decision

end

end NumSpec.Primitive.Prefix
