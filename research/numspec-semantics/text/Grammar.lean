/- Append to Checker.lean. A derivation retains every pair of parentheses. -/
namespace NumSpec.Text

inductive Category where
  | expr | term | power | atom

abbrev Digit := {n : ℕ // 1 ≤ n ∧ n ≤ 9}

/-- The index is the nonterminal. Only left children can extend a chain
at the same precedence. Only atoms can take the single suffix ^2. -/
inductive Tree : Category → Type where
  | add : Tree .expr → Tree .term → Tree .expr
  | sub : Tree .expr → Tree .term → Tree .expr
  | ofTerm : Tree .term → Tree .expr
  | mul : Tree .term → Tree .power → Tree .term
  | div : Tree .term → Digit → Tree .term
  | ofPower : Tree .power → Tree .term
  | square : Tree .atom → Tree .power
  | ofAtom : Tree .atom → Tree .power
  | left : Tree .atom
  | right : Tree .atom
  | paren : Tree .expr → Tree .atom
  | abs : Tree .expr → Tree .atom
  | max : Tree .expr → Tree .expr → Tree .atom

namespace Tree

def spell : {k : Category} → Tree k → List Char
  | _, .add x y => x.spell ++ ['+'] ++ y.spell
  | _, .sub x y => x.spell ++ ['-'] ++ y.spell
  | _, .ofTerm x => x.spell
  | _, .mul x y => x.spell ++ ['*'] ++ y.spell
  | _, .div x d => x.spell ++ ['/', Char.ofNat ('0'.toNat + d.val)]
  | _, .ofPower x => x.spell
  | _, .square x => x.spell ++ ['^', '2']
  | _, .ofAtom x => x.spell
  | _, .left => ['u', 'L']
  | _, .right => ['u', 'R']
  | _, .paren x => ['('] ++ x.spell ++ [')']
  | _, .abs x => ['a', 'b', 's', '('] ++ x.spell ++ [')']
  | _, .max x y => ['m', 'a', 'x', '('] ++ x.spell ++ [','] ++ y.spell ++ [')']

/-- Direct real arithmetic, including division by the written digit. -/
noncomputable def meaning (p q : ℝ) : {k : Category} → Tree k → ℝ
  | _, .add x y => meaning p q x + meaning p q y
  | _, .sub x y => meaning p q x - meaning p q y
  | _, .ofTerm x => meaning p q x
  | _, .mul x y => meaning p q x * meaning p q y
  | _, .div x d => meaning p q x / (d.val : ℝ)
  | _, .ofPower x => meaning p q x
  | _, .square x => (meaning p q x) ^ 2
  | _, .ofAtom x => meaning p q x
  | _, .left => p
  | _, .right => q
  | _, .paren x => meaning p q x
  | _, .abs x => |meaning p q x|
  | _, .max x y => Max.max (meaning p q x) (meaning p q y)

def compile : {k : Category} → Tree k → Flux
  | _, .add x y => .add x.compile y.compile
  | _, .sub x y => .sub x.compile y.compile
  | _, .ofTerm x => x.compile
  | _, .mul x y => .mul x.compile y.compile
  | _, .div x d => .scale (1 / (d.val : ℚ)) x.compile
  | _, .ofPower x => x.compile
  | _, .square x => .square x.compile
  | _, .ofAtom x => x.compile
  | _, .left => .L
  | _, .right => .R
  | _, .paren x => x.compile
  | _, .abs x => .abs x.compile
  | _, .max x y => .max x.compile y.compile

theorem correct {k : Category} (t : Tree k) (p q : ℝ) :
    eval p q t.compile = meaning p q t := by
  induction t <;> simp [meaning, compile, eval, *, div_eq_mul_inv, mul_comm]

end Tree
end NumSpec.Text
