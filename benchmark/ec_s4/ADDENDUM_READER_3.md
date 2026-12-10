# EC s4 addendum 3 (A3'): package-level math overloads judged by what they compute; preferences; parser fixes

**Status: FROZEN 2026-12-10** (B2 below), after the team's review approved the rules with conditions C1-C5 (C1
M2 suffix = type; C2 scope assumptions in the verdict text; C3 a targeted mutation round with 0 false VERIFIED;
C4 the evidence rerun on the final tree; C5 this freeze). It supersedes the reader-freeze part of
ADDENDUM_READER_2.md (whose pin, reader tree ad8d00613b9ec0cf799cd4788fedfffb4334794b, stays checked as history).
The paragraphs below were written as the review draft and keep its wording ("draft") where they describe how A3'
was built; the draft reader in `benchmark/ec_s4/a3prime/reader` and the frozen `benchmark/ec_s4/reader` hold the
same files.

Where the draft is: the reader `benchmark/ec_s4/a3prime/reader` (a verbatim copy of the frozen tree, then one
commit per rule), the package tripwire `benchmark/ec_s4/a3prime/tripwire_a3.py`, the toys
`benchmark/ec_s4/a3prime/reader/toys/a3prime/` (written with their expected verdicts before the draft first ran on
them; `make_toys.py`), the post hoc run `a3prime/posthoc13.py`, the reruns `a3prime/rerun_*.py`, the tests
`tests/test_ec_s4_a3prime.py`.

Order (prereg 20261210T153143Z-ec-s4-batch-d-decision.md, D2): batch D is authored and sealed (sha256 pinned by
20261210T180026Z-ec-s4-batch-d-sha-pin.md); this addendum is drafted now; it is frozen after review; then the toy
rounds, the predictions, the unseal and run 14. Batch D was not read, searched for or requested for this draft.

Post hoc, said once for the whole file: A3' was written AFTER the 13 keys of run 13, their tripwire hits and the
run-13 report were read. Every rule below was shaped with them in view, and every result on them here is post hoc,
not a prediction.

## B0. What this supersedes

Rule by rule, what A3' changes in ADDENDUM_READER.md (A1-A5), ADDENDUM_READER_2.md (R1, R2, B1) and
READER_RULES.md, whether it loosens, and what guards it. Everything not listed stands as it is, in particular the
R0 order (no rank added, none moved), R1 / L1-L7, C1-C13, F1-F3, P1-P4, W1-W7, T1, V1-V2, M1, R2 for every function
resolved by D2, and the A2 scan itself.

| # | rule touched | change | loosens? | guard |
|---|---|---|---|---|
| 1 | A2 (package tripwire), both bullets | The A2 + A2.1 scan runs unchanged (frozen code, frozen ec_jl). Its hits are then taken one by one (A3'-T); a hit discharged by A3'-1, -2 or -4 no longer makes the package's keys UNKNOWN. | yes | A hit stays unless one of four named grounds holds; operator hits (`+ - * /`), unparsed signatures and hits inside an undecided `@static if` never discharge. |
| 2 | R0.6 / D8 ("the refusal is unconditional") | For the math names `sqrt log exp abs max min sign inv muladd fma ^` (qualified, unqualified or parenthesised forms): every same-source method of the name is read and judged (A3'-1). Accepted: no R0.6 reason. Not accepted: R0.6 as before (same reason text) or R2's reason (A3'-3). | yes | The closed reduction list M1-M3; every number method must reduce; a Base extension for a non-number type still refuses; definitions the index cannot read (a `let`, a plain `if`, a nested function, an undecided `@static if`) refuse. Every other R0.6 name (`+ - * / //`, comparisons, `getproperty`, `convert`, `promote`, `zero`, `one`, `oftype`, `iterate`, ...) and every alias / interpolated / unparsed form refuses as before. |
| 3 | R0.6 / D8, unused names | A module-local definition (unqualified, no `import Base: name`) of a name the reader refuses whenever it is called (the R0.8 list `exp abs min max sign`) that no read body names is listed in `static.overloads_unused` instead of refusing. | yes | Only those five names, only module-local definitions (Base's methods are untouched, so Base's own callers are unaffected), "named" counted over every identifier in every read body (also inside macros and type subtrees), re-checked after late inlining. |
| 4 | D6 (same-source methods before builtins) | A call of an accepted math name is read as the builtin (no inlining of the package method, no R2 check of "the builtin as one more method"). A call of a name whose judgment fails gets the judgment's reason; the method is not inlined. | yes (accepted case) | Accepted only when every number method computes the builtin's value on the domain where the reader evaluates the builtin (A3'-1, A3'-3). |
| 5 | H1 / N4 ("resolved by name ... whatever its body"; A5's name-trust item) | No name trust. A same-source `ln_mean` / `inv_ln_mean` is read (M4, M5) and every number method must be the log mean (resp. its reciprocal); with no same-source definition the call is 'external call'. The VALUE read is still N4's exact function, tag [helper:math], M5 sentence unchanged. | no: it only adds refusals (every helper A3' accepts, H1 accepted) | M5's two accepted shapes (below); a series branch must truncate below 2^-52 on its region. |
| 6 | S-4 (`@evalpoly` is an arithmetic macro) | Inside a helper body only, `@evalpoly(z, a0, ..., an)` is read as the polynomial a0 + a1 z + ... for M5's series check. Flux bodies and callees: unchanged (refused). | no (helper bodies were not read at all before) | Used only to decide whether a branch is the log mean's truncated series; the value read is N4's. |
| 7 | D7 (definitions the index did not read) | (a) A bodiless `function f end` is not counted as a definition (A3'-5a). (b) Definitions in a `@static if` branch not selected under the default preferences are not counted (A3'-2). | yes | (a) only when nothing but newlines stands between the name and `end`; R0.6 still refuses `function sqrt end` for a builtin's name. (b) only for conditions decided under A3'-2. |
| 8 | index (D1, "definitions inside top-level if ... macro blocks" are skipped) | A top-level `@static if` decided under the default preferences: the selected branch is indexed (A3'-2). | yes | As 7(b); the setting is stated in the certificate. |
| 9 | R0.6 inside `@static if` | Overload definitions in a branch not selected are listed in `static.preference_dead`, not refused; in an undecided block they refuse with the reason. | yes | As 7(b). |
| 10 | F4 (struct body not read) | A struct or abstract-type header ending in `<:` continues on the next line (A3'-5b). | parser fix | Toys before keys; the reruns. |
| 11 | C10 / BUILTINS | `promote(x1, ..., xn)` of scalars is read (the values; Ints unchanged when all Int; else Float64, an Int beyond 2^53 recorded as R1 row 16). | new reading | A non-scalar argument is 'unparsed'; a same-source `promote` refuses (R0.6) or is resolved by D6, as the other builtins. |
| 12 | R2 | Unchanged for every function D2 resolves. For a math name judged by A3'-1, an unreduced method that differs on a numeric argument from another number method gives R2's reason ('type-specialised dispatch', methods listed). The clause "Julia's own builtin counts as one more, unannotated, method" is not applied to an ACCEPTED math name (every method and the builtin compute the same function). | yes (that clause, accepted names only) | Acceptance requires every number method to reduce to the same math function (A3'-3). |
| 13 | Run step (run13.py: A2 tripwire, then the reader) | The counted verdict is the A3' tripwire (A3'-T) and then the reader, in that order (tripwire_a3.combine). | follows 1 | |
| 14 | Certificate and verdict text | New: tag `[overload:package-math]` and `pm_sentence`; `static.package_math` (each method's `assumes`), `package_math_refused`, `overloads_unused`, `preferences`, `preference_dead`; top-level `preference_settings` and `scope_assumptions`. In the verdict text (condition C2): the ext/ scope line (A3'-4), then one line per M5 series helper used (the exact log mean read; the series' relative bound printed), per M2 intrinsic used (`trusts LLVM intrinsic <name> = IEEE <f>`) and, if a preference decided a `@static if`, the default settings. | no | The lines narrow what VERIFIED claims; they are not optional notes. |

## A3'-1. Semantic allowance, not name trust

A package method that shadows or extends a math function the reader interprets (`sqrt log exp abs max min sign inv
muladd fma ^`) or a log-mean helper (`ln_mean inv_ln_mean`) is accepted only when the reader reads its body and
shows that its value is the mathematical function's value on the domain where the reader evaluates that function
(for sqrt and log, N1/D3 only ever evaluate them at a positive monomial, or at a non-negative literal-only value: so
sqrt on x >= 0, log on x > 0; this holds for every system, so the Burgers domain "all reals" never reaches them).

The judgment (`ec_pm.judge`) takes EVERY same-source method of the name, in every file of the source:

- a method whose positional arguments are all numeric or wider (R2's classification: NUMERIC_TYPES, a same-source
  type reaching one, unannotated, Any, an unbounded type variable, a Union) is a number method and must reduce;
- a module-local method taking no number (an argument type outside that classification) is listed as excluded;
- a method added to Base's own function (qualified, or after `import Base: f`) for a non-number type refuses, as
  under D8;
- a module-local name with no number method at all (also `function sqrt end`) refuses: a call is a MethodError;
- a definition the token scan finds and the index did not read as a method refuses the whole judgment.

Reductions, the closed list:

- **M1 Base forward**: `f(x...) = Base.f(x...)`, the parameters in order and nothing else.
- **M2 LLVM intrinsic** (trusted base): `ccall("<i>", llvmcall, T, (T,), x)` with `<i>` in the whitelist, mapped to
  f. The whitelist, complete: `llvm.sqrt.f64`, `llvm.sqrt.f32`, `llvm.sqrt.f16` -> sqrt; `llvm.log.f64`,
  `llvm.log.f32`, `llvm.log.f16` -> log (IEEE square root and natural logarithm in the intrinsic's float type).
  (Condition C1, set by the team before the freeze.) The intrinsic's float suffix fixes T: f64 <-> Float64,
  f32 <-> Float32, f16 <-> Float16. The ccall's return type and its argument tuple must both be exactly that T
  (`(T,)`, one element), the method's parameter must be of type T (annotated `x::T`, or a type variable whose
  bound is T), and a return-type annotation on the method, if present, must be T. The ccall has exactly these
  five arguments. Any mismatch (e.g. `llvm.sqrt.f32` with Float64 in or out, a wrong return type, an extra
  argument) refuses, with R0.6's text ('operator overload: f').
- **M3 domain guard**: `c ? a : b`, `if c a else b end`, or `if c return a end; return b`, with c comparing the
  parameter with zero (`0`, `0.0`, `-0.0`, `zero(x)`; either side) and decided on f's domain: on x >= 0 (sqrt)
  `x < 0` is false and `x >= 0` true, `x <= 0` and `x > 0` are NOT decided (x = 0 is in the domain); on x > 0 (log)
  `x < 0`, `x <= 0` false, `x > 0`, `x >= 0` true. Only the branch taken there is read, and it must reduce. exp,
  abs, max, min, sign, inv, muladd, fma, ^ have no domain rule (M1 only).
- **M4 promote forward** (helpers): `f(x, y) = f(promote(x, y)...)` (x, y in order). The call goes to another
  method of f, which is judged itself; a helper whose number methods all forward is refused.
- **M5 log-mean body** (helpers): the body, read with x, y positive atoms (assignments, one data branch split in
  two paths, `return c ? a : b` split too; `log` of a positive monomial; `convert(T, e)` with T a type variable,
  `oftype(x, e)` read as e; `zero`, `one`; `@evalpoly` as its polynomial), must give two paths on one condition:
  - the branch where the condition is false is formally the exact formula (x - y) / (ln x - ln y) (resp. its
    reciprocal), and
  - either the condition is `x == y` (either order) and its branch is x, y or (x + y)/2 (resp. reciprocals), or the
    condition is f2 < K (or <=, or flipped) with f2 formally ((x - y)/(x + y))^2 and K a constant in (0, 1), and its
    branch is formally the truncated series (x + y) / sum_{k=0..n} 2 f2^k / (2k + 1) (resp. its reciprocal) for some
    n <= 12, with relative truncation bound K'^(n+1) / ((2n + 3)(1 - K')) <= 2^-52, K' = K (1 + 2^-50) (a margin
    for the threshold's Float64 rounding).
  The exact formula with no branch at x = y is refused: Julia computes 0/0 there, and the consistency reading
  evaluates the helper at x = y (N2 (i)). If the helper's body calls `log` and the source defines a `log`, that
  `log` is judged too and must be accepted.

Accepted: calls of the name are read as the builtin (helpers: by N4, exactly as before); tag
`[overload:package-math]`; `static.package_math` lists for every number method its file:line, signature and the
argument used (e.g. "`x < zero(x)` is false on x >= 0 (sqrt's domain), so ... Base.sqrt(x)"; "LLVM intrinsic
llvm.sqrt.f64 = sqrt (A3' trusted base)"; the series' term count, K and bound); excluded methods are listed with
their type. Not accepted: UNKNOWN; reason 'operator overload: f' (R0.6, its old text) or R2's (A3'-3); the full
judgment in `static.package_math_refused`. Anything the reader cannot reduce this way stays UNKNOWN.

Scope in the verdict text (condition C2, set by the team before the freeze). Two acceptances limit what VERIFIED
covers, so, like the ext/ scope line (A3'-4), they are stated in the verdict text itself, not only in the
certificate (`scope_assumptions` in the reader's certificate and in the counted verdict):
- an M5 series branch: `ln_mean read as the exact log mean; the source's series differs by <= <bound> (relative)`
  (resp. `inv_ln_mean read as the exact reciprocal log mean; ...`), with the bound K'^(n+1)/((2n+3)(1-K')) computed
  and printed to three significant digits (the largest over the helper's series methods). A helper accepted by its
  `x == y` branch gets no such line: it is exact off the diagonal and equal (x, y or (x + y)/2, all = x) on it, so
  reading it as the exact log mean assumes nothing. M1, M3 and M4 add no line (they are exact).
- an M2 reduction: `trusts LLVM intrinsic <name> = IEEE <f>` once for each intrinsic used (e.g. `trusts LLVM
  intrinsic llvm.sqrt.f64 = IEEE sqrt`).
"Used" means relied on by the counted verdict: the judgments of the reader's reading (`static.package_math`) and
those of the tripwire's discharges (a discharged hit is part of why the key is not UNKNOWN 'package-level
overload', so a helper the flux never calls can still contribute a line). The lines follow the ext/ scope line, in
the order: series lines, intrinsic lines, the preference line (A3'-2), each sorted by name.

Unused names (B0 row 3): a module-local definition of `exp`, `abs`, `min`, `max` or `sign` in a read file that no
read body names is listed in `static.overloads_unused`; a call of any of them refuses anyway (R0.8).

## A3'-2. Package preferences

A constant `const NAME = @load_preference("key", <default>)` with a string or Bool literal default, NAME assigned as
a const exactly once in the source, is a preference constant; its value is the package's DEFAULT (the literal),
not what a user's LocalPreferences.toml may set. A top-level `@static if` whose conditions (if, elseif) are
`NAME == "v"`, `NAME != "v"`, `NAME`, `!NAME` (NAME possibly qualified, `Pkg.NAME`) is decided under the defaults:
the selected branch is indexed like top-level code; the others are dead (not counted by D7, their R0.6 records in
`static.preference_dead`, their tripwire hits discharged). The certificate states every setting used
(`preference_settings`: setting, value, constant, file:line). Any other condition, or a constant without a static
default, leaves the block undecided: nothing in it is indexed (D7: a call of a name defined there is 'external
call'), its R0.6 records refuse, its tripwire hits stay: UNKNOWN.

When a preference decided a `@static if` the reading or a tripwire discharge relied on, the verdict text carries
(condition C2) `under the package default preferences: <setting=value, ...>` (the settings sorted, a Bool as
`true` / `false`), once; the verdict covers the package under those defaults only.

## A3'-3. Number types

The allowance must hold for every number type the reading claims to cover (Float64, the run-13 Scope paragraph).
A3'-1 judges every number method, whatever type it is for, so a Float64-only method beside a generic method with a
different value is not accepted; when the unreduced method differs on a numeric argument from another number
method, the reason is R2's 'type-specialised dispatch' with the methods listed (R2's behaviour, unchanged). A
single concrete method (`sqrt(x::Float64) = <intrinsic>`) is R2's explicit non-trigger: accepted if it reduces,
and the verdict covers Float64 calls (another type gets a MethodError). R2 is not loosened for any function D2
resolves; the one clause not applied is B0 row 12.

## A3'-4. Extension (GPU) overrides

The reader reads src/ only. Hits of the package tripwire in ext/:
- a definition carrying `@device_override` (a method for the device method table, not CPU dispatch) is not read;
  the verdict text and the certificate carry the scope line **"covers CPU dispatch; extension overrides in <files>
  are not read"** with the files listed (in the verdict text it comes first among the scope lines, before the C2
  lines of A3'-1 and A3'-2);
- any other ext/ method (CPU dispatch once the extension loads) is judged by A3'-1 together with src/; not
  accepted: the hit stays.

## A3'-5. Parser fixes

- **(a) `function name end`.** A declaration adds no method. It is no longer counted as a definition by D7, so the
  name is not 'hidden'; a call resolves by D2 among the name's methods elsewhere in the source; with none, 'external
  call: name' (Julia: MethodError). Why this and not "hidden": a declaration has no body the index could have missed;
  treating it as hidden refused every call of a function that has ordinary methods (run 13: cons2prim).
  `function sqrt end` keeps R0.6 (a module-local sqrt with no method).
- **(b) Struct and abstract-type headers** ending in `<:` continue on the next line (Julia reads on after a
  trailing binary operator), so the supertype is read and the struct body is no longer 'not read'. `promote` of
  scalars is read (B0 row 11), which the Trixi-style inner constructor `promote(gamma, inv(gamma - 1))` needs.

## A3'-T. The package tripwire under A3' (`a3prime/tripwire_a3.py`)

The frozen A2 + A2.1 scan over src/ and ext/, unchanged (loaded with the frozen ec_jl). A hit is discharged only if
(a) it lies in a `@static if` branch not selected under the default preferences (A3'-2); (b) it is in src/ and
A3'-1 accepts its name over src/; (c) it is an ext/ `@device_override` (A3'-4, scope line); (d) it is an ext/ CPU
method that A3'-1 accepts together with src/. Otherwise it stays, and the package's keys are UNKNOWN 'package-level
overload' as under A2. Operator hits and unparsed signatures never discharge. Counted verdict: the tripwire, then
the reader.

## B1. Evidence (toys, reruns, post hoc)

Details in `benchmark/ec_s4/a3prime/REPORT.md`. The review draft's runs were on draft reader tree
d78695f414de515bce4d9a677bf36bb7487f090e; after the team's conditions C1-C3 (and one bug fix, REPORT.md section 8)
every run below was redone on the final draft tree **9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad** (2026-12-10), with
the same counts unless stated:
- A3' toys: 37 / 37 as expected (29 of the draft, 6 for C1, 2 for C2; the C1 and C2 expectations, including the
  exact verdict-text lines, written before their code ran).
- C3 targeted mutation round (`a3prime/mutate_a3.py`, expectations in `a3prime/mutation_a3/CASES.json` committed
  before the run): 189 cases (59 correct, 130 wrong or undecided near-misses) over A3'-1..5: **false VERIFIED 0**
  (counted, and the reader alone on src-only cases), crash 0; false REFUTED on correct cases 0, UNKNOWN on correct
  cases 5 (over-refusal, reported, not a bar).
- The A2 scan with the run-13 ec_jl and with this tree's ec_jl: identical hits on 328 packages, 0 crashes
  (`a3prime/mutation_a3/A2_ECJL_EQUIVALENCE.md`), so the frozen A2 code runs unchanged on the frozen A3' reader.
The review draft's evidence, rerun on the final tree with the same counts:
- A3' toys of the draft (29, expectations written first): 29 / 29 as expected (first run 26 / 29: two reason codes,
  one bug; no wrong VERIFIED / REFUTED among them).
- Round 1 again (the frozen reader's tests on the draft): every failure is one of the two intended changes (a helper
  with no branch at x = y; a helper with no definition); with the first removed, 271 / 272 pass.
- Mutation round 2 rerun A+B+C: false VERIFIED 0, false REFUTED 0, crash 0 (before: 0 / 0 / 0); 0 of 7004 cases
  changed verdict or reason.
- Julia differential A/B/C: 0 mismatches on VERIFIED / REFUTED toys (before: 0); counts equal to the refreeze rerun.
- The 13 keys, POST HOC, NOT A PREDICTION: A3' tripwire 15 / 15 hits discharged; S: VERIFIED 13 / 13 (re-check
  ok); PRIMARY: UNKNOWN 'arithmetic macro' 13 / 13. Every verdict text now also carries the C2 lines (the two
  helpers' series bounds 1.11e-17, the six llvm.sqrt / llvm.log intrinsics, the defaults sqrt=sqrt_Trixi_NaN,
  log=log_Trixi_NaN).
The round-2 mutation and differential toys never reach the new allowances (no package math overload, preference,
declaration or next-line supertype); they show the draft did not break the old surface. The new rules are tested by
the A3' toys, the C3 round and tests/test_ec_s4_a3prime.py (no Julia run on any of them: their labels are by
construction).

## B2. Freeze

Done in one commit after C1-C4 (2026-12-10): (1) `benchmark/ec_s4/reader` holds the reviewed draft tree (the files
of `benchmark/ec_s4/a3prime/reader`, copied; a git tree hash depends only on the files, so it is the draft's hash);
(2) the Freeze line below; (3) a dated prereg entry pins this addendum, so `check_reader_tree()` enforces this Freeze
line as the latest pin while still checking every earlier pinned addendum against its sha256. The run-14 script (not
part of this freeze) would replace run13.py's A2 step by tripwire_a3. The run-13 reader stays checkable as history
through git: its tree is ad8d00613b9ec0cf799cd4788fedfffb4334794b at every commit before the freeze.

The frozen A2 scan (`benchmark/ec_s4/run/tripwire.py`, unchanged) now imports this tree's ec_jl; its hits were
checked identical to those with the run-13 ec_jl (B1). The tests of the earlier readers that read A3' differently
were changed at the freeze, each with a dated comment: the adversarial suite's shared helpers get the x == y branch
(M5), and one round-2 test defines its ln_mean (no name trust); the guard tests name this pin.

Freeze: reader = git tree of benchmark/ec_s4/reader 9f067313863d6ea8e2e8372f5c5ff6c0c41ea8ad.
