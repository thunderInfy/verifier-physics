# Development rerun of sets 3 and 4: a DEVELOPMENT pin

A DEVELOPMENT pin for the rerun of sets 3 and 4; set 5 is pinned again, separately; nothing scored under it is a
result. Every number of the rerun is "development, not a result" (`benchmark/READING_POLICY_PREREG.md`, section 11,
the line of 2026-12-02 on this rerun).

It is read by `benchmark/run_later.py --set benchmark/later_readings/DEV_PIN.md --part v3` (or `--part v4`);
`benchmark/LATER_RUNNER.md` (The development pin) says how it differs from the pins of the readings. It is committed
before any spec writer of the rerun is started; the runner refuses a specs bundle that was not committed after it.

- The checker: commit `2649aa8c0077e721274cbd07eb64d68a19335147` of the main branch, the head of main when this pin
  was written (the commit the pin's branch started from). It has the kinds `tvd_incremental_form` and
  `max_principle_incremental_form`, rows B35 and B36 of layer B (with the rule of B36 for `global` bounds) and the
  layer for every n. The runner checks it out in a throwaway worktree and runs it in an isolated subprocess.
- Lean is not run. The checker's Lean calls are answered from the store in force at that commit, the one
  `MAIN_STORE` of `papers/scheme-claims/paper_numbers.py` names there:
  `papers/scheme-claims/lean_measured_key_ef0b8276dd4a.json`, key digest `ef0b8276dd4a`. We checked that
  `measure_lean.lean_key` at the checker commit equals the store's `key`; the runner checks it again at every run.
  The store is a carried store: it records no Lean run of its own; it is the copy, carried at the same Lean key with
  no theorem re-run, of the run measured on lean-build (`lean_measured_d8689dd.json`, all 686 theorems run and
  accepted).
- Layer A is the frozen readings of each set, as they are (`readers` below: the same files as in
  `REREAD_PIN.md` and `V4_PIN.md`). Layer B is recomputed from them with the table at this pin: each
  `layer_b_dev_<set>_<r>.json` is a copy of the readings file, then `benchmark/reading_layer_b.py <copy> --write`.
  The old layer-B files (`layer_b_v3_r1.json`, ...) are not touched and are not read by this pin.
- The spec writers (fresh, clean room, one per reader per set) get the writer brief, `view_<set>.jsonl`,
  `readings_<set>_<r>.json`, `layer_b_dev_<set>_<r>.json`, `docs/spec-format.md`,
  `docs/reconstruction-spec-format.md`, `docs/claim-kinds.md`, `docs/systems.md` and `schemes/`; not the earlier
  specs of either set. Each bundle gets `tools/spec_answer.py` twice before scoring.
- Every file the rerun writes is named with `_dev_`, so nothing of the records of sets 3 and 4 is overwritten or
  re-used: specs `specs_dev_<set>_<r>.json`, validation, repair, verdict files likewise, results `RESULTS_dev_<set>.md`.
- `sha256` below: the files the writers and the scorer are held to. All but the scorer are the files at the checker
  commit. The scorer, `benchmark/run_later.py`, is the one that supports this pin (`--part`, the `_dev_` names, the
  checks of the layer-B files), committed after the checker commit; section 11 records the same hash.

## Claims given a kind, old -> dev layer B

Counts only. "old": the stored entries of `layer_b_<set>_<r>.json` (set 3: the rows at its record; set 4: the rows
for v4). "dev": `layer_b_dev_<set>_<r>.json`. B35 and B36 route nothing in the old files. Every reader's dev layer B
gives some claim a kind, so every reader gets a writer.

| set | reader | claims | with a kind, old | with a kind, dev | of which B35 | of which B36 |
|---|---|---|---|---|---|---|
| set 3 | r1 | 78 | 0 | 3 | 1 | 1 |
| set 3 | r2 | 73 | 0 | 3 | 1 | 1 |
| set 4 | r1 | 132 | 7 | 10 | 2 | 1 |
| set 4 | r2 | 133 | 3 | 6 | 2 | 1 |

Set 3's third kind per reader comes from row B33, one of the rows for v4, which the record of set 3 predates
(`LAYER_B_V3_TODAY.md` counts the same 3 per reader), not from B35 or B36. Set 4's other kinds are those of the old
layer B, unchanged.

```json
{
 "dev": true,
 "label": "DEVELOPMENT, NOT A RESULT: the development rerun of sets 3 and 4 (DEV_PIN.md); set 5 is pinned again, separately",
 "checker_commit": "2649aa8c0077e721274cbd07eb64d68a19335147",
 "lean_toolchain": "leanprover/lean4:v4.30.0-rc1",
 "mathlib_rev": "f369f66ea08e49c46a2fffaceb6699e6bef11555",
 "lean_store": "papers/scheme-claims/lean_measured_key_ef0b8276dd4a.json",
 "lean_store_key": "ef0b8276dd4a",
 "lean_store_carried": "it records no Lean run of its own: it is the copy, carried at the same Lean key with no theorem re-run, of the run measured on lean-build (lean_measured_d8689dd.json), in which all 686 theorems were run and accepted (the store's `carried` field)",
 "policy": "benchmark/READING_POLICY.md",
 "primary": "r1",
 "frozen_files": [
  "benchmark/reading_layer_b.py",
  "physverify/claimkinds.py"
 ],
 "accept": "benchmark/later_readings/accept.py",
 "carry_rule": "benchmark/later_readings/carry_rule.json",
 "spec_keys": "benchmark/later_readings/spec_keys.json",
 "hashes_in": "benchmark/READING_POLICY_PREREG.md",
 "void": "benchmark/later_readings/void",
 "sha256": {
  "physverify/claimkinds.py": "72b9f2f56425078f36fb4e91e3f349dc70bb8903dd3a23d56f2c7664a23ae21a",
  "docs/claim-kinds.md": "fdef6b43d00a7236a79ca25cd9852fb5f9998138e5f5990c204432d71d0b4afe",
  "docs/spec-format.md": "522f63873b29b9c9613a5ef66497ca3454e926e8d3ae613f8501ae10313d673a",
  "benchmark/reading_layer_b.py": "3ea8eed8e1c0e0dc6999b8252884accddb2a0bd4d0c7be35916ab8464fa999b8",
  "benchmark/later_readings/spec_writer_brief.md": "f6baf9e1dda334179fbeaacee1566f6044c08481171ed7a42fb736d6ae5faa5a",
  "benchmark/later_readings/spec_keys.json": "58bce1e0c2b4969ff05ca3c02d35a464d21d95b0fb92923c19745c2cc103b17a",
  "benchmark/run_later.py": "5605fd99819d6380a49cab2994c791213e91311a95ffcefdfd915d931af37b69"
 },
 "sets": {
  "v3": {
   "set": "dev_v3",
   "items": "benchmark/outside_v3/items.jsonl",
   "view": "benchmark/later_readings/view_v3.jsonl",
   "known_false": "benchmark/outside_v3/known_false.jsonl",
   "readers": {
    "r1": "benchmark/later_readings/readings_v3_r1.json",
    "r2": "benchmark/later_readings/readings_v3_r2.json"
   },
   "reader_files": [
    "benchmark/READING_POLICY.md",
    "benchmark/reading_schema.py",
    "benchmark/later_readings/view_v3.jsonl"
   ],
   "reader_brief": "benchmark/later_readings/reader_brief_v3.md",
   "after_record": null,
   "layer_b": {
    "r1": "benchmark/later_readings/layer_b_dev_v3_r1.json",
    "r2": "benchmark/later_readings/layer_b_dev_v3_r2.json"
   },
   "specs": {
    "r1": "benchmark/later_readings/specs_dev_v3_r1.json",
    "r2": "benchmark/later_readings/specs_dev_v3_r2.json"
   },
   "specs_repaired": {
    "r1": "benchmark/later_readings/specs_dev_v3_r1_repaired.json",
    "r2": "benchmark/later_readings/specs_dev_v3_r2_repaired.json"
   },
   "validation": {
    "r1": "benchmark/later_readings/specs_dev_v3_r1_validation.json",
    "r2": "benchmark/later_readings/specs_dev_v3_r2_validation.json"
   },
   "verdicts": {
    "r1": "benchmark/later_readings/verdicts_dev_v3_r1.json",
    "r2": "benchmark/later_readings/verdicts_dev_v3_r2.json"
   },
   "results": "benchmark/later_readings/RESULTS_dev_v3.md"
  },
  "v4": {
   "set": "dev_v4",
   "items": "benchmark/outside_v4/items.jsonl",
   "view": "benchmark/later_readings/view_v4.jsonl",
   "known_false": "benchmark/outside_v4/known_false.jsonl",
   "readers": {
    "r1": "benchmark/later_readings/readings_v4_r1.json",
    "r2": "benchmark/later_readings/readings_v4_r2.json"
   },
   "reader_files": [
    "benchmark/READING_POLICY.md",
    "benchmark/reading_schema.py",
    "benchmark/later_readings/view_v4.jsonl"
   ],
   "reader_brief": "benchmark/later_readings/reader_brief_v4.md",
   "after_record": null,
   "layer_b": {
    "r1": "benchmark/later_readings/layer_b_dev_v4_r1.json",
    "r2": "benchmark/later_readings/layer_b_dev_v4_r2.json"
   },
   "specs": {
    "r1": "benchmark/later_readings/specs_dev_v4_r1.json",
    "r2": "benchmark/later_readings/specs_dev_v4_r2.json"
   },
   "specs_repaired": {
    "r1": "benchmark/later_readings/specs_dev_v4_r1_repaired.json",
    "r2": "benchmark/later_readings/specs_dev_v4_r2_repaired.json"
   },
   "validation": {
    "r1": "benchmark/later_readings/specs_dev_v4_r1_validation.json",
    "r2": "benchmark/later_readings/specs_dev_v4_r2_validation.json"
   },
   "verdicts": {
    "r1": "benchmark/later_readings/verdicts_dev_v4_r1.json",
    "r2": "benchmark/later_readings/verdicts_dev_v4_r2.json"
   },
   "results": "benchmark/later_readings/RESULTS_dev_v4.md"
  }
 }
}
```
