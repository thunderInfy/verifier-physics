# The Burgers milestone: how to reproduce it

**What it shows.** For Burgers' equation and Godunov's flux as written in `specs/burgers.json`, one Lean theorem proves, in real
arithmetic, what the cited convergence theorem asks of the flux: conservation form, consistency, a Lipschitz bound and
monotonicity (H2 to H5). It also proves that the CFL condition on the data carries over to every step at a fixed ratio Δt/Δx (H6). For
PyClaw runs that start from one jump (order 1, entropy fix on), a second result bounds the L1 error on the window by
|a − b|(√(MτΔx) + (3/2)Δx + M|T − τ|). Here a and b are the values left and right of the jump, M = max(|a|, |b|), T is the time asked
for and τ the sum of the accepted steps. It is proved in Lean, in real arithmetic, for PyClaw's step as we transcribed it, with
Δt ≥ 0 and Courant number at most 1. The setup: equal cells, first order, entropy fix on, and the end cells copied outward (`extrap`) at
both ends; a ≠ b, and a ≤ 0 or b ≥ 0. Each cell starts at exactly a if its centre is left of the jump and exactly b if it is right of
it (either value if the centre is on the jump), with at least one cell on each side; the jump may be anywhere in its cell.
The bound covers the notebook's three data, (2, 1), (1, 2) and (−1, 2), whose steps vary.

**What it does not show.**
- The general convergence theorem is cited (Şabac 1997; Crandall and Majda 1980), not proved here. Our bound for one jump does not use it.
- H1, that the equation is the one meant, is an input. H10, the step from jump data to the data the cited theorem allows, is argued on paper.
- Floating-point rounding is not modelled. The errors measured on the runs are evidence about those runs only.
- That our transcription matches PyClaw's source was read and tested (5,120 exact cases, on a stand-in for NumPy arrays), not proved.
- Fan and shock are proved to be entropy solutions. That each is the only one is cited (Kruzkov 1970).
- Data with a > 0 > b are not covered. The bound is not sharp, and each report checks one grid. The verdict is "covered", not VERIFIED.

## Commands
First clone the repository, https://github.com/thunderInfy/verifier-physics; we ran the commands from a checkout, a fresh worktree with
empty package and Mathlib caches, not from a clone. On 2026-12-28 a [GitHub run](https://github.com/thunderInfy/verifier-physics/actions/runs/52311014425)
fetched commit da3605fa from the public address onto a new machine and compiled the Lean files of steps 6 to 8 with another script of ours,
`papers/exact-step-limits/check_lean.py`. Of the eight commands below it ran only steps 1 and 5. We have not run a plain `git clone`.

Run each from the root of the repository, in this order. You need [uv](https://docs.astral.sh/uv/); steps 5 to 8 also need
[elan](https://github.com/leanprover/elan) and about 8 GB of disk. Times: 4 CPUs, 15 GB RAM, on 2026-12-28, in that
worktree; uv, elan, the Lean toolchain and Python 3.12 were already installed, so their downloads are not in the times. Step 5 changes directory:
go back to the root after it. `lake build` is not needed here.

| | Command | Time | A correct result |
|---|---|---|---|
| 1 | `uv sync` | 2 s | exit 0 |
| 2 | `uv run python research/milestone-burgers/end_to_end.py --check` | 2 min 5 s | `END_TO_END.md: up to date`, exit 0 |
| 3 | `uv run python -m physverify.spec.convergence specs/burgers.json --scheme godunov --run tests/fixtures/clawpack/setup_fixed_step.py` | 2 s | COVERED up to t = 1/2, error at most 0.1715, measured 0.02943, exit 0 |
| 4 | `uv run python -m physverify.spec.convergence specs/burgers.json --scheme godunov --run tests/fixtures/clawpack/setup_corrected.py --arg q_l=2 --arg q_r=1 --arg N=200 --arg efix=True` | 2 s | COVERED up to t = 1/2, error at most 0.1151, measured 0.006663, exit 0 |
| 5 | `cd lean && lake exe cache get` | 4 min 35 s | downloads Mathlib; exit 0 |
| 6 | `uv run python research/milestone-burgers/check_godunov.py` (Lean) | 1 min 41 s | five axiom lines, then `checked: BurgersGodunov.Spec.spec_godunov_H2_to_H6`, exit 0 |
| 7 | `uv run python research/milestone-burgers/check_jump_time.py` (Lean) | 2 min 23 s | eight files, each `exit 0`, exit 0 |
| 8 | `uv run python research/milestone-burgers/check_entropy_solution.py` (Lean; fan and shock are entropy solutions) | 2 min 18 s | seven files, each `exit 0`, exit 0 |

In steps 6 to 8 every axiom line must read `[propext, Classical.choice, Quot.sound]`, Lean's standard three. The committed Lean
records are the `*.check.json` files; the run we made for this page is in [cold-repro.md](cold-repro.md).

**What may look wrong and is not.**
- Step 4 prints two verdicts. "Our bound for one jump" is COVERED and decides. The cited theorem is NOT COVERED, because it asks for a
  fixed step (H7) and this run varies it.
- Pass all four `--arg`s: `q_l` and `q_r` have no default, and `N` and `efix` default to 500 and False, not the notebook's values. For the other
  two data use `q_l=1`, `q_r=2` (at most 0.1151, measured 0.01639) or `q_l=-1`, `q_r=2` (at most 0.3451, measured 0.03767).
- `END_TO_END.md` contains REFUTED rows and setups answered NO. They are results; its Findings explain them.
- `transcription.json` says `"verdict": "mismatch"`. That is about our wording for `cfl_max` < 1, since corrected; the 5,120 cases agree.

## Which file answers which question
**Results and arguments**
- What does the whole chain say, from the spec to each verdict? [END_TO_END.md](END_TO_END.md), written by `end_to_end.py`.
- What is the bound for one jump, and its proof on paper? [NOTEBOOK_RUNS_STATEMENT.md](NOTEBOOK_RUNS_STATEMENT.md).
- What do H1 to H11 mean, and which theorem is cited? [CONVERGENCE_SCOPE.md](CONVERGENCE_SCOPE.md).
- Why do jump data fit the cited theorem? [H10_REDUCTION.md](H10_REDUCTION.md) (argued).
- What about variable steps in general? [VARIABLE_DT_STATEMENT.md](VARIABLE_DT_STATEMENT.md), an older second proof that the code does not use, and
  its quoted sources, [VARIABLE_DT_SOURCES.md](VARIABLE_DT_SOURCES.md).
- Could the cited theorem be proved in Lean? [PROOF_FEASIBILITY.md](PROOF_FEASIBILITY.md).
- Which printed claims did we start from? [CLAIMS.md](CLAIMS.md), the same as data in `claims.json` (made by `build_claims.py`, which needs a
  copy of the notebook's repository), and [FLUX_EQUALITY.md](FLUX_EQUALITY.md), the claims that two flux formulas agree.
- How did this page's commands run? [cold-repro.md](cold-repro.md).

**Lean, the flux** (records: `Godunov.check.txt`, `GodunovSpec.check.json`, `MaxPrinciple.check.txt`, `MonotoneEstimates.check.txt`)
- `Godunov.lean`: H2 to H6. `SpecReader.lean` and `GodunovSpec.lean.in`: the same about the bytes of the spec; checked by `check_godunov.py`.
- `MaxPrinciple.lean`: the maximum principle behind H6. `MonotoneEstimates.lean`: grid estimates for the feasibility note.

**Lean, the bound for one jump** (each `X.lean` has its record `X.check.json` and the script named)
- `VariableDt` (`check_variable_dt.py`): two runs with the same varying steps. `NotebookRuns` (`check_notebook_runs.py`): signs, inflow and window.
- `NotebookCfl` (`check_notebook_cfl.py`): the CFL bound under an idealised step control, for the second proof only.
- `FanRate` (`check_fan_rate.py`) and `ShockRate` (`check_shock_rate.py`): the error against the fan and the shock.
- `JumpRun` (`check_jump_run.py`): the bound for PyClaw's transcribed step. `JumpTime` (`check_jump_time.py`): the same at the time asked for.
- `EntropySolution` (`check_entropy_solution.py`): fan and shock are entropy solutions.

**Tests of the argument** (they prove nothing)
- `notebook_runs.py`: the tables of runs. `notebook_control.py`: the step control on them. `notebook_lengthening.py`: the proof's inequalities.
- `transcription_check/transcription.json`: PyClaw's step against our transcription; its inputs are listed in `transcription.json.clean.json`.
