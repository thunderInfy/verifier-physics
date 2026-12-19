namespace NumSpec.Decode

open Text (Category Digit Tree)

private theorem digit_safe (d : Digit) :
    File.safe (Char.ofNat ('0'.toNat + d.val)).toNat = true := by
  have digits : ∀ i : Fin 10, 1 ≤ i.val →
      File.safe (Char.ofNat ('0'.toNat + i.val)).toNat = true := by decide
  exact digits ⟨d.val, Nat.lt_succ_of_le d.property.2⟩ d.property.1

/-- Every grammar spelling fits unescaped in the numerical flux field. -/
theorem spell_safe {k : Category} (t : Tree k) :
    (t.spell.map Char.toNat).all File.safe = true := by
  induction t <;>
    simp only [Tree.spell, List.map_append, List.map_cons, List.map_nil, List.all_append,
      List.all_cons, List.all_nil, digit_safe, *, Bool.and_true, Bool.true_and] <;> decide

theorem decode_spell (flag : Bool) (t : Tree .expr) :
    decode (layout flag (t.spell.map Char.toNat)) = some (flag, t) :=
  decode_iff.mpr ⟨rfl, spell_safe t, Text.parse_complete t⟩

theorem decode_spell_iff {bytes : List ℕ} {flag : Bool} {t : Tree .expr} :
    decode bytes = some (flag, t) ↔ bytes = layout flag (t.spell.map Char.toNat) :=
  ⟨fun h => (decode_iff.mp h).1, fun h => h ▸ decode_spell flag t⟩

end NumSpec.Decode
