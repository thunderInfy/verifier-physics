/-!
# How the kernel runs the reader of `CReader.lean` on a whole file

Nothing here is trusted: these are lemmas and a helper that writes proof terms, and the kernel checks what comes out.

`String.toList` of a long literal is very slow in the kernel (it decodes UTF-8). So `text% s` writes the characters of
the string constant `s` as an explicit list, the kernel checks that the string is `String.ofList` of that list, and
`decide +kernel` runs `readChars` on the list. The theorems below take this back to `readStep` of the string itself.
The import lines are put in front by `physverify/pipeline.py`.
-/

namespace PhysVerify.LagrangianToCode.CReader

deriving instance DecidableEq for PhysVerify.Expr

open Lean Elab Term Meta in
/-- For a string constant `x`: a proof of `x = String.ofList [its characters]`, by `rfl`, for the kernel to check. -/
elab "text% " x:ident : term => do
  let x ← elabTerm x none
  let .lit (.strVal s) ← whnfD x | throwError "not a string literal: {x}"
  mkExpectedTypeHint (← mkEqRefl x) (← mkEq x (mkApp (mkConst ``String.ofList) (toExpr s.toList)))

theorem toList_of {s : String} {l : List Char} (h : s = String.ofList l) : s.toList = l := by
  rw [h, String.toList_ofList]

variable {n m base : ℕ} {s : String} {l p : List Char}

/-- From a run on the lists to the result for the text. -/
theorem of_lists {r : Option Prog} (hs : s = String.ofList l) (hp : prelude = String.ofList p)
    (h : readChars n m base p l = r) : readStep n m base s = r := by
  rw [readStep, toList_of hs, toList_of hp, h]

/-- The text is read, but as a program other than `P₀`. -/
theorem another {P₀ : Prog} (hs : s = String.ofList l) (hp : prelude = String.ofList p)
    (h : (readChars n m base p l).any (fun P => decide (P ≠ P₀)) = true) :
    ∃ P, readStep n m base s = some P ∧ P ≠ P₀ := by
  cases hr : readChars n m base p l with
  | none => simp [hr] at h
  | some P => rw [hr] at h; exact ⟨P, of_lists hs hp hr, of_decide_eq_true h⟩

/-- Closes `readStep n m base x = r` for a string constant `x`: the kernel runs the reader on the whole text. -/
macro "read_text " x:ident : tactic =>
  `(tactic| set_option maxRecDepth 1000000 in exact of_lists (text% $x) (text% prelude) (by decide +kernel))

/-- Closes `∃ P, readStep n m base x = some P ∧ P ≠ P₀` in the same way. -/
macro "read_another " x:ident : tactic =>
  `(tactic| set_option maxRecDepth 1000000 in exact another (text% $x) (text% prelude) (by decide +kernel))

/-- What holds for the program that the text reads back as, holds for whatever the text reads back as. -/
theorem compose {P₀ : Prog} {C : Prog → Prop} (h : readStep n m base s = some P₀) (hC : C P₀) :
    (∃ P, readStep n m base s = some P) ∧ ∀ P, readStep n m base s = some P → C P :=
  ⟨⟨P₀, h⟩, fun _ hP => Option.some.inj (h.symm.trans hP) ▸ hC⟩

end PhysVerify.LagrangianToCode.CReader
