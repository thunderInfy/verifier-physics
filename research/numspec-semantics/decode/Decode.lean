namespace NumSpec.Decode

open Text (Tree parse)

private def header : List ℕ :=
  let s := r#"{
  "name": "Local Rusanov flux for Burgers",
  "pde": {
    "flux": "u^2/2"
  },
  "scheme": {
    "numerical_flux": ""#
  s.toList.map Char.toNat

private def footer (flag : Bool) : List ℕ :=
  let s := if flag then r#""
  },
  "named_claims": [
    "monotone_under_cfl"
  ],
  "claims": {
    "monotone_cfl": "1/2"
  }
}
"# else r#""
  },
  "named_claims": [
    "monotone_under_cfl"
  ],
  "claims": {}
}
"#
  s.toList.map Char.toNat

/-- True includes the proposed 1/2. Both layouts retain the named claim and final LF. -/
def layout (flag : Bool) (word : List ℕ) : List ℕ :=
  header ++ word ++ footer flag

def withoutProposal (word : List ℕ) : List ℕ := layout false word

theorem layout_true (word : List ℕ) : layout true word = File.layout word := by rfl

/-- The fifth byte from the end differs, even for arbitrary contents of the hole. -/
theorem disjoint (x y : List ℕ) : File.layout x ≠ withoutProposal y := by
  rw [← layout_true]
  intro h
  have e := congrArg (fun bs => bs.reverse.take 5) h
  simp only [withoutProposal, layout, List.reverse_append] at e
  have diff : (footer true).reverse.take 5 ≠ (footer false).reverse.take 5 := by decide +kernel
  exact diff e

/-- Stop at the first unsafe code, including the terminating quote. -/
def extract (bytes : List ℕ) : List ℕ :=
  (bytes.drop header.length).takeWhile File.safe

theorem extract_layout (flag : Bool) {word : List ℕ} (h : word.all File.safe = true) :
    extract (layout flag word) = word := by
  rw [extract, layout, List.append_assoc, List.drop_left,
    List.takeWhile_append_of_pos (List.all_eq_true.mp h)]
  have stop : (footer flag).takeWhile File.safe = [] := by cases flag <;> rfl
  rw [stop, List.append_nil]

private def identify (bytes word : List ℕ) : Option Bool :=
  if bytes = File.layout word then some true
  else if bytes = withoutProposal word then some false
  else none

private theorem identify_iff {bytes word : List ℕ} {flag : Bool} :
    identify bytes word = some flag ↔ bytes = layout flag word := by
  unfold identify
  cases flag
  · change _ ↔ bytes = withoutProposal word
    split
    · subst bytes
      simp [disjoint]
    · split <;> simp_all
  · rw [layout_true]
    split
    · simp_all
    · split <;> simp_all

/-- Only the safe slice can reach Char.ofNat. The complete file and the
    reconstructed spelling are both compared as lists of naturals. -/
def decode (bytes : List ℕ) : Option (Bool × Tree .expr) :=
  let word := extract bytes
  (identify bytes word).bind fun flag =>
  (parse (word.map Char.ofNat)).bind fun t =>
  if word = t.spell.map Char.toNat then some (flag, t) else none

private theorem read_spell (s : List Char) : (s.map Char.toNat).map Char.ofNat = s := by
  simp [Function.comp_def]

theorem decode_iff {bytes : List ℕ} {flag : Bool} {t : Tree .expr} :
    decode bytes = some (flag, t) ↔
      bytes = layout flag (t.spell.map Char.toNat) ∧
      (t.spell.map Char.toNat).all File.safe = true ∧ parse t.spell = some t := by
  constructor
  · intro h
    simp only [decode, Option.bind_eq_some_iff] at h
    obtain ⟨b, hb, u, hu, he⟩ := h
    split at he
    next hw =>
      obtain ⟨rfl, rfl⟩ := Prod.mk.inj (Option.some.inj he)
      rw [identify_iff, hw] at hb
      rw [hw, read_spell] at hu
      exact ⟨hb, hw ▸ (show (extract bytes).all File.safe = true from List.all_takeWhile), hu⟩
    next => exact nomatch he
  · rintro ⟨hb, hs, hp⟩
    rw [hb]
    have hi : identify (layout flag (t.spell.map Char.toNat)) (t.spell.map Char.toNat) =
        some flag := identify_iff.mpr rfl
    simp only [decode, extract_layout flag hs, hi, read_spell, hp, Option.bind_some, if_true]

/-- Replace the final claims block by empty claims on a submitted input. -/
def deleteProposal (bytes : List ℕ) : List ℕ :=
  bytes.take (bytes.length - (footer true).length) ++ footer false

theorem delete_layout (word : List ℕ) :
    deleteProposal (File.layout word) = withoutProposal word := by
  rw [← layout_true]
  unfold deleteProposal withoutProposal layout
  rw [List.length_append, Nat.add_sub_cancel, List.take_append_length]

theorem decode_delete {bytes : List ℕ} {t : Tree .expr}
    (h : decode bytes = some (true, t)) :
    decode (deleteProposal bytes) = some (false, t) := by
  obtain ⟨he, hs, hp⟩ := decode_iff.mp h
  rw [he, layout_true, delete_layout]
  exact decode_iff.mpr ⟨rfl, hs, hp⟩

#print axioms layout_true
#print axioms disjoint
#print axioms extract_layout
#print axioms decode_iff
#print axioms delete_layout
#print axioms decode_delete

end NumSpec.Decode
