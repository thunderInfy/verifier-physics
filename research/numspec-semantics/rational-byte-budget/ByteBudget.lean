namespace NumSpec.Edge

/-- Every character in the canonical spelling is ASCII, even without field bounds. -/
theorem certificateBytes_ascii (N : ℕ) (w : Witness) :
    ∀ b ∈ certificateBytes N w, b < 128 := by
  let ascii (cs : List Char) := ∀ ch ∈ cs, ch.toNat < 128
  have append (xs ys : List Char) : ascii (xs ++ ys) ↔ ascii xs ∧ ascii ys :=
    List.forall_mem_append
  have digits (n : ℕ) : ascii (Nat.toDigits 10 n) := by
    intro ch mem
    have digit := Nat.isDigit_of_mem_toDigits (by decide) (by decide) mem
    exact lt_of_le_of_lt (Char.isDigit_iff_toNat.mp digit).2 (by decide)
  have pair (q : ℚ) : ascii (ratChars q) := by
    unfold ratChars
    split <;> simp only [append, digits] <;> unfold ascii <;> decide
  have triple (t : Triple ℚ) : ascii (tripleChars t) := by
    simp only [tripleChars, append, pair]
    unfold ascii
    decide
  rw [certificateBytes, List.forall_mem_map]
  change ascii _
  simp only [append, digits, pair, triple]
  unfold ascii
  decide

private theorem tripleChars_length {t : Triple ℚ} (width : TripleWidth t) :
    (tripleChars t).length ≤ 22 := by
  have one {n : ℕ} (h : n < 10) : (Nat.toDigits 10 n).length ≤ 1 :=
    (Nat.length_toDigits_le_iff (by decide) (by decide)).mpr h
  have pair (q : ℚ) (mem : q ∈ [t.1, t.2.1, t.2.2]) : (ratChars q).length ≤ 6 := by
    obtain ⟨hn, hd⟩ := width q mem
    have num := one (n := q.num.natAbs) (by omega)
    have den := one (n := q.den) (by omega)
    unfold ratChars
    split <;> simp only [List.length_append, List.length_cons, List.length_nil] <;> omega
  have a := pair t.1 (by simp)
  have b := pair t.2.1 (by simp)
  have c := pair t.2.2 (by simp)
  simp only [tripleChars, List.length_append, List.length_cons, List.length_nil]
  omega

/-- A positive step ratio needs no sign. The total includes the trailing LF. -/
theorem certificateBytes_length {N : ℕ} {w : Witness} (cap : N ≤ 64)
    (hu : TripleWidth w.u) (hv : TripleWidth w.v) (pos : 0 < w.lam)
    (hn : w.lam.num.natAbs < 10^33) (hd : w.lam.den < 10^33) :
    (certificateBytes N w).length ≤ 121 := by
  have depth : (Nat.toDigits 10 N).length ≤ 2 :=
    (Nat.length_toDigits_le_iff (by decide) (by decide)).mpr (by omega)
  have ratio : (ratChars w.lam).length ≤ 69 := by
    have num := (Nat.length_toDigits_le_iff (by decide : 1 < 10) (by decide : 0 < 33)).mpr hn
    have den := (Nat.length_toDigits_le_iff (by decide : 1 < 10) (by decide : 0 < 33)).mpr hd
    simp only [ratChars, if_neg (not_lt.mpr (Rat.num_nonneg.mpr pos.le)),
      List.length_append, List.length_cons, List.length_nil]
    omega
  have u := tripleChars_length hu
  have v := tripleChars_length hv
  simp only [certificateBytes, List.length_map, List.length_append, List.length_cons,
    List.length_nil]
  omega

/-- Bounds for the exact witness returned by the center producer. -/
theorem localDirectCenter_byte_budget {c : ℚ} {N : ℕ} {bs : List ℕ} {w : Witness}
    (out : localDirectCenter c = some (N, bs, w)) (cap : N ≤ 64)
    (num : c.num.natAbs < 10^32) (den : c.den < 10^32) :
    (certificateBytes N w).length ≤ 121 ∧ ∀ b ∈ certificateBytes N w, b < 128 := by
  obtain ⟨hu, hv, _⟩ := localDirectCenter_width out cap
  obtain ⟨hn, hd⟩ := localDirectCenter_digits out cap num den
  have ok : (checkFirstCenter c N w).1 = true := by rw [(localDirectCenter_cost out).1]
  rw [checkFirstCenter_fst, checkFirstPrefix_iff] at ok
  have valid := ok.1
  rw [check, decide_eq_true_eq] at valid
  exact ⟨certificateBytes_length cap hu hv valid.1 hn hd, certificateBytes_ascii N w⟩

/-- The canonical file budget preserves the strict cutoff for returned certificates. -/
theorem localDirectCenter_canonical_iff (c : ℚ)
    (num : c.num.natAbs < 10^32) (den : c.den < 10^32) :
    (∃ N bs w, localDirectCenter c = some (N, bs, w) ∧ 1 ≤ N ∧ N ≤ 64 ∧
      (certificateBytes N w).length ≤ 4096 ∧ (∀ b ∈ certificateBytes N w, b < 128) ∧
      checkCanonical c (certificateBytes N w) N w = true) ↔ 8/23 < c := by
  constructor
  · rintro ⟨N, bs, w, _, _, cap, _, _, ok⟩
    rw [checkCanonical, Bool.and_eq_true] at ok
    exact checkFirstCenter_cap_lt cap ok.2
  · intro hc
    obtain ⟨N, bs, w, out, pos, cap, _, _, _, _, ok⟩ :=
      (localDirectCenter_fit_iff c num den).mpr hc
    obtain ⟨size, ascii⟩ := localDirectCenter_byte_budget out cap num den
    refine ⟨N, bs, w, out, pos, cap, size.trans (by decide), ascii, ?_⟩
    rw [checkCanonical, Bool.and_eq_true, decide_eq_true_eq]
    exact ⟨rfl, ok⟩

end NumSpec.Edge
