# EC s4 addendum 2: reader refreeze after the Julia differential (R1 literal-to-float class, R2 dispatch)

## B0. What this supersedes
This file supersedes the reader-freeze part of `benchmark/ec_s4/ADDENDUM_READER.md` (its A4 "Freeze:" line and the
A5 item "Julia differential ... NOT RUN at this freeze"). Everything else in that addendum stands: A1, A2 (with the
amendment A2.1 already on main), A3, A4's review history and stopping rule, and A5's other disclosures. The run
step enforces the Freeze line of the latest-dated addendum pin in benchmark/prereg/ and still checks every earlier
pinned addendum against its sha256 (`benchmark/ec_s4/run/tripwire.py`, `check_reader_tree`).

Why the freeze reopened: the Julia differential (prereg 2026-12-10 PREREG EC S4 JULIA DIFFERENTIAL; results in
`benchmark/ec_s4/differential/REPORT.md`) found 111 round-2 toys answered VERIFIED or REFUTED whose reading differs
from what the office's Julia 1.10.14 computes from the text (2 VERIFIED, 109 REFUTED). Its D8 consequence applies:
fix, new tree hash, dated amendment, A+B+C rerun. Every one of the 111 was attributed, by a check that was run, to
one of two causes (`benchmark/ec_s4/differential/ATTRIBUTION.md`: 14 cause 1, 97 cause 2, 0 unattributed). No key
of the 13-key run has been read. R1 and R2 below only add refusals and `[lit:text]` tags; no existing rule is
loosened. (The one exception the brief allows, a cause-1 toy that now agrees with Julia through D6's literal
rounding, is a consequence of the new tag and literal record, not of a looser rule.)

## R1. Literals turned into floats (cause 1, as a class)
Julia evaluates an expression whose leaves are all literals (Int, decimal Float64, Float32, `a//b`) in the
literal's own number type, whatever the state's type: `inv(6)` is the Float64 nearest 1/6 even when every input is
a BigFloat (checked: `big(1.0) * inv(6)` = 0.16666666666666665741...). The reader reads every literal exactly from
its text (L1), so whenever such an operation rounds, the reading must say so. The rule: an operation all of whose
operands are literal-only values (an Int value, or a scalar whose trace node has no input atom below it) and whose
exact real result is not exact in Float64 is either

- (record) read as its exact real value, folded to one constant node, recorded in the certificate's literal list
  (text, exact value, kind, `inexact_binary: true`) and tagged `[lit:text]`, exactly as L2 does for an Int / Int
  division, when Julia's value is ONE IEEE-correctly-rounded operation on exactly representable operands (so the
  Float64 Julia uses is the nearest Float64 of the value read, which is what D6's literal rounding assumes); or
- (refuse) UNKNOWN 'float constant: <operation>' (new evaluation reason, rank R0.18), when the exact value is not a
  rational the reader can record (sqrt, log, the helpers) or Julia's value is more than one rounding.

An operand that is itself an inexact literal (`0.1`, `1/3`) is already recorded and tagged; an operation on it of
the record kind is recorded too, and D6's literal rounding is then only approximate for that constant (the tag is
what the reading promises, as for any `[lit:text]` reading).

Never silently exact. When the exact result is exact in Float64 (e.g. `inv(2)`, `2^-3`, `sqrt(4)`, `log(1)`), Julia
computes it without error and the reading is unchanged. "Literal-only" may over-fire on a value built from `zero(x)`
or `one(x)` (constant nodes too); that only adds a tag or an UNKNOWN. If any Float32 literal is read in the same
evaluation, an inexact literal-only operation is refused ('float constant: Float32 constant arithmetic'): the reader
does not track which constants are Float32, and Float32 arithmetic rounds to 24 bits.

The table (Julia column: checked by running the office's Julia 1.10.14, Base only; "before": the reader tree
83639005c15e05296c467884bbd8a5440b54b981):

| # | operation on literal-only operands | Julia | reader before | new rule |
|---|---|---|---|---|
| 1 | `a / b`, a and b Int | `float(a) / float(b)`, Float64, one rounding | exact, recorded and tagged when not dyadic (L2) | unchanged; if \|a\| or \|b\| > 2^53 (the conversion itself rounds): refuse |
| 2 | `inv(k)`, k Int (literal or Int expression, incl. the orientation) | Float64 `1/k`, one rounding | exact 1/k, NOT recorded, NOT tagged (cause 1) | record `inv(k)` (kind 'integer division') and tag; `inv(0)` (Julia: Inf): refuse 'unparsed: integer division by zero' |
| 3 | `k^-1`, k Int | `literal_pow` Val{-1} = `inv(k)` | exact, not tagged | as row 2 |
| 4 | `k^-n`, k Int, n >= 2 | `(i = inv(k); i*i)` for n = 2, `^(k, -n)` otherwise: two or more roundings | exact, not tagged | exact in binary (e.g. `2^-3`): unchanged; else refuse |
| 5 | `sqrt(c)`, `√c` | Float64 sqrt (Float32 for a Float32 c) | N1 root rule, root atom c[c]^(1/2), not tagged | c exact in binary and sqrt(c) a rational exact in binary (`sqrt(4)`, `sqrt(0.25)`): unchanged; else refuse |
| 6 | `log(c)` | Float64 log | N1 log rule, atom lam[c], not tagged | c = 1: unchanged (0); else refuse |
| 7 | `exp(c)` | Float64 exp | refused 'non-smooth or exp' (R0.8, static) | unchanged (refused) |
| 8 | `log2`, `log10`, `log1p`, `log(b, x)`, `exp2`, `exp10`, `expm1`, `cbrt`, `hypot`, trigonometric and hyperbolic functions (`sin` ... `atan(y, x)`, `sinpi`, `cospi`, `sincos`), `float`, `Float64`, `Float32`, `big`, `BigFloat`, `convert`, `rationalize` | Float64 (or the named type) | 'external call' (C11; no built-in meaning). A same-source method of such a name is resolved by D2, and R2 applies | unchanged (refused unless the same source defines it) |
| 9 | `a \ b` | `b / a` | refused 'unparsed: operator \' (static) | unchanged (refused) |
| 10 | `x^p`, p not an integer literal (`2^0.5`, `x^(1/2)`) | Float64 pow | refused 'unparsed' (L7) | unchanged (refused) |
| 11 | `+ - * /` on literal-only scalars that are not both Int: decimal literals, `a//b` mixed with a float, an Int with a decimal literal (`1.0/3.0`, `1/3.0`, `(1//3)*2.0`) | Float64, one rounding | exact; tagged only if an operand literal was itself inexact | exact result exact in binary: unchanged; else record (kind 'float constant operation') and tag. Over-fires on `a//b`-only arithmetic, which stays an exact Rational in Julia: only a tag |
| 12 | `inv(c)`, c a literal-only non-Int scalar | `1/c`, one rounding | exact, not tagged | as row 11 |
| 13 | `c^k`, c a literal-only non-Int scalar, k an integer literal | `literal_pow` (k = 2, 3: repeated products; k = -1: `inv`; otherwise `^(Float64, Int)`) | exact, not tagged | exact in binary: unchanged; k = -1: as row 12; else refuse (over-fires on `(a//b)^k`, exact in Julia: only an UNKNOWN) |
| 14 | `muladd(a, b, c)`, `fma(a, b, c)` of three literal-only values | Int if all Int (exact); else Float64, one or two roundings | exact, tagged [fn:...] | exact in binary: unchanged; else refuse |
| 15 | `ln_mean(a, b)`, `inv_ln_mean(a, b)` of two literal-only values | the helper evaluated in Float64 (a log of an Int is a Float64) | the N4 rule (exact log mean), [helper:math] | refuse |
| 16 | an Int value k with \|k\| > 2^53 in arithmetic with a non-Int scalar | promoted to Float64 in a Float64 state (rounds k), exact for BigFloat | exact, not tagged | when k is not exact in Float64: record `k -> Float64` (kind 'int to Float64') and tag |
| 17 | any row 2-16 operation when a Float32 literal is read in the same evaluation | Float32 arithmetic rounds to 24 bits | as the rows | inexact at 24 bits: refuse 'float constant: Float32 constant arithmetic' |
| 18 | `zero(c)`, `one(c)`, `oftype(x, c)` | exact (`oftype` converts c, already a literal value of rows 1-16) | exact | unchanged |
| 19 | `a//b`, a and b Int literals | exact Rational | exact (L4) | unchanged |
| 20 | Int `+ - *` Int, Int `^` (non-negative literal) | Int, exact (wraps around outside Int64) | Int, exact; overflow refused (L6) | unchanged |
| 21 | an inexact decimal literal (`0.1`) | Float64 nearest | exact, recorded and tagged (L1, L2) | unchanged |

Every row has a regression test (tests/test_ec_s4_reader_refreeze.py). The refusal reason is 'float constant:
<row's operation>' (rank R0.18, an evaluation reason; it does not stop the evaluation: an opaque value stands in,
as for the other evaluation reasons), except row 2's `inv(0)` ('unparsed').

## R2. Number-type-specialised dispatch (cause 2)
A static, syntactic trigger, independent of which number types the toys or keys use. If a called function the
reader resolves by D2 (at any depth: the key's callees, their callees, constructor methods resolved by D2, and a
same-source method of a builtin's name, D6) has two or more methods of the same positional arity whose signatures
differ on a numeric argument, the key is UNKNOWN 'type-specialised dispatch' (new static reason, rank R0.17), and
the detail lists the methods (name, argument types, file:line). When D2 itself finds the call ambiguous (it already
refuses it as 'external call: f (dispatch: k methods match)', a lower rank), R2 is listed in the certificate's
reasons too. The same rule applies to the key itself: if the
key's own name has such methods, it fires.

"Differ on a numeric argument": at some argument position the two (bare) declared types differ and each is either
numeric or wider than every numeric type. Numeric: Number, Real, AbstractFloat, Integer, Signed, Unsigned, Bool,
Float64, Float32, Float16, BigFloat, Int / Int8 ... Int128, UInt / UInt8 ... UInt128, BigInt, Rational,
AbstractIrrational, Irrational, Complex, and any same-source type whose supertype chain reaches one of them. Wider:
unannotated, `Any`, a type variable without an upper bound (a bounded one is judged by its bound, as D2 does), and
`Union{...}` (read as wider: it may contain a numeric member). So Float64 vs Real / Number / AbstractFloat /
unannotated / a type variable fires, Float32 vs Real fires, Int vs Integer fires, and two incomparable concrete
numeric types such as Float64 vs Float32 fire even with no generic method (a non-Float64 state would then take the
other formula). For a same-source method of a builtin's name (D6), Julia's own builtin counts as one more,
unannotated, method.

Does NOT fire:
- a single method, generic or concrete. EXPLICIT NON-TRIGGER: a function with a single concrete method, e.g. only
  `f(x::Float64)`, does not fire: a state of another type gets a MethodError in Julia, not a second formula. Do not
  widen R2 to this case without a new amendment;
- methods that differ in arity only;
- methods that differ only on a non-numeric argument (MyType vs MyOtherType, Integer vs AbstractVector: the
  orientation and normal-vector forms of a flux, an equations struct per dimension);
- the registered helpers ln_mean / inv_ln_mean (resolved by name, H1; A2's second bullet covers their methods).

R2 only adds UNKNOWN, never a verdict. It does not try to decide which method a state type would take: two formulas
selected by number type are not one formula to verify.

## B1. Rerun plan (registered with this addendum, before any rerun)
- A+B+C mutation rerun: `benchmark/ec_s4/review_r2/r2_run.py --batch A | B | C` with the round-2 generator seeds
  (GEN_SEED 20261211 for A and B, GEN_SEED_C 20261213 for C) and no other option, on the new reader; the counts in
  the round-2 COUNTS.md format, in a new directory, next to round 2's. False VERIFIED must stay 0.
- Differential rerun: the existing harness (`benchmark/ec_s4/differential/`) on the new reader, under the SAME
  differential prereg (same toys, seed string, 20 points, thresholds, D5-D7, D8 consequence), outputs in a new
  subdirectory. D2's check that the reader's verdicts reproduce the round-2 COUNTS.md splits is made against the
  A+B+C rerun of the new reader instead (the round-2 splits are expected to move by exactly the toys R1 and R2
  change). No new rule.
- Expected: the 14 cause-1 toys are tagged `[lit:text]` with an `inv(N)` literal and agree through D6's literal
  rounding; the 97 cause-2 toys become UNKNOWN 'type-specialised dispatch'. If any VERIFIED / REFUTED mismatch
  remains, D8 applies again and nothing is fixed in the rerun task.

The rerun is NOT blind on the toys. Its pass shows the two fixes work, not that the reader is right in general. The mutation rerun and the 13 unread keys are what's still blind.

## B2. Freeze
Freeze: reader = git tree of benchmark/ec_s4/reader ad8d00613b9ec0cf799cd4788fedfffb4334794b.
