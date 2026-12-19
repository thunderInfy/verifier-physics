namespace NumSpec.Edge

/-- Input limits for one triple of reduced states. -/
abbrev CompactStates (t : Triple ℚ) : Prop :=
  ∀ q ∈ [t.1, t.2.1, t.2.2], q.num.natAbs < 10^32 ∧ q.den < 10^32

/-- A well-formed input returns the center decision and its checker count, even on failure. -/
def replayCompact (c : ℚ) (bytes : List ℕ) : Option (ℕ × Bool × ℕ) :=
  if bytes.length ≤ 4096 ∧ 0 < c ∧ c.num.natAbs < 10^32 ∧ c.den < 10^32 then
    (unpackCertificate bytes).bind fun (N, w) =>
      if 1 ≤ N ∧ N ≤ 64 ∧ CompactStates w.u ∧ CompactStates w.v ∧
          w.lam.num.natAbs < 10^33 ∧ w.lam.den < 10^33 then
        some (N, checkFirstCenter c N w)
      else none
  else none

theorem replayCompact_iff (c : ℚ) (bytes : List ℕ) (N : ℕ) (ok : Bool) (calls : ℕ) :
    replayCompact c bytes = some (N, ok, calls) ↔
      (bytes.length ≤ 4096 ∧ 0 < c ∧ c.num.natAbs < 10^32 ∧ c.den < 10^32) ∧
      ∃ w, bytes = certificateBytes N w ∧
        (1 ≤ N ∧ N ≤ 64 ∧ CompactStates w.u ∧ CompactStates w.v ∧
          w.lam.num.natAbs < 10^33 ∧ w.lam.den < 10^33) ∧
        checkFirstCenter c N w = (ok, calls) := by
  simp only [replayCompact, Option.ite_none_right_eq_some, Option.bind_eq_some_iff,
    Prod.exists, unpackCertificate_iff, Option.some.injEq, Prod.mk.injEq]
  constructor
  · rintro ⟨input, _, w, bytesEq, fields, rfl, result⟩
    exact ⟨input, w, bytesEq, fields, result⟩
  · rintro ⟨input, w, bytesEq, fields, result⟩
    exact ⟨input, N, w, bytesEq, fields, rfl, result⟩

theorem replayCompact_sound {c : ℚ} {bytes : List ℕ} {N calls : ℕ}
    (ok : replayCompact c bytes = some (N, true, calls)) :
    let s : Claim := ⟨Paper.localFlux, c⟩
    ¬ s.holds ∧ IsLeast {B | ¬ HoldsOn s (levels B)} N := by
  obtain ⟨_, w, bytesEq, _, result⟩ := (replayCompact_iff _ _ _ _ _).mp ok
  apply checkCanonical_sound (bytes := bytes) (w := w)
  rw [checkCanonical, Bool.and_eq_true, decide_eq_true_eq, result]
  exact ⟨bytesEq, rfl⟩

/-- The exact cutoff applies to acceptance of any compact file within the input policy. -/
theorem replayCompact_exists_iff (c : ℚ) (num : c.num.natAbs < 10^32) (den : c.den < 10^32) :
    (∃ bytes N calls, replayCompact c bytes = some (N, true, calls)) ↔ 8/23 < c := by
  constructor
  · rintro ⟨bytes, N, calls, ok⟩
    obtain ⟨_, w, _, ⟨_, cap, _⟩, result⟩ := (replayCompact_iff _ _ _ _ _).mp ok
    exact checkFirstCenter_cap_lt (w := w) cap (by rw [result])
  · intro hc
    obtain ⟨N, bs, w, out, pos, cap, hu, hv, hn, hd, ok⟩ :=
      (localDirectCenter_fit_iff c num den).mpr hc
    have fits {t : Triple ℚ} (width : TripleWidth t) : CompactStates t := by
      intro q mem
      obtain ⟨n, d⟩ := width q mem
      exact ⟨n.trans_lt (by decide), d.trans_lt (by decide)⟩
    have size := (localDirectCenter_byte_budget out cap num den).1
    refine ⟨certificateBytes N w, N, (checkFirstCenter c N w).2,
      (replayCompact_iff _ _ _ _ _).mpr ?_⟩
    exact ⟨⟨size.trans (by decide), lt_trans (by decide +kernel) hc, num, den⟩, w, rfl,
      ⟨pos, cap, fits hu, fits hv, hn, hd⟩, Prod.ext ok rfl⟩

theorem halfFile_replayCompact : replayCompact (1/2) halfFileBytes = some (12, true, 31) := by
  rw [replayCompact_iff]
  exact ⟨by decide +kernel, halfWitness, (unpackCertificate_iff _ _ _).mp halfFile_unpacked,
    by decide +kernel, halfWitness_replay⟩

theorem halfFile_compact_refutation :
    ¬ Paper.spec.holds ∧ IsLeast {B | ¬ HoldsOn Paper.spec (levels B)} 12 :=
  replayCompact_sound halfFile_replayCompact

end NumSpec.Edge
