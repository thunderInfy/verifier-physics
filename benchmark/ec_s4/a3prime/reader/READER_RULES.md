# Stage 4 reader: refusal order and reading rules (PROPOSALS, to be frozen before any key is read)

Status: **proposal**. Written with the reader, before it has run on any harvested key, from prereg sections M and N
(`benchmark/prereg/20261210T024834Z-ec-s4-prereg-m-n.md`), amendment S1-S5 as described in the stage 4 build brief
(the S entry was not on main when this was written; it is now, and the review checked S-1..S-6 against it), and
Julia semantics. No harvested flux body was read to decide
any rule. The team reviews these and registers them as a prereg addendum before the reader runs on a key; until
then every rule below is a proposal that may change. Each rule names the code that implements it.

Code: `ec_jl.py` (parser), `ec_poly.py` (exact arithmetic), `ec_reader.py` (scan, evaluator), `ec_check.py`
(identity, witness, certificate), `ec_interval.py` (intervals), `ec_recheck.py` (independent re-check), `ec_m4.py`
(findings). `R0_ORDER` in `ec_reader.py` must equal the table below (a test checks).

## R0. Order of checks and refusals

The reader collects every reason it finds, then records the one with the smallest rank (ties: the order found).
Static reasons are found by a syntactic scan of the key method and of every same-source function it reaches,
before any evaluation; semantic reasons only during evaluation, which runs only when no static reason fired.

| rank | reason recorded | phase | what fires it |
|---|---|---|---|
| R0.1 | arithmetic macro | static | a macro that changes arithmetic encloses the key method or a function the reading enters: a file-level wrapper (PRIMARY only; under S, @muladd/@fastmath wrapping the whole file is read and tagged), a block-level wrapper, or a macro written on the definition (S4, S5: this check runs first) |
| R0.2 | unparsed | static | the file, or the body of a function the reading enters, does not parse in our subset |
| R0.3 | arithmetic macro | static | an arithmetic macro inside a body (expression level) |
| R0.4 | loop | static | for, while, a comprehension or generator (a generator was a parse failure, R0.2, until the review), break/continue |
| R0.5 | mutation | static | assignment into an index or a field; a call of a function whose name ends in `!` |
| R0.6 | operator overload | static | a file the reading reads (the key's, a callee's, a constructor's, a registered helper's) defines a method of an operator or builtin the reader interprets: `+ - * / ^ //` and `\`, unary `- + √`, the comparisons of C6, `!`, sqrt, log, inv, muladd, fma, zero, one, oftype, SVector, tuple, ifelse, exp, abs, min, max, sign, and the functions lowering calls for syntax we read (getindex, getproperty, iterate, indexed_iterate, literal_pow, vect, convert, promote, promote_rule); new in review (follow-up), see D8 |
| R0.7 | external call | static | a call no same-source method answers (or not uniquely: dispatch), a global name, a struct field not resolved by F1, the operators `⋅` `×` |
| R0.8 | non-smooth or exp | static | exp, abs, min, max, sign (exactly the N3 list) |
| R0.9 | unregistered helper | static | a same-source callee (not ln_mean / inv_ln_mean) whose body has a data-dependent branch (C7) |
| R0.10 | data-dependent branch | static | an if / elseif / ternary / ifelse condition in the key method that is not on the orientation (C6) |
| R0.11 | literal | static | a literal not read exactly from its text: hex floats, pi, π, ℯ, Inf, NaN, eps, ... |
| R0.12 | unparsed | static or evaluation | a construct that parses but is outside the N3 surface: broadcast, splat, lambdas, nested functions, try, strings, keyword arguments, an unknown non-arithmetic macro, a non-literal index, a non-integer power, a comparison used as a value, a method that does not return a vector of scalars |
| R0.13 | ln of non-monomial | evaluation | ln (or a helper's argument) not a positive rational times a monomial in positive atoms (N1) |
| R0.14 | sqrt of non-monomial | evaluation | the same for sqrt; also a quarter power |
| R0.15 | helper argument sign | evaluation | an argument of ln_mean / inv_ln_mean not syntactically positive (D3) |
| R0.16 | denominator sign | evaluation | a denominator (or the base of a negative power) not syntactically positive (D3) |
| R0.17 | type-specialised dispatch | static | a function the reading resolves by D2 (or the key's own name, or a same-source method of a builtin's name) has two methods of the same arity that differ on a numeric argument; changed at the refreeze (R2), see D2 |
| R0.18 | float constant | evaluation | a literal-only operation that Julia rounds and whose value cannot be recorded as one rounded literal (sqrt, log, a helper of constants, a power other than -1, muladd / fma, Float32 constants, an Int beyond 2^53 in `/`); changed at the refreeze (R1), see L2 |

Why this order. R0.1 first because S5 fixes it. Then "we cannot read the text" (R0.2) before anything that needs
the text read, so a recorded reason never depends on how far a broken parse got. Then refusals meaning the code is
not one straight-line formula (R0.3 to R0.5), then refusals about what is called (R0.6 to R0.9), then control flow
on data (R0.10), then values (R0.11), then constructs outside the surface (R0.12), which come after the named ones
so that, say, a loop is recorded as 'loop' and not as the loop index it needs (R0.12). *Changed in review
(follow-up):* 'operator overload' was inserted as R0.6 and every later rank moved down by one. It opens the "what is
called" group, before 'external call', because an overload changes what every operator of the reading calls, not
one call: when both fire, the wider reason is the one recorded. It comes after loop and mutation, which say the code
is not one formula whatever its operators mean. The semantic checks come last
because they need a complete evaluation; they do not stop the evaluation (an opaque atom stands in for an unread ln
or sqrt), so among them too the recorded one is the first in this order, not the first met. Two other outcomes are
not refusals and sit outside R0: 'time' (N6) and 'non-identity, no witness' (N5). *Changed at the refreeze
(ADDENDUM_READER_2.md):* R0.17 and R0.18 were appended after R0.16, so no earlier rank moved and a toy that already
had a reason keeps it; they are recorded only when nothing else fires. R0.17 is static (it stops the evaluation
like the other static reasons); R0.18 is an evaluation reason (an opaque value stands in, the evaluation goes on).

## Scope and macros (S1-S5)

- **S-1 file-level wrapper.** A macro block `@m begin ... end` is file level iff it is the only top-level statement
  of the file (comments and blank lines aside), or the only statement of a module that is itself the file's only
  statement. Reason: S1 says "wrapping the whole file"; a module wrapper does not change what the code computes.
  (`index_file`, scope 'file'). *Team ruling (accepted narrowly):* a module counts only if its body is exactly the
  macro block, comments aside; one more statement in the module (an `export`, a `using`), or any statement before
  or after the block in the file, makes the block 'block' level. A string directly before a statement is a
  docstring in Julia and is not counted as a statement (our reading of "comments aside"). Tested in
  `tests/test_ec_s4_reader_adversarial.py` (test_ruling_s1_*).
- **S-2 other wrappers.** A macro block that is not the whole file has scope 'block' and an arithmetic one refuses
  under both readings. Reason: S1 covers exactly the whole-file form; anything else is a different choice.
- **S-3 definition macros.** A macro written on a definition (`@fastmath function ...`, `@inline @fastmath f(x) =
  ...`) has scope 'function'; an arithmetic one refuses under both readings (S3).
- **S-4 macro classes.** Arithmetic: @fastmath, @muladd, @turbo, @tturbo, @avx, @avxt, @simd, @evalpoly, @. .
  Annotation (ignored, counted): @inline, @inbounds, @propagate_inbounds, @noinline, @boundscheck. Any other macro:
  'unparsed' (R0.12), e.g. @SVector, @assert, @unpack; on a definition (e.g. @generated) also 'unparsed'. Reason: N3
  ignores only macros that annotate; a macro we have not classified might rewrite code.
- **S-5 who is checked.** The enclosing-scope check (R0.1) covers the key method and every function the reading
  enters (inlined callees, the constructor read for a field). Under S each function is judged by its own file's
  wrapper, and the tags are the union: [macro:muladd], [macro:fastmath]. Reason: S1 is per file, and an inlined
  callee's arithmetic is part of the formula read. *Changed in review:* also every same-source definition (two
  positional parameters) of a registered helper, because S3 names "any helper's file, for example wherever ln_mean
  lives"; only arithmetic macros are checked there (the helper's body is not read for the value, N4), and they are
  recorded in `static.helpers[].source[].macros`. Before, a helper in a block-wrapped or @fastmath-defined file was
  not judged at all.
- **S-6 S only for @muladd/@fastmath.** Under S a file-level @turbo (or any other arithmetic macro) still refuses.

## Resolution and the same source (D)

- **D1 same source.** All `.jl` files of the repository at the recorded commit that the run hands to the reader
  (the whole source tree). `include` and `using` are recorded, not followed separately. Calls into another
  repository or package are 'external call'. Reason: N3 says "functions in the same source"; the repository at the
  commit is the source, and file boundaries inside it do not change what the code computes.
- **D2 dispatch.** Candidates: same-source methods with the called name (a qualified name `Base.f` uses `f`), the
  same number of positional arguments, no defaults / varargs / keywords; each argument type compatible with the
  declared parameter type (subtype via `<:` of the source's structs and abstract types and a fixed builtin table:
  Int <: Integer <: Real, SVector <: AbstractVector, Float64 <: Real; *added in review:* Int <: Signed <: Integer,
  Float64 <: AbstractFloat <: Real <: Number, StaticVector <: StaticArray <: AbstractArray, so that AbstractFloat and
  Real compare as Julia does instead of as ambiguous). Argument types known: the equations struct
  (from the key's signature), Int (integer literals, the orientation), SVector (vectors), Float64 (other scalars);
  in the static phase only declared parameter types and literals are known and an unknown type matches anything.
  The unique most specific candidate (componentwise subtype) is taken; otherwise 'external call: f (dispatch: k
  methods match)', and with no candidate 'external call: f'. Reason: this is Julia's rule restricted to what we can
  know without running Julia; ambiguity is refused, not guessed. *Changed in review:* a parameter typed by a type
  variable of a `where` clause is typed by the variable's upper bound (`x::T where {T <: Integer}` takes Integers
  only; no upper bound: anything). The bound was ignored, so `scale(k::T) where {T <: Integer}` lost to
  `scale(k::Real)` for an Int argument, where Julia picks it (a false VERIFIED on a toy).
  *Changed at the refreeze (R2, ADDENDUM_READER_2.md):* D2 types every non-literal scalar as Float64, so beside
  `avg(a::Float64, b::Float64) = (a + b) / 3` and `avg(a::Real, b::Real) = 0.5 * (a + b)` it took the Float64
  method, while Julia with BigFloat inputs takes the Real one (97 round-2 toys mismatched Julia in the differential,
  `differential/ATTRIBUTION.md`). Such a source has two formulas chosen by number type, not one formula. Now, if a
  function the reading resolves by D2 (any depth; constructor methods resolved by D2; a same-source method of a
  builtin's name under D6, the builtin counting as one more unannotated method), or the key's own name, has two or
  more methods of the same positional arity that differ on a numeric argument (at some position the two declared
  types differ and each is numeric, see `NUMERIC_TYPES`, or wider: unannotated, Any, an unbounded type variable, a
  Union), the key is UNKNOWN 'type-specialised dispatch' (R0.17, static), listing the methods. It does not fire for
  a single method (EXPLICIT NON-TRIGGER: only `f(x::Float64)` gives other types a MethodError, not a second
  formula), for methods differing in arity only, for methods differing only on non-numeric arguments (Integer vs
  AbstractVector, MyType vs MyOtherType), or for the registered helpers (H1). It only adds UNKNOWN.
  (`type_specialised`, `Scanner.check_dispatch`)
- **D3 syntactically positive.** A value is syntactically positive if (a) it is built from positive atoms, positive
  literals, gamma, sqrt values and registered-helper values (D4) by +, *, / and integer powers, or (b) its normal
  form (after exact cancellation, `ec_poly.cancel`) is a sum with positive coefficients of monomials in positive
  atoms over denominator factors of the same kind. Positive atoms: rho_S, p_S, h_S, G = gamma - 1, g. Reason: N2
  states the rule for expressions in atoms, and the source's cons2prim gives p as `(gamma - 1) * (rho_e - ...)`,
  which is the atom p only after simplification (N1 requires that it simplify back exactly). *Team ruling:* (b) is
  accepted as a widening of N2. "Positive atoms" are the declared atoms only, with gamma - 1 as its own atom G (P1:
  gamma is read as G + 1 everywhere, so gamma itself is the sum G + 1, never an atom, and gamma - 1 is never the sum
  gamma + (-1)); a written `gamma + (-1)` has the normal form G and passes by (b). Every denominator met is checked
  when it is met, so a value whose normal form cancels a factor (e.g. `(x^2 - y^2) / (x - y)`) has already had that
  factor refused. Tested: a cons2prim `p = (gamma - 1) * (rho_e - rho_v1^2 / (2 rho))` followed by `/ p` passes;
  `/ (gamma - 2)`, `/ (p - rho)` refuse 'denominator sign' (test_ruling_d3b_*).
- **D4 helper values are positive.** ln_mean / inv_ln_mean of syntactically positive arguments are syntactically
  positive. Reason: the logarithmic mean of two positive numbers is positive (elementary, proven).
- **D6 same-source methods before builtins.** *Changed in review (new rule): the reader used to read `sqrt`, `log`,
  `inv`, `muladd`, `fma`, `zero`, `one`, `oftype` by their Julia meaning even when the same source defines a method of
  that name, which then answers the call in Julia (a toy with `inv(x::Real) = 1 / (x + 1)` came out VERIFIED).* If the
  same source has a method of a builtin's name with a matching arity, the call is resolved by D2 with the argument
  types known at evaluation: a matching same-source method is inlined like any callee (and scanned statically, so
  its refusals apply), several matching methods give 'external call: f (dispatch: ...)', and only when none matches
  is the builtin read. `ifelse`, `SVector`, `tuple` with a same-source method: 'external call: f (a same-source
  method shadows the builtin)'. Registered helpers stay resolved by name (H1). (`Source.defines`, `Evaluator.call`)
- **D7 definitions the index did not read.** *New in review.* D2 resolves among indexed methods only, but the index
  skips a file that does not parse, the statements after a stray top-level `end`, and definitions inside top-level
  `if` / `let` / non-`begin` macro blocks. A more specific method there is what Julia calls (a toy came out VERIFIED
  while Julia would call a `scale(::Float64)` in a file the index could not read). Every file's text is also scanned
  for definitions (`function name`, `name(...) = ...` at a line start, `struct Name`; from the tokens, or by a regex
  when the text does not tokenize: over-counting is safe), and a name defined more often than indexed is 'hidden':
  a call of it is 'external call: f (a definition the reader did not index: files)', and a hidden struct is not
  read (F4). Registered helpers stay resolved by name (H1). (`ec_jl.definition_names`, `Source.hidden`)
- **D8 operator and builtin overloads (R0.6).** *New in review (follow-up): a same-source method on an operator or
  an arithmetic builtin (`Base.:*(a::Foo, b) = ...`) was not detected, and the reader read `*` as multiplication
  where Julia may dispatch to the overload: a possible false VERIFIED or REFUTED.* If a file the reading reads
  defines a method of a name in `OVERLOAD_NAMES` (`ec_reader.py`), the key is UNKNOWN 'operator overload: <name>'.
  The files read are the key's file and the file of every function the reading reads: callees (static scan and late
  inlining), the struct constructor read for a derived field (F1), and every same-source definition of a registered
  helper (H1). The name list is derived from the code: the binary operators the evaluator computes (`ARITH_OPS`),
  the unary ones (`UNARY_OPS`), the comparisons it reads in orientation conditions (`COMPARE_OPS`), the builtins it
  reads or refuses by name (`BUILTINS`, `NONSMOOTH`), and the functions Julia's lowering calls for the syntax it
  reads with a fixed meaning (`LOWERED_NAMES`: `!`, getindex, getproperty, iterate, indexed_iterate, literal_pow,
  vect, convert, promote, promote_rule), plus `\` (refused anyway, named by the review). A test checks that every
  operator and builtin name the evaluator compares against is in the list. The registered helpers are not in it (a
  same-source ln_mean is expected, H1). **The refusal is unconditional:** we do not try to show that an overload
  cannot apply to the values read (for example that it is defined only for a struct the reading never builds),
  because that would need Julia's full dispatch and promotion rules. Definition forms recognised
  (`ec_jl.overload_definitions`, on the tokens of the whole file, so also inside `if` / `let` / `begin` / module
  blocks the index does not read): qualified with any module (`Base.:*`, `Base.:(==)`, `Base.inv`,
  `Base.:sqrt`), unqualified (`*(a, b) = ...`, `inv(x) = ...`; in Julia that either extends the imported function,
  after `import Base: *` or `import Base.*`, or makes a new function that shadows it: both change the meaning),
  parenthesised (`(*)(a, b)`, `(Base.:*)(a, b)`, `(::typeof(*))(a, b)`), the `function` form (also a bodiless
  `function sqrt end`), one-line forms with leading macros (`@inline`, `@eval`, `@doc "..."`), `where` clauses and a
  return type, and through an alias (`import Base: * as mul`, `using M: f as g`, `const mul = Base.:*`, then a
  definition of `mul`). A definition whose name is interpolated (`@eval Base.$op(a, b) = ...`) cannot be read and is
  refused as 'operator overload: $ (interpolated)'; a file that does not tokenize is refused as '?'. A one-line form
  is any statement whose head is such a name followed by an argument list and a `=` at bracket depth 0 later in the
  statement, so a parse the scan is unsure of refuses rather than skips (a bracket it cannot match:
  'operator overload: <name> (definition not parsed)'). The certificate records the definitions
  found (`static.operator_overloads`: name, `file:line`, form) and the files checked (`static.files_read`).
  Consequence for D6: a same-source method of a builtin's name in a file the reading reads now refuses, before D6
  would resolve it; D6 still decides which method answers when the definition is in a file not yet read (resolving
  to it reads that file, which then refuses). Not covered: a definition generated from a string (`eval(Meta.parse(
  ...))`), a method added by a package the source loads, and an overload in a file the reading does not read (Julia's
  method tables are global, so a pirating `Base.:*(::Float64, ::Float64)` anywhere in the package would apply; the
  rule follows the brief's scope: the files read for the key).
- **D5 inlining.** A resolved same-source call is inlined (its parameters bound to the argument values) and recorded
  by name and `file:line`. Depth above 64: 'unparsed'.

## Struct fields and parameters (F, P)

- **F1 derived fields.** `equations.<field>`: a parameter field (F2) is the parameter atom. Any other field is read
  from the struct's unique one-argument constructor in the same source: an inner constructor ending in
  `new(...)`, or an outer one calling the struct with every field; its argument is bound to the parameter atom and
  the field's expression is read like any code. The constructed struct's parameter field must then equal the
  parameter, else 'external call'. No such constructor, or more than one: 'external call: field ...'. Reason: a
  stored field is data; it is the formula only when the source itself says how it is computed from the parameter.
  *Changed in review:* the struct must declare a parameter field (F2) for a derived field to be read (without one the
  check above was vacuous and the constructor's argument was assumed to be the parameter), and `equations.gamma` on
  a struct without a `gamma` field is 'external call: field ... (not a field of T)' (it was read as gamma).
- **F4 constructors.** *New in review.* `new(...)` in an inner constructor stores its arguments in the fields of
  that constructor's struct, in order (fewer arguments than fields: 'external call'). A call `T(...)` of a
  same-source struct is Julia's default constructor (one argument per field, stored as given) only when T has no
  inner constructor and no constructor method of that arity; otherwise it is resolved among T's constructor methods
  (inner and outer) by D2 and inlined. Reason: an inner constructor removes the default one; the reader used to
  treat `T(gamma, x)` as the default constructor even when an inner `T(g, c)` transformed `c` (false VERIFIED on a
  toy). A struct whose body has a line that is neither a field nor a constructor (e.g. a Julia 1.8 `const` field),
  or that is defined twice in the source, is not read: 'external call: field ... (struct body not read / several
  struct definitions)'. (`resolve_ctor`, `struct_unreadable`, `StructDef.unread`)
- **F2 parameter names.** Euler: `gamma` -> gamma. Shallow water: `gravity`, `gravitational_acceleration`, `g` -> g.
  Advection: `advection_velocity`, `a` -> a. Any other field name is a derived field (F1).
- **F3 types are not read.** Type parameters in braces (`new{typeof(g)}(...)`, `SVector{3, T}`) and type
  annotations (`x::Float64`) are skipped.
- **P1 G = gamma - 1.** The parameter atom is G = gamma - 1 > 0 and gamma is read as G + 1. Reason: a polynomial
  change of variables both ways, so an identity in gamma is an identity in G; it makes gamma - 1 a positive monomial
  (N2: "gamma - 1 counts as one").
- **P2 ln of gamma.** ln of an expression with factors G + 1 is written with lam(gamma) after exact division by
  G + 1; ln(gamma - 1) is lam(G).
- **P3 ln of a rational c != 1** is its own atom lam[c], one per c (as N1 says; no factoring into primes).
- **P4 roots.** sqrt of a non-square positive rational c is the root atom c[c]^(1/2) with c[c]^2 = c. A quarter
  power (sqrt of a half power) is refused 'sqrt of non-monomial' (N1 allows integer and half-integer powers only).

## Literals (L)

- **L1** A decimal, integer or exponent literal is read exactly from its printed text (`0.5` -> 1/2, `1e-3` ->
  1/1000, `2.5e2` -> 250) and recorded with its kind (int, float64, float32) and whether it is inexact in binary
  (denominator not a power of 2, or an odd mantissa longer than 53 bits, 24 for float32).
- **L2 [lit:text].** Tagged when any literal read is inexact in binary, or a division of two Int values (`1/3`, and,
  *changed in review*, also computed Ints such as `1/(2*3)`, which were not tagged) is not dyadic (N3: read as the
  exact rational, tagged).
  *Changed at the refreeze (R1, ADDENDUM_READER_2.md):* `inv(6)` was read as exact 1/6 with no record and no tag,
  while Julia computes the Float64 1/6 whatever the inputs' type (14 round-2 toys mismatched Julia, 2 of them
  VERIFIED). L2 now covers the whole class: an operation whose operands are all literal-only (an Int value, or a
  scalar with no input atom below its trace node) and whose exact result is not exact in Float64 is either recorded
  (folded to one constant node, a literal record with its text, exact value and kind 'integer division' / 'float
  constant operation', tagged [lit:text]) when Julia's value is one IEEE rounding of it (`inv(k)`, `k^-1`, `+ - * /`
  of literal-only scalars, `inv(c)`), or refused 'float constant: ...' (R0.18) when the exact value is not a
  rational we record (`sqrt(c)`, `√c`, `log(c)`, `ln_mean` / `inv_ln_mean` of constants) or Julia's value is more
  than one rounding (`k^-n`, n >= 2, other powers of a literal-only scalar, `muladd` / `fma` of three non-Int
  constants, `a / b` with an Int beyond 2^53). If a Float32 literal is read in the same evaluation, an inexact
  literal-only operation is refused (Float32 rounds to 24 bits; Float32 constants are not tracked). An Int beyond
  2^53 meeting a non-Int value is recorded (kind 'int to Float64') and tagged. Results exact in Float64 (`inv(2)`,
  `2^-3`, `sqrt(4)`, `log(1)`) are read as before. Literal-only may over-fire on `zero(x)` / `one(x)` (constant
  nodes): only a tag or an UNKNOWN. The table with Julia's behaviour per operation is R1 of ADDENDUM_READER_2.md.
  (`Evaluator.r1`, `r1_builtin`, `r1_root`, `Alg.lit_only`)
- **L3 Float32** literals (`0.5f0`) are read exactly and counted separately (`literal_counts.float32`); no tag of
  their own.
- **L4 Rational** `a//b` of integer literals is read exactly (kind 'rational'); `//` of anything else is 'unparsed'.
  *Changed in review round 2:* `//` is parsed at its own precedence, above `*` `/` and below the bitshifts, left
  associative (Julia manual, Operator Precedence: Fractions); it was parsed at the level of `*` `/`, so `x * 1//2`
  and `x / 4//2` were refused as '// of non-literals' (15 needless UNKNOWNs in the round-2 count; never a wrong
  value, since `//` reads integer literals only).
- **L5** hex floats, `pi`, `π`, `ℯ`, `Inf`, `NaN`, `eps`, `floatmin`/`floatmax`, `typemin`/`typemax` -> 'literal'.
  *Changed in review:* hex, binary and octal integer literals (`0x06`, `0b1`, `0o7`) too: Julia makes them unsigned
  (UInt8 ...) and their arithmetic wraps around (`0x06 + 0xff + 0x01 == 0x06`); they were read as exact integers,
  and a toy that is EC in Julia came out REFUTED.
- **L6** An integer literal is an Int value: it dispatches as Int (D2) and converts exactly in arithmetic.
  *Changed in review:* Int `+ - *` Int and Int `^` (non-negative literal) stay Int, as in Julia, so a computed Int
  (`1 + 1`) dispatches as Int (it was read as a Float64 and picked the `Real` method over the `Integer` one: a false
  VERIFIED on a toy); a result outside the Int64 range is 'unparsed' (Julia wraps around: `2^64 == 0`); Int / Int is
  a Float64 (L2).
- **L7 powers.** `x^k` only with an integer-literal exponent (also `x^-1`); `x^0.5`, `x^(1/2)`, `x^n` -> 'unparsed'.
  `inv(x)` is `1/x` (the denominator rule applies). `0.5 * x` and `x / 2` read the same value.
  *Changed at the refreeze (R1):* `inv` and powers of literal-only values follow L2's refreeze note (`inv(6)`,
  `6^-1`: recorded and tagged; `3^-2`: refused 'float constant').

## Constructs (C)

- **C1 destructuring** `a, b, c = v` of a tuple / SVector value with at least as many items (Julia ignores extras).
- **C2 vectors.** `SVector(...)`, `SVector{N}(...)`, `SVector{N,T}(...)`, tuples and `[a, b]` are vectors; vector
  +/- vector, scalar * vector, vector * scalar and vector / scalar are elementwise. *Changed in review round 2:*
  the 1-tuple `(x,)` is read (it was a parse failure; 4 needless UNKNOWNs in the round-2 count).
- **C3 indexing** by an integer literal or by an Integer-typed parameter (the orientation, known per reading).
  Anything else (ranges, computed indices, several indices) is 'unparsed'.
- **C4 let** opens a scope for its bindings; an assignment inside it to a name bound outside updates that name
  (Julia's local-scope rule). *Changed in review:* `let a = 1, b = 2` is two bindings (it was mis-parsed as a tuple
  assignment); each right-hand side is read in the enclosing scope (`let x = x` reads the outer x, as the manual
  says); a right-hand side that names an earlier binding of the same `let` is 'unparsed' (whether it sees the new
  or the outer binding was not confirmed: no Julia was run); a bare `let x` (a new, unassigned local in Julia, per
  the manual's example) is 'unparsed' (it was read as the outer x). `(a, b) = t` destructures like `a, b = t` (was a needless refusal).
- **C5 rebinding** a local (`x = x + 1`, `x += 1`) is not mutation.
- **C6 orientation branches.** `if`/`elseif`/`else`, the ternary and `ifelse(c, a, b)` are read per orientation when
  every name in the condition is an Integer-typed parameter (and the rest literals); conditions compare integers.
  Early `return` is allowed anywhere.
- **C7 other branches.** In the key method: 'data-dependent branch'. In a same-source callee (other than the
  registered helpers): 'unregistered helper: name', and that callee's body is not scanned further. Reason: N4 / M5
  refuse a helper with a branch by name; telling a removable-singularity branch from any other would mean judging
  the code. *Changed in review:* a short-circuit `&&` / `||` whose left side is not an orientation condition
  (`b < eps && return a`) is such a branch in a callee (it was a parse failure, 'unparsed', since `return` was not
  read in expression position).
- **C8** A comparison or boolean used as a value (not as a condition) is 'unparsed'.
- **C9 muladd / fma as functions.** `muladd(a, b, c)` and `fma(a, b, c)` are read as a*b + c, tagged [fn:muladd] /
  [fn:fma]. Reason: N3 refuses the *macro*; the function's documented value is a*b + c and only its rounding
  differs, the same status as [lit:text]. *Accepted by the team* (was a proposal; the alternative was 'external
  call'). Tested: test_ruling_c9_muladd_and_fma_functions_are_tagged.
- **C10** `zero(x)` -> 0, `one(x)` -> 1, `oftype(x, y)` -> y. *Changed in review:* `zero` of a vector is the zero
  vector; `one` of a vector (a Julia error) and any scalar builtin (`sqrt`, `log`, `inv`, `muladd`, `fma`, the
  helpers) applied to a non-scalar is 'unparsed' (`one(u_ll)` was read as 1: a false VERIFIED on a toy; the others
  crashed the reader).
- **C11** `sqrt(x)` and `√x` -> N1 root rule; `log(x)` -> N1 log rule; `log(b, x)`, `log2`, `log10`, `exp2`,
  `cbrt`, trigonometric and any other unknown function -> 'external call'.
  *Changed at the refreeze (R1):* `sqrt` / `√` / `log` of a literal-only value follow L2's refreeze note (read
  only when Julia's value is exact; otherwise 'float constant').
- **C12** broadcast (`.+`, `f.(x)`, `.=`), splat, lambdas, nested functions, try, strings, keyword arguments, the
  adjoint `'`, `global`, local `const` -> 'unparsed' (R0.12). Top-level `const` names used in a body: 'external
  call: global X'.

- **C13 calling a local value.** *New in review.* A call `f(...)` where `f` is a local variable or a parameter of
  the function being read is 'unparsed: call of the local value f'. In Julia a local of that name shadows every
  function of the name, so `sqrt = 6.0; sqrt(36)` is an error; the reader called the builtin (or a same-source
  function of that name) instead: a false VERIFIED on two toys.

## Helpers (H)

- **H1** `ln_mean` and `inv_ln_mean` are resolved by name to the N4 rule wherever they are defined (same source or a
  package). If the same source defines them, their bodies are parsed and the certificate records each branch
  condition (as text) and every literal (`static.helpers`), as N4 asks; the body is never used for the value.
- **H2 float sample** (N4 measurement): y = 1, x = 1 + (2u - 1) 2^-6 with u from `random.Random(20261210).random()`,
  10^4 points; relative difference against the interval reference, upper endpoint (`ec_m4.helper_float_error`).
  Running it needs a float64 implementation of the helper; we have no Julia, so the run must supply one (a
  transcription of the recorded series, or values computed elsewhere). The measurement is a finding, never graded.
- **H3 extension.** If the two arguments are formally equal (as rational functions), the value is the extension
  (x, resp. 1/x), in any reading, not only the consistency one. Reason: then they are equal at every point.
- **H4** A helper argument whose ln is not a monomial in positive atoms: 'ln of non-monomial' (N4: arguments are
  written in log atoms by N1).

## Directions and inputs (X)

- **X1** The direction comes from the declared type of the method's third parameter: a subtype of Integer ->
  orientations 1..d, each graded; a subtype of AbstractVector -> the symbolic normal (n1..nd), not unit. Anything
  else: 'unparsed'. The fourth parameter's declared type is the equations struct.
- **X2** Inputs are SVectors of the conserved expressions (N1); Burgers and advection inputs are 1-vectors, and a
  scalar result is read as a 1-vector.
- **X3** The consistency reading binds u_rr to the same L expressions (N2); the Tadmor reading binds L and R atoms;
  symmetry compares the Tadmor reading with the reading on swapped inputs (reported only).

## Witness (W)

- **W1 PRNG.** Python's `random.Random(20261210)`, re-seeded for every key; `randint` bounds inclusive. Per point:
  side L then R, each positive state variables first (rho then p; h), then velocities w1..wd (Burgers / advection: u,
  drawn like a velocity); then, for a normal-direction key only, n1..nd.
- **W2** The same 64 points are used in both passes (pass 1 gamma = 7/5, pass 2 gamma = 5/3): 128 candidates. g = 1,
  a = 1. Reason: N5 says "64 points per key"; the second pass changes gamma only.
- **W3** A normal drawn all zero is redrawn as a block, from the same stream.
- **W4** At each candidate every formally nonzero residual is evaluated (directions in order; per direction the
  consistency components in order, then Tadmor); the first exclusion of 0 (candidate order, then residual order)
  is the witness.
- **W5** An interval operation that fails (division by an interval containing 0, ln of a non-positive interval)
  makes that residual inconclusive at that candidate.
- **W6** ln_mean at a candidate uses its extension value x only when both arguments are the same exact point.
  *Changed in review round 2 (re-check only):* the independent re-check also uses the extension when the two
  arguments expand to the same rational function (H3, by its own `_expand`). Its fixed-point interval division
  does not give a point for formally equal arguments computed differently (`rho` and `2 rho^2 / (2 rho)`), so
  ln x - ln y contained 0 and 19 right REFUTEDs at consistency witnesses came out 're-check failed'. No verdict
  changes from this other than those UNKNOWNs becoming the REFUTED the reader found.
- **W7 parameter not read.** *New in review.* For Euler, shallow water and advection, if no reading takes the
  system parameter (gamma, g, a) from the equations (a parameter field, or a constructor argument for a derived
  field), no witness is searched and the result is UNKNOWN 'non-identity, no witness: <p> is never read from the
  equations (W7)'. Reason: N1 keeps a parameter symbolic "unless the method's signature or body fixes a value" and N5
  says "a parameter fixed by the source keeps its value"; the reader does not determine such a value, and a witness
  at gamma = 5/3 tested another statement (a toy EC for gamma = 1.4 fixed in the source came out REFUTED). The
  certificate records `parameters_read`. Formal identity (VERIFIED) is unaffected.

## Time, verdicts, findings (T, V, M)

- **T1** 600 s per key per check (identity including the static scan; witness search; re-check), checked
  cooperatively every 256 polynomial or interval operations; exceeded -> UNKNOWN 'time'. Timing is kept out of the
  certificate (it is in the result next to it).
- **V1** A VERIFIED or REFUTED whose independent re-check fails is reported as UNKNOWN 're-check failed' (the
  reader's claim stays in the certificate's `reader_verdict`): never shipped.
- **V2** The certificate states the (ii) continuity sentence of N2 always, the M5 sentence with [helper:math] and the
  N3 sentence with [lit:text].
- **M1** N7's "a rational or symbolic positive": a and l range over the Q-span of G^j, j = -2..2; a is positive
  iff its coefficients are non-negative and not all zero (G > 0).

## Adversarial review (2026-12-10, blind, toys only)

A second worker tried to break the reader on toys only (`tests/test_ec_s4_reader_adversarial.py`); every rule
marked *changed in review* or *new in review* above came from it. Amendment S is now on main
(`benchmark/prereg/20261210T043546Z-ec-s4-predictions-s.md`); S-1..S-6 were checked against its S1-S6 text. The
Julia semantics behind the changes were taken from the Julia manual (literal coefficients, unsigned literals,
overflow wraparound, inner constructors, `let x = x`, bare `let x`), not from running Julia (none on the VM).
Open items, not fixed:
- H1 by design (M5/N4): a same-source `ln_mean` / `inv_ln_mean` is read as the exact log mean whatever its body;
  a wrongly implemented helper of that name would not be noticed (its branches and literals are recorded).
- Float32 values dispatch as Float64 (a method for `::Float32` only would be missed or mis-chosen).
- Operator methods defined in the source (`Base.:*(...) = ...`) were neither read nor detected by D7. *Closed in a
  follow-up:* D8 / R0.6 refuses them in every file the reading reads (not in other files: see D8).
- `sqrt(gamma)` (odd powers of G + 1) is refused 'sqrt of non-monomial' (needless).
- The re-check confirms the arithmetic of the recorded reading, not that the reading is Julia's meaning; a reader
  semantics bug passes it. The adversarial toys are the guard for that.

## Review round 2 (2026-12-10, blind, toys only): mutation testing

A generator of our own (`benchmark/ec_s4/review_r2/`) printed 11 seed fluxes, their mutants, equivalence rewrites
and Julia surface variants as Julia text, with ground truth computed from its own trees (Tadmor and consistency
residuals at random states, exact rationals / mpmath). Counts in `review_r2/COUNTS.md`: before any fix, 3326 + 1975
cases, 0 false VERIFIED, 0 false REFUTED, 0 crashes. Changed (marked *changed in review round 2* above): W6
(re-check only), L4 (`//` precedence), C2 (1-tuples). Open, not fixed: `orientation == k && return ...` is refused
(C6 reads if / ternary / ifelse only); a newline inside parentheses is read as whitespace, which we believe is
Julia's rule but did not confirm (not used in the counts; see `review_r2/SEMANTICS.md`).

## Not implemented / deviations from N (stated plainly)

- No Julia is run; the parser is a subset (no `[if ... end]` inside brackets, no whitespace-sensitive matrix
  literals, no `macro` definitions read, no string macros other than raw/r/b/s/L/html/doc/md).
- Shallow water (flat bottom) and advection pairs are tested on one EC toy flux each and one wrong shallow-water
  flux; 2D shallow water only through the same code path (no 2D toy).
- The float64 helper measurement needs a float implementation supplied by the run (H2).
- N1 lists gamma itself as a log atom; we reach lam(gamma) only through the G + 1 division (P2), which covers ln of
  any monomial times powers of gamma.

## Changed by A3' (DRAFT, not frozen: benchmark/ec_s4/ADDENDUM_READER_3.md)

The rules above are the frozen reader's (tree ad8d00613b9ec0cf799cd4788fedfffb4334794b). This copy of the reader
implements the A3' draft on top of them; ADDENDUM_READER_3.md B0 lists every rule touched, whether it loosens, and
the guard. In short:

- **R0.6 / D8 / D6 for math names** (`sqrt log exp abs max min sign inv muladd fma ^`): every same-source method
  of the name is read (`ec_pm.judge`); accepted only if every number method reduces to the math function on the
  domain where the reader evaluates it (M1 Base forward, M2 whitelisted LLVM intrinsic whose float suffix is the
  ccall's return and argument type and the method's own type T (C1), M3 a guard against zero decided on the
  domain). Accepted: read as the builtin, tag [overload:package-math], `static.package_math`. Not
  accepted: 'operator overload: f' as before, or R2's reason when the unreduced method differs by number type.
  Module-local definitions of the R0.8 names that no read body names: `static.overloads_unused`.
- **H1**: no name trust. Helper bodies are read (M4 promote forward, M5 the log mean: exact off a branch that is
  x == y or a truncated series below 2^-52); no same-source body: 'external call'. The value is still N4's.
- **D7 / index**: `function f end` is not a hidden definition (A3'-5a); a top-level `@static if` on a package
  preference is read under the package default (A3'-2; `preference_settings` in the certificate).
- **F4**: a struct / abstract-type header ending in `<:` continues on the next line (A3'-5b); `promote` of scalars
  is read.
- **Scope (C2)**: `scope_assumptions` in the certificate, and the same lines in the counted verdict text
  (tripwire_a3.combine): an M5 series helper read as the exact one (bound printed), each M2 intrinsic trusted, the
  preference defaults that decided a `@static if`.
- The R0 order is unchanged.
