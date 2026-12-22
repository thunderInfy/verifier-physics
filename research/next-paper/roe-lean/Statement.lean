import SpecReader

/-!
# Reading a problem file, and what a time-step bound for it means

A problem file gives a system of two conservation laws in one space dimension, a numerical flux for it, the largest
wave speed of a state, conditions on neighbouring states, and the component that has to stay positive. `readProblem`
reads such a file from its bytes. The definitions after it say what "one step keeps that component positive up to the
CFL number `c`" and "it fails at the CFL number `c`" mean.

This file is what a person has to read to know what the theorems say. It is about no particular scheme, and it has
no number in it that comes from a search. The module `SpecReader` is research/milestone-burgers/SpecReader.lean, byte
for byte, behind one import line (check.py builds it); the JSON reader and the tokenizer come from there.
-/

namespace OneStep
open BurgersGodunov.Spec (Bytes ascii Json readJson Token tokens isLetter)

/-! ## Formulas -/

/-- `var i` is the name at place `i` of the list of names the parser was given. -/
inductive Formula where
  | var (i : ℕ)
  | num (n : ℕ)
  | neg (a : Formula)
  | add (a b : Formula)
  | sub (a b : Formula)
  | mul (a b : Formula)
  | div (a b : Formula)
  | pow (a : Formula) (n : ℕ)
  | sqrt (a : Formula)
  | abs (a : Formula)
  | min (a b : Formula)
  deriving DecidableEq

/-- The real value. In Lean `x / 0` is `0` and the square root of a negative number is `0`, so this value is the one a
reader expects only where `Formula.Defined` holds. -/
noncomputable def Formula.value (env : ℕ → ℝ) : Formula → ℝ
  | .var i => env i
  | .num n => n
  | .neg a => -a.value env
  | .add a b => a.value env + b.value env
  | .sub a b => a.value env - b.value env
  | .mul a b => a.value env * b.value env
  | .div a b => a.value env / b.value env
  | .pow a n => a.value env ^ n
  | .sqrt a => √(a.value env)
  | .abs a => |a.value env|
  | .min a b => Min.min (a.value env) (b.value env)

/-- Every divisor in the formula is nonzero and everything under a square root is nonnegative. This is asked of all
parts, also of the side of a `min` that is not the smaller one. -/
def Formula.Defined (env : ℕ → ℝ) : Formula → Prop
  | .var _ => True
  | .num _ => True
  | .neg a => a.Defined env
  | .add a b => a.Defined env ∧ b.Defined env
  | .sub a b => a.Defined env ∧ b.Defined env
  | .mul a b => a.Defined env ∧ b.Defined env
  | .div a b => a.Defined env ∧ b.Defined env ∧ b.value env ≠ 0
  | .pow a _ => a.Defined env
  | .sqrt a => a.Defined env ∧ 0 ≤ a.value env
  | .abs a => a.Defined env
  | .min a b => a.Defined env ∧ b.Defined env

/-! ## The parser

Accepted: the given names, decimal natural numbers, `+`, `-`, `*`, `/`, one `^ numeral` per factor, parentheses,
`sqrt(a)`, `abs(a)`, `min(a, b)`, and a minus sign in front of the first product of a sum. `+`, `-` and `*`, `/`
associate to the left. As usual `-a^2` is `-(a^2)`. Fuel only bounds the recursion: running out of it is a rejection. -/

mutual

/-- A sum. A leading minus negates its first product. -/
def sum (names : List Bytes) : ℕ → List Token → Option (Formula × List Token)
  | 0, _ => none
  | n + 1, .sym 45 :: ts => match product names n ts with
    | some (a, ts) => sumRest names n (.neg a) ts
    | none => none
  | n + 1, ts => match product names n ts with
    | some (a, ts) => sumRest names n a ts
    | none => none

/-- Extend `a` by every following `+ product` and `- product`. -/
def sumRest (names : List Bytes) : ℕ → Formula → List Token → Option (Formula × List Token)
  | 0, _, _ => none
  | n + 1, a, .sym 43 :: ts => match product names n ts with
    | some (b, ts) => sumRest names n (.add a b) ts
    | none => none
  | n + 1, a, .sym 45 :: ts => match product names n ts with
    | some (b, ts) => sumRest names n (.sub a b) ts
    | none => none
  | _ + 1, a, ts => some (a, ts)

def product (names : List Bytes) : ℕ → List Token → Option (Formula × List Token)
  | 0, _ => none
  | n + 1, ts => match factor names n ts with
    | some (a, ts) => productRest names n a ts
    | none => none

/-- Extend `a` by every following `* factor` and `/ factor`. -/
def productRest (names : List Bytes) : ℕ → Formula → List Token → Option (Formula × List Token)
  | 0, _, _ => none
  | n + 1, a, .sym 42 :: ts => match factor names n ts with
    | some (b, ts) => productRest names n (.mul a b) ts
    | none => none
  | n + 1, a, .sym 47 :: ts => match factor names n ts with
    | some (b, ts) => productRest names n (.div a b) ts
    | none => none
  | _ + 1, a, ts => some (a, ts)

/-- An atom with at most one `^ numeral`. -/
def factor (names : List Bytes) : ℕ → List Token → Option (Formula × List Token)
  | 0, _ => none
  | n + 1, ts => match atom names n ts with
    | some (a, .sym 94 :: .num k :: ts) => some (.pow a k, ts)
    | r => r

def atom (names : List Bytes) : ℕ → List Token → Option (Formula × List Token)
  | 0, _ => none
  | _ + 1, .num k :: ts => some (.num k, ts)
  | n + 1, .sym 40 :: ts => match sum names n ts with
    | some (a, .sym 41 :: ts) => some (a, ts)
    | _ => none
  | n + 1, .name w :: .sym 40 :: ts =>
    match sum names n ts with
    | some (a, .sym 41 :: ts) =>
      if w == ascii "sqrt" then some (.sqrt a, ts) else if w == ascii "abs" then some (.abs a, ts) else none
    | some (a, .sym 44 :: ts) => match sum names n ts with
      | some (b, .sym 41 :: ts) => if w == ascii "min" then some (.min a b, ts) else none
      | _ => none
    | _ => none
  | _ + 1, .name w :: ts => if names.contains w then some (.var (names.idxOf w), ts) else none
  | _ + 1, _ => none

end

/-- The whole text is one formula in `names`. -/
def parse (names : List Bytes) (text : Bytes) : Option Formula :=
  match tokens text.length text with
  | none => none
  | some ts => match sum names (8 * ts.length + 8) ts with
    | some (a, []) => some a
    | _ => none

/-- The whole text is `a < b` for two formulas `a` and `b` in `names`. -/
def parseLess (names : List Bytes) (text : Bytes) : Option (Formula × Formula) :=
  match tokens text.length text with
  | none => none
  | some ts => match sum names (8 * ts.length + 8) ts with
    | some (a, .sym 60 :: ts) => match sum names (8 * ts.length + 8) ts with
      | some (b, []) => some (a, b)
      | _ => none
    | _ => none

/-! ## The reader -/

/-- What the reader takes from the bytes. The state has two components and there is one parameter.

* In `flux` and `speed`, places 0 and 1 are the two components of the state and place 2 is the parameter.
* In `numericalFlux` and `pairs`, places 0 and 1 are the components of the left state, places 2 and 3 those of the
  right state, and place 4 is the parameter. -/
structure Problem where
  /-- the flux of the equations, one formula per component -/
  flux : Formula × Formula
  /-- the numerical flux, one formula per component -/
  numericalFlux : Formula × Formula
  /-- the largest wave speed of one state -/
  speed : Formula
  /-- conditions `a < b` on two neighbouring states -/
  pairs : List (Formula × Formula)
  /-- the places, among (component 0, component 1, parameter), of the quantities declared positive -/
  positive : List ℕ
  /-- the component that has to stay positive: `false` is component 0, `true` is component 1 -/
  keep : Bool
  deriving DecidableEq

/-- The object has exactly these keys, each once, in any order. -/
def hasKeys (keys : List String) : Json → Bool
  | .obj kvs => Nat.beq kvs.length keys.length && keys.all fun k => kvs.any fun kv => kv.1 == ascii k
  | _ => false

/-- A list of two strings. -/
def two : Json → Option (Bytes × Bytes)
  | .arr [.str a, .str b] => some (a, b)
  | _ => none

/-- The keys of an object in which every value is the string `positive`. -/
def positiveKeys : Json → Option (List Bytes)
  | .obj kvs => kvs.mapM fun kv => match kv.2 with
    | .str s => if s == ascii "positive" then some kv.1 else none
    | _ => none
  | _ => none

/-- A name is one or more letters and not the name of a function. -/
def nameOk (s : Bytes) : Bool :=
  !s.isEmpty && s.all isLetter && !([ascii "sqrt", ascii "abs", ascii "min"].contains s)

/-- The problem in these bytes, or `none`. Refused: a missing key, a key this function does not know, a key that occurs
twice; other than two state components or one parameter; a declaration other than `positive`; a name that is not
declared, or that would stand for two things; any formula outside the parser's language. Nothing is read past. -/
def readProblem (bytes : Bytes) : Option Problem := do
  let file ← readJson bytes
  guard (hasKeys ["state", "parameters", "domain", "flux", "numerical_flux", "speed", "pair_hypotheses",
    "keep_positive"] file)
  let (a, b) ← two (← file.get "state")
  let g ← match ← positiveKeys (← file.get "parameters") with
    | [g] => some g
    | _ => none
  let cell := [a, b, g]
  let pair := [a ++ ascii "L", b ++ ascii "L", a ++ ascii "R", b ++ ascii "R", g]
  guard (cell.all nameOk && decide cell.Nodup && decide pair.Nodup)
  let domain ← positiveKeys (← file.get "domain")
  guard (domain.all [a, b].contains && decide domain.Nodup)
  let (f0, f1) ← two (← file.get "flux")
  let (F0, F1) ← two (← file.get "numerical_flux")
  let conditions ← match ← file.get "pair_hypotheses" with
    | .arr xs => xs.mapM Json.string
    | _ => none
  let kept ← (← file.get "keep_positive").string
  guard ([a, b].contains kept)
  some {
    flux := (← parse cell f0, ← parse cell f1)
    numericalFlux := (← parse pair F0, ← parse pair F1)
    speed := ← parse cell (← (← file.get "speed").string)
    pairs := ← conditions.mapM (parseLess pair)
    positive := domain.map [a, b].idxOf ++ [2]
    keep := kept == b }

/-! ## Controls: small inputs with known answers -/

section Controls

private def x : List Bytes := [ascii "x", ascii "y"]
private def X : Formula := .var 0
private def Y : Formula := .var 1

-- left association, precedence, the leading minus, general division, the functions
example : parse x (ascii "x - y-1") = some (.sub (.sub X Y) (.num 1)) := by decide +kernel
example : parse x (ascii "x/y*2/(x + y)") = some (.div (.mul (.div X Y) (.num 2)) (.add X Y)) := by decide +kernel
example : parse x (ascii "-x^2*y + 1") = some (.add (.neg (.mul (.pow X 2) Y)) (.num 1)) := by decide +kernel
example : parse x (ascii "x*(-(y - x) + 1)") = some (.mul X (.add (.neg (.sub Y X)) (.num 1))) := by decide +kernel
example : parse x (ascii "min(abs(x), sqrt(y)/2)") = some (.min (.abs X) (.div (.sqrt Y) (.num 2))) := by decide +kernel
example : parseLess x (ascii "x < 2*y") = some (X, .mul (.num 2) Y) := by decide +kernel
example : ["", "z", "x y", "2x", "x^y", "x^2^2", "x^-1", "x*-y", "x - -y", "+x", "(x", "x)", "x +", "min(x)", "sqrt(x, y)",
    "abs x", "sqrt", "max(x, y)", "x(y)", "min(x, y, x)", "x < y", "x.5", "1.5"].all
    (fun s => (parse x (ascii s)).isNone) = true := by decide +kernel
example : ["x", "x < y < x", "x > y", "x <= y", "< y", "x <"].all (fun s => (parseLess x (ascii s)).isNone) = true := by
  decide +kernel

/-- A small problem file. The arguments are the texts between the quotes or brackets. -/
private def file (state parameters domain flux speed pairs keep : String) : Bytes :=
  ["{\"state\": [", state, "], \"parameters\": {", parameters, "}, \"domain\": {", domain, "}, \"flux\": [", flux,
    "], \"numerical_flux\": [\"hL\", \"mR\"], \"speed\": \"", speed, "\", \"pair_hypotheses\": [", pairs,
    "], \"keep_positive\": \"", keep, "\"}"].flatMap ascii

private def s := "\"h\", \"m\""
private def g := "\"g\": \"positive\""
private def d := "\"h\": \"positive\""
private def f := "\"m\", \"g*h\""
private def w := "\"hL < g*mR\""

example : readProblem (file s g d f "h" w "m") =
    some ⟨(.var 1, .mul (.var 2) (.var 0)), (.var 0, .var 3), .var 0, [(.var 0, .mul (.var 4) (.var 3))], [0, 2], true⟩ := by
  decide +kernel
example : (readProblem (file s g "" f "h" "" "h")).map (fun p => (p.pairs, p.positive, p.keep)) = some ([], [2], false) := by
  decide +kernel
-- an unknown key in place of a known one, one key too many, the same key twice, trailing text
example : readProblem (["{\"state\": [\"h\", \"m\"], \"note\": 1}"].flatMap ascii) = none := by decide +kernel
example : readProblem (file s g (d ++ "}, \"note\": {") f "h" w "h") = none := by decide +kernel
example : readProblem (file s g (d ++ "}, \"domain\": {" ++ d) f "h" w "h") = none := by decide +kernel
example : readProblem (file s g (d ++ ", " ++ d) f "h" w "h") = none := by decide +kernel
example : readProblem (file s (g ++ ", " ++ g) d f "h" w "h") = none := by decide +kernel
example : readProblem (file s g d f "h" w "h" ++ [120]) = none := by decide +kernel
-- one or three components, a name used twice, a function's name, no or two parameters, another declaration
example : ["\"h\"", "\"h\", \"m\", \"b\"", "\"h\", \"h\"", "\"h\", \"g\"", "\"h\", \"sqrt\"", "\"h\", \"m2\"", "\"h\", 1"].all
    (fun s => (readProblem (file s g d f "h" w "h")).isNone) = true := by decide +kernel
example : ["", g ++ ", \"k\": \"positive\"", "\"g\": \"real\"", "\"g\": 1", "\"hL\": \"positive\""].all
    (fun g => (readProblem (file s g d f "h" w "h")).isNone) = true := by decide +kernel
example : ["\"g\": \"positive\"", "\"h\": \"nonnegative\"", "\"u\": \"positive\""].all
    (fun d => (readProblem (file s g d f "h" w "h")).isNone) = true := by decide +kernel
-- an unknown name in each formula; a one-sided name in a cell formula and the reverse; the kept component unknown
example : (["\"m\", \"u\"", "\"m\", \"hL\"", "\"m\""].all fun f => (readProblem (file s g d f "h" w "h")).isNone) = true := by
  decide +kernel
example : (["u", "hL", ""].all fun c => (readProblem (file s g d f c w "h")).isNone) = true := by decide +kernel
example : (["\"h < mR\"", "\"hL - mR\"", "1"].all fun w => (readProblem (file s g d f "h" w "h")).isNone) = true := by
  decide +kernel
example : (["g", "hL", ""].all fun k => (readProblem (file s g d f "h" w k)).isNone) = true := by decide +kernel

end Controls

/-! ## The statement -/

/-- The two components of the state in one cell. -/
abbrev State := ℝ × ℝ

/-- The values of the names in a formula about one cell. -/
def cellEnv (g : ℝ) (U : State) : ℕ → ℝ
  | 0 => U.1
  | 1 => U.2
  | _ => g

/-- The values of the names in a formula about a left state `U` and a right state `V`. -/
def pairEnv (g : ℝ) (U V : State) : ℕ → ℝ
  | 0 => U.1
  | 1 => U.2
  | 2 => V.1
  | 3 => V.2
  | _ => g

namespace Problem

/-- The component that has to stay positive. -/
def kept {α : Type} (p : Problem) (x : α × α) : α := if p.keep then x.2 else x.1

/-- Everything that is declared positive is positive, in one cell. -/
def Positive (p : Problem) (g : ℝ) (U : State) : Prop := ∀ i ∈ p.positive, 0 < cellEnv g U i

/-- The conditions on two neighbouring states hold for `U` on the left and `V` on the right. -/
def Pair (p : Problem) (g : ℝ) (U V : State) : Prop :=
  ∀ c ∈ p.pairs, c.1.value (pairEnv g U V) < c.2.value (pairEnv g U V)

/-- **Admissible data**: three neighbouring cells, from left to right, and a value of the parameter, with the declared
positivity in every cell and the pair conditions on both faces. -/
def Admissible (p : Problem) (g : ℝ) (U1 U2 U3 : State) : Prop :=
  p.Positive g U1 ∧ p.Positive g U2 ∧ p.Positive g U3 ∧ p.Pair g U1 U2 ∧ p.Pair g U2 U3

/-- Every formula of the file that speaks about one cell is defined there. -/
def DefinedCell (p : Problem) (g : ℝ) (U : State) : Prop :=
  p.flux.1.Defined (cellEnv g U) ∧ p.flux.2.Defined (cellEnv g U) ∧ p.speed.Defined (cellEnv g U)

/-- Every formula of the file that speaks about two neighbouring cells is defined there: both components of the
numerical flux, and both sides of every pair condition. -/
def DefinedPair (p : Problem) (g : ℝ) (U V : State) : Prop :=
  p.numericalFlux.1.Defined (pairEnv g U V) ∧ p.numericalFlux.2.Defined (pairEnv g U V) ∧
    ∀ c ∈ p.pairs, c.1.Defined (pairEnv g U V) ∧ c.2.Defined (pairEnv g U V)

/-- **Defined data**: in every formula of the file, at every place where it is used, no divisor is zero and nothing
under a square root is negative. This includes the formulas that do not enter the claim. -/
def Defined (p : Problem) (g : ℝ) (U1 U2 U3 : State) : Prop :=
  p.DefinedCell g U1 ∧ p.DefinedCell g U2 ∧ p.DefinedCell g U3 ∧ p.DefinedPair g U1 U2 ∧ p.DefinedPair g U2 U3

/-- The numerical flux of the kept component between `U` on the left and `V` on the right. -/
noncomputable def F (p : Problem) (g : ℝ) (U V : State) : ℝ := (p.kept p.numericalFlux).value (pairEnv g U V)

/-- **One step** of the kept component in the middle cell, with `lam = dt/dx`. -/
noncomputable def step (p : Problem) (g lam : ℝ) (U1 U2 U3 : State) : ℝ :=
  p.kept U2 - lam * (p.F g U2 U3 - p.F g U1 U2)

/-- The largest wave speed of the state `U`. -/
noncomputable def speedAt (p : Problem) (g : ℝ) (U : State) : ℝ := p.speed.value (cellEnv g U)

/-- The largest speed of the three cells. The CFL number of the step is `lam * S`. -/
noncomputable def S (p : Problem) (g : ℝ) (U1 U2 U3 : State) : ℝ :=
  max (max (p.speedAt g U1) (p.speedAt g U2)) (p.speedAt g U3)

/-- **Lower bound `c`**: one step from admissible and defined data keeps the component positive whenever the CFL number
is at most `c`. -/
def LowerBound (p : Problem) (c : ℝ) : Prop :=
  ∀ (g lam : ℝ) (U1 U2 U3 : State), p.Admissible g U1 U2 U3 → p.Defined g U1 U2 U3 → 0 < lam →
    lam * p.S g U1 U2 U3 ≤ c → 0 < p.step g lam U1 U2 U3

/-- **Failing case at `c`**: there are admissible and defined data and a step with CFL number at most `c` after which
the component is negative. -/
def FailingCase (p : Problem) (c : ℝ) : Prop :=
  ∃ (g lam : ℝ) (U1 U2 U3 : State), p.Admissible g U1 U2 U3 ∧ p.Defined g U1 U2 U3 ∧ 0 < lam ∧
    lam * p.S g U1 U2 U3 ≤ c ∧ p.step g lam U1 U2 U3 < 0

end Problem
end OneStep
