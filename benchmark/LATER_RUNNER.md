# The runner of the later readings: inputs, outputs, refusals, commands

`benchmark/run_later.py` scores the two later readings of `benchmark/READING_POLICY_PREREG.md`, section 11: the
re-read of outside set 3 and the first reading of outside set 4. It is one program; everything that belongs to a
set is in that set's pin file. This page is for the people who brief the readers and the spec writer, and for
whoever runs the scorer. Where it and section 11 differ, section 11 wins. It names no item, no source and no
spec file of any outside set, and a test keeps it so.

The runner writes no reading and no spec, and it translates nothing. It also holds **no rule** for passing a
checker verdict on to a printed claim: that rule is a data file, `benchmark/later_readings/carry_rule.json`, and
the runner only looks rows up in it. Its inputs are made by other roles:

| role | what it delivers | when |
|---|---|---|
| we | the pin file of the set; the rule file, with its sha256 in a follow-up line of section 11 | before any reader of the set is started |
| reader r1, reader r2 (sealed sessions) | one readings file each (layer A), with its manifest | after the pin |
| spec writer (a sealed session) | one specs bundle per reader's file, with its manifest | after BOTH readings are committed |
| the runner, `--validate-specs` | the validation file of a bundle | after the bundle, before any verdict file |
| repair session (a sealed session, at most one per bundle) | one repair bundle, with its manifest | after the validation file is committed |
| the runner, `--run` | a verdict file per reader, and the results page | last |

## Commands

    uv run python benchmark/run_later.py --set benchmark/later_readings/V4_PIN.md --check
    uv run python benchmark/run_later.py --set benchmark/later_readings/V4_PIN.md --validate-specs [--reader r1]
    uv run python benchmark/run_later.py --set benchmark/later_readings/V4_PIN.md --run
    uv run python benchmark/run_later.py --set benchmark/later_readings/V4_PIN.md --rerun
    uv run python benchmark/run_later.py --set benchmark/later_readings/V4_PIN.md --render

For the re-read of set 3 the pin file is `benchmark/later_readings/REREAD_PIN.md`. `--set` takes the pin file (or
a directory that holds exactly one pin file). `--check` runs every check below that needs no checker and writes
nothing; when the rule file is not usable it says `NOT SCORABLE YET` with the reason and still passes.
`--validate-specs` writes the validation file; commit it. `--run` writes the verdict files and the results page.
`--rerun` runs the pin again and compares with the verdict files (the path of the throwaway checkout aside); it
writes nothing. `--render` writes the page again from the verdict files. A refusal prints `REFUSED:` with every
reason found and exits with code 2; nothing is run or written.

## The pin file

`benchmark/later_readings/REREAD_PIN.md` and `benchmark/later_readings/V4_PIN.md`. Section 11, point g, puts
them in the sets' directories; they are here because nothing is added to the directory of a set before it is
read (a test tied to the paper lists the files of the directory of set 4; the views moved for the same reason,
see the first follow-up line of section 11). The runner reads the first ` ```json ` block. Paths are relative to
the repository root.

| field | meaning |
|---|---|
| `set`, `label` | a tag (`v3`, `v4`) and the line printed at the top of the results page (for set 3: not out-of-sample) |
| `checker_commit` | the pin: a full commit id of the main branch |
| `lean_toolchain`, `mathlib_rev` | as they are at the pin; the run checks them |
| `lean_store`, `lean_store_key` | the measured store, read from the pin's tree, and the 12-digit digest of its key. The run checks that `measure_lean.lean_key(pin)` equals the store's `key` |
| `lean_store_carried` | one sentence saying that the store is a carried store (it records no run of its own). Empty for a store that was measured; the run checks that this agrees with the store |
| `items`, `view`, `known_false` | the items (expected values; read at render time only), the view the readers were given, the known-false items (kept apart: in no view, never scored) |
| `policy`, `reader_files`, `reader_brief` | the policy; the files a reader is given (exactly these); its brief |
| `frozen_files`, `accept` | files no reader sees that decide the layer-B entry of a claim; the acceptance script |
| `carry_rule` | the rule file (below) |
| `hashes_in` | the protocol file. Its block `<!-- later-readings-hashes:begin -->` records the sha256 of every file above; the sha256 of the rule file is read from a follow-up line of the form `` `path` (sha256 `...`) `` inside `<!-- later-readings-followup:begin -->` (a later line for the same path wins) |
| `readers` | `r1` and `r2`: the path of each reader's file. `primary` is `r1`. Which file is r1's is fixed here, before either reader exists, and never chosen by the runner |
| `void` | the directory of the voided files |
| `after_record` | optional: a file that must be committed before either readings file of this set. Set 4 names the results page of the re-read of set 3 (section 11, point a) |
| `specs`, `specs_repaired`, `validation`, `verdicts` | per reader: the bundle, the repair bundle, the validation file, the verdict file |
| `results` | the results page |

The pin file may be corrected until the first reader is started. The runner takes the LAST commit that touches it
as "the pin commit" and refuses a readings file that was not committed after it.

## A readings file

A layer-A file as the readers' brief describes it, at `benchmark/later_readings/readings_v3_r1.json`,
`readings_v3_r2.json`, `readings_v4_r1.json`, `readings_v4_r2.json`. The runner calls
`benchmark/later_readings/accept.py` (its function `check`, on the file and the view) and refuses a file it does
not accept: the frozen validator must report no error against the ids of the view, and `policy_sha256` must be
the frozen policy's. The length report and the gap list of that script are not part of the result and are not
looked at here.

**The manifest.** Beside the file, added in the same commit: `<file>.clean.json`. The runner reads these fields
and no other (one tuple, `MANIFEST_FIELDS`, at the top of the program):

- `output_sha256`: must be the file's sha256 (every manifest: readings, bundles, repair bundles);
- `files`: each with `path` (`/work/<path in the repository>`) and `sha256`; for a reader they must be exactly
  `reader_files` with the recorded hashes;
- `prompt_sha256`: a reader's manifest must record it, and the two readers of a set must record the SAME value;
- `brief_sha256`: when a manifest has it, it must be the recorded sha256 of the brief. When a manifest does not
  have it, `prompt_sha256` must be the brief's (the prompt is then the brief itself);
- `model`, `effort`, `tool_calls`, `tool_calls_naming_outside_paths`: printed on the results page, never
  required. A difference of model or settings between the two sessions is printed.

**The quantifier.** Every claim carries the sentence's quantifier in the four slots `quantifier.scheme`, `.cfl`,
`.params`, `.data` (the frozen schema forces it). A claim without them makes the runner refuse, naming the item.
A missing quantifier is never read as "unknown".

**A void reading** (section 11, points e and f) is kept in `benchmark/later_readings/void/` with its manifest,
under a name that begins with the name of the place's file without `.json` (for instance
`readings_v4_r2.void1.json` and `readings_v4_r2.void1.json.clean.json`). Replacing it takes TWO commits: one that
moves the void file and its manifest there, and a LATER one that adds the fresh reader's file and manifest at the
place's path. In a single commit git records an edit of the path, and the runner refuses it as an edited
delivery. The runner refuses a readings file (or a bundle) with the bytes of a file in `void/`, prints the number
of voided readings per place on the results page, and refuses the set when a place has three (two replacements
in a row were void: we stop, as point f says).

## The rule file

`benchmark/later_readings/carry_rule.json`, written and tested elsewhere. The runner refuses to score (`--run`,
`--render`) when the file is absent, when section 11 records no sha256 for it, when its sha256 is another, or
when it cannot be used; the order checks and the parse-only validation work without it. What the runner reads:

- `classes`: per slot, the class of each value of the frozen schema's quantifier lists. A schema value without a
  class makes the file unusable.
- `relations` and `spec_cfl`: the names a spec writer may record (a list, or an object keyed by the names). The
  runner lists none of them itself: a later version of the file with a new class, relation or `spec_cfl` value
  needs no change of the program, and a name the file does not list is refused by name.
- `rows`: objects `{polarity, slot, class, relation, spec_cfl, verdict, passes, why}`, and `error: true` on a
  row that marks an input error.
- `order`: `before_flip` and `after_flip`, which together hold each slot once.
- `exchange`: for each decisive word, the word it becomes under negative polarity. It is applied exactly once,
  between the two stages of `order`, and only when the reading's polarity is negative. Layer B's `negated` is
  the same fact as the negative polarity; the runner checks that the two agree for every claim and refuses
  otherwise. There is no second exchange.
- `decisive` and `carries_nothing`: two lists of verdict words that must not overlap. `decisive` must be the
  two verdicts with which the checker decides. `carries_nothing` must contain the two words the runner itself
  gives (a spec that fails when it is run, and a check that gives no answer in time).
- `direction.scored`: the directions of a reading whose claims may have a spec.
- `sensitivity`: a list of `{slot, value, class}`, the class overrides of the one sensitivity run.

**The lookup, which is the whole logic.** For one claim with a spec, one field, and the checker's verdict W on
the spec:

1. W in `carries_nothing`: no row is looked up. The claim's verdict as printed is W, as it is, not exchanged.
   It never decides a field.
2. W in neither list: the runner stops and names the word.
3. W in `decisive`: for the slots of `before_flip` the verdict looked up is W. Then, if the reading's polarity
   is negative, W is exchanged as `exchange` says. For the slots of `after_flip` the verdict looked up is the
   exchanged one. For each slot EXACTLY ONE row must match (polarity of the reading, slot, class of the
   reader's value in that slot, the relation the spec writer recorded for that slot and field, `spec_cfl`, the
   verdict at that stage). For the cfl slot `spec_cfl` is the writer's `range` or `value`; for the other slots
   it is `any`; a row with `any` matches both. No row, or more than one: refusal with the key. A row with
   `error`: refusal with the row's `why`. A missing row is never a default.
4. The verdict passes iff all four rows say `passes: true`. Then the claim's verdict as printed is the verdict
   of the last stage (W, exchanged if the polarity is negative). Otherwise it is `NOT_REFUTED` as printed.

Every entry of a bundle is looked up this way for both fields and both decisive words when the bundle is
checked, BEFORE any checker runs, so an input error is found with its item id before a verdict exists. A spec
for a claim whose direction is not in `direction.scored` is an input error too.

**The sensitivity run** is the same lookup with the classes of `sensitivity` overridden. It is written beside
every verdict and reported beside the endpoint, never as it. A lookup of the sensitivity run that finds no
single admissible row does not refuse the set: that claim's sensitivity verdict is `LOOKUP_ERROR`, counted on
the page.

## The specs bundle (what the spec writer delivers)

A sealed session delivers one file, and its manifest records one hash. So the specs of one reader's file are ONE
JSON file, not a directory: the index and the specs together. The relation names and the values of `spec_cfl`
in the example are those of the first version of the rule file; the rule file in force lists the ones to use.

```json
{"reader": "r1",
 "readings_sha256": "<sha256 of the readings file the specs were written for>",
 "entries": [
  {"id": "<item id>", "claim": 0, "kind": "<the candidate kind>", "spec": "one-limiter",
   "relations": {
    "alone": {"scheme": "narrowed", "cfl": "same", "params": "same", "data": "same", "spec_cfl": "range",
              "text": "one limiter for the sentence's free limiter"},
    "with_hypotheses": {"scheme": "narrowed", "cfl": "narrowed", "params": "same", "data": "same",
                        "spec_cfl": "range", "text": "one limiter; CFL numbers up to 1/2, the hypothesis allows 1"}}},
  {"id": "<item id>", "claim": 1, "kind": "<the candidate kind>", "reason": "no-formula-in-item"}],
 "specs": {"one-limiter": {"name": "...", "pde": {"flux": "u^2/2"}, "scheme": {"numerical_flux": "..."},
                           "claims": {"tvd_cfl": ["0", "1/2"]}}}}
```

- **Which claims.** `benchmark/reading_layer_b.py` gives each claim of the readings file a candidate claim kind or
  "no kind". Every claim WITH a candidate kind has exactly one entry; a claim without one has none. `id` and
  `claim` (the claim's index in the item, from 0) name the claim; `kind` repeats the candidate kind.
- **A spec or a reason code.** `spec` names a key of `specs`, or `reason` is one of `no-formula-in-item`,
  `parameter-not-given`, `outside-documented-fragment`, `spec-invalid`. Several entries may name one spec. An
  entry has the keys shown and no other.
- **A spec** is what the checker reads: for a kind of the scheme layer a scheme spec or a class spec in the
  checker's spec format, as the committed specs of the earlier sets are; the runner sets `named_claims` to the kinds of
  the entries that name it, and it is run by `schemes.check`. For a kind of the reconstruction layer
  (`reconstruction_order_p`, `cell_average_max_principle`, `limiter_accuracy`, `limiter_bounds`,
  `limiter_keeps_average`, `eno_sign_property`) it is a reconstruction spec with `claims` holding exactly one
  claim, of that kind; such a spec serves one kind and is run by `reconstruction.check`. Spec names match
  `[a-z0-9][a-z0-9._-]*`.
- **`relations`: the spec writer chooses no field.** An item has two expected fields, and they are the same claim
  under two sets of conditions: `alone` is only what the sentence states; `with_hypotheses` is the sentence plus
  the conditions of the item's hypotheses field. ONE spec is run once, and the writer records how it relates to
  the claim under each of the two: for each of the four slots one relation out of the rule file's `relations`
  (the file says what each word means), for the cfl slot one value out of the file's `spec_cfl` (whether the
  spec decides a range of CFL numbers or one value), and one `text` per field that says in words how the spec
  relates to the claim under that field (never empty). `spec_cfl` is asked of every entry, also when the claim
  has no CFL number.
- **A condition that is not about cfl, params or data** (on the flux, the problem, a coefficient) is recorded on
  the `scheme` slot, which stands for the scheme together with its problem.
- The polarity of a claim is not the spec writer's business: the spec states the PROPERTY, never its denial, and
  the runner exchanges the verdict where the rule file's `order` says so.

A bundle that breaks one of these rules is refused whole, like a void reading: the runner does not repair it,
and a fresh spec-writer session replaces it. The bundle's manifest is `<bundle>.clean.json` with `output_sha256`.

## Validation, the one repair round, and what gets no repair

`--validate-specs` checks out the pin, and in the same isolated subprocess as a run it reads every spec of the
first draft without running any check. The pin has no function that reads a spec and its expressions and stops,
so the runner does the closest thing with the pin's own readers.

Parse-only validation CHECKS:

- that the spec is an object and that the kinds its entries name exist at the pin;
- in a scheme or class spec: that `pde` and `scheme`, if present, are objects; that `pde.flux`,
  `scheme.numerical_flux` and `scheme.update`, if present, are strings the pin's `expr.parse` accepts; that every
  value of `params` reads as a fraction; that `claims`, if present, is an object;
- in a reconstruction spec: that it has a `reconstruction` object and `claims` with exactly one claim, of the
  entry's kind; for an order claim, that the pin's `reconstruction.parse_reconstruction` and `parse_claim` read
  them.

It does NOT check: the names of variables in an expression (in our test at the pin an unknown name was taken
as a free symbol and the check answered); whether a key a check needs is there (`scheme.numerical_flux`, a parameter); the content of `claims`
(a range with one bound, a bound that is no number); any other expression of the spec; a reconstruction spec of
a kind other than the order kind beyond its shape; whether the spec states the claim.

The validation file lists, per spec, `ok` or `error: ...`. It is committed, and it is what a repair session is
given, with the bundle. The repair session delivers one repair bundle:

```json
{"reader": "r1", "repairs_sha256": "<sha256 of the first bundle>",
 "validation_sha256": "<sha256 of the validation file>", "specs": {"<name>": {...}}}
```

It may hold only specs whose first draft has an error in the validation file. The entries are not repaired.
Both bundles stay in the tree. At a run, a spec whose first draft parsed runs as first drafted; one that did not
runs as repaired if the repaired spec parses; otherwise it is never run, and its claims are not stated, with the
reason `spec-invalid`.

**A spec that passes parse-only validation and fails when it is run gets NO repair.** Its claims get the
verdict `SPEC_ERROR`, which carries nothing; the page counts such specs and their claims in a line of their own,
and a field left with nothing else is scored SPEC_ERROR, in its own column, not as a gap.

## Refusals

Order (from the git history of the files; "after" means a descendant commit, not the same commit):

1. the pin file is not committed, or differs on disk;
2. a readings file is not committed after the pin commit, or not after the file `after_record` names;
3. a readings file, a bundle, a validation file or a repair bundle differs on disk from the committed file, or was
   touched after the commit that added it (nobody edits a delivered file);
4. a bundle is not committed after the readings files of BOTH readers;
5. a bundle, a validation file or a repair bundle is not committed before every committed verdict file of the set;
6. a repair bundle exists without a committed validation file, is not committed after it, or has more than one
   commit (one repair round);
7. `--validate-specs` when the validation file is already committed, or when a verdict file of the set exists;
8. `--run` without a committed validation file, without the bundle of reader r2 (section 11, point g, reports
   the same numbers for r2, and a set is run once), or when a verdict file exists (`--rerun` compares instead).

Manifests and hashes:

9. a readings file, a bundle or a repair bundle has no committed manifest, its manifest was not added in the same
   commit, or its sha256 is not `output_sha256`;
10. the files a reader's manifest lists are not exactly `reader_files`, or one has another sha256 than the
    recorded one; the manifest records no `prompt_sha256`; its `brief_sha256` is not the brief's, or it has none
    and its `prompt_sha256` is not the brief's; the two readers' manifests record different `prompt_sha256`;
11. a file of `reader_files`, the brief, a file of `frozen_files`, the acceptance script or the items file does
    not have its recorded sha256, or `hashes_in` has no block or no line for it;
12. a readings file or a bundle has the bytes of a file in the `void` directory; a place has three voided
    readings.

Content:

13. a readings file `accept.py` does not accept (the frozen validator's errors, or another policy hash);
14. a claim without the four quantifier slots (the item id is named);
15. the items file and the view do not list the same ids in the same order; a known-false id is in the view;
16. a bundle that does not cover the claims with a candidate kind, or breaks a rule of the section above;
17. a claim for which layer B's `negated` and the reading's polarity disagree; an entry with a relation or a
    `spec_cfl` value the rule file does not list; an entry for which the rule file has no single row, or a row marked as an input error, for either field and
    either decisive verdict; a spec for a claim of a direction the rule file does not score (the item id is named);
18. a repaired spec whose first draft parsed, or that is no spec of the first draft; a repair or a validation
    file written for another bundle;
19. at `--run` and `--render`: the rule file is absent, has no recorded sha256, has another sha256, or cannot be
    used (a key is missing, `exchange` among them; a schema value has no class; `order` does not hold each slot
    once; the two word lists overlap or miss a word the runner gives; `exchange` is not a map of the decisive
    words onto themselves);
20. a verdict file that was not written from the pin file and the inputs now in the tree, the rule file among
    them (at `--render`).

Inside the subprocess a run stops, and writes nothing, when `physverify` was not imported from the pin's
checkout, the checkout is not at the pin or is not clean, the store's key is not `lean_key(pin)`,
`physverify/claimkinds.py` at the pin is not the file layer B was checked against, the validation file is not
what the pin gives for the first draft, an answer from the Lean store changed the status of a check or a verdict,
the rule file is not the one the checks passed, or the checker answers with a word that is in neither list of the
rule file.

## What a run does

1. The pin is checked out with `git worktree add --detach` in a temporary directory outside the repository, and
   removed afterwards. The subprocess is `python -S` with PYTHONPATH = <pin root>:<site-packages> and
   PYTHONHASHSEED=0. The parent never imports `physverify`. This is the mechanism of the scorer of set 3.
2. Each spec is run once with the kinds its entries name: `schemes.check`, or `reconstruction.check` for a
   reconstruction spec. No timeout is set (as for set 3; the mechanism is kept).
3. No Lean runs. The pin's `measure_lean.Replay` answers the checker's Lean calls from the store. A theorem that
   no store holds is answered "not measured", which the checker treats as a failed call: no label is upgraded on
   it. The verdict file counts, per spec and in total, the theorems answered from the store and those not
   measured. A verdict's status is taken from the checker's report before any Lean answer, and the run asserts
   that the answers changed no status.
4. Layer B is looked up in memory for each claim and written into the claim rows of the verdict file. The
   delivered readings file is never rewritten, and no copy of it is written.
5. Per claim with a spec that ran: `named` is the checker's verdict on the kind; `special` is the claim's verdict
   on the special case (the two decisive words exchanged when the reading's polarity is negative); `printed` and
   `sensitivity` give, per field, the claim's verdict as printed by the lookup above; `rows` keeps the key and
   `passes` of every row used.
6. **Fields.** The verdict of a field of an item is the conjunction over ALL its claims: REFUTED if a claim is
   REFUTED as printed; VERIFIED only if every claim of the item is VERIFIED as printed (a claim with a reason
   code, without a candidate kind, or with a spec that never ran blocks it); SPEC_ERROR if neither and a spec of
   the item failed at the run; otherwise not decided. On a special case the same conjunction is taken over the
   claims that were run.
7. **Scores** (section 11, point g), computed at render time from the verdict files and the items file: a field
   whose expected value is not TRUE or FALSE is UNSCORED; a field decided as printed is a MATCH when it agrees
   with the expected value and a WRONG when it contradicts it; NOT_RULED, SPEC_ERROR and LOOKUP_ERROR are counted
   on their own; every other field is a GAP. Only VERIFIED and REFUTED decide: an empirical refutation does not.
   The primary endpoint is reader r1's: the fields decided as printed, split into match and wrong, out of the
   fields whose expected value is TRUE or FALSE. Reader r2's numbers stand beside it and are never mixed into it.
8. Agreement of the two readers, over all items and with no bar: `compare` of `benchmark/policy_dev/compare.py`
   with no item excluded (full form, closed part, per field, the two kappas) and the secondary endpoint of
   `score_round2.py` (the same layer-B entry). It is computed from the two readings files only.

## The two fields of an item, and what is NOT scored yet

Both fields get a verdict from the same checker verdict by the same lookup, each with its own relations. The
lookup also needs the class of the reader's value in each slot, and the reader records ONE set of slot values per
claim. The policy says where they come from: its section 1 and its rules 1.3 and 3.2 have the reader record the
quantifier and the conditions the SENTENCE states; a condition that only the item's hypotheses field lists is not
recorded, and no tag says where a condition came from (`unstated:*` flags a silence; `context_hypotheses` says
only that the sentence imports conditions from outside it). So the recorded slot values are the sentence's, and
the record does not give them for:

- `with_hypotheses`, when the item's hypotheses field in the view is not empty: one of its conditions may change
  a slot (a CFL bound turns `unstated` into a range), and nobody recorded the changed value;
- `alone`, when the claim carries `context_hypotheses`: the sentence itself imports conditions nobody recorded.

In these two cases the runner does not guess: the claim's verdict for that field is `NOT_RULED`, a field with
such a claim is NOT_RULED, it is counted in its own column and in no other, and the page says in bold that the
endpoint is not final. The cases are one tuple (`UNRULED`) at the top of the program; when the owners of the
protocol rule on the question the tuple changes, by a dated amendment. As the views stand, almost every item has
a non-empty hypotheses field, so until the ruling almost no `with_hypotheses` field is scored.

## Outputs

- the validation file: `{"set", "reader", "checker_commit", "specs_sha256", "specs": {name: "ok" | "error: ..."}}`;
- a verdict file per reader. `groups`: per spec, per kind, the verdict, its guarantee and Lean status, and
  `_theorems` with the two counts. `claims`: one row per claim of the readings file (kind or miss, spec or reason
  code, and for a spec that ran the fields of point 5 above, the relations, and `not_ruled`). `fields`: one row
  per field of every item with a spec that ran (`special`, `printed`, `sensitivity`, the claims run and the
  number of claims). Also the pin, the import path, the sha256 of the pin file and of every input (the rule file
  among them), `unruled`, `theorems` (the totals) and `specs` (first drafts, parse errors, repaired, invalid,
  failed at the run). No commit id of the set's own history is written: a rebase would change it.
- the results page, rendered from the verdict files, the items file, the two readings files and their manifests.

## What the runner leaves to people

- The audit of a session's log (section 11, point e) is done by us; a file it voids is moved to `void/`.
- Whether a relation the spec writer recorded is true, and whether a spec says what the entry claims, is not
  checked by the runner.
- A WRONG is not classed (checker or reading) by the runner.
- Section 11 asks that the scorer's path and sha256 be added to its follow-up lines before the first reader is
  started; the runner does not check its own hash.
