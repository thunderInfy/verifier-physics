namespace NumSpec.Center

open Sectors (side sign glue_zero)

variable {g : ℝ → ℝ → ℝ} {M N : Bounds} {f : Flux} {s : ℝ}

/-- Each midpoint times its interval length is a difference of half-squares. -/
private theorem telescope (M : Bounds) (i : Bool) (s a t b : ℝ) :
    envelope M i s ((a+t)/2) * (t-a) + envelope M i s ((t+b)/2) * (b-t) =
      envelope M i s ((a+b)/2) * (b-a) := by
  unfold envelope
  ring

private theorem secant (hg : Bound g M) {q : ℝ} (hq : |q| ≤ s)
    (i : Bool) (a b : ℝ) (ha : 0 ≤ a) (hab : a ≤ b) (hb : b ≤ s) :
    let d := (sign i : ℝ) * (g (sign i * b) q - g (sign i * a) q)
    0 ≤ d ∧ d ≤ envelope M i s ((a+b)/2) * (b-a) := by
  obtain ⟨j, hj⟩ : ∃ j, (sign j : ℝ) * |q| = q := by
    rcases le_total 0 q with h | h
    · exact ⟨true, by simp [sign, abs_of_nonneg h]⟩
    · exact ⟨false, by simp [sign, abs_of_nonpos h]⟩
  have piece := fun x y hx hxy hy =>
    hg.piece i j s x y |q| hx hxy hy (abs_nonneg q) hq
  rw [hj] at piece
  rcases le_total b |q| with h | h
  · exact piece a b ha hab hb (.inl h)
  rcases le_total |q| a with k | k
  · exact piece a b ha hab hb (.inr k)
  have left := piece a |q| ha k hq (.inl le_rfl)
  have right := piece |q| b (abs_nonneg q) h hb (.inr le_rfl)
  have sum := add_le_add left.2 right.2
  rw [telescope] at sum
  constructor
  · linarith only [left.1, right.1]
  · linarith only [sum]

private theorem side_mono (hg : Bound g M) {q u v : ℝ}
    (hq : |q| ≤ s) (hu : |u| ≤ s) (hv : |v| ≤ s) (huv : u ≤ v) :
    g u q ≤ g v q :=
  glue_zero (fun x => g x q) hu hv huv fun i a b ha hab hb =>
    (secant hg hq i a b ha hab hb).1

/-- Both secants now use m = (a+b)/2, even if their split points differed. -/
private theorem center_mono (hf : Bound (side f false) M)
    (hr : Bound (side f true) N) {lam : ℝ} (hlam : 0 < lam)
    (hbudget : ∀ i m, 0 ≤ m → m ≤ s → lam * (envelope M i s m + envelope N i s m) ≤ 1)
    {l r u v : ℝ} (hl : |l| ≤ s) (hright : |r| ≤ s)
    (hu : |u| ≤ s) (hv : |v| ≤ s) (huv : u ≤ v) :
    H f lam (l, u, r) ≤ H f lam (l, v, r) := by
  apply glue_zero (fun x => H f lam (l, x, r)) hu hv huv
  intro i a b ha hab hb
  have loss := add_le_add (secant hf hright i a b ha hab hb).2 (secant hr hl i a b ha hab hb).2
  rw [← add_mul] at loss
  have budget := hbudget i ((a+b)/2) (by linarith only [ha, hab]) (by linarith only [hab, hb])
  have h := mul_le_mul_of_nonneg_left loss hlam.le
  rw [← mul_assoc] at h
  have total := h.trans (mul_le_of_le_one_left (sub_nonneg.mpr hab) budget)
  cases i <;> norm_num [sign, side, H] at total ⊢ <;> linarith only [total]

theorem glue {R : ℚ} (hf : Bound (side f false) M) (hr : Bound (side f true) N)
    (hR : ∀ i e, (M i e + N i e) * R ≤ 1) :
    ∀ c : ℝ, 0 < c → c ≤ (R : ℝ) → MonotoneUnderCFL f c := by
  intro c hc le lam hlam
  let s := c / lam
  have hs : 0 < s := div_pos hc hlam
  have endpoint (i e : Bool) : ((M i e : ℝ) + N i e) * (lam * s) ≤ 1 := by
    rw [show lam * s = c from mul_div_cancel₀ c hlam.ne']
    apply (mul_le_mul_of_nonneg_left le (add_nonneg (hf.nonneg i e) (hr.nonneg i e))).trans
    exact_mod_cast hR i e
  have budget (i : Bool) (m : ℝ) (hm : 0 ≤ m) (hms : m ≤ s) :
      lam * (envelope M i s m + envelope N i s m) ≤ 1 := by
    apply le_of_mul_le_mul_right _ hs
    unfold envelope
    linarith only [mul_le_mul_of_nonneg_right (endpoint i false) (sub_nonneg.mpr hms),
      mul_le_mul_of_nonneg_right (endpoint i true) hm]
  rintro ⟨l, u, r⟩ ⟨l', v, r'⟩ hu hv ho
  simp only [inBox, ← le_div_iff₀' hlam, ordered] at hu hv ho
  have left := side_mono hf hu.2.1 hu.1 hv.1 ho.1
  have right := side_mono hr hu.2.1 hu.2.2 hv.2.2 ho.2.2
  calc
    H f lam (l, u, r) ≤ H f lam (l', u, r') := by
      apply sub_le_sub_left
      exact mul_le_mul_of_nonneg_left (sub_le_sub (neg_le_neg_iff.mp right) left) hlam.le
    _ ≤ H f lam (l', v, r') := center_mono hf hr hlam budget hv.1 hv.2.2 hu.2.1 hv.2.1 ho.2.1

#print axioms glue

end NumSpec.Center
