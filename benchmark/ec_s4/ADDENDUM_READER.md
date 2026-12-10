# EC s4 addendum: reader freeze, overload scope, package tripwire

## A1. Operator-overload scope (D8 / R0.6)
The reader refuses a key when a file the reading reads defines a method of an operator or builtin it interprets
(OVERLOAD_NAMES in ec_reader.py). It does not look at files the reading does not read. Julia's method tables are
global, so a method on builtin numeric types defined in any file of the package would change what the read
arithmetic computes. A2 checks that case at package level; nothing else outside the read files is checked.

## A2. Package-level tripwire (pre-registered, ungraded)
Before any verdict for a package, scan every source file of that package (tokens only, no body is read or
evaluated) for:
- a method definition of `+ - * / ^ sqrt log exp inv muladd fma` (any definition form recognised by
  ec_jl.overload_definitions) whose every argument is either unannotated or annotated with one of Float64,
  Float32, Real, Number, AbstractFloat, Integer, Rational (with or without a `{...}` parameter);
- more than one definition of `ln_mean` (or of `inv_ln_mean`) applicable to Float64 arguments, i.e. each of its
  arguments unannotated or annotated Float64, AbstractFloat, Real or Number. A specialisation that cannot take
  Float64 (e.g. Float32 only) next to one Real method does not fire: the read values are Float64, so only methods
  applicable to Float64 can answer.
Parametric signatures (both bullets): an argument `::T` with `where {T<:B}` is judged by its bound B against the
same set; a bare `T` (no bound) or `T<:Any` counts as unannotated. For the ln_mean bullet a bound that is not a
supertype of Float64 (e.g. `T<:Integer`, `T<:MyType`) is NOT applicable; for the operator bullet a bound outside
the builtin set does not fire. Unit tests: `where {T<:Real}`, `where {T<:AbstractFloat}`, bare `where T`,
`where {T<:MyType}`, `where {T<:Integer}` (ln_mean: not applicable; operator: fires).
If it fires, every key of that package is UNKNOWN 'package-level overload' and the hits (name, file:line, form)
are listed in each certificate. A method with at least one argument of another type (e.g.
`Base.:*(a::Number, b::MyVec)`) is ordinary extension and does not fire.
Prediction: does not fire on any package, P = 0.95. Reported, not graded.

## A3. After freeze, exploratory
Count the keys whose read files define getproperty / convert / zero / one / promote_rule for the package's own
types (these refuse under R0.6). Reported as the false-UNKNOWN cost of D8. Also: `orientation == k && return` refused
(3 needless UNKNOWN in batch B).

## A4. Review rounds and freeze
Round 1 (w1050, adversarial, saw the code): 23 false VERIFIED, 6 false REFUTED, 6 crashes; 17 fix commits.
Follow-up (w1051): R0.6 operator overloads.
Round 2 (w1052 + w1053, blind to round-1 findings; READER_RULES 'changed in review' notes were visible: disclosed):
mutation testing with independent ground truth (exact Fraction / mpmath 60 digits at 24 random states).
Pre-fix A 3326: 0 FV / 0 FR / 0 crash, 19 re-check failures, 89 UNKNOWN on EC. 3 fixes, none for a false verdict
(re-check ln_mean extension, // precedence, 1-tuple). Final reader (exact rerun, same seeds 20261211; C seed 20261213):
| batch | cases | non-EC REFUTED/UNKNOWN | EC VERIFIED/UNKNOWN | FV/FR/crash | bound |
| A | 3326 | 1761/972 | 517/70 | 0/0/0 | 3/2661 |
| B | 1975 | 1393/407 | 171/4 | 0/0/0 | 3/1732 |
| C (3D Euler) | 1703 | 1003/383 | 288/28 | 0/0/0 | 3/1329 |
Julia-error rows all UNKNOWN (72/68/57). Together 0 FV of 5919 non-EC cases. Ismail-Roe seeds not covered.
Freeze: reader = git tree of benchmark/ec_s4/reader 83639005c15e05296c467884bbd8a5440b54b981.
Stopping rule: freeze only when a round finds 0 false VERIFIED (met by round 2). Full tables:
benchmark/ec_s4/review_r2/COUNTS.md.
0 false VERIFIED of N non-EC cases gives a rule-of-three bound of about 3/N (95%) on the false-VERIFIED rate for this mutant
distribution only; it says nothing directly about the 13 real keys.

## A5. Disclosure and known limits
- General knowledge of cons2prim and the file layout of the packages; predictions were frozen first.
- Registered helpers trusted by name (H1, [helper:math]): a same-source ln_mean / inv_ln_mean is read as the exact
  log mean whatever its body.
- Float32 values dispatch as Float64 (a Float32-only method would be missed or mis-chosen).
- sqrt(gamma) is refused 'sqrt of non-monomial' although it need not be (needless UNKNOWN).
- The re-check confirms the arithmetic of the recorded reading, not that the reading is Julia's meaning.
- W7: when the source fixes gamma (no symbolic parameter), no witness search is made; a non-identity is UNKNOWN,
  never REFUTED.
- R0.6 refuses keys whose read files define getproperty / convert / zero etc. for their own types (needless
  UNKNOWN, counted in A3).
- Julia differential (toy readings vs a real Julia with Rational/BigFloat): the only check of reading against
  Julia semantics. NOT RUN at this freeze (no Julia install). If it is not run before the 13-key run, the run report
  says so in its first paragraph, and the soundness of the reading rests on the Julia manual as read by the team
  and by two review rounds.
- The A2 tripwire is new code outside the frozen reader tree. It can only turn an answer into UNKNOWN, so the
  mutation rounds do not cover it; its unit tests are its only check.
- The run step checks the git tree hash of benchmark/ec_s4/reader against A4 before reading any key and refuses
  to run on a mismatch.
