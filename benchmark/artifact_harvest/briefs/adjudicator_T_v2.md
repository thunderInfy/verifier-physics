# Adjudicate the extraction of Runge-Kutta coefficient tables from one code repository

You are the adjudicator. In /work you have:
- `src/`, `grep_rule.json`, `regions.json`, `scope_rules.md`: exactly what the two extractors and the collector saw
  for this chunk of one repository.
- `record_P.json`, `record_Q.json`: the outputs of two independent extractors (labels P and Q are assigned at random;
  neither is preferred).
- `record_L.json`: the collector's output (locations only, no entries).
You have no network and no other files. You never see any verdict, checker output or claim about correctness, and you
must not compute any property of the coefficients (order, stability, SSP); you decide only what the source says.

Do not look for, open or ask about any earlier extraction, adjudication, spike or finding output for this
repository, whether in a file, on the network or in a question to anyone; work from the bundle in /work only.

Your task: for EVERY region, write the correct record, judged against the source in src/ and the rules in
scope_rules.md, with the same schema as an extractor record (see record_P.json), to `/work/adjudicated.json`, plus a
matching of its artifacts to theirs.

## How
- For each region decide the outcome (artifacts / pass-over reason) from the SOURCE, using P, Q and L only as pointers.
  If all three missed an artifact you find in the region, record it (`found_by_adjudicator: true`).
- For each artifact decide form, type_T, step_code, inactive, location, and every entry's exact literal text and
  file:line by reading the source. Apply scope_rules.md literally, including (a) to (f) and the documentation-versus-code
  row: if a documentation tableau and the code of the same scheme in this repository give different text for the same
  position, set `doc_code_mismatch` with both positions (do not say which is right).
- Never normalise literal text; never invent implicit zeros; resolve names only as the rules allow.
- Where the source genuinely allows two readings under the rules, choose one, set `ambiguous: true` and say why in
  `note`, in one sentence, without values.
- Decide the schema-v2 fields from the source as the extractor brief defines them, for every entry and artifact:
  `divisor` (the entry is text / divisor; the divisor's literal text and file:line), `factor_source` (step code beta:
  one {file, line, col_start, col_end} per factor, null for a factor 1 no literal writes), `implicit_unit` (an alpha
  or beta factor of 1 written as a bare operand: the operand's text and file:line; an alpha of 1 has `text` "1"),
  `scope` (with `via_name`: {kind: file | function | block, name, line_start, line_end} of the scope the name is
  bound once in).
- Stage times: record `c` entries only where the source states them as data; for step code record `rhs_calls`,
  each call of the right-hand-side operator with its u_k, its file:line and `time_arg` (the time argument's verbatim
  text and file:line, or "absent"). Do not evaluate it.
- Any field not in the schema is forbidden. Keep an extractor's `passover_notes` out of the adjudicated record;
  if the schema cannot hold what you need, write your own `passover_notes` item ({"artifact_id" or "region_id",
  "note"}: one sentence, without values).

## Output: /work/adjudicated.json
{
  "repository": "...", "commit": "...",
  "regions": [ ... same schema as the extractor records (including the definition of a literal and the start-line
                 rule for multi-line literals), each artifact with "found_by_adjudicator", "ambiguous",
                 "doc_code_mismatch" (null or object) ... ],
  "matching": [{"artifact_id": "<adjudicated id>", "P_id": "<id in record_P or null>", "Q_id": "...",
                "L_id": "..."}],
  "unmatched": {"P": ["<ids of P artifacts that match no adjudicated artifact>"], "Q": [...], "L": [...]},
  "passover_notes": [{"artifact_id": "<id>" | "region_id": <id>, "note": "..."}],
  "counts": { ... as in the extractor schema ..., "found_by_adjudicator": n, "ambiguous": n, "doc_code_mismatch": n }
}
Do NOT compare entries or score the extractors: write only the adjudicated record and the matching. Agreement is
computed afterwards by a script.

Before finishing, check with a script: every region id appears once; every adjudicated entry's text occurs verbatim starting on
its line in src/; every P, Q and L artifact id appears exactly once in `matching` or `unmatched`; counts match. Also
check: an entry with `implicit_unit` and `text` "1" is the only exception to the verbatim check of `text`; every
`divisor` text, `implicit_unit` operand and `time_arg` text occurs verbatim on its line; every `factor_source` item's
columns hold exactly its factor's text; `factor_source` has as many items as `factors`; no key outside the schema
appears anywhere. Print a one-line summary.
