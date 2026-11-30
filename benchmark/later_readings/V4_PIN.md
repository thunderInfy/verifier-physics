# Outside set 4: pin

The pin of this set for the later readings (`benchmark/READING_POLICY_PREREG.md`, section 11, point g), read by
`benchmark/run_later.py --set benchmark/later_readings/V4_PIN.md`. It is committed before any reader of the set is started: the runner
refuses a readings file whose commit does not come after the last commit of this file. Everything the runner
needs to know about the set is in the block below; `benchmark/LATER_RUNNER.md` explains each field.

No checker has been run on anything derived from this set (`FROZEN.md`).

This file is in `benchmark/later_readings/`, not in the set's directory `benchmark/outside_v4/`: nothing is added to the
directory of a set before it is read (the follow-up line of section 11 on the views says why).

- The checker: commit `dbcf669` of the main branch. The runner checks it out in a throwaway worktree and runs
  it in an isolated subprocess.
- Lean is not run. The checker's Lean calls are answered from the store named below, read from the pin's tree.
  Before this file was written we checked that `measure_lean.lean_key` at the pin equals the store's `key`
  (digest `b89134dffe34`); the runner checks it again at every run, and `tests/test_run_later.py` checks it too.
- The store is a carried store. It records no Lean run of its own: its 686 theorem files are text-identical to
  those of the measured run it was carried from. A theorem that a new spec states and no store holds is answered
  "not measured"; no verdict is upgraded on it, and the count is written into the results.
- How a verdict passes to a claim as printed is in `benchmark/later_readings/carry_rule.json` and nowhere
  else. Its sha256 is the one a follow-up line of section 11 records for it; without the file, or with
  another hash, the runner checks the order and validates specs but scores nothing.
- Which keys a spec may carry for a claim kind is in `benchmark/later_readings/spec_keys.json`, generated
  from the two documents of the spec formats. Its sha256 is the one a follow-up line of section 11 records
  for it; without the file, or with another hash, the runner validates no spec and runs nothing.
- A voided reading is kept in `benchmark/later_readings/void/` with its manifest; the runner refuses a
  readings file with the bytes of a file there.
- No reader of this set is started before the record of the re-read of set 3 is committed (section 11,
  point a): the runner refuses a readings file that was not committed after `after_record`.
- Reader r1 is the primary reader: the reader whose session was started first (section 11, point b). Which file
  is r1's is fixed here, by its path, before either reader exists.

```json
{
 "set": "v4",
 "label": "outside set 4: reader r1 gives the primary endpoint (section 11, point g)",
 "checker_commit": "dbcf669ff824acfeb90a216455cb9177e3748dd7",
 "lean_toolchain": "leanprover/lean4:v4.30.0-rc1",
 "mathlib_rev": "f369f66ea08e49c46a2fffaceb6699e6bef11555",
 "lean_store": "papers/scheme-claims/lean_measured_key_b89134dffe34.json",
 "lean_store_key": "b89134dffe34",
 "lean_store_carried": "it records no Lean run of its own; its 686 theorem files are text-identical to those of the measured run it was carried from (the store's `carried` field)",
 "items": "benchmark/outside_v4/items.jsonl",
 "view": "benchmark/later_readings/view_v4.jsonl",
 "known_false": "benchmark/outside_v4/known_false.jsonl",
 "policy": "benchmark/READING_POLICY.md",
 "readers": {
  "r1": "benchmark/later_readings/readings_v4_r1.json",
  "r2": "benchmark/later_readings/readings_v4_r2.json"
 },
 "primary": "r1",
 "reader_files": [
  "benchmark/READING_POLICY.md",
  "benchmark/reading_schema.py",
  "benchmark/later_readings/view_v4.jsonl"
 ],
 "reader_brief": "benchmark/later_readings/reader_brief_v4.md",
 "frozen_files": [
  "benchmark/reading_layer_b.py",
  "physverify/claimkinds.py"
 ],
 "accept": "benchmark/later_readings/accept.py",
 "carry_rule": "benchmark/later_readings/carry_rule.json",
 "spec_keys": "benchmark/later_readings/spec_keys.json",
 "hashes_in": "benchmark/READING_POLICY_PREREG.md",
 "after_record": "benchmark/later_readings/RESULTS_v3.md",
 "void": "benchmark/later_readings/void",
 "specs": {
  "r1": "benchmark/later_readings/specs_v4_r1.json",
  "r2": "benchmark/later_readings/specs_v4_r2.json"
 },
 "specs_repaired": {
  "r1": "benchmark/later_readings/specs_v4_r1_repaired.json",
  "r2": "benchmark/later_readings/specs_v4_r2_repaired.json"
 },
 "validation": {
  "r1": "benchmark/later_readings/specs_v4_r1_validation.json",
  "r2": "benchmark/later_readings/specs_v4_r2_validation.json"
 },
 "verdicts": {
  "r1": "benchmark/later_readings/verdicts_v4_r1.json",
  "r2": "benchmark/later_readings/verdicts_v4_r2.json"
 },
 "results": "benchmark/later_readings/RESULTS_v4.md"
}
```
