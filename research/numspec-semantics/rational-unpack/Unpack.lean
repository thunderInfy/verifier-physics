namespace NumSpec.Edge

-- The scanners skip punctuation by position. Only the final byte comparison validates it.
private def scanNat (cs : List Char) : ℕ × List Char :=
  (Nat.ofDigitChars 10 (cs.takeWhile Char.isDigit) 0, (cs.dropWhile Char.isDigit).tail)

private theorem scanNat_digits {stop : Char} (h : stop.isDigit = false) (n : ℕ)
    (rest : List Char) :
    scanNat (Nat.toDigits 10 n ++ stop :: rest) = (n, rest) := by
  have digits : ∀ c ∈ Nat.toDigits 10 n, c.isDigit = true :=
    fun _ hc => Nat.isDigit_of_mem_toDigits (by decide) (by decide) hc
  rw [scanNat, List.takeWhile_append_of_pos digits, List.dropWhile_append_of_pos digits]
  simp [h]

private def scanInt (cs : List Char) : ℤ × List Char :=
  if cs.head? = some '-' then
    let (n, rest) := scanNat cs.tail
    (-(n : ℤ), rest)
  else
    let (n, rest) := scanNat cs
    ((n : ℤ), rest)

private theorem scanInt_digits (z : ℤ) (rest : List Char) :
    scanInt ((if z < 0 then ['-'] else []) ++ (Nat.toDigits 10 z.natAbs ++ ',' :: rest)) =
      (z, rest) := by
  have comma := scanNat_digits (stop := ',') (by decide) z.natAbs rest
  by_cases neg : z < 0
  · simp only [if_pos neg, List.cons_append, List.nil_append, scanInt, List.head?_cons,
      ↓reduceIte, List.tail_cons, comma, Prod.mk.injEq, and_true]
    omega
  · have noSign : (Nat.toDigits 10 z.natAbs).head? ≠ some '-' := by
      intro h
      have hm : '-' ∈ Nat.toDigits 10 z.natAbs := List.mem_of_mem_head? h
      exact absurd (Nat.isDigit_of_mem_toDigits (by decide) (by decide) hm) (by decide)
    rw [if_neg neg, List.nil_append, scanInt, List.head?_append_of_ne_nil _ Nat.toDigits_ne_nil,
      if_neg noSign, comma]
    exact congrArg (fun i => (i, rest)) (Int.natAbs_of_nonneg (le_of_not_gt neg))

private def scanRat (cs : List Char) : ℚ × List Char :=
  let (num, cs) := scanInt cs.tail
  let (den, cs) := scanNat cs
  ((num : ℚ) / den, cs)

private theorem scanRat_chars (q : ℚ) (rest : List Char) :
    scanRat (ratChars q ++ rest) = (q, rest) := by
  simp only [scanRat, ratChars, List.append_assoc, List.cons_append, List.nil_append,
    List.tail_cons, scanInt_digits, scanNat_digits (stop := ']') (by decide), Rat.num_div_den]

private def scanTriple (cs : List Char) : Triple ℚ × List Char :=
  let (a, cs) := scanRat cs.tail
  let (b, cs) := scanRat cs.tail
  let (c, cs) := scanRat cs.tail
  ((a, b, c), cs.tail)

private theorem scanTriple_chars (t : Triple ℚ) (rest : List Char) :
    scanTriple (tripleChars t ++ rest) = (t, rest) := by
  simp only [scanTriple, tripleChars, List.append_assoc, List.cons_append, List.nil_append,
    List.tail_cons, scanRat_chars]

private def scanFields (bytes : List ℕ) : ℕ × Witness :=
  let cs := bytes.map Char.ofNat
  let (n, cs) := scanNat cs.tail
  let (lam, cs) := scanRat cs
  let (u, cs) := scanTriple cs.tail
  let (v, _) := scanTriple cs.tail
  (n, ⟨lam, u, v⟩)

private theorem scanFields_certificateBytes (N : ℕ) (w : Witness) :
    scanFields (certificateBytes N w) = (N, w) := by
  have chars (cs : List Char) : (cs.map Char.toNat).map Char.ofNat = cs := by
    simp [List.map_map, Function.comp_def]
  simp only [scanFields, certificateBytes, chars, List.append_assoc, List.cons_append,
    List.nil_append, List.tail_cons, scanNat_digits (stop := ',') (by decide),
    scanRat_chars, scanTriple_chars]

/-- Recover both fields exactly when their compact encoding reproduces the entire input. -/
def unpackCertificate (bytes : List ℕ) : Option (ℕ × Witness) :=
  let fields := scanFields bytes
  if bytes = certificateBytes fields.1 fields.2 then some fields else none

theorem unpackCertificate_certificateBytes (N : ℕ) (w : Witness) :
    unpackCertificate (certificateBytes N w) = some (N, w) := by
  simp only [unpackCertificate, scanFields_certificateBytes, ↓reduceIte]

theorem unpackCertificate_iff (bytes : List ℕ) (N : ℕ) (w : Witness) :
    unpackCertificate bytes = some (N, w) ↔ bytes = certificateBytes N w := by
  constructor
  · unfold unpackCertificate
    dsimp only
    split
    · rename_i h
      intro eq
      rw [Option.some.inj eq] at h
      exact h
    · simp
  · rintro rfl
    exact unpackCertificate_certificateBytes N w

theorem certificateBytes_injective {N M : ℕ} {w v : Witness}
    (h : certificateBytes N w = certificateBytes M v) : N = M ∧ w = v := by
  have eq := congrArg unpackCertificate h
  simpa only [unpackCertificate_certificateBytes, Option.some.injEq, Prod.mk.injEq] using eq

theorem halfFile_unpacked : unpackCertificate halfFileBytes = some (12, halfWitness) :=
  (unpackCertificate_iff _ _ _).mpr ((checkCanonical_iff _ _ _ _).mp halfFile_accepted).1

end NumSpec.Edge
