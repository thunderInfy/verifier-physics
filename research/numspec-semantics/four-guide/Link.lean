/-! Exact digit-tree meanings for the flux returned by rational synthesis. -/

namespace NumSpec.Rigidity.Synthesis

open Text (Tree)
open Text.Values (Allowed)
open Inverse (axis mixed)

/-- One tree must agree with the returned expression on the entire real plane. -/
theorem tree_iff {A B C W : ℚ} {f : Flux} {d : Rays.Certificate}
    (he : synthesize A B C W = some (f, d)) :
    (∃ t : Tree .expr, ∀ p q : ℝ, Tree.meaning p q t = eval p q f) ↔
      Allowed A ∧ Allowed B ∧ Allowed C ∧ Allowed W := by
  have hs := synthesize_sound he
  constructor
  · rintro ⟨t, ht⟩
    obtain ⟨⟨ha, hb, hc⟩, hw⟩ := observe_iff.mp hs.observations
    apply (Text.Values.four_iff _ _ _ _).mp
    exact ⟨t, fun u => (ht u u).trans (hs.consistent u), (ht 1 0).trans ha,
      (ht 0 (-1)).trans hb, (ht (-1) 1).trans hc, (ht 1 (-1)).trans hw⟩
  · rintro ⟨ha, hb, hc, hw⟩
    have normalize (x : ℚ) (hx : Allowed x) : Allowed (axis x) := by
      simpa [axis] using (Text.Optimal.two.mul hx).sub Text.Optimal.one
    have hz : Allowed (mixed C) := by
      simpa [mixed] using Text.Optimal.two.neg.mul hc
    obtain ⟨t, ht⟩ := Text.Optimal.flux_representable (normalize A ha) (normalize B hb) hz hw
    refine ⟨t, fun p q => ?_⟩
    rw [hs.agreement, ← ht]
    rfl

/-- The checked flux reaches a fourth value excluded even for raw translations. -/
theorem certified_without_tree :
    ∃ f d, synthesize (3/4) (3/4) (-1/2) (17/11) = some (f, d) ∧
      d.radius = 22/45 ∧ Center.certify f d = true ∧ eval (1 : ℝ) (-1) f = 17/11 ∧
      (¬ ∃ t : Tree .expr, ∀ p q : ℝ, Tree.meaning p q t = eval p q f) ∧
      ∀ raw g, Text.translate raw = some g → eval (1 : ℝ) (-1) g ≠ eval (1 : ℝ) (-1) f := by
  obtain ⟨d, he, hs⟩ := synthesize_complete
    (show Admissible (3/4) (3/4) (-1/2) (17/11) by decide +kernel)
  have hw := (observe_iff.mp hs.observations).2
  push_cast at hw
  refine ⟨_, d, he, hs.radius.trans (by decide +kernel), hs.certified, hw, ?_, ?_⟩
  · intro ht
    apply Text.Values.not_allowed_seventeen_elevenths
    simpa using ((tree_iff he).mp ht).2.2.2
  · intro raw g hg
    rw [hw]
    exact Text.Values.translated_fourth_ne hg

private theorem excluded_radius : ¬ Allowed (8/11) := by
  rintro ⟨z, n, hz⟩
  have he : (8 : ℝ) * 210 ^ n = 11 * z := by
    rw [← hz]
    ring
  have hi : (8 : ℤ) * 210 ^ n = 11 * z := by exact_mod_cast he
  have hm := ((show (210 : ℤ) ≡ 1 [ZMOD 11] by decide).pow n).mul_left 8
  rw [hi, one_pow, mul_one] at hm
  have h0 := (show (11 : ℤ) ≡ 0 [ZMOD 11] by decide).mul_right z
  rw [zero_mul] at h0
  exact (by decide : ¬ (0 : ℤ) ≡ 8 [ZMOD 11]) (h0.symm.trans hm)

/-- The arithmetic condition applies to the observations independently of the radius. -/
theorem tree_with_excluded_radius :
    ∃ f d, synthesize (1/2) (1/2) 0 (11/8) = some (f, d) ∧
      d.radius = 8/11 ∧ Center.certify f d = true ∧ ¬ Allowed d.radius ∧
      ∃ t : Tree .expr, ∀ p q : ℝ, Tree.meaning p q t = eval p q f := by
  obtain ⟨d, he, hs⟩ := synthesize_complete
    (show Admissible (1/2) (1/2) 0 (11/8) by decide +kernel)
  have hr : d.radius = 8/11 := hs.radius.trans (by decide +kernel)
  refine ⟨_, d, he, hr, hs.certified, ?_, (tree_iff he).mpr ?_⟩
  · simpa [hr] using excluded_radius
  · have half := Text.Optimal.one.half
    have eleven : Allowed 11 := ⟨11, 0, by norm_num⟩
    have last : Allowed (11/8) := by
      convert eleven.half.half.half using 1
      norm_num
    push_cast
    exact ⟨half, half, ⟨0, 0, by norm_num⟩, last⟩

end NumSpec.Rigidity.Synthesis
