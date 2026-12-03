"""Round-1 loader: adjudicated T records + pinned source -> typed originals, or exactly one refusal row per artifact.

Implements benchmark/ARTIFACT_PREREG.md sections 3.1-3.3 (reading rule, the literal-to-typed mapping) for the
ORIGINAL harvested T artifacts, behind guards G1-G11 (numbers kept for traceability with the team's design notes).
This docstring is the rule text; the code implements what it says and the tests check each sentence that has a
fixture.

    uv run python benchmark/artifact_harvest/loader.py RECORD.json --clones DIR [--S 6]   # one JSON line per artifact

INPUTS. An adjudicated record (the schema of briefs/extractor_T.md, plus the adjudicator's fields of
briefs/adjudicator_T.md) and the pinned source. Source text is read ONLY as `git -C <clone> show <commit>:<path>` (never
a working tree): `GitSource`. Tests pass a dict-backed reader with synthetic files instead.

ROWS. Each artifact lands in exactly one row of this fixed list, in this precedence order:

    not_type_T > schema_refusal > verbatim_refusal > maximal_literal_refusal > coverage_refusal > incomplete >
    outside_input_form > typed

not_type_T: `type_T` false (counted, not loaded; no guard runs). For every other artifact EVERY guard is evaluated
and stored (pass/fail with details), also after the first failure, so the report can count refusals by each guard
ALONE. Tags on every artifact: repository, chunk, step_code (T in tables vs T in step code), inactive, the
adjudicator's `ambiguous` (absent counts as not set), and, for typed artifacts only, SEEN.

G1 SCHEMA WHITELIST. Exactly the fields of the two briefs, at every level:
  record: repository, commit, regions, counts, matching, unmatched;
  region: id, outcome, reason, note, artifacts;
  artifact: artifact_id, form, type_T, step_code, inactive, name_in_code, file, lines, stages, embedded_pair,
    entries, implicit_zeros, attached_text, remarks, found_by_adjudicator, ambiguous, doc_code_mismatch, note (the
    adjudicator brief asks for the reason of `ambiguous` in `note`);
  entry: pos, text, factors, file, line, via_name, computed, outside; via_name: name, line;
  attached_text item: file, lines, text; matching item: artifact_id, P_id, Q_id, L_id; unmatched: P, Q, L;
  counts: regions, with_artifacts, passover_by_reason, artifacts, artifacts_type_T, step_code, inactive, entries,
    computed_entries, found_by_adjudicator, ambiguous, doc_code_mismatch.
  `doc_code_mismatch` is null or an object whose content the brief leaves free ("with both positions"): not
  whitelisted inside. Any unknown field (e.g. `divisors`, `divisor`, `implicit_unit`, any unknown key inside an
  entry) -> schema_refusal with the field's name and level logged. An unknown field at record level refuses every
  artifact of the record; at region level every artifact of the region. Also schema_refusal: a required field
  missing (artifact: artifact_id, form, type_T, file, lines, stages, entries; entry: pos, text, file, line), a field
  of the wrong JSON type, a type-T artifact whose form is not butcher or shu_osher, a `pos` not of the forms
  A[i][j], b[i], b_hat[i], c[i] (Butcher) or alpha[i][k], beta[i][k] (Shu-Osher) or with an index below its
  least value (i, j >= 1; k >= 0), a repeated pos, b_hat without embedded_pair, `factors` on anything but a beta
  entry of a step_code artifact. A position past the shape of the method (beyond s, or on/above the diagonal) is
  not a schema refusal: see SHAPE.

G2 VERBATIM. Every entry `text` and every `factors` element occurs verbatim in the pinned source, starting on its
  cited file:line (a multi-line literal starts on that line). An occurrence must be token-aligned: no numeric
  literal token of the source is cut by it and it is not the tail of a name ("1" inside "1.0" or "u1" is not an
  occurrence of "1"). A `via_name` entry's text is checked at its binding line, and the name must occur as an
  identifier on the via_name line. Miss -> verbatim_refusal. The only exception is G3.

G3 BARE UNIT (the ONLY non-verbatim text accepted). A factor text exactly "1" with no occurrence as a value token in
  the code of its cited line (after comment/string stripping; a subscript or excluded integer is not a value; a "1"
  in a comment is not code) is a bare unit. It is accepted only if all hold:
  (i) it is an element of `factors` of a beta entry of a step_code artifact;
  (ii) the cited line, after comment/string stripping, contains exactly one call, found by
       (?<![\\w.>])(?:[A-Za-z_]\\w*(?:\\.|->))*(?P<op>[A-Za-z_]\\w*)\\s*\\(
       with op not in {if, for, while, switch, return, elif, sizeof};
  (iii) op is the same for every bare-unit factor of the artifact (the section-12 step-code rule: every stage calls
       the same right-hand-side operator);
  (iv) the line has no numeric literal adjacent to that call as a multiplier: no match of
       <NUM>\\s*\\*\\s*(?:[\\w.]+(?:\\.|->))*op\\s*\\(   nor of   op\\s*\\([^;]*\\)\\s*\\*\\s*<NUM>
       (NUM = the G11 literal token of the file's language).
  Non-verbatim text anywhere else (Butcher entries, alpha, an entry's own text) -> verbatim_refusal. A G3 failure
  is a verbatim_refusal.

G4 IMPLICIT UNIT ALPHA. u1 = u0 + dt*L(u0) has no form in the frozen schema: an alpha recorded anyway as
  non-verbatim text is refused by G2/G3; one not recorded is a missing position (G8).

G8 NO DEFAULTING. The ONLY positions the loader fills are the structural zeros of a Butcher A (on and above the
  diagonal), counted. Any other position not present (A below the diagonal, b, b_hat of a declared pair, any
  Shu-Osher alpha[i][k] or beta[i][k], step-code terms absent from the code included) -> incomplete, the missing
  positions listed. Consequence, stated and not fixed: most step-code artifacts land in incomplete (a bare Euler
  stage writes no literal), as prereg section 12 says of the step_code row. Nodes c are optional (s1.3): c entries
  pass through every guard (their literals count as consumed) but are not given to either checker (the item form
  of benchmark/crosscheck_rk has no c).

G10 MAXIMAL LITERAL. An entry's text (or a factor's) must be a maximal literal expression on its line, after
  stripping: the nearest token on each side may not be `*`, `/`, `^`, `**` or `//` (nor their Julia dotted forms),
  nor a name or call joined to the literal by an operator (so `+`, `-` and every other operator next to the
  literal refuse it; a leading sign of the text must be unary). Commas, brackets, braces, `=`, `;`, `:`, line ends
  (incl. continuation marks `&`, `\\`) are fine; so is a name or literal separated only by whitespace with no
  operator between (Julia matrix literals `[0 0; 1//2 0]`, `return 0.5`), but not one glued to the literal
  (Julia `2x`). Fortran `(/ ... /)` and the slashes of a DATA statement are brackets.
  ONE exception, step code only: an alpha text or a beta factor may be joined by `*` (Julia also `.*`) to a CHAIN:
  one or more elements joined only by `*`, each a name (with `.`, `->`, `::`, `%` parts), a call, a subscripted
  name, a bracketed group (with any trailing subscripts/arguments) or a numeric literal. The chain may stand on
  either side of the literal or on both (`0.5*dt*L(u)`, `dt*0.5*f(u)`, `dt*L(u)*0.5`). On a side of the literal
  with no chain, the neighbour must be `+`, `-`, `=`, `(`, `,`, `;` or a line end. The far end of each chain may
  not be a `/`, `^`, `**` or `//` (refusal) nor glued to a name or literal. Every numeric literal inside the chain
  must be consumed by another entry/factor of the same artifact (an entry or factor text other than this one; an
  RHS subscript integer must equal a component of a recorded position on its line, as in G11 (ii)), else
  refusal. A `/` adjacent to the literal, at the end of a chain, or anywhere inside the chain (inside groups and
  call arguments too) is a refusal unless it lies inside the whole recorded text of an entry/factor (a recorded
  quotient). JUSTIFICATION: nothing unconsumed rides along with the literal: every other literal of the product
  is itself recorded and consumed, so no scale can hide behind the `*` as a literal, and no quotient can hide
  anywhere in the product. A scale hidden in a NAME is B2's job. EVERY occurrence of the claimant's text on its
  line that holds a value token must be maximal (one lying inside an occurrence of a longer recorded text of
  another claimant, e.g. "6.0" inside "1.0/6.0", is skipped): with `b = [0.5, 0.5*x]` and two claimants "0.5"
  the occurrence in `0.5*x` refuses both, since nothing says which claimant sits where. B2 reads the chain names
  of every occurrence.
  Fixtures: the w0551 record (`divisors`, G1), `0.5*x/3`, `0.5/denom`, `0.25*(u1 + dt*L(u1))` (accepted),
  `u1/3.0` with "1" recorded or nothing recorded (refused), `u = x*0.5;`, `0.5*dt*L(u)` and `dt*0.5*f(u)`
  (accepted), `0.5*dt*2*L(u)` with the 2 unrecorded and `0.5*dt/L` (refused).
  Cause tags: a G10 refusal whose reason is a `/` (next to the literal, ending a chain or inside one) is "G10 '/'",
  any other "G10 other".

4a LITERAL INSIDE A CALL (row maximal_literal_refusal, cause "literal inside call"). Checked on every occurrence G10
  examines, for every entry text and non-bare factor except entries marked computed or outside (the mapping refuses
  those). The enclosing call of an occurrence: walk out through the brackets around it in the code view; a '('
  with no callee is a grouping parenthesis and is walked through (`sqrt((2.0))`), unless it holds a top-level
  comma (a tuple); a `[`, `{`, a tuple or a Fortran `(/` stops the walk (the literal is an element of an array or
  table literal: not inside a call; `np.array([0.5, 1.0])`, `f((0.5, 1.0))`). A '(' is a call if preceded by a
  callee: a name (with `.`, `->`, `::`, `%` parts, a Julia `@` macro, a Julia `{...}` type parameter, a Julia
  broadcast `.`) not in the keyword list (if, for, while, switch, return, elif, sizeof, and, or, not, in, is,
  elseif, until, assert, del, yield, lambda, else, case, parameter, data, dimension, common, where, forall,
  select, then, do, with, isa, print; Fortran case-insensitive), a `]`, `}` or `)` (a call of an expression; in C
  a `)` closing a cast is a cast), or, in C/C++, `static_cast<T>`. Rules:
  - SOLE ARGUMENT: the occurrence is the whole argument (grouping parentheses removed) of a one-argument call, or in
    Fortran the first of two arguments whose second is a kind (`real(0.5, 4)`, `real(0.5, kind=dp)`). Refused
    unless the callee, whitespace removed, is in the fixed identity-conversion list
        IDENTITY_CONVERSIONS = (Float64, Float32, Float16, T, TF, Number, real, dble, float, double)
    (exact name, Fortran case-insensitively; a qualified name such as `np.float64` or `Base.Float64` is not in the
    list). C casts `(type)literal` and C++ `static_cast<type>(literal)` likewise: refused unless the type is in the
    list (`(double)`, `(float)` accepted, `(int)` refused). Narrowing conversions in the list (Float32, Float16,
    real(., 4) and single-precision kinds, `(float)`) are accepted and stay listed under requirement 17 (WRAPPERS),
    whose report puts them under the heading "Intended table, not what the code computes".
  - ANY OTHER PLACE INSIDE A CALL (one of several arguments, or part of an argument expression): refused for a
    table artifact (not step_code), whatever the callee (constructor calls with literal arguments, keyword
    arguments and Python/C++ parameter defaults included: `foo(0.5, x)`, `Tableau(a21=0.5)`, Julia
    `SMatrix{2,2}(0.0, 0.5, ...)`). In a step_code artifact it is accepted only under the G3 step-operator rule:
    the cited line's code has exactly one call by the G3 regex and the enclosing call's callee (last name part) is
    that call's op; and all such ops of the artifact are one op. Else refused.
  - The recorded text itself: a text that is a whole call `name(literal)` is accepted only for a name in the list;
    a text that holds any other call (`sqrt(2.0)`) is refused.
  Fixtures: `sqrt(2.0)` with '2.0', `exp(0.5)`, `sqrt((2.0))`, `foo(0.5, x)`, `foo(x, 0.5)`, `np.float64(0.5)`,
  recorded 'sqrt(2.0)', `(int)0.5` (refused); `Float64(0.5)`, `Float32(0.5)` (listed, narrowing), `T(0.5)`,
  `float(0.5)`, `(double)0.5`, `(float)0.5`, `real(0.5, 4)`, `REAL(0.5, kind=dp)` (accepted).

4b SIGN LOST (row maximal_literal_refusal, cause "sign lost", counted). Checked on the same occurrences as 4a, for a
  recorded text with no leading '-': if the nearest token left of the occurrence (whitespace skipped, same line)
  is '-' (unary or binary; Julia `.-` too) -> refused. In step code, where the occurrence is an alpha or a beta
  factor joined by '*' to a chain on its left, the token left of the chain's first element is checked instead
  (`u0 - dt*0.5*L(u0)`), and a literal multiplying (directly, in its chain) a bracketed group with a top-level '-'
  is refused too (`0.5*(u0 - dt*L(u0))`: the sign of a term inside the group is not the literal's). A recorded
  '-0.5' at `[-0.5, 1.0]` is accepted (its occurrence includes the sign). `[- 0.5]` with '-0.5' recorded is a
  verbatim_refusal (G2 checks the text as written; the existing rule, unchanged: no whitespace normalisation),
  and with '0.5' recorded it is "sign lost" (G10 also refuses the '-' next to it: both causes are listed).
  The cause of a maximal_literal_refusal row is the first of "sign lost", "literal inside call", then G10's tag.

B2 FACTOR HIDDEN IN A NAME (step code). A factor can hide inside a name bound on another line (`h2 = half*h`, then
  `0.5*h2*L(u)`: the code computes 0.25*h, beta reads 0.5, and G11 never sees the half). Every bare name element
  (no call, no subscript; the names inside a bracketed group or call arguments are not elements) of the chain of
  the step-code exception, the single operand included, is looked up in the binding scan of G13 (same view, same
  binding definition): if the file binds it to an expression holding a numeric literal or another name the file
  binds -> outside_input_form, cause "factor hidden in name", counted per repository. Names with no binding in the
  file (arguments such as dt, u) pass.
  STAGE-VECTOR EXEMPTION. A chain name (alpha or beta side) is exempt ONLY if it is a STAGE VECTOR of the same
  artifact, defined mechanically per file: (a) a name bound (G13 binding definition) by a statement that spans a
  STAGE LINE, i.e. a line that an entry of this artifact cites (`u1` in `u1 = 1.0*u0 + dt*L(u0)`); or (b) the
  STEP INPUT of the first stage (the line of alpha[1][0], else of beta[1][0]): the single bare name of the
  '*'-chain of alpha[1][0] (`u0` in `1.0*u0`), else the bare name that is the whole first additive term of the
  expression bound on that line (`un` in `u1 = un + dt*L(un)`). For a stage vector the bindings on stage lines are
  not read; its other bindings ARE read with the rule above, except that naming another stage vector there is not
  a bound name (`u1 = 0.5*u1` off the stage lines refuses u1: cause "factor hidden in name: stage vector", none
  expected). Every other chain name goes through B2 unchanged: a helper `w = 0.5*u1` on a line the artifact does
  not cite, then `u2 = 0.5*u0 + 0.5*w + ...`, is refused (cause "factor hidden in name"). A helper bound on a
  stage line itself is exempt by (a); its literals lie on a cited line, so G11 makes an entry consume them.
  Consequence, stated: a step input bound off the stage lines to a name the file also binds (`u0 = u` and later
  `u = u3`, u not a stage vector) is refused.

G13 BOUND ONCE (requirement 15). For every entry with a via_name, the bindings of that exact identifier are counted
  in the WHOLE file, in the code view after the G11 lexical pass (comments and strings stripped). A binding is the
  identifier as the target of an assignment or declaration: a top-level `=` of a statement (not `==`, `<=`, `>=`,
  `!=`, `=>`, Fortran `/=`; compound `+=` etc., Julia `.=` and Python `:=` count), with targets: Python/Julia the
  comma-separated targets before the first `=` (tuple targets; `a = b = 0.5` binds both), a Python annotation
  `a: float =`, after a compound-statement colon (`if x: a = 1`); Julia `const`/`local`/`global` prefixes and
  `name::T`; C/C++ the declarator before each `=` of a declaration list (`const double a = 0.5, b = 0.25;`) or of
  an assignment; Fortran `name =`, the names of a `::` declaration list (`real(dp), parameter :: a = 0.5_dp,
  b = ..`), and `parameter (name = ..., name2 = ...)`. A target ending in a subscript or call is an element, not a
  binding of the name. `=` inside brackets is a keyword argument/default, not a binding (it is recorded for R18
  (b)). Fortran names compare case-insensitively. Statements: Python ends at a line end outside brackets without
  a trailing `\\`, Julia at a line end outside brackets, C at `;` or a block brace (an initializer brace after
  `=` or `(` is a bracket) or the end of a `#` line, Fortran at a line end without `&` continuation (free form) or
  column-6 continuation (fixed form; columns 1-6 are blanked for the scan); `;` ends a statement everywhere.
  More than one binding -> outside_input_form "name bound more than once", whatever the record says. No binding,
  or a single binding whose statement does not span the entry's line -> outside_input_form "name not resolved in
  the file". A single binding whose bound expression is not a literal (numeric literal tokens combined only by
  + - * / and parentheses; `h2 = half*h` is not) -> outside_input_form "bound value not a literal". For an
  INACTIVE artifact the view is the inactive-mode view of the block it sits in (its lines extended over adjacent
  comment-only lines, and every comment or docstring touching them), so bindings inside the same inactive block
  count too (a docstring tableau binding a21 twice is refused); a binding inside a commented-out block does not
  count for an active artifact. G13 refusals are counted per repository.

R18 OCCURRENCE REUSE (requirement 18). One source occurrence (file, line, column span, text) may be bound to at most
  one claimant (entry text or non-bare factor) of an artifact. Claimants are grouped by (file, line, text) and
  assigned to distinct token-aligned occurrences of their text in the code view (the occurrences G10 examines); if
  no such assignment exists -> outside_input_form "occurrence reused", counted. ABSOLUTE for Butcher A/b/c. In
  Shu-Osher form the ONLY allowed reuse: a literal that multiplies (by `*`, nothing else in the chain) exactly one
  bracketed group may feed exactly the alpha/beta positions of the terms inside that group: as many claimants as
  the group has top-level additive terms, all alpha texts or beta factors of the same stage i
  (`0.25*(u1 + dt*L(u1))` feeds alpha[2][1] and beta[2][1]); counted ("group multipliers shared"). Equal values at
  distinct occurrences are fine; the column span is part of the key, so `0.5, 0.5` on one line are two
  occurrences. (a) Loader-filled structural zeros have no occurrence and are exempt. (b) A keyword default
  feeding several positions: computed entries are not claimants here; a computed entry whose text names a
  keyword-default name that another computed entry of the artifact also names is outside_input_form "computed
  via shared default"; claimants whose reused occurrence is the value of a keyword argument/default are refused
  under "computed via shared default", not "occurrence reused" (no double count). (c) is the column-span key.
  Also refused here: one factor list recording one occurrence twice (two claimants of one position).

SHAPE: out-of-shape positions (padding). A recorded position outside the shape of an explicit s-stage method (A[i][j]
  with j >= i or i > s or j > s; b, b_hat, c with i > s; alpha/beta[i][k] with i > s or k >= i) goes through
  every guard like any entry; after the mapping, a value exactly zero is a structural zero (dropped from the item,
  counted per repository as "padding zeros"); any other value (nonzero, or a box) -> outside_input_form
  "out-of-shape nonzero". The typed item's A holds "0" on and above the diagonal.

WRAPPERS (requirement 17, report only). An entry (text or non-bare factor) that is the SOLE argument of a call
  (`TF(0.5)`, `Number(1.0 / 2.0)`, `Float32(..)`, `T(..)`, Fortran also `real(.., 4)` with a kind argument) or
  the operand of a C cast `(float)0.5`, either as its recorded text or around its occurrence in the code, is
  listed with the wrapper name and the adjudicator's `computed` flag. Precision-narrowing: Float32, Float16, half,
  bfloat16, sngl, C float casts and `float(..)`, Fortran real(..) with no kind or a single-precision kind (4, sp,
  real32, c_float, r4, rsp, single). No guard reads this list.

CAUSES (cause tags). Every refusal row carries `cause` (the first entry of `causes`, the causes of its own row) and
  `all_causes` (the causes of every row whose guards fail): schema_refusal "G1 invented off-schema field" (any
  unknown field) or "G1 schema other"; verbatim_refusal "G3 bare unit" or "G2 verbatim"; maximal_literal_refusal
  in the order "sign lost" (4b), "literal inside call" (4a), "G10 '/'" or "G10 other"; coverage_refusal "G11
  no_code", "G11 <form>" when every offending token (unconsumed, or an RHS subscript that matches no position) is
  one of the forms the lexical pass does not exclude (Fortran fixed-form label (cols 1-5), continuation (col 6),
  past col 72; C++ template argument; Cython declarator), else "G11 RHS subscript" or "G11 other"; incomplete "G8
  incomplete"; outside_input_form in the order G13 ("G13 name bound more than once", "G13 bound value not a
  literal", "G13 name not resolved in the file"), "factor hidden in name", "factor hidden in name: stage vector"
  (B2), "occurrence reused", "computed via shared default", "out-of-shape nonzero", then the mapping's causes
  ("computed", "outside the given files", "typed_entry refused the literal form: <form>" with form
  "Fortran 1.d0-style", "trailing dot", "digit separators", "hex" or "other", "exponent rewrite loses the box",
  "arithmetic or other form", "quotient (...)", "step-code product with a box factor", "other"). The literal-form
  causes come from OUR pinned parser, not from the repository.

THE LABEL FIELD. The collector's identifier label of an artifact is whitelisted by G1 and never read: rows, guards and
  typed objects are byte-identical whatever it holds (tests/test_loader_followup.py, with a mutation check). The
  loader also reports, per artifact, `computed_by_name` (computed entries whose text is a bare name: per-file name
  resolution) and passes the adjudicator's `doc_code_mismatch` through for the report's requirement 16.

G11 LITERAL COVERAGE (all type-T artifacts). Every numeric literal token inside the artifact's `lines` range, plus
  each entry's own line, must be consumed by an entry or factor text: token-level, by position on the line, not
  by value. Each entry text and each non-bare factor is one claimant that occupies one token-aligned occurrence
  of its text starting on its own line and consumes the value tokens inside it; one claimant cannot occupy two
  places, so two `0.5` tokens need two `0.5` claimants. Whether two claimants may share one token is R18's rule,
  not G11's. Otherwise coverage_refusal, with the unconsumed tokens.
  LEXICAL PASS first, the same pass for all four exclusions below:
  (i) comments stripped per language: C/C++/CUDA `//`, `/* */`; Fortran `!` outside strings, and in fixed form
      (.f, .for, .f77, any case) a `c`, `C`, `*` or `!` in column 1; Python `#`; Julia `#` and nested `#= =#`.
  (d) string literals and Python/Julia docstrings stripped in the same pass, WHOLE string tokens only: Python
      '..', "..", triple-quoted, prefixes r/b/f/u (and rb, br, fr, rf); Julia "..", triple-quoted, char literals
      (a `'` right after a name, a closing bracket, a digit, `.` or `'` is the transpose operator); C strings and
      char literals (and R"(..)"); Fortran '..' and "..". A `lines` range that is empty of code after stripping
      -> coverage_refusal with reason `no_code` (no artifact), never a pass.
      For `inactive` artifacts (commented-out code, docstring tables) the pass instead removes only the comment
      markers (the marker run, e.g. `//`, `///`, `#`, `!>`, a fixed-form column-1 `c`, `/*`, `*/` and the leading
      `*` of block-comment lines) and the enclosing docstring's delimiters, of the comments and docstrings that
      touch the artifact's lines, then tokenises the remaining text as code of that language (comments and strings
      inside it are stripped again); the counts of this mode are reported separately.
  (ii) integer subscripts on an assignment LHS ONLY: integer literals inside name(...)/name[...] left of the first
      top-level assignment operator (`=`, `.=`, `+=`, ...; not `==`, `<=`, `>=`, `!=`, `=>`, Fortran `/=`; not
      inside brackets, so not the `=` of a keyword argument). RHS subscripts and offsets (u(i-1), u[j+2], U[0])
      are NEVER excluded: an integer in an RHS subscript (`[...]` after a name in C, Python and Julia; `(...)` after
      a name in Fortran) is consumed only if it equals a component of the recorded position of an entry/factor on
      that same line, in the artifact's base. Components are the positions' 0-based indices: Butcher A[i][j]
      gives i-1 and j-1, b[i]/b_hat[i]/c[i] give i-1; Shu-Osher alpha[i][k]/beta[i][k] give i and k (stage
      vectors u(0)..u(s)). Base 0 compares the integer with a component, base 1 with a component + 1. The base is
      fixed ONCE per artifact: the frozen schema has no structured field stating a convention, so it is taken from
      the artifact's first RHS-subscript integer that matches under exactly one base (if none decides, base 0 if
      every one matches under it, else base 1); a token that matches only under the other base -> refusal
      (`base_conflict`): choosing the base per line doubles the chance of a spurious match, which this guard exists
      to stop. The base used is recorded and counted. A step-code line whose RHS stage index matches no component
      -> refusal (the T analogue of a stencil offset that disagrees with its recorded position).
  (iii) shape/type parameters only INSIDE type-parameter brackets or declaration shape specs: Julia `{...}` right
      after a name (SMatrix{4,4,Float64}); Fortran dimension(...), real(8)/integer(4)/... kind parentheses,
      real*8-style lengths, kind=8, len=.., and the declarator shapes of a declaration (after `::` up to its `=`,
      or a whole old-style declaration line); C array sizes in a declarator (`double a[4][4]`). The values of
      `SMatrix{4,4}(...)` stay on the range.
  TOKENIZER, one literal each: Fortran `0.5d0`, `1.5d-3`, `1.0_dp`, `1.0_rk`, `0.5_wp` (the kind suffix is part of
  the token, never a free integer); C `1.0f`, `2.0L`, `3u`; Julia `1//2` (one rational token), `2.0f0`, `1e-3`,
  `0x1p-3` (hex -> a token, consumed or refused); Python `1e-3`, `1_000.0`. Exponents in code (`x^2`, `dt**2`,
  `pow(x,2)`) are literals: consumed or refused, never excluded.
  Reported per run: artifacts refused by G11 alone; hit counts of (i), (d), (ii), (iii); inactive-mode count.
  A hit of (i) or (d) is a literal token of the raw text on the artifact's lines that the pass removed, counted
  under (i) if it stood in a comment and under (d) if in a string; a hit of (ii) or (iii) is an integer token so
  classified. `no_code` applies to active artifacts (an inactive range is read as code by construction).
  Not excluded, so consumed or refused (stated, not fixed here): Fortran fixed-form statement labels (columns
  1-5), continuation marks in column 6 and sequence numbers past column 72; C++ template arguments
  (std::array<double, 4>); Cython declarators in .pyx files (read as Python).

MAPPING (prereg s3.3), after the guards pass. Each entry text (its resolved literal for a via_name entry) ->
  - a reading-rule literal -> typed_entry(text, S) as written (physverify/typed_entry.py; a bare point such as
    "1." is refused there and is outside the input form);
  - a quotient of two reading-rule literals ("1.0/6.0", Julia "1//6", optional parentheses around each operand)
    -> exact iff both operands are exact, else outside_input_form;
  - a decimal exponent ("1.5e-3", "1.5d-3", Julia "2.0f0") is rewritten by moving the point, keeping the
    significant digits and the place of the last digit ("0.0015"), counted; if the last digit would land left of
    the point with S or more significant digits no decimal text keeps its box: outside_input_form;
  - kind suffixes (Fortran "_dp", "_8", and "d0") and C suffixes ("f", "L", "u") are stripped, counted;
  - an integer quotient in a language where it truncates (C, C++, CUDA, Fortran: `1/6` with both operands integer;
    Python 2 is not detectable and not flagged) is counted and LISTED, and the rational reading is used (s3.3);
  - a step-code beta is the product of its factors: all exact -> the exact product; exactly one box factor and all
    others exactly 1 -> that box; anything else -> outside_input_form (counted);
  - `computed: true`, `outside: true`, an unresolvable name (G13), any other arithmetic -> outside_input_form.
  outside_input_form is the row of any failure of G13, B2, R18, SHAPE or the mapping.
  An embedded pair gives two typed objects (A, b) and (A, b_hat), ids `<artifact>.b` and `<artifact>.bhat`.
  The typed object is the item form of benchmark/crosscheck_rk (make_items.py / run.py): {"id", "form", "raw",
  "stages", "known_order": None, "variant": "original"}, raw = {"A", "b"} (s x s, structural zeros "0") or
  {"alpha", "beta"} (row i has i entries), every entry its reading text, so run.typed_input takes it unchanged.

SEEN (typed artifacts only): tools/seen_match.match against every item of benchmark/crosscheck_rk/items.jsonl
({form: raw}); SEEN.jsonl rows carry only their normalized form, so they are compared as
benchmark/crosscheck_rk/make_seen.py compares such rows (seen_match._forms_meet in the canonical stage order).
"""

from __future__ import annotations

import argparse
import bisect
import json
import re
import subprocess
import sys
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
for _p in (str(ROOT), str(ROOT / "tools")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from physverify.typed_entry import typed_entry          # noqa: E402
import seen_match as SEENM                               # noqa: E402

ROWS = ("not_type_T", "schema_refusal", "verbatim_refusal", "maximal_literal_refusal", "coverage_refusal",
        "incomplete", "outside_input_form", "typed")
GUARD_OF_ROW = {"schema_refusal": "G1", "verbatim_refusal": "G2", "maximal_literal_refusal": "G10",
                "coverage_refusal": "G11", "incomplete": "G8", "outside_input_form": "mapping"}

# ---------------------------------------------------------------- G1: the schema whitelist

RECORD_FIELDS = {"repository", "commit", "regions", "counts", "matching", "unmatched"}
REGION_FIELDS = {"id", "outcome", "reason", "note", "artifacts"}
ARTIFACT_FIELDS = {"artifact_id", "form", "type_T", "step_code", "inactive", "name_in_code", "file", "lines",
                   "stages", "embedded_pair", "entries", "implicit_zeros", "attached_text", "remarks",
                   "found_by_adjudicator", "ambiguous", "doc_code_mismatch", "note"}
ENTRY_FIELDS = {"pos", "text", "factors", "file", "line", "via_name", "computed", "outside"}
VIA_FIELDS = {"name", "line"}
ATTACHED_FIELDS = {"file", "lines", "text"}
MATCHING_FIELDS = {"artifact_id", "P_id", "Q_id", "L_id"}
UNMATCHED_FIELDS = {"P", "Q", "L"}
COUNT_FIELDS = {"regions", "with_artifacts", "passover_by_reason", "artifacts", "artifacts_type_T", "step_code",
                "inactive", "entries", "computed_entries", "found_by_adjudicator", "ambiguous", "doc_code_mismatch"}

_POS_2 = re.compile(r"(A|alpha|beta)\[(\d+)\]\[(\d+)\]")
_POS_1 = re.compile(r"(b|b_hat|c)\[(\d+)\]")


def _unknown(obj, allowed, where):
    if not isinstance(obj, dict):
        return [f"{where}: not an object"]
    return [f"{where}: unknown field '{k}'" for k in sorted(set(obj) - allowed)]


def record_schema(record) -> tuple[list, dict]:
    """(record-level problems, {region index: region-level problems})."""
    rec = _unknown(record, RECORD_FIELDS, "record")
    for k, allowed in (("counts", COUNT_FIELDS), ("unmatched", UNMATCHED_FIELDS)):
        if isinstance(record, dict) and record.get(k) is not None:
            rec += _unknown(record[k], allowed, k)
    if isinstance(record, dict):
        for n, m in enumerate(record.get("matching") or []):
            rec += _unknown(m, MATCHING_FIELDS, f"matching[{n}]")
    reg = {}
    regions = record.get("regions") if isinstance(record, dict) else None
    if not isinstance(regions, list):
        rec.append("record: 'regions' missing or not a list")
        return rec, reg
    for n, r in enumerate(regions):
        reg[n] = _unknown(r, REGION_FIELDS, f"region {r.get('id') if isinstance(r, dict) else n}")
    return rec, reg


def parse_pos(pos):
    """('A', i, j) | ('b', i, None) | ... or None."""
    if not isinstance(pos, str):
        return None
    m = _POS_2.fullmatch(pos)
    if m:
        return (m[1], int(m[2]), int(m[3]))
    m = _POS_1.fullmatch(pos)
    if m:
        return (m[1], int(m[2]), None)
    return None


def artifact_schema(a) -> list:
    """G1 at artifact and entry level (unknown fields, required fields, types, positions)."""
    out = _unknown(a, ARTIFACT_FIELDS, "artifact")
    if not isinstance(a, dict):
        return out
    for k in ("artifact_id", "form", "type_T", "file", "lines", "stages", "entries"):
        if k not in a:
            out.append(f"artifact: required field '{k}' missing")
    types = {"artifact_id": str, "form": str, "type_T": bool, "step_code": bool, "inactive": bool, "file": str,
             "embedded_pair": bool, "found_by_adjudicator": bool, "ambiguous": bool, "entries": list,
             "attached_text": list}
    for k, t in types.items():
        if a.get(k) is not None and not isinstance(a[k], t):
            out.append(f"artifact: field '{k}' is not {t.__name__}")
    if a.get("stages") is not None and (not isinstance(a["stages"], int) or isinstance(a["stages"], bool)
                                        or a["stages"] < 1):
        out.append("artifact: 'stages' is not a positive integer")
    ln = a.get("lines")
    if ln is not None and not (isinstance(ln, list) and len(ln) == 2 and all(isinstance(x, int) for x in ln)
                               and 1 <= ln[0] <= ln[1]):
        out.append("artifact: 'lines' is not [first, last]")
    for n, t in enumerate(a.get("attached_text") or []):
        out += _unknown(t, ATTACHED_FIELDS, f"attached_text[{n}]")
    if a.get("form") not in ("butcher", "shu_osher"):
        out.append(f"artifact: type-T form {a.get('form')!r} is not butcher or shu_osher")
        return out
    s = a.get("stages") if isinstance(a.get("stages"), int) else None
    seen = set()
    for n, e in enumerate(a.get("entries") or []):
        w = f"entry {n} ({e.get('pos') if isinstance(e, dict) else '?'})"
        out += _unknown(e, ENTRY_FIELDS, w)
        if not isinstance(e, dict):
            continue
        for k in ("pos", "text", "file", "line"):
            if k not in e:
                out.append(f"{w}: required field '{k}' missing")
        if "text" in e and not isinstance(e["text"], str):
            out.append(f"{w}: 'text' is not a string")
        if "line" in e and (not isinstance(e["line"], int) or isinstance(e["line"], bool) or e["line"] < 1):
            out.append(f"{w}: 'line' is not a positive integer")
        if "file" in e and not isinstance(e["file"], str):
            out.append(f"{w}: 'file' is not a string")
        for k in ("computed", "outside"):
            if e.get(k) is not None and not isinstance(e[k], bool):
                out.append(f"{w}: '{k}' is not a bool")
        if e.get("via_name") is not None:
            v = e["via_name"]
            out += _unknown(v, VIA_FIELDS, f"{w} via_name")
            if not (isinstance(v, dict) and isinstance(v.get("name"), str) and isinstance(v.get("line"), int)):
                out.append(f"{w}: via_name needs a name (str) and a line (int)")
        p = parse_pos(e.get("pos"))
        if p is None:
            out.append(f"{w}: pos {e.get('pos')!r} is not of the schema's forms")
            continue
        key, i, j = p
        if a["form"] == "butcher" and key not in ("A", "b", "b_hat", "c"):
            out.append(f"{w}: {key} in a Butcher artifact")
        if a["form"] == "shu_osher" and key not in ("alpha", "beta"):
            out.append(f"{w}: {key} in a Shu-Osher artifact")
        if s is not None:
            if key in ("alpha", "beta"):
                ok = 1 <= i
            elif key == "A":
                ok = 1 <= i and 1 <= j
            else:
                ok = 1 <= i
            if not ok:
                out.append(f"{w}: position out of range for {s} stages")
        if p in seen:
            out.append(f"{w}: position recorded twice")
        seen.add(p)
        if key == "b_hat" and not a.get("embedded_pair"):
            out.append(f"{w}: b_hat without embedded_pair")
        if "factors" in e:
            f = e["factors"]
            if not (isinstance(f, list) and f and all(isinstance(x, str) for x in f)):
                out.append(f"{w}: 'factors' is not a non-empty list of strings")
            if key != "beta" or not a.get("step_code"):
                out.append(f"{w}: 'factors' outside a step-code beta")
    return out


# ---------------------------------------------------------------- source access

class GitSource:
    """Reads files ONLY as `git -C clone show commit:path` (never the working tree); cached."""

    def __init__(self, clone: Path, commit: str):
        self.clone, self.commit, self.cache = Path(clone), commit, {}

    def has_commit(self) -> bool:
        p = subprocess.run(["git", "-C", str(self.clone), "cat-file", "-e", f"{self.commit}^{{commit}}"],
                           capture_output=True)
        return p.returncode == 0

    def __call__(self, path: str):
        if path not in self.cache:
            p = subprocess.run(["git", "-C", str(self.clone), "show", f"{self.commit}:{path}"], capture_output=True)
            if p.returncode != 0:
                self.cache[path] = None
            else:
                try:
                    self.cache[path] = p.stdout.decode("utf-8")
                except UnicodeDecodeError:
                    self.cache[path] = p.stdout.decode("latin-1")
        return self.cache[path]


# ---------------------------------------------------------------- languages and the lexical pass

LANG_BY_EXT = {".py": "python", ".pyx": "python", ".jl": "julia",
               ".c": "c", ".h": "c", ".cc": "c", ".cpp": "c", ".cxx": "c", ".c++": "c", ".hh": "c", ".hpp": "c",
               ".hxx": "c", ".cu": "c", ".cuh": "c",
               ".f": "fortran_fixed", ".for": "fortran_fixed", ".f77": "fortran_fixed",
               ".f90": "fortran", ".f95": "fortran", ".f03": "fortran", ".f08": "fortran"}


def lang_of(path: str) -> str | None:
    return LANG_BY_EXT.get(Path(path).suffix.lower())


@dataclass
class Span:
    start: int
    end: int
    kind: str                    # comment | string | docstring
    markers: list = field(default_factory=list)   # [(s, e)] removed in inactive mode


def _close(t, j, q, multiline, doubled=False):
    """End offset (after the closing quote q) of a string body starting at j; unterminated -> line end."""
    n = len(t)
    k = j
    while k < n:
        c = t[k]
        if c == "\\" and not doubled:
            k += 2
            continue
        if t.startswith(q, k):
            if doubled and t.startswith(q + q, k):
                k += 2 * len(q)
                continue
            return k + len(q), True
        if c == "\n" and not multiline:
            return k, False
        k += 1
    return n, False


def _string_span(t, i, body_start, q, kind, multiline, doubled=False):
    end, closed = _close(t, body_start, q, multiline, doubled)
    marks = [(i, body_start)] + ([(end - len(q), end)] if closed else [])
    return Span(i, end, kind, marks), end


_PY_STR = re.compile(r"(?i)(?:rb|br|fr|rf|r|b|u|f)?('''|\"\"\"|'|\")")


def _lex_python(t):
    spans, i, n = [], 0, len(t)
    while i < n:
        c = t[i]
        if c == "#":
            j = t.find("\n", i)
            j = n if j < 0 else j
            k = i
            while k < j and t[k] == "#":
                k += 1
            spans.append(Span(i, j, "comment", [(i, k)]))
            i = j
            continue
        if c in "'\"" or (c.isalpha() and (i == 0 or not (t[i - 1].isalnum() or t[i - 1] == "_"))):
            m = _PY_STR.match(t, i)
            if m:
                q = m[1]
                sp, i = _string_span(t, i, m.end(), q, "docstring" if len(q) == 3 else "string", len(q) == 3)
                spans.append(sp)
                continue
        if c.isalnum() or c == "_":
            j = i
            while j < n and (t[j].isalnum() or t[j] == "_"):
                j += 1
            i = j
            continue
        i += 1
    return spans


_JL_CHAR = re.compile(r"'(?:\\[^'\n]{1,10}|[^'\\\n])'")


def _lex_julia(t):
    spans, i, n = [], 0, len(t)
    while i < n:
        c = t[i]
        if t.startswith("#=", i):
            depth, k, marks = 1, i + 2, [(i, i + 2)]
            while k < n and depth:
                if t.startswith("#=", k):
                    depth += 1
                    marks.append((k, k + 2))
                    k += 2
                elif t.startswith("=#", k):
                    depth -= 1
                    marks.append((k, k + 2))
                    k += 2
                else:
                    k += 1
            spans.append(Span(i, k, "comment", marks))
            i = k
            continue
        if c == "#":
            j = t.find("\n", i)
            j = n if j < 0 else j
            k = i
            while k < j and t[k] == "#":
                k += 1
            spans.append(Span(i, j, "comment", [(i, k)]))
            i = j
            continue
        if t.startswith('"""', i):
            sp, i = _string_span(t, i, i + 3, '"""', "docstring", True)
            spans.append(sp)
            continue
        if c == '"':
            sp, i = _string_span(t, i, i + 1, '"', "string", True)
            spans.append(sp)
            continue
        if c == "'":
            prev = t[i - 1] if i else ""
            if prev and (prev.isalnum() or prev in "_)]}'."):
                i += 1                                   # transpose
                continue
            m = _JL_CHAR.match(t, i)
            if m:
                spans.append(Span(i, m.end(), "string", [(i, i + 1), (m.end() - 1, m.end())]))
                i = m.end()
                continue
            i += 1
            continue
        if c.isalnum() or c == "_":
            j = i
            while j < n and (t[j].isalnum() or t[j] == "_"):
                j += 1
            i = j
            continue
        i += 1
    return spans


_C_RAW = re.compile(r'R"([^()\\ \n]{0,16})\(')


def _lex_c(t):
    spans, i, n = [], 0, len(t)
    while i < n:
        c = t[i]
        if t.startswith("//", i):
            j = t.find("\n", i)
            j = n if j < 0 else j
            k = i + 2
            while k < j and t[k] in "/!<":
                k += 1
            spans.append(Span(i, j, "comment", [(i, k)]))
            i = j
            continue
        if t.startswith("/*", i):
            j = t.find("*/", i + 2)
            end = n if j < 0 else j + 2
            k = i + 2
            while k < end and t[k] in "*!<" and not t.startswith("*/", k):
                k += 1
            marks = [(i, k)]
            if j >= 0:
                marks.append((j, j + 2))
            for m in re.finditer(r"\n([ \t]*)\*(?!/)", t[i:j if j >= 0 else n]):
                s = i + m.start(1) + len(m[1]) + 1
                marks.append((s, s + 1))
            spans.append(Span(i, end, "comment", marks))
            i = end
            continue
        if c == "R" and (i == 0 or not (t[i - 1].isalnum() or t[i - 1] == "_")):
            m = _C_RAW.match(t, i)
            if m:
                close = ")" + m[1] + '"'
                j = t.find(close, m.end())
                end = n if j < 0 else j + len(close)
                spans.append(Span(i, end, "string", [(i, m.end())] + ([(j, end)] if j >= 0 else [])))
                i = end
                continue
        if c == '"':
            sp, i = _string_span(t, i, i + 1, '"', "string", False)
            spans.append(sp)
            continue
        if c == "'":
            prev = t[i - 1] if i else ""
            if prev and (prev.isalnum() or prev == "_"):
                i += 1                                   # digit separator or similar
                continue
            sp, i = _string_span(t, i, i + 1, "'", "string", False)
            spans.append(sp)
            continue
        if c.isalnum() or c == "_":
            j = i
            while j < n and (t[j].isalnum() or t[j] == "_"):
                j += 1
            i = j
            continue
        i += 1
    return spans


def _lex_fortran(t, fixed):
    spans, pos = [], 0
    for line in t.split("\n"):
        ls = pos
        pos += len(line) + 1
        if fixed and line[:1] in ("c", "C", "*", "!"):
            k = 1
            while k < len(line) and line[k] in "!><$":
                k += 1
            spans.append(Span(ls, ls + len(line), "comment", [(ls, ls + k)]))
            continue
        i = 0
        while i < len(line):
            c = line[i]
            if c in "'\"":
                sp, end = _string_span(t, ls + i, ls + i + 1, c, "string", False, doubled=True)
                spans.append(sp)
                i = end - ls
                continue
            if c == "!":
                k = i + 1
                while k < len(line) and line[k] in "!><$":
                    k += 1
                spans.append(Span(ls + i, ls + len(line), "comment", [(ls + i, ls + k)]))
                break
            i += 1
    return spans


def lex(text: str, lang: str) -> list:
    """Comment and string spans of one file (the lexical pass of G11 (i) and (d))."""
    if lang == "python":
        return _lex_python(text)
    if lang == "julia":
        return _lex_julia(text)
    if lang == "c":
        return _lex_c(text)
    if lang in ("fortran", "fortran_fixed"):
        return _lex_fortran(text, lang == "fortran_fixed")
    raise ValueError(f"no lexer for {lang!r}")


def _blank(text, ranges):
    """text with the characters of ranges replaced by spaces (newlines kept, so offsets and lines stay)."""
    if not ranges:
        return text
    out, last = [], 0
    for s, e in sorted(ranges):
        if s < last:
            s = last
        if e <= s:
            continue
        out.append(text[last:s])
        out.append(re.sub(r"[^\n]", " ", text[s:e]))
        last = e
    out.append(text[last:])
    return "".join(out)


class FileText:
    """One source file: raw text, line offsets, language, lexical spans, the code view(s)."""

    def __init__(self, path, text):
        self.path, self.text = path, text
        self.lang = lang_of(path)
        self.starts = [0] + [m.end() for m in re.finditer("\n", text)]
        self.spans = lex(text, self.lang) if self.lang else []
        self.span_starts = [s.start for s in self.spans]
        self._active = None
        self._raw_tokens = None

    @property
    def nlines(self):
        return len(self.starts) - (1 if self.text.endswith("\n") else 0)

    def line_range(self, ln):
        """(start, end) offsets of 1-based line ln, without its newline."""
        s = self.starts[ln - 1]
        e = self.starts[ln] - 1 if ln < len(self.starts) else len(self.text)
        return s, e

    def line_of(self, off):
        return bisect.bisect_right(self.starts, off)

    def span_at(self, off):
        k = bisect.bisect_right(self.span_starts, off) - 1
        if k >= 0 and self.spans[k].start <= off < self.spans[k].end:
            return self.spans[k]
        return None

    def active_view(self):
        if self._active is None:
            self._active = _blank(self.text, [(s.start, s.end) for s in self.spans])
        return self._active

    def inactive_view(self, lines: set):
        """Remove only the markers of comments / the delimiters of docstrings touching `lines`, then re-lex."""
        ranges = [self.line_range(ln) for ln in sorted(lines) if 1 <= ln <= self.nlines]
        marks = []
        for sp in self.spans:
            if sp.kind == "string":
                continue
            if any(sp.start <= e and s < sp.end for s, e in ranges):
                marks += sp.markers
        t2 = _blank(self.text, marks)
        spans2 = lex(t2, self.lang)
        return _blank(t2, [(s.start, s.end) for s in spans2])

    def raw_tokens(self):
        if self._raw_tokens is None:
            self._raw_tokens = tokens(self.text, self.lang)
        return self._raw_tokens


# ---------------------------------------------------------------- the literal tokenizer (G11)

NUM = {
    "python": r"(?<![\w.])(?:0[xX][0-9a-fA-F_]+|0[oO][0-7_]+|0[bB][01_]+"
              r"|(?:\d[\d_]*(?:\.[\d_]*)?|\.\d[\d_]*)(?:[eE][+-]?\d[\d_]*)?[jJ]?)",
    "julia": r"(?<![\w.])(?:0x[0-9a-fA-F_]+(?:\.[0-9a-fA-F_]*)?(?:p[+-]?\d+)?|0b[01_]+|0o[0-7_]+"
             r"|\d[\d_]*//\d[\d_]*"
             r"|(?:\d[\d_]*(?:\.(?![.*/^+\-\\'=<>|&%!])[\d_]*)?|\.\d[\d_]*)(?:[eEf][+-]?\d+)?)",
    "c": r"(?<![\w.])(?:0[xX][0-9a-fA-F]+(?:\.[0-9a-fA-F]*)?(?:[pP][+-]?\d+)?[uUlL]*"
         r"|(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?[fFlLuU]*)",
    "fortran": r"(?<![\w])(?:(?:\d+(?:\.\d*)?|\.\d+)(?:[eEdDqQ][+-]?\d+)?(?:_\w+)?)",
}
NUM["fortran_fixed"] = NUM["fortran"]
_NUM_RE = {k: re.compile(v) for k, v in NUM.items()}
_INT_TOKEN = re.compile(r"\d[\d_]*")


@dataclass
class Tok:
    start: int
    end: int
    text: str
    cls: str = "value"          # value | lhs | shape | rhs_sub

    @property
    def is_int(self):
        return bool(_INT_TOKEN.fullmatch(self.text))


def tokens(text, lang):
    return [Tok(m.start(), m.end(), m[0]) for m in _NUM_RE[lang].finditer(text)]


# ---------------------------------------------------------------- per-line structure: (ii), (iii), RHS subscripts

_C_DECL = re.compile(
    r"\s*(?:(?:static|const|constexpr|extern|volatile|register|inline|unsigned|signed|long|short|struct)\s+)*"
    r"(?!(?:return|else|case|goto|delete|new|throw|sizeof|typedef|using)\b)"
    r"[A-Za-z_][\w:]*(?:\s*<[^<>;=]*>)?(?:\s*[*&]+\s*|\s+)[A-Za-z_]\w*\s*\[")
_F_TYPE = re.compile(r"(?i)\s*(?:real|integer|complex|logical|character|double\s+precision|dimension|type\s*\()"
                     r"(?=[\s(*,:]|$)")
_F_KEYWORD_PAREN = re.compile(r"(?i)\b(?:dimension|real|integer|complex|logical|character)\s*\(")
_F_STAR = re.compile(r"(?i)\b(?:real|integer|complex|logical|character)\s*\*\s*(\d+)")
_F_KINDLEN = re.compile(r"(?i)\b(?:kind|len)\s*=\s*(\d+)")
_WORD = re.compile(r"\w")


def _assign_pos(line, lang):
    """Offset of the first top-level assignment operator on the line, or None."""
    depth = 0
    for k, c in enumerate(line):
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif c == "=" and depth == 0:
            nxt = line[k + 1] if k + 1 < len(line) else ""
            prv = line[k - 1] if k else ""
            if nxt in "=>" or prv in "=<>!":
                continue
            if prv == "/" and lang.startswith("fortran"):
                continue
            return k
    return None


def _brackets(line):
    """For each offset: the stack of open brackets [(char, offset, after_name, glued)] in force there."""
    stack, out = [], []
    for k, c in enumerate(line):
        out.append(list(stack))
        if c in "([{":
            j = k - 1
            while j >= 0 and line[j] in " \t":
                j -= 1
            prev = line[j] if j >= 0 else ""
            after_name = bool(prev) and (prev.isalnum() or prev in "_]})")
            glued = j == k - 1 and bool(prev) and (prev.isalnum() or prev == "_")
            stack.append((c, k, after_name, glued))
        elif c in ")]}" and stack:
            stack.pop()
    return out


def classify_line(line, toks, lang):
    """Set Tok.cls for the tokens of one line (offsets relative to the line): 'shape' (iii), 'lhs' (ii),
    'rhs_sub' (an integer in an RHS subscript) or 'value'."""
    if not toks:
        return
    st = _brackets(line)
    ap = _assign_pos(line, lang)
    sub_open = "(" if lang.startswith("fortran") else "["
    shape_ranges = []          # (start, end, only integers inside parentheses count)
    if lang == "julia":
        for k, c in enumerate(line):
            if c == "{" and k and (line[k - 1].isalnum() or line[k - 1] == "_"):
                d, j = 0, k
                while j < len(line):
                    d += line[j] == "{"
                    d -= line[j] == "}"
                    if d == 0:
                        break
                    j += 1
                shape_ranges.append((k, j, False))
    elif lang == "c":
        if _C_DECL.match(line):
            stop = min([x for x in (ap, line.find(";")) if x is not None and x >= 0] or [len(line)])
            for k, c in enumerate(line[:stop]):
                if c == "[":
                    j = line.find("]", k)
                    shape_ranges.append((k, j if j >= 0 else len(line), False))
    elif lang.startswith("fortran"):
        for m in _F_STAR.finditer(line):
            shape_ranges.append((m.start(1), m.end(1), False))
        for m in _F_KINDLEN.finditer(line):
            shape_ranges.append((m.start(1), m.end(1), False))
        for m in _F_KEYWORD_PAREN.finditer(line):
            k = m.end() - 1
            d, j = 0, k
            while j < len(line):
                d += line[j] == "("
                d -= line[j] == ")"
                if d == 0:
                    break
                j += 1
            shape_ranges.append((k, j, False))
        dc = line.find("::")
        if dc >= 0 and _F_TYPE.match(line):
            stop = _assign_pos(line[dc + 2:], lang)
            stop = len(line) if stop is None else dc + 2 + stop
            shape_ranges.append((dc, stop, True))
        elif dc < 0 and _F_TYPE.match(line) and ap is None:
            shape_ranges.append((0, len(line), True))
    for t in toks:
        if not t.is_int:
            t.cls = "value"
            continue
        stack = st[t.start] if t.start < len(st) else []
        in_paren = any(c == "(" for c, *_ in stack)
        if any(s <= t.start < e and (in_paren or not paren_only) for s, e, paren_only in shape_ranges):
            t.cls = "shape"
        elif ap is not None and t.start < ap and any(c in "([" and an for c, _, an, _ in stack):
            t.cls = "lhs"
        elif stack and stack[-1][0] == sub_open and stack[-1][2]:
            t.cls = "rhs_sub"
        else:
            t.cls = "value"


# ---------------------------------------------------------------- occurrences

def occurrences(view, toks_sorted, starts_list, text, s0, e0):
    """Token-aligned occurrences [(s, e, [token indices])] of `text` in `view` starting in [s0, e0]."""
    out = []
    if not text:
        return out
    k = view.find(text, s0)
    while 0 <= k <= e0:
        e = k + len(text)
        ok = True
        if (text[0].isalnum() or text[0] in "_.") and k > 0 and (view[k - 1].isalnum() or view[k - 1] in "_."):
            ok = False
        if (text[-1].isalnum() or text[-1] in "_.") and e < len(view) and (view[e].isalnum() or view[e] == "_"):
            ok = False
        if ok:
            lo = bisect.bisect_left(starts_list, k)
            # a token starting before k may still reach into [k, e)
            idx = []
            j = lo - 1
            if j >= 0 and toks_sorted[j].end > k:
                ok = False
            j = lo
            while ok and j < len(toks_sorted) and toks_sorted[j].start < e:
                if toks_sorted[j].end > e:
                    ok = False
                idx.append(j)
                j += 1
            if ok:
                out.append((k, e, idx))
        k = view.find(text, k + 1)
    return out


# ---------------------------------------------------------------- mapping (s3.3)

class Outside(Exception):
    """A refusal to outside_input_form; `kind` is its cause bucket, `form` the literal-form sub-bucket."""

    def __init__(self, msg, kind="other", form=None):
        super().__init__(msg)
        self.kind, self.form = kind, form


_NUMERIC_LOOKING = re.compile(r"[+-]?(?:\d|\.\d)[\w.']*(?:[eEdDqQpP][+-]\d+[\w]*)?")


def literal_form(text, lang):
    """Sub-bucket of a literal our pinned parser (typed_entry / the reading rule) refuses: 'Fortran 1.d0-style',
    'trailing dot', 'digit separators', 'hex', 'other'."""
    t = text.strip().lstrip("+-")
    if re.fullmatch(r"0[xX][\w.+-]*", t):
        return "hex"
    if re.fullmatch(r"\d+\.[dDqQ][+-]?0+(?:_\w+)?", t):
        return "Fortran 1.d0-style"
    if re.search(r"\d'\d", t) or (not lang.startswith("fortran") and re.search(r"\d_\d|_\.|\._", t)):
        return "digit separators"
    if re.fullmatch(r"\d+\.(?:[fFlL]|_\w+)?", t):
        return "trailing dot"
    return "other"


_LIT = {
    "c": re.compile(r"([+-]?)(?:(\d+)(?:\.(\d*))?|\.(\d+))(?:([eE])([+-]?\d+))?([fFlLuU]*)"),
    "fortran": re.compile(r"([+-]?)(?:(\d+)(?:\.(\d*))?|\.(\d+))(?:([eEdDqQ])([+-]?\d+))?(_\w+)?"),
    "julia": re.compile(r"([+-]?)(?:(\d+)(?:\.(\d*))?|\.(\d+))(?:([eEf])([+-]?\d+))?()"),
    "python": re.compile(r"([+-]?)(?:(\d+)(?:\.(\d*))?|\.(\d+))(?:([eE])([+-]?\d+))?()"),
}
_LIT["fortran_fixed"] = _LIT["fortran"]
_JL_RAT = re.compile(r"([+-]?\d+)//(\d+)")
_INTLIT = re.compile(r"[+-]?\d+")


def _move_point(sign, ip, fp, exp, S):
    digits = (ip or "") + (fp or "")
    places = len(fp or "") - exp
    sig = len(digits.lstrip("0"))
    core = digits.lstrip("0") or "0"
    if places <= 0:
        if sig >= S:
            raise Outside("exponent rewrite: the last written digit lies left of the point and the literal has "
                          f">= {S} significant digits (no decimal text keeps its box)", "exponent")
        return sign + str(int(core) * 10 ** (-places))
    core = core.rjust(places + 1, "0")
    return f"{sign}{core[:-places]}.{core[-places:]}"


def map_literal(text, lang, S, notes):
    """One reading-rule literal (with suffix/exponent handling) -> its reading text; notes get 'rewrite'/'suffix'."""
    t = text.strip()
    if lang == "julia":
        m = _JL_RAT.fullmatch(t)
        if m:
            return f"{m[1]}/{m[2]}"
    m = _LIT[lang].fullmatch(t)
    if not m:
        if _NUMERIC_LOOKING.fullmatch(t):
            raise Outside(f"not a literal of the reading rule: {text!r}", "literal_form", literal_form(t, lang))
        raise Outside(f"arithmetic or other form outside the input form: {text!r}", "arithmetic")
    sign, ip, fp, fp2, elet, ex, suf = m.groups()
    if fp2 is not None:
        ip, fp = "", fp2
        bare_lead = True
    else:
        bare_lead = False
    reading = None
    if elet is not None:
        if elet in "dD" and ex in ("0", "+0", "-0"):
            notes.append(("suffix", f"{text} -> {elet}{ex} stripped"))
        else:
            reading = _move_point(sign, ip, fp, int(ex), S)
            notes.append(("rewrite", f"{text} -> {reading}"))
    if suf:
        notes.append(("suffix", f"{text} -> {suf} stripped"))
    if reading is None:
        if bare_lead:
            reading = f"{sign}.{fp}"
        elif fp is None:
            reading = f"{sign}{ip}"
        else:
            reading = f"{sign}{ip}.{fp}"
    try:
        typed_entry(reading, S)
    except ValueError as e:
        raise Outside(f"typed_entry refuses {reading!r} (from {text!r}): {e}", "literal_form",
                      literal_form(t, lang)) from None
    return reading


_QUOT = re.compile(r"(?:\((?P<a1>[^()/]+)\)|(?P<a2>[^()/]+?))\s*/\s*(?:\((?P<b1>[^()/]+)\)|(?P<b2>[^()/]+?))")


def frac_text(x: Fraction) -> str:
    return f"{x.numerator}/{x.denominator}"


def map_text(text, lang, S, notes):
    """Entry text -> (reading text, typed value) where typed value = ('exact', F) | ('box', lo, hi)."""
    t = text.strip()
    if "//" not in t or lang == "julia":
        try:
            r = map_literal(t, lang, S, notes)
            return r, typed_entry(r, S)
        except Outside:
            if "/" not in t:
                raise
    m = _QUOT.fullmatch(t)
    if not m or "//" in t:
        raise Outside(f"arithmetic or other form outside the input form: {text!r}", "arithmetic")
    a = (m["a1"] or m["a2"]).strip()
    b = (m["b1"] or m["b2"]).strip()
    sub = []
    ra, rb = map_literal(a, lang, S, sub), map_literal(b, lang, S, sub)
    ta, tb = typed_entry(ra, S), typed_entry(rb, S)
    if ta[0] != "exact" or tb[0] != "exact":
        raise Outside(f"quotient with a box operand: {text!r}", "quotient")
    if tb[1] == 0:
        raise Outside(f"quotient by zero: {text!r}", "quotient")
    if rb.startswith(("-", "+")):
        raise Outside(f"signed denominator: {text!r}", "quotient")
    notes.extend(sub)
    def bare_int(x):
        x = re.sub(r"_\w+$", "", x) if lang.startswith("fortran") else x.rstrip("uUlL")
        return bool(_INTLIT.fullmatch(x))
    if lang in ("c", "fortran", "fortran_fixed") and bare_int(a) and bare_int(b):
        notes.append(("integer_quotient", text))
    v = ta[1] / tb[1]
    return frac_text(v), ("exact", v)


# ---------------------------------------------------------------- the artifact evaluation

_CALL = re.compile(r"(?<![\w.>])(?:[A-Za-z_]\w*(?:\.|->))*(?P<op>[A-Za-z_]\w*)\s*\(")
_CALL_EXCLUDED = {"if", "for", "while", "switch", "return", "elif", "sizeof"}


def g3_line(code_line: str, lang: str) -> dict:
    """G3 (ii) and (iv) on ONE stripped line: {'ok', 'op', 'calls', 'reason'}."""
    calls = [m["op"] for m in _CALL.finditer(code_line) if m["op"] not in _CALL_EXCLUDED]
    if len(calls) != 1:
        return {"ok": False, "op": None, "calls": calls, "reason": f"{len(calls)} calls on the line (need exactly 1)"}
    op = calls[0]
    num = NUM[lang]
    r1 = re.compile(num + r"\s*\*\s*(?:[\w.]+(?:\.|->))*" + re.escape(op) + r"\s*\(")
    r2 = re.compile(re.escape(op) + r"\s*\([^;]*\)\s*\*\s*" + num)
    if r1.search(code_line) or r2.search(code_line):
        return {"ok": False, "op": op, "calls": calls, "reason": f"a numeric literal multiplies the call {op}(...)"}
    return {"ok": True, "op": op, "calls": calls, "reason": None}


def g11_token_form(f, t, view):
    """Cause bucket of a literal token G11 found consumed by no entry/factor: one of the forms the lexical pass does
    not exclude (Fortran fixed-form columns, C++ template arguments, Cython declarators), else 'other'."""
    ls = view.rfind("\n", 0, t.start) + 1
    le = view.find("\n", t.start)
    line = view[ls:le if le >= 0 else len(view)]
    col = t.start - ls
    if f.lang == "fortran_fixed":
        if col < 5:
            return "Fortran fixed-form label (cols 1-5)"
        if col == 5:
            return "Fortran fixed-form continuation (col 6)"
        if col >= 72:
            return "Fortran fixed-form past col 72"
    if f.lang == "c":
        d, k = 0, col - 1
        while k >= 0 and line[k] not in ";{}=()":
            if line[k] == ">":
                d += 1
            elif line[k] == "<":
                if d == 0:
                    break
                d -= 1
            k -= 1
        if k >= 0 and line[k] == "<" and re.search(r"[\w:]\s*$", line[:k]):
            j, d = col, 0
            while j < len(line) and line[j] not in ";{}=()":
                if line[j] == "<":
                    d += 1
                elif line[j] == ">":
                    if d == 0:
                        return "C++ template argument"
                    d -= 1
                j += 1
    if Path(f.path).suffix.lower() == ".pyx" and re.match(r"\s*(?:cdef|cpdef|ctypedef)\b", line):
        eq = _assign_pos(line, "python")
        if eq is None or col < eq:
            return "Cython declarator"
    return "other"


_MULS = ("**", "//", ".*", "./", ".^", "*", "/", "^")
_ADD = ("+", "-")


def _neighbor(view, pos, direction, lang, file: FileText):
    """Nearest token from pos (exclusive) in direction -1/+1 on the same line: (kind, text, offset, gap)."""
    n = len(view)
    k = pos - 1 if direction < 0 else pos
    gap = False
    while 0 <= k < n and view[k] in " \t\r":
        k += direction
        gap = True
    if k < 0 or k >= n or view[k] == "\n":
        return ("end", "", k, gap)
    c = view[k]
    two = view[k - 1:k + 1] if direction < 0 else view[k:k + 2]
    if lang.startswith("fortran") and c == "/":
        # (/ ... /) array constructors and DATA statement slashes are brackets
        j = k + direction
        while 0 <= j < n and view[j] in " \t":
            j += direction
        if 0 <= j < n and ((direction < 0 and view[j] == "(") or (direction > 0 and view[j] == ")")):
            return ("sep", "(/" if direction < 0 else "/)", k, gap)
        ln = file.line_of(k)
        if _in_data_statement(view, file, ln, lang):
            return ("sep", "/", k, gap)
    if c.isalnum() or c == "_":
        j = k
        if direction < 0:
            while j >= 0 and (view[j].isalnum() or view[j] in "_."):
                j -= 1
            word = view[j + 1:k + 1]
        else:
            while j < n and (view[j].isalnum() or view[j] in "_."):
                j += 1
            word = view[k:j]
        kind = "num" if (word[0].isdigit() or (word[0] == "." and len(word) > 1)) else "name"
        return (kind, word, k, gap)
    if two in ("**", "//", ".*", "./", ".^") or (direction < 0 and view[k - 1:k + 1] in ("**", "//")):
        return ("div" if two != ".*" else "mul", two, k, gap)
    if two in ("==", "<=", ">=", "!=", "=>", ".+", ".-") or (direction > 0 and view[k:k + 2] == "=>"):
        return ("op", two, k, gap)
    if c == "*":
        return ("mul", c, k, gap)
    if c in "/^":
        return ("div", c, k, gap)
    if c in "+-":
        return ("addsub", c, k, gap)
    if c == "=":
        prev = view[k - 1] if k else ""
        if direction > 0 and k + 1 < n and view[k + 1] in "=>":
            return ("op", "=" + view[k + 1], k, gap)
        if direction < 0 and prev in "=<>!":
            return ("op", prev + "=", k, gap)
        if direction < 0 and prev in "+-*/.^%&|":
            return ("sep", prev + "=", k, gap)       # compound assignment: the literal is the whole RHS start
        return ("sep", "=", k, gap)
    if c in ",()[]{};:&\\":
        return ("sep", c, k, gap)
    return ("op", c, k, gap)


def _in_data_statement(view, file, ln, lang):
    """The line belongs to a Fortran DATA statement (walking back over continuation lines)."""
    L = ln
    while L >= 1 and ln - L < 100:
        line = view[slice(*file.line_range(L))]
        body = line[6:] if lang == "fortran_fixed" else line
        if re.match(r"(?i)\s*data\b", body):
            return True
        if lang == "fortran_fixed":
            cont = len(line) > 5 and line[5] not in " 0"
        else:
            prev = view[slice(*file.line_range(L - 1))] if L > 1 else ""
            cont = line.lstrip().startswith("&") or prev.rstrip().endswith("&")
        if not cont:
            return False
        L -= 1
    return False


_NAME_CHAIN_END = re.compile(r"(?<![\w.>:])(?:[A-Za-z_]\w*\s*(?:\.|->|::)\s*)*[A-Za-z_]\w*$")


def _operand(view, pos, direction, lang, file):
    """Span (s, e) of a single operand (name chain with trailing groups, call, or bracketed group) starting next to
    pos in direction, and the neighbor beyond it; None if there is no such operand."""
    n = len(view)

    def match_close(k):
        d = 0
        while k < n:
            if view[k] in "([{":
                d += 1
            elif view[k] in ")]}":
                d -= 1
                if d == 0:
                    return k + 1
            elif view[k] == "\n" and d == 0:
                return None
            k += 1
        return None

    def match_open(k):
        d = 0
        while k >= 0:
            if view[k] in ")]}":
                d += 1
            elif view[k] in "([{":
                d -= 1
                if d == 0:
                    return k
            k -= 1
        return None

    if direction > 0:
        k = pos
        while k < n and view[k] in " \t":
            k += 1
        s = k
        if k < n and view[k] in "([":
            e = match_close(k)
            if e is None:
                return None
        elif k < n and (view[k].isalpha() or view[k] == "_"):
            m = re.compile(r"[A-Za-z_]\w*(?:\s*(?:\.|->|::)\s*[A-Za-z_]\w*)*").match(view, k)
            e = m.end()
            while True:
                j = e
                while j < n and view[j] in " \t":
                    j += 1
                if j < n and view[j] in "([":
                    e2 = match_close(j)
                    if e2 is None:
                        return None
                    e = e2
                    continue
                break
        else:
            return None
        return (s, e, _neighbor(view, e, +1, lang, file))
    k = pos - 1
    while k >= 0 and view[k] in " \t":
        k -= 1
    e = k + 1
    while k >= 0 and view[k] in ")]":
        o = match_open(k)
        if o is None:
            return None
        k = o - 1
        j = k
        while j >= 0 and view[j] in " \t":
            j -= 1
        if j >= 0 and (view[j].isalnum() or view[j] in "_)]"):
            k = j
            continue
        return (o, e, _neighbor(view, o, -1, lang, file))
    if k >= 0 and (view[k].isalnum() or view[k] == "_"):
        ls = view.rfind("\n", 0, k + 1) + 1
        m = _NAME_CHAIN_END.search(view[ls:k + 1])
        if m is None:
            return None
        s = ls + m.start()
        return (s, e, _neighbor(view, s, -1, lang, file))
    return None


# ---------------------------------------------------------------- G13: the binding scan (also used by B2)

@dataclass
class Binding:
    """One binding of a name: the target's line, the statement's lines and the bound expression (code view text)."""
    name: str
    line: int
    first_line: int
    last_line: int
    rhs: str
    rhs_start: int


def _clean_for_bindings(view, lang):
    """The code view with Fortran continuation marks and fixed-form columns 1-6 blanked (offsets kept)."""
    if not lang.startswith("fortran"):
        return view
    out = view.replace("&", " ")
    if lang == "fortran_fixed":
        out = "\n".join(" " * min(6, len(x)) + x[6:] for x in out.split("\n"))
    return out


def _statements(view, raw_view, lang):
    """[(start, end)] statement ranges of a code view (see G13 in the module docstring)."""
    out, n, start, depth, k = [], len(view), 0, 0, 0
    init_stack = []

    def push(e):
        if view[start:e].strip():
            out.append((start, e))

    while k < n:
        c = view[k]
        if lang == "c":
            if c == "{":
                j = k - 1
                while j >= 0 and view[j] in " \t\r\n":
                    j -= 1
                prev = view[j] if j >= 0 else ""
                init = prev in ("=", "(") or (prev in (",", "{") and bool(init_stack) and init_stack[-1])
                init_stack.append(init)
                if init:
                    depth += 1
                else:
                    push(k)
                    start = k + 1
            elif c == "}":
                init = init_stack.pop() if init_stack else False
                if init:
                    depth = max(0, depth - 1)
                else:
                    push(k)
                    start = k + 1
            elif c in "([":
                depth += 1
            elif c in ")]":
                depth = max(0, depth - 1)
            elif c == ";" and depth == 0:
                push(k)
                start = k + 1
            elif c == "\n" and view[start:k].lstrip().startswith("#"):
                push(k)
                start = k + 1
            k += 1
            continue
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth = max(0, depth - 1)
        elif c == ";" and depth == 0:
            push(k)
            start = k + 1
        elif c == "\n":
            if lang == "python":
                cont = depth > 0 or view[start:k].rstrip(" \t\r").endswith("\\")
            elif lang == "julia":
                cont = depth > 0
            else:
                nl = raw_view.find("\n", k + 1)
                nxt = raw_view[k + 1:nl if nl >= 0 else n]
                if lang == "fortran":
                    cont = raw_view[start:k].rstrip().endswith("&") or nxt.lstrip().startswith("&")
                else:
                    cont = len(nxt) > 5 and nxt[5] not in " 0\t"
            if not cont:
                push(k)
                start = k + 1
                if lang.startswith("fortran"):
                    depth = 0
        k += 1
    push(n)
    return out


def _split_top(text):
    """[(start, end)] of the top-level comma-separated parts of text."""
    parts, depth, last = [], 0, 0
    for k, c in enumerate(text):
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif c == "," and depth == 0:
            parts.append((last, k))
            last = k + 1
    parts.append((last, len(text)))
    return parts


def _assign_ops(st, lang):
    """[(offset, depth)] of the assignment operators '=' in a statement (not ==, <=, >=, !=, =>, Fortran /=)."""
    out, depth = [], 0
    for k, c in enumerate(st):
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif c == "=":
            nxt = st[k + 1] if k + 1 < len(st) else ""
            prv = st[k - 1] if k else ""
            if nxt in ("=", ">") or prv in ("=", "<", ">", "!"):
                continue
            if prv == "/" and lang.startswith("fortran"):
                continue
            out.append((k, depth))
    return out


_TARGET = re.compile(r"(?<![\w.%>])((?:[A-Za-z_]\w*\s*(?:\.|->|%)\s*)*[A-Za-z_]\w*)\s*$")
_PY_BLOCK_KW = {"if", "elif", "else", "while", "for", "with", "try", "finally", "except", "def", "class", "lambda"}


def norm_name(name, lang):
    n = re.sub(r"\s+", "", name)
    return n.lower() if lang and lang.startswith("fortran") else n


def _target_names(seg, off, lang, many):
    """[(offset, normalised name)] of the assignment targets in seg (seg starts at offset off of the statement)."""
    m = re.search(r"[+\-*/%&|^.:<>~]+\s*$", seg)
    if m:
        seg = seg[:m.start()]
    parts = _split_top(seg)
    if not many:
        parts = parts[-1:]
    out = []
    for a, b in parts:
        p, po = seg[a:b], off + a
        if lang.startswith("fortran") and "::" in p:
            k = p.rfind("::") + 2
            p, po = p[k:], po + k
        if lang == "julia" and "::" in p:
            p = p[:p.find("::")]
        if lang == "python" and ":" in p:
            k = p.find(":")
            head = p[:k].strip()
            if re.fullmatch(r"[A-Za-z_][\w.]*", head) and head not in _PY_BLOCK_KW:
                p = p[:k]
            else:
                k = p.rfind(":") + 1
                p, po = p[k:], po + k
        q = p.rstrip()
        while q.endswith((")", "]")) and q.count(q[-1]) > q.count("(" if q[-1] == ")" else "["):
            q = q[:-1].rstrip()
        if q.endswith((")", "]")):
            continue                                     # an element or a call result, not a name
        mm = _TARGET.search(q)
        if mm:
            out.append((po + mm.start(1), norm_name(mm[1], lang)))
    return out


@dataclass
class BindingScan:
    bindings: dict            # normalised name -> [Binding]
    kw_values: list           # [(name, start, end)] keyword arguments / defaults `name=value` in brackets (value span)


def binding_scan(f, view: str) -> BindingScan:
    """Every binding in one code view of a file (see G13)."""
    lang = f.lang
    clean = _clean_for_bindings(view, lang)
    binds, kws = {}, []
    for s0, e0 in _statements(clean, view, lang):
        st = clean[s0:e0]
        ops = _assign_ops(st, lang)
        top = [k for k, d in ops if d == 0]
        found = []                                       # (offset in st, name, rhs start, rhs end)
        pm = re.match(r"(?i)\s*parameter\s*\(", st) if lang.startswith("fortran") else None
        if pm:
            o = pm.end() - 1
            d, j = 0, o
            while j < len(st):
                d += st[j] == "("
                d -= st[j] == ")"
                if d == 0:
                    break
                j += 1
            inner = st[o + 1:j]
            for a, b in _split_top(inner):
                part = inner[a:b]
                eq = part.find("=")
                if eq < 0:
                    continue
                for to, nm in _target_names(part[:eq], o + 1 + a, lang, False):
                    found.append((to, nm, o + 1 + a + eq + 1, o + 1 + b))
        for n_, k in enumerate(top):
            prev = top[n_ - 1] + 1 if n_ else 0
            many = n_ == 0 and lang in ("python", "julia")
            names = _target_names(st[prev:k], prev, lang, many)
            if lang in ("python", "julia"):
                rs, rend = top[-1] + 1, len(st)
                rparts = _split_top(st[rs:rend])
                if len(names) > 1 and len(rparts) == len(names):
                    for (to, nm), (a, b) in zip(names, rparts):
                        found.append((to, nm, rs + a, rs + b))
                    continue
                for to, nm in names:
                    found.append((to, nm, rs, rend))
            else:
                if n_ + 1 < len(top):
                    nxt = top[n_ + 1]
                    rend = max(k + 1, k + 1 + _split_top(st[k + 1:nxt])[-1][0] - 1)
                else:
                    rend = len(st)
                for to, nm in names:
                    found.append((to, nm, k + 1, rend))
        last_line = f.line_of(s0 + max(0, len(st.rstrip()) - 1))
        for to, nm, rs, rend in found:
            rhs = st[rs:rend].strip().rstrip(";,").strip()
            binds.setdefault(nm, []).append(Binding(nm, f.line_of(s0 + to), f.line_of(s0), last_line, rhs, s0 + rs))
        for k, d in ops:
            if d == 0 or pm:
                continue
            j = k - 1
            while j >= 0 and st[j] in " \t\n":
                j -= 1
            mm = re.search(r"[A-Za-z_]\w*$", st[:j + 1])
            if not mm:
                continue
            i0 = mm.start() - 1
            while i0 >= 0 and st[i0] in " \t\n":
                i0 -= 1
            if i0 < 0 or st[i0] not in "(,":
                continue
            depth, e = 0, k + 1
            while e < len(st):
                if st[e] in "([{":
                    depth += 1
                elif st[e] in ")]}":
                    if depth == 0:
                        break
                    depth -= 1
                elif st[e] == "," and depth == 0:
                    break
                e += 1
            kws.append((norm_name(mm[0], lang), s0 + k + 1, s0 + e))
    return BindingScan(binds, kws)


def literal_expression(text, lang):
    """The bound expression is a literal: numeric literal tokens combined only by + - * / and parentheses."""
    toks = tokens(text, lang)
    if not toks:
        return False
    rest = _blank(text, [(t.start, t.end) for t in toks])
    return re.fullmatch(r"[\s+\-*/()]*", rest) is not None


_IDENT = re.compile(r"(?<![\w.%>])(?:[A-Za-z_]\w*\s*(?:\.|->|%)\s*)*[A-Za-z_]\w*")


def hides_factor(name, scan: BindingScan, lang, stage=frozenset(), stage_lines=frozenset()):
    """B2: the file binds `name` to an expression holding a numeric literal or another bound name; the reason or None.
    For a STAGE VECTOR (`name` normalised in `stage`) its bindings on the artifact's stage lines are not read, and in
    its other bindings a reference to another stage vector is not a bound name."""
    me = norm_name(name, lang)
    is_stage = me in stage
    for b in scan.bindings.get(me, []):
        if is_stage and any(b.first_line <= L <= b.last_line for L in stage_lines):
            continue
        rt = tokens(b.rhs, lang)
        if rt:
            return f"{name} is bound at line {b.line} to {b.rhs!r}, which holds a numeric literal"
        for m in _IDENT.finditer(_blank(b.rhs, [(t.start, t.end) for t in rt])):
            other = norm_name(m[0], lang)
            if other != me and other in scan.bindings and not (is_stage and other in stage):
                return f"{name} is bound at line {b.line} to {b.rhs!r}, which holds the bound name {m[0]}"
    return None


_FIRST_TERM = re.compile(r"\s*((?:[A-Za-z_]\w*\s*(?:\.|->|%)\s*)*[A-Za-z_]\w*)\s*(?:[+-]|$)")


def stage_vectors(scan: BindingScan, lang, stage_lines, first_line, first_alpha_names):
    """B2 stage vectors of one artifact in one file: every name bound by a statement spanning a stage line (a line
    the artifact's entries cite), plus the step input of the first stage: the single bare name of the '*'-chain of
    its alpha, else the bare name that is the whole first additive term of the first stage's bound expression."""
    names = {k for k, bs in scan.bindings.items()
             for b in bs if any(b.first_line <= L <= b.last_line for L in stage_lines)}
    step_input = None
    if len(first_alpha_names) == 1:
        step_input = norm_name(first_alpha_names[0], lang)
    elif first_line is not None:
        for bs in scan.bindings.values():
            for b in bs:
                if b.first_line <= first_line <= b.last_line:
                    m = _FIRST_TERM.match(b.rhs)
                    if m and step_input is None:
                        step_input = norm_name(m[1], lang)
    if step_input:
        names.add(step_input)
    return names, step_input


def inactive_block_lines(f, lines: set) -> set:
    """The artifact's lines extended over the adjacent comment-only lines (the inactive block it sits in)."""
    if not lines:
        return set()
    av = f.active_view()

    def comment_only(L):
        s0, e0 = f.line_range(L)
        return not av[s0:e0].strip() and bool(f.text[s0:e0].strip())
    out = set(lines)
    L = min(lines) - 1
    while L >= 1 and comment_only(L):
        out.add(L)
        L -= 1
    L = max(lines) + 1
    while L <= f.nlines and comment_only(L):
        out.add(L)
        L += 1
    return out


# ---------------------------------------------------------------- G10 chains, groups, wrappers

def _chain(v, start, direction, lang, f, toks):
    """The '*'-chain next to `start` (after/before a '*' joined to a literal): ([(s, e, kind)], beyond neighbour) with
    kind num | name | call | sub | group, or (None, None) if there is no operand there."""
    elems, pos, beyond = [], start, None
    while True:
        if direction > 0:
            k = pos
            while k < len(v) and v[k] in " \t":
                k += 1
            t = next((t for t in toks if t.start == k), None)
        else:
            k = pos - 1
            while k >= 0 and v[k] in " \t":
                k -= 1
            t = next((t for t in toks if t.end == k + 1), None)
        if t is not None:
            s, e, kind = t.start, t.end, "num"
            beyond = _neighbor(v, e if direction > 0 else s, direction, lang, f)
        else:
            o = _operand(v, pos, direction, lang, f)
            if o is None:
                return (elems or None), (beyond if elems else None)
            s, e, beyond = o
            txt = v[s:e].strip()
            if txt[:1] in "([":
                kind = "group"
            elif re.fullmatch(r"(?:[A-Za-z_]\w*\s*(?:\.|->|::|%)\s*)*[A-Za-z_]\w*", txt):
                kind = "name"
            elif txt.endswith("]"):
                kind = "sub"
            else:
                kind = "call"
        elems.append((s, e, kind))
        if beyond[0] == "mul":
            pos = beyond[2] + len(beyond[1]) if direction > 0 else beyond[2] - len(beyond[1]) + 1
            continue
        return elems, beyond


def _group_terms(v, s, e, lang):
    """Number of top-level additive terms inside the bracketed group v[s:e]."""
    inner = v[s + 1:e - 1]
    inner = _blank(inner, [(t.start, t.end) for t in tokens(inner, lang)])
    depth, terms, prev = 0, 1, "("
    for c in inner:
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif c in "+-" and depth == 0 and prev not in "(*/^=,+-":
            terms += 1
        if not c.isspace():
            prev = c
    return terms


def group_multiplier(v, s0, e0, lang, f, toks):
    """If the literal occurrence v[s0:e0] multiplies (by '*') exactly one bracketed group: the group's term count."""
    for direction, edge in ((+1, e0), (-1, s0)):
        nb = _neighbor(v, edge, direction, lang, f)
        if nb[0] != "mul":
            continue
        start = nb[2] + len(nb[1]) if direction > 0 else nb[2] - len(nb[1]) + 1
        elems, beyond = _chain(v, start, direction, lang, f, toks)
        if elems and len(elems) == 1 and elems[0][2] == "group" and beyond[0] not in ("mul", "div"):
            return _group_terms(v, elems[0][0], elems[0][1], lang)
    return None


_NARROW = {"float32", "float16", "half", "sngl", "bfloat16"}
_SINGLE_KINDS = {"4", "sp", "real32", "c_float", "r4", "rsp", "single"}


def wrapper_of(v, s0, e0, lang, f):
    """Req 17: (wrapper text, precision-narrowing?) if the occurrence v[s0:e0] is the sole argument of a call (Fortran:
    also with a kind argument, real(x, 4)) or, in C, the operand of a cast; else None."""
    L = _neighbor(v, s0, -1, lang, f)
    R = _neighbor(v, e0, +1, lang, f)
    ls = v.rfind("\n", 0, s0) + 1
    if L[0] == "sep" and L[1] == "(":
        m = re.search(r"(?<![\w.>:])((?:[A-Za-z_]\w*\s*(?:\.|->|::)\s*)*[A-Za-z_]\w*)\s*$", v[ls:L[2]])
        if m and m[1] not in _CALL_EXCLUDED and m[1] not in ("and", "or", "not", "in"):
            name = re.sub(r"\s+", "", m[1])
            last = re.split(r"\.|->|::", name)[-1].lower()
            kind = None
            if R[0] == "sep" and R[1] == ")":
                pass
            elif R[0] == "sep" and R[1] == "," and lang.startswith("fortran"):
                km = re.match(r"\s*(?:kind\s*=\s*)?(\w+)\s*\)", v[R[2] + 1:], re.I)
                if not km:
                    return None
                kind = km[1].lower()
            else:
                return None
            narrow = last in _NARROW or (lang == "c" and last == "float") or \
                (lang.startswith("fortran") and last == "real" and (kind is None or kind in _SINGLE_KINDS))
            return (name + ("" if kind is None else f"(..,{kind})"), narrow)
    if lang == "c" and L[0] == "sep" and L[1] == ")":
        m = re.search(r"\(\s*((?:const\s+)?[A-Za-z_][\w:]*(?:\s+[A-Za-z_]\w*)*)\s*\)\s*$", v[ls:s0])
        if m and m[1].split()[-1] not in _CALL_EXCLUDED:
            return (f"({m[1]})", m[1].split()[-1] in ("float", "half"))
    return None


# ---------------------------------------------------------------- 4a literal inside a call, 4b sign lost

IDENTITY_CONVERSIONS = ("Float64", "Float32", "Float16", "T", "TF", "Number", "real", "dble", "float", "double")
_NOT_A_CALLEE = _CALL_EXCLUDED | {"and", "or", "not", "in", "is", "elseif", "until", "assert", "del", "yield",
                                  "lambda", "else", "case", "parameter", "data", "dimension", "common", "where",
                                  "forall", "select", "then", "do", "with", "isa", "print"}
_CALLEE_NAME = re.compile(r"(?<![\w.>:%@])(@?(?:[A-Za-z_]\w*\s*(?:\.|->|::|%)\s*)*[A-Za-z_]\w*)\s*(\{[^{}]*\})?\s*"
                          r"(\.)?\s*$")
_CALLEE_TCAST = re.compile(r"(?<![\w.>:])(?:std\s*::\s*)?static_cast\s*<\s*([^<>]*?)\s*>\s*$")
_C_CAST_BEFORE = re.compile(r"\(\s*((?:const\s+)?[A-Za-z_]\w*(?:\s+[A-Za-z_]\w*)*)\s*\)\s*$")


def is_identity_conversion(callee, lang):
    """The callee (whitespace removed) is in IDENTITY_CONVERSIONS (Fortran case-insensitively)."""
    callee = re.sub(r"\s+", "", callee)
    if lang.startswith("fortran"):
        return callee.lower() in {x.lower() for x in IDENTITY_CONVERSIONS}
    return callee in IDENTITY_CONVERSIONS


def bracket_spans(v):
    """Every bracket pair of the code view: sorted [(open, close, char)] (close = len(v) if unmatched)."""
    out, stack = [], []
    for k, ch in enumerate(v):
        if ch in "([{":
            stack.append((k, ch))
        elif ch in ")]}":
            while stack:
                o, oc = stack.pop()
                out.append((o, k, oc))
                if "([{".index(oc) == ")]}".index(ch):
                    break
    out += [(o, len(v), oc) for o, oc in stack]
    out.sort()
    return out


def _top_args(v, o, c, lang):
    """The top-level argument spans of the bracket pair (o, c): split at ',' (Julia also ';')."""
    seps, depth = [], 0
    for k in range(o + 1, c):
        ch = v[k]
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        elif depth == 0 and (ch == "," or (ch == ";" and lang == "julia")):
            seps.append(k)
    bounds = [o] + seps + [c]
    return [(bounds[i] + 1, bounds[i + 1]) for i in range(len(bounds) - 1)]


def _callee_before(v, o, lang):
    """(callee, kind) of the '(' at o: kind 'call', 'tcast' (C++ static_cast<T>), or None for a bracket of another
    role (grouping, tuple, Fortran (/ /), keyword parentheses)."""
    if lang.startswith("fortran") and v[o + 1:].lstrip(" \t")[:1] == "/":
        return None, None
    ls = v.rfind("\n", 0, o) + 1
    before = v[ls:o]
    if lang == "c":
        m = _CALLEE_TCAST.search(before)
        if m:
            return m[1], "tcast"
    m = _CALLEE_NAME.search(before)
    if m:
        name = re.sub(r"\s+", "", m[1])
        last = re.split(r"\.|->|::|%", name.lstrip("@"))[-1]
        key = last.lower() if lang.startswith("fortran") else last
        if key in _NOT_A_CALLEE and not m[2]:
            return None, None
        return name + (m[2] or ""), "call"
    if before.rstrip()[-1:] in ("]", "}") or (before.rstrip()[-1:] == ")" and not
                                              (lang == "c" and _C_CAST_BEFORE.search(before))):
        return "<expression>", "call"
    return None, None


def _strip_group(text):
    t = text.strip()
    while t.startswith("(") and t.endswith(")"):
        t = t[1:-1].strip()
    return t


def literal_in_call(v, s0, e0, lang, spans):
    """4a: where the occurrence v[s0:e0] sits with respect to calls. None if no call encloses it (walking out through
    grouping parentheses, stopping at an array bracket [ ] { }, a tuple ( , ) or a Fortran (/ /)); else
    {'callee', 'sole': bool, 'kind'} for the nearest enclosing call (C casts and static_cast also give kind 'cast')."""
    ls = v.rfind("\n", 0, s0) + 1
    m = _C_CAST_BEFORE.search(v[ls:s0]) if lang == "c" else None
    if m and m[1].split()[-1] not in _CALL_EXCLUDED:
        return {"callee": f"({m[1]})", "type": m[1].split()[-1], "sole": True, "kind": "cast"}
    k = bisect.bisect_left(spans, (s0,)) - 1
    while k >= 0:
        o, c, ch = spans[k]
        if not (o < s0 and e0 <= c):
            k -= 1
            continue
        if ch != "(" or (lang.startswith("fortran") and v[o + 1:].lstrip(" \t")[:1] == "/"):
            return None                                  # an array bracket or a Fortran (/ /) constructor
        callee, kind = _callee_before(v, o, lang)
        args = _top_args(v, o, c, lang)
        if callee is None:
            if len(args) > 1:
                return None                              # a tuple: a table bracket
            k -= 1                                       # grouping parentheses are transparent
            continue
        mine = next((a for a in args if a[0] <= s0 and e0 <= a[1]), None)
        sole_arg = mine is not None and _strip_group(v[mine[0]:mine[1]]) == v[s0:e0].strip()
        kind_arg = (len(args) == 2 and mine == args[0] and lang.startswith("fortran")
                    and re.fullmatch(r"\s*(?:kind\s*=\s*)?\w+\s*", v[args[1][0]:args[1][1]], re.I) is not None)
        return {"callee": callee if kind != "tcast" else f"static_cast<{callee}>",
                "type": callee if kind == "tcast" else None,
                "sole": sole_arg and (len(args) == 1 or kind_arg), "kind": "tcast" if kind == "tcast" else "call"}
    return None


def call_verdict(where, lang):
    """4a on the result of literal_in_call: None (accepted) or the reason of the refusal; 'step' if it is allowed only
    under the step-code rule."""
    if where is None:
        return None
    if where["kind"] in ("cast", "tcast"):
        t = where["type"]
        return None if is_identity_conversion(t, lang) else f"operand of the cast {where['callee']}"
    if where["sole"]:
        if is_identity_conversion(where["callee"], lang):
            return None
        return f"sole argument of {where['callee']}(...), not an identity conversion"
    return "step"


def _sign_left(v, s, lang, f):
    """4b: the nearest token left of offset s (same line) is '-'."""
    nb = _neighbor(v, s, -1, lang, f)
    return nb[1] in ("-", ".-")


def _group_has_minus(v, s, e, lang):
    """A '-' at the top level of the bracketed group v[s:e] (binary or unary; inside exponents excluded)."""
    inner = v[s + 1:e - 1]
    inner = _blank(inner, [(t.start, t.end) for t in tokens(inner, lang)])
    depth = 0
    for ch in inner:
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        elif ch == "-" and depth == 0:
            return True
    return False


@dataclass
class Claimant:
    """An entry text or a factor text: one occupant of one occurrence."""
    entry: int
    text: str
    file: str
    line: int
    role: str          # 'text' | 'factor'
    is_alpha: bool
    is_beta: bool
    bare: bool = False


def _components(key, i, j, form):
    if key in ("alpha", "beta"):
        return {i, j}
    if key == "A":
        return {i - 1, j - 1}
    return {i - 1}


@dataclass
class Ctx:
    """Everything one artifact's guards need."""
    art: dict
    files: dict          # path -> FileText or None
    S: int


def _view(ctx, path, mode, lines):
    f = ctx.files.get(path)
    if f is None or f.lang is None:
        return None
    if mode == "inactive":
        key = ("inactive", path, tuple(sorted(lines)))
        if key not in ctx.views:
            ctx.views[key] = f.inactive_view(lines)
        return ctx.views[key]
    return f.active_view()


def evaluate_artifact(art, read_source, S=6, record_problems=(), region_problems=(), meta=None):
    """All guards of one artifact, the row, and the typed object(s). See the module docstring."""
    meta = dict(meta or {})
    out = {**meta, "artifact_id": art.get("artifact_id") if isinstance(art, dict) else None,
           "file": art.get("file") if isinstance(art, dict) else None,
           "lines": art.get("lines") if isinstance(art, dict) else None,
           "form": art.get("form") if isinstance(art, dict) else None,
           "type_T": bool(art.get("type_T")) if isinstance(art, dict) else None,
           "step_code": bool(art.get("step_code")) if isinstance(art, dict) else False,
           "inactive": bool(art.get("inactive")) if isinstance(art, dict) else False,
           "ambiguous": art.get("ambiguous") is True if isinstance(art, dict) else False,
           "ambiguous_field": ("absent" if not isinstance(art, dict) or "ambiguous" not in art
                               else bool(art["ambiguous"])),
           "guards": {}, "mapping": None, "items": [], "seen": None, "row": None}
    if isinstance(art, dict) and art.get("type_T") is False:
        out["row"] = "not_type_T"
        return out
    g = out["guards"]
    schema = list(record_problems) + list(region_problems) + artifact_schema(art)
    g["G1"] = {"pass": not schema, "problems": schema}
    if not isinstance(art, dict):
        out["row"] = "schema_refusal"
        return out
    entries = [e if isinstance(e, dict) else {} for e in (art.get("entries") or [])]
    form = art.get("form")
    step = bool(art.get("step_code"))
    inactive = bool(art.get("inactive"))
    s = art.get("stages") if isinstance(art.get("stages"), int) else None

    # files
    paths = set()
    if isinstance(art.get("file"), str):
        paths.add(art["file"])
    for e in entries:
        if isinstance(e.get("file"), str):
            paths.add(e["file"])
    files = {}
    for p in sorted(paths):
        txt = read_source(p)
        files[p] = FileText(p, txt) if txt is not None else None
    ctx = Ctx(art, files, S)
    ctx.views = {}
    mode = "inactive" if inactive else "active"
    out["language"] = lang_of(art["file"]) if isinstance(art.get("file"), str) else None
    out["mode"] = mode

    # target lines per file
    targets = {}
    ln = art.get("lines")
    if isinstance(ln, list) and len(ln) == 2 and all(isinstance(x, int) for x in ln) and isinstance(art.get("file"), str):
        targets.setdefault(art["file"], set()).update(range(ln[0], ln[1] + 1))
    for e in entries:
        if isinstance(e.get("file"), str) and isinstance(e.get("line"), int):
            targets.setdefault(e["file"], set()).add(e["line"])

    # views and tokens of the target lines
    tok = {}        # path -> sorted list of Tok (in view), only target lines
    for p, lines in targets.items():
        f = files.get(p)
        if f is None or f.lang is None:
            continue
        lines = {x for x in lines if 1 <= x <= f.nlines}
        targets[p] = lines
        v = _view(ctx, p, mode, lines)
        lst = []
        for L in sorted(lines):
            s0, e0 = f.line_range(L)
            lt = tokens(v[s0:e0], f.lang)
            classify_line(v[s0:e0], lt, f.lang)
            for t in lt:
                lst.append(Tok(t.start + s0, t.end + s0, t.text, t.cls))
        tok[p] = lst
    starts_of = {p: [t.start for t in lst] for p, lst in tok.items()}

    # claimants
    claimants = []
    for n, e in enumerate(entries):
        p = parse_pos(e.get("pos"))
        key = p[0] if p else None
        if not isinstance(e.get("text"), str) or not isinstance(e.get("file"), str) or \
                not isinstance(e.get("line"), int):
            continue
        facs = e.get("factors") if isinstance(e.get("factors"), list) else None
        if facs and key == "beta":
            for x in facs:
                if isinstance(x, str):
                    claimants.append(Claimant(n, x, e["file"], e["line"], "factor", False, True))
        else:
            claimants.append(Claimant(n, e["text"], e["file"], e["line"], "text", key == "alpha", key == "beta"))

    def occ_of(c):
        f = files.get(c.file)
        if f is None or f.lang is None or c.file not in tok or not (1 <= c.line <= f.nlines):
            return []
        v = _view(ctx, c.file, mode, targets.get(c.file, set()))
        s0, e0 = f.line_range(c.line)
        return occurrences(v, tok[c.file], starts_of[c.file], c.text, s0, e0)

    occ = [occ_of(c) for c in claimants]
    for c, oc in zip(claimants, occ):
        if c.role == "factor" and c.text.strip() == "1":
            c.bare = not any(any(tok[c.file][k].cls == "value" for k in idx) for _, _, idx in oc)

    # ---------------- G2 (+ G3)
    miss = []
    for n, e in enumerate(entries):
        if not isinstance(e.get("text"), str) or not isinstance(e.get("file"), str) or \
                not isinstance(e.get("line"), int):
            miss.append(f"entry {n}: no text/file/line to check")
            continue
        f = files.get(e["file"])
        if f is None:
            miss.append(f"{e.get('pos')}: file {e['file']} not in the source at the pinned commit")
            continue
        if not 1 <= e["line"] <= f.nlines:
            miss.append(f"{e.get('pos')}: line {e['line']} outside the file")
            continue
        rt = f.raw_tokens()
        rs = [t.start for t in rt]
        s0, e0 = f.line_range(e["line"])
        if not occurrences(f.text, rt, rs, e["text"], s0, e0):
            miss.append(f"{e.get('pos')}: text {e['text']!r} not verbatim at {e['file']}:{e['line']}")
        v = e.get("via_name")
        if isinstance(v, dict) and isinstance(v.get("name"), str) and isinstance(v.get("line"), int):
            if not 1 <= v["line"] <= f.nlines or not re.search(
                    r"(?<![\w.])" + re.escape(v["name"]) + r"(?!\w)", f.text[slice(*f.line_range(v["line"]))]):
                miss.append(f"{e.get('pos')}: name {v['name']!r} not at {e['file']}:{v['line']}")
    g3_items, g3_fail = [], []
    for c in claimants:
        if c.role != "factor":
            continue
        f = files.get(c.file)
        if f is None or not 1 <= c.line <= f.nlines:
            continue
        if c.bare:
            v = _view(ctx, c.file, mode, targets.get(c.file, set()))
            res = g3_line(v[slice(*f.line_range(c.line))], f.lang)
            why = []
            if not (step and c.is_beta):
                why.append("not a factor of a step-code beta")
            if not res["ok"]:
                why.append(res["reason"])
            g3_items.append({"entry": c.entry, "line": c.line, "op": res["op"], "calls": res["calls"],
                             "fail": why})
            if why:
                g3_fail.append(f"{entries[c.entry].get('pos')}: bare unit at line {c.line}: {'; '.join(why)}")
        else:
            rt = f.raw_tokens()
            s0, e0 = f.line_range(c.line)
            if not occurrences(f.text, rt, [t.start for t in rt], c.text, s0, e0):
                miss.append(f"{entries[c.entry].get('pos')}: factor {c.text!r} not verbatim at {c.file}:{c.line}")
    ops = sorted({x["op"] for x in g3_items if x["op"]})
    if len(ops) > 1:
        g3_fail.append(f"bare units call different operators: {ops}")
    g["G3"] = {"pass": not g3_fail, "bare_units": len(g3_items), "ops": ops, "problems": g3_fail,
               "applies": bool(g3_items)}
    g["G2"] = {"pass": not miss and not g3_fail, "problems": miss + g3_fail}

    # ---------------- G11
    g11 = {"pass": True, "problems": [], "hits": {"i": 0, "d": 0, "ii": 0, "iii": 0}, "mode": mode, "base": None,
           "no_code": False, "uncovered": [], "uncovered_forms": [], "subscript_forms": []}
    comps = {}
    lang_ok = all(files.get(p) is not None and files[p].lang for p in targets)
    if not lang_ok:
        g11["pass"] = False
        g11["problems"].append("a file is missing or of no known language")
    else:
        for p, lines in targets.items():
            f = files[p]
            v = _view(ctx, p, mode, lines)
            vstarts = {t.start for t in tok[p]}
            for t in f.raw_tokens():
                if f.line_of(t.start) in lines and t.start not in vstarts:
                    sp = f.span_at(t.start)
                    if sp is not None:
                        g11["hits"]["i" if sp.kind == "comment" else "d"] += 1
            for t in tok[p]:
                if t.cls == "lhs":
                    g11["hits"]["ii"] += 1
                elif t.cls == "shape":
                    g11["hits"]["iii"] += 1
        f = files.get(art["file"]) if isinstance(art.get("file"), str) else None
        if f is not None and art["file"] in targets and mode == "active" and isinstance(ln, list) and len(ln) == 2:
            v = _view(ctx, art["file"], mode, targets[art["file"]])
            s0 = f.line_range(max(1, ln[0]))[0]
            e0 = f.line_range(min(f.nlines, ln[1]))[1]
            if not v[s0:e0].strip():
                g11["no_code"] = True
                g11["pass"] = False
                g11["problems"].append("no_code: the lines range is empty of code after stripping")
        # RHS subscripts against recorded positions, one base per artifact
        comps = {}
        for e in entries:
            p = parse_pos(e.get("pos"))
            if p and isinstance(e.get("file"), str) and isinstance(e.get("line"), int):
                comps.setdefault((e["file"], e["line"]), set()).update(_components(*p, form))
        subs = [(p, t) for p in sorted(tok) for t in tok[p] if t.cls == "rhs_sub"]

        def m(p, t, b):
            return int(t.text.replace("_", "")) - b in comps.get((p, files[p].line_of(t.start)), set())
        base = None
        for p, t in subs:
            m0, m1 = m(p, t, 0), m(p, t, 1)
            if m0 != m1:
                base = 0 if m0 else 1
                break
        if base is None and subs:
            base = 0 if all(m(p, t, 0) for p, t in subs) else 1
        g11["base"] = base
        for p, t in subs:
            if not m(p, t, base):
                other = m(p, t, 1 - base)
                g11["pass"] = False
                g11["subscript_forms"].append(g11_token_form(files[p], t, _view(ctx, p, mode, targets[p])))
                g11["problems"].append(
                    f"{'base_conflict' if other else 'rhs_subscript_mismatch'}: {p}:{files[p].line_of(t.start)} "
                    f"subscript {t.text} (base {base})")
        # value tokens covered by claimant occurrences
        values = [(p, k) for p in sorted(tok) for k, t in enumerate(tok[p]) if t.cls == "value"]
        cands = {pk: [] for pk in values}
        for ci, (c, oc) in enumerate(zip(claimants, occ)):
            if c.bare:
                continue
            for oi, (s0, e0, idx) in enumerate(oc):
                for k in idx:
                    if (c.file, k) in cands:
                        cands[(c.file, k)].append((ci, oi))
        covered = {}
        used = set()
        steps = [0]

        def dfs(i):
            while i < len(values) and values[i] in covered:
                i += 1
            if i == len(values):
                return True
            steps[0] += 1
            if steps[0] > 200000:
                raise Outside("search limit")
            for ci, oi in cands[values[i]]:
                if ci in used:
                    continue
                c = claimants[ci]
                newly = [(c.file, k) for k in occ[ci][oi][2]
                         if (c.file, k) in cands and (c.file, k) not in covered]
                used.add(ci)
                for x in newly:
                    covered[x] = ci
                if dfs(i + 1):
                    return True
                used.discard(ci)
                for x in newly:
                    del covered[x]
            return False
        try:
            if any(not cands[pk] for pk in values):
                ok = False
            else:
                old = sys.getrecursionlimit()
                sys.setrecursionlimit(max(old, 4 * len(values) + 1000))
                try:
                    ok = dfs(0)
                finally:
                    sys.setrecursionlimit(old)
        except Outside:
            ok = False
            g11["problems"].append("coverage search limit reached")
        if not ok:
            g11["pass"] = False
            none = [(p, k) for p, k in values if not cands[(p, k)]]
            show = none or values
            g11["uncovered"] = [f"{p}:{files[p].line_of(tok[p][k].start)} {tok[p][k].text!r}" for p, k in show][:50]
            g11["uncovered_forms"] = sorted({g11_token_form(files[p], tok[p][k], _view(ctx, p, mode, targets[p]))
                                             for p, k in none}) if none else ["other"]
            g11["problems"].append(
                f"{len(none)} literal token(s) consumed by no entry or factor" if none else
                "the literal tokens cannot all be consumed with one occurrence per entry/factor")
    g["G11"] = g11

    # ---------------- G10
    g10_fail, g10_kinds, chain_names = [], [], {}
    for ci, (c, oc) in enumerate(zip(claimants, occ)):
        if c.bare:
            continue
        f = files.get(c.file)
        if f is None or f.lang is None:
            continue
        v = _view(ctx, c.file, mode, targets.get(c.file, set()))
        inside_other = [(s, e) for cj, cc in enumerate(claimants) if cj != ci and not cc.bare
                        and cc.file == c.file and len(cc.text) > len(c.text) for s, e, _ in occ[cj]]
        good, bad = False, False
        why, wkind = ("no occurrence in the code of its line" if not oc else None), "other"
        for s0, e0, idx in oc:
            if idx and not any(tok[c.file][k].cls == "value" for k in idx):
                continue
            if any(s <= s0 and e0 <= e for s, e in inside_other):
                continue                                 # part of a longer recorded text (e.g. "6.0" in "1.0/6.0")
            L = _neighbor(v, s0, -1, f.lang, f)
            R = _neighbor(v, e0, +1, f.lang, f)
            kind, r = _maximal(c, L, R, v, s0, e0, f, step, claimants, occ, ci, tok, comps)
            if kind is None:
                good = True
                for nm in r:                             # B2 reads the chains of EVERY maximal occurrence
                    if nm not in chain_names.setdefault(ci, []):
                        chain_names[ci].append(nm)
                continue
            bad = True
            why, wkind = r, kind
        if bad:
            why = f"an occurrence of its text on the line is not maximal: {why}"
        if not good or bad:
            g10_fail.append(f"{entries[c.entry].get('pos')}: {c.role} {c.text!r} at {c.file}:{c.line}: {why}")
            g10_kinds.append(wkind)
    g["G10"] = {"pass": not g10_fail, "problems": g10_fail, "kinds": g10_kinds}

    # ---------------- 4a (literal inside a call) and 4b (sign lost), on the occurrences G10 examines
    call = {"pass": True, "problems": [], "step_ops": []}
    sign = {"pass": True, "problems": []}
    spans_of = {}
    for ci, (c, oc) in enumerate(zip(claimants, occ)):
        e = entries[c.entry]
        f = files.get(c.file)
        if c.bare or e.get("computed") or e.get("outside") or f is None or f.lang is None:
            continue
        lang = f.lang
        pos = e.get("pos")
        v = _view(ctx, c.file, mode, targets.get(c.file, set()))
        if id(v) not in spans_of:
            spans_of[id(v)] = bracket_spans(v)
        spans = spans_of[id(v)]
        toks = tok.get(c.file, [])
        inside_other = [(s, e) for cj, cc in enumerate(claimants) if cj != ci and not cc.bare
                        and cc.file == c.file and len(cc.text) > len(c.text) for s, e, _ in occ[cj]]
        # the recorded text itself a call: only an identity conversion of a literal
        wt = _WRAP_TEXT.fullmatch(c.text)
        if wt and not is_identity_conversion(wt["name"], lang):
            call["problems"].append(f"{pos}: {c.role} {c.text!r}: recorded text is a call of {wt['name']}, not an "
                                    f"identity conversion")
        elif not wt and any(m["op"] not in _NOT_A_CALLEE and not is_identity_conversion(m["op"], lang)
                            for m in _CALL.finditer(c.text)):
            call["problems"].append(f"{pos}: {c.role} {c.text!r}: recorded text holds a call")
        for s0, e0, idx in oc:
            if idx and not any(toks[k].cls == "value" for k in idx):
                continue
            if any(s <= s0 and e0 <= e for s, e in inside_other):
                continue
            where = literal_in_call(v, s0, e0, lang, spans)
            why = call_verdict(where, lang)
            if why == "step":
                g3 = g3_line(v[slice(*f.line_range(f.line_of(s0)))], lang)
                last = re.split(r"\.|->|::|%", where["callee"].lstrip("@"))[-1]
                if step and g3["calls"] == [last]:
                    if last not in call["step_ops"]:
                        call["step_ops"].append(last)
                    why = None
                else:
                    why = (f"inside the call {where['callee']}(...) "
                           + ("(a table entry)" if not step else "(not the one step operator call of its line)"))
            if why:
                call["problems"].append(f"{pos}: {c.role} {c.text!r} at {c.file}:{c.line}: literal inside call: {why}")
            # 4b: the sign
            if c.text.strip()[:1] == "-":
                continue
            left, groups = s0, []
            for direction, edge in ((-1, s0), (+1, e0)):
                nb = _neighbor(v, edge, direction, lang, f)
                if not (step and (c.is_alpha or (c.role == "factor" and c.is_beta)) and nb[0] == "mul"):
                    continue
                start = nb[2] + len(nb[1]) if direction > 0 else nb[2] - len(nb[1]) + 1
                ch, _ = _chain(v, start, direction, lang, f, toks)
                for gs, ge, kind in ch or []:
                    left = min(left, gs)
                    if kind == "group":
                        groups.append((gs, ge))
            if _sign_left(v, left, lang, f):
                sign["problems"].append(f"{pos}: {c.role} {c.text!r} at {c.file}:{c.line}: sign lost: a '-' "
                                        f"precedes {'it' if left == s0 else 'its *-chain'}, the text has none")
            elif any(_group_has_minus(v, gs, ge, lang) for gs, ge in groups):
                sign["problems"].append(f"{pos}: {c.role} {c.text!r} at {c.file}:{c.line}: sign lost: it multiplies "
                                        f"a group with a top-level '-'")
    if len(call["step_ops"]) > 1:
        call["problems"].append(f"step-code literals inside calls of different operators: {call['step_ops']}")
    call["pass"] = not call["problems"]
    sign["pass"] = not sign["problems"]
    g["call"], g["sign"] = call, sign

    # ---------------- G13 (bound once) and B2 (factor hidden in a name): the binding scan
    scans = {}

    def scan_of(path):
        if path not in scans:
            f = files.get(path)
            if f is None or f.lang is None:
                scans[path] = None
            elif inactive:
                scans[path] = binding_scan(f, f.inactive_view(inactive_block_lines(f, targets.get(path, set()))))
            else:
                scans[path] = binding_scan(f, f.active_view())
        return scans[path]

    g13 = {"pass": True, "problems": [], "kinds": [], "via_name_entries": 0}
    for e in entries:
        vn = e.get("via_name")
        if not (isinstance(vn, dict) and isinstance(vn.get("name"), str) and isinstance(e.get("file"), str)
                and isinstance(e.get("line"), int)):
            continue
        sc = scan_of(e["file"])
        if sc is None:
            continue
        g13["via_name_entries"] += 1
        f = files[e["file"]]
        bs = sc.bindings.get(norm_name(vn["name"], f.lang), [])
        if len(bs) > 1:
            k, msg = "twice", f"name bound more than once: {vn['name']} at lines {[b.line for b in bs]}"
        elif not bs:
            k, msg = "unbound", f"name {vn['name']} has no binding in the file (unresolvable)"
        elif not bs[0].first_line <= e["line"] <= bs[0].last_line:
            k, msg = "unbound", f"the binding of {vn['name']} (line {bs[0].line}) is not at the entry's line {e['line']}"
        elif not literal_expression(bs[0].rhs, f.lang):
            k, msg = "not_literal", f"{vn['name']} is bound to {bs[0].rhs!r}, not a literal"
        else:
            continue
        g13["pass"] = False
        g13["kinds"].append(k)
        g13["problems"].append(f"{e.get('pos')}: {msg}")
    g["G13"] = g13

    hid = {"pass": True, "problems": [], "kinds": [], "names_checked": 0, "stage_vectors": {}, "exempt_checked": 0}
    first = None                                 # the first stage: alpha[1][0] (else beta[1][0]) of a Shu-Osher form
    for want in ("alpha", "beta"):
        for ci, c in enumerate(claimants):
            if first is None and parse_pos(entries[c.entry].get("pos")) == (want, 1, 0):
                first = ci
    stage_of = {}

    def stages_in(path):
        if path not in stage_of:
            sc, f = scan_of(path), files.get(path)
            lines = {e["line"] for e in entries if e.get("file") == path and isinstance(e.get("line"), int)}
            fc = claimants[first] if first is not None and claimants[first].file == path else None
            fa = chain_names.get(first, []) if fc is not None and fc.is_alpha else []
            stage_of[path] = (stage_vectors(sc, f.lang, lines, fc.line if fc else None, fa)[0], lines)
            hid["stage_vectors"][path] = sorted(stage_of[path][0])
        return stage_of[path]
    for ci, names in sorted(chain_names.items()):
        c = claimants[ci]
        sc = scan_of(c.file)
        if sc is None:
            continue
        stage, lines = stages_in(c.file)
        side = "alpha" if c.is_alpha else "beta factor"
        for nm in names:
            hid["names_checked"] += 1
            is_stage = norm_name(nm, files[c.file].lang) in stage
            hid["exempt_checked"] += is_stage
            why = hides_factor(nm, sc, files[c.file].lang, stage, lines)
            if why:
                hid["pass"] = False
                hid["kinds"].append("stage" if is_stage else "hidden")
                hid["problems"].append(f"{entries[c.entry].get('pos')}: factor hidden in name ({side} side"
                                       f"{', stage vector' if is_stage else ''}): {why}")
    g["hidden_factor"] = hid

    # ---------------- requirement 18: one source occurrence, one matrix position
    reuse = {"pass": True, "problems": [], "shared_default": [], "shared_group_occurrences": 0}
    rgroups = {}
    for ci, c in enumerate(claimants):
        e = entries[c.entry]
        f = files.get(c.file)
        if c.bare or e.get("computed") or e.get("outside") or f is None or f.lang is None:
            continue
        os_ = [(s0, e0) for s0, e0, idx in occ[ci]
               if not idx or any(tok[c.file][k].cls == "value" for k in idx)]
        if os_:
            rgroups.setdefault((c.file, c.line, c.text), []).append((ci, os_))
    for (path, line, text), members in sorted(rgroups.items(), key=lambda x: (x[0][0], x[0][1], x[0][2])):
        if len(members) < 2:
            continue
        f = files[path]
        v = _view(ctx, path, mode, targets.get(path, set()))
        cap = {o: (group_multiplier(v, o[0], o[1], f.lang, f, tok.get(path, [])) if form == "shu_osher" else None)
               for _, os_ in members for o in os_}

        def valid_share(o, cs):
            if cap[o] is None or len(cs) != cap[o]:
                return False
            ps = [parse_pos(entries[claimants[x].entry].get("pos")) for x in cs]
            if None in ps or len({p[1] for p in ps}) != 1:
                return False
            return all(claimants[x].is_alpha or (claimants[x].role == "factor" and claimants[x].is_beta) for x in cs)

        load = {}

        def place(i):
            if i == len(members):
                return all(len(cs) <= 1 or valid_share(o, cs) for o, cs in load.items())
            ci, os_ = members[i]
            for o in os_:
                cs = load.setdefault(o, [])
                if len(cs) < (1 if cap[o] is None else max(1, cap[o])):
                    cs.append(ci)
                    if place(i + 1):
                        return True
                    cs.pop()
            return False
        if place(0):
            reuse["shared_group_occurrences"] += sum(1 for cs in load.values() if len(cs) > 1)
            continue
        poss = sorted({str(entries[claimants[ci].entry].get("pos")) for ci, _ in members})
        sc = scan_of(path)
        occs = {o for _, os_ in members for o in os_}
        if sc is not None and all(any(a <= o[0] and o[1] <= b for _, a, b in sc.kw_values) for o in occs):
            reuse["pass"] = False                        # refused, but counted as a shared default, not as reuse
            reuse["shared_default"].append(f"{path}:{line} {text!r} feeds {poss} as a keyword default")
            continue
        reuse["pass"] = False
        reuse["problems"].append(f"occurrence reused: {path}:{line} {text!r} ({len(occs)} occurrence(s)) feeds "
                                 f"{len(members)} claimants {poss}")
    g["reuse"] = reuse

    # ---------------- G8
    have = {}
    for e in entries:
        p = parse_pos(e.get("pos"))
        if p:
            have[p] = e
    missing, filled = [], 0
    if s is not None and form in ("butcher", "shu_osher"):
        if form == "butcher":
            for i in range(1, s + 1):
                for j in range(1, i):
                    if ("A", i, j) not in have:
                        missing.append(f"A[{i}][{j}]")
                for j in range(i, s + 1):
                    if ("A", i, j) not in have:
                        filled += 1
            for i in range(1, s + 1):
                if ("b", i, None) not in have:
                    missing.append(f"b[{i}]")
                if art.get("embedded_pair") and ("b_hat", i, None) not in have:
                    missing.append(f"b_hat[{i}]")
        else:
            for i in range(1, s + 1):
                for k in range(i):
                    for key in ("alpha", "beta"):
                        if (key, i, k) not in have:
                            missing.append(f"{key}[{i}][{k}]")
    else:
        missing.append("stages or form unknown")
    g["G8"] = {"pass": not missing, "missing": missing, "structural_zeros_filled": filled}

    # ---------------- mapping
    mp = {"pass": True, "problems": [], "kinds": [], "notes": [], "structural_zeros_filled": filled}
    readings = {}
    lang = out["language"]
    kw_refs = {}                       # keyword-default name -> entries whose computed text names it
    for n, e in enumerate(entries):
        if e.get("computed") and isinstance(e.get("text"), str) and isinstance(e.get("file"), str):
            sc = scan_of(e["file"])
            if sc is not None:
                el = files[e["file"]].lang
                kwn = {k for k, _, _ in sc.kw_values}
                for m in _IDENT.finditer(e["text"]):
                    if norm_name(m[0], el) in kwn:
                        kw_refs.setdefault((e["file"], norm_name(m[0], el)), set()).add(n)
    shared_kw = {n for refs in kw_refs.values() if len(refs) > 1 for n in refs}
    for n, e in enumerate(entries):
        p = parse_pos(e.get("pos"))
        if not p or not isinstance(e.get("text"), str):
            continue
        ef = e.get("file") if isinstance(e.get("file"), str) else art.get("file")
        el = lang_of(ef) if ef else lang
        try:
            if e.get("computed"):
                if n in shared_kw:
                    raise Outside(f"{e['pos']}: computed via shared default", "computed_shared_default")
                raise Outside(f"{e['pos']}: computed", "computed")
            if e.get("outside"):
                raise Outside(f"{e['pos']}: outside the given files", "outside")
            if el is None:
                raise Outside(f"{e['pos']}: no known language for {ef}")
            notes = []
            if p[0] == "beta" and step and isinstance(e.get("factors"), list):
                fr = []
                for x in e["factors"]:
                    if x.strip() == "1":
                        fr.append(("1", ("exact", Fraction(1))))
                    else:
                        fr.append(map_text(x, el, S, notes))
                boxes = [r for r in fr if r[1][0] == "box"]
                non1 = [r for r in fr if not (r[1][0] == "exact" and r[1][1] == 1)]
                if not boxes:
                    if len(non1) == 1:
                        readings[p] = non1[0][0]
                    else:
                        prod = Fraction(1)
                        for r in fr:
                            prod *= r[1][1]
                        readings[p] = frac_text(prod)
                elif len(boxes) == 1 and len(non1) == 1:
                    readings[p] = boxes[0][0]
                else:
                    raise Outside(f"{e['pos']}: product of factors with a box factor and another factor not 1",
                                  "product")
            else:
                readings[p] = map_text(e["text"], el, S, notes)[0]
            for kind, txt in notes:
                mp["notes"].append({"kind": kind, "pos": e["pos"], "text": txt, "file": ef, "line": e.get("line")})
        except Outside as x:
            mp["pass"] = False
            mp["kinds"].append(x.kind if x.form is None else f"{x.kind}:{x.form}")
            mp["problems"].append(str(x) if str(x).startswith(e["pos"]) else f"{e['pos']}: {x}")
    g["mapping"] = mp
    out["mapping"] = {**{k: mp[k] for k in ("notes", "structural_zeros_filled")},
                      "readings": {e.get("pos"): readings[p] for e in entries
                                   for p in [parse_pos(e.get("pos"))] if p in readings}}

    # ---------------- out-of-shape positions (padding)
    shp = {"pass": True, "problems": [], "padding_zeros": 0}
    for e in entries:
        p = parse_pos(e.get("pos"))
        if p is None or s is None or not out_of_shape(p, s) or p not in readings:
            continue
        t = typed_of(readings[p], S)
        if t[0] == "exact" and t[1] == 0:
            shp["padding_zeros"] += 1
        else:
            shp["pass"] = False
            shp["problems"].append(f"{e['pos']}: out-of-shape nonzero ({readings[p]}) for {s} stages")
    g["shape"] = shp

    # ---------------- requirement 17 (report only): sole argument of a call
    out["wrappers"] = []
    for ci, c in enumerate(claimants):
        e = entries[c.entry]
        f = files.get(c.file)
        if c.bare or f is None or f.lang is None:
            continue
        w = wrapper_text(c.text, f.lang)
        if w is None:
            v = _view(ctx, c.file, mode, targets.get(c.file, set()))
            for s0, e0, idx in occ[ci]:
                if idx and not any(tok[c.file][k].cls == "value" for k in idx):
                    continue
                w = wrapper_of(v, s0, e0, f.lang, f)
                if w:
                    break
        if w:
            out["wrappers"].append({"pos": e.get("pos"), "text": c.text, "file": c.file, "line": c.line,
                                    "wrapper": w[0], "narrowing": w[1], "computed": bool(e.get("computed"))})
    out["computed_by_name"] = sum(1 for e in entries if e.get("computed") and isinstance(e.get("text"), str)
                                  and _IDENT.fullmatch(e["text"].strip()))
    out["doc_code_mismatch"] = art.get("doc_code_mismatch")

    # ---------------- row and cause
    order = [("schema_refusal", ("G1",)), ("verbatim_refusal", ("G2",)),
             ("maximal_literal_refusal", MAXIMAL_GUARDS),
             ("coverage_refusal", ("G11",)), ("incomplete", ("G8",)),
             ("outside_input_form", OUTSIDE_GUARDS)]
    out["row"] = next((row for row, ks in order if any(not g[k]["pass"] for k in ks)), "typed")
    out["causes"] = causes_of(out["row"], g)
    out["cause"] = out["causes"][0] if out["causes"] else None
    out["all_causes"] = [c for row, ks in order if any(not g[k]["pass"] for k in ks) for c in causes_of(row, g)]
    if out["row"] == "typed":
        out["items"] = build_items(art, readings)
        out["seen"] = any(is_seen({it["form"]: it["raw"]}) for it in out["items"])
    return out


OUTSIDE_GUARDS = ("G13", "hidden_factor", "reuse", "shape", "mapping")
MAXIMAL_GUARDS = ("G10", "sign", "call")
G13_CAUSE = {"twice": "G13 name bound more than once", "not_literal": "G13 bound value not a literal",
             "unbound": "G13 name not resolved in the file"}
MAPPING_CAUSE = {"computed": "computed", "computed_shared_default": "computed via shared default",
                 "outside": "outside the given files", "exponent": "exponent rewrite loses the box",
                 "arithmetic": "arithmetic or other form", "quotient": "quotient (box operand, zero or signed "
                 "denominator)", "product": "step-code product with a box factor", "other": "other"}
G11_FORMS = ("Fortran fixed-form label (cols 1-5)", "Fortran fixed-form continuation (col 6)",
             "Fortran fixed-form past col 72", "C++ template argument", "Cython declarator")


def causes_of(row, g):
    """Cause tags of a refusal row, the first one being THE cause (see CAUSES in the module docstring)."""
    if row in ("typed", "not_type_T", None):
        return []
    if row == "schema_refusal":
        return ["G1 invented off-schema field" if any("unknown field" in p for p in g["G1"]["problems"])
                else "G1 schema other"]
    if row == "verbatim_refusal":
        return ["G3 bare unit" if not g["G3"]["pass"] else "G2 verbatim"]
    if row == "maximal_literal_refusal":
        out = []
        if not g.get("sign", {"pass": True})["pass"]:
            out.append("sign lost")
        if not g.get("call", {"pass": True})["pass"]:
            out.append("literal inside call")
        if not g["G10"]["pass"]:
            out.append("G10 '/'" if "slash" in g["G10"]["kinds"] else "G10 other")
        return out
    if row == "coverage_refusal":
        g11 = g["G11"]
        if g11["no_code"]:
            return ["G11 no_code"]
        forms = list(g11.get("subscript_forms") or []) + list(g11.get("uncovered_forms") or [])
        if forms and all(x in G11_FORMS for x in forms):
            return [f"G11 {x}" for x in G11_FORMS if x in forms]
        if g11.get("subscript_forms"):
            return ["G11 RHS subscript"]
        return ["G11 other"]
    if row == "incomplete":
        return ["G8 incomplete"]
    out = []
    out += [G13_CAUSE[k] for k in dict.fromkeys(g["G13"]["kinds"])]
    hk = g["hidden_factor"].get("kinds") or (["hidden"] if not g["hidden_factor"]["pass"] else [])
    if "hidden" in hk:
        out.append("factor hidden in name")
    if "stage" in hk:
        out.append("factor hidden in name: stage vector")
    if g["reuse"]["problems"]:
        out.append("occurrence reused")
    if g["reuse"]["shared_default"]:
        out.append("computed via shared default")
    if not g["shape"]["pass"]:
        out.append("out-of-shape nonzero")
    for k in g["mapping"]["kinds"]:
        kind, _, form = k.partition(":")
        c = f"typed_entry refused the literal form: {form}" if kind == "literal_form" else MAPPING_CAUSE[kind]
        if c not in out:
            out.append(c)
    return out


def out_of_shape(p, s):
    """A position outside the shape of an explicit s-stage method: A on/above the diagonal or beyond s, b/b_hat/c
    beyond s, alpha/beta[i][k] with i > s or k >= i."""
    key, i, j = p
    if key == "A":
        return i > s or j > s or j >= i
    if key in ("alpha", "beta"):
        return i > s or j >= i
    return i > s


def typed_of(reading, S):
    if "/" in reading:
        return ("exact", Fraction(reading))
    return typed_entry(reading, S)


_WRAP_TEXT = re.compile(r"\s*(?P<name>(?:[A-Za-z_]\w*\s*(?:\.|->|::)\s*)*[A-Za-z_]\w*)\s*\(\s*(?P<arg>[^,()]+|\([^()]*\)"
                        r"(?:\s*/\s*\([^()]*\))?)\s*(?:,\s*(?:kind\s*=\s*)?(?P<kind>\w+)\s*)?\)\s*")
_CAST_TEXT = re.compile(r"\s*\(\s*(?P<name>(?:const\s+)?[A-Za-z_]\w*)\s*\)\s*(?P<arg>[^,()]+)\s*")


def wrapper_text(text, lang):
    """Req 17 when the recorded text itself is the wrapper call (TF(0.5), real(0.5, 4), C (float)0.5)."""
    m = _WRAP_TEXT.fullmatch(text)
    if m and literal_expression(m["arg"], lang) and m["name"] not in _CALL_EXCLUDED:
        if m["kind"] is not None and not lang.startswith("fortran"):
            return None
        name = re.sub(r"\s+", "", m["name"])
        last = re.split(r"\.|->|::", name)[-1].lower()
        kind = m["kind"].lower() if m["kind"] else None
        narrow = last in _NARROW or (lang == "c" and last == "float") or \
            (lang.startswith("fortran") and last == "real" and (kind is None or kind in _SINGLE_KINDS))
        return (name + ("" if kind is None else f"(..,{kind})"), narrow)
    m = _CAST_TEXT.fullmatch(text)
    if m and lang == "c" and literal_expression(m["arg"], lang):
        return (f"({m['name']})", m["name"].split()[-1] in ("float", "half"))
    return None


def _maximal(c, L, R, v, s0, e0, f, step, claimants, occ, ci, tok, comps):
    """G10 on the occurrence [s0, e0) of claimant c: (None, names) if maximal (names: the bare names of the '*'-chain
    when the step-code exception applied, for B2), else (kind, reason) with kind 'slash' or 'other'."""
    lang = f.lang

    def bad(nb):
        kind, txt, _, gap = nb
        if kind in ("mul", "div", "addsub", "op"):
            return True
        if kind in ("name", "num") and not gap:
            return True
        return False
    lead_sign = c.text.strip()[:1] in "+-"
    if lead_sign:
        kind, txt, _, gap = L
        if kind in ("name",) or (kind == "num" and not (lang == "julia" and gap)) or \
                (kind == "sep" and txt in (")", "]", "}")):
            return "other", "its leading sign is a binary operator here"
    if not bad(L) and not bad(R):
        return None, []
    if "div" in (L[0], R[0]):
        d = L[1] if L[0] == "div" else R[1]
        return ("slash" if "/" in d else "other"), f"'{d}' next to it (a quotient or power not recorded whole)"
    if not step or not (c.is_alpha or (c.role == "factor" and c.is_beta)):
        side = L if bad(L) else R
        return "other", f"'{side[1]}' next to it: not a maximal literal"
    # the step-code exception
    toks = tok.get(c.file, [])
    others = [(s, e) for cj in range(len(claimants)) if cj != ci and not claimants[cj].bare
              and claimants[cj].file == c.file for s, e, _ in occ[cj]]
    def okside(nb):
        return nb[0] in ("end", "addsub") or (nb[0] == "sep" and nb[1] in ("=", "(", ",", ";"))
    elems = []
    for mul, direction in ((L, -1), (R, +1)):
        if mul[0] != "mul":
            if not okside(mul):
                return "other", f"'{mul[1]}' next to it, and the step-code '*' exception does not apply"
            continue
        # right: the chain starts after the operator; left: it ends before the operator's first character
        start = mul[2] + len(mul[1]) if direction > 0 else mul[2] - len(mul[1]) + 1
        ch, beyond = _chain(v, start, direction, lang, f, toks)
        if not ch:
            return "other", f"'{mul[1]}' next to it with no operand"
        if beyond[0] == "div":
            return ("slash" if "/" in beyond[1] else "other"), \
                f"'{beyond[1]}' at the end of the '*'-chain (a quotient or power not recorded whole)"
        if beyond[0] in ("name", "num") and not beyond[3]:
            return "other", f"'{beyond[1]}' glued to the '*'-chain"
        elems += ch
    for cs_, ce_, _kind in elems:
        inside = _blank(v[cs_:ce_], [(max(s, cs_) - cs_, min(e, ce_) - cs_) for s, e in others
                                     if s < ce_ and e > cs_ and "/" in v[s:e]])
        inside = _blank(inside, [(t.start - cs_, t.end - cs_) for t in toks if cs_ <= t.start and t.end <= ce_])
        if "/" in inside:
            return "slash", "a '/' inside the '*'-chain that is not a whole recorded quotient"
        # every literal of the chain consumed by another entry/factor (or an RHS subscript matching a position)
        line = f.line_of(cs_)
        for k, t in enumerate(toks):
            if not (cs_ <= t.start < ce_):
                continue
            if t.cls == "rhs_sub":
                n = int(t.text.replace("_", ""))
                cs = comps.get((c.file, f.line_of(t.start)), set())
                if n in cs or n - 1 in cs:
                    continue
                return "other", f"chain literal {t.text} (a subscript) matches no recorded position"
            if t.cls != "value":
                continue
            if not any(cj != ci and not claimants[cj].bare and any(k in idx for _, _, idx in occ[cj])
                       for cj in range(len(claimants)) if claimants[cj].file == c.file):
                return "other", f"chain literal {t.text} at line {line} is consumed by no other entry/factor"
    if not elems:
        return "other", "next to an operator, and the step-code '*' exception does not apply"
    return None, [v[s:e].strip() for s, e, kind in elems if kind == "name"]


def build_items(art, readings):
    """The typed object(s) in the item form of benchmark/crosscheck_rk."""
    s, aid = art["stages"], art["artifact_id"]
    base = {"stages": s, "known_order": None, "variant": "original", "artifact_id": aid}
    if art["form"] == "shu_osher":
        raw = {"alpha": [[readings[("alpha", i, k)] for k in range(i)] for i in range(1, s + 1)],
               "beta": [[readings[("beta", i, k)] for k in range(i)] for i in range(1, s + 1)]}
        return [{**base, "id": aid, "form": "shu_osher", "raw": raw}]
    A = [[readings[("A", i, j)] if j < i else "0" for j in range(1, s + 1)] for i in range(1, s + 1)]
    b = [readings[("b", i, None)] for i in range(1, s + 1)]
    if art.get("embedded_pair"):
        bh = [readings[("b_hat", i, None)] for i in range(1, s + 1)]
        return [{**base, "id": f"{aid}.b", "form": "butcher", "raw": {"A": A, "b": b}},
                {**base, "id": f"{aid}.bhat", "form": "butcher", "raw": {"A": [r[:] for r in A], "b": bh}}]
    return [{**base, "id": aid, "form": "butcher", "raw": {"A": A, "b": b}}]


# ---------------------------------------------------------------- SEEN

_SEEN_ROWS = None
_CROSS_ITEMS = None


def _seen_data():
    global _SEEN_ROWS, _CROSS_ITEMS
    if _SEEN_ROWS is None:
        _SEEN_ROWS = [json.loads(x) for x in (ROOT / "benchmark/artifacts/SEEN.jsonl").read_text().splitlines()
                      if x.strip()]
        _CROSS_ITEMS = [json.loads(x) for x in (ROOT / "benchmark/crosscheck_rk/items.jsonl").read_text()
                        .splitlines() if x.strip()]
    return _SEEN_ROWS, _CROSS_ITEMS


def is_seen(method) -> bool:
    rows, items = _seen_data()
    try:
        A, b = SEENM.butcher(method)
    except ValueError:
        return False
    mine = SEENM._form(A, b, None)
    for r in rows:
        nf = r["normalized"]
        conv = {"s": nf["s"], "A": [[tuple(Fraction(x) for x in e) for e in row] for row in nf["A"]],
                "b": [tuple(Fraction(x) for x in e) for e in nf["b"]],
                "c": [tuple(Fraction(x) for x in e) for e in nf["c"]]}
        if SEENM._forms_meet(mine, conv):
            return True
    done = set()
    for it in items:
        key = json.dumps([it["form"], it["raw"]], sort_keys=True)
        if key in done:
            continue
        done.add(key)
        if SEENM.match(method, {it["form"]: it["raw"]}):
            return True
    return False


# ---------------------------------------------------------------- a record

def load_record(record, read_source, chunk=None, S=6) -> list:
    """Every artifact of one adjudicated record -> its evaluation (see evaluate_artifact)."""
    rec_p, reg_p = record_schema(record)
    out = []
    meta = {"repository": record.get("repository") if isinstance(record, dict) else None,
            "commit": record.get("commit") if isinstance(record, dict) else None, "chunk": chunk}
    for n, r in enumerate(record.get("regions") or [] if isinstance(record, dict) else []):
        if not isinstance(r, dict):
            continue
        for a in r.get("artifacts") or []:
            out.append(evaluate_artifact(a, read_source, S, rec_p, reg_p.get(n, []),
                                         {**meta, "region": r.get("id")}))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("record")
    ap.add_argument("--clones", required=True)
    ap.add_argument("--S", type=int, default=6)
    a = ap.parse_args(argv)
    rec = json.loads(Path(a.record).read_text())
    clone = Path(a.clones) / rec["repository"].replace("/", "__")
    src = GitSource(clone, rec["commit"])
    if not src.has_commit():
        print(f"commit {rec['commit']} not in {clone}: refusing to start", file=sys.stderr)
        return 2
    for r in load_record(rec, src, Path(a.record).stem, a.S):
        print(json.dumps(r, sort_keys=True, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
