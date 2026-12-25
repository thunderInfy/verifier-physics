/-!
# A strict reader for C with bounded loops, as `physverify/chain_c.py` prints it

`readLoops nz m source` takes the number `nz` of state variables, the number `m` of parameters and the WHOLE text of a C
file, and returns the kernel program (`Prog`) the text means, or `none`. Whatever it does not recognise gives `none`; it
never skips anything. It is `parse`, which returns a small tree with the loops kept, and then `unroll`, which says what the
tree means. Both are TRUSTED: they are our definition of what this subset of C means (`C_LOOP_READER.md`). No theorem here.
Characters, numbers, literals, operators and the fixed text before the body of `step` are those of `CReader.lean`.

The accepted text after that fixed text, with `A`, `B`, `J`, `k`, `N` for decimal numbers:

    declaration    "    double t_a[N], t_b[N];"                        one line, each name once
    statement      "    x[I] = e;"   or   "    for (int i = A; i < B; i++) x[I] = e;"
    rounds         "    for (int j = 0; j < J; j++) {", statements with 4 more spaces, "    }"      not nested, J ≥ 1
    x              z   t_a   (and par, which is only read)
    I              k,  and in a loop over i also  i   i + k   i - k   with k ≥ 1
    e              x[I]   (p.0 / d.0)   (-p.0 / d.0)   (-e)   (e + e)   (e - e)   (e * e)   (e / e)

Variables of the program: `z[k]` is `k`, `par[k]` is `nz + k`, then the cells of the local arrays, one array after another in
the order of their declaration.
-/

namespace PhysVerify.LagrangianToCode.CLoopReader

open CReader (prelude clean eat afterComment nat temporary literal operator)

/-! ### The tree and its meaning -/

/-- `for k in 0 .. count-1: variable target + k := body at k`. In `body`, `.var (2 * v)` stands for the variable `v`, and
`.var (2 * v + 1)` for the variable `v + k`. A loop `i = A .. B-1` is stored with `k = i - A`. A statement without a loop has
`count = 1` and only even numbers. -/
structure Assign where
  count : ℕ
  target : ℕ
  body : Expr

inductive Item
  | assign (a : Assign)
  | rounds (J : ℕ) (body : List Assign)

/-- The body of a loop at `k`: only the variables change. -/
def place (k : ℕ) : Expr → Expr
  | .var x => .var (if x % 2 = 0 then x / 2 else x / 2 + k)
  | .neg a => .neg (place k a)
  | .add a b => .add (place k a) (place k b)
  | .sub a b => .sub (place k a) (place k b)
  | .mul a b => .mul (place k a) (place k b)
  | .div a b => .div (place k a) (place k b)
  | .powi a n => .powi (place k a) n
  | .sqrt a => .sqrt (place k a)
  | .rpow a q => .rpow (place k a) q
  | .app f a => .app f (place k a)
  | .lit q => .lit q
  | .pi => .pi

def Assign.unroll (a : Assign) : Prog := (List.range a.count).map fun k => (a.target + k, place k a.body)

def Item.unroll : Item → Prog
  | .assign a => a.unroll
  | .rounds J body => (List.replicate J (body.flatMap Assign.unroll)).flatten

/-- The meaning of a tree: its statements in the order in which C executes them. -/
def unroll (tree : List Item) : Prog := tree.flatMap Item.unroll

/-! ### Arrays and indices -/

/-- An array: its first variable, its number of cells, and how many cells from the first on have a value (`full`). Reading a
local cell that has no value is indeterminate in C, while a program would find some number there. -/
structure Arr where
  name : List Char
  start : ℕ
  size : ℕ
  full : ℕ

/-- `z`, `par` or `t_` with letters, digits and underscores. -/
def arrayName (s : List Char) : Option (List Char × List Char) :=
  (do let s ← eat ['z'] s
      some (['z'], s)) <|>
  (do let s ← eat ['p', 'a', 'r'] s
      some (['p', 'a', 'r'], s)) <|>
  (do let (x, s) ← temporary s
      some ('t' :: '_' :: x, s))

/-- An index, with the range `[A, B)` of `i` if there is a loop: whether it moves with `i`, and `lo`, `hi` such that the loop
uses exactly the cells `[lo, hi)`. `i - k` needs `k ≤ A`, so no index is negative. -/
def index (range : Option (ℕ × ℕ)) (s : List Char) : Option (Bool × ℕ × ℕ × List Char) :=
  match range, s with
  | some (A, B), 'i' :: ' ' :: '+' :: ' ' :: s => do
    let (k, s) ← nat s
    if k = 0 then none else some (true, A + k, B + k, s)
  | some (A, B), 'i' :: ' ' :: '-' :: ' ' :: s => do
    let (k, s) ← nat s
    if k = 0 ∨ A < k then none else some (true, A - k, B - k, s)
  | some (A, B), 'i' :: s => some (true, A, B, s)
  | _, s => do
    let (k, s) ← nat s
    some (false, k, k + 1, s)

/-- `x[I]` for one of the arrays. The caller compares `hi` with the size of the array or with its `full`. -/
def cell (arrays : List Arr) (range : Option (ℕ × ℕ)) (s : List Char) :
    Option (Arr × Bool × ℕ × ℕ × List Char) := do
  let (x, s) ← arrayName s
  let A ← arrays.find? fun A => A.name == x
  let s ← eat ['['] s
  let (moves, lo, hi, s) ← index range s
  let s ← eat [']'] s
  some (A, moves, lo, hi, s)

/-! ### Expressions and statements -/

/-- One expression. Every cell it reads must have had its value BEFORE the loop. The first argument bounds the depth. -/
def expr (arrays : List Arr) (range : Option (ℕ × ℕ)) : ℕ → List Char → Option (Expr × List Char)
  | 0, _ => none
  | depth + 1, s =>
    (do let (A, moves, lo, hi, s) ← cell arrays range s
        if hi ≤ A.full then some (.var (2 * (A.start + lo) + moves.toNat), s) else none) <|>
    (do let s ← eat ['('] s
        literal s) <|>
    (do let s ← eat ['(', '-'] s
        let (a, s) ← expr arrays range depth s
        let s ← eat [')'] s
        some (.neg a, s)) <|>
    (do let s ← eat ['('] s
        let (a, s) ← expr arrays range depth s
        let (op, s) ← operator s
        let (b, s) ← expr arrays range depth s
        let s ← eat [')'] s
        some (op a b, s))

/-- `for (int c = A; c < B; c++) ` with `A ≤ B < 2^31`, for the counter `c`. -/
def header (c : Char) (s : List Char) : Option (ℕ × ℕ × List Char) := do
  let s ← eat ['f', 'o', 'r', ' ', '(', 'i', 'n', 't', ' ', c, ' ', '=', ' '] s
  let (A, s) ← nat s
  let s ← eat [';', ' ', c, ' ', '<', ' '] s
  let (B, s) ← nat s
  let s ← eat [';', ' ', c, '+', '+', ')', ' '] s
  if A ≤ B ∧ B < 2 ^ 31 then some (A, B, s) else none

/-- One statement, after its indentation, and the arrays after it. The cells `[lo, hi)` it writes are in the array and leave no
gap after the cells that have a value. In a loop the cell written moves with `i`. `par` is not written. -/
def assign (arrays : List Arr) (s : List Char) : Option (Assign × List Arr × List Char) := do
  let (range, s) := match header 'i' s with
    | some (A, B, s) => (some (A, B), s)
    | none => (none, s)
  let (A, moves, lo, hi, s) ← cell arrays range s
  if A.name = ['p', 'a', 'r'] ∨ moves ≠ range.isSome ∨ A.full < lo ∨ A.size < hi then none
  let s ← eat [' ', '=', ' '] s
  let (e, s) ← expr arrays range s.length s
  let s ← eat [';', '\n'] s
  let after := arrays.map fun B => if B.name = A.name then { B with full := max B.full hi } else B
  some (⟨hi - lo, A.start + lo, e⟩, after, s)

/-- The statements of the rounds loop, up to the first line that has not its 8 spaces. The first argument bounds their number.
One pass is enough for all rounds: `full` never gets smaller, and a statement that is accepted for some values of `full` is
accepted for larger ones. So what passes in the first round passes in each later one, with the same tree. As `J ≥ 1`, the
values of `full` after one round hold after the loop. -/
def block : ℕ → List Arr → List Char → Option (List Assign × List Arr × List Char)
  | 0, _, _ => none
  | count + 1, arrays, s =>
    match eat [' ', ' ', ' ', ' ', ' ', ' ', ' ', ' '] s with
    | none => some ([], arrays, s)
    | some s => do
      let (a, arrays, s) ← assign arrays s
      let (rest, arrays, s) ← block count arrays s
      some (a :: rest, arrays, s)

/-- Everything up to the closing brace, which must be the end of the text. Every cell must have got a value by then. The first
argument bounds the number of items. -/
def items : ℕ → List Arr → List Char → Option (List Item)
  | 0, _, _ => none
  | count + 1, arrays, s =>
    if s = ['}', '\n'] then (if arrays.all fun A => A.full == A.size then some [] else none)
    else do
      let s ← eat [' ', ' ', ' ', ' '] s
      match header 'j' s with
      | some (A, J, s) =>
        let s ← eat ['{', '\n'] s
        let (body, arrays, s) ← block s.length arrays s
        let s ← eat [' ', ' ', ' ', ' ', '}', '\n'] s
        if A ≠ 0 ∨ J = 0 ∨ body.isEmpty then none
        let rest ← items count arrays s
        some (.rounds J body :: rest)
      | none =>
        let (a, arrays, s) ← assign arrays s
        let rest ← items count arrays s
        some (.assign a :: rest)

/-- `t_a[N], t_b[N];` and the end of the line; `start` is the first variable of the next array, and `1 ≤ N < 2^31`. The first
argument bounds the number of arrays. -/
def declared : ℕ → ℕ → List Char → Option (List Arr × List Char)
  | 0, _, _ => none
  | count + 1, start, s => do
    let (x, s) ← temporary s
    let s ← eat ['['] s
    let (N, s) ← nat s
    let s ← eat [']'] s
    if N = 0 ∨ 2 ^ 31 ≤ N then none
    let A : Arr := ⟨'t' :: '_' :: x, start, N, 0⟩
    (do let s ← eat [';', '\n'] s
        some ([A], s)) <|>
    (do let s ← eat [',', ' '] s
        let (rest, s) ← declared count (start + N) s
        some (A :: rest, s))

/-- The whole file, as a list of characters; `fixed` is the fixed text after the comment. -/
def parse (nz m : ℕ) (fixed s : List Char) : Option (List Item) := do
  if 2 ^ 31 ≤ nz ∨ 2 ^ 31 ≤ m ∨ !clean s then none
  let s ← eat ['/', '*'] s
  let s ← afterComment s
  let s ← eat fixed s
  let s ← eat [' ', ' ', ' ', ' ', 'd', 'o', 'u', 'b', 'l', 'e', ' '] s
  let (locals, s) ← declared s.length (nz + m) s
  if ¬ (locals.map Arr.name).Nodup then none
  items s.length (⟨['z'], 0, nz, nz⟩ :: ⟨['p', 'a', 'r'], nz, m, m⟩ :: locals) s

/-- The program that the whole text of a C file means, or `none`. -/
def readLoops (nz m : ℕ) (source : String) : Option Prog :=
  (parse nz m prelude.toList source.toList).map unroll

end PhysVerify.LagrangianToCode.CLoopReader
