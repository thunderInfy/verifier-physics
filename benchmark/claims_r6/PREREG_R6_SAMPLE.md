# Round 6: the sealed fresh sample (preregistration)

Written 2026-12-08, before the sample was drawn and before the round 6 reach build exists. This file is committed
on its own and not edited afterwards; any later change is a dated entry appended under "Appended entries".

## Why

Round 5 measured reach: how many in-domain documentation claims about time-stepper order our pipeline can actually
probe (benchmark/claims_r6/REACH_BASELINE.{md,json}, DESIGN_FAMILY_CLAIMS.md). Round 6 builds a better reach
layer. To show the build was not tuned to the repositories it is tested on, the test repositories are drawn now,
by a mechanical rule, from repositories no earlier round has used. Only the rule and the sha256 of the drawn list
are committed now. The list itself is committed after the reach build has merged, and anyone can then check that
it hashes to the committed value.

## The rule

The script is `benchmark/claims_r6/sample_r6.py`, sha256
`76c2d74bd15db228db0d8a482bd62a4c8709a7076d9d85ef308853b997e8df20`. Its docstring states the rule as S1 to S6;
in words:

1. **Source.** GitHub's repository search API, unauthenticated. The query is version 2 of
   `benchmark/artifact_harvest/source_list.py` (`QUERY`, imported by the script, not copied), with the same three
   pools: Python; Julia; C, C++ and Fortran pooled. Sorted by stars, descending; ties by full name. Pages of 100 are
   fetched in order, only as far as a pool needs, never past GitHub's 1000-result cap. A tie that spans a page
   boundary is still ordered by name: a repository is examined only once every result with at least its stars has
   been fetched. The C/C++/Fortran pool merges its three language queries in the same order. The time of the first
   search request (UTC) is recorded in the output. An HTTP error, a rate limit or an incomplete answer stops the run
   and nothing is written. We do not authenticate.
2. **Exclusion.** Every repository named in a committed file of an earlier round is out. The set is built by code
   from the tracked files under `benchmark/` (not `benchmark/claims_r6/` itself): values of `full_name` / `repo` /
   `repository` keys in JSON and JSONL files (this covers `source_list.json`, `source_list_v1.json`,
   `source_list_v2_unquoted.json`, `stepmap/population*.json` and the later per-repository records), numbered
   table rows of the form `| n | owner/name |` (as `claims_r5/REPOS.md`), any `github.com/<owner>/<name>` link,
   and per-repository directory names `<owner>__<name>`. Names are compared lower-cased. The set is committed as
   `benchmark/claims_r6/EXCLUDED_PRIOR.json` (sha256 `bd536d2905d2446547b0fa68ebec0f76347bb93db8f2a6ee6d896af0a93ee826`,
   247 names from 3220 files, each name with the files that mention it). The run rebuilds the set and stops if it
   differs from the committed file.
3. **Filters**, applied to each repository in rank order; the first failure decides and is recorded.
   - **F1**: not in the exclusion set; not a fork; not empty (`git ls-remote` gives a head for the default branch;
     that head is the recorded commit). The commit alone is then fetched (`git fetch --depth 1`).
   - **F2, documentation claim**: some prose documentation file at that commit matches `DOC_ORDER_RE`. Prose
     documentation files are tracked files named `README*` (any case, any depth; no extension or `.md`, `.rst`,
     `.txt`, `.tex`) and tracked `.md` / `.rst` / `.txt` / `.tex` files with a directory named `doc`, `docs` or
     `documentation` (any case) on their path. Source files and docstrings are not read. `DOC_ORDER_RE`
     (case-insensitive, over the whole file) matches an order word (`first` to `fifth`, or `2nd`, `3rd`, `4th`,
     ..., followed by `-order` or ` order`) within 80 characters, before or after, of a time word (`time`,
     `temporal`, `Runge`, `RK`, `integrat`, `step`, `explicit`, `implicit`, `IMEX`, `SSP`, each at the start of a
     word); or a named scheme token (`RK<digit>`, `SSPRK`, `Runge-Kutta`, `Heun`, `Adams-Bashforth`, `BDF`,
     `BDF<digit>`, `Crank-Nicolson`, `leapfrog`, `Verlet`, `IMEX`, `ARK<digit>`, `Rosenbrock`, `low-storage`). The
     exact pattern is in the script and in the output. "second-order accurate in space" alone does not match (a
     test checks this). Every matching file and line is recorded.
   - **F3, step map**: `benchmark/stepmap/population.py`'s rules find at least one step-map candidate, in any
     language, in scope or excluded by rule (compiled-only counts). `population.py` is imported, not edited. Its
     `main()` reads only the round 1 repositories, so the script calls its per-repository steps in the order
     `main()` calls them, in a child process with the network refused as `main()` refuses it, under Python 3.12 and
     the pinned Julia 1.13.4. A check before this commit reran that path on five round 1 clones and matched the
     committed `population.json` per-repository counts and tree sha256 exactly.
4. **Quota.** Per pool, repositories are taken in rank order until the quota pass all filters: Python 14, Julia 14,
   C/C++/Fortran 12 (40 in all). If a pool's results run out first, the output says the pool is short. Every
   examined repository is recorded, included or rejected with its filter and reason. Language is recorded, never
   filtered on.
5. **Pins per included repository**: full name, stars, primary language, pool, rank in pool, default branch, commit
   at query time, tree sha256 (population.py rule R1), the F2 file:line list and the F3 candidate counts.
6. **Output**: one canonical JSON file (sorted keys, indent 1, ASCII, newline at the end), written outside the git
   repository (the script refuses a path inside it). The script prints only its sha256 and the counts, never a
   repository name. `--verify` recomputes the sha256 and checks the canonical form. The run writes
   `/tmp/r6_sample/SAMPLE_R6.json` with clones under `/tmp/r6_clones`. `benchmark/claims_r6/SAMPLE_R6.sha256`
   holds `<sha256>  SAMPLE_R6.json`. The list is not given to the reach-build worker.

Other pins, recorded in the output: `population.py` sha256
`533fff765ef440a8433ee9b1e57c3a2aee54609908f0a9aaf0b15e514760176e`, `population_jl.jl`
`03479fc2501adecfdebab16b333c0d12dbaa65d6e7dd810046070f8948e34c56`, `source_list.py`
`3762979cac3ec847e41e3eb752628c0fad2b70c472da22fe8683bfa1de9c63fd`, `grep_rule.json`
`076b8365b0dbf0c1ca7e9eda14e96fe5807e48b85a9f0450afca418fbc825836`.

## Consumption and stop rule

Claim extraction comes later and is done by clean-room readers, as in round 5. It goes through the frozen list in
its frozen consumption order, which interleaves the pools: Python 1, Julia 1, C/C++/Fortran 1, Python 2, Julia 2,
and so on, skipping a pool once it has run out (the output lists this order as `consumption_order`). Extraction stops after
the repository at which the cumulative count of IN DOMAIN claims (as `benchmark/claims_r5/domain.py` classifies a
resolved claim, with the repository class from F3: in-scope if any candidate is in scope, else compiled-only)
first reaches 30. That repository is finished. If the list runs out first, we report the count reached.
Repositories after the stop point are not read.

## Measures (fixed now)

- **M1 (primary), REACH**: k of n in-domain claims reached on the fresh sample, with the same definition as
  REACH_BASELINE: a claim is reached when `run_r5.outcome_of` gives `reached = True`.
- **M2, COMPILED PRE-CHECK**: k of n compiled claims caught by the pre-check. A second reader in a clean room
  adjudicates after the run; the pre-check does not grade itself.
- **M3, REGRESSION**: after the build, the round 5 replay must reach at least as many claims as its REACH_BASELINE
  count (equal or better).

This run makes no verdict claims (no ACCEPTED or UNKNOWN rates).

## What the seal shows and what it does not

The committed hash shows the list was fixed before the reach build: a list chosen or edited later would not match
it. It does not show that nobody looked at the list. The list is kept outside the repository, under `/tmp` on the
machine that drew it, and is not given to the build worker. That is a procedure, not a proof. The rule is
mechanical, so anyone with the script could rerun it. GitHub's ranking moves with stars and new repositories,
though, so a later rerun can return a different list; the hash pins the list this run produced.

## Appended entries

- 2026-12-08, the run (once): query time 2026-12-08T08:20:25Z, finished 08:26:27Z (365 s, 5 search requests, unauthenticated, exit 0). SAMPLE_R6.json sha256 `0b8c92f066b96aa0ad76c1c2b38c6614862bfd41ccce076db639c7fe2654662b` (in SAMPLE_R6.sha256; --verify: canonical). Included: Python 14, Julia 14, C/C++/Fortran 12 (no pool short). Examined 124 (Python 49, Julia 36, C/C++/Fortran 39); rejected F1 31 (all in EXCLUDED_PRIOR.json; no fork, no empty), F2 49, F3 4. F3 class of the 40: in-scope 28, compiled-only 12. Pins in the output equal the ones above.

- 2026-12-08, correction, added after the sample run and before any claim extraction; the frozen list and its sha256
  do not depend on it.

  Items 1 and 2 CHANGE what the text above says. This is a correction, not a restatement. The reason: the measure
  must not be movable by the pipeline being measured. As written above, both the stop rule and the M1 denominator
  depend on resolution and on the compiled pre-check, which are parts of the round 6 build. A build that resolved
  fewer claims, or removed more of them, could then shrink the denominator and raise its own score.

  1. **Stop rule.** IN DOMAIN means READER-LEVEL in domain: the classification fixed at clean-room extraction and
     adjudication, as round 5's readers produced it, known before any pipeline step (resolution, the compiled
     pre-check, adapters). This replaces "as `benchmark/claims_r5/domain.py` classifies a resolved claim" in the
     consumption and stop rule above. There is no extra requirement that a numeric order be stated. Everything else
     in that rule (consumption order, stop at 30, the repository at which 30 is reached is finished, later
     repositories are not read) stands.
  2. **M1 is reported two ways, both fixed now.**
     - **M1a (primary)**: reached / all reader-in-domain claims. Claims removed by the compiled pre-check count as
       not reached, with reason 'compiled'. Neither the pre-check nor resolution can move this denominator.
     - **M1b**: reached / claims surviving the compiled pre-check. This is the figure comparable to REACH_BASELINE.
       Read from `benchmark/claims_r6/REACH_BASELINE.json` (`headline`): of the 23 round 5 claims in domain after
       adapter-stage resolution, 7 were reached in round 5 and 3 are removed by the pre-check, so 7 of the 20
       survivors were reached (measured), and 10 of the 20 would be reached under the replay (an upper bound by
       definition, not a measurement). The 23 is itself a post-resolution count (36 were in domain at queue time),
       so it is a pipeline-level population, which is why M1b and not M1a is the comparable figure.
     - Pins, since the text above names these files without a hash (they were not on the base this file was
       written from): `REACH_BASELINE.json` sha256
       `d7a53c7e87aade8a7149f53f6490725609ceef3f8fc173addc3206686c95253f`, `REACH_BASELINE.md` sha256
       `17a68c94dfa17500905ccde1139f18559a77b4555a7f8e51dae7c8fbf111c90d`.
     - M2 and M3 are unchanged. M3's baseline is the same pinned `REACH_BASELINE.json`.
     - **Consequence.** 12 of the 40 included repositories are compiled-only (the run entry above), so M1a partly
       measures the sample's language mix. The report therefore gives, each on its own line: M1a with its n; M1b
       with its own n (however many claims survive the pre-check, not 30); and the compiled share of
       reader-in-domain claims (k of n). A low M1a driven by compiled claims is not an adapter failure, and the
       report must make that readable at a glance.
  3. **Limits.** The source is GitHub search sorted by stars, descending, over query version 2, so the sample is of
     popular, well-known codes. Results generalise to those, not to the long tail of research codes. Also, a
     repository renamed since an earlier round is not caught by the exclusion, because names, not repository ids,
     are compared.
  4. **Seal.** The frozen list is held outside the repository on the machine that drew it, where a worker could in
     principle read it, and the reach-build instructions do not say where it is; the seal shows the list was fixed
     before the build, and it cannot show that nobody looked.

- 2026-12-08, addition: probe-ran measures and the M3 gate; added after the reach build and before any round 6
  adapter writer runs; the frozen list and its sha256 do not depend on it.

  Why. `run_r5.outcome_of` gives reached = True to an UNKNOWN whose cause is 'adapter construction failed': the
  adapter was built far enough to fail, and no step of the repository's code was probed. The round 6 probe-typed
  smoke (`benchmark/adapters_r6/smoke_r6.py`) moves those failures from probe time to smoke time, so a better
  pipeline can change the preregistered figures for reasons that have nothing to do with reach. The preregistered
  measures stay as they are; the measures below are reported beside them.

  1. **PROBE-RAN.** A claim is probe-ran reached iff `run_r5.outcome_of` gives reached = True AND its checker
     outcome came from a probe that ran. "The probe ran" is read from the stage B record of the claim's key: its
     `status` and, for a READY record, `result.verdict` and `result.cause`, looked up in the closed cause table
     `CAUSE_TABLE` of `benchmark/claims_r6/m3p_r5.py` (sha256
     `0bf8d3168807eee65e9f90e531300808e72feef7adc8fae47775119fcf9daad6`). Each row maps one cause class to probe
     ran yes or no, with a one-line reason and a column saying whether round 5's records contain it. The table
     covers every cause the harvest code called by `run_r5.probe_entry` can write (`benchmark/stepmap/harvest.py`
     lines 466-484 and 520-576, `benchmark/stepmap/harvest_r4.py` lines 199-219) and every status `outcome_of`
     knows. Yes: ACCEPTED; REJECTED (the probe ran and stopped on a raise in repository code, so the checker says
     the claim is wrong); AFFINE-BUT-INCONSISTENT (the probe completed and the checker cannot decide); and 'crash'
     or 'timeout' when the key's trace records a right-hand-side call. The harvest has no UNKNOWN for a probe that
     ran to the end on every pair: UNKNOWN comes from a timeout, a non-zero exit or missing output
     (`benchmark/stepmap/harvest.py`, header at line 371), or from a pair on which the map raises a non-probe
     exception or exhausts the probe's call budget (`physverify/stepmap/recognise.py` line 250, written at
     `harvest.py` lines 547-548), and both carry cause 'timeout' or 'crash'. A probe that runs to the end and cannot
     be decided is recorded as AFFINE-BUT-INCONSISTENT, so that is the inconclusive row. An UNKNOWN with no cause
     raises. NO: 'adapter construction failed'; 'crash' or 'timeout' with no trace or no recorded call (a timeout can be spent
     before the repository's step is called, in Julia precompilation or adapter construction); 'other' (a
     rejection whose raise site is outside repository code, so the raise may be in the adapter before any
     repository call); 'probe coverage' (a Trixi.jl relabelling that also covers construction failures); and the
     statuses `outcome_of` counts as reached without a probe (no fixed-dt entry, UNKNOWN (adapter), NOT RUN
     (environment), and an environment failure at run time). 'other' and 'probe coverage' are NO because the cause
     does not say whether a step of the repository's code ran, and we prefer an undercount to a silent overcount.
     The 'crash' and 'timeout' splits use the trace, not the record (a 'crash' or 'timeout' record given without
     its trace facts stops the count), and they undercount: a crash or timeout inside the repository's step before
     its first right-hand-side call, or a probe process that died or was stopped before writing its trace (no
     trace file, or an empty one), counts as no. A timed-out probe never leaves a recorded call (the trace is written only after collection completes:
     `harvest.py` line 493, `julia/run_probe.jl` lines 13-27), so in practice every timeout counts as no; this
     undercounts M3p. Round 5's records contain only the accepted, construction, not reached and compiled rows.
     Round 5's count under this table is unchanged, 3 of 23 (`benchmark/claims_r6/M3P_R5.json`, sha256
     `85543fa8c048b7f65a45ff9ceb8b1152670a746e9993ca796f4bd3d4f7b21a36`). The rule is closed-world: a record that
     matches no row stops the count. A cause that appears in a later round and is not in the table is an error. It
     is resolved by a new dated entry here that adds its row, never by a default. The 'other' row is a catch-all
     inside the harvest, so every record that maps to it is listed in `M3P_R5.{json,md}` (and in any round 6 report
     the script produces) by claim, key and raw cause, with the count on its own line (0 in round 5). A non-zero
     `other` count must be reviewed, and each such cause given its own row by a dated entry, before the next round
     starts.
  2. **Added measures.** Each is reported on its own line with its n, BESIDE the preregistered M1a, M1b and M3 and
     never instead of them:
     - **M1a-p** = probe-ran reached / all reader-in-domain claims (the M1a denominator).
     - **M1b-p** = probe-ran reached / claims surviving the compiled pre-check (the M1b denominator).
     - **M3p** = probe-ran reached on the round 5 claims after the round 6 pipeline: the same 23 claims as
       `REACH_BASELINE.json` (sha256 `d7a53c7e87aade8a7149f53f6490725609ceef3f8fc173addc3206686c95253f`).
  3. **Gate.** No claim is drawn from the round 6 sample until both hold:
     - M3 >= 10 of 23, with reached as `run_r5.outcome_of` gives it (as preregistered; 10 is REACH_BASELINE's
       would-be-reached count, the figure the reach build's README sets for measured M3); and
     - M3p >= **7 of 23**: at least as many claims actually probed as round 5 REPORTED reached (7, by
       `outcome_of`). For reference, round 5's own M3p is 3 of 23 (`benchmark/claims_r6/M3P_R5.json`, sha256
       `85543fa8c048b7f65a45ff9ceb8b1152670a746e9993ca796f4bd3d4f7b21a36`: ClimaTimeSteppers #79, #80, #81, the
       three ACCEPTED claims. The other four claims reached in round 5, #0, #1, #45 and #82, ended 'adapter
       construction failed' on three keys).

     The gate is `gate(m3, m3p)` in `benchmark/claims_r6/gate_r6.py` (sha256
     `56ca40141c5352b0503756655905c19acf138e99cce47fa1484e831b197ac48f`), which returns pass or fail with its reason.

     Why both, and why 7: `outcome_of` counts a construction failure as reached. Take a run in which the 3 kept
     adapters probe and all 7 fresh-writer keys fail construction: M3 = 3 + 7 = 10 and M3p = 3. That run is empty
     of new probes, yet it meets M3 >= 10, and it would also meet a bar of M3p >= round 5's M3p (3), because the 3
     kept adapters alone reach it. A bar of 7 rules this out. The three ExplicitAlgorithm keys (#42, #43, #44) wrap
     schemes whose round 5 adapters already pass the typed smoke, so if they probe and all four LSRK keys (#0, #1,
     #45, #82) fail, M3p = 6 and the gate fails. Passing therefore needs at least one round 5 construction failure
     actually fixed. Why not 10: one failed writer would sink the round. Why not 3 or less: that is no bar, as the
     empty run shows. With M3p alone, the gate would drop the preregistered measure; together they require the
     preregistered reach and more claims actually probed than round 5 had.
  4. **Which adapter each would-be-reached round 6 key uses** (the 10 round 6 keys that would be reached in
     `benchmark/adapters_r6/REPLAY_R5.json`, sha256 `ee02bc03bd336be8331a24bec2a12447d3e5c0ffa414b9ecac0ce4145ee86d07`;
     smoke results from `benchmark/adapters_r6/SMOKE_R5_FROZEN.json`, sha256
     `5a36e21d0a23ea903fda6f28269eeb1ad02abe7eb04664dbb05e6f9da507bbe4`; computed by `queue_r6.writer_groups`).
     A key whose claims equal its round 5 key's and whose frozen round 5 adapter passes the probe-typed smoke keeps
     that adapter unchanged. Every other would-be-reached key (no round 5 adapter for the key, or one that fails the
     typed smoke) gets a fresh round 6 writer session under `CONTRACT_R6.md`, with the one-rewrite rule.
     - Keep the round 5 adapter (3 keys): ClimaTimeSteppers `RK4|RK4` (#81), `SSP22Heuns|SSP22Heuns` (#79),
       `SSP33ShuOsher|SSP33ShuOsher` (#80).
     - Fresh round 6 writer (7 keys): ClimaTimeSteppers `ExplicitAlgorithm|RK4` (#44),
       `ExplicitAlgorithm|SSP22Heuns` (#42), `ExplicitAlgorithm|SSP33ShuOsher` (#43),
       `LSRKEulerMethod|LSRKEulerMethod` (#45) and `LSRKEulerMethod|forward Euler` (#82) (new keys: their claims
       differ from their round 5 key's); `LSRK144NiegemannDiehlBusch|LSRK144NiegemannDiehlBusch` (#1) and
       `LSRK54CarpenterKennedy|LSRK54CarpenterKennedy` (#0) (round 5 adapter fails the typed smoke). Their input
       folders are built the same way as the new keys' (fresh folder, no round 5 adapter, no traceback) and recorded
       in `benchmark/adapters_r6/INPUTS_R6.json` (sha256
       `ab55693c44600ec4bd076aedcaa25baa53b4b16a1ce3f28a0b9fd849b763f9e1`).
  5. Definitions are fixed from this entry on.

- 2026-12-08, addition: LSRK wrapper convention; added after the round 6 writers finished and before any round 6
  smoke or probe run. An adapter for a LowStorageRungeKutta2N method of ClimaTimeSteppers.jl may wrap f as exactly
  `CTS.IncrementingODEFunction{true}((du, u, p, τ, α, β) -> (du .= α .* f(τ, u) .+ β .* du; nothing))`, with α and
  β supplied by the code at its call site (`src/solvers/lsrk.jl` line 64); this is the only arithmetic permitted in a
  wrapper, and any other arithmetic in a wrapper is a contract fail. Each adapter's wrapper is compared to this text
  character for character after renaming the lambda's six parameters to the names above. The probe-typed smoke of
  each such key also records the (α, β) the code passes at each stage and fails the key unless they equal
  (1, A[stage]) of the code's tableau built in the adapter's COEF_TYPE. M3p is reported twice, under this entry and
  with these keys' claims (#0, #1, #45, #82) counted as not probe-ran; the gate is evaluated on the first, and if it
  passes only because of these keys the round 6 report says so in its first paragraph.

- 2026-12-08, clarification of the LSRK wrapper convention entry, added after the round 6 smoke and before any round
  6 probe run: the wrapper-text comparison also normalises whitespace runs and a trailing argument-list comma, as
  implemented in `benchmark/adapters_r6/queue_r6.py`; the strict comparison's mismatches on all four keys were on
  those only (SMOKE_R6.md, "LSRK checks").

- 2026-12-08, interpreter deviation found after the round 5 claims probe; added after the round 6 probe of the 23
  round 5 claims (archived in `benchmark/claims_r6/run_r6/`) and before any rerun of it.
  1. **What happened** (facts from `ENV_REBUILD_R6.md`, "History of this rebuild"). The probe environment was rebuilt
     from the committed lockfiles, and venv-py was created with install.sh's own request `uv venv --python 3.12`,
     which on 2026-12-08 picked uv's managed CPython 3.12.15; round 2's venv-py was CPython 3.12.3 (the 'python'
     field of `benchmark/artifact_harvest/exec_r2/out/*.json`). The environment comparison checked packages only, so
     it found 4 of 4 environments identical, and the 13.5 gate (195 items, 0 verdict changes) and the probe ran on
     that build. `tests/test_exec_r2_manifest.py` caught the difference afterwards (2 failures, only in the 'python'
     field). venv-py was then rebuilt on the system CPython 3.12.3 and the 13.5 gate, rerun in a fresh scratch RUN,
     gave 195 / 0 with byte-identical pyGIMLi traces and gate score. Our rule is that any environment difference
     needs a dated prereg entry before probing; this entry comes after the probe, so it is late.
  2. **Decision.** The probe is rerun in a fresh RUN (a new scratch directory; the restart refusal forbids reusing the
     old one) on the corrected environment, with the same committed manifest, adapters and driver, after the
     environment comparison also checks the interpreter of every environment (fail closed: no recorded interpreter =
     not identical) and install.sh pins the recorded interpreter. The rerun is the result of record. The first run is
     kept as `benchmark/claims_r6/run_r6_first/` for comparison; the rerun is archived as `benchmark/claims_r6/run_r6/`.
  3. **Fixed in advance.** If the two runs differ on any claim (verdict, cause, reached, probe-ran reached), the rerun
     still stands; every differing claim is listed with both outcomes in `benchmark/claims_r6/RERUN_COMPARE_R6.md`,
     and the disagreement is stated in the first paragraph of `REPORT_R6_M3.md`. If they agree on all 23, the
     comparison says so. No measure, cause table, gate bar or adapter changes because of the rerun's outcome.
