/- Append to Grammar.lean. All input and residuals are lists of characters. -/
namespace NumSpec.Text

namespace Parser

abbrev Reader (k : Category) := List Char → Option (Tree k × List Char)

/-- Pass the smaller-depth expression reader into each precedence level. -/
def atom (inner : Reader .expr) : Reader .atom
  | 'u' :: 'L' :: rest => some (.left, rest)
  | 'u' :: 'R' :: rest => some (.right, rest)
  | '(' :: rest => do
    let (x, ')' :: tail) ← inner rest | none
    return (.paren x, tail)
  | 'a' :: 'b' :: 's' :: '(' :: rest => do
    let (x, ')' :: tail) ← inner rest | none
    return (.abs x, tail)
  | 'm' :: 'a' :: 'x' :: '(' :: rest => do
    let (x, ',' :: more) ← inner rest | none
    let (y, ')' :: tail) ← inner more | none
    return (.max x y, tail)
  | _ => none

def power (inner : Reader .expr) (s : List Char) : Option (Tree .power × List Char) := do
  let (x, rest) ← atom inner s
  match rest with
  | '^' :: '2' :: tail => return (.square x, tail)
  | _ => return (.ofAtom x, rest)

def termTail (inner : Reader .expr) : ℕ → Tree .term → Reader .term
  | 0, _, _ => none
  | n + 1, x, '*' :: rest => do
    let (y, tail) ← power inner rest
    termTail inner n (.mul x y) tail
  | n + 1, x, '/' :: c :: rest =>
    let d := c.toNat - '0'.toNat
    if h : 1 ≤ d ∧ d ≤ 9 then termTail inner n (.div x ⟨d, h⟩) rest else none
  | _ + 1, x, rest => some (x, rest)

def term (inner : Reader .expr) (s : List Char) : Option (Tree .term × List Char) := do
  let (x, rest) ← power inner s
  termTail inner (rest.length + 1) (.ofPower x) rest

def exprTail (inner : Reader .expr) : ℕ → Tree .expr → Reader .expr
  | 0, _, _ => none
  | n + 1, x, '+' :: rest => do
    let (y, tail) ← term inner rest
    exprTail inner n (.add x y) tail
  | n + 1, x, '-' :: rest => do
    let (y, tail) ← term inner rest
    exprTail inner n (.sub x y) tail
  | _ + 1, x, rest => some (x, rest)

def expr : ℕ → Reader .expr
  | 0, _ => none
  | n + 1, s => do
    let (x, rest) ← term (expr n) s
    exprTail (expr n) (rest.length + 1) (.ofTerm x) rest

end Parser

/-- Reject residual input. Reconstruct the whole derivation's spelling
independently of how the reader advanced through the source. -/
def parse (raw : List Char) : Option (Tree .expr) :=
  match Parser.expr (raw.length + 1) raw with
  | some (t, []) => if t.spell = raw then some t else none
  | _ => none

theorem parse_spell {raw : List Char} {t : Tree .expr} (h : parse raw = some t) :
    t.spell = raw := by
  unfold parse at h
  split at h
  · split at h <;> simp_all
  · contradiction

def translate (raw : List Char) : Option Flux := (parse raw).map Tree.compile

/-- A successful translation exhibits the actual parse, with its full
spelling, the exact output tree and a pointwise real semantics theorem. -/
theorem sound {raw : List Char} {f : Flux} (h : translate raw = some f) :
    ∃ t : Tree .expr, parse raw = some t ∧ t.spell = raw ∧ t.compile = f ∧
      ∀ p q : ℝ, eval p q f = Tree.meaning p q t := by
  unfold translate at h
  cases ht : parse raw with
  | none => simp [ht] at h
  | some t =>
    simp [ht] at h
    subst f
    exact ⟨t, rfl, parse_spell ht, rfl, t.correct⟩

#print axioms Tree.correct
#print axioms parse_spell
#print axioms sound

end NumSpec.Text
