import SpecReader
import Solver
import Lean.Elab.Deriving.ToExpr

/-!
# From the bytes of a Burgers spec to its sharp monotone CFL radius

Two modules come in unchanged (check.py builds them): `SpecReader` is research/milestone-burgers/SpecReader.lean, which
reads JSON and formulas and gives a formula its real value (`Expr.meaning`), and `Solver` is the program of
research/numspec-semantics/discover (`Discover.burgers`) with its proofs, on its own type `NumSpec.Flux`.

To know what `sound` says, read the section "The statement", the reader below it, and `Expr.meaning`. `Flux` is not in
the statement: it is used between the reader and the solver only, and `toFlux_meaning` proves that nothing is lost there.

The accepted syntax is closed, and is listed in RESULTS.md. The last two spellings added are `**` for `^`, and `max` and
`min` of three or more, which are folded from the left: `max(a,b,c)` is the tree of `max(max(a,b),c)`.
-/

set_option maxRecDepth 4096

namespace SpecToBound
open BurgersGodunov.Spec

/-! ## The statement -/

/-- Three neighbouring cell values: left, centre, right. -/
abbrev Cells := ℝ × ℝ × ℝ

/-- One step in the centre cell at the step ratio `lam = dt/dx`, for a two-point numerical flux `F`. -/
def update (F : ℝ → ℝ → ℝ) (lam : ℝ) (u : Cells) : ℝ := u.2.1 - lam * (F u.2.1 u.2.2 - F u.1 u.2.1)

/-- The CFL condition of Burgers' equation with the number `c`: `lam |u| ≤ c` in all three cells. -/
def Box (lam c : ℝ) (u : Cells) : Prop := lam * |u.1| ≤ c ∧ lam * |u.2.1| ≤ c ∧ lam * |u.2.2| ≤ c

/-- `u ≤ v` in all three cells. -/
def Below (u v : Cells) : Prop := u.1 ≤ v.1 ∧ u.2.1 ≤ v.2.1 ∧ u.2.2 ≤ v.2.2

/-- The step is monotone at the CFL number `c` and the step ratio `lam`. -/
def MonotoneAt (F : ℝ → ℝ → ℝ) (c lam : ℝ) : Prop :=
  ∀ u v : Cells, Box lam c u → Box lam c v → Below u v → update F lam u ≤ update F lam v

/-- `R` is the sharp monotone CFL radius of `F`. At `c = 0` the box holds only the zero state, so `R = 0` says that
the step is monotone at no positive CFL number. -/
structure SharpRadius (F : ℝ → ℝ → ℝ) (R : ℚ) : Prop where
  bounds : 0 ≤ R ∧ R ≤ 1
  exactly : ∀ c lam : ℝ, 0 ≤ c → 0 < lam → (MonotoneAt F c lam ↔ c ≤ R)
  fails : ∀ c lam : ℝ, (R : ℝ) < c → 0 < lam →
    ∃ u v : Cells, Below u v ∧ Box lam c u ∧ Box lam c v ∧ update F lam v < update F lam u

/-! ## Formulas

A formula goes to the parser of `SpecReader` first. Only a text it refuses goes to the parser below, which also knows
`max` and `min` of two or more, `abs`, a minus sign at the start of a sum, `**` for `^`, finite decimals and constant
divisors, and says why it refuses the rest. -/

/-- Why a file gets no radius. A name, a key or a function is given by its bytes. -/
inductive Reason where
  | json
  | field (key : Bytes)
  | row (slug : Bytes)
  | extraKey (key : Bytes)
  | syntax
  | tooLong
  | exponentNotation
  | unknownName (name : Bytes)
  | unknownFunction (name : Bytes)
  | divisionByZero
  | divisionByFormula
  | bareSqrt
  | power (n : ℕ)
  | pdeUndecided
  deriving DecidableEq, Repr, Lean.ToExpr

/-- The file could not be read, as opposed to: it was read and asks for something we do not handle. -/
def Reason.unreadable : Reason → Bool
  | .json | .field _ | .row _ | .syntax | .tooLong => true
  | _ => false

/-- `|a|` as `√(a^2)`, the form the specs use. -/
def absE (a : Expr) : Expr := .sqrt (.pow a 2)
/-- `max a b` as `(a + b + √((a-b)^2))/2`. -/
def maxE (a b : Expr) : Expr := .divNum (.add (.add a b) (absE (.sub a b))) 2
/-- `min a b` as `(a + b - √((a-b)^2))/2`. -/
def minE (a b : Expr) : Expr := .divNum (.sub (.add a b) (absE (.sub a b))) 2
/-- `-a` as `0 - a`. -/
def negE (a : Expr) : Expr := .sub (.num 0) a

theorem absE_meaning (env : ℕ → ℝ) (a : Expr) : (absE a).meaning env = |a.meaning env| := by
  simp only [absE, Expr.meaning, Real.sqrt_sq_eq_abs]

theorem maxE_meaning (env : ℕ → ℝ) (a b : Expr) :
    (maxE a b).meaning env = max (a.meaning env) (b.meaning env) := by
  simp only [maxE, Expr.meaning, absE_meaning]
  rcases le_total (a.meaning env) (b.meaning env) with h | h
  · rw [max_eq_right h, abs_of_nonpos (sub_nonpos.mpr h)]; push_cast; ring
  · rw [max_eq_left h, abs_of_nonneg (sub_nonneg.mpr h)]; push_cast; ring

theorem minE_meaning (env : ℕ → ℝ) (a b : Expr) :
    (minE a b).meaning env = min (a.meaning env) (b.meaning env) := by
  simp only [minE, Expr.meaning, absE_meaning]
  rcases le_total (a.meaning env) (b.meaning env) with h | h
  · rw [min_eq_left h, abs_of_nonpos (sub_nonpos.mpr h)]; push_cast; ring
  · rw [min_eq_right h, abs_of_nonneg (sub_nonneg.mpr h)]; push_cast; ring

theorem negE_meaning (env : ℕ → ℝ) (a : Expr) : (negE a).meaning env = -a.meaning env := by
  simp [negE, Expr.meaning]

/-! ### Numbers

`tokens` of `SpecReader` gives `0.05` and `0.5` the same tokens, so the second parser has its own, made from the bytes. -/

/-- A piece of a formula. `dec m k` is the decimal `m / 10^k`, with `k` digits after the point. `sci` is a number with an
exponent, as `1e-3`, which we do not read. -/
inductive Lexeme where
  | sym (c : ℕ)
  | num (n : ℕ)
  | dec (m k : ℕ)
  | sci
  | name (s : Bytes)
  deriving DecidableEq

/-- The value of a row of digits. -/
def numeral (ds : Bytes) : ℕ := ds.foldl (fun v d => 10 * v + (d - 48)) 0

/-- Does the text go on with an exponent, as `e5`, `E+5` or `e-5`? -/
def exponentAt : Bytes → Bool
  | c :: d :: s => (c == 101 || c == 69) && (isDigit d || ((d == 43 || d == 45) && s.head?.any isDigit))
  | _ => false

/-- The number at the start of the text, and the text after it: `12`, `1.2`, `1.` or `.2`, without a space inside. -/
def number (s : Bytes) : Lexeme × Bytes :=
  let whole := s.takeWhile isDigit
  match s.dropWhile isDigit with
  | 46 :: r =>
    let part := r.takeWhile isDigit
    let rest := r.dropWhile isDigit
    (if exponentAt rest then .sci else .dec (numeral (whole ++ part)) part.length, rest)
  | rest => (if exponentAt rest then .sci else .num (numeral whole), rest)

/-- As `tokens`, but for the numbers and `**`, which is `^` (without a space inside). The first argument bounds the number
of steps. -/
def lexemes : ℕ → Bytes → Option (List Lexeme)
  | _, [] => some []
  | 0, _ :: _ => none
  | n + 1, c :: s =>
    if c == 32 then lexemes n s
    else if isDigit c || (c == 46 && s.head?.any isDigit) then
      (lexemes n (number (c :: s)).2).map ((number (c :: s)).1 :: ·)
    else if isLetter c then
      (lexemes n (s.dropWhile isLetter)).map (.name ((c :: s).takeWhile isLetter) :: ·)
    else if c == 42 && s.head? == some 42 then (lexemes n s.tail).map (.sym 94 :: ·)
    else (lexemes n s).map (.sym c :: ·)

/-- The decimal `m / 10^k`. -/
def decE (m k : ℕ) : Expr := .divNum (.num m) (10 ^ k)

theorem decE_meaning (env : ℕ → ℝ) (m k : ℕ) : (decE m k).meaning env = m / 10 ^ k := by
  simp [decE, Expr.meaning]

/-- The digits before and after the point, read as one number, are `whole + part / 10^k`. -/
theorem numeral_append (whole part : Bytes) :
    numeral (whole ++ part) = numeral whole * 10 ^ part.length + numeral part := by
  have key : ∀ (l : Bytes) (v : ℕ), l.foldl (fun v d => 10 * v + (d - 48)) v = v * 10 ^ l.length + numeral l := by
    intro l
    induction l with
    | nil => intro v; simp [numeral]
    | cons d l ih =>
      intro v
      rw [numeral, List.foldl_cons, List.foldl_cons, ih, ih (10 * 0 + (d - 48)), List.length_cons]
      ring
  rw [numeral, List.foldl_append, key]
  rfl

/-- `whole.part` is read as `whole + part / 10^k`, where `k` counts the digits in `part`. -/
theorem decimal_meaning (env : ℕ → ℝ) (whole part : Bytes) :
    (decE (numeral (whole ++ part)) part.length).meaning env =
      numeral whole + (numeral part : ℝ) / 10 ^ part.length := by
  rw [decE_meaning, numeral_append]
  push_cast
  field_simp

/-- The value of a formula without a variable. None if it divides by zero, so that no caller can drop such a formula. The
bound on the power is that of physverify/limits.py. -/
def constant : Expr → Option ℚ
  | .num n => some n
  | .add a b => do some ((← constant a) + (← constant b))
  | .sub a b => do some ((← constant a) - (← constant b))
  | .mul a b => do some ((← constant a) * (← constant b))
  | .divNum a n => if n = 0 then none else do some ((← constant a) / n)
  | .pow a n => if n ≤ 32 then do some ((← constant a) ^ n) else none
  | _ => none

theorem constant_meaning (env : ℕ → ℝ) {e : Expr} {q : ℚ} (h : constant e = some q) : e.meaning env = q := by
  induction e generalizing q with
  | num n => cases h; simp [Expr.meaning]
  | add a b ha hb | sub a b ha hb | mul a b ha hb =>
    simp only [constant, Option.bind_eq_bind, Option.bind_eq_some_iff, Option.some.injEq] at h
    obtain ⟨x, hx, y, hy, rfl⟩ := h
    simp [Expr.meaning, ha hx, hb hy]
  | divNum a n ha =>
    simp only [constant] at h
    split at h
    · cases h
    simp only [Option.bind_eq_bind, Option.bind_eq_some_iff, Option.some.injEq] at h
    obtain ⟨x, hx, rfl⟩ := h
    simp [Expr.meaning, ha hx]
  | pow a n ha =>
    simp only [constant] at h
    split at h
    · simp only [Option.bind_eq_bind, Option.bind_eq_some_iff, Option.some.injEq] at h
      obtain ⟨x, hx, rfl⟩ := h
      simp [Expr.meaning, ha hx]
    · cases h
  | var | sqrt => simp [constant] at h

/-- `a / q`. For a natural number `q` it is `divNum a q`; for `q = -n/d` it is `0 - d a / n`. -/
def divE (a : Expr) (q : ℚ) : Expr :=
  let b := .divNum (if q.den = 1 then a else .mul (.num q.den) a) q.num.natAbs
  if q < 0 then negE b else b

theorem divE_meaning (env : ℕ → ℝ) (a : Expr) (q : ℚ) : (divE a q).meaning env = a.meaning env / q := by
  have hd : (q.den : ℝ) ≠ 0 := Nat.cast_ne_zero.mpr q.den_nz
  have hb : (if q.den = 1 then a else .mul (.num q.den) a).meaning env = q.den * a.meaning env := by
    split_ifs with h <;> simp [Expr.meaning, h]
  have hn : ((q.num.natAbs : ℕ) : ℝ) = |(q.num : ℝ)| := by rw [Nat.cast_natAbs, Int.cast_abs]
  have hq : a.meaning env / (q : ℝ) = q.den * a.meaning env / q.num := by
    rw [Rat.cast_def q, div_div_eq_mul_div, mul_comm]
  rw [hq]
  rcases lt_or_ge q 0 with h | h
  · have hs : (q.num : ℝ) < 0 := Int.cast_lt_zero.mpr (Rat.num_neg.mpr h)
    simp only [divE, if_pos h, negE_meaning, Expr.meaning, hb, hn, abs_of_neg hs, div_neg, neg_neg]
  · have hs : (0 : ℝ) ≤ q.num := Int.cast_nonneg (Rat.num_nonneg.mpr h)
    simp only [divE, if_neg (not_lt.mpr h), Expr.meaning, hb, hn, abs_of_nonneg hs]

/-- The divisor lemma: what the parser builds for `a / d` with a constant `d` means the quotient. -/
theorem divE_constant (env : ℕ → ℝ) (a : Expr) {d : Expr} {q : ℚ} (h : constant d = some q) :
    (divE a q).meaning env = a.meaning env / d.meaning env := by
  rw [divE_meaning, constant_meaning env h]

mutual

/-- A leading minus belongs to the first product, so `-x^2` is `-(x^2)`. -/
def wsum (names : List Bytes) : ℕ → List Lexeme → Except Reason (Expr × List Lexeme)
  | 0, _ => .error .tooLong
  | n + 1, .sym 45 :: ts => match wproduct names n ts with
    | .ok (a, ts) => wsumRest names n (negE a) ts
    | .error e => .error e
  | n + 1, ts => match wproduct names n ts with
    | .ok (a, ts) => wsumRest names n a ts
    | .error e => .error e

def wsumRest (names : List Bytes) : ℕ → Expr → List Lexeme → Except Reason (Expr × List Lexeme)
  | 0, _, _ => .error .tooLong
  | n + 1, a, .sym 43 :: ts => match wproduct names n ts with
    | .ok (b, ts) => wsumRest names n (.add a b) ts
    | .error e => .error e
  | n + 1, a, .sym 45 :: ts => match wproduct names n ts with
    | .ok (b, ts) => wsumRest names n (.sub a b) ts
    | .error e => .error e
  | _ + 1, a, ts => .ok (a, ts)

def wproduct (names : List Bytes) : ℕ → List Lexeme → Except Reason (Expr × List Lexeme)
  | 0, _ => .error .tooLong
  | n + 1, ts => match wfactor names n ts with
    | .ok (a, ts) => wproductRest names n a ts
    | .error e => .error e

/-- `/` takes one factor, as in Python: `a/2^2` is `a/(2^2)`, and `a/2*b` is `(a/2)*b`. The factor must be a constant other
than 0. -/
def wproductRest (names : List Bytes) : ℕ → Expr → List Lexeme → Except Reason (Expr × List Lexeme)
  | 0, _, _ => .error .tooLong
  | n + 1, a, .sym 42 :: ts => match wfactor names n ts with
    | .ok (b, ts) => wproductRest names n (.mul a b) ts
    | .error e => .error e
  | n + 1, a, .sym 47 :: ts => match wfactor names n ts with
    | .ok (d, ts) => match constant d with
      | some q => if q = 0 then .error .divisionByZero else wproductRest names n (divE a q) ts
      | none => .error .divisionByFormula
    | .error e => .error e
  | _ + 1, a, ts => .ok (a, ts)

/-- An exponent is a numeral without a point. -/
def wfactor (names : List Bytes) : ℕ → List Lexeme → Except Reason (Expr × List Lexeme)
  | 0, _ => .error .tooLong
  | n + 1, ts => match watom names n ts with
    | .ok (a, .sym 94 :: .num k :: ts) => .ok (.pow a k, ts)
    | r => r

def watom (names : List Bytes) : ℕ → List Lexeme → Except Reason (Expr × List Lexeme)
  | 0, _ => .error .tooLong
  | _ + 1, .num k :: ts => .ok (.num k, ts)
  | _ + 1, .dec m k :: ts => .ok (decE m k, ts)
  | _ + 1, .sci :: _ => .error .exponentNotation
  | n + 1, .sym 40 :: ts => match wsum names n ts with
    | .ok (a, .sym 41 :: ts) => .ok (a, ts)
    | .ok _ => .error .syntax
    | .error e => .error e
  | n + 1, .name w :: .sym 40 :: ts =>
    if w == ascii "sqrt" || w == ascii "abs" then
      match wsum names n ts with
      | .ok (a, .sym 41 :: ts) => .ok (if w == ascii "abs" then absE a else .sqrt a, ts)
      | .ok _ => .error .syntax
      | .error e => .error e
    else if w == ascii "max" || w == ascii "min" then
      match wsum names n ts with
      | .ok (a, .sym 44 :: ts) => wargs names w n a (.sym 44 :: ts)
      | .ok _ => .error .syntax
      | .error e => .error e
    else .error (.unknownFunction w)
  | _ + 1, .name w :: ts => if names.contains w then .ok (.var (names.idxOf w), ts) else .error (.unknownName w)
  | _ + 1, _ => .error .syntax

/-- The arguments of `max` (or `min`) after the first, up to the bracket: `max(a,b,c)` is `max(max(a,b),c)`. -/
def wargs (names : List Bytes) (w : Bytes) : ℕ → Expr → List Lexeme → Except Reason (Expr × List Lexeme)
  | 0, _, _ => .error .tooLong
  | n + 1, a, .sym 44 :: ts => match wsum names n ts with
    | .ok (b, ts) => wargs names w n (if w == ascii "max" then maxE a b else minE a b) ts
    | .error e => .error e
  | _ + 1, a, .sym 41 :: ts => .ok (a, ts)
  | _ + 1, _, _ => .error .syntax

end

/-- The whole text as one formula: by the parser of `SpecReader`, or else by the one above. -/
def formula (names : List String) (text : Bytes) : Except Reason Expr :=
  match parse names text with
  | some e => .ok e
  | none => match lexemes text.length text with
    | none => .error .syntax
    | some ts => match wsum (names.map ascii) (8 * ts.length + 8) ts with
      | .ok (a, []) => .ok a
      | .ok _ => .error .syntax
      | .error e => .error e

/-! ## The file -/

/-- What the reader takes from the bytes: the numerical flux in `uL` (place 0) and `uR` (place 1), and the flux of the
PDE in `u` (place 0). -/
structure Written where
  flux : Expr
  pde : Expr

/-- The numerical flux as a function of the left and the right state. -/
noncomputable def Written.F (w : Written) : ℝ → ℝ → ℝ := w.flux.flux

/-- The flux of the PDE `u_t + f(u)_x = 0`. -/
noncomputable def Written.f (w : Written) (u : ℝ) : ℝ := w.pde.meaning fun _ => u

/-- An object with no key outside this list. -/
def only (keys : List String) : Json → Except Reason Unit
  | .obj kvs => match kvs.find? fun kv => !(keys.any fun k => kv.1 == ascii k) with
    | some kv => .error (.extraKey kv.1)
    | none => .ok ()
  | _ => .error .json

/-- The value of a key that occurs exactly once. -/
def field (key : String) (j : Json) : Except Reason Json :=
  match j.get key with
  | some v => .ok v
  | none => .error (.field (ascii key))

def text (key : String) (j : Json) : Except Reason Bytes :=
  match (j.get key).bind Json.string with
  | some v => .ok v
  | none => .error (.field (ascii key))

/-- The one string at `key` in an object that has no other key. An `update` beside the flux is refused here. -/
def alone (key : String) (j : Json) : Except Reason Bytes := do
  only [key] j
  text key j

/-- The object with the PDE and the object with the scheme. `none` is a file with one scheme. `some slug` is a file with
rows: the PDE is in `system`, and the scheme is the one entry of `schemes` with that slug. A key we do not know is refused
in the file, in `system` and in the row. Read past, without a check: every known key but `pde`, `scheme`, `slug`. -/
def objects (row : Option String) (spec : Json) : Except Reason (Json × Json) :=
  match row with
  | none => do
    only ["name", "pde", "scheme", "claims", "named_claims", "params", "test", "source"] spec
    .ok (← field "pde" spec, ← field "scheme" spec)
  | some slug => do
    only ["format", "system", "shared", "schemes", "identities", "solver_binding"] spec
    match spec.get "shared" with
    | some shared => only ["test", "claims"] shared
    | none => .ok ()
    let system ← field "system" spec
    only ["slug", "name", "variables", "pde"] system
    let rows ← field "schemes" spec
    match rowOf slug rows with
    | none => .error (.row (ascii slug))
    | some r => do
      only ["slug", "name", "scheme", "named_claims", "shared", "claims", "params", "licensed_by"] r
      .ok (← field "pde" system, ← field "scheme" r)

def read (row : Option String) (bytes : Bytes) : Except Reason Written :=
  match readJson bytes with
  | none => .error .json
  | some spec => do
    let (pde, scheme) ← objects row spec
    let f ← formula ["u"] (← alone "flux" pde)
    let F ← formula ["uL", "uR"] (← alone "numerical_flux" scheme)
    .ok ⟨F, f⟩

/-! ## From the reader's tree to the solver's -/

open NumSpec (Flux Triple)

/-- The solver has no rule for a numeral, so `0` is `L - L`, `0 - b` is `(-1) b`, and a constant factor is a scale. -/
def direct : Expr → Except Reason Flux
  | .var 0 => .ok .L
  | .var 1 => .ok .R
  | .var _ => .error (.unknownName [])
  | .num n => .ok (if n = 0 then .sub .L .L else .lit n)
  | .add a b => match direct a, direct b with
    | .ok f, .ok g => .ok (.add f g)
    | .error e, _ => .error e
    | _, .error e => .error e
  | .sub a b => match direct a, direct b with
    | .ok f, .ok g => .ok (if a = .num 0 then .scale (-1) g else .sub f g)
    | .error e, _ => .error e
    | _, .error e => .error e
  | .mul a b => match direct a, direct b with
    | .ok f, .ok g => .ok (match constant a, constant b with
      | some q, _ => .scale q g
      | none, some q => .scale q f
      | none, none => .mul f g)
    | .error e, _ => .error e
    | _, .error e => .error e
  | .divNum a n => match direct a with
    | .ok f => if n = 0 then .error .divisionByZero else .ok (.scale (1 / (n : ℚ)) f)
    | .error e => .error e
  | .pow a n => match direct a with
    | .ok f => match n with
      | 0 => .ok (.lit 1)
      | 1 => .ok f
      | 2 => .ok (.square f)
      | 3 => .ok (.mul f (.square f))
      | 4 => .ok (.square (.square f))
      | n => .error (.power n)
    | .error e => .error e
  | .sqrt (.pow a 2) => match direct a with
    | .ok f => .ok (.abs f)
    | .error e => .error e
  | .sqrt _ => .error .bareSqrt

/-! ### The maximum of two squares

The solver takes `max` and `|·|` of expressions linear in the states only, and `max a b` is written with `|a - b|`. For
two squares with the same scale, `|k p^2 - k q^2| = |k| |p - q| |p + q|`, and the right side is of the form the solver
takes. This one identity serves `max`, `min` and `abs`, for every real `p`, `q` and every rational `k`. -/

/-- `(k, p)` if the formula is written as `k p^2`. -/
def scaledSquare : Expr → Option (ℚ × Expr)
  | .pow p 2 => some (1, p)
  | .sub (.num 0) a => (scaledSquare a).map fun s => (-s.1, s.2)
  | .mul a b => match constant a, constant b with
    | some c, _ => (scaledSquare b).map fun s => (c * s.1, s.2)
    | none, some c => (scaledSquare a).map fun s => (c * s.1, s.2)
    | none, none => none
  | .divNum a n => if n = 0 then none else (scaledSquare a).map fun s => (s.1 / n, s.2)
  | _ => none

/-- `|k| |p - q| |p + q|` -/
def absDiffSquares (k : ℚ) (p q : Expr) : Expr :=
  .divNum (.mul (.num k.num.natAbs) (.mul (absE (.sub p q)) (absE (.add p q)))) k.den

/-- `√x`, with `√((k p^2 - k q^2)^2)` written as `|k| |p - q| |p + q|`. Unequal scales are left as they are. -/
def sqrtE (x : Expr) : Expr :=
  match x with
  | .pow (.sub a b) 2 => match scaledSquare a, scaledSquare b with
    | some (k, p), some (l, q) => if k = l then absDiffSquares k p q else .sqrt x
    | _, _ => .sqrt x
  | _ => .sqrt x

/-- `sqrtE` at every square root of the formula. -/
def factorSquares : Expr → Expr
  | .var i => .var i
  | .num n => .num n
  | .add a b => .add (factorSquares a) (factorSquares b)
  | .sub a b => .sub (factorSquares a) (factorSquares b)
  | .mul a b => .mul (factorSquares a) (factorSquares b)
  | .divNum a n => .divNum (factorSquares a) n
  | .pow a n => .pow (factorSquares a) n
  | .sqrt a => sqrtE (factorSquares a)

theorem scaledSquare_meaning (env : ℕ → ℝ) {e p : Expr} {k : ℚ} (h : scaledSquare e = some (k, p)) :
    e.meaning env = k * p.meaning env ^ 2 := by
  fun_induction scaledSquare e generalizing k p with
  | case1 => cases h; simp [Expr.meaning]
  | case2 a ih =>
    obtain ⟨⟨c, r⟩, hs, he⟩ := Option.map_eq_some_iff.mp h
    cases he
    simp [Expr.meaning, ih hs]
  | case3 a b c hc ih =>
    obtain ⟨⟨d, r⟩, hs, he⟩ := Option.map_eq_some_iff.mp h
    cases he
    simp only [Expr.meaning, ih hs, constant_meaning env hc]
    push_cast; ring
  | case4 a b c hc _ ih =>
    obtain ⟨⟨d, r⟩, hs, he⟩ := Option.map_eq_some_iff.mp h
    cases he
    simp only [Expr.meaning, ih hs, constant_meaning env hc]
    push_cast; ring
  | case7 a n _ ih =>
    obtain ⟨⟨d, r⟩, hs, he⟩ := Option.map_eq_some_iff.mp h
    cases he
    simp only [Expr.meaning, ih hs]
    push_cast; ring
  | _ => cases h

/-- The rule: no condition on the signs of `k`, `p` and `q`. -/
theorem absDiffSquares_meaning (env : ℕ → ℝ) (k : ℚ) (p q : Expr) :
    (absDiffSquares k p q).meaning env = |k * p.meaning env ^ 2 - k * q.meaning env ^ 2| := by
  have hk : ((k.num.natAbs : ℕ) : ℝ) / (k.den : ℝ) = |(k : ℝ)| := by
    rw [Rat.cast_def k, abs_div, Nat.abs_cast, Nat.cast_natAbs, Int.cast_abs]
  rw [show (k : ℝ) * p.meaning env ^ 2 - k * q.meaning env ^ 2 =
    k * ((p.meaning env - q.meaning env) * (p.meaning env + q.meaning env)) by ring, abs_mul, abs_mul, ← hk]
  simp only [absDiffSquares, Expr.meaning, absE_meaning]
  ring

theorem sqrtE_meaning (env : ℕ → ℝ) (x : Expr) : (sqrtE x).meaning env = (Expr.sqrt x).meaning env := by
  unfold sqrtE
  split
  · split
    · split
      · rename_i hp hq he
        subst he
        rw [absDiffSquares_meaning, ← scaledSquare_meaning env hp, ← scaledSquare_meaning env hq]
        simp only [Expr.meaning, Real.sqrt_sq_eq_abs]
      · rfl
    · rfl
  · rfl

theorem factorSquares_meaning (env : ℕ → ℝ) (e : Expr) : (factorSquares e).meaning env = e.meaning env := by
  induction e <;> simp_all only [factorSquares, sqrtE_meaning, Expr.meaning]

/-- The solver's tree for a formula. -/
def toFlux (e : Expr) : Except Reason Flux := direct (factorSquares e)

theorem direct_meaning {e : Expr} {f : Flux} (h : direct e = .ok f) (uL uR : ℝ) :
    NumSpec.eval uL uR f = e.flux uL uR := by
  unfold Expr.flux
  induction e generalizing f with
  | var i =>
    match i, h with
    | 0, h => cases h; simp [NumSpec.eval, Expr.meaning]
    | 1, h => cases h; simp [NumSpec.eval, Expr.meaning]
  | num n =>
    simp only [direct, Except.ok.injEq] at h
    subst h
    split
    · simp [NumSpec.eval, Expr.meaning, *]
    · simp [NumSpec.eval, Expr.meaning]
  | add a b ha hb =>
    simp only [direct] at h
    split at h <;> cases h
    simp only [NumSpec.eval, Expr.meaning, ha ‹_›, hb ‹_›]
  | sub a b ha hb =>
    simp only [direct] at h
    split at h <;> cases h
    split
    · simp [NumSpec.eval, Expr.meaning, hb ‹_›, *]
    · simp only [NumSpec.eval, Expr.meaning, ha ‹_›, hb ‹_›]
  | mul a b ha hb =>
    simp only [direct] at h
    split at h <;> cases h
    split
    · simp only [NumSpec.eval, Expr.meaning, hb ‹_›, constant_meaning _ ‹_›]
    · simp only [NumSpec.eval, Expr.meaning, ha ‹_›, constant_meaning _ ‹constant b = _›, mul_comm]
    · simp only [NumSpec.eval, Expr.meaning, ha ‹_›, hb ‹_›]
  | divNum a n ha =>
    simp only [direct] at h
    split at h
    · split at h <;> cases h
      simp only [NumSpec.eval, Expr.meaning, ha ‹_›]
      push_cast
      ring
    · cases h
  | pow a n ha =>
    simp only [direct] at h
    split at h
    · split at h <;> cases h <;> simp only [NumSpec.eval, Expr.meaning, ha ‹_›] <;> push_cast <;> ring
    · cases h
  | sqrt x hx =>
    unfold direct at h
    split at h <;> try contradiction
    rename_i a he
    cases he
    split at h <;> cases h
    rename_i g hg
    have sq : (NumSpec.eval uL uR g) ^ 2 = (a.meaning fun i => if i = 0 then uL else uR) ^ 2 :=
      hx (f := .square g) (by simp only [direct, hg])
    simp only [NumSpec.eval, Expr.meaning, ← sq, Real.sqrt_sq_eq_abs]

/-- The solver's tree and the formula have the same real value at every pair of states. -/
theorem toFlux_meaning {e : Expr} {f : Flux} (h : toFlux e = .ok f) (uL uR : ℝ) :
    NumSpec.eval uL uR f = e.flux uL uR :=
  (direct_meaning h uL uR).trans (factorSquares_meaning _ e)

/-! ## The program -/

inductive Pde where
  | burgers
  | other
  | undecided
  deriving DecidableEq

/-- Is this flux `u^2/2`? The solver's own answer settles a quadratic one. For the rest, one rational state where the
two differ is a proof that they do. -/
def pdeKind (p : Flux) : Pde :=
  match NumSpec.Discover.burgers p with
  | .accepted _ => .burgers
  | .invalid => .other
  | .unsupported =>
    if [1, -1, 2, 3].any fun u : ℚ => decide (NumSpec.eval u u p ≠ u ^ 2 / 2) then .other else .undecided

inductive Result where
  | notReadable (why : Reason)
  | outside (why : Reason)
  | pdeNotBurgers
  | unsupported
  | inconsistent
  | certified (R : ℚ)
  deriving DecidableEq, Repr, Lean.ToExpr

def refuse (e : Reason) : Result := if e.unreadable then .notReadable e else .outside e

def solve (w : Written) : Result :=
  match toFlux w.pde with
  | .error e => refuse e
  | .ok p => match pdeKind p with
    | .other => .pdeNotBurgers
    | .undecided => .outside .pdeUndecided
    | .burgers => match toFlux w.flux with
      | .error e => refuse e
      | .ok f => match NumSpec.Discover.burgers f with
        | .unsupported => .unsupported
        | .invalid => .inconsistent
        | .accepted d => .certified d.radius

/-- From the bytes of a file, and the slug of a row if the file has rows, to the result. -/
def run (row : Option String) (bytes : Bytes) : Result :=
  match read row bytes with
  | .error e => refuse e
  | .ok w => solve w

/-! ## What a result means -/

variable {row : Option String} {bytes : Bytes}

theorem refuse_ne {e : Reason} {R : ℚ} :
    refuse e ≠ .certified R ∧ refuse e ≠ .pdeNotBurgers ∧ refuse e ≠ .inconsistent := by
  unfold refuse
  split <;> simp

theorem flux_same (e : Expr) (u : ℝ) : e.flux u u = e.meaning fun _ => u := by
  simp [Expr.flux]

theorem pde_burgers {w : Written} {p : Flux} (hp : toFlux w.pde = .ok p) (h : pdeKind p = .burgers) (u : ℝ) :
    w.f u = u ^ 2 / 2 := by
  unfold pdeKind at h
  split at h
  · rename_i d hd
    rw [Written.f, ← flux_same, ← toFlux_meaning hp]
    exact (NumSpec.Discover.accepted_iff.mp hd).2 u
  · cases h
  · split at h <;> cases h

theorem pde_other {w : Written} {p : Flux} (hp : toFlux w.pde = .ok p) (h : pdeKind p = .other) :
    ¬ ∀ u : ℝ, w.f u = u ^ 2 / 2 := by
  intro all
  have same (u : ℝ) : NumSpec.eval u u p = u ^ 2 / 2 := by
    rw [toFlux_meaning hp, flux_same]
    exact all u
  unfold pdeKind at h
  split at h
  · cases h
  · exact (NumSpec.Discover.burgers_invalid_iff.mp ‹_›).2 same
  · split at h
    · rename_i bad
      obtain ⟨u, _, hu⟩ := List.any_eq_true.mp bad
      refine of_decide_eq_true hu ?_
      have := same u
      rw [NumSpec.eval_cast] at this
      exact_mod_cast this
    · cases h

theorem sharp_of_accepted {e : Expr} {f : Flux} {d : NumSpec.Rays.Certificate} (hf : toFlux e = .ok f)
    (ha : NumSpec.Discover.burgers f = .accepted d) : SharpRadius e.flux d.radius := by
  obtain ⟨hd, le, facts⟩ := NumSpec.Discover.burgers_spec ha
  have same (lam : ℝ) (u : Cells) : update e.flux lam u = NumSpec.H f lam u := by
    simp only [update, NumSpec.H, toFlux_meaning hf]
  refine ⟨⟨facts.nonneg, le⟩, fun c lam hc hl => ?_, fun c lam hc hl => ?_⟩
  · simp only [MonotoneAt, same]
    exact NumSpec.Discover.step_iff hd hc hl
  · simp only [same]
    exact NumSpec.Discover.counterexample hd c hc lam hl

/-- **From the bytes to the sharp radius.** If the program answers `certified R` on these bytes, then the reader finds a
PDE flux and a numerical flux in them, the PDE is Burgers' equation, the numerical flux is consistent with it, and `R` is
its sharp monotone CFL radius. -/
theorem sound {R : ℚ} (h : run row bytes = .certified R) :
    ∃ w, read row bytes = .ok w ∧ (∀ u, w.f u = u ^ 2 / 2) ∧ (∀ u, w.F u u = u ^ 2 / 2) ∧ SharpRadius w.F R := by
  unfold run at h
  split at h
  · exact (refuse_ne.1 h).elim
  rename_i w hw
  refine ⟨w, hw, ?_⟩
  unfold solve at h
  split at h
  · exact (refuse_ne.1 h).elim
  rename_i p hp
  split at h
  · cases h
  · cases h
  rename_i hk
  split at h
  · exact (refuse_ne.1 h).elim
  rename_i f hf
  split at h
  · cases h
  · cases h
  rename_i d hd
  cases h
  refine ⟨pde_burgers hp hk, fun u => ?_, sharp_of_accepted hf hd⟩
  rw [Written.F, ← toFlux_meaning hf]
  exact (NumSpec.Discover.accepted_iff.mp hd).2 u

/-- The answer `pdeNotBurgers` is a proof, not a failure to recognise `u^2/2`. -/
theorem sound_pde (h : run row bytes = .pdeNotBurgers) :
    ∃ w, read row bytes = .ok w ∧ ¬ ∀ u, w.f u = u ^ 2 / 2 := by
  unfold run at h
  split at h
  · exact ((refuse_ne (R := 0)).2.1 h).elim
  rename_i w hw
  refine ⟨w, hw, ?_⟩
  unfold solve at h
  split at h
  · exact ((refuse_ne (R := 0)).2.1 h).elim
  rename_i p hp
  split at h
  · exact pde_other hp ‹_›
  · cases h
  split at h
  · exact ((refuse_ne (R := 0)).2.1 h).elim
  split at h <;> cases h

/-- The answer `inconsistent` is a proof: the PDE is Burgers' equation and the numerical flux does not agree with it. -/
theorem sound_inconsistent (h : run row bytes = .inconsistent) :
    ∃ w, read row bytes = .ok w ∧ (∀ u, w.f u = u ^ 2 / 2) ∧ ¬ ∀ u, w.F u u = u ^ 2 / 2 := by
  unfold run at h
  split at h
  · exact ((refuse_ne (R := 0)).2.2 h).elim
  rename_i w hw
  refine ⟨w, hw, ?_⟩
  unfold solve at h
  split at h
  · exact ((refuse_ne (R := 0)).2.2 h).elim
  rename_i p hp
  split at h
  · cases h
  · cases h
  rename_i hk
  split at h
  · exact ((refuse_ne (R := 0)).2.2 h).elim
  rename_i f hf
  split at h
  · cases h
  · rename_i hi
    refine ⟨pde_burgers hp hk, fun all => (NumSpec.Discover.burgers_invalid_iff.mp hi).2 fun u => ?_⟩
    rw [toFlux_meaning hf]
    exact all u
  · cases h

/-! ## Reporting

`snapshot% t` runs `t` outside the kernel and leaves only the answer as a literal. The theorem that uses it is checked by
the kernel. `#answer checked` takes the right-hand side from the statement of that theorem, applies `sound` (or
`sound_pde`, `sound_inconsistent`) to the theorem where one of them speaks of this answer, and prints the answer and the
axioms of both. -/

open Lean Meta Elab Command Term

private unsafe def evalResultUnsafe (e : Lean.Expr) : MetaM Result := evalExpr Result (mkConst ``Result) e
@[implemented_by evalResultUnsafe] private opaque evalResult (e : Lean.Expr) : MetaM Result

elab "snapshot% " t:term : term => do
  let e ← elabTermEnsuringType t (mkConst ``Result)
  synthesizeSyntheticMVarsNoPostponing
  return toExpr (← evalResult (← instantiateMVars e))

private def chars (s : Bytes) : String := String.ofList (s.map Char.ofNat)

def Reason.render : Reason → String
  | .json => "json"
  | .field k => s!"field {chars k}"
  | .row k => s!"row {chars k}"
  | .extraKey k => s!"extra-key {chars k}"
  | .syntax => "syntax"
  | .tooLong => "too-long"
  | .exponentNotation => "exponent-notation"
  | .unknownName k => s!"unknown-name {chars k}"
  | .unknownFunction k => s!"unknown-function {chars k}"
  | .divisionByZero => "division-by-zero"
  | .divisionByFormula => "division-by-formula"
  | .bareSqrt => "bare-sqrt"
  | .power n => s!"power {n}"
  | .pdeUndecided => "pde-undecided"

def Result.render : Result → String
  | .notReadable e => s!"not-readable {e.render}"
  | .outside e => s!"outside {e.render}"
  | .pdeNotBurgers => "pde-not-burgers"
  | .unsupported => "unsupported"
  | .inconsistent => "inconsistent"
  | .certified R => s!"certified {R.num}/{R.den}"

elab "#answer " id:ident : command => liftTermElabM do
  let name ← realizeGlobalConstNoOverloadWithInfo id
  let some (_, _, rhs) := (← getConstInfo name).type.eq? | throwError "not an equation"
  let r ← evalResult rhs
  let mut axioms ← collectAxioms name
  let about := match r with
    | .certified _ => some ``sound
    | .pdeNotBurgers => some ``sound_pde
    | .inconsistent => some ``sound_inconsistent
    | _ => none
  if let some thm := about then
    check (← mkAppM thm #[mkConst name])
    axioms := axioms ++ (← collectAxioms thm).filter (!axioms.contains ·)
  logInfo m!"ANSWER {name} {r.render} AXIOMS {axioms.qsort Name.lt}"

#print axioms toFlux_meaning
#print axioms sound
#print axioms sound_pde
#print axioms sound_inconsistent

end SpecToBound
