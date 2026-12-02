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
| we | the pin file of the set; the rule file and the key file, each with its sha256 in a follow-up line of section 11 | before any reader of the set is started |
| reader r1, reader r2 (sealed sessions) | one readings file each (layer A), with its manifest | after the pin |
| two spec writers (sealed sessions), one per reader's readings file | one specs bundle each, with its manifest | after BOTH readings are committed |
| the runner, `--validate-specs` | the validation file of a bundle | after the bundle, before any verdict file |
| repair session (a sealed session, at most one per bundle) | one repair bundle, with its manifest | after the validation file is committed |
| the runner, `--run` | a verdict file per reader, and the results page | last |

There are two spec writer sessions per set, one for r1's readings file and one for r2's. Each is given only its
own reader's file, never the other reader's and never the other writer's bundle. What a spec may contain is in
the two format documents, `docs/spec-format.md` (scheme and class specs) and
`docs/reconstruction-spec-format.md` (reconstruction specs); the writers are given both.

## Commands

    uv run python benchmark/run_later.py --set benchmark/later_readings/V4_PIN.md --check
    uv run python benchmark/run_later.py --set benchmark/later_readings/V4_PIN.md --validate-specs [--reader r1]
    uv run python benchmark/run_later.py --set benchmark/later_readings/V4_PIN.md --run
    uv run python benchmark/run_later.py --set benchmark/later_readings/V4_PIN.md --rerun
    uv run python benchmark/run_later.py --set benchmark/later_readings/V4_PIN.md --render
    uv run python benchmark/run_later.py --spec-keys [--write]

For the re-read of set 3 the pin file is `benchmark/later_readings/REREAD_PIN.md`. For the development rerun of
sets 3 and 4 it is `benchmark/later_readings/DEV_PIN.md` with `--part v3` or `--part v4` (below, The development
pin). `--set` takes the pin file (or
a directory that holds exactly one pin file). `--check` runs every check below that needs no checker and writes
nothing; when the rule file or the key file is not usable it says `NOT SCORABLE YET` with the reason and still
passes.
`--validate-specs` writes the validation file; commit it. `--run` writes the verdict files and the results page.
`--rerun` runs the pin again and compares with the verdict files (the path of the throwaway checkout aside); it
writes nothing. `--render` writes the page again from the verdict files. A refusal prints `REFUSED:` with every
reason found and exits with code 2; nothing is run or written. `--spec-keys` compares the key file with what
the two format documents give and prints its sha256; with `--write` it writes the file first.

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
| `spec_keys` | the key file: the keys a spec may carry per claim kind (below, Validation) |
| `hashes_in` | the protocol file. Its block `<!-- later-readings-hashes:begin -->` records the sha256 of every file above; the sha256 of the rule file and of the key file is read from a follow-up line of the form `` `path` (sha256 `...`) `` inside `<!-- later-readings-followup:begin -->` (a later line for the same path wins) |
| `readers` | `r1` and `r2`: the path of each reader's file. `primary` is `r1`. Which file is r1's is fixed here, before either reader exists, and never chosen by the runner |
| `void` | the directory of the voided files |
| `after_record` | optional: a file that must be committed before either readings file of this set. Set 4 names the results page of the re-read of set 3 (section 11, point a) |
| `specs`, `specs_repaired`, `validation`, `verdicts` | per reader: the bundle, the repair bundle, the validation file, the verdict file |
| `results` | the results page |

The pin file may be corrected until the first reader is started. The runner takes the LAST commit that touches it
as "the pin commit" and refuses a readings file that was not committed after it.

## The table of a pin

A frozen pin is checked against the layer-B table and key file of its pin, not those of main (section 11, the line
of 2026-12-02 on it). For the pins of sets 3 and 4 (`LAYER_B_AT_PIN`, keyed by set and checker commit) every
claim's layer-B entry, in the bundle check, the run, the agreement and the no-kind record, is read from the layer-B
copies section 11 recorded at the pin (at their recorded sha256, layer A equal to the readings); a row added later
changes nothing there. The v4 pin reads the key file of its pin, `spec_keys_49ecde2.json` (`SPEC_KEYS_AT_PIN`).
Any other pin, the development pin among them, uses `benchmark/reading_layer_b.py` as it is now, except that the
development pin checks its layer-B files against the file at its checker commit (next section).

## The development pin

`benchmark/later_readings/DEV_PIN.md` pins the development rerun of sets 3 and 4 (section 11, the line of
2026-12-02 on it): fresh spec writers on the frozen readings, with layer B recomputed at the pin. Nothing scored
under it is a result. Its block holds the fields both sets share and `sets`, with the fields of `v3` and of `v4`;
`--part` names the set (a pin file without `sets` refuses `--part`, and this one refuses a run without it). Where it
differs from the pins of the readings:

- `dev: true`, and `layer_b`: per reader the layer-B file the writer is given
  (`layer_b_dev_<set>_<r>.json`). The runner refuses that file unless it was committed before the pin or with it,
  is unchanged since, and is exactly the readings file with the entries of `benchmark/reading_layer_b.py` at the
  pin's checker commit, at the sha256 the pin file records, on every claim (`reading_layer_b.apply`, `layer_b_at`;
  the tree's file until the amendments of 2026-12-02 moved it): an older layer-B file of the set fails by its rows
  or registry.
  Its sha256 is written among the inputs of the verdict file.
- Every file the rerun reads as its own or writes is named with `_dev_`: `layer_b`, `specs`
  (`specs_dev_<set>_<r>.json`), `specs_repaired`, `validation`, `verdicts` and `results`. A pin of several sets
  naming one without it is refused, so no bundle, validation file, verdict file or page of sets 3 and 4 is re-used
  or overwritten.
- The readings are those of the set, committed long before the pin: they must be committed BEFORE the pin (not
  after it), `after_record` is empty, and every other check of a readings file and its manifest stays. A specs
  bundle must be committed after the pin (its writer starts after it) as well as after both readings.

## A readings file

A layer-A file as the readers' brief describes it, at `benchmark/later_readings/readings_v3_r1.json`,
`readings_v3_r2.json`, `readings_v4_r1.json`, `readings_v4_r2.json`. The runner calls
`benchmark/later_readings/accept.py` (its function `check`, on the file and the view) and refuses a file it does
not accept: the frozen validator must report no error against the ids of the view, and `policy_sha256` must be
the frozen policy's. The length report and the gap list of that script are not part of the result and are not
looked at here.

**The manifest.** Beside the file, added in the same commit: `<file>.clean.json`. A sealed session commits it
in this shape: `output_sha256`, `team` (a team, never a person), `brief_sha256` (the sha256 of the brief file as
written) beside `prompt_sha256` (the prompt wraps the brief), `session_log` as a bare file name, `model`,
`effort`, and `files`, a list of `{from, path, sha256}` with `path` = `/work/<path in the repository, directories
kept>` and `from` = `main@<commit>:<path in the repository>` for a file taken from main, `local:<name>` for a
file that is not from the repository. The runner reads these fields and no other (one tuple, `MANIFEST_FIELDS`,
at the top of the program), and looks for the one key of the old shape:

- `output_sha256`: must be the file's sha256 (every manifest: readings, bundles, repair bundles);
- a key `owner` is an error in every manifest (the old shape, which named a person);
- `files`, for a reader: the paths under `/work/` must be exactly `reader_files`, with the recorded hashes; every
  `from` must be `main@<commit>:<p>` with `<p>` the entry's own path under `/work/` (a `local:` entry, another
  path or no `from` is an error: a reader is given files of main only); and all entries must name ONE commit.
  The runner writes that commit into the header of the reader's verdict file (`reader_files_commit`) and the
  results page prints it;
- `brief_sha256`: required of a reader's manifest, and it must be the recorded sha256 of the brief;
- `prompt_sha256`: a reader's manifest must record it (a string), and the two readers of a set must record the
  SAME value. It is not compared with the brief and does not stand in for `brief_sha256`;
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
when it cannot be used; the order checks and the validation of specs work without it. The runner reads the
keys below and ignores every other top-level key of the file (`about`, `class_reasons`, a key of a later
version). It names no class and holds no table from a quantifier to a meaning. What it reads:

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
  gives (a spec that fails when it is run, and a check that gives no answer in time; the tuple `RUNNER_WORDS`).
  Neither list, nor `exchange`, nor a row may hold `NOT_PASSED`: that is the runner's word for an outcome (step 4
  below), not a verdict word, and it is never looked up.
- `direction.scored`: the directions of a reading whose claims may have a spec.
- `sensitivity`: a list of `{slot, value, class}`, the class overrides of the one sensitivity run.

**The lookup, which is the whole logic.** For one claim with a spec, one field, and the checker's verdict W on
the spec. The class of the cfl slot is that of the reader's value for the field `alone`, and that of the
spec writer's `cfl_with_hypotheses` for the field `with_hypotheses` (below, The two fields of an item):

1. W in `carries_nothing`: no row is looked up. The claim's verdict as printed is W, as it is, not exchanged.
   It never decides a field.
2. W in neither list: the runner stops and names the word.
3. W in `decisive`: for the slots of `before_flip` the verdict looked up is W. Then, if the reading's polarity
   is negative, W is exchanged as `exchange` says. For the slots of `after_flip` the verdict looked up is the
   exchanged one. For each slot EXACTLY ONE row must match (polarity of the reading, slot, class of the
   reader's value in that slot, the relation the spec writer recorded for that slot and field, `spec_cfl`, the
   verdict at that stage). For the cfl slot `spec_cfl` is the value the writer recorded, one of the file's; for
   the other slots it is `any`; a row with `any` matches every value. No row, or more than one: refusal with the key. A row with
   `error`: refusal with the row's `why`. A missing row is never a default.
4. The verdict passes iff all four rows say `passes: true`. Then the claim's verdict as printed is the verdict
   of the last stage (W, exchanged if the polarity is negative). Otherwise the claim's outcome as printed is
   `NOT_PASSED`: the runner's own word, which is not the checker's `NOT_REFUTED` and decides nothing.

Every entry of a bundle is looked up this way for both fields and both decisive words when the bundle is
checked, BEFORE any checker runs, so an input error is found with its item id before a verdict exists. A spec
for a claim whose direction is not in `direction.scored` is an input error too.

**The sensitivity run** is the same lookup with the classes of `sensitivity` overridden. It is written beside
every verdict and reported beside the endpoint, never as it. A lookup of the sensitivity run that finds no
single admissible row does not refuse the set: that claim's sensitivity verdict is `LOOKUP_ERROR`, counted on
the page.

## The specs bundle (what a spec writer delivers)

A sealed session delivers one file, and its manifest records one hash. So the specs of one reader's file are ONE
JSON file, not a directory: the index and the specs together. The relation names and the values of `spec_cfl`
in the example are examples; the rule file in force lists the ones to use and says what each means.

```json
{"reader": "r1",
 "readings_sha256": "<sha256 of the readings file the specs were written for>",
 "entries": [
  {"id": "<item id>", "claim": 0, "kind": "<the candidate kind>", "spec": "one-limiter",
   "cfl_with_hypotheses": "universal_range",
   "notes": ["cfl_chosen_by_writer"],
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
  entry with a reason code has the keys `id`, `claim`, `kind`, `reason`; an entry with a spec has `id`, `claim`,
  `kind`, `spec`, `relations`, `cfl_with_hypotheses`, optionally `notes`; no other key.
- **A spec** is what the checker reads, in the format of `docs/spec-format.md` (a kind of the scheme layer: a
  scheme spec or a class spec, with a `claims` object) or of `docs/reconstruction-spec-format.md` (a kind of the
  reconstruction layer: a `reconstruction` object and a LIST `claims`). For the scheme layer the runner sets
  `named_claims` to the kinds of the entries that name the spec, and it is run by `schemes.check`. A
  reconstruction spec is run by `reconstruction.check`; its `claims` list must hold exactly one entry of each
  kind the bundle uses it for (with two it would be open which one answers the reader's claim). A spec serves
  kinds of one layer. It carries only keys the pin reads for the kinds it is used for (Validation, below). Spec
  names match `[a-z0-9][a-z0-9._-]*`.
- **`relations`: the spec writer chooses no field.** An item has two expected fields, and they are the same claim
  under two sets of conditions: `alone` is only what the sentence states; `with_hypotheses` is the sentence plus
  the conditions of the item's hypotheses field. ONE spec is run once, and the writer records how it relates to
  the claim under each of the two: for each of the four slots one relation out of the rule file's `relations`
  (the file says what each word means), for the cfl slot one value out of the file's `spec_cfl`, and one `text`
  per field that says in words how the spec relates to the claim under that field (never empty). `spec_cfl` is
  asked of every entry, also when the claim has no CFL number (the file has a value for that).
- **`cfl_with_hypotheses`: one more value per entry with a spec.** The reader records the cfl slot of the
  SENTENCE (policy rules 1.3 and 3.2). For the field `with_hypotheses` the writer records the cfl value of the
  sentence and the item's hypotheses field read together, in the schema's vocabulary for the cfl slot
  (`universal_range`, `existential_bound`, `some_value`, `unconditional`, `fixed`, `unstated`,
  `not_applicable`), by the table of policy rule 1.3, and by rule 1.4 if no row of it matches. Absent, or
  outside the vocabulary: the bundle is refused.
- **`notes`** (optional): a list out of a closed tuple of the runner, `WRITER_NOTES`.
  `param_chosen_by_writer`: the spec had to fix a parameter the sentence does not print (an `eps`, a speed) and
  the READER's params class for the claim is `not_applicable` (the reader recorded `none`: the sentence has no
  parameter). Then the params relation must be `incomparable` in BOTH fields, so nothing passes, and any other
  params relation beside this note makes the runner refuse the bundle. The note is admitted for that class only:
  where the reader's params class is `universal` or `existential` the sentence has a parameter, the writer
  records what the spec does to it with a relation (`narrowed`, ...), and a refutation of a narrowed universal
  passes; the note there is a bundle error that names the item, the claim and the class, since `incomparable`
  would throw that verdict away. The runner reads the class from the rule file (the class it gives to the params
  value `none`; no class is named in the program), so this one check is made when the rule file is there, with
  the other lookups that precede a run. `cfl_chosen_by_writer`: the item prints no CFL bound and the writer chose
  the c of a range (0, c]. An unknown note is refused. The runner counts the entries with each note, per reader,
  on the results page.
- **A condition that is not about cfl, params or data** (on the flux, the problem, a coefficient) is recorded on
  the `scheme` slot, which stands for the scheme together with its problem.
- The polarity of a claim is not the spec writer's business: the spec states the PROPERTY, never its denial, and
  the runner exchanges the verdict where the rule file's `order` says so.

A bundle that breaks one of these rules is refused whole, like a void reading: the runner does not repair it,
and a fresh spec-writer session replaces it. The bundle's manifest is `<bundle>.clean.json` with `output_sha256`.

## The soundness amendments (a)-(d) of 2026-12-02

Section 11, the line of 2026-12-02 after the development rerun. They change what is scored, not what a run writes:

- (a) `exclusion_errors`: an entry with a spec, for a kind with `excludes` in `physverify/claimkinds.py` (today
  only `godunov_order_barrier`, every integer nu; audit in `docs/kind-exclusions.md`), may not record `spec_cfl`
  `none` or the cfl relation `same` in either field. `--validate-specs` refuses such a bundle at the validate stage;
  `run_later.py --validate-specs BUNDLE.json` runs this check alone.
- (b) `printed_rounding`: a row whose spec states `=` against a value written as a finite decimal with d digits, not
  VERIFIED, is labelled `printed_rounding` when the computed value a deciding check returns (`C` in its witness,
  exact or an enclosure [lo, hi)) is within 0.5 x 10^-d at both ends; it is not decided. Outside the bound it
  stays as it was; with no computed value it stays and is listed as `printed_rounding not decidable`.
- (c) row B01 is not applied to a claim whose item's sentence matches the pattern of the line
  (`reading_layer_b.states_second_operator`); the claim is not routed.
- (d) `amended`: a field is decided only if both pipelines (r1 with its writer, r2 with its writer) decide it with
  the same verdict; otherwise NOT_DECIDED, listed with both verdicts.

`amended` scores a set from its committed verdict files, bundles, readings and items file; `compute` and `render`
(the pages of the runs before the amendments) do not apply them, so those pages and `--rerun` stay as recorded.
`benchmark/later_readings/dev_p.py --amended` writes `RESULTS_dev_amended.md` for the development pin.

Amendment (e) (section 11, the line of 2026-12-02 on verdicts on a narrowed statement): the column 'on a special
case' is never scored against the sentence's expected value. For a pin other than those whose pages were rendered
before (e) (`RECORDED_BEFORE_E`: `V4_PIN.md`, `DEV_PIN.md`), `compute` counts the column per verdict
(`special_counts`) and `render` prints no scoring row for it; every special-case verdict is printed as
'<VERDICT> for <domain> only' (`special_labels`), the domain generated from the spec's entry for the kind and the
kind's `excludes` record when a slot relation is `narrowed` or `incomparable` or the kind has an exclusion. The
recorded pages render as before, byte for byte; `benchmark/later_readings/special_unscored.py` writes
`RESULTS_special_unscored.md`, their special-case column under (e).

## Validation, the one repair round, and what gets no repair

`--validate-specs` checks out the pin, and in the same isolated subprocess as a run it reads every spec of the
first draft **without running any check**. A spec is validated for the kinds K of the entries that name it. A
spec no entry names is not validated and never run. Validation is four things, and ALL errors of a spec are
listed, each naming the spec, the key and the rule:

1. **The parse at the pin**, with the pin's own readers (the pin has no function that reads a spec and stops):
   the spec is an object; the kinds exist at the pin and are of one layer; in a scheme or class spec `pde` and
   `scheme`, if present, are objects, `pde.flux`, `scheme.numerical_flux` and `scheme.update`, if present, are
   strings (for a system, lists of strings) the pin's `expr.parse` accepts, every value of `params` reads as a
   fraction, and `claims`, if present, is an object; a reconstruction spec has a `reconstruction` object and a
   list `claims` of objects, and each of its order claims is read by the pin's
   `reconstruction.parse_reconstruction` and `parse_claim`.
2. **Known keys.** Every top-level field is one the layer's document lists. Every key under `claims` is in the
   union, over K, of the keys the pin reads for the kind; where the value is an object whose sub-keys the
   documents list (`claims.ssp`, `claims.order`, ...), so is every sub-key. For a reconstruction spec every key
   of a claim entry is a key of that entry's own kind, and every field of `reconstruction` (and of
   `reconstruction.weights`) is one a kind of its entries reads; `name`, `kind`, `source` at the top level and
   `why` in an entry, which the document lists as read by nothing, are allowed. The message says whether the
   key is unknown or is a key of another kind. Why this is refused: at the pin a key that nothing reads is
   silently an absent key, so a misspelt `positiv_cfl` leaves the claim UNKNOWN for a reason that has nothing to
   do with the sentence.
3. **Ranges, bounds and lists.** Ranges and bounds are compared as exact rationals. A range key (`claims.positive_cfl`,
   `claims.von_neumann_cfl`, `claims.tvd_cfl`; `claims[].lam` of a cell-average claim) with lo > hi is refused;
   lo = hi is allowed. `claims[].lam` with lo < 0 is refused. A bound that must be positive
   (`claims.monotone_cfl`, `claims.entropy_stability.cfl`, `claims.riemann.cfl`, `claims.ssp_class.c`,
   `claims.tvd_limiter_class.nu_max`, `claims[].eps.c`) or non-negative (`claims.ssp.cfl`, `claims[].eps.m`) and
   is not, is refused. **The pin has these faults and stays as it is; the refusal is what keeps them out of the
   score.** At the pin an empty range is not rejected and the three range keys of the scheme layer do not treat
   it alike: `positive_cfl` with lo > hi is not tested and can read VERIFIED (the positivity-range fault),
   `von_neumann_cfl` answers UNKNOWN, `tvd_cfl` raises with a numerical flux and can read VERIFIED with an
   update; a negative `monotone_cfl` can read VERIFIED. Validation refuses every range key and every bound key
   alike, before any check.
   A list key has one of two types in the key file. At a key of the type `nonempty_list` an empty list is
   refused: the cases and the dt/dx values of a study (`claims.shock_speed.cases`,
   `claims.entropy_rarefaction.cases` and `.lams`, `claims.riemann.cases` and `.lams`), the search data of
   `claims.smooth_truncation` (`nu`, `data`, `placements`), and in a reconstruction spec `claims[].on`,
   `reconstruction.candidates`, `reconstruction.weights.d`, `.beta` and `.tau`, `reconstruction.hypotheses`,
   `reconstruction.theta` and `reconstruction.extrema_over`. With such a list empty the study or the search has
   nothing to run, or the claim is about no point: at the pin the field is then decided by the other checks or
   reads NOT_REFUTED or UNKNOWN, and with `hypotheses` empty `cell_average_max_principle` reads VERIFIED for any
   range of `lam` (the second known wrong VERIFIED of the pin, kept out of the score by this refusal). The writer
   is told at validation, and gets a repair. At a key of the type `list` an empty list is a value with a
   meaning and is not refused: `claims.stated_identity.domain` and `claims.ssp_class.families` (the same as the
   absent key), `claims.ssp_class.conditions`, `claims.tvd_monotone_class.conditions` and
   `claims.tvd_limiter_class.pieces` (no condition: a larger class). A value that is no list (`"cell"` at
   `claims[].on`) is not judged by this rule. The empty-set sweep
   (`benchmark/later_readings/empty_set_sweep.py`) puts an emptying value at every range, bound and list key:
   validation refuses 244 of its 255 inputs, and the other 11 are empty lists at the five keys of the type
   `list` (`tests/test_empty_set_sweep.py`).
4. **Symbols of a scheme spec.** A symbol in `pde.flux`, `scheme.numerical_flux` or `scheme.update` must be a
   variable with a fixed meaning for that place (`u`; `uL`, `uR`, `uLL`, `uRR`; `um1`, `u0`, `up1`, `um2`,
   `up2`), `lam`, or a declared param. For a system (`pde.state` is a list) the names are `<c>` in the flux,
   `<c>L`, `<c>R` in a numerical flux, `<c>m1`, `<c>0`, `<c>p1` in an update, for each component c, and the names
   of `pde.parameters`. (The pin does not reject an undeclared symbol when it reads the spec. In our run of one
   case `check` raised `KeyError` with the name, which would be a spec that fails at the run; in a numerical flux
   it has also been seen to stay a free symbol, the check then answering for every value of it. Validation
   refuses both alike.)

For a reconstruction spec, also refused (its document states them as key rules):

- `reconstruction_order_p` on weights of kind `js`, `z` or `m` with no `eps` in the claim entry;
- `reconstruction_order_p` with the regime `critical` and no `n_cp`;
- a claim entry whose `claim` is no kind of the layer (the pin answers UNKNOWN for it, where the scheme checker
  raises);
- a `claims` list with no entry, or more than one, of a kind the bundle uses the spec for.

**What validation does not judge, and what it is then.** A value that is no number where a number is read (a
bound `"a"`, a range of one element) is neither a parse error nor a validation error: at the pin it is an
exception raised when the check reads the key (`ValueError: Invalid literal for Fraction`), so it is a spec
that fails at the run, scored SPEC_ERROR, with no repair. The same holds for every other malformed input the
list above does not name: a key a check needs that is absent, an expression under `claims`, the content of a
study block. Whether the spec states the claim is not judged at all.

**The key file.** The key sets, the types of the range, bound and list keys and the variable names come from
`benchmark/later_readings/spec_keys.json` and from nowhere else. It is generated (`--spec-keys --write`) from the
tables between the HTML markers of the two format documents (`top-level`, `claims-keys`, `claim-kinds`,
`variables`; `not-read` and `reconstruction-keys` of the reconstruction document); "Keys" and "also reads" of a
row both count. It is never edited by hand, and a test compares it with what the generator gives from the
documents, so a changed table without a regenerated file fails. Four things the generator adds to the tables,
each stated in its code: a row that lists one key and says "and the expressions its form requires" gets every
key of that block; the keys of a reconstruction claim entry that no row lists (`claim`, `expect`, `confidence`)
belong to every kind, as the document says; four bound keys whose Type cell says only "number" get their
type from a list (`GIVEN_TYPES`); and a list key whose Type cell says "list" and not "non-empty list" (today
all 21 of them) gets `nonempty_list` or `list` from a table (`LIST_TYPES`), which holds one line of reason per
key and what the empty list was seen to do at the pin. A list key with no type in either place stops the
generator. The runner refuses to validate or to run when the file is absent or its
sha256 is not the one a follow-up line of section 11 records for it (the mechanism of the rule file); the verdict
files record its sha256 with the other inputs.

The validation file lists, per spec, `ok` or the list of its errors. It is committed, and it is what a repair
session is given, with the bundle. Validation errors go to the repair round exactly as parse errors do. The
repair session delivers one repair bundle:

```json
{"reader": "r1", "repairs_sha256": "<sha256 of the first bundle>",
 "validation_sha256": "<sha256 of the validation file>", "specs": {"<name>": {...}}}
```

It may hold only specs whose first draft has an error in the validation file. The entries are not repaired.
Both bundles stay in the tree. At a run, a spec whose first draft is valid runs as first drafted; one that is
not runs as repaired if the repaired spec is valid by the same function; otherwise it is never run, and its
claims are not stated, with the reason `spec-invalid`. A spec with a validation error never reaches a check.

**A spec that passes validation and fails when it is run gets NO repair.** Its claims get the verdict
`SPEC_ERROR`, which carries nothing; the page counts such specs and their claims in a line of their own, and a
field left with nothing else is scored SPEC_ERROR, in its own column, not as a gap.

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
   `--validate-specs` and `--run` when the key file is absent, has no recorded sha256 or has another sha256;
8. `--run` without a committed validation file, without the bundle of reader r2 (section 11, point g, reports
   the same numbers for r2, and a set is run once), or when a verdict file exists (`--rerun` compares instead).

Manifests and hashes:

9. a readings file, a bundle or a repair bundle has no committed manifest, its manifest was not added in the same
   commit, or its sha256 is not `output_sha256`;
10. the files a reader's manifest lists are not exactly `reader_files`, or one has another sha256 than the
    recorded one, or a `from` that is not `main@<commit>:<its own path>`, or the entries name more than one
    commit; the manifest records no `prompt_sha256`; it records no `brief_sha256`, or one that is not the
    brief's; the two readers' manifests record different `prompt_sha256`; any manifest has the key `owner`;
11. a file of `reader_files`, the brief, a file of `frozen_files`, the acceptance script or the items file does
    not have its recorded sha256, or `hashes_in` has no block or no line for it;
12. a readings file or a bundle has the bytes of a file in the `void` directory; a place has three voided
    readings.

Content:

13. a readings file `accept.py` does not accept (the frozen validator's errors, or another policy hash);
14. a claim without the four quantifier slots (the item id is named);
15. the items file and the view do not list the same ids in the same order; a known-false id is in the view;
16. a bundle that does not cover the claims with a candidate kind, or breaks a rule of the section above (among
    them: `cfl_with_hypotheses` absent or outside the schema's vocabulary of the cfl slot; a note that is not in
    `WRITER_NOTES`; a params relation other than `incomparable` beside `param_chosen_by_writer`);
17. a claim for which layer B's `negated` and the reading's polarity disagree; the note `param_chosen_by_writer`
    on a claim whose params class, as the reader recorded it, is not `not_applicable`; an entry with a relation or a
    `spec_cfl` value the rule file does not list; an entry for which the rule file has no single row, or a row marked as an input error, for either field and
    either decisive verdict; a spec for a claim of a direction the rule file does not score (the item id is named);
18. a repaired spec whose first draft is valid, or that is no spec of the first draft; a repair or a validation
    file written for another bundle;
19. at `--run` and `--render`: the rule file is absent, has no recorded sha256, has another sha256, or cannot be
    used (a key is missing, `exchange` among them; a schema value has no class; `order` does not hold each slot
    once; the two word lists overlap or miss a word the runner gives; `exchange` is not a map of the decisive
    words onto themselves; the file lists `NOT_PASSED`);
20. a verdict file that was not written from the pin file and the inputs now in the tree, the rule file and
    the key file among them (at `--render`).

Inside the subprocess a run stops, and writes nothing, when `physverify` was not imported from the pin's
checkout, the checkout is not at the pin or is not clean, the store's key is not `lean_key(pin)`,
`physverify/claimkinds.py` at the pin is not the file layer B was checked against, the validation file is not
what the pin gives for the first draft, an answer from the Lean store changed the status of a check or a verdict,
the rule file or the key file is not the one the checks passed, or the checker answers with a word that is in neither list of the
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
   with the expected value and a WRONG when it contradicts it; SPEC_ERROR and LOOKUP_ERROR are counted on their
   own; every other field is a GAP (a field whose claims are `NOT_PASSED` among them). Only VERIFIED and REFUTED decide: an empirical refutation does not.
   The primary endpoint is reader r1's: the fields decided as printed, split into match and wrong, out of the
   fields whose expected value is TRUE or FALSE. Reader r2's numbers stand beside it and are never mixed into it.
8. Agreement of the two readers, over all items and with no bar: `compare` of `benchmark/policy_dev/compare.py`
   with no item excluded (full form, closed part, per field, the two kappas) and the secondary endpoint of
   `score_round2.py` (the same layer-B entry). It is computed from the two readings files only.
9. One more reported number, with no bar: how often the two spec writers record the same `cfl_with_hypotheses`,
   n of m. m counts the claims on which r1 and r2 agree at layer A (the same form, the entry `compare` uses;
   within an item a claim of r1 is paired with the first unpaired claim of r2 of the same form) and for which
   both writers gave a spec.

## The two fields of an item

Both fields get a verdict from the same checker verdict by the same lookup, each with its own relations. The
lookup needs the class of a value in each slot, and the reader records ONE set of slot values per claim, from
the SENTENCE (policy rules 1.3 and 3.2: a condition that only the item's hypotheses field lists is not
recorded). So:

- `alone` is looked up with the reader's four values, whatever tags the claim carries (`context_hypotheses`
  among them);
- `with_hypotheses` is looked up with the reader's scheme, params and data values and the spec writer's
  `cfl_with_hypotheses`: the cfl value of the sentence and the hypotheses field read together.

Every field of an item with a spec that ran is scored; there is no unscored case and no column for one. What
this costs is said on the results page, at the endpoint and in the heading of every `with_hypotheses` column:
the cfl class of that field was recorded by the spec writer, which is a second act of reading by a session that
is not the blind reader, and its agreement was not measured against a bar. The one number reported on it is
point 9 above.

## Later

Not done now. After a set is scored, a separate command re-runs on main, with the two known faults of the pin
fixed (the positivity range with lo > hi; the cell-average claim with no hypotheses), every spec whose VERIFIED
reached a field. Its result is reported beside the score and never replaces it.

## Outputs

- the validation file: `{"set", "reader", "checker_commit", "specs_sha256", "spec_keys_sha256", "specs": {name:
  "ok" | [the errors]}}`;
- a verdict file per reader. `groups`: per spec, per kind, the verdict, its guarantee and Lean status, and
  `_theorems` with the two counts. `claims`: one row per claim of the readings file (kind or miss, spec or reason
  code, for an entry with a spec the writer's `cfl_with_hypotheses` and `notes`, and for a spec that ran the fields
  of point 5 above and the relations). `fields`: one row
  per field of every item with a spec that ran (`special`, `printed`, `sensitivity`, the claims run and the
  number of claims). Also the pin, the import path, the sha256 of the pin file and of every input (the rule file
  and the key file among them), `theorems` (the totals) and `specs` (first drafts, validation errors, repaired, invalid,
  failed at the run). No commit id of the set's own history is written: a rebase would change it.
- the results page, rendered from the verdict files, the items file, the two readings files and their manifests.

## What the runner leaves to people

- The audit of a session's log (section 11, point e) is done by us; a file it voids is moved to `void/`.
- Whether a relation the spec writer recorded is true, and whether a spec says what the entry claims, is not
  checked by the runner.
- A WRONG is not classed (checker or reading) by the runner.
- Section 11 asks that the scorer's path and sha256 be added to its follow-up lines before the first reader is
  started; the runner does not check its own hash.
