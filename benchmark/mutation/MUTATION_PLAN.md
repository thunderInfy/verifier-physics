# Mutation run over the exact checkers: plan (preregistered)

Committed before the first mutant ran. The run answers one question: of a seeded sample of deliberately
broken versions of the exact checkers, how many does the fast test suite (the merge gate) catch?

Two caveats, which the results repeat:

- A mutation score measures the tests, not the checker's soundness.
- Killed only by a pinned-result test means the suite failed, not that the checker noticed.

And a third limit of scope: the Lean path and the tamper tests of `tests/test_lean.py` (outside the merge
gate) are not run by this harness.

## Tool

`tools/mutate.py`, standard library only. `enumerate` draws the sample, `baseline` times the clean suite and
builds the module-to-tests map, `run` runs the mutants, `report` writes `MUTATION_RESULTS.md`.

## Operators

One mutation per mutant: exactly one token of one target file is replaced.

| group | mutation |
|---|---|
| cmp | `<` to `<=` or `>`; `<=` to `<` or `>=`; `>` to `>=` or `<`; `>=` to `>` or `<=`; `==` to `!=`; `!=` to `==` |
| arith | binary `+` to `-` and `-` to `+` (also `+=`, `-=`); a unary minus removed |
| const | an integer constant n to n+1, and to n-1 (two mutants per constant; booleans are not constants here) |
| minmax | the name `min` to `max` and `max` to `min` |
| bool | `and` to `or`, `or` to `and` (one site per operator token); a `not` removed |
| rel | the names `SUFFICIENT` and `NECESSARY` swapped, `EXACT` and `EMPIRICAL` swapped (where they are read) |

`rel` is our addition to the operator list we were given. The relation table of `schemes/claims.py` is data
(rows of names), which none of the five syntactic operators touches, so without it the "bribed row" case
(a row of the trusted table says more than its check proves) would not be sampled at all. It has 89 sites.

Skipped everywhere: docstrings, string literals and f-strings (and `+` or `%` applied to a string literal,
`"...".format(...)`), `print(...)` and `logging` calls, type annotations, `__all__`, and everything inside an
`if __name__ == "__main__":` block. `is`, `in` and their negations are not mutated. `*`, `/`, `//`, `**` are
not mutated (not in the operator list).

## Targets

The sample was drawn at commit `31de1f0b787c0d81de73219fa1b4c2d4cd82aa38` (main at the time). `sample.json`
records the sha256 of each target file; the tool refuses to run if a target differs.

| module | arith | bool | cmp | const | minmax | rel | sites | sampled |
|---|---|---|---|---|---|---|---|---|
| physverify/schemes/exactlp.py | 39 | 7 | 38 | 70 | 0 | 0 | 154 | 10 |
| physverify/schemes/poly.py | 16 | 23 | 48 | 160 | 0 | 0 | 247 | 10 |
| physverify/schemes/univariate.py | 42 | 15 | 55 | 166 | 3 | 0 | 281 | 12 |
| physverify/schemes/checks.py | 133 | 66 | 91 | 586 | 14 | 1 | 891 | 38 |
| physverify/schemes/harten_class.py | 81 | 98 | 141 | 472 | 8 | 0 | 800 | 34 |
| physverify/schemes/harten.py | 61 | 42 | 76 | 364 | 11 | 0 | 554 | 24 |
| physverify/schemes/limiters.py | 132 | 50 | 122 | 568 | 18 | 0 | 890 | 38 |
| physverify/schemes/ssp.py | 77 | 31 | 125 | 374 | 14 | 0 | 621 | 27 |
| physverify/schemes/ssp_class.py | 34 | 23 | 59 | 152 | 3 | 0 | 271 | 12 |
| physverify/schemes/claims.py | 5 | 9 | 12 | 18 | 0 | 88 | 132 | 10 |
| physverify/reconstruction.py | 105 | 50 | 118 | 394 | 8 | 0 | 675 | 29 |
| physverify/cellaverage.py | 28 | 25 | 57 | 178 | 0 | 0 | 288 | 12 |
| physverify/eno.py | 92 | 33 | 74 | 240 | 2 | 0 | 441 | 19 |
| physverify/limiter.py | 82 | 36 | 102 | 344 | 11 | 0 | 575 | 25 |
| total | 927 | 508 | 1118 | 4086 | 92 | 89 | 6820 | 300 |

(The table is a rendering of `sample.json`; `tests/test_mutation_tool.py` re-enumerates and compares while the
target files are unchanged.)

Exact modules left out, and why:

- `physverify/schemes/linear.py`, `identity.py`, `fixedjump.py`, `shockspeed.py`, `narrowing.py` and the exact
  parts of `systems.py`: exact checks, but not on the list we were asked to start from; left out only to keep
  300 mutants meaningful per module on two CPUs. The score says nothing about them.
- `physverify/expr.py` (the expression parser every checker reads through): same reason. A mutant there
  would be a wrong parser, a different question.
- `physverify/variational.py`, `kernel.py`, `derivation.py`, `conserved.py`, `claims.py` (top level), `units.py`:
  the theory and variational layers, a different part of the project.
- `physverify/claimkinds.py`: a table of strings; no operator here has a site in it that changes a meaning.
- `physverify/reconstruction_lean.py`, `reconstruction_planner.py`, `schemes/lean_cert.py`, `lean_planner.py`,
  `lean_backend.py`: the Lean path, whose judge is the Lean kernel; not run by this harness.
- `convergence.py`, `shock.py`, `entropy.py`: empirical (floating-point) studies, not exact checkers.

## Sample

All sites of the targets are enumerated (6820), then 300 are drawn with seed `20261128`: each module gets a
share in proportion to its site count, with at least 10 (largest-remainder rounding), and its mutants are
drawn by `random.Random(f"{seed}:{path}").sample(...)` from its sites in file order. The sampled ids
(`file:line:col:operator`, 1-based line, 0-based character column of the replaced token) are in `sample.json`.
The sample is drawn once: `enumerate` refuses to overwrite it, and it will not be re-drawn after results exist.

A consequence to keep in mind: 60% of all sites are integer constants, so about half of the sample is
off-by-one constants (155 of 300; cmp 64, arith 36, bool 30, rel 10, minmax 5).

## Running a mutant

A throwaway `git worktree` of HEAD under the system temp directory (one per parallel worker, two workers),
with its own environment (`uv sync`, so `physverify` there is that tree's copy). The mutant's one file is
rewritten there, the tests run, and the file is restored. Nothing mutated is written to the branch's
worktree. No bytecode cache is written (`PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`).

### Which tests run for a module

Each mutant runs the test files that depend on its module; `tests/test_lean.py` never runs. The map is in
`baseline.json` (`deps`), built on the unmutated tree as the union of:

1. Static imports, followed transitively: a test file, `tests/conftest.py` (pytest imports it for every test
   file), the modules they import (function-level imports included) and the packages' `__init__.py`.
   Because `conftest.py` imports `physverify.schemes`, whose `__init__` imports nearly every scheme module,
   every test file depends on every `physverify/schemes/` target by this rule. That is deliberate: it is what
   Python does, and a mutant that breaks at import time breaks every test file.
2. The blind spot of (1) is code loaded without an import statement. Test files that use `importlib` (scripts
   loaded by path), `subprocess`, `__import__`, `runpy` or `exec(` are listed by hand in the tool (`DYNAMIC`)
   and run for every target: test_conserved_receipt, test_harten_class, test_heldout_stripped, test_kernel,
   test_narrowing, test_outside_dev, test_outside_heldout, test_outside_v2_pin, test_outside_v2_scores,
   test_outside_v3_pin, test_outside_v3_scores, test_paper_numbers, test_prose_invariants, test_tally.
   The tool fails if a test file matching that pattern is missing from the list. (The scripts those tests
   load were not read to narrow this; running them for every module is the safe side.)
3. A runtime cross-check: during the baseline each test file runs alone and the `physverify` modules loaded
   at the end are recorded; a target loaded by a test file that (1) and (2) missed is added
   (`added_by_runtime_check` in `baseline.json`).

What can still be missed: a test file that reaches a target only through a child Python process and is not
in the list of (2). We found none (the `subprocess` calls in the tests run `git` and a C compiler).

### Narrowing by execution (our addition, to make the run affordable)

Running every dependent test file for every mutant costs about ten minutes per survivor on this machine. So
the baseline also records, per test file run alone on the unmutated tree, which lines of the target files it
executes (`sys.monitoring` line events; the wrapper is `RECORDER` in the tool). A mutant then runs only the
dependent test files that execute at least one line of the smallest statement containing the mutated token
(for a token in the header of an `if`, `for`, `def`, ... that is the whole compound statement, which errs
toward running more). The list per sampled mutant is `runs` in `baseline.json`, committed with this plan.

The argument: a test run that never executes the mutated statement does the same thing with and without the
mutant. It needs the run to be deterministic, so the baseline and every mutant run set `PYTHONHASHSEED=0`.
Its blind spots: code run in a child Python process (not traced; none found, as above), and a test whose
path through the checker differs from run to run for a reason other than hash order (none known: the
checkers seed their `random.Random`).

A mutant whose statement no test executes is recorded as SURVIVED without running any test, marked
`not_executed`, and reported as such: no test can see it, which is a finding about the tests' coverage.
The import check for ERROR still runs for it.

### Two runs per mutant, and the split of the kills

The tests are split into **pinned-result tests**, which compare against stored benchmark verdicts or numbers,
and all the others. Pinned-result tests, exactly:

- whole files: test_claims_bench, test_claims_bench_order, test_conserved_receipt, test_heldout_stripped,
  test_outside_bench_schema, test_outside_dev, test_outside_heldout, test_outside_v2_pin,
  test_outside_v2_schema, test_outside_v2_scores, test_outside_v3_pin, test_outside_v3_schema,
  test_outside_v3_scores, test_paper_numbers, test_reconstruction_verdicts, test_tally;
- single tests: `test_reconstruction.py::test_bench_verdicts_are_the_committed_expectations`, and
  `test_bench_verdicts_are_the_committed_ones` in test_cellaverage.py, test_eno.py and test_scaling_limiter.py
  (each compares the verdicts on `benchmark/reconstruction/` with the `expect` field stored in the spec).

Tests such as test_schemes.py, which assert expected verdicts written in the test itself next to replays of
witnesses, count as "other": this line is drawn by file, mechanically, and is coarse.

For each mutant:

1. Run every non-pinned test selected for the mutant (see above; `-x -q`, files in order of clean runtime,
   cheapest first; the single pinned tests above deselected). If one fails: **KILLED, a check noticed**; the first
   failing test id is recorded.
2. Only if all of them pass, run the selected pinned-result tests. If one fails: **KILLED, only pinned-result tests**
   (the suite failed; no other test noticed). If all pass: **SURVIVED**.

This is the brief's "when the first failure is a pinned-result test, re-run with the pinned-result tests
deselected", done in the other order to save time: the non-pinned run comes first, so the split is the same
(a mutant is "only pinned" exactly when nothing else kills it) and no mutant needs a third run. The recorded
"first failing test" is the first in this order, not in the suite's default order.

Outcomes:

- **KILLED**: a test fails (or a test file fails at collection), split as above.
- **SURVIVED**: both runs pass (or no test executes the mutated statement, marked `not_executed`).
- **TIMEOUT**: a run exceeds 3 times the clean runtime of its file set (sum of the per-file baseline times,
  at least 60 s). Counted apart, not as killed.
- **ERROR**: the mutated file does not compile, or `import <module>` fails in a fresh interpreter. Counted
  apart.

The mutation score reported is KILLED / (KILLED + SURVIVED), next to the same ratio with only the kills a
check noticed in the numerator. TIMEOUT and ERROR are reported and left out of both.

Results are appended to `results.jsonl` as each mutant finishes (first line: the sha256 of `sample.json`); a
rerun skips finished mutants. `MUTATION_RESULTS.md` is generated from it. If the run cannot finish, the
report is labelled partial and lists the ids not run. No survivor is dropped.

## After the run (post hoc, by one automated language-model session, not checked by a second reader; labelled as such)

Each survivor is read and classed as (a) an equivalent mutant, (b) unreachable or dead code, or (c) a real
hole: a wrong checker that no fast test catches. With more than about 40 survivors, a seeded random 40
(`random.Random(20261128).sample(sorted(survivor ids), 40)`) are classed and the rest are listed unclassed.
Every (c) gets a failing test first, committed as xfail-strict with its reason; the checker is not changed in
this task.

## Known weaknesses of the method

- Baseline times are taken with one process; mutants run two at a time on a shared two-CPU machine, so a
  slow mutant near 3 times the clean time may be a TIMEOUT that more patience would have decided.
- The narrowing by execution rests on determinism of the test runs. If a test's path varied between runs,
  a kill could be missed and counted as a survivor (the score would then be too low, not too high).
- The tool is about twice the length we were asked for (the report writer and the narrowing).
- The sample is 300 of 6820 sites; per-module counts are small (10 to 38) and the per-module rates are
  rough.
- An equivalent mutant cannot be killed by any test; the survivor count is an upper bound on the holes.

## Amendment 1 (timeouts), written while the first pass was running

Committed after the first 19 of the 300 mutants had finished and before any re-run. What we saw: 7 of
those 19 were TIMEOUT, and one of them (`physverify/schemes/poly.py:180:52:const_minus1`, `a[0]` to `a[(-1)]`
on a one-element list) cannot change behaviour at all. The cause is the machine, not the mutants: the
baseline was timed with the machine nearly idle, and the first pass runs two mutants at a time while other
jobs load both CPUs (load average above 6 on 2 CPUs), so an unchanged run already takes about 3 times its
baseline. The weakness was listed above; it is worse than we expected.

What changes, and what does not:

- The first pass continues unchanged under the preregistered rule (3 times the clean runtime, at least
  60 s), and its records stay in `results.jsonl`.
- After it ends, each mutant whose first-pass outcome is TIMEOUT is re-run once (`tools/mutate.py retry`),
  same tests, same order, with 10 times the clean runtime and at least 600 s per run. The re-run's record is
  appended with `"retry": true`. Mutants that were KILLED, SURVIVED or ERROR are not re-run.
- The report counts the re-run's outcome where there is one, and says how many first-pass timeouts there
  were and what they became. A mutant that times out again stays TIMEOUT, counted apart as before.
- The sample, the operators, the test selection and the kill split are unchanged.

This cannot move a mutant between KILLED and SURVIVED: it only decides mutants that the first pass left
undecided. It was prompted by seeing outcomes, so it is an amendment and is labelled as one in the results.

## Amendment 2 (another host), 2026-11-29

A deviation from the plan, made after 37 of the 300 mutants had run on the first machine and their outcomes
had been seen (23 KILLED, 2 SURVIVED, 12 TIMEOUT; the rows are committed as they were). Committed before any
mutant ran on the new host.

The reason: a third of the first rows were TIMEOUT because the small machine (the office VM, 2 vCPU) was
loaded by other jobs, and the full run there would have taken about 12 hours. The change was not chosen by
looking at which mutants survived.

What changes:

- The remaining mutants run on another host, the build VM (8 vCPU, 32 GB), six at a time.
- The clean baseline is measured again on that host by the same procedure, with six test files running at a
  time (longest first), so that it is taken under the load the mutants run under. It is written to its own
  file (`baseline.build_vm_8_vcpu.json`); `baseline.json` of the first pass is not rewritten. Timeouts on the
  new host are defined against the new host's times with the preregistered factor: 3 times the clean runtime
  of the file set, at least 60 s.
- The test selection per mutant (`runs` in the committed `baseline.json`) is not changed. The new baseline
  recomputes it, and the results say whether the two agree; the committed one is used either way.
- Every result row records its host (`host`). The 37 first-pass rows have no such field and are read as
  "office VM (2 vCPU)" (a default in the reader; the committed lines are not rewritten).
- KILLED and SURVIVED do not depend on the host (same tests, same order, same tree); TIMEOUT does. So the
  first-pass rows keep their KILLED and SURVIVED outcomes. The 12 first-pass TIMEOUT rows are re-run once on
  the new host under its own 3x rule (`"rehost": true`). This REPLACES amendment 1's re-run "with 10 times
  the clean runtime" on the loaded machine, which was never executed.
- A mutant that times out on the new host (a first-pass TIMEOUT re-run there, or a new mutant) is re-run
  once there with 10 times the clean runtime, at least 600 s (`"retry": true`), as amendment 1 intended. If
  it times out again it stays TIMEOUT, in its own column, never folded into killed or survived.
- The report counts the last record of each mutant; `results.jsonl` keeps all of them.

Host-agreement check, before the run: 5 of the 23 first-pass KILLED rows, drawn by
`random.Random("20261128:hostcheck").sample(sorted(ids), 5)`, and both first-pass SURVIVED rows are run again
on the new host (`tools/mutate.py hostcheck`, records in `host_check.jsonl`, not in `results.jsonl`):

- `physverify/schemes/checks.py:1016:15:bool_not_drop`
- `physverify/schemes/exactlp.py:121:51:arith_add_sub`
- `physverify/schemes/exactlp.py:59:22:arith_add_sub`
- `physverify/schemes/univariate.py:175:22:const_minus1`
- `physverify/schemes/univariate.py:30:22:cmp_eq_ne`
- `physverify/schemes/exactlp.py:86:28:const_plus1` (SURVIVED)
- `physverify/schemes/exactlp.py:88:19:arith_neg_drop` (SURVIVED)

If the outcome, the kill class or the first failing test of any of the seven differs, the run stops there and
that is what is reported.

A second deviation, forced by the repository and independent of the outcomes: since the sample was drawn,
`physverify/schemes/harten_class.py` has changed on main, so the per-file hashes of `sample.json` no longer
match the branch's files. The sample is not re-drawn. Every mutant (first pass and new host alike) runs in a
throwaway checkout of the commit the sample was drawn at, `31de1f0b787c0d81de73219fa1b4c2d4cd82aa38`: its
checkers, its tests, its lock file. The tool's plan check now compares the recorded hashes with the files of
that commit. The first pass ran on that commit plus the two commits that add the tool and
this plan (files under tools/ and benchmark/mutation/ only), so checkers and tests are the same for all 300. The score therefore speaks about the checkers and tests of
that commit, not about later ones.

### External, rule-picked edits (not from the sample, not part of the score)

Five edits that another team specified by rule are run through the same harness on the new host after the
sample (`external.json`, `tools/mutate.py external`, records in `external_results.jsonl`): same two runs,
same kill split, same timeout rule with one 10x retry. Each was located by reading the function named, before
any of them ran:

1. `physverify/schemes/linear.py`, `truncation_terms`, line 68: `(-1) ** j` to `(1) ** j`;
2. `physverify/schemes/linear.py`, `_chebyshev`, line 139: the `-1` of `P.add(..., t0, -1)` to `1`;
3. `physverify/schemes/systems.py`, `hyperbolicity`, line 137: the `-1` of the determinant,
   `P.add(P.mul(a, d), P.mul(b, c), -1)`, to `1` (the first arithmetic minus of the function);
4. `physverify/schemes/exactlp.py`, `farkas`, line 161: `y[j] += s * z` to `y[j] -= s * z`;
5. `physverify/schemes/claims.py`, line 229, the row `("tv_increase", NECESSARY, ...)` of `tvd_under_cfl`:
   `NECESSARY` to `SUFFICIENT`.

`linear.py` and `systems.py` are not target modules, so 1 to 3 are outside the population of 6820; 4 and 5
are in the population and not in the sample. For these five, the test files run are all those whose clean
run executes the edited statement (the same narrowing; for a target module this is the same set as the
plan's rule gives). They were specified at a later commit (557dc0e), at which `physverify/` is identical to
the sample's commit; they run on the sample's commit like everything else.

## Amendment 3 (the host check, and a fault of the tool it found), 2026-11-29

Written after the host-agreement check of amendment 2 had run on the build VM (records in `host_check.jsonl`,
committed as they are) and before any other mutant ran there.

What the check gave: all seven mutants have the same outcome and the same kill class as in the first pass
(5 KILLED by a non-pinned test, 2 SURVIVED). For two of the five KILLED, the first failing test is a different
one:

- `physverify/schemes/univariate.py:175:22:const_minus1`: `tests/test_cellaverage.py` on the build VM,
  `tests/test_scaling_limiter.py` in the first pass;
- `physverify/schemes/checks.py:1016:15:bool_not_drop`: `tests/test_mono5.py::test_muscl_roe_keeps_the_expansion_shock_exactly`
  on the build VM, `tests/test_steady_smallnu.py::test_roe_semidiscrete_step_is_exact_and_replays` in the first pass.

By amendment 2's own rule that is a difference, and the run does not go on from this check.

The cause is a fault we put into the tool with amendment 2, not the host. The plan runs a mutant's test files
"in order of clean runtime, cheapest first", and the run stops at the first failure (`-x`). The tool took
that order from the baseline of the host it runs on, so with the build VM's baseline the files ran in another
order than in the first pass (for 164 of the 300 mutants the order differs; this is computed from the two
committed baseline files, without running anything). Amendment 2 says "same tests, same order"; the tool did
not do that. In both mutants above, the file that failed first in the first pass comes first in the first
pass's order, and the file that failed first on the build VM comes first in the build VM's order.

What changes:

- The order of the test files is, on every host, the first pass's: by the clean runtimes of the committed
  `baseline.json`. Only the time limits use the host's own baseline. The tool is corrected to do this.
- The host check is run again in full, the same seven mutants, with the corrected tool (records in
  `host_check_2.jsonl`). If the outcome, the kill class or the first failing test of any of the seven still
  differs from the first pass, the run stops and that is what is reported. It is not run a third time.
- Nothing else changes: sample, operators, test selection, kill split, time limits.

This is a deviation from the stop rule as written (it said stop, without a repeat). We repeat the check
because the first one did not run the procedure amendment 2 describes, and because the correction has no
freedom in it: the order is fixed by a file committed before the first mutant ran. A reader who does not
accept the repeat should read the build VM's rows as "outcome and kill class agreed with the first pass on
7 of 7 mutants, first failing test on 5 of 7 before the order was corrected". The order cannot change
whether a mutant is KILLED or SURVIVED, or the kill class (every selected non-pinned file runs before any
pinned test in either order); it can change which failing test is met first, and which run a time limit
falls in.
