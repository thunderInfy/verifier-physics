namespace NumSpec.Edge

/-- Decode the independent proposal and retain the compact checker's decision and count. -/
def replayPair (arg file : List ℕ) : Option (ℚ × ℕ × Bool × ℕ) :=
  (unpackProposal arg).bind fun c => (replayCompact c file).map (Prod.mk c)

theorem replayPair_eq_some (arg file : List ℕ) (c : ℚ) (N : ℕ) (ok : Bool) (calls : ℕ) :
    replayPair arg file = some (c, N, ok, calls) ↔
      unpackProposal arg = some c ∧ replayCompact c file = some (N, ok, calls) := by
  simp [replayPair, Option.bind_eq_some_iff, Option.map_eq_some_iff]

theorem replayPair_iff (arg file : List ℕ) (c : ℚ) (N : ℕ) (ok : Bool) (calls : ℕ) :
    replayPair arg file = some (c, N, ok, calls) ↔
      arg = proposalBytes c ∧ arg.length ≤ 65 ∧
      0 < c ∧ c.num.natAbs < 10^32 ∧ c.den < 10^32 ∧ file.length ≤ 4096 ∧
      ∃ w, file = certificateBytes N w ∧
        (1 ≤ N ∧ N ≤ 64 ∧ CompactStates w.u ∧ CompactStates w.v ∧
          w.lam.num.natAbs < 10^33 ∧ w.lam.den < 10^33) ∧
        checkFirstCenter c N w = (ok, calls) := by
  rw [replayPair_eq_some, unpackProposal_iff, replayCompact_iff]
  constructor
  · rintro ⟨⟨pos, num, den, rfl⟩, ⟨size, _⟩, cert⟩
    exact ⟨rfl, proposalBytes_length num den, pos, num, den, size, cert⟩
  · rintro ⟨spell, _, pos, num, den, size, cert⟩
    exact ⟨⟨pos, num, den, spell⟩, ⟨size, pos, num, den⟩, cert⟩

theorem replayPair_sound {arg file : List ℕ} {c : ℚ} {N calls : ℕ}
    (ok : replayPair arg file = some (c, N, true, calls)) :
    let s : Claim := ⟨Paper.localFlux, c⟩
    arg = proposalBytes c ∧ ¬ s.holds ∧ IsLeast {B | ¬ HoldsOn s (levels B)} N := by
  obtain ⟨decoded, accepted⟩ := (replayPair_eq_some _ _ _ _ _ _).mp ok
  obtain ⟨_, _, _, spell⟩ := (unpackProposal_iff _ _).mp decoded
  exact ⟨spell, replayCompact_sound accepted⟩

/-- The exported file decodes to the producer's prefix and witness and replays at its checker cost. -/
theorem replayPair_exportCodes {arg : List ℕ} {c : ℚ}
    (decoded : unpackProposal arg = some c) (hc : 8/23 < c) :
    ∃ N bs w, localDirectCenter c = some (N, bs, w) ∧
      exportCodes c = certificateBytes N w ∧
      unpackCertificate (exportCodes c) = some (N, w) ∧
      replayPair arg (exportCodes c) = some (c, N, true, (checkFirstCenter c N w).2) := by
  obtain ⟨pos, num, den, _⟩ := (unpackProposal_iff _ _).mp decoded
  obtain ⟨N, bs, w, out, lower, cap, hu, hv, hn, hd, ok⟩ :=
    (localDirectCenter_fit_iff c num den).mpr hc
  have fits {t : Triple ℚ} (width : TripleWidth t) : CompactStates t := by
    intro q mem
    obtain ⟨n, d⟩ := width q mem
    exact ⟨n.trans_lt (by decide), d.trans_lt (by decide)⟩
  have size := (localDirectCenter_byte_budget out cap num den).1
  refine ⟨N, bs, w, out, exportCodes_eq out, unpackCertificate_exportCodes out, ?_⟩
  rw [replayPair_eq_some, replayCompact_iff, exportCodes_eq out]
  exact ⟨decoded, ⟨size.trans (by decide), pos, num, den⟩, w, rfl,
    ⟨lower, cap, fits hu, fits hv, hn, hd⟩, Prod.ext ok rfl⟩

theorem replayPair_exists_iff (arg : List ℕ) (c : ℚ) :
    (∃ file N calls, replayPair arg file = some (c, N, true, calls)) ↔
      unpackProposal arg = some c ∧ 8/23 < c := by
  constructor
  · rintro ⟨file, N, calls, ok⟩
    obtain ⟨decoded, accepted⟩ := (replayPair_eq_some _ _ _ _ _ _).mp ok
    obtain ⟨⟨_, _, num, den⟩, _⟩ := (replayCompact_iff _ _ _ _ _).mp accepted
    exact ⟨decoded, (replayCompact_exists_iff c num den).mp ⟨file, N, calls, accepted⟩⟩
  · rintro ⟨decoded, hc⟩
    obtain ⟨N, _, w, _, _, _, ok⟩ := replayPair_exportCodes decoded hc
    exact ⟨exportCodes c, N, (checkFirstCenter c N w).2, ok⟩

theorem replayPair_exportCodes_iff (arg : List ℕ) (c : ℚ) :
    (∃ N calls, replayPair arg (exportCodes c) = some (c, N, true, calls)) ↔
      unpackProposal arg = some c ∧ 8/23 < c := by
  constructor
  · rintro ⟨N, calls, ok⟩
    exact (replayPair_exists_iff arg c).mp ⟨exportCodes c, N, calls, ok⟩
  · rintro ⟨decoded, hc⟩
    obtain ⟨N, _, w, _, _, _, ok⟩ := replayPair_exportCodes decoded hc
    exact ⟨N, (checkFirstCenter c N w).2, ok⟩

theorem replayPair_roundtrip_iff (arg : List ℕ) (c : ℚ) :
    (∃ file N calls, replayPair arg file = some (c, N, true, calls)) ↔
      ∃ N calls, replayPair arg (exportCodes c) = some (c, N, true, calls) :=
  (replayPair_exists_iff arg c).trans (replayPair_exportCodes_iff arg c).symm

theorem halfFile_replayPair :
    replayPair [49, 47, 50] halfFileBytes = some (1/2, 12, true, 31) :=
  (replayPair_eq_some _ _ _ _ _ _).mpr ⟨halfProposal_unpacked, halfFile_replayCompact⟩

theorem halfFile_pair_refutation :
    ¬ Paper.spec.holds ∧ IsLeast {B | ¬ HoldsOn Paper.spec (levels B)} 12 :=
  (replayPair_sound halfFile_replayPair).2

end NumSpec.Edge
