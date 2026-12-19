namespace NumSpec.Edge

/-- Character codes of the exporter string with one LF for the final line break. -/
def exportCodes (c : ℚ) : List ℕ :=
  (exportCenter c).toList.map Char.toNat ++ [10]

private theorem intString_chars (z : ℤ) :
    (toString z).toList = (if z < 0 then ['-'] else []) ++ Nat.toDigits 10 z.natAbs := by
  rw [Int.toString_eq_repr, Int.repr_eq_if]
  split
  · rw [if_neg (by omega), Nat.toList_repr, show z.toNat = z.natAbs by omega, List.nil_append]
  · rw [if_pos (by omega), String.toList_append, Nat.toList_repr,
      show (-z).toNat = z.natAbs by omega]
    rfl

private theorem exportRat_chars (q : ℚ) : (exportRat q).toList = ratChars q := by
  simp only [exportRat, ratChars, String.toList_append, intString_chars, Nat.toString_eq_repr,
    Nat.toList_repr, List.append_assoc]
  rfl

private theorem string_toString (s : String) : toString s = s := rfl

private theorem exportTriple_chars (t : Triple ℚ) : (exportTriple t).toList = tripleChars t := by
  simp only [exportTriple, tripleChars, string_toString, String.toList_append, exportRat_chars]
  rfl

theorem exportCodes_eq {c : ℚ} {N : ℕ} {bs : List ℕ} {w : Witness}
    (out : localDirectCenter c = some (N, bs, w)) :
    exportCodes c = certificateBytes N w := by
  rw [exportCodes, exportCenter, out]
  simp only [certificateBytes, string_toString, String.toList_append, Nat.toString_eq_repr,
    Nat.toList_repr, exportRat_chars, exportTriple_chars, List.map_append, List.append_assoc]
  rfl

theorem exportCodes_ascii {c : ℚ} {N : ℕ} {bs : List ℕ} {w : Witness}
    (out : localDirectCenter c = some (N, bs, w)) :
    ∀ b ∈ exportCodes c, b < 128 := by
  rw [exportCodes_eq out]
  exact certificateBytes_ascii N w

theorem unpackCertificate_exportCodes {c : ℚ} {N : ℕ} {bs : List ℕ} {w : Witness}
    (out : localDirectCenter c = some (N, bs, w)) :
    unpackCertificate (exportCodes c) = some (N, w) :=
  (unpackCertificate_iff _ _ _).mpr (exportCodes_eq out)

theorem checkCanonical_exportCodes {c : ℚ} {N : ℕ} {bs : List ℕ} {w : Witness}
    (out : localDirectCenter c = some (N, bs, w)) :
    checkCanonical c (exportCodes c) N w = true := by
  rw [checkCanonical, Bool.and_eq_true, decide_eq_true_eq, (localDirectCenter_cost out).1]
  exact ⟨exportCodes_eq out, rfl⟩

end NumSpec.Edge
