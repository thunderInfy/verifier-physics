/-! Infinite prefix and suffix bounds for the flux decoded from file bytes. -/

namespace NumSpec.Primitive.Invariant

open Cumulative

noncomputable section

/-- The input in site coordinates, with amplitude R. -/
def fourSite (R : ℝ) (j : ℤ) : ℝ :=
  if j = -1 ∨ j = 0 then -R else if j = 1 ∨ j = 2 then R else 0

/-- One step gains a prefix lower bound and the opposite suffix upper bound. -/
structure Gains (F : ℝ → ℝ → ℝ) (c lam : ℝ) (u : ℤ → ℝ) (B : ℝ) : Prop where
  summable : Summable u
  box : ∀ j, lam * |u j| ≤ c
  mass : (∑' j, u j) = 0
  newPrefix : ∀ j, B ≤ P (S F lam u) j
  oldPrefix : ¬ (∀ j, B ≤ P u j)
  newSuffix : ∀ j, Q (S F lam u) j ≤ -B
  oldSuffix : ¬ (∀ j, Q u j ≤ -B)

/-- All conclusions hold at the same CFL bound and step ratio. -/
structure Guarantees (F : ℝ → ℝ → ℝ) (c lam z : ℝ) (b : Bool) : Prop where
  invariant : b = true ↔ Prefix.Invariant F c lam
  step : b = true ↔ ∀ u : ℤ → ℝ, Summable u → (∀ j, lam * |u j| ≤ c) → ∀ r : ℝ,
    (∀ j, r ≤ P (S F lam u) j) ↔ ∀ j, r ≤ P u j
  evolution : ∀ u : ℤ → ℝ, Summable u → (∀ j, lam * |u j| ≤ c) → ∀ n : ℕ,
    Prefix.Evolution F c lam u n
  persists : ∀ u : ℤ → ℝ, Summable u → (∀ j, lam * |u j| ≤ c) → ∀ r : ℝ,
    (∀ j, r ≤ P u j) → ∀ (n : ℕ) (j : ℤ), r ≤ P ((S F lam)^[n] u) j
  failure : b = false →
    let R := c / lam
    Gains F c lam (fourSite R) (min (-(lam * (R ^ 2 * z))) (R / 2) - 2 * R)

theorem fourSite_gain {F : ℝ → ℝ → ℝ} {c lam z : ℝ}
    (mono : Rigidity.UnderCFL F c) (hc : 0 < c) (hl : 0 < lam)
    (hf : Rigidity.Consistent F) (hne : F (-(c / lam)) (c / lam) ≠ 0)
    (scaled : F (-(c / lam)) (c / lam) = (c / lam) ^ 2 * z) :
    let R := c / lam
    Gains F c lam (fourSite R) (min (-(lam * (R ^ 2 * z))) (R / 2) - 2 * R) := by
  have row : fourSite (c / lam) = D (Converse.valley (lam / c)) := by
    funext j
    simp [fourSite, Converse.D_valley, one_div]
  obtain ⟨hu, hb, pre, oldPre, suf, oldSuf⟩ := Prefix.valley_witness mono hc hl hf hne
  obtain ⟨_, mass, _⟩ := Prefix.valley_data c lam
  dsimp only
  rw [row, ← scaled]
  exact ⟨hu, hb, mass, pre, oldPre, suf, oldSuf⟩

/-- A successful decision specifies the decoded flux and decides both infinite bound sets. -/
theorem sound {bytes : List ℕ} {radius z : ℚ} {b : Bool}
    (h : Decision.run bytes = some (radius, z, b)) :
    ∃ d v flag t, Pipeline.run bytes = .certified d v ∧ Pipeline.Spec bytes d v flag t ∧
      0 < d.radius ∧ d.radius = radius ∧ t.meaning (-1) 1 = (z : ℝ) ∧
      ∀ c lam : ℝ, 0 < c → c ≤ (radius : ℝ) → 0 < lam →
        Guarantees (fun p q => t.meaning p q) c lam z b := by
  obtain ⟨d, v, flag, t, hp, hs, pos, hr, hz, bit⟩ := Decision.success_iff.mp h
  let F := fun p q => t.meaning p q
  have value : F (-1) 1 = (z : ℝ) := by
    rw [← hz]
    simpa only [Rat.cast_neg, Rat.cast_one, Text.Tree.correct] using
      eval_cast (-1) 1 t.compile
  refine ⟨d, v, flag, t, hp, hs, pos, hr, value, ?_⟩
  intro c lam hc bound hl
  rw [← hr] at bound
  have mono : Rigidity.UnderCFL F c :=
    fun l hpos => (hs.sharp c l hc.le hpos).mpr bound
  have scale : Corner.TwoHomogeneous F := by
    intro s p q hpos
    exact (t.correct _ _).symm.trans ((QueryLower.homogeneous hs.resolved hpos.le p q).trans
      (congrArg (s ^ 2 * ·) (t.correct p q)))
  have test : b = true ↔ F (-(c / lam)) (c / lam) = 0 := by
    rw [← Corner.unit_iff_corner scale (div_pos hc hl), value, Rat.cast_eq_zero,
      ← bit, decide_eq_true_eq]
  refine ⟨test.trans (Prefix.corner_iff_invariant mono hc hl hs.consistent),
    test.trans (Prefix.corner_iff_prefix mono hc hl hs.consistent),
    fun _ => Prefix.iterate mono hc hl hs.consistent,
    fun _ hu hb _ => Prefix.lower_persists mono hc hl hs.consistent hu hb, ?_⟩
  intro no
  have scaled := scale (c / lam) (-1) 1 (div_pos hc hl)
  rw [mul_neg_one, mul_one, value] at scaled
  exact fourSite_gain mono hc hl hs.consistent
    (fun eq => Bool.false_ne_true (no.symm.trans (test.mpr eq))) scaled

/-- The local Rusanov file at its certified radius, with step ratio one. -/
theorem rusanov :
    ∃ d v flag t, Pipeline.run Decision.localBytes = .certified d v ∧
      Pipeline.Spec Decision.localBytes d v flag t ∧ d.radius = 1/3 ∧
      let F := fun p q => t.meaning p q
      ¬ Prefix.Invariant F (1/3) 1 ∧ Gains F (1/3) 1 (fourSite (1/3)) (-11/18) := by
  obtain ⟨d, v, flag, t, hp, hs, _, hr, _, all⟩ := sound Decision.rusanov
  have g := all (1/3) 1 (by norm_num) (by norm_num) (by norm_num)
  refine ⟨d, v, flag, t, hp, hs, hr, fun h => Bool.false_ne_true (g.invariant.mpr h), ?_⟩
  have gain := g.failure rfl
  norm_num [min_def] at gain ⊢
  exact gain

/-- Endpoint preserves both bound sets throughout the certified interval. -/
theorem endpoint :
    ∃ d v flag t, Pipeline.run Decision.endpointBytes = .certified d v ∧
      Pipeline.Spec Decision.endpointBytes d v flag t ∧ d.radius = 1/2 ∧
      ∀ c lam : ℝ, 0 < c → c ≤ 1/2 → 0 < lam →
        Prefix.Invariant (fun p q => t.meaning p q) c lam := by
  obtain ⟨d, v, flag, t, hp, hs, _, hr, _, all⟩ := sound Decision.endpoint
  refine ⟨d, v, flag, t, hp, hs, hr, ?_⟩
  intro c lam hc bound hl
  exact (all c lam hc (by simpa using bound) hl).invariant.mp rfl

end

end NumSpec.Primitive.Invariant
