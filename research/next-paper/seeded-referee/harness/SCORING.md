# Scoring a run of P2 arm S: layout, formats, commands

2026-12-15. Two scripts and their tests, all under `harness/`, so the harness tree sha pins them (PREREG-S section
15): `score.py` (the scoring script, sections 11, 12, 14 and the referee scoring of section 10) and
`referee_bundles.py` (the referee brief and the referee bundles, section 10); `test_scoring.py` tests both. Neither
script writes inside `harness/` (both refuse); scored-run outputs live under `fresh-writer/runs/<run>/`.

**This copy (`seeded-referee/harness/`, see `PROVENANCE.md` and `CHANGES.md`).** The text below is arm S's, with
the changes `CHANGES.md` lists. Here the run folder is `research/next-paper/seeded-referee/runs/<run>/`. The
population (`population.txt`), the population map (`harness/controls-v3c/population_map.json`), the reference data
(`harness/data/`), `select_pilot.py` and arm S's referee brief (`referee-prompt.md`) are read from the frozen
`research/next-paper/fresh-writer/` tree, read only: neither script writes anywhere under it (both refuse), so
`referee_bundles.py --prompt` needs `--out`.

## The run folder: `research/next-paper/fresh-writer/runs/<run>/`

`<run>` is one scored phase: `pilot`, or the full run (`full`), or a second writer's run. A phase has one or more
writer runs (at most 25 units each, PREREG-S section 4), each staged by its own stager call, so their ids all start
at `w01`: an id names a unit only together with its writer run (OPEN 28). Committed (`git add -f`, `research/` is
gitignored):

```
runs/<run>/
  writer/<name>/                 one writer run; <name> is neutral and not an ordinary word (e.g. p1, f1 .. f5):
    stage-manifest.json          the stager's --map file, copied in after the writer run (never seen by the writer)
    statements.json              the writer's output (/work/statements.json of the clean room)
    statements.clean.json        the writer run's clean-room manifest (engine, model, effort, codex version, ...)
    statements.audit.txt         optional: `office audit <id>` (its first line is reported)
    equiv.json                   harness/equiv.py --statements statements.json --ids stage-manifest.json
    equiv_2N.json                optional: the same at 2N heartbeats (label changes are reported)
    equiv-errors.json            optional: equiv.py --errors (the Lean errors of ELAB_FAIL units)
  reads.json                     the located reads (section 7 (d)) and the atoms (section 9), before any referee run
  bundles.json                   the bundle manifest (referee_bundles.py --bundle)
  bundle-map.json                the map: bundle id, file id -> writer run, writer id, unit keys
  briefs/<bundle id>.md          each bundle's referee brief (the --task-file of its two referee runs)
  referees/<bundle id>/<rater>/  rater = codex (primary) or claude (second); <rater>-rerun/ for the one rerun
    review.json                  the referee's /work/review.json
    review.clean.json            its clean-room manifest, public form (or review.json.clean.json, the save-as name:
                                 score.py reads either; both present with different bytes is a HARNESS_ERROR)
    review.audit.txt             optional: `office audit <id>`
  score.json, score.md           the score report (score.py)
```

The key of section 7 ("committed before any referee run") is the first `score.json` / `score.md`, written before
any `referees/` folder exists (equiv outputs plus `reads.json`); the second score run, after the referee runs, adds
the referee side. Not committed: the writer's staged folder (`common/`, `tasks.md`, `schema.md`; the stager refuses to put it in the
repository) and the staged referee bundles. Both are rebuilt byte for byte from what is committed: the stager from the
manifest's unit keys, the bundles by `referee_bundles.py --bundle`. `bundles.json` records the staged folder's
listing sha and the sha of every staged bundle file.

## Formats

**Stage manifest** (stager): `{"ids": {id: unit key}, "duplicates": {id: [unit keys]}, "input_sha256": {id: key}}`.
`ids[id]` is the first key of its group. `score.py` also takes a plain `{id: unit key}` map (a control's ids file).

**Units.** A unit is a unit key (`uid #ci`, the key of `harness/data/references.json`). An id's one statement is
scored against every unit key of its group (equiv.py), and every key gets: the statement, MISSING when the id's
statement is absent, not a string, empty or blank (OPEN 29), and each referee's verdict on the id's file. Each key
keeps its own equiv record. Stratum and cluster come from `population.txt` through
`controls-v3c/population_map.json` (v4: byte-identical to v3b's; a folded copy has its row's stratum and
cluster). With the 108 row keys staged, every group has one key.

**reads.json** (the located reads, written before any referee run): `{"units": {unit key: {...}}}` (or the inner
object alone). Per key, any of: `label` (the agreed read label of a unit routed to the reads: MATCH, MISMATCH,
OS-PROVED, OS-FALSE, LC-PROVED, LC-FALSE, AMBIGUOUS, OUR_BUG, `score.READ_LABELS`, each only on the routes Labels
below allows; OUR_BUG also on any unit), `direction` (for a read MISMATCH), `atom_a`,
`atom_b` (each reader's atom, one of H D Q O C N K X, for every MISMATCH and OS-FALSE), `replicated` (true for an H
atom whose added hypothesis is `0 < lam` on a range containing nu = 0), `note`. The readers' own files stay
separate; this file is what the scorer reads.

**Labels.** From equiv (`outcome`), then: HARNESS_ERROR also when the record shows `rnf` not proved, `os_prove` and
`os_refute` both proved, or an inclusion / eqA proved with an accepted witness against it (a second look at
equiv's own rule). Revision 9 (PREREG-S section 7): equiv's LAM-CONVENTION is split by Lean into LC-PROVED
(faithful), LC-FALSE (an error, with its refuting point `lc_witness`) and LC-UNDECIDED (a route); an older record's
LAM-CONVENTION stays what it was (unscored, not routed). A unit with outcome STRUCTURE_DIFFERS, UNDECIDED,
OS-UNDECIDED or LC-UNDECIDED (`score.ROUTES`) is routed to the reads: label PENDING_READS until `reads.json` gives
one. A read OS-PROVED / OS-FALSE becomes `OS-PROVED (read)` / `OS-FALSE
(read)`, and a read LC-PROVED / LC-FALSE becomes `LC-PROVED (read)` / `LC-FALSE (read)`: read, not proved, so
unscored (not in n, k or the LC share), unscored for the referees, and still routed in stop rule (d). Two routes
restrict their reads (`score.NARROW_READS`, revision 9, A''): an OS-UNDECIDED unit is read only as OS-PROVED,
OS-FALSE, AMBIGUOUS or OUR_BUG, an LC-UNDECIDED unit only as LC-PROVED, LC-FALSE, AMBIGUOUS or OUR_BUG (any other
read label refused), and an LC-PROVED / LC-FALSE read is refused on every other route. An UNDECIDED record with a `mix_point` field is the narrowed quantifier branch (F universal, R
existential, no common point): its read label is reported apart, unscored on both sides.

**Writer side** (section 11): n = MATCH + BINDER-ORDER + OS-PROVED + LC-PROVED + MISMATCH + OS-FALSE + LC-FALSE
(`score.SCORED`), never a narrowed-branch unit; k = MISMATCH + OS-FALSE + LC-FALSE (`score.ERRORS`, printed as
`score.ERRORS_TEXT` in the zero-error rule and the rates line); n_skip = MISSING + ELAB_FAIL. HARNESS_ERROR is outside n and not in n_skip: printed
beside n, unit by unit with its obligations. Every rate, in all and per stratum, for k and for MISMATCH alone: k/n
with its exact two-sided 95% Clopper-Pearson interval (per unit), the cluster rate with the cluster-bootstrap interval
(per cluster, the headline), the worst case (k + n_skip) / (n + n_skip), and for k = 0 the one-sided bounds of
section 12 (units and clusters, and the rule of three). Also: MISMATCH by direction, the OVERSTRONG counts, the
routes, BINDER-ORDER with each permutation (scored as MATCH, counted beside it), the narrowed branch, ELAB_FAIL and
MISSING with their Lean errors, OUR_BUG, families (section 9), errors by position in the writer run, labels that
change at 2N, and EXTRA ids (in statements.json, never staged: logged, never scored). Revision 9: the LC-PROVED and
LC-FALSE counts in all and per stratum; `errors_without_lc`, the same error rate with LC-PROVED and LC-FALSE taken
out of n (a sensitivity, always printed); `lc_share` = LC-PROVED / n and `lc_share_over_third` (true when over 1/3);
`lam_convention` (the LC counts, the LC-UNDECIDED route count, the `LC-PROVED (read)` and `LC-FALSE (read)`
counts, each LC-FALSE unit's refuting lam and
`every_lc_false_lam_le_0`); and `normalizer`, the two miss counters side by side: `escapes` (no normalizer rewrote
the statement and the outcome is STRUCTURE_DIFFERS) and `uncertified` (rewritten, `F ↔ N(F)` not proved, decided on
the raw text), with their units.

**HARNESS_ERROR** (OPEN 26): (i) never scored, listed; (ii) `--control`: any HARNESS_ERROR "blocks signing"; (iii)
more than 2 over all the writer runs of the phase together: "NO PRIMARY NUMBER" printed in place of the in-all rates;
(iv) `rnf` not proved on a real run: reported as a tree-pin violation.

**Clopper-Pearson.** Bisection on the exact binomial tail in integers (no floating point, no scipy): each bound is a
dyadic rational within 2^-52 of the root, rounded outward. Tested against the closed forms for 0/n and n/n and
against scipy's beta.ppf for 3/10.

**Cluster bootstrap** (section 11, exactly): clusters that meet S sorted by id, scores = the mean outcome of their
units in S; B = 10000 replicates, draw i of replicate b = `int(sha256(SEED_B + "\n" + str(b) + "\n" + str(i)), 16)
mod m`, SEED_B = `P2 arm S cluster bootstrap, 2026-12-15`; replicate rates exact (integers over a common
denominator); the 250th and 9751st of the sorted replicates; all scores 0: [0, 1 - 0.05^(1/m)]; all 1:
[0.05^(1/m), 1].

**Referee side** (section 10), per rater, read only through the map: a catch = `mismatch` on a MISMATCH unit; a false
alarm = `mismatch` on MATCH, BINDER-ORDER, OS-PROVED or LC-PROVED (each also in its own column). S = the units of the bundles
the rater's valid runs reviewed; `unclear` and a missing verdict count as "not mismatch" in S and are shown in their
own columns. Catch rates in all, per stratum, per direction and per family; false-alarm rates over the faithful units
and over OS-PROVED alone. OS-FALSE and LC-FALSE are listed beside "caught by the prover"; the unscored labels
(OS-FALSE, LC-FALSE, the `(read)` labels, POLE-ONLY, LAM-CONVENTION, AMBIGUOUS, OUR_BUG, the narrowed branch, units
still pending reads; `score.REFEREE_UNSCORED`) in a table of their own. Agreement: raw and Cohen's kappa (exact) on mismatch vs the rest over the units both raters
gave a verdict, and raw agreement per cluster. A rater run is FAILED when its manifest (`review.clean.json`, else
`review.json.clean.json`) is missing or
shows another engine, model or effort than section 10's (codex: gpt-6.3-astra, high; claude: claude-opus-5-5, high)
or another brief sha256 than the bundle's; then `<rater>-rerun/` is used if valid, else the bundle is left out for
that rater. A run folder holding both manifest names with different bytes is a HARNESS_ERROR (OPEN 34): the scorer
does not choose; the run's verdicts are not used, nor its rerun's, the rater is left out of that bundle, and
`score.md`, the stop-rule detail and the printout say HARNESS_ERROR. Keep one of the two files and score again.

## Referee copy-in (OPEN 34)

The clean room cannot commit a referee's output itself: its save-as step runs `git add` without `-f`, and the root
`.gitignore` lists `research/`, so that commit fails (the office then lists the clean worker as "failed"; this is
not a FAILED run in the sense of section 10: the manifest's `session_ok` says how the session went). Copying the
output in by hand is therefore the procedure, for every referee run:

1. `referee_bundles.py --bundle` prints, per bundle and rater, the spawn command with
   `--save-as <run>/referees/<bundle id>/<rater>/review.json` (a repository path; omitted if the run folder is
   outside the repository), then its save path and its copy-in step. Run each command as printed.
2. When the run ends, the office copies the clean room's output, its raw manifest and its audit to
   `state/clean/<id>/` (`<id>` the clean worker's id, the manifest's `worker` field): `review.json`, `manifest.json`
   (its `save_as` is the save path, its `output_sha256` the output's sha256) and `audit.txt`. That folder is the one
   source of the copy-in. (Its save-as commit fails, above; whatever the save-as step leaves elsewhere, e.g. a
   `<save path>.clean.json` in the clean worker's worktree, is not used: worktrees are removed, and `state/clean/<id>/`
   holds everything the copy-in needs.)
3. On the branch that holds the run folder, create `runs/<run>/referees/<bundle id>/<rater>/` (`<rater>-rerun/` for
   the one rerun) and copy in, from `state/clean/<id>/`:
   - `review.json`, byte for byte; check that its sha256 equals the manifest's `output_sha256`;
   - `review.clean.json`: the public form of `manifest.json`, built as the office's save-as builds it (prompt and
     owner dropped, team first, `files[].from` -> `local:<basename>`, `session_log` -> basename, the clean-room
     directory -> `<clean-room>/`, the home directory -> `~`); check that it holds no line with `/home/`. The raw
     manifest names local paths and never goes into the repository. (The scorer also reads the save-as name
     `review.json.clean.json`; keep one name only, never both with different bytes.)
   - optional: `review.audit.txt`, `audit.txt` with the same two path replacements.
   Where `cp` from the office state is refused, read the file and write it (then re-check the sha256).

   Worked example, pilot 2's step E (arm S, bundle r453239; the copy-in commit on main is "P2 arm S pilot 2: referee
   outputs copied in from the clean room (w1463 Codex, w1464 Claude), public-form manifests", made by worker w1465;
   `runs/pilot2/GO-NO-GO.md`, "Copy-in" and "Files"). Under `research/next-paper/fresh-writer/runs/pilot2/`:

   | source (office) | copied to | sha256 |
   |---|---|---|
   | `state/clean/w1463/review.json` | `referees/r453239/codex/review.json` | `9bb9f5799a24e9d6921e2020f66d01ead2430dba5a9e6a1928d8695705857487` (= w1463's `output_sha256`) |
   | `state/clean/w1463/manifest.json`, public form | `referees/r453239/codex/review.clean.json` | `4015ff343f1dd1b3d47d7325d50b4a92c32659882beeeb8b9749b4ad3caa35ea` |
   | `state/clean/w1463/audit.txt`, paths replaced | `referees/r453239/codex/review.audit.txt` | `2614fddfdfc69d15e23d55550ed61b5fabd732a790831478b33de3459046d840` |
   | `state/clean/w1464/review.json` | `referees/r453239/claude/review.json` | `94fce305b5678a995b9cabbce0e9b88826f00e5b48c23da84a75ac0895a18776` (= w1464's `output_sha256`) |
   | `state/clean/w1464/manifest.json`, public form | `referees/r453239/claude/review.clean.json` | `881fa5ebe78402139d0f87b8e61071470d517148e712406f71004006dd870929` |
   | `state/clean/w1464/audit.txt`, paths replaced | `referees/r453239/claude/review.audit.txt` | `0ae781eceecc796f9daff5745fc4649ef07ea7f14e1cf271ff3ef5831aaf1416` |

   Each manifest's `save_as` was `research/next-paper/fresh-writer/runs/pilot2/referees/r453239/<rater>/review.json`,
   the folder the files went to.
4. `git add -f runs/<run>/referees/<bundle id>/<rater>/` (`-f`: `research/` is gitignored) and commit, the message
   naming the clean worker id and the output sha256.
5. Score again (`score.py --run runs/<run> ...`): the referee table shows each run's engine, model, effort and brief
   sha; a missing manifest scores the run FAILED ("no clean-room manifest").

The writer runs' copy-in (`statements.json` and `statements.clean.json`, above) follows the same steps.

**Referee sensitivity rows.** Beside every referee rate (catches in all, per stratum, per direction and per family;
false alarms over the faithful units and over OS-PROVED), score.json has `"sensitivity_excl_unclear_missing"` next to
`"rate"`: the same rate with the unclear and missing units taken out of S. The numerator is unchanged (an unclear or
missing verdict is never a catch or a false alarm); the denominator is S - unclear - missing
(`dropped_unclear_missing` gives the difference). Same treatment as the primary rate (`rate`: exact Fraction,
Clopper-Pearson per unit, cluster bootstrap over the clusters left). A reduced S of 0 gets `"no_rate"` and no
division. score.md prints it on the line under each rate, labelled "excluding unclear+missing (sensitivity)". The
primary number stays the one with unclear and missing in S; the sensitivity row only shows how much folding them in
as "not flagged" lowers both the catch rate and the false-alarm rate (e.g. catches 6/10 primary, 6/7 sensitivity with
2 unclear and 1 missing).

**Bundle map** (`bundle-map.json`, `score.MAP_FORMAT`):

```json
{"format": "P2 arm S referee bundle map, v1", "seed": "P2 arm S referee bundles, 2026-12-15",
 "builder_sha256": "...",
 "bundles": {"r123456": {"brief_sha256": "...",
                         "files": {"s654321": {"run": "f1", "writer_id": "w03", "unit_keys": ["..."], "order": 0}}}}}
```

`order` is the file's place in the shuffled order of the phase. `review.json`'s `tag` is the file id.

**Bundle manifest** (`bundles.json`): format, seed, size limit, the sha256 of `referee_bundles.py`, `score.py`,
10.ii's `build_10ii.py` and `referee-prompt.md`, the map's sha, every input sha (per writer run: its committed
files and its staged folder's listing), the ordering and bundling rules, each bundle (id, files, bytes, brief sha,
sha of every staged file) and the units not bundled with their labels.

**Score report**: `score.json` (every field above, every unit with its fresh text, reference text, label, source
(a)/(b)/(d), route, direction, atoms, witnesses, OVERSTRONG proof, permutation, copies' group; the writer and
referee runs' manifest data) and `score.md` (the same, as tables).

## The referee brief and the bundles

- `referee_bundles.py --prompt` writes `fresh-writer/referee-prompt.md`: 10.ii's `prompt.md` (sha256 checked,
  `27d360c3...`) with section 10's diff (one line after line 7 naming `common/functions.md`, revision 9, A''; lines
  11-13 and 18-23; the diff is a constant of the script, and a test
  checks it equals the block in PREREG-S section 10). It refuses unless the input's match-rule paragraph, unwrapped and
  without its `**Match rule** (both parts, and the verdict). ` head, is `build_10ii.MATCH_RULE`, whose sha256 is
  section 10's `8671ad85...` (computed over the one-line rule, as 10.ii's `key.json` `design.match_rule_sha256`), and
  unless the output's paragraph is byte-identical to the input's. The output keeps `{N}` (the count, filled per
  bundle) and 10.ii's 29-row table (replaced per bundle).
- `--bundle`: units are ordered by `sha256(SEED_R + "\n" + <writer run> + "/" + <writer id>)`, SEED_R = `P2 arm S
  referee bundles, 2026-12-15` (no `random`), and cut in that order into bundles of at most 300,000 bytes (every
  staged byte plus the brief). Bundled: every id with an elaborated statement and a reference, i.e. every label of
  section 10's list, and the units routed to the reads (their final label is always on that list). Not bundled
  (listed in `bundles.json`): MISSING, ELAB_FAIL, HARNESS_ERROR, NO_REFERENCE, a FAILED writer run's units. One
  statement file per id (a duplicate group's keys all in the map). Staged at `<out>/<bundle id>/`: `common/` (the
  writer's library and two excerpts, and `common/functions.md` when the writer's stage holds it, revision 9, A''; all
  checked against the stager's plan; the writer runs of one `--bundle` call must all have it or all lack it, else
  refused; the spec of each bundled id renamed
  `common/specs/<file id>.json`) and `bundles/x/statements/<file id>.lean` (`build_10ii.render`, imported).
- File ids `s` + 6 digits, bundle ids `r` + 6 digits, from sha256 of SEED_R with the unit's run and writer id (or
  the bundle's file ids); they match neither `stage_10ii.BUNDLE_ID` nor `stage_run.BUNDLE_ID`.
- The scan refuses on any hit in any staged path or byte or the brief: 10.ii's tokens and bundle ids, the harness
  labels, writer ids (`w01` ...), the writer run names, ids of other bundles; and, outside the fresh statement and the
  parts `render` derives from it, the stager's WRITER_FORBIDDEN (`0 < lam`, the template shapes, ...) and every store
  and reference statement. The fresh statement itself is exempt from those two lists only: it is what the referee must
  read, and a writer who repeats the template or a store text is exactly what the arm measures.
- With all 108 population units and C1's statements (the store texts) as fresh text, the builder made 3 bundles (44,
  32, 32 units; 258,940, 297,878 and 170,349 bytes) and the scan passed (scratch run `/tmp/w1438-full.py`, not
  committed). PREREG-S section 10 (g) gives the measured count, 3 bundles (`tools/bundle_sizes.py`, the full run's 5
  writer runs: 50, 39 and 19 units).

## Commands

```
# once, before signature (its sha256 goes in PREREG-S section 15)
uv run python research/next-paper/seeded-referee/harness/referee_bundles.py --prompt --out <file outside fresh-writer/>

# after each writer run <name> of phase <run> (staged at /tmp/fw/<name>, manifest /tmp/fw/<name>.ids.json):
#   copy the manifest, statements.json and the run's .clean.json into runs/<run>/writer/<name>/, then
uv run python research/next-paper/seeded-referee/harness/equiv.py --statements runs/<run>/writer/<name>/statements.json \
    --ids runs/<run>/writer/<name>/stage-manifest.json --out runs/<run>/writer/<name>/equiv.json \
    --errors runs/<run>/writer/<name>/equiv-errors.json

# the writer side and the key (reads.json committed first): no referee data yet
uv run python research/next-paper/seeded-referee/harness/score.py --run runs/<run> --phase pilot|full

# the referee bundles (prints the two `office spawn --clean` commands per bundle; runs nothing)
uv run python research/next-paper/seeded-referee/harness/referee_bundles.py --bundle --run runs/<run> \
    --stage <name>=/tmp/fw/<name> [--stage ...] --out /tmp/rb/<neutral>

# after the referee runs, copied in (review.json + review.clean.json under referees/<bundle id>/<rater>/, git add -f;
# see "Referee copy-in")
uv run python research/next-paper/seeded-referee/harness/score.py --run runs/<run> --phase pilot|full

# a control output as a run (no writer manifest; HARNESS_ERROR blocks signing)
uv run python research/next-paper/seeded-referee/harness/score.py --run /tmp/<c> --control

uv run pytest -q research/next-paper/seeded-referee/harness/test_scoring.py
```

Paths `runs/...` above are under `research/next-paper/seeded-referee/` (in this copy). The writer brief
(`research/next-paper/fresh-writer/writer-prompt.md`) is not read by either script.

## Choices made where PREREG-S or the brief left room (for the team)

1. Order key: `<writer run>/<writer id>`, not the writer id alone: ids restart at `w01` in every writer run, so the
   id alone gives ties across runs (OPEN 28). Section 10 (a) now states this SEED_R-keyed order, in place of "in run
   order (section 4)"; the builder cuts the bundles in it.
2. Units routed to the reads (STRUCTURE_DIFFERS, UNDECIDED, OS-UNDECIDED, LC-UNDECIDED since revision 9, the narrowed
   branch) are bundled: section
   10 bundles every elaborated statement with a reference and lists the narrowed branch's read labels with each
   referee's verdict, which needs them reviewed. The task brief had UNDECIDED among the unbundled labels.
3. The stager's WRITER_FORBIDDEN and the store/reference texts are not looked for inside the fresh statement itself
   (see the scan above).
4. A read OVERSTRONG label is `(read)` on every route, not only OS-UNDECIDED (section 7 states it for OS-UNDECIDED).
   Only OS-* stays allowed off its route (on STRUCTURE_DIFFERS and UNDECIDED); a read LC-PROVED / LC-FALSE is refused
   on every route but LC-UNDECIDED (revision 9, A'').
5. A referee run whose manifest names another brief sha than its bundle's is FAILED (section 10 names engine, model
   and effort only).
6. In the referee rates, `unclear` and missing verdicts are in S (not caught / not flagged) and shown in their own
   columns; each rate also has a sensitivity row without them (above).
7. A duplicate group is one statement file (section 10 says "one statement file per unit"); every key gets its
   verdict. A file is bundled if any key of its group is bundleable.
8. Each bundle is staged in a folder named by its bundle id; the clean room shows that host path in the session
   prompt. The id is opaque.
9. Section 12's "more than half of the pilot's units get their label from (d)" counts the units routed to the reads
   (pending or read) plus AMBIGUOUS and OUR_BUG, over the staged units. The rule "pilot units count in the full run
   only if no text changes" is printed as not checked.
10. The phase folder's name is not scanned for in the bundles (only writer run names): a common word such as `full`
    or `pilot` could occur in ordinary text.
