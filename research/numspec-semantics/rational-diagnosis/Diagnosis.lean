namespace NumSpec.Edge

inductive Diagnosis where
  | invalidWitness
  | wrongDepth
  | nonminimal
  | accepted
  deriving Repr, DecidableEq

def Diagnosis.toBool : Diagnosis → Bool
  | .accepted => true
  | _ => false

/-- Only a valid witness at its declared depth incurs a predecessor search. -/
def diagnoseCenter (c : ℚ) (N : ℕ) (w : Witness) : Diagnosis × ℕ :=
  if check ⟨Paper.localFlux, c⟩ w then
    if witnessDepth w = N then
      let pred := searchCenter c (levels (N - 1))
      (if pred.1.isNone then .accepted else .nonminimal, 1 + pred.2)
    else (.wrongDepth, 1)
  else (.invalidWitness, 1)

theorem diagnoseCenter_projection (c : ℚ) (N : ℕ) (w : Witness) :
    Prod.map Diagnosis.toBool id (diagnoseCenter c N w) = checkFirstCenter c N w := by
  unfold diagnoseCenter checkFirstCenter
  split
  · split
    · cases h : (searchCenter c (levels (N - 1))).1.isNone <;> simp [*, Diagnosis.toBool]
    · simp [*, Diagnosis.toBool]
  · simp [*, Diagnosis.toBool]

def diagnosePair (arg file : List ℕ) : Option (ℚ × ℕ × Diagnosis × ℕ) :=
  (unpackProposal arg).bind fun c =>
    if file.length ≤ 4096 ∧ 0 < c ∧ c.num.natAbs < 10^32 ∧ c.den < 10^32 then
      (unpackCertificate file).bind fun (N, w) =>
        if 1 ≤ N ∧ N ≤ 64 ∧ CompactStates w.u ∧ CompactStates w.v ∧
            w.lam.num.natAbs < 10^33 ∧ w.lam.den < 10^33 then
          some (c, N, diagnoseCenter c N w)
        else none
    else none

theorem diagnosePair_projection (arg file : List ℕ) :
    ((diagnosePair arg file).map fun (c, N, d, calls) => (c, N, d.toBool, calls)) =
      replayPair arg file := by
  unfold diagnosePair replayPair replayCompact
  cases unpackProposal arg with
  | none => rfl
  | some c =>
    simp only [Option.bind_some]
    split
    · cases unpackCertificate file with
      | none => rfl
      | some cert =>
        obtain ⟨N, w⟩ := cert
        simp only [Option.bind_some]
        split
        · rw [← diagnoseCenter_projection]
          rfl
        · rfl
    · rfl

/-- Recover the supplied inputs and classify the decoded witness, even on rejection. -/
theorem diagnosePair_sound {arg file : List ℕ} {c : ℚ} {N calls : ℕ} {d : Diagnosis}
    (result : diagnosePair arg file = some (c, N, d, calls)) :
    let s : Claim := ⟨Paper.localFlux, c⟩
    arg = proposalBytes c ∧ unpackProposal arg = some c ∧
    ∃ w, file = certificateBytes N w ∧ unpackCertificate file = some (N, w) ∧
      diagnoseCenter c N w = (d, calls) ∧
      (d = .invalidWitness ↔ check s w = false) ∧
      (d = .wrongDepth ↔ check s w = true ∧ witnessDepth w ≠ N) ∧
      (d = .nonminimal ↔ check s w = true ∧ witnessDepth w = N ∧
        ∃ B < N, ¬ HoldsOn s (levels B)) ∧
      (d = .accepted ↔ check s w = true ∧ witnessDepth w = N ∧
        IsLeast {B | ¬ HoldsOn s (levels B)} N) := by
  simp only [diagnosePair, Option.bind_eq_some_iff, Option.ite_none_right_eq_some,
    Prod.exists, Option.some.injEq, Prod.mk.injEq] at result
  obtain ⟨c, proposal, _, N, w, decoded, _, rfl, rfl, run⟩ := result
  obtain ⟨_, _, _, argEq⟩ := (unpackProposal_iff _ _).mp proposal
  refine ⟨argEq, proposal, w, (unpackCertificate_iff _ _ _).mp decoded, decoded, run, ?_⟩
  have tag : (diagnoseCenter c N w).1 = d := congrArg Prod.fst run
  rw [← tag, diagnoseCenter]
  split
  · rename_i valid
    split
    · rename_i depth
      let s : Claim := ⟨Paper.localFlux, c⟩
      obtain ⟨hu, hv⟩ := (witnessDepth_le_iff w N).mp depth.le
      have least : IsLeast {B | ¬ HoldsOn s (levels B)} N ↔
          (searchCenter c (levels (N - 1))).1.isNone = true := by
        rw [searchCenter_fst]
        simpa [checkFirstPrefix, s, valid, depth, hu, hv] using (checkFirstPrefix_iff s N w).symm
      have earlier : (∃ B < N, ¬ HoldsOn s (levels B)) ↔
          ¬ IsLeast {B | ¬ HoldsOn s (levels B)} N := by
        constructor
        · rintro ⟨B, lt, fail⟩ first
          exact lt.not_ge (first.2 fail)
        · contrapose!
          intro safe
          exact ⟨(not_holdsOn_iff _ _).mpr ⟨w, hu, hv, valid⟩,
            fun B fail => le_of_not_gt fun lt => fail (safe B lt)⟩
      dsimp only [s] at earlier least
      simp only [earlier, least, valid, depth]
      split <;> simp [*]
    · simp [*]
  · simp [*]

theorem diagnosePair_refutes {arg file : List ℕ} {c : ℚ} {N calls : ℕ} {d : Diagnosis}
    (result : diagnosePair arg file = some (c, N, d, calls)) (valid : d ≠ .invalidWitness) :
    ¬ (⟨Paper.localFlux, c⟩ : Claim).holds := by
  obtain ⟨_, _, w, _, _, _, invalid, _⟩ := diagnosePair_sound result
  apply sound _ w
  simpa only [Bool.not_eq_false] using mt invalid.mpr valid

end NumSpec.Edge
