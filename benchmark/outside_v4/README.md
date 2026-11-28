# Outside benchmark v4 (held-out)

Claims about numerical schemes for conservation laws, copied from published, readable sources, with expected truth
values fixed before any checker was run on them. All of v4 is held-out for the next checker version; there is no dev
half. Sources and the access check are in `SOURCES.md`; the freeze record is `FROZEN.md`; corrections after the freeze
go to `ERRATA.md` (one entry per change: item id, field, value before, value after, reason, date).

## Files

- `items.jsonl`: one claim per line (the main set).
- `known_false.jsonl`: claims that the published literature itself shows to be false, each citing the original and
  the refutation (both read). Never mixed into the main set.
- `skipped.jsonl`: every sentence in a sampled location that was not taken, with the reason (too vague, no listed
  property, description only, over the per-source cap).

## Sampling rule (fixed before collecting; same as v1, v2 and v3)

From each source, every sentence that asserts a property of a named or explicitly defined numerical scheme, taken from
the abstract, the statements of theorems, propositions, lemmas and corollaries, and the conclusions. At most 15 items
per source, in document order (the rest go to `skipped.jsonl` as "over per-source cap"). Lecture notes have no abstract
or conclusions, so only their numbered statements are sampled.

## Fields

- `id`: `<source_id>:<nn>`; `source_id`; `location`: page, section, theorem/equation number (page numbers are the
  printed page numbers of the version read).
- `sentence`: verbatim prose. Mathematics inside the sentence is transcribed into linear form from the version read
  (the PDF text layers split fractions and sub/superscripts over lines); where the text layer was unusable the page
  images of the same PDF were read instead (noted per source in `SOURCES.md`).
- `scheme`: the scheme as the source defines it, with the formulas the claim depends on and where they are printed.
- `hypotheses`: list of `{text, location, standing}`. `location` is null when the hypothesis is assumed but not printed
  where we could find it; `standing` is true for a standing assumption stated once for a section or the paper.
- `quantifier`, `quantifier_kind` (`universal` / `existential` / `none`, for the main parameter), `quantified_over`.
- `expected_alone`: TRUE / FALSE / UNSURE for the sentence read by itself, the default reading a careful reader would
  take. **The 'alone' reading excludes every hypothesis printed elsewhere, including standing ones.** Conditions written
  inside the sentence itself (including references to numbered conditions) count as part of the sentence.
- `expected_with_hypotheses`: the same sentence plus all hypotheses listed in `hypotheses`.
- `justification`: why; cites the source's proof, a later result, or a counterexample. A FALSE from our own reasoning
  always has an explicit counterexample written out. UNSURE means what we read does not settle it.
- `counterexample_degenerate`: true if the counterexample behind a FALSE is a degenerate member of the class (pure
  shift, identity, zero coefficients, or an empty parameter range); false if not; null when neither expected value is
  FALSE.
- `property`: conservation, consistency, order, monotone, tvd, positivity, entropy, convergence, stability,
  shock_speed or other. Maximum-principle and invariant-domain claims are tagged `positivity`.
- `known_false.jsonl` rows have the same fields plus `original` and `refutation`, each
  `{citation, url, location, quote}`.

Some counterexamples were checked by short exact-arithmetic computations (kept outside the repository); each such
justification states the numbers so they can be re-done by hand.
