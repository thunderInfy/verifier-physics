# controls-v4: expected labels (written before any v4 control run)

2026-12-15. v4 changes one labelling rule (`../CHANGES.md` section 5.1, OPEN 36): MISMATCH direction `polarity`
needs aligned bodies and a Lean-proved certificate (`pol_dom`, `pol_eq`). Without alignment the unit is
STRUCTURE_DIFFERS, and with no certificate it is UNDECIDED. Every other rule is arm S's frozen revision-9 harness.

## Inputs

All 19 input files are byte-identical to `fresh-writer/harness/controls-v3c/` (checked with `cmp`, file by file):

- Copied from v3c, the way v3c copied v3b's: `population_map.json`, `c3_expected.json` and `c4_paraphrases.json`.
  `c3.py` and `c4.py` in this tree also regenerate those last two byte for byte (`fa63a326...`, `921baf2f...`).
- Generated in this tree, by `controls.py expect` (`c1_expected.json`) and `controls.py build` (`c1/c2/c3/c4/c5/d1`
  `_statements.json` and `_ids.json`, `c2/c5/d1_expected_labels.json`). No `c1u` is built: 0 folded copies have a
  distinct writer input.
- `population_map.json`. `controls.py map` run in this tree writes a file (sha256 `a7d9b6ca...`) that differs from
  v3c's (`c40cd830...`) in one line only, its `population_sha256` header: `01a02ce3...` is today's
  `fresh-writer/population.txt`, and `1083f63b...` is that file at 9886cb03. Commit 9f4918d2 then added the cluster
  column, which `controls.population()` does not read. v3b's map was made before that column existed, and v3c copied
  it. All 108 unit entries are byte-identical. The committed file is v3c's bytes. With them, `expect` reproduces v3c's
  `c1_expected.json` byte for byte, because it copies the header.

## Expected

Heartbeats: N = 4000000 (`leanrun.HEARTBEATS`) and 2N = 8000000, as in v3c.

- In v3c only C3's N1 (polarity flipped, conservation) and N3 (leading ¬ dropped, refutation) carry MISMATCH
  `polarity`, at N and at 2N. The same holds for the revision-9 signing run. v3c's rule fired whenever the leading-`¬`
  flags differed, before any alignment, so those two are the only units where v4's rule can apply. Both have aligned
  bodies, and `c3-polarity-check/` proved their certificates at N and 2N. **Expected: both stay MISMATCH polarity,
  with `pol_dom` and `pol_eq` proved.** No unit should newly become MATCH, and no other unit should move because of
  v4.
- Against v3c, one change is expected, at N and at 2N: C3 L1 LAM-CONVENTION -> LC-PROVED. This is revision 9's LC
  split, which the frozen harness this tree copies already has and which v3c predates. Against
  `fresh-writer/signing-rev9/controls/` (the revision-9 harness on the same inputs), 0 changes are expected.
- Counts per control are expected to equal signing-rev9's. C3 gets 4 more obligations (`pol_dom`, `pol_eq` for N1
  and N3: 364 instead of 360), and no other control gets any new obligation.
- 0 HARNESS_ERROR. perm_σ proved on all 63 planned σ (C1 15, C2 15, C3 17, D1 16) at N and at 2N.
- Expected labels (v3c's files): C1 108, C2 108, C3 34, C4 7, C5 4, D1 123, all met. C3 L1's expected
  LAM-CONVENTION is met by LC-PROVED, as the revision-9 signing run reads it. `controls.py compare` counts that row as
  a disagreement because it compares label strings, and README.md will say so.
