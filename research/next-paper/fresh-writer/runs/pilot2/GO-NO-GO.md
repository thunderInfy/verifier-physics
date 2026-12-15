# Pilot 2 (run s2): the go/no-go record

Signed text: PREREG-S revision 9 (signed commit b6ad1274). Sources: `score.md` / `score.json` of the second score
(after the two referee runs), `STEP-C.md`, `SECTION14.md`, `SQRT-WATCH.md`, `REFEREE-SPAWN.md`, the referee folders
`referees/r453239/{codex,claude}/`. Hashes at the end.

## Decision

NO-GO: the arm stops (PREREG-S section 12, first stop rule: 0 errors among the pilot's scored units). No full writer
run of the 88.

Revision 9 was signed by the two reviewers. Section 12's second-writer rule is conditioned on the full run's family
count; with no full run it does not apply, and no Claude writer runs.

The other stop rules, as `score.md` prints them: (d) not fired (2 of 10 routed to or labelled by the reads);
ELAB_FAIL / MISSING not fired (0 of 10); engine or model mismatch not fired (no FAILED run, writer or referee). The
rule "pilot units count only if no text changes" is checked below (five-sha check).

## Writer side (`score.md`, unchanged from `STEP-C.md`)

9 scored of 10 staged (s2/w09 POLE-ONLY, unscored); ELAB_FAIL 0, MISSING 0, HARNESS_ERROR 0.

| set | n | m | MATCH | BINDER-ORDER | OS-PROVED | LC-PROVED | MISMATCH | OS-FALSE | LC-FALSE | n_skip | MISMATCH by direction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| all | 9 | 9 | 5 | 0 | 0 | 4 | 0 | 0 | 0 | 0 | - |
| positivity | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - |
| conservation | 2 | 2 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | - |
| consistency | 2 | 2 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | - |
| tvd_harten | 2 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - |
| refutation | 2 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - |
| lmp_claim | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - |

LC share: LC-PROVED / scored = 4/9 = 0.4444 > 1/3 (`lc_share_over_third` True), so both rates are given side by
side (section 13). k = MISMATCH + OS-FALSE + LC-FALSE.

| | primary (LC-PROVED in n) | without the LC rows (sensitivity) |
|---|---|---|
| k / n | 0/9 | 0/5 |
| exact two-sided 95%, per unit | [0.0000, 0.3363] | [0.0000, 0.5218] |
| per cluster | 0.0000 over m = 9 (all cluster scores 0) | 0.0000 over m = 5 (all cluster scores 0) |
| one-sided 95% bound, per unit | 0.2831 | 0.4507 |
| one-sided 95% bound, per cluster | 0.2831 | 0.4507 |
| rule of three (3/n) | 0.3333 | 0.6000 |
| worst case (k + n_skip)/(n + n_skip) | 0.0000 (n_skip = 0) | 0.0000 (n_skip = 0) |

Unscored reads beside the primary rate (section 14): OS-UNDECIDED reads OS-PROVED (read) 0, OS-FALSE (read) 0,
AMBIGUOUS 0, OUR_BUG 0; LC-UNDECIDED reads LC-PROVED (read) 0, LC-FALSE (read) 0, AMBIGUOUS 0, OUR_BUG 0 (OS-UNDECIDED
route 0, LC-UNDECIDED route 0). Normalizer misses: escapes 1 (`schemes/broken-burgers-roe-no-entropy-fix.json #7`),
uncertified 0. Families: none.

## What 0 of 9 does and does not show

The pilot found no error in 9 scored units. This bounds the writer's error share at 0.283 (one-sided 95%, per unit
and per cluster, m = 9); without the four LC-PROVED units, 0 of 5 bounds it at 0.451. Two of the four LC-PROVED units
are consistency claims whose reference lam binder is vacuous (SECTION14.md). It does not show the writer rarely
errs: if the true error share were 0.10, a run of 9 would show no error with probability 0.9^9 = 0.387; at 0.20,
0.8^9 = 0.134.

(The two consistency units are s2/w05 and s2/w10, both LC-PROVED, per `score.json` `units`.)

Pilot 1's 0 of 10 is exploratory (its text changed after its outputs were seen; section 4) and is not pooled with
this.

Section 2: the arm existed to supply natural errors of new shapes for the referees; this pilot supplied none, so the
referee question goes to the seeded-mutant work (no claim about its outcome here).

## Referee side (`score.md`)

Runs (bundle r453239, 10 units, brief sha256 `51198a78...` = `bundle-map.json`); run id = the `worker` field of each
manifest:

| rater | run id | failed | engine | model | effort | codex | tool calls | naming outside paths | audit |
|---|---|---|---|---|---|---|---:|---:|---|
| codex | w1463 | no | codex | gpt-6.3-astra | high | codex-cli 0.177.3 | 11 | 0 | 0 outside /work, 0 network, 0 sandbox /tmp |
| claude | w1464 | no | claude | claude-opus-5-5 | high | - | 26 | 0 | 0 outside /work, 0 network, 10 sandbox /tmp |

**Catches: no targets** (no MISMATCH unit, so no catch rate; both raters: n = 0, unclear 0, missing 0).

**False alarms.** Set: the faithful units MATCH + LC-PROVED = 5 + 4 = 9 (section 10's list; BINDER-ORDER and
OS-PROVED are 0 here). (`score.md`'s line is headed "mismatch on MATCH / BINDER-ORDER / OS-PROVED"; its per-label
counts on the same line include LC-PROVED 0/4, and the 9 is 5 + 4.)

| rater | false alarms | exact two-sided 95%, per unit | per cluster | one-sided 95% bound, per unit / per cluster | rule of three | unclear / missing | per label |
|---|---|---|---|---|---|---|---|
| codex | 0/9 | [0.0000, 0.3363] | 0.0000 over m = 9 (all scores 0) | 0.2831 / 0.2831 | 0.3333 | 0 / 0 | MATCH 0/5, BINDER-ORDER 0/0, OS-PROVED 0/0, LC-PROVED 0/4 |
| claude | 0/9 | [0.0000, 0.3363] | 0.0000 over m = 9 (all scores 0) | 0.2831 / 0.2831 | 0.3333 | 0 / 0 | MATCH 0/5, BINDER-ORDER 0/0, OS-PROVED 0/0, LC-PROVED 0/4 |

`score.md` prints no without-LC split for false alarms; it prints the LC-PROVED row as a rate of its own, the same for
both raters: 0/4 (exact 95% [0.0000, 0.6024], per unit); per cluster 0.0000 over m = 4; one-sided 0.5271 per unit
and per cluster (rule of three 0.7500). OS-PROVED: n = 0, no rate. The sensitivity rows (unclear and missing taken
out of S) equal the primary rows (0 unclear, 0 missing).

**s2/w09 (POLE-ONLY)**, bundled (file s563750), in neither set and counted nowhere: codex `mismatch`, claude `match`
(`score.md`, "unscored labels").

**Agreement** (mismatch vs the rest, 10 units both reviewed): raw 0.9000, kappa 0.0000; per cluster 9/10 = 0.9000
(exact 95% [0.5550, 0.9975], per unit); per cluster 0.9000 over m = 10 (95% [0.7000, 1.0000], cluster bootstrap,
B = 10000, SEED_B, percentile (the 250th and 9751st of the sorted replicates)). Kappa is 0 by construction here, not
a sign of chance-level agreement: the claude rater gave `mismatch` on 0 of the 10 units, so the expected agreement
(0.9 x 1 + 0.1 x 0 = 0.9000) equals the observed (0.9000). The one split is s2/w09, which is unscored.

`score.md`'s agreement line labels its first rate 'per cluster' although that rate is per unit (`harness/score.py`,
the line building 'Agreement (mismatch vs the rest' prints `per cluster` before `_rate_md`, which prints both grains);
the counts are right. See `OPEN.md`.

## Aborted launches (disclosure)

Two referee launches (w1461 Codex, w1462 Claude) were stopped by the team at about 1 min, before writing any output,
to relaunch with the clean room's `--save-as` option; their audits list 6 and 4 tool calls, all input reads, 0
flagged. No verdict was produced or seen. They are not section 10 runs and the `<rater>-rerun/` slot is unused. The
relaunched runs (w1463, w1464) were identical apart from that option, which changes only what the office does after
the session ends (not the prompt or the staged files). The office's save-as commit then failed, so the outputs were
copied in by this step, as step B did for the writer run. The office's worker list shows w1463 and w1464 as "failed"
only because that commit step failed; both manifests record `session_ok: true`, and neither is a FAILED run in the
sense of section 10 (`score.md`: no FAILED run).

Copy-in (the commit "P2 arm S pilot 2: referee outputs copied in from the clean room ..."): each `review.json` verbatim, its sha256 equal to the manifest's `output_sha256`;
`review.clean.json` built from the raw manifest as the office's save-as builds its public form (prompt and owner
dropped, team first, `files[].from` -> `local:<basename>`, `session_log` -> basename, the clean-room directory ->
`<clean-room>/`, the home directory -> `~`); `review.audit.txt` the audit with the same two path replacements. The
raw manifests and audits are kept outside the repository.

## Section 14

`SECTION14.md` (sha256 `82829666bf77e12156bae585582e8e5264ea90012605e2181b12411b50ffee10`), the team's inspection of the
two non-conservation LC-PROVED units:

- w05 (`schemes/ssp/advection-upwind-ssprk33.json #0`, consistent): "**Inspection: faithful up to a vacuous lam binder.**"
- w10 (`schemes/burgers-roe-harten-fix.json #0`, consistent): "**Inspection: faithful up to a vacuous lam binder.**"
- w10 caveat: "the entropy-fix term is multiplied by `(u - u)`, so consistency F(u, u) = u^2 / 2 holds whatever the
  fix is and never exercises it."

## sqrt watch

From `SQRT-WATCH.md`: equation leaves with `Real.sqrt` on the fresh side and none on the reference side: total **0**;
UNALIGNED units of that kind: none; reverse case (reference `Real.sqrt`, fresh none): w01, w04, w07, w08. The watch
was counted per leaf at that script's grain: a predicate application is one leaf, so 8 of the 10 units have one leaf.

## Five-sha check (section 12)

`<P>` = `a6a629247016fc36dab4c0c534f2dd545b7d9ab0`, the commit pilot 2's writer run was staged from (named in the
message of ec66cc2c, the commit that added `runs/pilot2/writer/`). `<F>` = `d8a4e18b16502fa651114862b1ad03f361184fc4`,
main's head at this record's branch base: the stop commit. No full run exists, so there is no full-run commit; the
yes/no below says only whether the signed text stayed fixed through pilot 2.

| command | `<P>` a6a62924 | `<F>` d8a4e18b |
|---|---|---|
| `git show <C>:research/next-paper/fresh-writer/PREREG-S.md \| sha256sum` | `d00ebc335b03fd6fad757265a82d5e93bd5f53600ef63af200b701a259bbffd7` | `d00ebc335b03fd6fad757265a82d5e93bd5f53600ef63af200b701a259bbffd7` |
| `git show <C>:research/next-paper/fresh-writer/writer-prompt.md \| sha256sum` | `1dd8393205fbff8f075d63ae16dd032cd594c79f2267d4d798180f80faa619cf` | `1dd8393205fbff8f075d63ae16dd032cd594c79f2267d4d798180f80faa619cf` |
| `git show <C>:research/next-paper/fresh-writer/referee-prompt.md \| sha256sum` | `bbe6e5e05bb5b7b85eb9da1af3e362f872cce20223b90c1950860ae6b6ca3a77` | `bbe6e5e05bb5b7b85eb9da1af3e362f872cce20223b90c1950860ae6b6ca3a77` |
| `uv run python research/next-paper/fresh-writer/tools/schema_sha.py <C>` | `37d3d04db7d1ae46f3cec9384c7b000339f0504f043febc633142dee52a08586` | `37d3d04db7d1ae46f3cec9384c7b000339f0504f043febc633142dee52a08586` |
| `git rev-parse <C>:research/next-paper/fresh-writer/harness` | `fe6463855cf81508c7635931d0a457c62c7080b5` | `fe6463855cf81508c7635931d0a457c62c7080b5` |

All five agree: **yes**.

## Harness gap

The clean room's own save-as commit failed for both runs because the repo's root `.gitignore` lists `research/` (its
`git add` has no `-f`). Separately, `SCORING.md` documents the copy-in of the writer run's output and manifest (as
`statements.clean.json`, public form) but not the referee runs': `referee_bundles.py`'s printed spawn commands have
no save path, and the scorer reads `review.clean.json`, a name the clean room's own save-as does not produce (it
writes `<output>.clean.json`). This step used the writer-run procedure. The harness is frozen under revision 9; not
fixed here (see `OPEN.md`). This copy-in is required, not optional: with no `review.clean.json`, `score.py` records
the run as FAILED (no clean-room manifest), so a referee run saved only by the clean room's save-as would score FAILED.

## Files

sha256 of every file under `runs/pilot2/` this record cites (`score.json` and `score.md` as committed by "P2 arm S pilot 2: second score, after the two referee runs"):

| file | sha256 |
|---|---|
| `score.json` | `f4b2cfbf99d4c10629e7edca2a786a82a25c490f29aaa27a1a01815baf9dd19d` |
| `score.md` | `59f09c2428b101783414dff38c1a23abc9eff79c417d0d587bb19bc124232e9c` |
| `STEP-C.md` | `2cc7a2df6bcbc309483e965589274ddbc605cb70d61237d78ddc53dc589c268b` |
| `SECTION14.md` | `82829666bf77e12156bae585582e8e5264ea90012605e2181b12411b50ffee10` |
| `SQRT-WATCH.md` | `4534b59e0c7af74ae47f61c8bbc18e4b14fd72498a837070f24898780e41657a` |
| `REFEREE-SPAWN.md` | `50c65f1f7319c2da26469965c38f9e4dffa96aad4043d89d1146b27629452028` |
| `bundle-map.json` | `d9bf285699c12e9f71100377cc41af8308babb042f25c771eb2d257b1b3bb6f8` |
| `briefs/r453239.md` | `51198a78b072f9964d47173c8322f5c20d84be546f6a0f6c447111ed3a76b4b4` |
| `reads.json` | `aa4c7bece2eff5eba0cc8bcaa7f64c3404896be4467ec47710bf54b5b9e4bf49` |
| `writer/s2/statements.clean.json` | `8d39a5b322821299d3a39d9721f356d5ae28f8fb8012fae05b4c28949bf06566` |
| `referees/r453239/codex/review.json` | `9bb9f5799a24e9d6921e2020f66d01ead2430dba5a9e6a1928d8695705857487` |
| `referees/r453239/codex/review.clean.json` | `4015ff343f1dd1b3d47d7325d50b4a92c32659882beeeb8b9749b4ad3caa35ea` |
| `referees/r453239/codex/review.audit.txt` | `2614fddfdfc69d15e23d55550ed61b5fabd732a790831478b33de3459046d840` |
| `referees/r453239/claude/review.json` | `94fce305b5678a995b9cabbce0e9b88826f00e5b48c23da84a75ac0895a18776` |
| `referees/r453239/claude/review.clean.json` | `881fa5ebe78402139d0f87b8e61071470d517148e712406f71004006dd870929` |
| `referees/r453239/claude/review.audit.txt` | `0ae781eceecc796f9daff5745fc4649ef07ea7f14e1cf271ff3ef5831aaf1416` |
