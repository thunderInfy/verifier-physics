namespace NumSpec.Edge

private def ratChars (q : ℚ) : List Char :=
  let sign := if q.num < 0 then ['-'] else []
  ['['] ++ sign ++ Nat.toDigits 10 q.num.natAbs ++ [','] ++ Nat.toDigits 10 q.den ++ [']']

private def tripleChars (t : Triple ℚ) : List Char :=
  ['['] ++ ratChars t.1 ++ [','] ++ ratChars t.2.1 ++ [','] ++ ratChars t.2.2 ++ [']']

/-- Compact ASCII spelling of the supplied prefix and witness, including the final LF. -/
def certificateBytes (N : ℕ) (w : Witness) : List ℕ :=
  let chars := ['['] ++ Nat.toDigits 10 N ++ [','] ++ ratChars w.lam ++ [','] ++
    tripleChars w.u ++ [','] ++ tripleChars w.v ++ [']', '\n']
  chars.map Char.toNat

def checkCanonical (c : ℚ) (bytes : List ℕ) (N : ℕ) (w : Witness) : Bool :=
  decide (bytes = certificateBytes N w) && (checkFirstCenter c N w).1

theorem checkCanonical_iff (c : ℚ) (bytes : List ℕ) (N : ℕ) (w : Witness) :
    checkCanonical c bytes N w = true ↔
      bytes = certificateBytes N w ∧ check ⟨Paper.localFlux, c⟩ w = true ∧
      OnLevels (levels N) w.u ∧ OnLevels (levels N) w.v ∧
      IsLeast {B | ¬ HoldsOn ⟨Paper.localFlux, c⟩ (levels B)} N := by
  rw [checkCanonical, Bool.and_eq_true, decide_eq_true_eq, checkFirstCenter_fst,
    checkFirstPrefix_iff]

theorem checkCanonical_sound {c : ℚ} {bytes : List ℕ} {N : ℕ} {w : Witness}
    (ok : checkCanonical c bytes N w = true) :
    let s : Claim := ⟨Paper.localFlux, c⟩
    ¬ s.holds ∧ IsLeast {B | ¬ HoldsOn s (levels B)} N := by
  obtain ⟨_, valid, _, _, least⟩ := (checkCanonical_iff c bytes N w).mp ok
  exact ⟨sound _ w valid, least⟩

def halfWitness : Witness :=
  ⟨1, (1/3, -1/2, 1/3), (1/3, -1/3, 1/3)⟩

theorem halfWitness_drop :
    H Paper.spec.flux halfWitness.lam halfWitness.u -
      H Paper.spec.flux halfWitness.lam halfWitness.v = 1/36 := by
  decide +kernel

theorem halfWitness_replay : checkFirstCenter (1/2) 12 halfWitness = (true, 31) := by
  have ok : checkFirstPrefix Paper.spec 12 halfWitness = true := by
    rw [checkFirstPrefix, Bool.and_eq_true, Bool.and_eq_true, decide_eq_true_eq,
      Option.isNone_iff_eq_none, searchQuadratic_none_iff]
    exact ⟨by decide +kernel, by decide +kernel, paper_prefix_eleven⟩
  have six : (levels (12 - 1)).toFinset.card = 6 := by decide +kernel
  rw [(checkFirstCenter_exact (c := 1/2) ok).1, six]

end NumSpec.Edge
