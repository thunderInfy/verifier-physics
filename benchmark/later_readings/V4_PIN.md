# Outside set 4: pin

The pin of this set for the later readings (`benchmark/READING_POLICY_PREREG.md`, section 11, point g), read by
`benchmark/run_later.py --set benchmark/later_readings/V4_PIN.md`. It is committed before any reader of the set is started: the runner
refuses a readings file whose commit does not come after the last commit of this file. Everything the runner
needs to know about the set is in the block below; `benchmark/LATER_RUNNER.md` explains each field.

No checker has been run on anything derived from this set (`FROZEN.md`).

This file is in `benchmark/later_readings/`, not in the set's directory `benchmark/outside_v4/`: nothing is added to the
directory of a set before it is read (the follow-up line of section 11 on the views says why).

- The checker: commit `49ecde2` of the main branch (since the pin amendment of 2026-12-01, dated lines below;
  before it, `dbcf669`, which has none of the seven class kinds). The runner checks it out in a throwaway
  worktree and runs it in an isolated subprocess.
- Lean is not run. The checker's Lean calls are answered from the store named below, read from the pin's tree.
  Before the amendment was written we checked that `measure_lean.lean_key` at the pin equals the store's `key`
  (digest `0770f12f172c`); the runner checks it again at every run, and `tests/test_run_later.py` checks it too.
- The store is a carried store. It records no Lean run of its own: it is the copy, carried at the same Lean key,
  of the store measured at `41167ab` on lean-build (`lean_measured_41167ab.json`, where all 686 theorems were
  run), and its 686 theorem files are text-identical to those of that run. A theorem that a new spec states and
  no store holds is answered "not measured"; no verdict is upgraded on it, and the count is written into the
  results.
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
 "checker_commit": "49ecde2ca192d7496d1b46e32b5c3015eda6ca0b",
 "lean_toolchain": "leanprover/lean4:v4.30.0-rc1",
 "mathlib_rev": "f369f66ea08e49c46a2fffaceb6699e6bef11555",
 "lean_store": "papers/scheme-claims/lean_measured_key_0770f12f172c.json",
 "lean_store_key": "0770f12f172c",
 "lean_store_carried": "it records no Lean run of its own: it is the copy, carried at the same code and Lean key, of the run measured at 41167ab on lean-build (lean_measured_41167ab.json), in which all 686 theorems were run; its 686 theorem files are text-identical to those of that run (the store's `carried` field)",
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

## Dated lines

- 2026-12-01, rows for v4, frozen before any reader of this set is started (section 11, the line of the same date
  on the rows for v4). The files a reader's layer B and a spec writer of this set are held to:
  `benchmark/reading_layer_b.py` (sha256 `52ebb6cfff259f2d20139ff9bea90b59c428263413bd6f09a6864f9f2a53cdcf`),
  `physverify/claimkinds.py` (sha256 `1fa4b8ce89d5923326f7d277f426f80cde979fa4140917ce647e3bb68bcc1c9e`),
  `docs/claim-kinds.md` (sha256 `b42247d4f65d9f77f1d38b23bff2807e3f513a0d4ddbabfb2a801347bd89f006`) and
  `docs/spec-format.md` (sha256 `d9251abd34ff2114b749c96f3e2fa6a92c887bc526ff12d345c5eb831d179430`).
  v4 readers do not start until the real Lean run of ClassKinds.lean and Harten.lean passes; if it forces a change
  to any pinned file, a dated pin amendment is written before any v4 reader starts.
  The block above still names the checker dbcf669 and its store. That checker has none of the seven class kinds, so
  before any reader starts a dated pin amendment moves `checker_commit` and `lean_store` to the commit of that Lean
  run and its store, drops the marks "added after dbcf669" from `docs/spec-format.md`, and generates
  `spec_keys.json` again (with the list types of the new list keys in the generator's table); each file it changes
  gets a new sha256 in section 11. Known gap: no kind decides von Neumann stability of a class of linear schemes
  (`von_neumann_linear_class` is not provided); a class `stability` claim gets no kind. Gaps of the rows (a tag the
  kind needs that the closed vocabularies do not have): conservation_class has no row: the closed vocabularies have
  no tag for periodic data (`boundary_condition` does not say which boundary).
  Until that Lean run lands, the three Lean-store tests (`test_the_store_on_main_is_carried_to_the_code_at_hand`,
  `test_lean_measurement_is_current_and_complete`, `test_lean_measurement_covers_every_meaning_theorem_of_the_registry`)
  are strict xfails on main.
- 2026-12-01, the real Lean run. Store `papers/scheme-claims/lean_measured_41167ab.json` (key digest
  `0770f12f172c`), collected and measured at commit `41167ab4b6ac618089fb71981b1c7163c79ff32f` of main (the class
  kinds and the minmod change that lets expression walks share subtrees are both in it), on lean-build (GCP
  e2-standard-8, 8 CPUs, 32 GB; Lean 4.30.0-rc1, Mathlib `f369f66ea08e49c46a2fffaceb6699e6bef11555`). `lake build`
  of PhysVerify, `ClassKinds.lean` and `Harten.lean` included, succeeded. 131 specs, 686 theorems: 686 accepted, 0
  rejected, 0 error, 0 timeout (no retry was needed). Registry: 19 meaning theorems, 19 accepted on `propext`,
  `Classical.choice` and `Quot.sound` only, among them `conservation_class`, `godunov_order_barrier` and
  `local_max_principle_monotone_class`. Its copy carried at the same code, `lean_measured_key_0770f12f172c.json`,
  has 0 verdict changes, and against the store on main before it no verdict and no label of any of the 131 specs
  differs. The clause "v4 readers do not start until the real Lean run of ClassKinds.lean and Harten.lean
  passes" is MET; the run forces no change to any pinned file. The pin amendment of the dated line above is not
  part of this line and is still owed before any v4 reader starts. It cannot name `41167ab` as `checker_commit`:
  the runner reads `lean_store` from the checker's own tree (`run_later.at_pin`), and that tree does not have the
  store. So the amendment is written after this store is on main and names a commit of main that has the store
  and the key `0770f12f172c`.
- 2026-12-01, the pin amendment (done), before any reader or spec writer of this set is started. In the block
  above: `checker_commit` `dbcf669ff824acfeb90a216455cb9177e3748dd7` -> `49ecde2ca192d7496d1b46e32b5c3015eda6ca0b`
  (main with the store of the real Lean run, the dated line above), `lean_store`
  `papers/scheme-claims/lean_measured_key_b89134dffe34.json` ->
  `papers/scheme-claims/lean_measured_key_0770f12f172c.json`, `lean_store_key` `b89134dffe34` -> `0770f12f172c`,
  and `lean_store_carried` says what this store is. `measure_lean.lean_key(49ecde2)` equals the store's `key`
  (digest `0770f12f172c`), and the registry at `49ecde2` is the one layer B records (`CLAIMKINDS_SHA256`,
  `1fa4b8ce...`). The marks "added after dbcf669" are dropped from `docs/spec-format.md` and `spec_keys.json` is
  generated again with the seven class kinds (the list types of their six list keys in the generator's table);
  section 11 records the new sha256 of each changed file (the line of 2026-12-01 on the pin amendment of v4). The
  record of the re-read of set 3 that `after_record` names, `RESULTS_v3.md`, is committed before this line. The
  pin is now complete for readers: nothing the dated lines above require before a reader is started is still
  owed. The rows of layer B for this set are those of the line on the rows for v4 and stay frozen.
