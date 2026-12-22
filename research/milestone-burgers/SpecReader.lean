/-!
# Reading a flux out of the bytes of a multi-row spec

check_godunov.py puts this text after Godunov.lean (which has the imports) and before GodunovSpec.lean.in.

`readFluxes slug bytes` reads the whole file as JSON, finds the one entry of `schemes` with that `slug`, and parses its
`scheme.numerical_flux` and the file's `system.pde.flux`. Every function is total and answers `none` on anything it
does not accept, and it accepts less than JSON does:

* a string holds printable ASCII only and no backslash, so there are no escapes to interpret;
* a key that is looked up must occur exactly once in its object; every entry of `schemes` must have a string `slug`,
  and exactly one of them the slug asked for;
* nothing but white space may follow the top-level value.

A flux is an expression in the names it is given (`uL`, `uR`, or `u`), decimal natural numbers, `+`, binary `-`, `*`,
division by a numeral other than 0, one `^` numeral per factor, `sqrt(...)` and parentheses. `+`, `-` and `*`, `/`
associate to the left. A space separates tokens and is otherwise ignored; a space inside a name or a number therefore
splits it, and the result is rejected. Fuel only bounds the recursion: running out of it is a rejection.
-/

namespace BurgersGodunov.Spec

abbrev Bytes := List ℕ

def ascii (s : String) : Bytes := s.toList.map Char.toNat

/-- The `k` bytes of a numeral written in hexadecimal, first byte first, put before `rest`: `unpack 2 0x7b0a []` is
`[0x7b, 0x0a]`. -/
def unpack : ℕ → ℕ → Bytes → Bytes
  | 0, _, rest => rest
  | k + 1, n, rest => unpack k (n / 256) (n % 256 :: rest)

/-- Rows `(k, n)` of `k` bytes each, in the order of the file. -/
def unpackAll : List (ℕ × ℕ) → Bytes
  | [] => []
  | (k, n) :: rows => unpack k n (unpackAll rows)

/-! ## JSON -/

inductive Json where
  | str (s : Bytes)
  | num (s : Bytes)
  | word (s : Bytes)
  | arr (xs : List Json)
  | obj (kvs : List (Bytes × Json))

/-- Space, line feed, carriage return and tab. -/
def isSpace (c : ℕ) : Bool := Nat.beq c 32 || Nat.beq c 10 || Nat.beq c 13 || Nat.beq c 9

def skip : Bytes → Bytes
  | [] => []
  | c :: s => match isSpace c with
    | true => skip s
    | false => c :: s

def isDigit (c : ℕ) : Bool := Nat.ble 48 c && Nat.ble c 57

/-- The rest of a string after its opening quote. `acc` has the characters so far, last first. -/
def stringRest (acc : Bytes) : Bytes → Option (Bytes × Bytes)
  | [] => none
  | c :: s => match Nat.beq c 34 with
    | true => some (acc.reverse, s)
    | false => match Nat.beq c 92 || Nat.blt c 32 || Nat.blt 126 c with
      | true => none
      | false => stringRest (c :: acc) s

def digits1 (s : Bytes) : Option Bytes :=
  match s with
  | c :: s => if isDigit c then some (s.dropWhile isDigit) else none
  | [] => none

def exponentOk : Bytes → Bool
  | [] => true
  | c :: s =>
    (c == 101 || c == 69) &&
      digits1 (match s with | d :: t => if d == 43 || d == 45 then t else d :: t | [] => []) == some []

def fractionOk : Bytes → Bool
  | 46 :: s => match digits1 s with | some t => exponentOk t | none => false
  | s => exponentOk s

/-- JSON's numbers: optional minus, no leading zero, optional fraction and exponent. -/
def numberOk (s : Bytes) : Bool :=
  match (match s with | 45 :: t => t | t => t) with
  | 48 :: t => fractionOk t
  | t => match digits1 t with | some r => fractionOk r | none => false

/-- A number or one of `true`, `false`, `null`: everything up to a delimiter. -/
def scalar (s : Bytes) : Option (Json × Bytes) :=
  let stop : ℕ → Bool := fun c => c == 44 || c == 93 || c == 125 || c == 32 || c == 10 || c == 13 || c == 9
  let w := s.takeWhile fun c => !stop c
  let rest := s.dropWhile fun c => !stop c
  if numberOk w then some (.num w, rest)
  else if w == ascii "true" || w == ascii "false" || w == ascii "null" then some (.word w, rest)
  else none

mutual

def value : ℕ → Bytes → Option (Json × Bytes)
  | 0, _ => none
  | n + 1, s =>
    match skip s with
    | [] => none
    | c :: s =>
      if c == 34 then
        match stringRest [] s with
        | some (x, s) => some (.str x, s)
        | none => none
      else if c == 91 then
        match skip s with
        | 93 :: s => some (.arr [], s)
        | s => items n [] s
      else if c == 123 then
        match skip s with
        | 125 :: s => some (.obj [], s)
        | s => members n [] s
      else scalar (c :: s)

/-- One or more values separated by commas, then `]`. `acc` has the values so far, last first. -/
def items : ℕ → List Json → Bytes → Option (Json × Bytes)
  | 0, _, _ => none
  | n + 1, acc, s =>
    match value n s with
    | none => none
    | some (v, s) =>
      match skip s with
      | 44 :: s => items n (v :: acc) s
      | 93 :: s => some (.arr (v :: acc).reverse, s)
      | _ => none

/-- One or more `"key": value` separated by commas, then `}`. `acc` as in `items`. -/
def members : ℕ → List (Bytes × Json) → Bytes → Option (Json × Bytes)
  | 0, _, _ => none
  | n + 1, acc, s =>
    match skip s with
    | 34 :: s =>
      match stringRest [] s with
      | none => none
      | some (k, s) =>
        match skip s with
        | 58 :: s =>
          match value n s with
          | none => none
          | some (v, s) =>
            match skip s with
            | 44 :: s => members n ((k, v) :: acc) s
            | 125 :: s => some (.obj ((k, v) :: acc).reverse, s)
            | _ => none
        | _ => none
    | _ => none

end

/-- The whole input is one JSON value. The fuel is twice the length plus 2, and running out of it is a rejection. -/
def readJson (bytes : Bytes) : Option Json :=
  match value (2 * bytes.length + 2) bytes with
  | some (v, rest) => if (skip rest).isEmpty then some v else none
  | none => none

/-- The value of a key that occurs exactly once. -/
def Json.get (key : String) : Json → Option Json
  | .obj kvs => match kvs.filter fun kv => kv.1 == ascii key with
    | [kv] => some kv.2
    | _ => none
  | _ => none

def Json.string : Json → Option Bytes
  | .str s => some s
  | _ => none

/-- The one entry with this slug, in a list where every entry has one. -/
def rowOf (slug : String) : Json → Option Json
  | .arr rows =>
    match rows.mapM fun r => (r.get "slug").bind Json.string with
    | none => none
    | some slugs => match (slugs.zip rows).filter fun r => r.1 == ascii slug with
      | [r] => some r.2
      | _ => none
  | _ => none

def numericalFluxText (slug : String) (spec : Json) : Option Bytes := do
  let row ← rowOf slug (← spec.get "schemes")
  (← (← row.get "scheme").get "numerical_flux").string

def pdeFluxText (spec : Json) : Option Bytes := do
  (← (← (← spec.get "system").get "pde").get "flux").string

/-! ## Expressions -/

/-- `var i` is the name at place `i` of the list of names the parser was given. -/
inductive Expr where
  | var (i : ℕ)
  | num (n : ℕ)
  | add (a b : Expr)
  | sub (a b : Expr)
  | mul (a b : Expr)
  | divNum (a : Expr) (n : ℕ)
  | pow (a : Expr) (n : ℕ)
  | sqrt (a : Expr)
  deriving DecidableEq

/-- The real value. `√` is Mathlib's square root, which is 0 on negative numbers. -/
noncomputable def Expr.meaning (env : ℕ → ℝ) : Expr → ℝ
  | .var i => env i
  | .num n => n
  | .add a b => a.meaning env + b.meaning env
  | .sub a b => a.meaning env - b.meaning env
  | .mul a b => a.meaning env * b.meaning env
  | .divNum a n => a.meaning env / n
  | .pow a n => a.meaning env ^ n
  | .sqrt a => √(a.meaning env)

inductive Token where
  | sym (c : ℕ)
  | num (n : ℕ)
  | name (s : Bytes)

def isLetter (c : ℕ) : Bool := (Nat.ble 65 c && Nat.ble c 90) || (Nat.ble 97 c && Nat.ble c 122)

/-- Fuel is the number of bytes: every token has at least one. -/
def tokens : ℕ → Bytes → Option (List Token)
  | _, [] => some []
  | 0, _ :: _ => none
  | n + 1, c :: s =>
    if c == 32 then tokens n s
    else if isDigit c then
      (tokens n (s.dropWhile isDigit)).map
        (.num (((c :: s).takeWhile isDigit).foldl (fun v d => 10 * v + (d - 48)) 0) :: ·)
    else if isLetter c then
      (tokens n (s.dropWhile isLetter)).map (.name ((c :: s).takeWhile isLetter) :: ·)
    else (tokens n s).map (.sym c :: ·)

mutual

def sum (names : List Bytes) : ℕ → List Token → Option (Expr × List Token)
  | 0, _ => none
  | n + 1, ts => match product names n ts with
    | some (a, ts) => sumRest names n a ts
    | none => none

/-- Extend `a` by every following `+ product` and `- product`. -/
def sumRest (names : List Bytes) : ℕ → Expr → List Token → Option (Expr × List Token)
  | 0, _, _ => none
  | n + 1, a, .sym 43 :: ts => match product names n ts with
    | some (b, ts) => sumRest names n (.add a b) ts
    | none => none
  | n + 1, a, .sym 45 :: ts => match product names n ts with
    | some (b, ts) => sumRest names n (.sub a b) ts
    | none => none
  | _ + 1, a, ts => some (a, ts)

def product (names : List Bytes) : ℕ → List Token → Option (Expr × List Token)
  | 0, _ => none
  | n + 1, ts => match factor names n ts with
    | some (a, ts) => productRest names n a ts
    | none => none

/-- Extend `a` by every following `* factor` and `/ numeral`. -/
def productRest (names : List Bytes) : ℕ → Expr → List Token → Option (Expr × List Token)
  | 0, _, _ => none
  | n + 1, a, .sym 42 :: ts => match factor names n ts with
    | some (b, ts) => productRest names n (.mul a b) ts
    | none => none
  | n + 1, a, .sym 47 :: .num (d + 1) :: ts => productRest names n (.divNum a (d + 1)) ts
  | _ + 1, a, ts => some (a, ts)

/-- An atom with at most one `^ numeral`. -/
def factor (names : List Bytes) : ℕ → List Token → Option (Expr × List Token)
  | 0, _ => none
  | n + 1, ts => match atom names n ts with
    | some (a, .sym 94 :: .num k :: ts) => some (.pow a k, ts)
    | r => r

def atom (names : List Bytes) : ℕ → List Token → Option (Expr × List Token)
  | 0, _ => none
  | _ + 1, .num k :: ts => some (.num k, ts)
  | n + 1, .sym 40 :: ts => match sum names n ts with
    | some (a, .sym 41 :: ts) => some (a, ts)
    | _ => none
  | n + 1, .name w :: ts =>
    if w == ascii "sqrt" then
      match ts with
      | .sym 40 :: ts => match sum names n ts with
        | some (a, .sym 41 :: ts) => some (.sqrt a, ts)
        | _ => none
      | _ => none
    else if names.contains w then some (.var (names.idxOf w), ts) else none
  | _ + 1, _ => none

end

/-- The whole text is one expression in `names`. An operator the parser stops at is left over, so it is rejected. -/
def parse (names : List String) (text : Bytes) : Option Expr :=
  match tokens text.length text with
  | none => none
  | some ts => match sum (names.map ascii) (8 * ts.length + 8) ts with
    | some (a, []) => some a
    | _ => none

/-- The numerical flux of the row `slug`, in `uL` (place 0) and `uR` (place 1), and the flux of the PDE, in `u`
(place 0). -/
def readFluxes (slug : String) (bytes : Bytes) : Option (Expr × Expr) := do
  let spec ← readJson bytes
  let G ← parse ["uL", "uR"] (← numericalFluxText slug spec)
  let f ← parse ["u"] (← pdeFluxText spec)
  some (G, f)

/-- A numerical flux as a function of its left and right state. -/
noncomputable def Expr.flux (t : Expr) (uL uR : ℝ) : ℝ := t.meaning fun i => if i = 0 then uL else uR

/-! ## Controls: small inputs with known answers -/

section Controls

private def file (rows : Bytes) : Bytes :=
  ascii "{\"system\": {\"pde\": {\"flux\": \"u^2/2\"}},\n \"schemes\": [" ++ rows ++ ascii "]}\n"

private def row (slug flux : String) : Bytes :=
  ascii "{\"slug\": \"" ++ ascii slug ++ ascii "\", \"n\": [-0.5e+1, 0, true, {}], \"scheme\": {\"numerical_flux\": \"" ++
    ascii flux ++ ascii "\"}}"

private def reads (bytes : Bytes) : Option Expr := (readFluxes "godunov" bytes).map Prod.fst

-- the row is found by its slug, not by its place, and other rows and texts that mention it do not matter
example : reads (file (row "godunov-max-form" "uR" ++ ascii ", " ++ row "godunov" "uL")) = some (.var 0) := by decide +kernel
example : (readFluxes "godunov" (file (row "godunov" "uL"))).map Prod.snd = some (.divNum (.pow (.var 0) 2) 2) := by
  decide +kernel
example : unpackAll [(2, 0x007b), (1, 0x0a)] = [0, 123, 10] := by decide +kernel
-- missing slug, duplicate slug, an entry without a slug, a duplicate key
example : reads (file (row "godunov-max-form" "uL")) = none := by decide +kernel
example : reads (file (row "godunov" "uL" ++ ascii "," ++ row "godunov" "uL")) = none := by decide +kernel
example : reads (file (row "godunov" "uL" ++ ascii ", {}")) = none := by decide +kernel
example : reads (file (ascii "{\"slug\": \"godunov\", \"slug\": \"x\", \"scheme\": {\"numerical_flux\": \"uL\"}}")) = none := by
  decide +kernel
-- malformed JSON: truncated, trailing text, trailing comma, a leading zero, an escape
example : reads ((file (row "godunov" "uL")).dropLast.dropLast) = none := by decide +kernel
example : reads (file (row "godunov" "uL") ++ ascii "x") = none := by decide +kernel
example : reads (file (row "godunov" "uL" ++ ascii ",")) = none := by decide +kernel
example : reads (file (row "godunov" "uL" ++ ascii ", {\"slug\": \"a\", \"n\": 01}")) = none := by decide +kernel
example : reads (file (row "godunov" "uL" ++ ascii ", {\"slug\": \"\\u0061\"}")) = none := by decide +kernel
-- expressions: left association, precedence, spaces
example : parse ["uL", "uR"] (ascii "uL - uR-1") = some (.sub (.sub (.var 0) (.var 1)) (.num 1)) := by decide +kernel
example : parse ["uL", "uR"] (ascii "uL + uR * 12^2/2") =
    some (.add (.var 0) (.divNum (.mul (.var 1) (.pow (.num 12) 2)) 2)) := by decide +kernel
example : ["-uL", "uL/0", "uL/uR", "uL^2^2", "u L", "1 2", "uL)", "(uL", "sqrt uL", "u", "uL + ", "uL # uR", ""].all
    (fun s => (parse ["uL", "uR"] (ascii s)).isNone) = true := by decide +kernel

end Controls

end BurgersGodunov.Spec
