namespace NumSpec.Discover

open Rays (Certificate)

/-- Both signs of the diagonal must agree with the physical flux. -/
def samples (f : Flux) : Bool :=
  decide (eval (1 : ℚ) 1 f = 1/2 ∧ eval (-1 : ℚ) (-1) f = 1/2)

inductive BurgersResult where
  | unsupported
  | invalid
  | accepted (d : Certificate)

/-- Solve first to check resolution. Only a finite result passing both samples is reported. -/
def burgers (f : Flux) : BurgersResult :=
  match solve f with
  | .unsupported => .unsupported
  | .unlimited => .invalid
  | .finite d => if samples f then .accepted d else .invalid

variable {f : Flux} {d : Certificate}

theorem samples_iff (hr : Classify.Resolved f) :
    samples f = true ↔ ∀ x : ℝ, eval x x f = x ^ 2 / 2 := by
  rw [samples, decide_eq_true_eq]
  exact Language.Resolved.consistency_iff hr

/-- The positive sample bounds the reciprocal and excludes the unlimited branch. -/
private theorem bounded (hr : Classify.Resolved f) (hp : eval (1 : ℚ) 1 f = 1/2) :
    ∃ d, solve f = .finite d ∧ d.radius ≤ 1 := by
  rcases Classify.positive_or_negative hr hp with he | ⟨rev, i, j, first, diag, he⟩
  · obtain ⟨h, pos⟩ := Classify.spec_of_eq he
    have le : 1 / (Pick.select f).M ≤ 1 := by
      rw [div_le_iff₀ pos, one_mul]
      exact Pick.one_le_M h hp
    rw [solve, he]
    exact ⟨_, rfl, le⟩
  · rw [solve, he]
    exact ⟨_, rfl, zero_le_one⟩

/-- The discovered certificate has a radius in [0,1], nine ternary coordinates,
    checker acceptance, and a sharp real monotonicity threshold. -/
theorem of_samples (hr : Classify.Resolved f) (hs : samples f = true) :
    ∃ d, solve f = .finite d ∧ d.radius ≤ 1 ∧ FiniteSpec f d := by
  obtain ⟨d, he, le⟩ := bounded hr (of_decide_eq_true hs).1
  exact ⟨d, he, le, finite_of_eq he⟩

theorem of_consistent (hr : Classify.Resolved f)
    (hc : ∀ x : ℝ, eval x x f = x ^ 2 / 2) :
    ∃ d, solve f = .finite d ∧ d.radius ≤ 1 ∧ FiniteSpec f d :=
  of_samples hr ((samples_iff hr).mpr hc)

theorem of_quadratic (hq : Language.Quadratic f)
    (hc : ∀ x : ℝ, eval x x f = x ^ 2 / 2) :
    ∃ d, solve f = .finite d ∧ d.radius ≤ 1 ∧ FiniteSpec f d :=
  of_consistent hq.resolved hc

theorem burgers_unsupported_iff :
    burgers f = .unsupported ↔ ¬ Classify.Resolved f := by
  rw [← unsupported_iff, burgers]
  cases solve f <;> simp
  split <;> simp

/-- Acceptance preserves the exact certificate, including its rays. -/
theorem accepted_iff :
    burgers f = .accepted d ↔ solve f = .finite d ∧ ∀ x : ℝ, eval x x f = x ^ 2 / 2 := by
  unfold burgers
  cases he : solve f with
  | unsupported | unlimited => simp
  | finite a =>
    rw [← samples_iff (resolved_of_finite he)]
    by_cases hs : samples f = true <;> simp [hs]

theorem accepts_iff :
    (∃ d, burgers f = .accepted d) ↔
      Classify.Resolved f ∧ ∀ x : ℝ, eval x x f = x ^ 2 / 2 := by
  constructor
  · rintro ⟨d, h⟩
    obtain ⟨he, hc⟩ := accepted_iff.mp h
    exact ⟨resolved_of_finite he, hc⟩
  · rintro ⟨hr, hc⟩
    obtain ⟨d, he, _⟩ := of_consistent hr hc
    exact ⟨d, accepted_iff.mpr ⟨he, hc⟩⟩

theorem burgers_invalid_iff :
    burgers f = .invalid ↔
      Classify.Resolved f ∧ ¬ ∀ x : ℝ, eval x x f = x ^ 2 / 2 := by
  constructor
  · intro h
    have hr : Classify.Resolved f := by
      by_contra hn
      rw [burgers_unsupported_iff.mpr hn] at h
      contradiction
    refine ⟨hr, fun hc => ?_⟩
    obtain ⟨_, he⟩ := accepts_iff.mpr ⟨hr, hc⟩
    rw [h] at he
    contradiction
  · rintro ⟨hr, hn⟩
    cases he : burgers f with
    | unsupported => exact (burgers_unsupported_iff.mp he hr).elim
    | invalid => rfl
    | accepted d => exact (hn (accepted_iff.mp he).2).elim

theorem burgers_spec (h : burgers f = .accepted d) :
    solve f = .finite d ∧ d.radius ≤ 1 ∧ FiniteSpec f d := by
  obtain ⟨he, hc⟩ := accepted_iff.mp h
  obtain ⟨a, ha, le, spec⟩ := of_consistent (resolved_of_finite he) hc
  obtain rfl := Result.finite.inj (ha.symm.trans he)
  exact ⟨he, le, spec⟩

#print axioms samples_iff
#print axioms of_samples
#print axioms of_consistent
#print axioms of_quadratic
#print axioms burgers_unsupported_iff
#print axioms accepted_iff
#print axioms accepts_iff
#print axioms burgers_invalid_iff
#print axioms burgers_spec

end NumSpec.Discover
