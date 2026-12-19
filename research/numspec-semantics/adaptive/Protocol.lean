namespace NumSpec.Adaptive

/-- From the newest-first history, ask another question (inl) or return (inr). -/
abbrev Policy (X : Type*) (Y : Type*) (Z : Type*) := List (X × Y) → X ⊕ Z

variable {X Y Z : Type*}

/-- The remaining queries are listed in execution order. Only finite runs
    ending in an output have a derivation. -/
inductive RunFrom (π : Policy X Y Z) (f : X → Y) : List (X × Y) → List X → Z → Prop
  | done {h z} (stop : π h = .inr z) : RunFrom π f h [] z
  | ask {h x xs z} (next : π h = .inl x)
      (rest : RunFrom π f ((x, f x) :: h) xs z) : RunFrom π f h (x :: xs) z

/-- A complete run starts with an empty history. -/
abbrev Run (π : Policy X Y Z) (f : X → Y) := RunFrom π f []

variable {π : Policy X Y Z} {f g : X → Y} {h : List (X × Y)} {xs ys : List X} {z w : Z}

/-- Agreement along this run suffices, even when the next query depends on every answer. -/
theorem RunFrom.replay (run : RunFrom π f h xs z) (agree : ∀ x ∈ xs, f x = g x) :
    RunFrom π g h xs z := by
  induction run with
  | done stop => exact .done stop
  | @ask h x xs z next _ ih =>
    apply RunFrom.ask next
    rw [← agree x List.mem_cons_self]
    exact ih (fun y hy => agree y (List.mem_cons_of_mem _ hy))

theorem RunFrom.unique (run : RunFrom π f h xs z) (other : RunFrom π f h ys w) :
    xs = ys ∧ z = w := by
  induction run generalizing ys w with
  | done stop =>
    cases other with
    | done stop' => exact ⟨rfl, Sum.inr.inj (stop.symm.trans stop')⟩
    | ask next _ => cases stop.symm.trans next
  | ask next _ ih =>
    cases other with
    | done stop => cases next.symm.trans stop
    | ask next' rest =>
      cases Sum.inl.inj (next.symm.trans next')
      obtain ⟨rfl, rfl⟩ := ih rest
      exact ⟨rfl, rfl⟩

#print axioms RunFrom.replay
#print axioms RunFrom.unique

end NumSpec.Adaptive
