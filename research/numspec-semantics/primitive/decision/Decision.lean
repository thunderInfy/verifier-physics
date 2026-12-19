/-! Primitive lower bounds for the flux decoded from a certified file. -/

namespace NumSpec.Primitive.Decision

open Text (Tree)
open Corner (AdmissibleAt)
open Converse (Preserves valley)

/-- A decision reports the certified radius, exact unit corner and preservation bit. -/
def run (bytes : List ℕ) : Option (ℚ × ℚ × Bool) :=
  match Pipeline.run bytes with
  | .certified d _ =>
    if 0 < d.radius then
      (Decode.decode bytes).map fun p =>
        let z := eval (-1 : ℚ) 1 p.2.compile
        (d.radius, z, decide (z = 0))
    else none
  | _ => none

variable {bytes : List ℕ} {d : Rays.Certificate} {v : Option Bool}
    {flag b : Bool} {t : Tree .expr} {radius z : ℚ}

theorem certified (h : Pipeline.run bytes = .certified d v)
    (hd : Decode.decode bytes = some (flag, t)) :
    run bytes = if 0 < d.radius then
      let q := eval (-1 : ℚ) 1 t.compile
      some (d.radius, q, decide (q = 0))
    else none := by
  simp [run, h, hd]

theorem success_iff :
    run bytes = some (radius, z, b) ↔
      ∃ d v flag t, Pipeline.run bytes = .certified d v ∧ Pipeline.Spec bytes d v flag t ∧
        0 < d.radius ∧ d.radius = radius ∧ eval (-1 : ℚ) 1 t.compile = z ∧ decide (z = 0) = b := by
  constructor
  · intro h
    cases hp : Pipeline.run bytes with
    | malformed | unsupported | inconsistent => simp [run, hp] at h
    | certified d v =>
      obtain ⟨flag, t, hs⟩ := Pipeline.sound hp
      rw [certified hp hs.decoded] at h
      split at h
      · cases h
        exact ⟨d, v, flag, t, rfl, hs, by assumption, rfl, rfl, rfl⟩
      · contradiction
  · rintro ⟨d, v, flag, t, hp, hs, pos, rfl, rfl, rfl⟩
    rw [certified hp hs.decoded, if_pos pos]

theorem none_iff :
    run bytes = none ↔ ¬ ∃ d v, Pipeline.run bytes = .certified d v ∧ 0 < d.radius := by
  constructor
  · rintro hn ⟨d, v, hp, pos⟩
    obtain ⟨flag, t, hs⟩ := Pipeline.sound hp
    rw [certified hp hs.decoded, if_pos pos] at hn
    contradiction
  · intro hn
    cases h : run bytes with
    | none => rfl
    | some a =>
      obtain ⟨r, q, bit⟩ := a
      obtain ⟨d, v, _, _, hp, _, pos, _⟩ := success_iff.mp h
      exact (hn ⟨d, v, hp, pos⟩).elim

/-- Removing a submitted half-proposal changes neither the test nor abstention. -/
theorem delete (h : Pipeline.run bytes = .certified d (some b)) :
    run (Decode.deleteProposal bytes) = run bytes := by
  obtain ⟨flag, t, hd, _, hv⟩ := Pipeline.certified_iff.mp h
  cases flag
  · contradiction
  · rw [certified h hd, certified (Pipeline.delete h) (Decode.decode_delete hd)]

/-- All three conclusions apply at the same CFL bound and step ratio. -/
structure Guarantees (F : ℝ → ℝ → ℝ) (c lam : ℝ) (b : Bool) : Prop where
  step : b = true ↔ ∀ P, AdmissibleAt c lam P → Preserves F lam P
  iterates : b = true ↔ ∀ P, AdmissibleAt c lam P → ∀ (n : ℕ) (r : ℝ),
    (∀ j, r ≤ (T F lam)^[n] P j) ↔ ∀ j, r ≤ P j
  failure : b = false →
    let V := valley (lam / c)
    let r := min (-(lam * F (-(c / lam)) (c / lam))) (c / lam / 2)
    AdmissibleAt c lam V ∧ (Function.support (D V)).Finite ∧
      0 < r ∧ (∀ j, r ≤ T F lam V j) ∧ ¬ (∀ j, r ≤ V j)

theorem sound (h : run bytes = some (radius, z, b)) :
    ∃ d v flag t, Pipeline.run bytes = .certified d v ∧ Pipeline.Spec bytes d v flag t ∧
      0 < d.radius ∧ d.radius = radius ∧ t.meaning (-1) 1 = (z : ℝ) ∧
      ∀ c lam : ℝ, 0 < c → c ≤ (d.radius : ℝ) → 0 < lam →
        Guarantees (fun p q => t.meaning p q) c lam b := by
  obtain ⟨d, v, flag, t, hp, hs, pos, hr, rfl, rfl⟩ := success_iff.mp h
  let F := fun p q => t.meaning p q
  have value : F (-1) 1 = ((eval (-1) 1 t.compile : ℚ) : ℝ) := by
    simpa only [Rat.cast_neg, Rat.cast_one, Text.Tree.correct] using
      eval_cast (-1) 1 t.compile
  refine ⟨d, v, flag, t, hp, hs, pos, hr, value, ?_⟩
  intro c lam hc bound hl
  have mono : Rigidity.UnderCFL F c :=
    fun l hpos => (hs.sharp c l hc.le hpos).mpr bound
  have scale : Corner.TwoHomogeneous F := by
    intro s p q hpos
    exact (t.correct _ _).symm.trans ((QueryLower.homogeneous hs.resolved hpos.le p q).trans
      (congrArg (s ^ 2 * ·) (t.correct p q)))
  have test : decide (eval (-1 : ℚ) 1 t.compile = 0) = true ↔ F (-(c / lam)) (c / lam) = 0 := by
    rw [← Corner.unit_iff_corner scale (div_pos hc hl), value, Rat.cast_eq_zero, decide_eq_true_eq]
  refine ⟨test.trans (Corner.corner_iff_preserves mono hc hl hs.consistent),
    test.trans (Corner.corner_iff_iterates mono hc hl hs.consistent), ?_⟩
  intro no
  exact Corner.valley_witness mono hc hl hs.consistent
    (fun eq => Bool.false_ne_true (no.symm.trans (test.mpr eq)))

end NumSpec.Primitive.Decision
