/-!
# A strict reader for the C that `physverify/kernel_c.py` prints

`readStep n m base source` takes the number `n` of state variables, the number `m` of parameters, the
number `base` of the first temporary and the WHOLE text of a C file, and returns the kernel program
(`Prog`) the text means, or `none`.
Whatever it does not recognise gives `none`; it never skips anything. This file is TRUSTED: it is
our definition of what this small subset of C means (`C_READER.md` says what that relies on). It
contains no theorem. The import line is put in front by `physverify/pipeline.py`.

The accepted text, with `·` for what is read and everything else character for character:

    file       /* · */ newline, prelude, [declaration], statements, }, newline, and nothing after it
    declaration    "    double t_a, t_b;"          each name once
    statement      "    z[k] = e;" or "    t_a = e;"
    e              z[k]   par[i]   t_a   kp_ipow(e, k)   (p.0 / d.0)   (-p.0 / d.0)   (-e)
                   (e + e)   (e - e)   (e * e)   (e / e)

Variables of the program: `z[k]` is `k`, `par[i]` is `n + i`, and the temporaries are `base`,
`base + 1`, ... in the order in which they are first assigned. `n + m ≤ base` is checked here (else
`none`), so a temporary is never the same variable as a `z[k]` or a `par[i]`.
-/

namespace PhysVerify.LagrangianToCode.CReader

/-- Everything between the header comment and the first line of the body of `step`. The loop in
`kp_ipow` is the one `RPow` describes: start at 1, multiply by `x` from the right, `n` times. -/
def prelude : String := "
#include <math.h>

static inline double kp_ipow(double x, int n) {
    double r = 1.0;
    int m = n < 0 ? -n : n;
    for (int i = 0; i < m; i++) r = r * x;
    return n < 0 ? 1.0 / r : r;
}

static inline void step(double *restrict z, const double *restrict par) {
"

/-- Only newline and printable ASCII, no backslash (line splices), no `??` (trigraphs). -/
def clean : List Char → Bool
  | [] => true
  | '?' :: '?' :: _ => false
  | c :: s => (c == '\n' || (32 ≤ c.toNat && c.toNat ≤ 126 && c != '\\')) && clean s

/-- `s` without the prefix `p`; `none` if it does not start with `p`. -/
def eat : List Char → List Char → Option (List Char)
  | [], s => some s
  | a :: p, b :: s => if a = b then eat p s else none
  | _ :: _, [] => none

/-- What follows the first `*/`. -/
def afterComment : List Char → Option (List Char)
  | [] => none
  | '*' :: '/' :: s => some s
  | _ :: s => afterComment s

/-- A decimal natural number without leading zeros. -/
def nat (s : List Char) : Option (ℕ × List Char) :=
  let d := s.takeWhile Char.isDigit
  if d = [] ∨ (d.head? = some '0' ∧ d.length ≠ 1) then none
  else some (d.foldl (fun v c => 10 * v + (c.toNat - 48)) 0, s.dropWhile Char.isDigit)

/-- `name[k]` with `k < bound`; `opening` is `name[`. -/
def index (opening : List Char) (bound : ℕ) (s : List Char) : Option (ℕ × List Char) := do
  let s ← eat opening s
  let (k, s) ← nat s
  let s ← eat [']'] s
  if k < bound then some (k, s) else none

/-- A temporary, `t_` and then letters, digits and underscores; at most 63 characters in all, the
number that C99 promises to tell apart. -/
def temporary (s : List Char) : Option (List Char × List Char) := do
  let s ← eat ['t', '_'] s
  let isWord := fun c : Char => c.isAlphanum || c == '_'
  let x := s.takeWhile isWord
  if x = [] ∨ 61 < x.length then none else some (x, s.dropWhile isWord)

/-- After an opening parenthesis: `p.0 / d.0)` or `-p.0 / d.0)`, both integers below `2^53` (so
that they are doubles), in lowest terms, `d` not 0, no `-0.0`. In C this is one rounded division of
two exact doubles, which is what `REval` says of `.lit`. -/
def literal (s : List Char) : Option (Expr × List Char) := do
  let (negative, s) := match s with
    | '-' :: s => (true, s)
    | s => (false, s)
  let (p, s) ← nat s
  let s ← eat ['.', '0', ' ', '/', ' '] s
  let (d, s) ← nat s
  let s ← eat ['.', '0', ')'] s
  let num : ℤ := if negative then -p else p
  if h : d ≠ 0 ∧ num.natAbs.Coprime d then
    if p < 2 ^ 53 ∧ d < 2 ^ 53 ∧ ¬(negative ∧ p = 0) then some (.lit ⟨num, d, h.1, h.2⟩, s)
    else none
  else none

def operator : List Char → Option ((Expr → Expr → Expr) × List Char)
  | ' ' :: '+' :: ' ' :: s => some (.add, s)
  | ' ' :: '-' :: ' ' :: s => some (.sub, s)
  | ' ' :: '*' :: ' ' :: s => some (.mul, s)
  | ' ' :: '/' :: ' ' :: s => some (.div, s)
  | _ => none

/-- One expression. `assigned`: the temporaries that have a value, in the order of their first
assignment; any other is refused. The first argument bounds the nesting depth. -/
def expr (n m base : ℕ) (assigned : List (List Char)) : ℕ → List Char → Option (Expr × List Char)
  | 0, _ => none
  | depth + 1, s =>
    (do let (k, s) ← index ['z', '['] n s
        some (.var k, s)) <|>
    (do let (i, s) ← index ['p', 'a', 'r', '['] m s
        some (.var (n + i), s)) <|>
    (do let (x, s) ← temporary s
        let i ← assigned.idxOf? x
        some (.var (base + i), s)) <|>
    (do let s ← eat ['k', 'p', '_', 'i', 'p', 'o', 'w', '('] s
        let (a, s) ← expr n m base assigned depth s
        let s ← eat [',', ' '] s
        let (k, s) ← nat s
        let s ← eat [')'] s
        if k < 2 ^ 31 then some (.powi a k, s) else none) <|>
    (do let s ← eat ['('] s
        literal s) <|>
    (do let s ← eat ['(', '-'] s
        let (a, s) ← expr n m base assigned depth s
        let s ← eat [')'] s
        some (.neg a, s)) <|>
    (do let s ← eat ['('] s
        let (a, s) ← expr n m base assigned depth s
        let (op, s) ← operator s
        let (b, s) ← expr n m base assigned depth s
        let s ← eat [')'] s
        some (op a b, s))

/-- `t_a, t_b;` and the end of the line. The first argument bounds the number of names. -/
def names : ℕ → List Char → Option (List (List Char) × List Char)
  | 0, _ => none
  | count + 1, s => do
    let (x, s) ← temporary s
    (do let s ← eat [';', '\n'] s
        some ([x], s)) <|>
    (do let s ← eat [',', ' '] s
        let (xs, s) ← names count s
        some (x :: xs, s))

/-- The left side of an assignment: the variable, and the temporaries that have a value after it. -/
def target (n base : ℕ) (declared assigned : List (List Char)) (s : List Char) :
    Option (ℕ × List (List Char) × List Char) :=
  (do let (k, s) ← index ['z', '['] n s
      some (k, assigned, s)) <|>
  (do let (x, s) ← temporary s
      if x ∉ declared then none
      else match assigned.idxOf? x with
        | some i => some (base + i, assigned, s)
        | none => some (base + assigned.length, assigned ++ [x], s))

/-- The statements up to the closing brace, which must be the end of the text. The temporaries must
have been declared in the order in which they were first assigned, and all of them assigned. The
first argument bounds the number of statements. -/
def statements (n m base : ℕ) (declared : List (List Char)) :
    ℕ → List (List Char) → List Char → Option Prog
  | 0, _, _ => none
  | count + 1, assigned, s =>
    if s = ['}', '\n'] then (if assigned = declared then some [] else none)
    else do
      let s ← eat [' ', ' ', ' ', ' '] s
      let (x, assigned', s) ← target n base declared assigned s
      let s ← eat [' ', '=', ' '] s
      let (e, s) ← expr n m base assigned s.length s
      let s ← eat [';', '\n'] s
      let rest ← statements n m base declared count assigned' s
      some ((x, e) :: rest)

/-- The whole file, as a list of characters; `fixed` is the fixed text after the comment. -/
def readChars (n m base : ℕ) (fixed s : List Char) : Option Prog := do
  if ¬ n + m ≤ base then none
  if !clean s then none
  let s ← eat ['/', '*'] s
  let s ← afterComment s
  let s ← eat fixed s
  let (declared, s) ← match eat [' ', ' ', ' ', ' ', 'd', 'o', 'u', 'b', 'l', 'e', ' '] s with
    | some s => names s.length s
    | none => some ([], s)
  if ¬ declared.Nodup then none
  statements n m base declared s.length [] s

/-- The program that the whole text of a C file means, or `none`. -/
def readStep (n m base : ℕ) (source : String) : Option Prog :=
  readChars n m base prelude.toList source.toList

end PhysVerify.LagrangianToCode.CReader
