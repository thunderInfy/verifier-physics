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
