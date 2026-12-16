# Changes against the frozen arm S harness

This tree is a copy of `research/next-paper/fresh-writer/harness/` at main 4c3b0b75 (`PROVENANCE.md`: the source,
and the sha256 of every copied file). The frozen tree is not edited. Every change made here since the copy is
listed below, with the file:line where it now sits (lines as of this file's commit) and the reason. Labelling logic
(equiv.py and the modules it calls) was unchanged through section 4 (equiv.py's only change there is the path of
its data, 1.4); section 5 (v4) changes it for one rule only, the polarity MISMATCH (OPEN 36).

## 1. Paths (the copy sits in `seeded-referee/`, not `fresh-writer/`)

Every `HERE.parent`, `HERE / "data"` and `HERE / "controls-v3*"` of the copy pointed into `seeded-referee/`, where
none of those files exist. Inputs that must stay arm S's (the population, the reference and store-unit data, the
population map, select_pilot.py, PREREG-S, arm S's referee brief, the pilot-1 writer run the tests use) now name the
frozen tree explicitly (`FW = next-paper/fresh-writer`, `FW_HARNESS = FW/harness`) and are only read.
`HERE.parents[1]` (next-paper) and `HERE.parents[3]` (the repository root) are unchanged by the move and stay.

1.1 `score.py:48-54`: `FW`, `FW_HARNESS`; `POPULATION`, `POPMAP` (controls-v3b/population_map.json; v4: v3c's, 5.4),
    `REFS`,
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
1.5 `controls.py:44-48` (v4: CTRL controls-v4, PREV controls-v3c, 5.5): `PREV` (controls-v3b, the previous control
    runs), `POP` (population.txt) read from the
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

## 5. v4: the polarity certificate (OPEN 36), the copy-in source, the comparator version

5.1 Polarity (`equiv.py:194-200`, `equiv.py:285-317` `polarity_items`, `equiv.py:507-519` in `base_outcome`;
    docstring `equiv.py:27-30`, `:65-67`; `SCORING` `equiv.py:697` now says v4). Arm S gave MISMATCH direction
    `polarity` whenever the split's leading-`¬` flags differed, before the alignment was looked at, with no
    certificate (`audits/polarity/REPORT.md`; it fired on equivalent pairs, `demo.py`). Now:
    - the alignment comes first: if the bodies do not align the unit is STRUCTURE_DIFFERS (to the located reads),
      its detail saying that the literal signs differ (`POLARITY_UNALIGNED`). The demo pairs (`¬ (x < 0)` vs `0 ≤ x`,
      the de Morgan pair) go there. Folding the `¬` into the body and running the ordinary path would give the same:
      `align` is syntactic and a `not` node never aligns with a non-`not` one (the split strips every leading `¬`),
      so the EQ battery is never reached; a MATCH there would need a new normal form (e.g. `¬ (a < b)` read as
      `b ≤ a` for a bare identifier, de Morgan), which is a new semantics, not done;
    - aligned bodies with literal signs that differ: the certificate, the common-point pair of the mixed-quantifier
      route (`mix_dom` / `mix_eq`) with the same search (`witness.common_point`; for a pole unit every parameter
      nonzero, as the `_nonzero` term witness, R5): `pol_dom_<tag>` (the point is in Dom_ref and Dom_fresh, by
      norm_num, `witness.conj_obligation`) and `pol_eq_<tag>` (`∀ p, (p = point) → (Body_fresh ↔ Body_ref)`, by
      `structure.body_iff_proof`, the EQ battery). Both proved: MISMATCH polarity; the record has `obligations`,
      `polarity_point` and a witness of role `P` (`on: polarity`). Otherwise (no point, or one not proved):
      UNDECIDED, `next: located reads`, the detail saying which. Nothing else is planned for such a unit (as before:
      no incA / incB / eqA, no σ, so no BINDER-ORDER).
    Why this is a MISMATCH in PREREG-S's sense (section 7: "F does not imply R pointwise, shown by a witness accepted
    by Lean"): at the point both domains hold and B_fresh ↔ B_ref, so one literal is ¬ B and the other B there, for
    every reading of the predicate; the pointwise condition fails at a Lean-accepted point, as for a wT / wA witness.
5.2 `witness.py:677-683` (`common_point`): new keyword `nonzero` (default False: the mixed route is unchanged).
5.3 `score.py:332-342` (`source_of`): a polarity MISMATCH is `(a)+(b)` (a witness point, pol_dom, and an EQ-battery
    obligation, pol_eq), no longer `(a)`; every other label keeps its source.
5.4 `score.py:22-24`, `score.py:52-53`: `POPMAP` is `fresh-writer/harness/controls-v3c/population_map.json`, the
    comparator's (byte-identical to v3b's, `POPMAP_SHA256` c40cd830...); `SCORING.md:10`, `:60` say so.
5.5 `controls.py:1-11`, `controls.py:45-47`: `CTRL` is this tree's `controls-v4/` (the v4 control suite, 5.9; the
    Lean check of 5.8 in a subfolder), `PREV` arm S's `controls-v3c/` (read only), `PREV_NAME` empty (v3c already has the C4 names c4.py writes).
    `c3.py:3-5`, `:33`, `c4.py:1`, `:25`: `CTRL` likewise `controls-v4/`.
5.6 Copy-in source (OPEN 34 follow-up): `SCORING.md:142-173` ("Referee copy-in", steps 2-3): every file comes from the
    office's `state/clean/<id>/` (`review.json`, `manifest.json` -> public form `review.clean.json`, `audit.txt`);
    the clean worker's worktree route is dropped. Worked example: pilot 2's step E (w1463 codex, w1464 claude), with
    each source, destination and sha256. `referee_bundles.py:471-484` (`COPY_IN_SOURCE`): the printed copy-in step
    names `state/clean/<id>/` in every case.
5.7 Tests. `test_harness.py:663` (the u13 literal negation: MISMATCH polarity only with pol_*, else UNDECIDED),
    `:694` (the demo pairs: STRUCTURE_DIFFERS whatever Lean answers, no pol_* stated), `:708` (the certificate's
    obligations, texts and proofs), `:723` (both proved / one missing / no common point for a pole unit), `:748` (C3's
    N1 and N3 as v3c ran them: certificate planned, MISMATCH polarity with it), `:1043` (the entropy swap's
    un-negated form: MISMATCH polarity with pol_*). `test_scoring.py:428` (the copy-in step names state/clean/<id>/,
    never the worktree), `:447` (SCORING.md's copy-in text and the worked example's six sha256s, checked against the
    committed pilot-2 files), `:468` (POPMAP and its sha256 = v3b's bytes), `:476` (CTRL / PREV), `:496`
    (`source_of`).
5.8 Real Lean: `controls-v4/c3-polarity-check/` (README.md there). C3 (arm S's v3c statements) at N and 2N: N1 and
    N3 are MISMATCH polarity, each with `pol_dom` and `pol_eq` proved. There is no outcome or direction change
    against the revision-9 signing run of the same statements. Against arm S's `controls-v3c` (which predates
    revision 9) the one change is L1 LAM-CONVENTION -> LC-PROVED, revision 9's LC split. The demo pairs are
    STRUCTURE_DIFFERS in Lean, and the literal-negation control is MISMATCH polarity with its certificate.
5.9 The v4 control suite: `controls-v4/` (README.md, EXPECTED.md written before the runs, COMPARE.md, and
    CROSSCHECK.md from the new `controls-v4/crosscheck.py`). C1-C5 and D1 ran at N and 2N on v3c's inputs, byte for
    byte. Every expected label was obtained, with 0 HARNESS_ERROR. Against v3c the one change is C3 L1
    LAM-CONVENTION -> LC-PROVED (revision 9's LC split), and against the revision-9 signing run there are 0 changes.
    N1 and N3 keep MISMATCH polarity, with their certificates proved. `tests/test_seeded_referee_harness.py` checks
    the folder's SHA256SUMS and that its population map is v3c's.

## 6. The seeded-referee brief for the bundles

6.1 `referee_bundles.py:84-87` (`SEEDED_PROMPT`, `SEEDED_PROMPT_SHA256` 6839c539...), `referee_bundles.py:205-222`
    (`seeded_prompt`, `brief_prompt`), `referee_bundles.py:400-403` (`build`), `:519`, `:530` (`write_bundles`),
    `:563`, `:579` (`main`, `--arm-s`): `--bundle` makes its briefs from this study's brief,
    `seeded-referee/referee-prompt.md` (arm S's brief plus the `site` field), refused unless its sha256 is
    6839c5396cacd1d87cd9002fee5e2da57ac81630a5bf7bd5e93ab15e0a11f516, the one PREREG section 11 fixes. Arm S's
    brief (`PROMPT_OUT`, checked against what `--prompt` writes, as before) is used only with `--arm-s`, to re-run
    arm S's own records. Docstring `referee_bundles.py:3-11`.
6.2 Tests. `test_scoring.py:549` (the briefs are the seeded brief by default and arm S's with `arm_s`),
    `:578` (a seeded brief with another sha256 is refused).
