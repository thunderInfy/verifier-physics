namespace NumSpec.Classify

open Sectors (coefficients)
open Pick (Good select)

inductive Result where
  | unsupported
  | negative (rev i j first diag : Bool)
  | positive
  | unlimited
  deriving Repr, DecidableEq

def Resolved (f : Flux) : Prop :=
  ∀ rev i j first : Bool, ∃ u v : ℚ, coefficients f rev i j first = some (u, v)

def NegativeAt (f : Flux) (rev i j first diag : Bool) : Prop :=
  ∃ u v : ℚ, coefficients f rev i j first = some (u, v) ∧ (if diag then v else u) < 0

private def resolved (f : Flux) : Bool :=
  decide (∀ rev i j first : Bool, (coefficients f rev i j first).isSome = true)

private abbrev Index := Bool × Bool × Bool × Bool × Bool

private def indices : List Index :=
  let bits := [false, true]
  bits.product (bits.product (bits.product (bits.product bits)))

private def test (f : Flux) : Index → Bool
  | (rev, i, j, first, diag) =>
    match coefficients f rev i j first with
    | none => false
    | some (u, v) => decide ((if diag then v else u) < 0)

/-- Reject incomplete tables before looking for a zero-radius witness. -/
def classify (f : Flux) : Result :=
  if resolved f then
    match indices.find? (test f) with
    | some (rev, i, j, first, diag) => .negative rev i j first diag
    | none => if 0 < (select f).M then .positive else .unlimited
  else .unsupported

variable {f : Flux}

private theorem resolved_iff : resolved f = true ↔ Resolved f := by
  simp only [resolved, decide_eq_true_eq, Option.isSome_iff_exists, Resolved, Prod.exists]

private theorem mem_indices : ∀ rev i j first diag : Bool,
    (rev, i, j, first, diag) ∈ indices := by decide +kernel

private theorem test_iff {rev i j first diag : Bool} :
    test f (rev, i, j, first, diag) = true ↔ NegativeAt f rev i j first diag := by
  cases hc : coefficients f rev i j first with
  | none => simp [test, NegativeAt, hc]
  | some l =>
    obtain ⟨u, v⟩ := l
    simp [test, NegativeAt, hc]

private theorem good_of_none (hr : Resolved f) (hn : indices.find? (test f) = none) :
    Good f := by
  intro rev i j first
  obtain ⟨u, v, hc⟩ := hr rev i j first
  have h (diag : Bool) : ¬ NegativeAt f rev i j first diag :=
    fun neg => List.find?_eq_none.mp hn _ (mem_indices rev i j first diag) (test_iff.mpr neg)
  exact ⟨u, v, hc, le_of_not_gt fun lt => h false ⟨u, v, hc, lt⟩,
    le_of_not_gt fun lt => h true ⟨u, v, hc, lt⟩⟩

theorem lower_of_nonpos (h : Good f) (hm : (select f).M ≤ 0) {R : ℚ} (hr : 0 < R) :
    Center.lower f R = true := by
  simp only [Center.lower, if_neg hr.ne', Bool.and_eq_true, decide_eq_true_eq]
  refine ⟨⟨⟨hr, Pick.check h false⟩, Pick.check h true⟩, ?_⟩
  intro i e
  exact (mul_nonpos_of_nonpos_of_nonneg ((Pick.dominates h i e).trans hm) hr.le).trans zero_le_one

theorem monotone_of_nonpos (h : Good f) (hm : (select f).M ≤ 0) :
    ∀ c : ℝ, 0 ≤ c → MonotoneUnderCFL f c := by
  intro c hc
  obtain ⟨n, hn⟩ := exists_nat_gt c
  have hr : 0 < (n : ℚ) := by exact_mod_cast hc.trans_lt hn
  exact Center.lower_sound (lower_of_nonpos h hm hr) c hc (by exact_mod_cast hn.le)

/-- Evidence for the actual output, including the selected coefficient in the negative case. -/
def Spec (f : Flux) : Result → Prop
  | .unsupported => ¬ Resolved f
  | .negative rev i j first diag => Resolved f ∧ NegativeAt f rev i j first diag
  | .positive => Good f ∧ 0 < (select f).M
  | .unlimited => Good f ∧ (select f).M ≤ 0 ∧ ∀ c : ℝ, 0 ≤ c → MonotoneUnderCFL f c

theorem spec (f : Flux) : Spec f (classify f) := by
  unfold classify
  split
  · have hr := resolved_iff.mp ‹resolved f = true›
    cases hs : indices.find? (test f) with
    | some x =>
      obtain ⟨rev, i, j, first, diag⟩ := x
      exact ⟨hr, test_iff.mp (List.find?_some hs)⟩
    | none =>
      have h := good_of_none hr hs
      dsimp only
      split
      · exact ⟨h, ‹_›⟩
      · have hm := le_of_not_gt ‹¬ 0 < (select f).M›
        exact ⟨h, hm, monotone_of_nonpos h hm⟩
  · exact fun hr => ‹¬ resolved f = true› (resolved_iff.mpr hr)

theorem spec_of_eq {r : Result} (he : classify f = r) : Spec f r :=
  he ▸ spec f

theorem unsupported_iff : classify f = .unsupported ↔ ¬ Resolved f := by
  refine ⟨fun he => spec_of_eq he, fun hn => ?_⟩
  simp [classify, mt resolved_iff.mp hn]

private theorem excludes_good {rev i j first diag : Bool}
    (hn : NegativeAt f rev i j first diag) (h : Good f) : False := by
  obtain ⟨u, v, hc, lt⟩ := hn
  obtain ⟨a, b, he, ha, hb⟩ := h rev i j first
  obtain ⟨rfl, rfl⟩ := Prod.mk.inj (Option.some.inj (hc.symm.trans he))
  exact lt.not_ge (by split <;> assumption)

theorem negative_iff :
    (∃ rev i j first diag, classify f = .negative rev i j first diag) ↔
    Resolved f ∧ ∃ rev i j first diag, NegativeAt f rev i j first diag := by
  constructor
  · rintro ⟨rev, i, j, first, diag, he⟩
    obtain ⟨hr, hn⟩ := spec_of_eq he
    exact ⟨hr, rev, i, j, first, diag, hn⟩
  · rintro ⟨hr, rev, i, j, first, diag, hn⟩
    cases he : classify f with
    | unsupported => exact (unsupported_iff.mp he hr).elim
    | negative a b c d e => exact ⟨a, b, c, d, e, rfl⟩
    | positive | unlimited => exact (excludes_good hn (spec_of_eq he).1).elim

private theorem classify_good (h : Good f) :
    classify f = if 0 < (select f).M then .positive else .unlimited := by
  have hr : Resolved f := by
    intro rev i j first
    obtain ⟨u, v, hc, _⟩ := h rev i j first
    exact ⟨u, v, hc⟩
  cases he : classify f with
  | unsupported => exact (unsupported_iff.mp he hr).elim
  | negative => exact (excludes_good (spec_of_eq he).2 h).elim
  | positive => exact (if_pos (spec_of_eq he).2).symm
  | unlimited => exact (if_neg (not_lt.mpr (spec_of_eq he).2.1)).symm

theorem positive_iff : classify f = .positive ↔ Good f ∧ 0 < (select f).M :=
  ⟨fun he => spec_of_eq he, fun ⟨h, hp⟩ => (classify_good h).trans (if_pos hp)⟩

theorem unlimited_iff : classify f = .unlimited ↔ Good f ∧ (select f).M ≤ 0 := by
  constructor
  · intro he
    obtain ⟨h, hm, _⟩ := spec_of_eq he
    exact ⟨h, hm⟩
  · rintro ⟨h, hm⟩
    exact (classify_good h).trans (if_neg (not_lt.mpr hm))

/-- A single diagonal sample suffices to rule out the unlimited branch. -/
theorem positive_or_negative (hr : Resolved f) (cons : eval (1 : ℚ) 1 f = 1/2) :
    classify f = .positive ∨ ∃ rev i j first diag, classify f = .negative rev i j first diag := by
  cases he : classify f with
  | unsupported => exact (unsupported_iff.mp he hr).elim
  | negative rev i j first diag => exact Or.inr ⟨rev, i, j, first, diag, rfl⟩
  | positive => exact Or.inl rfl
  | unlimited =>
    obtain ⟨h, hm⟩ := unlimited_iff.mp he
    exact (not_lt.mpr hm (zero_lt_one.trans_le (Pick.one_le_M h cons))).elim

#print axioms lower_of_nonpos
#print axioms monotone_of_nonpos
#print axioms spec
#print axioms spec_of_eq
#print axioms unsupported_iff
#print axioms negative_iff
#print axioms positive_iff
#print axioms unlimited_iff
#print axioms positive_or_negative

end NumSpec.Classify
