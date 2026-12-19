namespace NumSpec.Density

open Adaptive (Admissible CloseOnUnitBox)

variable {f : Flux} {q : ℝ}

/-- An increase along the right state at p = 1 scales to every positive CFL box. -/
theorem drop (hf : Admissible f) (hq : 0 ≤ q) (hb : q ≤ 1)
    (rise : eval (1 : ℝ) 0 f < eval 1 q f) {c lam : ℝ} (hc : 0 < c) (hl : 0 < lam) :
    let p := c/lam
    let u : Triple ℝ := (0, p, 0)
    let v : Triple ℝ := (0, p, p*q)
    ordered u v ∧ inBox lam c u ∧ inBox lam c v ∧ H f lam v < H f lam u := by
  let p := c/lam
  have hp : 0 < p := div_pos hc hl
  have hpq := mul_nonneg hp.le hq
  have hzero : lam * |(0 : ℝ)| ≤ c := by simpa using hc.le
  have hcenter : lam * |p| ≤ c := by
    rw [abs_of_pos hp, mul_div_cancel₀ c hl.ne']
  have hright : lam * |p*q| ≤ c := by
    rw [abs_of_nonneg hpq, ← mul_assoc, mul_div_cancel₀ c hl.ne']
    exact mul_le_of_le_one_right hc.le hb
  refine ⟨⟨le_rfl, le_rfl, hpq⟩, ⟨hzero, hcenter, hzero⟩, ⟨hzero, hcenter, hright⟩, ?_⟩
  have increase : eval p 0 f < eval p (p*q) f := by
    have h := mul_lt_mul_of_pos_left rise (pow_pos hp 2)
    rw [← hf.2 p 1 0 hp.le, ← hf.2 p 1 q hp.le, mul_one, mul_zero] at h
    exact h
  exact sub_lt_sub_left (mul_lt_mul_of_pos_left (sub_lt_sub_right increase _) hl) p

theorem sharp_zero (hf : Admissible f) (hq : 0 ≤ q) (hb : q ≤ 1)
    (rise : eval (1 : ℝ) 0 f < eval 1 q f) : Join.Sharp f 0 := by
  simp only [Join.Sharp, Rat.cast_zero]
  constructor
  · intro c hc
    constructor
    · intro mono
      apply le_of_not_gt
      intro pos
      obtain ⟨ho, hu, hv, hd⟩ := drop hf hq hb rise pos zero_lt_one
      exact (mono 1 zero_lt_one _ _ hu hv ho).not_gt hd
    · intro le
      rw [le_antisymm le hc]
      exact Sectors.monotone_zero _
  · intro c hc lam hl
    exact ⟨_, _, drop hf hq hb rise hc hl⟩

/-- Zero-radius terms are dense even after fixing finitely many exact values. -/
theorem close_sample (hf : Admissible f) (S : List (ℝ × ℝ)) {ε : ℝ} (hε : 0 < ε) :
    ∃ g : Flux, Admissible g ∧ Join.Sharp g 0 ∧ CloseOnUnitBox g f ε ∧
      ∀ z ∈ S, eval z.1 z.2 g = eval z.1 z.2 f := by
  obtain ⟨t, ht, htε⟩ := exists_rat_btwn hε
  obtain ⟨δ, hδ, near⟩ := Metric.continuousAt_iff.mp
    ((continuous_right f 1).continuousAt (x := 0)) (t : ℝ) ht
  obtain ⟨e, he, hb, cut⟩ := Invisible.small_cut ((1, δ) :: S)
  have small : (e : ℝ) ≤ δ := by
    simpa only [mul_one] using cut (1, δ) List.mem_cons_self zero_lt_one hδ
  have hg := admissible hf t hb
  refine ⟨perturb f t e, hg, ?_, ?_, ?_⟩
  · have hp := half_pos he
    have dist_lt : dist ((e : ℝ)/2) 0 < δ := by
      rw [Real.dist_eq, sub_zero, abs_of_pos hp]
      exact (half_lt_self he).trans_le small
    have change : |eval (1 : ℝ) (e/2) f - eval 1 0 f| < (t : ℝ) := by
      simpa only [Real.dist_eq] using near dist_lt
    apply sharp_zero hg hp.le (by linarith only [hb])
    rw [outside f t (Or.inl le_rfl), peak f t he]
    linarith only [(abs_lt.mp change).1]
  · intro p q hp _
    exact (strip_bound f ht he hp q).trans_lt htε
  · intro z hz
    apply outside
    rcases le_or_gt z.2 0 with hq | hq
    · exact Or.inl hq
    right
    rcases le_or_gt z.1 0 with hp | hp
    · exact (mul_nonpos_of_nonneg_of_nonpos he.le hp).trans hq.le
    · exact cut z (List.mem_cons_of_mem _ hz) hp hq

#print axioms drop
#print axioms sharp_zero
#print axioms close_sample

end NumSpec.Density
