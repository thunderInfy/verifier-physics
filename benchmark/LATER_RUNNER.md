# The runner of the later readings: inputs, outputs, refusals, commands

`benchmark/run_later.py` scores the two later readings of `benchmark/READING_POLICY_PREREG.md`, section 11: the
re-read of outside set 3 and the first reading of outside set 4. It is one program; everything that belongs to a
set is in that set's pin file. This page is for the people who brief the readers and the spec writer, and for
whoever runs the scorer. Where it and section 11 differ, section 11 wins.

The runner writes no reading and no spec, and it translates nothing. Its inputs are made by other roles:

| role | what it delivers | when |
|---|---|---|
| we | the pin file of the set | before any reader of the set is started |
| reader r1, reader r2 (sealed sessions) | one readings file each (layer A), with its manifest | after the pin |
| spec writer (a sealed session) | one specs bundle for a reader's file, with its manifest | after BOTH readings are committed |
| the runner, `--validate-specs` | the validation file of that bundle | after the bundle, before any verdict file |
| repair session (a sealed session, at most one) | one repair bundle, with its manifest | after the validation file is committed |
| the runner, `--run` | a verdict file per reader that has a bundle, and the results page | last |

## Commands

    uv run python benchmark/run_later.py --set benchmark/later_readings/V4_PIN.md --check
    uv run python benchmark/run_later.py --set benchmark/later_readings/V4_PIN.md --validate-specs [--reader r1]
    uv run python benchmark/run_later.py --set benchmark/later_readings/V4_PIN.md --run
    uv run python benchmark/run_later.py --set benchmark/later_readings/V4_PIN.md --rerun
    uv run python benchmark/run_later.py --set benchmark/later_readings/V4_PIN.md --render

For the re-read of set 3 the pin file is `benchmark/later_readings/REREAD_PIN.md`. `--set` takes the pin file (or
a directory that holds exactly one pin file). `--check` runs every check below that needs no
checker and writes nothing. `--validate-specs` writes the validation file; commit it. `--run` writes the verdict
files and the results page. `--rerun` runs the pin again and compares with the verdict files (the two paths of
the throwaway checkout aside); it writes nothing. `--render` writes the page again from the verdict files. A
refusal prints `REFUSED:` with every reason found and exits with code 2; nothing is run or written.

## The pin file

`benchmark/later_readings/REREAD_PIN.md` and `benchmark/later_readings/V4_PIN.md`. Section 11, point g, puts
them in the sets' directories; they are here because nothing is added to the directory of a set before it is
read (a test tied to the paper lists the files of `benchmark/outside_v4/`; the views moved for the same reason,
see the first follow-up line of section 11). The runner reads the first ` ```json ` block. Paths are relative to
the repository root.

| field | meaning |
|---|---|
| `set` | a label (`v3`, `v4`) |
| `checker_commit` | the pin: a full commit id of the main branch |
| `lean_toolchain`, `mathlib_rev` | as they are at the pin; the run checks them |
| `lean_store`, `lean_store_key` | the measured store, read from the pin's tree, and the 12-digit digest of its key. The run checks that `measure_lean.lean_key(pin)` equals the store's `key` |
| `lean_store_carried` | one sentence saying that the store is a carried store (it records no run of its own). Empty for a store that was measured; the run checks that this agrees with the store |
| `items`, `view`, `known_false` | the items (expected values; read at render time only), the view the readers were given, the known-false items (kept apart: in no view, never scored) |
| `policy`, `reader_files`, `reader_brief` | the policy; the files a reader is given (exactly these); its brief, which is its prompt |
| `frozen_files` | files no reader sees that decide the layer-B entry of a claim |
| `hashes_in` | the file whose block `<!-- later-readings-hashes:begin -->` records the sha256 of every file above |
| `readers` | `r1` and `r2`: the path of each reader's file. `primary` is `r1`. Which file is r1's is fixed here, before either reader exists, and never chosen by the runner |
| `void` | the VOID list (may be absent): one line per voided file, its sha256 first |
| `specs`, `specs_repaired`, `validation`, `verdicts` | per reader: the bundle, the repair bundle, the validation file, the verdict file |
| `results` | the results page |

The pin file may be corrected until the first reader is started. The runner takes the LAST commit that touches it
as "the pin commit" and refuses a readings file that was not committed after it.

## A readings file

A layer-A file as the readers' brief describes it, accepted by `benchmark/reading_schema.py` against the ids of
the view, with the frozen policy's hash. Beside it, in the same commit, the session's manifest
`<file>.clean.json`: `output_sha256` (the file's), `files` (each with `path` `/work/<path in the repository>` and
`sha256`), `prompt_sha256`, `model`, `effort`, `tool_calls`, `tool_calls_naming_outside_paths`.

**The quantifier.** Every claim carries the sentence's quantifier in the four slots `quantifier.scheme`, `.cfl`,
`.params`, `.data` (the frozen schema forces it). A claim without them makes the runner refuse, naming the item.
A missing quantifier is never read as "unknown".

## The specs bundle (what the spec writer delivers)

A sealed session delivers one file, and its manifest records one hash. So the specs of one reader's file are ONE
JSON file, not a directory: the index and the specs together.

```json
{"reader": "r1",
 "readings_sha256": "<sha256 of the readings file the specs were written for>",
 "entries": [
  {"id": "<item id>", "claim": 0, "kind": "tvd_under_cfl", "spec": "minmod-burgers",
   "fields": ["alone", "with_hypotheses"],
   "narrows": true, "narrowing": "one limiter (minmod) for the sentence's free limiter", "narrowed": ["scheme"]},
  {"id": "<item id>", "claim": 1, "kind": "consistent_order_p", "reason": "no-formula-in-item"}],
 "specs": {"minmod-burgers": {"name": "...", "pde": {"flux": "u^2/2"}, "scheme": {"numerical_flux": "..."},
                              "claims": {"tvd_cfl": ["0", "1/2"]}}}}
```

- **Which claims.** `benchmark/reading_layer_b.py` gives each claim of the readings file a candidate claim kind or
  "no kind". Every claim WITH a candidate kind has exactly one entry; a claim without one has none. `id` and
  `claim` (the claim's index in the item, from 0) name the claim; `kind` repeats the candidate kind.
- **A spec or a reason code.** `spec` names a key of `specs`, or `reason` is one of `no-formula-in-item`,
  `parameter-not-given`, `outside-documented-fragment`, `spec-invalid`. Several entries may name one spec.
- **A spec** is what the checker reads. For a kind of the scheme layer it is a scheme spec as in
  `benchmark/outside/specs/` or a class spec as in `benchmark/classes/`; the runner sets `named_claims` to the
  kinds of the entries that name it. For a kind of the reconstruction layer (`reconstruction_order_p`,
  `cell_average_max_principle`, `limiter_accuracy`, `limiter_bounds`, `limiter_keeps_average`,
  `eno_sign_property`) it is a spec as in `benchmark/reconstruction/`, with `claims` holding exactly one claim,
  of that kind; such a spec serves one kind. Spec names match `[a-z0-9][a-z0-9._-]*`.
- **`fields`**: which of the item's two fields the spec states. `alone` if it assumes only what the sentence says,
  `with_hypotheses` if it assumes the item's listed hypotheses, both if they do not change the spec.
- **`narrows`**: false if the spec states the claim as the reader recorded it; true if it fixes something the
  claim leaves open. Then `narrowing` says what in words and `narrowed` lists the quantifier slots it fixed
  (`scheme`, `cfl`, `params`, `data`), or `other:<text>` for something no slot records (one flux, one speed).
  With `narrows` false, `narrowed` is empty. A claim about one scheme cannot be narrowed in `scheme`.
- The polarity of a claim is not the spec writer's business: layer B says whether the claim denies the kind, and
  the runner negates the kind's verdict.

A bundle that breaks one of these rules is refused whole, like a void reading: the runner does not repair it,
and a fresh spec-writer session replaces it. The bundle's manifest is `<bundle>.clean.json` with `output_sha256`.

## Validation and the one repair round

`--validate-specs` checks out the pin, and in the same isolated subprocess as a run it parses every spec of the
first draft without running any check. The pin has no function that reads a spec and its expressions and stops,
so the runner does the closest thing with the pin's own readers: the kinds must exist at the pin; in a scheme
spec `pde.flux`, `scheme.numerical_flux` and `scheme.update` are parsed by the pin's `expr.parse` and every
value of `params` is read as a fraction; a reconstruction spec has its one claim of the entry's kind, and an
order claim is read by the pin's `reconstruction.parse_reconstruction` and `parse_claim`. It does not check the
names of variables or the keys a check needs: a spec that parses can still fail when it is run, and is then
scored SPEC_ERROR.

The validation file lists, per spec, `ok` or `error: ...`. It is committed, and it is what a repair session is
given, with the bundle. The repair session delivers one repair bundle:

```json
{"reader": "r1", "repairs_sha256": "<sha256 of the first bundle>",
 "validation_sha256": "<sha256 of the validation file>", "specs": {"<name>": {...}}}
```

It may hold only specs whose first draft has an error in the validation file. The entries are not repaired.
Both bundles stay in the tree. At a run, a spec whose first draft parsed runs as first drafted; one that did not
runs as repaired if the repaired spec parses; otherwise it is never run, and its claims are not stated, with the
reason `spec-invalid`. The number of repaired specs is in the verdict file and on the page.

## Refusals

Order (from the git history of the files; "after" means a descendant commit, not the same commit):

1. the pin file is not committed, or differs on disk;
2. a readings file is not committed after the pin commit;
3. a readings file, a bundle, a validation file or a repair bundle differs on disk from the committed file, or was
   touched after the commit that added it (nobody edits a delivered file);
4. a bundle is not committed after the readings files of BOTH readers;
5. a bundle, a validation file or a repair bundle is not committed before every committed verdict file of the set;
6. a repair bundle exists without a committed validation file, is not committed after it, or has more than one
   commit (one repair round);
7. `--validate-specs` when the validation file is already committed, or when a verdict file of the set exists;
8. `--run` without a committed validation file, or when a verdict file exists (`--rerun` compares instead).

Manifests and hashes:

9. a readings file, a bundle or a repair bundle has no committed manifest, or its sha256 is not `output_sha256`;
10. the files a reader's manifest lists are not exactly `reader_files`, or one has another sha256 than the
    recorded one, or `prompt_sha256` is not the recorded sha256 of the brief (or the pin's `prompt_sha256`, if the
    pin gives one);
11. a file of `reader_files`, the brief, a file of `frozen_files` or the items file does not have its recorded
    sha256, or `hashes_in` has no block or no line for it;
12. a readings file's sha256 is in the VOID list, or the file lies in a `void` directory: it is never scored. The
    same for a bundle. A replacement reader delivers to the same path (section 11, point f): move the void file
    (and its manifest) to `benchmark/later_readings/void/` in one commit and add the replacement in a LATER
    commit. In a single commit git records an edit of the path, and refusal 3 applies.

Content:

13. a claim without the four quantifier slots (the item id is named);
14. a readings file the frozen validator rejects, or with another policy hash;
15. the items file and the view do not list the same ids in the same order; a known-false id is in the view;
16. a bundle that does not cover the claims with a candidate kind, or breaks a rule of the section above;
17. a repaired spec whose first draft parsed, or that is no spec of the first draft; a repair or a validation
    file written for another bundle;
18. a verdict file that was not written from the pin file and the inputs now in the tree (at `--render`).

Inside the subprocess a run stops, and writes nothing, when `physverify` or the narrowing module was not imported
from the pin's checkout, the checkout is not at the pin or is not clean, the store's key is not
`lean_key(pin)`, `physverify/claimkinds.py` at the pin is not the file layer B was checked against, the
validation file is not what the pin gives for the first draft, or an answer from the Lean store changed the
status of a check or a verdict.

## What a run does

1. The pin is checked out with `git worktree add --detach` in a temporary directory outside the repository, and
   removed afterwards. The subprocess is `python -S` with PYTHONPATH = <pin root>:<site-packages> and
   PYTHONHASHSEED=0. The parent never imports `physverify`. This is `run_v3.py`'s mechanism.
2. Each spec is run once with the kinds its entries name: `schemes.check`, or `reconstruction.check` for a
   reconstruction spec. No timeout is set (as for set 3; the mechanism is kept).
3. No Lean runs. The pin's `measure_lean.Replay` answers the checker's Lean calls from the store. A theorem that
   no store holds is answered "not measured", which the checker treats as a failed call: no label is upgraded on
   it. The verdict file counts, per spec and in total, the theorems answered from the store and those not
   measured. A verdict's status is taken from the checker's report before any Lean answer, and the run asserts
   that the answers changed no status.
4. A claim's verdict is the kind's verdict, negated if the claim denies the kind.
5. The narrowing rule, by the pin's own `physverify/schemes/narrowing.py`: a spec with `narrows` false passes its
   verdict to the claim as printed. With `narrows` true the quantifier of each slot in `narrowed` is the
   reader's: `scheme` universal or existential; `cfl` `universal_range` and `unconditional` universal,
   `existential_bound` and `some_value` existential; `params` `universal` and `listed` universal, `existential`
   existential; `data` `universal` and `restricted` universal. Every other value, and every `other:<text>`, is no
   quantifier on record. All universal: a REFUTED passes, a VERIFIED becomes NOT_REFUTED. All existential: a
   VERIFIED passes, a REFUTED becomes UNKNOWN. Mixed, or one without a quantifier: UNKNOWN. The collector's
   `quantifier_kind` is used nowhere, and neither is the claim-kind registry's own CFL quantifier.
6. Fields. For each item and each of its two fields with at least one spec run: *on a special case* is the
   conjunction of the verdicts of the claims run for that field; *as printed* is the conjunction, over ALL claims
   of the item, of the verdicts after the narrowing rule, a claim that was not run for that field counting as
   UNKNOWN. So one refuted claim refutes the sentence, and the sentence is verified only when every claim is.
7. Scores are computed at render time from the verdict files by `run_v3.py`'s `evaluate` and `tally`, against
   `expected_alone` and `expected_with_hypotheses`: MATCH, WRONG, GAP, UNSCORED, SPEC_ERROR as for set 3. The
   primary endpoint is reader r1's: the fields decided as printed, split into match and wrong, out of the fields
   whose expected value is TRUE or FALSE. Reader r2 is never mixed into it.
8. Agreement of the two readers, over all items and with no bar: `compare` of `benchmark/policy_dev/compare.py`
   with no item excluded (full form, closed part, per field, the two kappas) and the secondary endpoint of
   `score_round2.py` (the same layer-B entry). It is computed from the two readings files only.

## Outputs

- the validation file: `{"set", "reader", "checker_commit", "specs_sha256", "specs": {name: "ok" | "error: ..."}}`;
- a verdict file per reader with a bundle. `groups`: per spec, per kind, the verdict, its guarantee and Lean
  status (as `outside_v3/verdicts_new.json`), and `_theorems` with the two counts. `claims`: one row per claim of
  the readings file (kind or miss, spec or reason code, the three verdicts, the quantifiers used). `readings`:
  one row per item and field with a spec run (`verdict` on the special case, `sentence_verdict` as printed), the
  shape `run_v3.evaluate` reads. Also the pin, the two import paths, the sha256 of the pin file and of every
  input, `theorems` (the totals) and `specs` (first drafts, parse errors, repaired, invalid). No commit id of the
  set's own history is written: a rebase would change it.
- the results page, rendered from the verdict files, the items file, the two readings files and their manifests.

## What the runner leaves to people

- The audit of a session's log (section 11, point e) and `benchmark/later_readings/accept.py` (point f) are run
  by us. A void file goes on the VOID list; the runner then refuses it.
- Whether a spec with `narrows` false really states the claim, and whether a spec says what the entry claims, is
  not checked by the runner.
- A WRONG is not classed (checker or reading) by the runner.
