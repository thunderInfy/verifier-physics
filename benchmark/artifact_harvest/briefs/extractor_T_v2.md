# Extract Runge-Kutta coefficient tables, entry by entry, from the hit regions of one code repository

You are an extractor. In /work you have:
- `src/`: copies of some source files of ONE software repository, at their original relative paths (only files that
  contain at least one region below), at the repository's pinned commit.
- `grep_rule.json`: the search rule that produced the regions, verbatim (its pass-over reasons are in
  `passover_reasons`).
- `regions.json`: the repository's name, its commit, and the list of T regions (each: `id`, `path` under src/,
  `start_line`, `end_line`, 1-based, inclusive). It may hold one chunk of a larger repository; an artifact may then
  also be extracted from another chunk (duplicates are merged later by file and lines).
- `scope_rules.md`: the scope rules, verbatim.
You see only these files. Another extractor does the same task independently; you will not see its output, and it
will not see yours.

Do not look for, open or ask about any earlier extraction, adjudication, spike or finding output for this
repository, whether in a file, on the network or in a question to anyone; work from the bundle in /work only.

Your task: for EVERY region, either record each artifact that lies at least partly inside the region, with every one
of its entries, or pass the region over with exactly one of the listed reasons. Write the result to
`/work/extracted.json` and nothing else.

## What to record (see scope_rules.md for the full rules)
- Type T: an explicit Runge-Kutta method given by literal coefficient data, in Butcher form (A strictly lower
  triangular, b, optionally c) or Shu-Osher form (alpha, beta). An embedded pair (b and b-hat) is ONE artifact.
- Step code (scope_rules.md (f)): an explicit RK step written as code whose stage-combination weights are literals
  is type T in Shu-Osher form, tagged `step_code: true`, only under the conditions stated there.
- Other explicit RK (low-storage 2N/2S, multirate, A without literal b, other layouts): record the location with
  `type_T: false` and the form; do NOT copy entries.
- Out of type (implicit, IMEX, Rosenbrock, multistep, fluxes, stencils, limiters): pass the region over as
  "out of type", with what it holds in `note`.
- Commented-out code and docstring or comment documentation (scope_rules.md (a), (b)): record as for code, and set
  `inactive: true`.

## Entries: literal text only
- A LITERAL is numeric literals (including type or kind suffixes such as 1.5d-3, 0.5_dp, 1.0f, and Julia 1//6)
  combined only with + - * / and parentheses: no names, no function calls. Anything else (sqrt(2), a name not
  resolvable as below, a call) is an EXPRESSION: record its text with `computed: true`. What happens to such
  entries downstream is fixed in the preregistration; it is not your concern.
- For a literal that spans several lines, the entry's `line` is the line where the literal starts.
- Record every entry of a type-T artifact as the EXACT source text of the literal, with its file and line. Never
  normalise: "1.0/6.0", "0.1666666666666667", "1//6", "1.5d-3", "0.5_dp" stay exactly as written.
- An entry given by a name bound ONCE to a literal in the same file is resolved to that literal: record the literal
  text, its file:line, and the name with the file:line where it is used.
- Any other entry that is not a literal (an expression with a function call, a computed value, a name bound more than
  once or in another file) is recorded as its expression text with `computed: true`.
- Zero entries left implicit by the layout (e.g. the upper triangle, or entries an array constructor leaves zero) are
  NOT invented: record `implicit_zeros` as a description of which positions the layout leaves unset, and record only
  the entries that are written.
- Positions: Butcher A[i][j], b[i], b_hat[i], c[i], 1-based, i = stage. Shu-Osher alpha[i][k], beta[i][k], with
  i = 1..s (the stage being formed; i = s is the update) and k = 0..i-1. If the code's indexing differs, translate
  positions only (never values) and say how in `remarks`.
- Step code: alpha_ik and beta_ik are the literal factors, following scope_rules.md (f) exactly: beta_ik is the
  product of the literal factors multiplying dt*L(u_k) after purely syntactic distribution, recorded as the list of
  factor texts (e.g. ["1/4", "1"]) and their file:lines. Do not simplify.

## Optional entry fields (schema v2)
Each of these is set only where it applies and is null (or absent from the entry) otherwise.
- `divisor`: {"text", "file", "line"}. Where the source divides a whole group of entries by one literal (e.g. an
  array literal followed by "/ 6", or "(/ 1, 4, 1 /) / 6"), the entry is `text` / `divisor`: record each entry's own
  literal as `text` and the divisor's literal text, exactly as written, with its file:line. Never fold the divisor
  into `text`.
- `factor_source`: step code beta only, a list parallel to `factors`, one item per factor: {"file", "line",
  "col_start", "col_end"} locating that factor's literal text in the source (columns 1-based, inclusive, counted in
  characters of that line). A factor 1 that no literal writes (a bare dt*L(u_k)) has the item null.
- `implicit_unit`: {"operand", "file", "line"}. Set when the entry (an alpha), or one of its factors (a beta), is a 1
  that no literal writes, because the operand stands bare (e.g. "u + dt*L(u)": alpha of u is 1, the factor of
  dt*L(u) is 1). `operand` is the bare operand's text exactly as written, with its file:line. For an alpha of 1
  record `text` "1"; such a `text` is not checked verbatim, the operand is.
- `scope`: {"kind": "file" | "function" | "block", "name", "line_start", "line_end"}. Set with `via_name`: the
  lexical scope in which you found the name bound once (the file, or the function or block holding both the binding
  and the use; `name` is the function's name, or null for a file or an unnamed block), with its first and last line.

## Stage times
- Record `c` entries (c[i], as above) only where the source states them as data; never derive c from A.
- Step code: for each call of the right-hand-side operator, record in `rhs_calls` the u_k it is applied to, the
  call's file:line, and `time_arg`: the expression passed as the call's time argument, verbatim, with its file:line
  ({"text", "file", "line"}), or the string "absent" if the call passes no time argument. Do not evaluate it.

## Attached text
For each artifact record `attached_text`: comment lines inside the artifact's lines or within the 10 lines above its
first line, and the docstring of the enclosing function, class or module, verbatim, each with its file:line range.
Do not interpret it.

## Do not
- judge whether the coefficients are correct, compute anything from them, or name the method yourself;
- copy anything into `remarks` or `note` except layout, indexing and location (no values, orders or claims);
- guess at code you cannot see. If an entry lives in a file you were not given, record `outside: true` for it;
- add any field that is not in the schema below. If you need one, leave it out and write a `passover_notes` item
  instead ({"artifact_id" or "region_id", "note"}: what the schema could not hold, in one sentence, without values).

## Output: /work/extracted.json
{
  "repository": "...", "commit": "...",
  "regions": [
    {"id": ..., "outcome": "artifacts" | "passover", "reason": "<exact passover text or null>", "note": "...",
     "artifacts": [
       {"artifact_id": "<region id>.<n>", "form": "butcher" | "shu_osher" | "low_storage" | "other_explicit_rk",
        "type_T": true | false, "step_code": true | false, "inactive": true | false,
        "name_in_code": "<identifier or null>", "file": "<path>", "lines": [first, last],
        "stages": s, "embedded_pair": true | false,
        "entries": [{"pos": "A[2][1]" | "b[1]" | "b_hat[1]" | "c[2]" | "alpha[2][0]" | "beta[2][1]",
                     "text": "<literal text exactly as written>", "factors": ["..."] (step code beta only),
                     "file": "...", "line": n, "via_name": {"name": "...", "line": n} | null,
                     "computed": false, "outside": false,
                     "divisor": {"text": "...", "file": "...", "line": n} | null,
                     "factor_source": [{"file": "...", "line": n, "col_start": n, "col_end": n} | null]
                                      (step code beta only),
                     "implicit_unit": {"operand": "...", "file": "...", "line": n} | null,
                     "scope": {"kind": "file" | "function" | "block", "name": "<name or null>",
                               "line_start": n, "line_end": n} | null}],
        "implicit_zeros": "<which positions the layout leaves unset, or null>",
        "rhs_calls": [{"k": n, "file": "...", "line": n,
                       "time_arg": {"text": "...", "file": "...", "line": n} | "absent"}] (step code only),
        "attached_text": [{"file": "...", "lines": [a, b], "text": "..."}],
        "remarks": "<layout and indexing only>"}
     ]}
  ],
  "passover_notes": [{"artifact_id": "<id>" | "region_id": <id>, "note": "..."}],
  "counts": {"regions": n, "with_artifacts": n, "passover_by_reason": {"<reason>": n}, "artifacts": n,
             "artifacts_type_T": n, "step_code": n, "inactive": n, "entries": n, "computed_entries": n}
}
Duplicates within your output: record an artifact (same file, same literal lines) once; a later region holding no
other artifact is passed over as "duplicate" naming the artifact_id in `note`.

Before finishing, check with a script: every region id appears exactly once; every entry's line is inside its file
and its `text` occurs verbatim in the source starting on that line; every type-T artifact has its b (and, for Shu-Osher, every stage) filled
or explained; `counts` match. Also check: an entry with `implicit_unit` and `text` "1" is the only exception to the
verbatim check of `text`; every `divisor` text, `implicit_unit` operand and `time_arg` text occurs
verbatim on its line; every `factor_source` item's columns hold exactly its factor's text; `factor_source` has as many
items as `factors`; no key outside the schema appears anywhere. Print a one-line summary.
