namespace NumSpec.Pipeline

open Text (Tree)
open Rays (Certificate)

inductive Result where
  | malformed
  | unsupported
  | inconsistent
  | certified (d : Certificate) (verdict : Option Bool)

/-- Only a completed certificate is compared with the fixed proposal. -/
def compareProposal (present : Bool) (d : Certificate) : Option Bool :=
  if present then some (decide ((1/2 : ℚ) ≤ d.radius)) else none

def run (bytes : List ℕ) : Result :=
  match Decode.decode bytes with
  | none => .malformed
  | some (flag, t) =>
    match Discover.burgers t.compile with
    | .unsupported => .unsupported
    | .invalid => .inconsistent
    | .accepted d => .certified d (compareProposal flag d)

variable {bytes : List ℕ} {d : Certificate} {v : Option Bool}

theorem certified_iff :
    run bytes = .certified d v ↔
      ∃ flag t, Decode.decode bytes = some (flag, t) ∧
        Discover.burgers t.compile = .accepted d ∧ v = compareProposal flag d := by
  unfold run
  cases Decode.decode bytes with
  | none => simp
  | some p =>
    obtain ⟨flag, t⟩ := p
    simp only [Option.some.injEq, Prod.mk.injEq, and_assoc]
    cases hb : Discover.burgers t.compile with
    | unsupported | invalid => simp [hb]
    | accepted a =>
      by_cases h : a = d
      · subst a
        simp [hb, eq_comm]
      · simp [hb, h]

theorem success_iff :
    (∃ d v, run bytes = .certified d v) ↔
      ∃ flag t, Decode.decode bytes = some (flag, t) ∧ Classify.Resolved t.compile ∧
        ∀ x : ℝ, t.meaning x x = x ^ 2 / 2 := by
  constructor
  · rintro ⟨d, v, h⟩
    obtain ⟨flag, t, he, ha, _⟩ := certified_iff.mp h
    obtain ⟨hr, hc⟩ := Discover.accepts_iff.mp ⟨d, ha⟩
    exact ⟨flag, t, he, hr, fun x => (t.correct x x).symm.trans (hc x)⟩
  · rintro ⟨flag, t, he, hr, hc⟩
    obtain ⟨d, ha⟩ := Discover.accepts_iff.mpr
      ⟨hr, fun x => (t.correct x x).trans (hc x)⟩
    exact ⟨d, _, certified_iff.mpr ⟨flag, t, he, ha, rfl⟩⟩

theorem malformed_iff : run bytes = .malformed ↔ Decode.decode bytes = none := by
  unfold run
  split
  · simp_all
  · split <;> simp_all

theorem unsupported_iff :
    run bytes = .unsupported ↔
      ∃ flag t, Decode.decode bytes = some (flag, t) ∧ ¬ Classify.Resolved t.compile := by
  unfold run
  cases Decode.decode bytes with
  | none => simp
  | some p =>
    obtain ⟨flag, t⟩ := p
    simp only [← Discover.burgers_unsupported_iff, Option.some.injEq, Prod.mk.injEq,
      and_assoc]
    cases hb : Discover.burgers t.compile <;> simp [hb]

theorem inconsistent_iff :
    run bytes = .inconsistent ↔
      ∃ flag t, Decode.decode bytes = some (flag, t) ∧ Classify.Resolved t.compile ∧
        ¬ ∀ x : ℝ, t.meaning x x = x ^ 2 / 2 := by
  unfold run
  cases Decode.decode bytes with
  | none => simp
  | some p =>
    obtain ⟨flag, t⟩ := p
    simp only [Option.some.injEq, Prod.mk.injEq, and_assoc,
      ← Text.Tree.correct, ← Discover.burgers_invalid_iff]
    cases hb : Discover.burgers t.compile <;> simp [hb]

structure Spec (bytes : List ℕ) (d : Certificate) (v : Option Bool)
    (flag : Bool) (t : Tree .expr) : Prop where
  decoded : Decode.decode bytes = some (flag, t)
  layout : bytes = Decode.layout flag (t.spell.map Char.toNat)
  safe : (t.spell.map Char.toNat).all File.safe = true
  parsed : Text.parse t.spell = some t
  resolved : Classify.Resolved t.compile
  consistent : ∀ x : ℝ, t.meaning x x = x ^ 2 / 2
  solved : Discover.solve t.compile = .finite d
  bounds : 0 ≤ d.radius ∧ d.radius ≤ 1
  ternary : Join.TernaryCert d
  certified : Center.certify t.compile d = true
  sharp : ∀ c lam : ℝ, 0 ≤ c → 0 < lam → (File.step t c lam ↔ c ≤ (d.radius : ℝ))
  counterexample : ∀ c : ℝ, (d.radius : ℝ) < c → ∀ lam : ℝ, 0 < lam →
    ∃ u w : Triple ℝ, ordered u w ∧ inBox lam c u ∧ inBox lam c w ∧
      File.update t lam w < File.update t lam u
  verdict : if flag then ∃ b, v = some b ∧ (b = true ↔ File.proposed t) else v = none

theorem sound (h : run bytes = .certified d v) : ∃ flag t, Spec bytes d v flag t := by
  obtain ⟨flag, t, he, ha, rfl⟩ := certified_iff.mp h
  obtain ⟨hf, hs, hp⟩ := Decode.decode_iff.mp he
  obtain ⟨hr, hc⟩ := Discover.accepts_iff.mp ⟨d, ha⟩
  obtain ⟨hd, le, facts⟩ := Discover.burgers_spec ha
  have sharp (c lam : ℝ) (hn : 0 ≤ c) (hl : 0 < lam) :
      File.step t c lam ↔ c ≤ (d.radius : ℝ) := by
    simp only [File.step, File.update_eq]
    exact Discover.step_iff hd hn hl
  refine ⟨flag, t, he, hf, hs, hp, hr, fun x => (t.correct x x).symm.trans (hc x),
    hd, ⟨facts.nonneg, le⟩, facts.ternary, facts.certified, sharp, ?_, ?_⟩
  · intro c hlt lam hl
    simp only [File.update_eq]
    exact Discover.counterexample hd c hlt lam hl
  · cases flag
    · exact rfl
    · refine ⟨_, rfl, ?_⟩
      rw [decide_eq_true_eq]
      have half := sharp (1/2) 1 (by norm_num) zero_lt_one
      have cast : (1/2 : ℚ) ≤ d.radius ↔ (1/2 : ℝ) ≤ d.radius := by
        have eq : ((1/2 : ℚ) : ℝ) = 1/2 := by norm_num
        rw [← eq, Rat.cast_le]
      exact cast.trans ⟨fun le lam hl => (sharp _ _ (by norm_num) hl).mpr le,
        fun hm => half.mp (hm 1 zero_lt_one)⟩

/-- A present verdict identifies the submitted layout, even if the verdict is false. -/
theorem delete {b : Bool} (h : run bytes = .certified d (some b)) :
    run (Decode.deleteProposal bytes) = .certified d none := by
  obtain ⟨flag, t, he, ha, hv⟩ := certified_iff.mp h
  cases flag
  · contradiction
  · exact certified_iff.mpr ⟨false, t, Decode.decode_delete he, ha, rfl⟩

theorem delete_layout {word : List ℕ} (hf : bytes = File.layout word)
    (h : run bytes = .certified d v) :
    run (Decode.deleteProposal bytes) = .certified d none := by
  obtain ⟨flag, t, he, ha, _⟩ := certified_iff.mp h
  cases flag
  · exact (Decode.disjoint word _ (hf.symm.trans (Decode.decode_iff.mp he).1)).elim
  · exact certified_iff.mpr ⟨false, t, Decode.decode_delete he, ha, rfl⟩

#print axioms certified_iff
#print axioms success_iff
#print axioms malformed_iff
#print axioms unsupported_iff
#print axioms inconsistent_iff
#print axioms sound
#print axioms delete
#print axioms delete_layout

end NumSpec.Pipeline
