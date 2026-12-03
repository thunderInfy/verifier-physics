# Collect Runge-Kutta coefficient tables from the hit regions of one code repository

You are a collector. In /work you have:
- `src/`: copies of some source files of ONE software repository, at their original relative paths (only files that
  contain at least one region below).
- `grep_rule.json`: the search rule that produced the regions, verbatim (its pass-over reasons are in
  `passover_reasons`).
- `regions.json`: the repository's name, its commit, and the list of T regions (each: `id`, `path` under src/,
  `start_line`, `end_line`, 1-based, inclusive). If the repository was split into chunks, this file holds one chunk;
  an artifact may then also be recorded by another chunk's collector (duplicates across chunks are removed later by
  file and lines; you need not worry about them).
You see only these files, not the whole repository.

Your task: for EVERY region, either record each artifact (type T, or an explicit Runge-Kutta method in another
layout, see below) that lies at least partly inside the region, or pass the region over with exactly one of the
listed reasons. Write the result to `/work/collected.json` and nothing
else.

## What a type-T artifact is
An explicit Runge-Kutta method written out as literal coefficient data in the code:
- Butcher form: the matrix A (strictly lower triangular for an explicit method), the weights b, and optionally the
  nodes c; or
- Shu-Osher form: the arrays alpha and beta of an explicit strong-stability-preserving method.
The data may be laid out as nested arrays, separate scalar assignments (a21 = ..., b1 = ...), constants in a struct
or class, rows of a table, or similar. An embedded pair (two weight vectors b and b-hat) is ONE artifact.
Entries written as expressions of constants (1/6, 1.0/6.0, sqrt(2)/2, Rational(1,3)) are literal data and count.
Coefficients produced by a loop or a formula from parameters at run time are not literal: pass that region over as
"generated or computed: ..." and say so in `note`.

Explicit Runge-Kutta methods in OTHER layouts are NOT type T, but you still record them so we know they were there:
a low-storage (2N/2S) scheme's coefficient arrays (e.g. A_k, B_k) -> form "low_storage"; any other explicit RK
coefficient layout that is neither Butcher nor Shu-Osher -> form "other_explicit_rk". Record them as artifacts with
that form; do not convert them to Butcher form.
Not T ("out of type"): implicit or IMEX tableaux (A with entries on or above the diagonal for an implicit part),
fluxes, Riemann solvers, stencils, limiters, Rosenbrock or multistep coefficients.

## Rules
- An artifact is IN if at least one of its literal entries lies on a line inside the region. Record the WHOLE
  artifact (all its lines, even outside the region), once. If the same artifact (same file, same literal lines) was
  already recorded from another region, do not record it again; if the later region holds no other artifact, pass it
  over as "duplicate" and name the artifact_id it duplicates in `note`.
- A region may hold several artifacts; record each.
- Do not judge whether the coefficients are correct, what order the method has, or whether a comment's claim is true.
  Do not compute anything from the coefficients. You only LOCATE artifacts: you do not copy their entries (separate
  extractors do that later, blind to you).
- Pass-over reasons: use the text of `passover_reasons` exactly (choose the closest one; for "unreadable" add why).
  A region with at least one T artifact is never passed over. A region whose only coefficient data is out of type
  (e.g. an implicit tableau) is passed over as "out of type"; say what it holds in `note`.
- If an artifact's lines continue into a file you were not given (e.g. its table is defined elsewhere), record what
  you can locate and add a remark; if you cannot locate it at all, pass the region over as "unreadable: continues
  outside the provided files".
- `name_in_code` is the code's own identifier, verbatim, or null. `remarks` describe LAYOUT ONLY (nested array,
  scalar assignments, struct, row order, indexing base, embedded pair). Never write entry values, an order, an
  accuracy or stability claim, or your own identification of the method (e.g. do not write "classical RK4" unless
  that exact text is the code's identifier, and then only in name_in_code). Same for `note`.
- You have no network and no other files. Do not guess at code you cannot see.

## Output: /work/collected.json
{
  "repository": "...", "commit": "...",
  "regions": [
    {"id": ..., "outcome": "artifacts" | "passover", "reason": "<exact passover text or null>", "note": "...",
     "artifacts": [
       {"artifact_id": "<region id>.<n>", "form": "butcher" | "shu_osher" | "low_storage" | "other_explicit_rk", "type_T": true | false (true only for butcher / shu_osher),
        "name_in_code": "<variable, function or class name, or null>",
        "file": "<path>", "lines": [first, last],
        "remarks": "<anything a later reader needs: layout, indexing base, embedded pair, etc.>"}
     ]}
  ],
  "counts": {"regions": n, "with_artifacts": n, "passover_by_reason": {"<reason>": n}, "artifacts": n, "artifacts_type_T": n, "explicit_rk_other_layouts": n}
}
`lines` = the first and last line holding any literal entry of the artifact. `remarks`: layout (nested array, scalar
assignments, struct, ...), whether an embedded pair, anything a later reader needs to find every entry.

Before finishing, check: every region id in regions.json appears exactly once in your output; every artifact's lines are within the file; `counts` match. Print a one-line summary.
