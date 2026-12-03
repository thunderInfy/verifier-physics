# Adjudicate the extraction of Runge-Kutta coefficient tables from one code repository

You are the adjudicator. In /work you have:
- `src/`, `grep_rule.json`, `regions.json`, `scope_rules.md`: exactly what the two extractors and the collector saw
  for this chunk of one repository.
- `record_P.json`, `record_Q.json`: the outputs of two independent extractors (labels P and Q are assigned at random;
  neither is preferred).
- `record_L.json`: the collector's output (locations only, no entries).
You have no network and no other files. You never see any verdict, checker output or claim about correctness, and you
must not compute any property of the coefficients (order, stability, SSP); you decide only what the source says.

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

## Output: /work/adjudicated.json
{
  "repository": "...", "commit": "...",
  "regions": [ ... same schema as the extractor records (including the definition of a literal and the start-line
                 rule for multi-line literals), each artifact with "found_by_adjudicator", "ambiguous",
                 "doc_code_mismatch" (null or object) ... ],
  "matching": [{"artifact_id": "<adjudicated id>", "P_id": "<id in record_P or null>", "Q_id": "...",
                "L_id": "..."}],
  "unmatched": {"P": ["<ids of P artifacts that match no adjudicated artifact>"], "Q": [...], "L": [...]},
  "counts": { ... as in the extractor schema ..., "found_by_adjudicator": n, "ambiguous": n, "doc_code_mismatch": n }
}
Do NOT compare entries or score the extractors: write only the adjudicated record and the matching. Agreement is
computed afterwards by a script.

Before finishing, check with a script: every region id appears once; every adjudicated entry's text occurs verbatim starting on
its line in src/; every P, Q and L artifact id appears exactly once in `matching` or `unmatched`; counts match. Print a
one-line summary.
