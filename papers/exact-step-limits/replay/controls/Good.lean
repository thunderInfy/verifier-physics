/-! Control: a small true theorem that uses the three standard axioms and number and string literals. -/

theorem Control.good (p : Prop) (f g : Nat → Nat) (h : ∀ x, f x = g x) :
    (p ∨ ¬p) ∧ f = g ∧ 123456789 * 1000 = 123456789000 ∧ "ab".length = 2 :=
  ⟨Classical.em p, funext h, rfl, by decide⟩
