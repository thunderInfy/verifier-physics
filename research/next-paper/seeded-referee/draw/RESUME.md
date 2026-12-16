# Draw run: where it stands and how to resume (2026-12-16, about 22:00 UTC)

The draw (PREREG section 8) is not finished. No rule was changed. No stop rule of section 15 has fired: 0
HARNESS_ERROR and 0 truth contradictions over the 233 sites known so far. The run is resumed from its cache of finished
Lean calls (one JSON file per call, `draw/lean/cache/<kind>/<key>.json`, not tracked), and `--run` starts only the
calls still missing.

## What is left

Every atom and base is finished except four bases, all on the two minmod MUSCL units:

| atom | base | unit | sites | resolved | plantable so far |
|---|---|---|---:|---:|---:|
| O | k1 w15 | schemes/limiters/broken-burgers-muscl-minmod-roe-no-entropy-fix.json #1 | 212 | 2 | 0 |
| O | k1 w09 | schemes/limiters/burgers-muscl-minmod-rusanov.json #1 | 212 | 1 | 0 |
| C | k1 w15 | schemes/limiters/broken-burgers-muscl-minmod-roe-no-entropy-fix.json #1 | 16 | 1 | 0 |
| C | k1 w09 | schemes/limiters/burgers-muscl-minmod-rusanov.json #1 | 16 | 1 | 0 |

A base's sites are reached in `order.txt` order until its second plantable site, or until its last site if it has
fewer than two. Their rows in `order.txt` are the ones with ` | k1 w15 | ` or ` | k1 w09 | ` in the base column.

Lean calls still needed at 22:00 UTC (as `Book.missing()` reports them; the two running then were label-4M and
truth-4M of the O k1 w15 site 3):

| kind | key | atom, base, rule |
|---|---|---|
| label-4M | 154e960c1c201456 | O k1 w15 O-shift (site 3) |
| truth-4M | 154e960c1c201456 | O k1 w15 O-shift (site 3) |
| label-8M | ddbf26372de20782 | O k1 w09 O-shift (site 2) |
| truth-8M | ddbf26372de20782 | O k1 w09 O-shift (site 2) |
| label-4M | 68804e6e034e4704 | C k1 w15 C-map (site 2) |
| truth-4M | 68804e6e034e4704 | C k1 w15 C-map (site 2) |
| label-4M | a4a88af330015765 | C k1 w09 C-map (site 2) |
| truth-4M | a4a88af330015765 | C k1 w09 C-map (site 2) |

After these, the walk goes on to each base's next site.

Resolved sites on these bases so far. All five have label BATCH-FAILED (wall-clock guard) at 4M and again at 8M, so
none is plantable (label category other):

| atom, base, site | key | truth (budget it was reached at) |
|---|---|---|
| O k1 w15 site 1 | 085b599a3f267b98 | UNKNOWN-exhausted (8M; UNKNOWN-timeout at 4M) |
| O k1 w15 site 2 | 9f5dec74f7c479ab | UNKNOWN-exhausted (4M) |
| O k1 w09 site 1 | 8e320eff4b93c1e5 | UNKNOWN-timeout (8M) |
| C k1 w15 site 1 | a80e692173edd6e4 | UNKNOWN-exhausted (4M) |
| C k1 w09 site 1 | fd5079c4f9f66dc2 | UNKNOWN-timeout (8M) |

## Cost

All 11 label calls on these units have ended at leanrun's wall-clock guard, at 1,116-1,128 s each (6 at 4M and 5 at
8M). The 8M retry hits the same wall-clock guard, not a heartbeat cap. The 9 truth calls took 498-1,060 s, and 5 of
them hit the guard. A site whose calls all time out costs 4 calls of about 1,050-1,120 s, and the run executes 2 calls
at a time (`--jobs 2`). That is about 35 minutes of wall time per site.

The upper bound is all 451 unresolved sites with no plantable one, so every base walks to its last site: about 451 x
35 min, roughly 11 days at `--jobs 2`. The walk stops sooner only if plantable sites turn up (2 per base end it).
So far none has: 0 of 5 resolved.

Lean wall time recorded in the cache so far: 33,697 s (9.36 h) over 427 calls.

## How to resume

In a worktree of this branch:

1. Lean must be built in that worktree first. In a fresh worktree `lean/.lake` holds only package sources, so every
   call fails in 1-2 s with "Lean did not reach ..." (see "Records not used" below):
   `office detach --log /tmp/<id>-lake.log -- 'cd <worktree>/lean && lake exe cache get && lake build PhysVerify.Scheme'`
   (about 7 minutes), then check that `lake env lean` on a file with `import PhysVerify.Scheme` succeeds.
2. Copy the cache from the worktree of the last run (worker w1531's cache, a superset of the earlier caches; it keeps
   growing while that run goes on) into `research/next-paper/seeded-referee/draw/lean/cache/`. For any key present in
   two sources the bytes must be identical.
3. `office detach --log /tmp/<id>-draw-run.log -- 'cd <worktree> && uv run python research/next-paper/seeded-referee/draw/draw.py --run --jobs 2'`
4. When the log ends with "Lean calls still needed: 0": `draw.py --assemble`, then the commits of the brief's definition
   of done (records, SUPPLY.md; the two tests at the end of `tests/test_seeded_draw.py` are committed and pass once the
   records are).
5. Before committing the records, check `tests/test_commits_on_history.py`. The `lean_version` text the run records
   (`Lean (version 4.30.0-rc1, ..., commit <the toolchain build id>, Release)`) is "commit <hex>" in prose, and `--assemble` writes
   it into `DRAW.md` and `lean/*.json`. The test judges that a missing commit unless the file is listed in its
   `FROZEN_UPSTREAM` with `714601b`, as the measured Lean stores and judge receipts already are. Expect that test to fail
   on the draw records until such an entry is added (a test edit, for the team to decide).

## Run meta of the cached calls (427 at 22:00 UTC)

| field | value | calls |
|---|---|---:|
| harness tree | 4258cad3fc5a7dc751b6820d8dbd08e9705f4121 (Amendment 1's) | 421 |
| Lean | `lean --version`: version 4.30.0-rc1, x86_64-unknown-linux-gnu, Release, toolchain build 714601baf118066cbf3f282361339c6d06665b2a; lean-toolchain leanprover/lean4:v4.30.0-rc1 | 421 |
| local changes under physverify/ lean/ harness/ | 0 | 421 |
| clean-tree line | `git diff --quiet 5698904ad02481e3fcb619dc50c0a7ad0f0838d4 HEAD -- physverify lean research/next-paper/seeded-referee/harness`: clean (exit 0) | 415 |
| clean-tree line | the same: differs (exit 1): physverify/spec/__init__.py, physverify/spec/__main__.py, physverify/spec/plain.py | 12 |
| work-branch HEAD | 4 distinct (the `--hold` commit, the memoize fix, the guard-path fix, and the merge of the draw branch into the follow-up branch); recorded as data in each cache record | 295 / 108 / 12 / 12 |

The current run records the merge commit as its HEAD, because the run meta is read once at start, before this
branch's test commits. The 12 "differs" calls ran on the merge commit, which brought in `physverify/spec/` from main (the spec generator
added after the relabel). No module on the labelling or truth path imports it. In the repository only
`tests/test_spec_burgers.py` imports `physverify.spec`. The harness imports only `physverify.lean_backend` and
`physverify.schemes.*`, neither of which imports it, `physverify/` has no dynamic imports, and the Lean files are
unchanged. Calls from the merge commit onward read the same `physverify/` modules, `lean/` and harness bytes as the
earlier ones.

## Records not used (environment failure, 2026-12-16 20:34 UTC)

The first resume attempt in this worktree started before Lean was built here. Nine calls ended in 1.3-2.0 s with
`BatchFailed Lean did not reach <first item> (no error of its own, no axiom report)`: label-4M and truth-4M of
9f5dec74f7c479ab and ddbf26372de20782, label-8M of a80e692173edd6e4 and fd5079c4f9f66dc2, and truth-8M of
fd5079c4f9f66dc2, 9f5dec74f7c479ab and ddbf26372de20782. Under the draw's reading, a non-wall-clock label BatchFailed
is a HARNESS_ERROR, and four of these would have tripped the section-15 stop rule on an environment fault. The run
was stopped about 10 s in. The nine files were moved out of the cache before any record or report was built from
them, and the cache went back to its pre-run 419 files (same sha256 over sorted path + contents). Lean was then built
(`lake exe cache get && lake build PhysVerify.Scheme`) and the same calls were rerun. The nine files are kept outside
the repository for inspection.
