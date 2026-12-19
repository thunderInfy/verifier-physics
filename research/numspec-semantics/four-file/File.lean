/-! Sharp four-observation bounds for files accepted by the Burgers pipeline. -/

namespace NumSpec.Pipeline

open Rigidity
open Text.Optimal
open Text.Values (Allowed)

variable {x y w k c : ℝ}

private theorem rational_of_allowed (h : Allowed x) : ∃ a : ℚ, x = (a : ℝ) := by
  obtain ⟨z, n, hz⟩ := h
  refine ⟨z / (210 : ℚ) ^ n, ?_⟩
  push_cast
  exact (eq_div_iff (pow_ne_zero n (by norm_num : (210 : ℝ) ≠ 0))).mpr hz

-- Recompilation may change the certificate. Transfer only the radius and the flux.
private theorem checked_tree (h : Feasible x y w k) :
    ∃ (t : Text.Tree .expr) (d : Rays.Certificate),
      Discover.burgers t.compile = .accepted d ∧ Center.certify t.compile d = true ∧
      (d.radius : ℝ) = 1 / cost x y w k ∧
      meaning t = Explicit.flux (2*x - 1) (2*y - 1) (-2*w) k := by
  obtain ⟨hx, hy, hw, hk, bounds⟩ := h
  obtain ⟨A, rfl⟩ := rational_of_allowed hx
  obtain ⟨B, rfl⟩ := rational_of_allowed hy
  obtain ⟨C, rfl⟩ := rational_of_allowed hw
  obtain ⟨W, rfl⟩ := rational_of_allowed hk
  have had : Synthesis.Admissible A B C W := by
    have half : ((1/2 : ℚ) : ℝ) = 1/2 := by norm_num
    rw [← half] at bounds
    unfold Synthesis.Admissible
    exact_mod_cast bounds
  obtain ⟨e, he, hs⟩ := Synthesis.synthesize_complete had
  obtain ⟨t, _, ht, d, hd, hr, hc⟩ :=
    (Synthesis.checked_spelling_iff he).mp ⟨hx, hy, hw, hk⟩
  refine ⟨t, d, hd, hc, ?_, ?_⟩
  · rw [hr, hs.radius, Synthesis.cast_optimum]
    simp [cost, Inverse.axis, Inverse.mixed]
  · funext p q
    rw [meaning, ← t.correct p q, ht, hs.agreement]
    simp [Inverse.axis, Inverse.mixed]

/-- A single checked expression and certificate attain the real optimum in both
layouts. Each scale allows a separate competitor matching only at that scale. -/
theorem four_attained (h : Feasible x y w k) :
    ∃ (t : Text.Tree .expr) (d : Rays.Certificate),
      (∀ flag : Bool, ∃ bytes : List ℕ,
        bytes = Decode.layout flag (t.spell.map Char.toNat) ∧
        Decode.decode bytes = some (flag, t) ∧
        run bytes = .certified d (compareProposal flag d)) ∧
      Center.certify t.compile d = true ∧
      (d.radius : ℝ) = 1 / cost x y w k ∧ 0 < (d.radius : ℝ) ∧
      (∃ b : Bool, compareProposal true d = some b ∧ (b = true ↔ cost x y w k ≤ 2)) ∧
      Consistent (meaning t) ∧ UnderCFL (meaning t) d.radius ∧
      ∀ s : ℝ, 0 < s → Observes (meaning t) s x y w k ∧
        IsGreatest {r : ℝ | ∃ F, Consistent F ∧ UnderCFL F r ∧ Observes F s x y w k}
          (d.radius : ℝ) := by
  obtain ⟨t, d, hd, hc, hr, ht⟩ := checked_tree h
  obtain ⟨_, _, _, _, hx, hy, hw, hk⟩ := h
  have ha : 0 ≤ 2*x - 1 := by linarith only [hx]
  have hb : 0 ≤ 2*y - 1 := by linarith only [hy]
  have hz : 0 ≤ -2*w := by linarith only [hw]
  have hl : Four.L (2*x - 1) (2*y - 1) ≤ k := Text.Optimal.lower.trans_le hk
  have hp : 0 < 1 / cost x y w k := Four.radius_pos ha
  refine ⟨t, d, ?_, hc, hr, by rw [hr]; exact hp, ?_, ?_⟩
  · intro flag
    have he := Decode.decode_spell flag t
    exact ⟨_, rfl, he, certified_iff.mpr ⟨flag, t, he, hd, rfl⟩⟩
  · refine ⟨decide ((1/2 : ℚ) ≤ d.radius), rfl, ?_⟩
    have cast : ((1/2 : ℚ) : ℝ) = 1/2 := by norm_num
    rw [decide_eq_true_eq, ← Rat.cast_le (K := ℝ), cast, hr]
    rw [div_le_div_iff₀ (by norm_num) (one_div_pos.mp hp), one_mul, one_mul]
  · rw [ht, hr]
    obtain ⟨hf, hm, hv⟩ := Explicit.flux_spec ha hb hz hl
    refine ⟨hf, hm, fun s hs => ⟨observes_iff.mpr (hv s hs), ?_⟩⟩
    simp only [observes_iff]
    exact Four.radius_isGreatest hs ha hb hz hl

/-- Exact positive CFL thresholds at the file boundary, for either fixed layout.
The comparison with a proposal need not be favorable. -/
theorem four_iff (flag : Bool) (hc : 0 < c) :
    (∃ (bytes : List ℕ) (t : Text.Tree .expr) (d : Rays.Certificate),
      Decode.decode bytes = some (flag, t) ∧
      run bytes = .certified d (compareProposal flag d) ∧
      Observes (meaning t) 1 x y w k ∧ c ≤ (d.radius : ℝ)) ↔
    Feasible x y w k ∧ cost x y w k ≤ 1 / c := by
  constructor
  · rintro ⟨bytes, t, d, he, hr, hv, hle⟩
    obtain ⟨flag', t', he', hd, _⟩ := certified_iff.mp hr
    -- The tree recovered from the run is the one carrying the observations.
    cases Option.some.inj (he'.symm.trans he)
    have hs := (Discover.burgers_spec hd).2.2
    have hm := (underCFL_eval_iff _ _).mpr ((hs.sharp.1 c hc.le).mpr hle)
    have hf := (Discover.accepted_iff.mp hd).2
    apply (Text.Optimal.exists_iff hc).mp
    refine ⟨t, ?_, ?_, hv⟩
    · exact fun u => (t.correct u u).symm.trans (hf u)
    · have eq : meaning t = fun p q => eval p q t.compile :=
        funext fun p => funext fun q => (t.correct p q).symm
      rwa [eq]
  · rintro ⟨h, hcost⟩
    obtain ⟨t, d, files, _, hr, hp, _, _, _, hv⟩ := four_attained h
    obtain ⟨bytes, _, he, hrun⟩ := files flag
    refine ⟨bytes, t, d, he, hrun, (hv 1 zero_lt_one).1, ?_⟩
    rw [hr] at hp ⊢
    exact (le_div_iff₀' (one_div_pos.mp hp)).mpr ((le_div_iff₀ hc).mp hcost)

/-- The proposed half fails even though the file certifies a positive radius. -/
theorem four_false_proposal :
    ∃ (bytes : List ℕ) (t : Text.Tree .expr) (d : Rays.Certificate),
      Decode.decode bytes = some (true, t) ∧ run bytes = .certified d (some false) ∧
      Center.certify t.compile d = true ∧ (d.radius : ℝ) = 2/5 ∧ 0 < (d.radius : ℝ) ∧
      Observes (meaning t) 1 (3/4) (3/4) (-1/2) 2 := by
  have hx : Allowed (3/4) := ⟨33075, 2, by norm_num⟩
  have h : Feasible (3/4) (3/4) (-1/2) 2 :=
    ⟨hx, hx, ⟨-105, 1, by norm_num⟩, ⟨2, 0, by norm_num⟩,
      by norm_num, by norm_num, by norm_num, by norm_num⟩
  have he : cost (3/4) (3/4) (-1/2) 2 = 5/2 := by
    norm_num [cost, Four.M, Four.D, Four.m, max_def]
  obtain ⟨t, d, files, hc, hr, hp, ⟨b, hb, hv⟩, _, _, hs⟩ := four_attained h
  obtain ⟨bytes, _, hd, hrun⟩ := files true
  have hfalse : b = false := by
    rw [he] at hv
    cases b
    · rfl
    · norm_num at hv
  rw [hb, hfalse] at hrun
  exact ⟨bytes, t, d, hd, hrun, hc, by rw [hr, he]; norm_num, hp, (hs 1 zero_lt_one).1⟩

end NumSpec.Pipeline
