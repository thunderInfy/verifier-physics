# Fix 1: the judged run, fixed before any code change

Written and committed on 2026-12-01 as the first commit of its branch, before any file under `physverify/` was
changed and before any case of the seed below was asked of the checker or of a solver. The branch makes one batch
of changes to the checker (`physverify/`, a key path of the measured Lean store):

1. Tadmor's entropy check works on Q = [psi] - [v] F (a polynomial) instead of building F* = [psi]/[v];
2. an entropy pair with q' != eta' f', or with eta'' < 0 somewhere, is ill-posed input, answered with an exact
   rational witness (not a bare UNKNOWN);
3. the witness search of `positivity` (and of every check the audit finds doing the same) skips points where a
   denominator of the spec vanishes;
4. a claim over an empty range or with a bound of the wrong sign is ill-posed, never VERIFIED, and never an
   exception (the empty-set family and the reversed `tvd_cfl` of docs/FAULTS.md);
5. inputs past fixed size bounds are refused ("outside the checker's bounds"), never left without an answer.

The changes follow from the analysis of the 20 UNKNOWN cases of the full run ([RESULTS_FULL.md](../RESULTS_FULL.md));
they are judged here, on cases not drawn before.

## 1. The cases

`benchmark/differential/gen.py` unchanged, with the parameters of the full run ([PREREG_FULL.md](../PREREG_FULL.md):
the same pools, the same 8 kinds, the same counts per kind, the same 2/5 perturbed share, 30 emptying spellings),
called as `gen.cases(20261202)`. The seed **20261202** was fixed by the leads in the brief of this branch, not
chosen by us. The pools are finite, so some cases of this seed are specs the full run (seed 20261201) also drew;
how many, and how many of them are among the 20 UNKNOWN cases of the full run, is reported, and they are not
removed.

## 2. How the run is made

Per case, as `full.py` does it (`run.run_case`: the denominator questions, the sentence of `encode.py` asked of
z3 and cvc5, each query in its own process, 60 s wall clock, 2 GB address space; the comparison table of PREREG.md
with the two rows of PREREG_FULL.md), from a new script `fix1/run_fix1.py` (`full.py` is not edited). The solvers
do not depend on the checker, so each sentence is asked once and the outcome is compared with two checker columns:

- **at e91b53f**: `physverify/` of the commit e91b53f (main when this branch started), run from a `git worktree`
  of that commit, in its own process per case;
- **after the fix**: `physverify/` of this branch's head when the run is made.

The retry of PREREG_FULL.md is kept: every case where a solver timed out is asked once more by that solver with
300 s, in case order, within 60 minutes of wall time; reported apart, it changes no count of the main table.

The checker's answer is stored with its verdict and the detail of the claim (its reason), so the UNKNOWN cases can
be put in classes by their stated reason (section 3).

## 3. What is judged, and the bars

On the 486 compared cases (`purpose: compare`) unless said otherwise:

(a) **0 disagreements** between the checker after the fix and the solvers (`DISAGREEMENT` or an `INCONSISTENT`
    verdict; the full run had 0). Met iff 0.

(b) The number of compared cases where the checker says UNKNOWN and the solvers decide a sentence of relation
    `equivalent` (both decide it the same way, or one decides it and the other has no answer), at e91b53f and
    after the fix, on the same cases, by class of the checker's reason:
    - **A, missing procedure**: `entropy_stable_tadmor` UNKNOWN whose reason is neither C nor pair-invalid (the
      division by [v] refused, no certificate and no point found, a fragment refusal);
    - **C, witness at a vanishing denominator**: the reason is a withdrawn witness (`witness not confirmed by
      replay`, or `not counted as a refutation: the spec divides by ...`);
    - **pair-invalid**: the reason names the entropy pair (`not an entropy pair`, `eta'' >= 0`, or after the fix
      the ill-posed pair with its witness);
    - **other**: anything else.
    Expected: A and C fall. No bar is set on the size of the fall; both columns and the difference are reported.

(c) **Pair-invalid inputs**: the number of compared cases where the checker after the fix answers that the
    entropy pair is ill-posed with an exact witness (a rational u where q' - eta' f' != 0, or where eta'' < 0).
    Counted, no bar; at e91b53f the number is 0 by construction (no such answer exists there).

(d) **The power table** (`benchmark/differential/power.py`, the 16 known faults) still catches 16 of 16 when run
    with the checker after the fix where it reads the checker of main. Met iff 16 of 16.

(e) **The empty-set sweep**: the 18 strict xfails of `tests/test_empty_set_sweep.py`
    (`test_a_claim_over_an_empty_set_is_not_verified`) pass, their marks removed, and no input of the sweep reads
    VERIFIED wrongly (every input that reads VERIFIED on the working tree is in ONE_POINT or NOT_READ of that
    test). Met iff both.

(f) **The no-answer sweep** (`tools/no_answer_sweep.py`, its probes, 10 s per probe): every probe gets a verdict
    or a refusal within 10 s on the working tree. Met iff no probe is without an answer.

(g) **No stored verdict elsewhere changes** (the committed result files the test suite recomputes) except those
    listed in the report one by one with the reason. Met iff every change is listed and explained.

Also reported, without a bar: the 30 emptying spellings, by checker answer at e91b53f and after the fix (after
the fix none should read VERIFIED or raise); the checker's seconds per case in both columns.

## 4. What is not changed after the run

The seed, `gen.py`, `encode.py`, `run.py`, `full.py` and this page. If a disagreement is found, it is reported
with its spec, witness and both columns, and not fixed in the counts. A fault found in `run_fix1.py` itself (the
script, not the checker) is fixed and listed in RESULTS_FIX1.md with what it changed.

## 5. Files

`fix1/PREREG_FIX1.md` (this page), `fix1/run_fix1.py` (the run: `--solvers` (solvers and the e91b53f column),
`--retry`, `--after` (the column after the fix), `--render`), `fix1/rows_fix1.jsonl`, `fix1/retry_fix1.jsonl`,
`fix1/after_fix1.jsonl` (working files, resumable), `fix1/results_fix1.json`, `fix1/RESULTS_FIX1.md`, and
`tests/test_differential_fix1.py`, which recounts the numbers of RESULTS_FIX1.md from the rows.
