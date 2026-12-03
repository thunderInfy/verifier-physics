EXPLORATORY: execution-extraction spike. Nothing here is a round-2 result.

# Comparison rules, fixed before any extraction was run

Committed before any adapter was run. The brief's rules 1-7 apply; this file makes rule 3 and rule 7 concrete
for the literal shapes found in the adjudicated records.

## Population
The 74 artifacts with `type_T: true` in `benchmark/artifact_harvest/extracted/*/adjudicated.json`. An artifact is
keyed by (repository, artifact_id) because ids repeat across repositories. Nothing else is added.

## Execution value of a position
- Step code: the tagging probe (`probe.py`) gives each right-hand-side call a fresh symbol K_j and records its
  state argument as the stage value U_j (U_0 = the step input). A stage value is read in the form the code wrote it:
  the expression tree is expanded down to earlier stage values and to dt*K_j, stopping at any object that was passed
  to the right-hand side as a state argument. That gives Shu-Osher alpha[i][j] (coefficient of U_j in U_i) and
  beta[i][j] (coefficient of dt*K_j in U_i), with U_s the value the step returns or leaves in the state. The fully
  expanded form (Butcher A, b, c) is reported as well. c is read from the time argument of each call when the code
  passes one: c[j+1] is the dt-coefficient of the time argument of the call that gives K_j, following the round-1
  record layout (c indexed by the stage whose value is formed, shifted by one from K's index). Where a record uses a
  different c layout, the record's own layout is followed and the mapping is stated in the adapter.
- Coefficients use Python's own arithmetic: integers become `Fraction`, so integer quotients stay exact; any
  coefficient that meets a float becomes a float with IEEE rounding at each operation, in the order the expression
  tree combines coefficients. That is a model of what the code computes on the coefficients, not a bit-for-bit claim
  about a float run on data (there the coefficient never exists apart from the data).
- Tables: the value the constructor stores (Fraction / Rational exact; a Float64 is converted exactly to a rational).

## Adjudicated value of a position (rule 3)
- If the entry has `factors`, the value is their product: `1` is 1, `/N` divides by N, anything else is a numeric
  literal expression. Otherwise the value is the entry's `text` as a numeric literal expression.
- If every factor / the text consists only of integer literals with `*`, `/`, `//`, unary `-` and parentheses, the
  value is the exact rational (exact quotient), and it is flagged "exact".
- Otherwise it is evaluated in IEEE double, left to right as written, with the language's own semantics (Python:
  float(); Julia: parse(Float64, ...), with `//` exact and `/` of two integers giving Float64). Kind suffixes are
  stripped before parsing: Fortran `_dp`, `_wp`, `_rk` and any `_<name>` kind, `d`/`D` exponent becomes `e`;
  C/C++ suffixes `f`, `F`, `l`, `L`. (No Fortran/C/C++ artifact is executed in this spike, so these strips are listed
  for completeness only.)
- A text that is not a numeric literal expression after these steps (for example a variable name without factors)
  is "not comparable" and counted apart; it is never guessed.

## Equality
- If the execution value is exact (it never met a float), compare exact rationals with the adjudicated value; if the
  adjudicated value is a float, compare the execution rational with the exact value of that double.
- If the execution value is a float, compare it with the nearest double of the adjudicated value (an exact
  adjudicated rational is rounded to nearest; a double is used as is). Equal bit patterns = agree.
- A position present in the record and absent from the execution counts as execution value 0 (a written 0.0 in the
  record then agrees). A nonzero execution coefficient at a position the record does not list counts as
  "execution only". A record position whose execution value is 0 while the record value is nonzero is a mismatch.
- Every mismatch is a finding: repository, file:line, artifact id, position, both values.

## Rule 7 table
For every artifact execution extracts: its round-1 loader row and cause from `round1/loader_S6.jsonl`. For each
refusal row (maximal_literal_refusal, coverage_refusal, outside_input_form; schema_refusal and incomplete apart):
all record positions agree = false alarm for values; any mismatch = real mismatch (listed).
