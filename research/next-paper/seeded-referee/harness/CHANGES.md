# Changes against the frozen arm S harness

This tree is a copy of `research/next-paper/fresh-writer/harness/` at main 4c3b0b75 (`PROVENANCE.md`: the source,
and the sha256 of every copied file). The frozen tree is not edited. Every change made here since the copy is
listed below, with the file:line where it now sits (lines as of this file's commit) and the reason. Labelling logic
(equiv.py and the modules it calls) is unchanged: equiv.py's only change is the path of its data (1.4).

## 1. Paths (the copy sits in `seeded-referee/`, not `fresh-writer/`)

Every `HERE.parent`, `HERE / "data"` and `HERE / "controls-v3*"` of the copy pointed into `seeded-referee/`, where
none of those files exist. Inputs that must stay arm S's (the population, the reference and store-unit data, the
population map, select_pilot.py, PREREG-S, arm S's referee brief, the pilot-1 writer run the tests use) now name the
frozen tree explicitly (`FW = next-paper/fresh-writer`, `FW_HARNESS = FW/harness`) and are only read.
`HERE.parents[1]` (next-paper) and `HERE.parents[3]` (the repository root) are unchanged by the move and stay.

1.1 `score.py:48-54`: `FW`, `FW_HARNESS`; `POPULATION`, `POPMAP` (controls-v3b/population_map.json), `REFS`,
    `STORE_UNITS` read from the frozen tree. The docstring (`score.py:18-24`) and usage line say so.
1.2 `score.py:98-106`, `score.py:1138`: `inside_harness` / `write_outside_harness` and `main` refuse this
    `harness/` and, new, anywhere under `fresh-writer/`: this copy never writes into the frozen tree, its
    `runs/` included (arm S's own scripts are unchanged).
1.3 `store_units.py:33-35`, `store_units.py:39`, `store_units.py:166`: `FW`, `FW_HARNESS`; `OUT` is the frozen
    `data/store_units.json`; `refuse_frozen()` refuses the write mode there (`--check` still compares).
1.4 `equiv.py:124`, `c3.py:34`, `c4.py:26`, `report.py:11`, `dryrun.py:35`, `controls.py:47`,
    `reference.py:47`: `DATA` is the frozen `data/` (equiv.py builds the path itself: it imports store_units only
    lazily). `reference.py:338`, `reference.py:351`: `--sanity` with its default `--out` and the write mode refuse
    the frozen tree (`--check` still compares).
1.5 `controls.py:44-48`: `PREV` (controls-v3b, the previous control runs), `POP` (population.txt) read from the
    frozen tree. `CTRL` (`controls.py:44`, `c3.py:33`, `c4.py:25`) and `DRY` (dryrun.py, report.py) stay `HERE/...`:
    control and dry-run outputs of this tree go to its own `controls-v3c/` and `dryrun/` (none exist yet; arm S's
    stay in the frozen tree). Docstring of controls.py says so.
1.6 `stage_writer.py:110`, `stage_writer.py:255`: `select_pilot.py` and `data/references.json` from the frozen tree.
1.7 `referee_bundles.py:76-78`: `FW = SC.FW`; `PROMPT_OUT` stays arm S's `referee-prompt.md` (the brief `--bundle`
    checks its output against), read only, so `--prompt` needs `--out` (its default is refused, 1.2). Docstring
    updated.
1.8 Tests: `test_harness.py:24-25`, `test_minmax.py:17-19`, `test_normalize.py:20-22`, `test_scoring.py:25-27` read
    the frozen data, controls, pilot run and PREREG-S. `test_scoring.py:328-337` also checks the new refusals
    (scoring a run inside the frozen tree, writing under it, `--prompt` without `--out`).
1.9 Usage lines of every script and the `Run:` lines of the tests name `seeded-referee/harness/`. `SCORING.md:8`
    ("This copy") says what is read from the frozen tree; `SCORING.md` commands updated. `NOTES.md` is unchanged
    (arm S's log: its commands are what was run there).

## 2. OPEN 34: the referee copy-in

The clean room's save-as commit fails (the root `.gitignore` lists `research/`; the office's `git add` has no
`-f`), and arm S's scorer read only `review.clean.json`, a name the save-as does not write (it writes
`<output>.clean.json` = `review.json.clean.json`), so a referee run saved by the clean room alone scored FAILED.

2.1 `score.py:743-756` (`REVIEW_MANIFESTS`, `review_manifest`): a referee run's manifest is `review.clean.json`,
    else `review.json.clean.json`; both with the same bytes is the first; both with different bytes is a
    HARNESS_ERROR (no silent choice).
2.2 `score.py:758-790` (`load_reviews`): a HARNESS_ERROR run is recorded with `harness_error` and its message as
    `failed`; its verdicts are not used, nor the rerun's; the rater is left out of the bundle
    ("no valid run (HARNESS_ERROR)"). It shows in score.md's referee table, the stop-rule detail, and
    `score.py:1156` prints it.
2.3 `referee_bundles.py:460-486` (`RATER_FLAGS`, `save_path`, `spawn_commands`): every printed spawn command
    carries `--save-as <run>/referees/<bundle id>/<rater>/review.json` when the run folder is in the repository and
    is followed by its save path and its copy-in step. Docstring and printout updated.
2.4 `SCORING.md:132` ("Referee copy-in (OPEN 34)"): the procedure step by step; the layout, the FAILED rule and
    the commands mention both manifest names and the copy-in.
2.5 Tests: `test_scoring.py:411`, `:428` (save path and copy-in after every command; --save-as only inside the
    repository), `:624` (either manifest name; none is FAILED; identical copies fine), `:645` (differing copies:
    HARNESS_ERROR, rerun not used, report and printout say so).

## 3. OPEN 35: score.md labels

3.1 `score.py:1082-1086`: the false-alarm line's header and per-label breakdown are built from `FAITHFUL`, the tuple
    the count uses (`score.py`, `referee_side`); arm S's header omitted LC-PROVED, which the count includes.
3.2 `score.py:1106-1107`: the agreement line said "per cluster" before `_rate_md`, which prints the per-unit rate
    and then the per-cluster one; it now says "agreement" and `_rate_md` labels each grain. Counts and score.json
    unchanged (its key `agreement.per_cluster` holds both grains, as before).
3.3 Tests: `test_scoring.py:708` (the header lists exactly the labels the count takes, found label by label through
    `referee_side`, each with its breakdown), `test_scoring.py:733` (each agreement number labelled by its grain).
    Both fail on arm S's score.py.

## 4. Outside this tree

`tests/test_seeded_referee_harness.py` runs this tree's tests in the merge gate, in a separate pytest process (the
harness's modules `score`, `report`, `structure`, ... would clash with same-named modules of `tests/`), with its two
Lean tests deselected and no skip allowed. The frozen arm S harness stays outside the gate.
