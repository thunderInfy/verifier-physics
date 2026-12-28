# The Burgers milestone, run in a fresh worktree with empty package and Mathlib caches

2026-12-28, at commit 989bef0c7c7c237686875bdc7e005c6679de6c2b of main. We ran this ourselves, from the root README and the folder's own
documents, before [README.md](README.md) existed. It is not an independent reproduction.

**Result.** All ten commands ended with exit code 0, and every verdict, printed bound and axiom list we compared agrees with what is
committed. Only times differ. No tracked file changed in the worktree.

## What was fresh and what was not
- **It was not a `git clone`.** In our session a local clone and `git archive` were both refused by permissions. We used a fresh worktree at
  the commit in an empty folder under /tmp, made with `git worktree add --detach`. It holds the tracked files only, but it shares the
  object store of the repository it came from. So cloning from the public address is untested.
  Later the same day: a [GitHub run](https://github.com/thunderInfy/verifier-physics/actions/runs/52311014425) fetched commit da3605fa
  from the public address with GitHub's checkout action (that one commit, not a full `git clone`) onto a new machine. Our script
  `papers/exact-step-limits/check_lean.py` compiled the Lean files of the last three commands below there. Of the ten
  commands it ran only `uv sync` and `lake exe cache get`. It is not an independent reproduction, and we have still not run a plain `git clone`.
- Empty at the start: the package cache, the general cache folder and the Mathlib cache were new folders of our own. There was no `.venv` and no `lean/.lake`.
- Not fresh: uv, elan, the Lean toolchain and a CPython 3.12.15 were already installed.

**Machine.** 4 CPUs, 15 GB RAM, Linux 7.0.0 on a cloud VM (we did not record the CPU model). 62 GB of disk were free at the start.
**Versions.** uv 0.13.4, Python 3.12.15, numpy 2.5.5, mpmath 1.4.1, z3-solver 5.4.1.0, cvc5 1.4.2, pytest 9.2.0, Lean 4.30.0-rc1, Mathlib as
pinned in `lean/lake-manifest.json`.

## Commands
`REPORT` stands for `uv run python -m physverify.spec.convergence specs/burgers.json --scheme godunov --run`, and `NB` for
`tests/fixtures/clawpack/setup_corrected.py`. Each command ran from the root, once.

| Command | Time | Exit | Against the committed text |
|---|---|---|---|
| `uv sync` | 1.9 s | 0 | nothing to compare |
| `uv run python research/milestone-burgers/end_to_end.py --check` | 124.9 s | 0 | `END_TO_END.md: up to date`: the regenerated page equals the committed one |
| `REPORT tests/fixtures/clawpack/setup_fixed_step.py` | 1.5 s | 0 | COVERED up to t = 1/2; at most 0.1715, measured 0.02943; τ = T − 6.4E-15, as in the note |
| `REPORT NB --arg q_l=2 --arg q_r=1 --arg N=200 --arg efix=True` | 1.6 s | 0 | COVERED; at most 0.1151, measured 0.006663. The note has 0.115 and 0.0067 |
| `REPORT NB --arg q_l=1 --arg q_r=2 --arg N=200 --arg efix=True` | 1.1 s | 0 | COVERED; at most 0.1151, measured 0.01639. The note has 0.115 and 0.0164 |
| `REPORT NB --arg q_l=-1 --arg q_r=2 --arg N=200 --arg efix=True` | 1.1 s | 0 | COVERED; at most 0.3451, measured 0.03767. The note has 0.345 and 0.0377 |
| `cd lean && lake exe cache get` | 275.3 s | 0 | 8,269 files; 7.1 GB in `lean/.lake` and 0.4 GB in the cache folder |
| `uv run python research/milestone-burgers/check_godunov.py` | 101.1 s | 0 | theorem names, axioms and the hash of the spec equal `GodunovSpec.check.json` |
| `uv run python research/milestone-burgers/check_jump_time.py` | 142.5 s | 0 | 82 theorems in eight files; names and axioms equal `JumpTime.check.json`, no warning |
| `uv run python research/milestone-burgers/check_entropy_solution.py` | 138.1 s | 0 | 75 theorems in seven files; names and axioms equal `EntropySolution.check.json`, no warning. Our tests ran on the machine at the same time |

"The note" is `NOTEBOOK_RUNS_STATEMENT.md`. Every axiom list is `[propext, Classical.choice, Quot.sound]`. The Lean sources compiled are the
committed files, so the statements are the committed statements. For the three notebook runs the report also prints NOT COVERED for the
cited theorem (H7, the step varies), as `END_TO_END.md` says.

Seconds for each file of `check_jump_time.py`, here and in the committed record:

| | Godunov | VariableDt | NotebookRuns | NotebookCfl | FanRate | ShockRate | JumpRun | JumpTime |
|---|---|---|---|---|---|---|---|---|
| here | 28 | 14 | 11 | 19 | 32 | 19 | 11 | 8 |
| record | 45 | 28 | 42 | 61 | 95 | 82 | 37 | 12 |

Peak memory was 3.4 GB here and 3.3 GB in the record. The Lean checks ran one at a time. `check_godunov.py` ran first after the download,
so its time probably includes reading Mathlib from disk for the first time. The last two notebook runs shared the machine with that download.

## Where the documents were not enough
1. The root README did not say that this milestone exists or how to reproduce it. Now it links the page.
2. Its command table has no row for the convergence report. The trust table shows only `--scheme SLUG --run SETUP.py`. We found the full
   commands in `END_TO_END.md`.
3. That the notebook's runs need four `--arg`s, and that the defaults of N and `efix` are not the notebook's, stands in
   `NOTEBOOK_RUNS_STATEMENT.md` only.
4. The root README gives `lake exe cache get && lake build`. The two Lean checks here need only the first. One docstring says so.
5. The root README said "several GB" of disk. We measured 7.5 GB, and it now says about 8 GB.
6. The docstring of `end_to_end.py` says "about a minute". It took two. We left the text as it is.
7. The root README gives no clone command. It starts at `uv sync`.

## Not run
- `git clone` from the public address: untested, for the reason above. Later the same day: GitHub fetched one commit from there; see the note in
  "What was fresh and what was not".
- `lake build` and the test suite in the fresh worktree: the milestone's commands do not need them.
- `check_variable_dt.py`, `check_notebook_runs.py`, `check_notebook_cfl.py`, `check_fan_rate.py`, `check_shock_rate.py` and `check_jump_run.py`: their
  Lean files were compiled by `check_jump_time.py`, but the scripts themselves were not run.
- `MaxPrinciple.lean` and `MonotoneEstimates.lean` were **not** recompiled. For them we have only the committed records.
- `notebook_runs.py`, `notebook_control.py`, `notebook_lengthening.py`, and the test of the transcription.
- `build_claims.py`: it needs a copy of the notebook's repository.
