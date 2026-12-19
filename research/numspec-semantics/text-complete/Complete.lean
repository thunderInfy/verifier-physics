/-! Completeness of the character reader for the indexed grammar. -/
namespace NumSpec.Text
namespace Parser

-- Only the first character of a nonempty suffix matters at these boundaries.
private inductive ExprEnd : List Char → Prop
  | done : ExprEnd []
  | comma (s) : ExprEnd (',' :: s)
  | close (s) : ExprEnd (')' :: s)

private inductive TermEnd : List Char → Prop
  | stop {s} : ExprEnd s → TermEnd s
  | plus (s) : TermEnd ('+' :: s)
  | minus (s) : TermEnd ('-' :: s)

private inductive PowerEnd : List Char → Prop
  | stop {s} : TermEnd s → PowerEnd s
  | times (s) : PowerEnd ('*' :: s)
  | slash (s) : PowerEnd ('/' :: s)

private def Reads (inner : Reader .expr) (n : ℕ) : Prop :=
  ∀ (t : Tree .expr) (s : List Char), t.spell.length < n → ExprEnd s →
    inner (t.spell ++ s) = some (t, s)

variable {inner : Reader .expr} {n : ℕ}

private theorem readAtom (ih : Reads inner n) (a : Tree .atom) (s : List Char)
    (h : a.spell.length ≤ n) : atom inner (a.spell ++ s) = some (a, s) := by
  cases a with
  | left | right => rfl
  | paren x | abs x =>
    simp only [Tree.spell, List.length_append, List.length_cons, List.length_nil] at h
    simp only [Tree.spell, List.append_assoc, List.cons_append, List.nil_append, atom,
      ih x _ (by omega) (.close s)]
    rfl
  | max x y =>
    simp only [Tree.spell, List.length_append, List.length_cons, List.length_nil] at h
    simp only [Tree.spell, List.append_assoc, List.cons_append, List.nil_append, atom,
      Bind.bind, Option.bind,
      ih x _ (by omega) (.comma (y.spell ++ ')' :: s)), ih y _ (by omega) (.close s)]
    rfl

private theorem readPower (ih : Reads inner n) (p : Tree .power) (s : List Char)
    (h : p.spell.length ≤ n) (hs : PowerEnd s) :
    power inner (p.spell ++ s) = some (p, s) := by
  cases p with
  | square a =>
    simp only [Tree.spell, List.length_append] at h
    rw [Tree.spell, List.append_assoc, power, readAtom ih a _ (by omega)]
    rfl
  | ofAtom a =>
    rw [Tree.spell] at h
    rw [Tree.spell, power, readAtom ih a s h]
    cases hs with
    | times | slash => rfl
    | stop ht =>
      cases ht with
      | plus | minus => rfl
      | stop he => cases he <;> rfl

private theorem readDigit (d : Digit) :
    (Char.ofNat ('0'.toNat + d.val)).toNat - '0'.toNat = d.val := by
  have digits : ∀ i : Fin 10, (Char.ofNat ('0'.toNat + i.val)).toNat - '0'.toNat = i.val :=
    by decide
  exact digits ⟨d.val, Nat.lt_succ_of_le d.property.2⟩

-- A chain may continue into s. Expose the actual tail call and retain a
-- strict fuel surplus over the entire suffix, including future operators.
private theorem termChain (ih : Reads inner n) (t : Tree .term) (s : List Char)
    (h : t.spell.length ≤ n) (hs : PowerEnd s) :
    ∃ m, s.length < m ∧ term inner (t.spell ++ s) = termTail inner m t s := by
  cases t with
  | ofPower p =>
    rw [Tree.spell] at h
    refine ⟨s.length + 1, Nat.lt_succ_self _, ?_⟩
    rw [Tree.spell, term, readPower ih p s h hs]
    rfl
  | mul x y =>
    simp only [Tree.spell, List.length_append] at h
    obtain ⟨_ | m, hm, he⟩ := termChain ih x ('*' :: (y.spell ++ s)) (by omega) (.times _)
    · omega
    simp only [List.length_cons, List.length_append] at hm
    refine ⟨m, by omega, ?_⟩
    simp only [Tree.spell, List.append_assoc, List.cons_append, List.nil_append]
    rw [he, termTail, readPower ih y s (by omega) hs]
    rfl
  | div x d =>
    simp only [Tree.spell, List.length_append] at h
    obtain ⟨_ | m, hm, he⟩ := termChain ih x
      ('/' :: Char.ofNat ('0'.toNat + d.val) :: s) (by omega) (.slash _)
    · omega
    simp only [List.length_cons] at hm
    refine ⟨m, by omega, ?_⟩
    simp only [Tree.spell, List.append_assoc, List.cons_append, List.nil_append]
    rw [he, termTail]
    simp only [readDigit, dif_pos d.property]
termination_by t.spell.length
decreasing_by
  all_goals
    rename_i ht
    rw [eq_of_heq ht]
    simp only [Tree.spell, List.length_append, List.length_cons, List.length_nil]
    omega

private theorem readTerm (ih : Reads inner n) (t : Tree .term) (s : List Char)
    (h : t.spell.length ≤ n) (hs : TermEnd s) :
    term inner (t.spell ++ s) = some (t, s) := by
  obtain ⟨_ | m, hm, he⟩ := termChain ih t s h (.stop hs)
  · omega
  rw [he]
  cases hs with
  | plus | minus => rfl
  | stop he => cases he <;> rfl

private theorem exprChain (ih : Reads (expr n) n) (t : Tree .expr) (s : List Char)
    (h : t.spell.length ≤ n) (hs : TermEnd s) :
    ∃ m, s.length < m ∧ expr (n + 1) (t.spell ++ s) = exprTail (expr n) m t s := by
  cases t with
  | ofTerm x =>
    rw [Tree.spell] at h
    refine ⟨s.length + 1, Nat.lt_succ_self _, ?_⟩
    rw [Tree.spell, expr, readTerm ih x s h hs]
    rfl
  | add x y =>
    simp only [Tree.spell, List.length_append] at h
    obtain ⟨_ | m, hm, he⟩ := exprChain ih x ('+' :: (y.spell ++ s)) (by omega) (.plus _)
    · omega
    simp only [List.length_cons, List.length_append] at hm
    refine ⟨m, by omega, ?_⟩
    simp only [Tree.spell, List.append_assoc, List.cons_append, List.nil_append]
    rw [he, exprTail, readTerm ih y s (by omega) hs]
    rfl
  | sub x y =>
    simp only [Tree.spell, List.length_append] at h
    obtain ⟨_ | m, hm, he⟩ := exprChain ih x ('-' :: (y.spell ++ s)) (by omega) (.minus _)
    · omega
    simp only [List.length_cons, List.length_append] at hm
    refine ⟨m, by omega, ?_⟩
    simp only [Tree.spell, List.append_assoc, List.cons_append, List.nil_append]
    rw [he, exprTail, readTerm ih y s (by omega) hs]
    rfl
termination_by t.spell.length
decreasing_by
  all_goals
    rename_i ht
    rw [eq_of_heq ht]
    simp only [Tree.spell, List.length_append, List.length_cons, List.length_nil]
    omega

private theorem readExpr (n : ℕ) : Reads (expr n) n := by
  induction n with
  | zero => exact fun _ _ h => (Nat.not_lt_zero _ h).elim
  | succ n ih =>
    intro t s h hs
    obtain ⟨_ | m, hm, he⟩ := exprChain ih t s (Nat.le_of_lt_succ h) (.stop hs)
    · omega
    rw [he]
    cases hs <;> rfl

end Parser

/-- Parsing a complete spelling recovers the derivation, including parentheses. -/
theorem parse_complete (t : Tree .expr) : parse t.spell = some t := by
  have h := Parser.readExpr (t.spell.length + 1) t [] (Nat.lt_succ_self _) .done
  rw [List.append_nil] at h
  simp [parse, h]

theorem parse_iff {raw : List Char} {t : Tree .expr} :
    parse raw = some t ↔ t.spell = raw :=
  ⟨parse_spell, fun h => h ▸ parse_complete t⟩

theorem spell_injective : Function.Injective (Tree.spell (k := .expr)) := by
  intro x y h
  apply Option.some.inj
  rw [← parse_complete x, h, parse_complete]

theorem translate_spell (t : Tree .expr) : translate t.spell = some t.compile := by
  rw [translate, parse_complete]
  rfl

end NumSpec.Text
