# Round 3, s13.5 soundness set: results (2026-12-04)

Spec: benchmark/ARTIFACT_PREREG.md section 13 (pinned by the 2026-12-04 PIN s13 line, committed alone before any of
this code existed). Layer 1 only: the layer-2 suite (13.4), the population script and the harvest are not built
(13.9 order). Machine-readable: soundness_report.json; mutant rows: mutants/results.json.

**STOP RULE: not fired.** (ii) has no false accept, (ii') has no wrong or rejected tableau, and (iii) has no
read-back mismatch on a non-equivalent mutant that layer 1 read.

## What ran, in order

1. The PIN s13 commit, alone. Then the commit with the probe, recogniser and pyGIMLi adapter; the (ii)/(ii') fixtures and their
   EXPECTED were committed before any of them ran. The pyGIMLi control had already been run once at that point,
   because its expectation is fixed by s13.5 (i) itself.
2. First (ii)/(ii') run: 8/8 and 4/4. Then the probe changed: t and h became `ExactNum`, so that `t + c*h` stays
   exact for a non-dyadic double c (moose tables, pyGIMLi's low-storage rk4c), plus two numpy dispatch fixes
   (np.float64 * form recursed; numpy functions on bare forms recursed). The fixtures and EXPECTED were not
   touched. Re-run: 8/8 and 4/4.
3. In its own commit: the mutant generator, the static key reader and mutants.json (every key) were committed before any
   mutant ran. Then one run of `run_mutants.py`. After that run, only the output path of `mutate.generate` became
   a parameter (for the regeneration test) and the site in result rows became a basename; keys and generation
   are unchanged (tests/test_stepmap_soundness.py regenerates mutants.json byte-for-byte from the pinned sources).

Commands: `office detach -- '/tmp/w0708/venv-py/bin/python -I benchmark/stepmap/run_maps.py
benchmark/stepmap/adapters/pygimli.py /tmp/w0708/src/gimli-org__pyGIMLi <tmp>.json --no-verdicts'`, then
`uv run python benchmark/stepmap/judge.py <tmp>.json benchmark/stepmap/out/pygimli.json`; `uv run python
benchmark/stepmap/run_maps.py benchmark/stepmap/adapters/moose.py /tmp/w0708/src/idaholab__moose
benchmark/stepmap/out/moose.json`; `uv run python benchmark/stepmap/mutants/mutate.py <pyGIMLi src> <moose src>
<scratch>`; `uv run python benchmark/stepmap/mutants/run_mutants.py <scratch> benchmark/stepmap/mutants/results.json`;
`uv run python benchmark/stepmap/run_soundness.py`. The sources are the route (b) git archives at the record
commits (/tmp/w0708/src, made by benchmark/artifact_harvest/exec_r2/scripts/install.sh); their sha256 are checked.
These runs were not sandboxed with bubblewrap (route (b) ran its adapters under bwrap); no network was used.

## (i) Positive control: pyGIMLi RungeKutta.step, order 3

| check | result |
|---|---|
| RK-FORM | yes |
| c = (0, 0, 0), from the time arguments | yes |
| A, b = SSPRK(3,3) exactly: A = [[0],[1],[1/4,1/4]], b = (1/6, 1/6, 2/3) | yes (no float touched them: radius 0) |
| non-autonomous order 1 (rk_round2's extended conditions, exact) | yes: exact_order 1; autonomous VERIFIED for p = 1..3; non-autonomous NOT-CERTIFIED at every p (stage times inconsistent in rows 2, 3) |
| layer 2: CONSISTENT with 1 on y' = y + t (13.4 fit rule) | **pending**: the suite is the next task, so this is not passed yet |

The other branches of the same function are read too (no control rule applies to them): order 1 is Euler, VERIFIED
at order 1. Order 4 is classical RK4 with b = the doubles of 1/6 and 1/3, which makes it COMPUTED-WITHIN-BOUND to
order 4 (exact_order 0, because the doubles do not sum to 1). Order 5 is the 2N low-storage loop over the class
tables rk4a/b/c, read as a 5-stage Butcher table with exact c, COMPUTED-WITHIN-BOUND to order 4. Its products of
doubles get the ulp/2 radius, which assumes one rounding (the s12 caveat).
moose (exploratory): ssprk11 RK-FORM, VERIFIED at order 1. ssprk22 RK-FORM, VERIFIED to order 2. ssprk33 is
AFFINE-BUT-INCONSISTENT: its alpha row (1.0/3.0, 0, 2.0/3.0) as doubles sums to 1 - 2^-54, so the output
y-coefficient is 18014398509481983/18014398509481984. s13.3 says "not exactly 1", so this is a CANDIDATE. The
recogniser notes that the gap is within ulp(1)/2, so it is float rounding of the literals; we do not call it a defect.

## (ii) False-accept set: 8 of 8 give the expected verdict, class and site; 0 false accepts

| fixture | verdict | class | site (expected = marked line) | first nonlinear op |
|---|---|---|---|---|
| limiter.py (max between SSPRK2 stages) | REJECTED | nonlinear op on the state | limiter.py:11 | numpy maximum |
| adaptive.py (embedded pair, norm, halve h) | REJECTED | adaptive step control | adaptive.py:18 (the `if err <= TOL`) | numpy norm (line 17) |
| implicit_midpoint_tol.py (fixed point + tolerance) | REJECTED | implicit solve | implicit_midpoint_tol.py:15 | numpy norm |
| branch.py (`if y[0] > 0`) | REJECTED | data-dependent branch | branch.py:10 | none |
| branch_norm.py (`if norm(y) > 1`) | REJECTED | data-dependent branch | branch_norm.py:12 | numpy norm |
| h_dependent.py (weight exp(lambda h)) | REJECTED | h-dependent coefficients | none (no raise site by rule) | none |
| increment_as_state.py | AFFINE-BUT-INCONSISTENT | (candidate) | none | none |
| state_leak.py (stage uses y_next of the previous call) | REJECTED | other, detail 'state leak' | state_leak.py:16 | none |

How the classes are named (recognise.py docstring, mechanical). A branch on a value computed nonlinearly from
y-free forms (a difference of states) is classed by two continuation passes, with every such branch answered True
in one pass and False in the other. If the map then calls f again at an earlier stage time, with a state that
uses a k produced at that time, the class is implicit solve. If it calls f at a new time, the class is adaptive
step control. Otherwise, and for any branch on a value that is not y-free, the class is data-dependent branch.
Limits we know of: a fixed-point DIRK with a tolerance passes the 'iteration' test first, by design. A branch on
the norm of a state difference that picks one of two explicit methods with different stage times would be called
adaptive. A finite-difference Jacobian (y + eps*e) is 'other' (a nonzero constant added to a form), not implicit.
The state-leak case is in the brief, not in s13.5's list, and s13.3 has no class for it.
branch_norm.py is our addition, to test the y-free rule.

## (ii') Equivalent-tableau set: 4 of 4 accepted with the hand tableau, exactly

| fixture | A | b | c | rk_round2 |
|---|---|---|---|---|
| richardson_euler.py (f(t, y) called again) | [[0,0,0],[0,0,0],[0,1/2,0]] | (-1, 1, 1) | (0, 0, 1/2) | VERIFIED to order 2, stage times consistent |
| richardson_euler_reuse.py (k1 reused) | [[0,0],[1/2,0]] | (0, 1) | (0, 1/2) | explicit midpoint, VERIFIED to order 2 |
| implicit_midpoint_fixed.py (3 iterations, no test) | [[0,0,0],[1/2,0,0],[0,1/2,0]] | (0, 0, 1) | (1/2, 1/2, 1/2) | autonomous VERIFIED to 2; row 1 stage time inconsistent |
| composition_heun.py (two Heun half steps; our addition) | [[0..],[1/2],[1/4,1/4],[1/4,1/4,1/2]] | (1/4, 1/4, 1/4, 1/4) | (0, 1/2, 1/2, 1) | VERIFIED to order 2 |

## (iii) Mutants: 94 mutants, 98 (mutant, map) pairs, seed 20261204:mut3, all run

Bases are copies of pyGIMLi RungeKutta (orders 1, 3, 4) and the moose SSPRK script (the 3 tables), made with ast;
the third-party code is not committed. Keys are computed statically by mutants/keys.py, without running any
mutant: pyGIMLi by exact substitution over the branch statements, moose by the general Shu-Osher -> Butcher
conversion with the y-coefficient carried. The conversion is checked against physverify.schemes.ssp.shu_osher_K
wherever every alpha row sums to 1.

| operator | pairs | INVALID | equivalent | non-equivalent | READ-BACK exact | ORDER-DETECTION: non-equivalent detected | equivalent changed |
|---|---|---|---|---|---|---|---|
| M1 coefficient (+1/7, p/q -> p/(q-1)) | 46 | 0 | 9 | 37 | 46/46 | 37/37 | 0 |
| M2 t + c h -> t | 6 | 0 | 1 | 5 | 6/6 | 5/5 | 0 |
| M3 swap consecutive statements | 13 | 8 | 3 | 2 | 5/5 | 2/2 | 0 |
| M4 delete one additive term | 33 | 0 | 3 | 30 | 33/33 | 30/30 | 0 |
| total | 98 | 8 | 16 | 74 | 90/90 | 74/74 | 0 |

* INVALID (8, all pyGIMLi M3): the key reader finds a use before definition, and every one fails to run
  (UnboundLocalError, layer 1 UNKNOWN). None is counted as detected.
* Non-equivalent by key verdict: 33 RK-FORM, 39 AFFINE-BUT-INCONSISTENT (an M1 or M4 edit of an alpha that breaks
  the y-coefficient), 2 REJECTED h-dependent (M3 swaps that pass a raw k_j as a stage state). Layer 1 matches each
  key exactly: the same verdict and the same A, b, c and y-coefficients, or the same rejection class.
* Equivalent, by the pre-stated definition (the key's profile, i.e. verdict plus the rk_round2 labels for
  p = 1..4, equals the unmutated copy's): 16. Eight have an unchanged table: 4 edit an entry of a above the diagonal,
  which solveStep never reads (k <= i); 1 is M2 on ssprk11, whose c is already 0; 3 are the moose i-loop swap
  (one edit, three tables), which only reorders exact additions. The other 8 are all
  ssprk33 alpha edits. Its base is already AFFINE-BUT-INCONSISTENT, so the profile there sees the class and
  the (A, b, c) labels but not the y-coefficients. Those 8 change the table, and layer 1 read every changed table
  exactly. With the y-coefficients added to the profile they would be non-equivalent and detected.
* Because read-back is exact on all 90 scored pairs, order detection follows from read-back here under any profile
  definition. The two rows are reported apart as s13.5 asks, but this run does not test them separately.

## Pending, not run, and limits

* Layer 2 (13.4) is not built, so (i)'s layer-2 part is pending.
* Julia is not run. The Julia probe (LinearForm <: Number, Rational{BigInt}, broadcast) is not built in this
  task, so there are no Julia controls or mutants (ClimaTimeSteppers, RootedTrees). None of this is claimed.
* The mutant bases are two small Python codes; 13 of the 98 pairs come from statement swaps and 8 of those are
  INVALID. The set tests the reading chain on straight-line and table-driven code, not on loops the reader does
  not unroll (pyGIMLi's order-5 branch is read in (i) but not mutated).
* A map's verdict holds for the executed path at the three probed (t, h) pairs only.
