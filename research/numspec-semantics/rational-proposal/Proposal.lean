namespace NumSpec.Edge

/-- Spell a positive proposal without a final LF. The numerator uses its magnitude. -/
def proposalBytes (c : ℚ) : List ℕ :=
  (Nat.toDigits 10 c.num.natAbs ++ '/' :: Nat.toDigits 10 c.den).map Char.toNat

theorem proposalBytes_length {c : ℚ} (hn : c.num.natAbs < 10^32) (hd : c.den < 10^32) :
    (proposalBytes c).length ≤ 65 := by
  have digits {n : ℕ} (h : n < 10^32) : (Nat.toDigits 10 n).length ≤ 32 :=
    (Nat.length_toDigits_le_iff (by decide) (by decide)).mpr h
  simp only [proposalBytes, List.length_map, List.length_append, List.length_cons]
  exact Nat.add_le_add (digits hn) (Nat.succ_le_succ (digits hd))

theorem proposalBytes_ascii (c : ℚ) : ∀ b ∈ proposalBytes c, b < 128 := by
  have digits (n : ℕ) : ∀ ch ∈ Nat.toDigits 10 n, ch.toNat < 128 := by
    intro ch mem
    have digit := Nat.isDigit_of_mem_toDigits (by decide) (by decide) mem
    exact lt_of_le_of_lt (Char.isDigit_iff_toNat.mp digit).2 (by decide)
  rw [proposalBytes, List.forall_mem_map, List.forall_mem_append, List.forall_mem_cons]
  exact ⟨digits _, by decide, digits _⟩

-- The last slash is a scanner sentinel and never part of the argument.
private def scanProposal (bytes : List ℕ) : ℚ :=
  let (n, rest) := scanNat (bytes.map Char.ofNat ++ ['/'])
  let (d, _) := scanNat rest
  ((n : ℤ) : ℚ) / d

private theorem scanProposal_proposalBytes {c : ℚ} (pos : 0 < c) :
    scanProposal (proposalBytes c) = c := by
  have chars (cs : List Char) : (cs.map Char.toNat).map Char.ofNat = cs := by
    simp [List.map_map, Function.comp_def]
  simp only [scanProposal, proposalBytes, chars, List.append_assoc, List.cons_append,
    scanNat_digits (stop := '/') (by decide), Int.natAbs_of_nonneg (Rat.num_nonneg.mpr pos.le),
    Rat.num_div_den]

/-- Bound the input before scanning, then validate the original bytes against the reduced value. -/
def unpackProposal (bytes : List ℕ) : Option ℚ :=
  if bytes.length ≤ 65 then
    let c := scanProposal bytes
    if 0 < c ∧ c.num.natAbs < 10^32 ∧ c.den < 10^32 ∧ bytes = proposalBytes c then
      some c
    else none
  else none

theorem unpackProposal_proposalBytes {c : ℚ} (pos : 0 < c)
    (hn : c.num.natAbs < 10^32) (hd : c.den < 10^32) :
    unpackProposal (proposalBytes c) = some c := by
  simp only [unpackProposal, if_pos (proposalBytes_length hn hd), scanProposal_proposalBytes pos,
    pos, hn, hd, and_self, ↓reduceIte]

theorem unpackProposal_iff (bytes : List ℕ) (c : ℚ) :
    unpackProposal bytes = some c ↔
      0 < c ∧ c.num.natAbs < 10^32 ∧ c.den < 10^32 ∧ bytes = proposalBytes c := by
  constructor
  · unfold unpackProposal
    split
    · dsimp only
      split
      · rename_i h
        rintro ⟨⟩
        exact h
      · simp
    · simp
  · rintro ⟨pos, hn, hd, rfl⟩
    exact unpackProposal_proposalBytes pos hn hd

theorem halfProposal_unpacked : unpackProposal [49, 47, 50] = some (1/2) := by
  decide +kernel

end NumSpec.Edge
