namespace NumSpec.Invisible

theorem sharp_zero {e : ℚ} (he : 0 < (e : ℝ)) (hb : (e : ℝ) ≤ 1/2) :
    Join.Sharp (flux e) 0 := by
  simp only [Join.Sharp, Rat.cast_zero]
  constructor
  · intro c hc
    constructor
    · intro mono
      apply le_of_not_gt
      intro pos
      obtain ⟨ho, hu, hv, hd⟩ := drop he hb pos zero_lt_one
      exact (mono 1 zero_lt_one _ _ hu hv ho).not_gt hd
    · intro le
      rw [le_antisymm le hc]
      exact Sectors.monotone_zero _
  · intro c hc lam hl
    exact ⟨_, _, drop he hb hc hl⟩

/-- A positive rational cut below all sampled positive slopes in the first quadrant. -/
theorem small_cut (S : List (ℝ × ℝ)) :
    ∃ e : ℚ, 0 < (e : ℝ) ∧ (e : ℝ) ≤ 1/2 ∧
      ∀ z ∈ S, 0 < z.1 → 0 < z.2 → e*z.1 ≤ z.2 := by
  induction S with
  | nil => exact ⟨1/2, by norm_num, by norm_num, by simp⟩
  | cons z S ih =>
    obtain ⟨e, he, hb, tail⟩ := ih
    obtain ⟨r, hr, head⟩ : ∃ r : ℚ, 0 < (r : ℝ) ∧
        (0 < z.1 → 0 < z.2 → r*z.1 ≤ z.2) := by
      by_cases h : 0 < z.1 ∧ 0 < z.2
      · obtain ⟨r, hr, lt⟩ := exists_rat_btwn (div_pos h.2 h.1)
        exact ⟨r, hr, fun _ _ => ((lt_div_iff₀ h.1).mp lt).le⟩
      · exact ⟨e, he, fun hp hq => (h ⟨hp, hq⟩).elim⟩
    refine ⟨min e r, ?_⟩
    rw [Rat.cast_min]
    refine ⟨lt_min he hr, (min_le_left _ _).trans hb, ?_⟩
    intro w hw hp hq
    rcases List.mem_cons.mp hw with rfl | hw
    · exact (mul_le_mul_of_nonneg_right (min_le_right _ _) hp.le).trans (head hp hq)
    · exact (mul_le_mul_of_nonneg_right (min_le_left _ _) hp.le).trans (tail w hw hp hq)

/-- Every finite real sample of the local flux also fits a consistent,
    positively homogeneous term of sharp radius zero. -/
theorem finite_sample (S : List (ℝ × ℝ)) :
    Join.Sharp Paper.localFlux (1/3) ∧
    ∃ g : Flux, (∀ z ∈ S, eval z.1 z.2 g = eval z.1 z.2 Paper.localFlux) ∧
      (∀ x : ℝ, eval x x g = x^2/2) ∧
      (∀ t p q : ℝ, 0 ≤ t → eval (t*p) (t*q) g = t^2 * eval p q g) ∧
      Join.Sharp g 0 := by
  obtain ⟨e, he, hb, cut⟩ := small_cut S
  refine ⟨Join.Examples.local_third, flux e, ?_, consistent hb, homogeneous e, sharp_zero he hb⟩
  intro z hz
  apply outside
  rcases le_or_gt z.2 0 with hq | hq
  · exact Or.inl hq
  right
  rcases le_or_gt z.1 0 with hp | hp
  · exact (mul_nonpos_of_nonneg_of_nonpos he.le hp).trans hq.le
  · exact cut z hz hp hq

#print axioms sharp_zero
#print axioms small_cut
#print axioms finite_sample

end NumSpec.Invisible
