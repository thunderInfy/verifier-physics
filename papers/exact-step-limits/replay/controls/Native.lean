/-! Control: a true theorem that trusts the compiler. It must fail on the list of permitted axioms. -/

theorem Control.native : 2 + 2 = 4 := by native_decide
