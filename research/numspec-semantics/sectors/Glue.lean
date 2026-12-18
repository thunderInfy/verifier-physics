/- Append after Checker.lean, noncomputable section and Common.lean,
   with Mathlib.Tactic.Linarith imported at the top. -/
namespace NumSpec.Sectors

variable {g : ℝ → ℝ → ℝ} {M N : Bool → ℚ} {f : Flux} {s : ℝ}

/-- The unit secant already forces each coefficient to be nonnegative. -/
private theorem coeff_nonneg (hg : SectorBound g M) (i : Bool) : 0 ≤ (M i : ℝ) := by
  have h := hg i true 1 0 1 0 le_rfl zero_le_one le_rfl le_rfl zero_le_one (.inr le_rfl)
  simpa using h.1.trans h.2

/-- On a signed half interval, the two closed sectors meet at the magnitude
    of the fixed argument. Add the secants there if the endpoints straddle it. -/
private theorem secant (hg : SectorBound g M) {q : ℝ} (hq : |q| ≤ s)
    (i : Bool) (a b : ℝ) (ha : 0 ≤ a) (hab : a ≤ b) (hb : b ≤ s) :
    let d := (sign i : ℝ) * (g (sign i * b) q - g (sign i * a) q)
    0 ≤ d ∧ d ≤ (M i : ℝ) * s * (b - a) := by
  obtain ⟨j, hj⟩ : ∃ j, (sign j : ℝ) * |q| = q := by
    rcases le_total 0 q with h | h
    · exact ⟨true, by simp [sign, abs_of_nonneg h]⟩
    · exact ⟨false, by simp [sign, abs_of_nonpos h]⟩
  have piece := fun x y hx hxy hy =>
    hg i j s x y |q| hx hxy hy (abs_nonneg q) hq
  rw [hj] at piece
  rcases le_total b |q| with h | h
  · exact piece a b ha hab hb (.inl h)
  rcases le_total |q| a with k | k
  · exact piece a b ha hab hb (.inr k)
  have left := piece a |q| ha k hq (.inl le_rfl)
  have right := piece |q| b (abs_nonneg q) h hb (.inr le_rfl)
  constructor
  · linarith only [left.1, right.1]
  · linarith only [left.2, right.2]

/-- Reverse the negative half interval and chain at zero for opposite signs. -/
private theorem glue_zero (F : ℝ → ℝ) {u v : ℝ}
    (hu : |u| ≤ s) (hv : |v| ≤ s) (huv : u ≤ v)
    (h : ∀ (i : Bool) (a b : ℝ), 0 ≤ a → a ≤ b → b ≤ s →
      0 ≤ (sign i : ℝ) * (F (sign i * b) - F (sign i * a))) :
    F u ≤ F v := by
  have pos := h true
  have neg := h false
  simp [sign, sub_nonneg] at pos neg
  have hu' : -u ≤ s := (neg_le_abs u).trans hu
  have hv' : v ≤ s := (le_abs_self v).trans hv
  rcases le_total 0 u with h₀ | h₀
  · exact pos u v h₀ huv hv'
  rcases le_total v 0 with h₁ | h₁
  · simpa using neg (-v) (-u) (neg_nonneg.mpr h₁) (neg_le_neg huv) hu'
  have hleft : F u ≤ F 0 := by
    simpa using neg 0 (-u) le_rfl (neg_nonneg.mpr h₀) hu'
  exact hleft.trans (pos 0 v le_rfl h₁ hv')

private theorem side_mono (hg : SectorBound g M) {q u v : ℝ}
    (hq : |q| ≤ s) (hu : |u| ≤ s) (hv : |v| ≤ s) (huv : u ≤ v) :
    g u q ≤ g v q :=
  glue_zero (fun x => g x q) hu hv huv fun i a b ha hab hb =>
    (secant hg hq i a b ha hab hb).1

/-- Moving the center changes both interfaces. On each half interval their
    combined loss, scaled by the step ratio, is at most the center gap. -/
private theorem center_mono (hf : SectorBound (side f false) M)
    (hr : SectorBound (side f true) N) {lam : ℝ} (hlam : 0 < lam)
    (hbudget : ∀ i, ((M i : ℝ) + N i) * (lam * s) ≤ 1)
    {l r u v : ℝ} (hl : |l| ≤ s) (hright : |r| ≤ s)
    (hu : |u| ≤ s) (hv : |v| ≤ s) (huv : u ≤ v) :
    H f lam (l, u, r) ≤ H f lam (l, v, r) := by
  apply glue_zero (fun x => H f lam (l, x, r)) hu hv huv
  intro i a b ha hab hb
  have loss := add_le_add (secant hf hright i a b ha hab hb).2 (secant hr hl i a b ha hab hb).2
  have bound : lam * ((M i : ℝ) * s * (b - a) + (N i : ℝ) * s * (b - a)) ≤ b - a := by
    calc
      _ = ((M i : ℝ) + N i) * (lam * s) * (b - a) := by ring
      _ ≤ b - a := mul_le_of_le_one_left (sub_nonneg.mpr hab) (hbudget i)
  have h := (mul_le_mul_of_nonneg_left loss hlam.le).trans bound
  cases i <;> norm_num [sign, side, H] at h ⊢ <;> linarith only [h]

/-- Signed interface secants certify monotonicity throughout the real CFL box,
    including the rational radius itself. -/
theorem glue {R : ℚ} (hf : SectorBound (side f false) M) (hr : SectorBound (side f true) N)
    (hR : ∀ i, (M i + N i) * R ≤ 1) :
    ∀ c : ℝ, 0 < c → c ≤ (R : ℝ) → MonotoneUnderCFL f c := by
  intro c _ hc lam hlam
  let s := c / lam
  have hbudget (i : Bool) : ((M i : ℝ) + N i) * (lam * s) ≤ 1 := by
    have he : lam * s = c := mul_div_cancel₀ c hlam.ne'
    rw [he]
    apply (mul_le_mul_of_nonneg_left hc (add_nonneg (coeff_nonneg hf i) (coeff_nonneg hr i))).trans
    exact_mod_cast hR i
  rintro ⟨l, u, r⟩ ⟨l', v, r'⟩ hu hv ho
  simp only [inBox, ← le_div_iff₀' hlam, ordered] at hu hv ho
  have left := side_mono hf hu.2.1 hu.1 hv.1 ho.1
  have right := side_mono hr hu.2.1 hu.2.2 hv.2.2 ho.2.2
  calc
    H f lam (l, u, r) ≤ H f lam (l', u, r') := by
      apply sub_le_sub_left
      exact mul_le_mul_of_nonneg_left (sub_le_sub (neg_le_neg_iff.mp right) left) hlam.le
    _ ≤ H f lam (l', v, r') := center_mono hf hr hlam hbudget hv.1 hv.2.2 hu.2.1 hv.2.1 ho.2.1

#print axioms glue

end NumSpec.Sectors
