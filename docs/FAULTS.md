# Faults found and fixed

One row per fault in the checker, its labels or its documentation that we know of. "Seen by a user" is what
the tool or the text said while the fault was there. Mutation-run findings are below the table.

| Date | What was wrong | Seen by a user | Fix, and what pins it | Status |
|---|---|---|---|---|
| 2026-11-26 | The Lean statement for `el_equations` `VERIFIED` was a ∀ over a domain that could be empty | `r > 0, r < 0` made any equations `VERIFIED` | `d7e0cf0`: the judge supplies a rational point of `D`; claim `pendulum-empty-domain` must be `UNKNOWN` | fixed |
| 2026-11-26 | Lean's total functions (`x/0 = 0`, `x^(1/2) = 0` and `sqrt x = 0` for `x < 0`) let a certificate or a counterexample hold through a junk value | `k x^(1/2)` on `x ≠ 0` `VERIFIED`; an oscillator with `ω = sqrt(k/m)` and no `k > 0` `REFUTED`; the pendulum with `l > 0` left out `REFUTED` (at `l = 0`, `θ̈ = 1`) | `d7e0cf0`, `db895ba`: `PhysOK` in both statements; the three ill-posed claims in `claims/` must be `UNKNOWN`; `tests/test_lean.py` | fixed |
| 2026-11-26 | The shock-speed study measured over [0, T], which includes an O(dx) start-up offset | every scheme, conservative ones included, showed an O(dx) speed error | `55e801b`: late-window slope at three levels; `tests/test_schemes.py` | fixed; the [0, T] number is still printed, labelled |
| 2026-11-27 | A claim verdict's label dropped the caveats of the checks it rests on | the Roe entropy verdicts read `exact` or `proven (Lean)` without "semi-discrete inequality only, time stepping not certified" | `fd50bf8`; `tests/test_lean_caveat.py` | fixed |
| 2026-11-28 | A `MALFORMED` finding did not make the report `MALFORMED` | an ill-dimensioned theory had the headline `NOT_REFUTED`, and other checks ran on it | `392c3ff`, `cf5f7de`; receipts before and after in `theories/receipts/` | fixed |
| 2026-11-28 | Verdicts that use DE440-derived data did not say that the data depend on general relativity | the assumption list of a trajectory or Kepler verdict lacked it | `af7aa9c`: `caveats` field in the data files, printed with every verdict that uses them | fixed; no verdict changed |
| 2026-11-29 | mpmath 1.4.1 `iv.exp` and `iv.log` can return an upper endpoint below the true value (up to 2.2e-4 ulp in the cases found), and the printed assumption said they enclose. Found by a directed test of the interval library against exact rational references (`tests/test_iv_rounding.py`) | the front-page refutation was first produced by the unpadded code; its verdict and printed box are the same with the pad, and a replay of its 200 steps found 0 of 21,600 endpoints on the wrong side | `3e47194`: results of exp, log and rational powers padded by a relative 2^(4 − prec), and the assumption line says so; `tests/test_iv_rounding.py` | stopgap; that the pad suffices is tested, not proven ([theories.md](theories.md)) |
| 2026-11-29 | The label of an unreplayed exact verdict read "Lean certificate pending", which promised a certificate | that label on every exact-Python verdict | `4a59c73`: `exact (Python Fraction arithmetic; not replayed in Lean)`; `tests/test_lean_caveat.py` | fixed; frozen result files keep the old string |
| 2026-11-29 | A spec that divides by an identically zero expression was judged. The first case was a parser fault: `harten._rational` read a negative power of zero as a product, so x/(0^(-1)) evaluated as 0. Found by the work that followed our mutation testing: while reading the surviving mutants and writing witness tests for them; no mutant flagged it | a false `VERIFIED` (`tvd_harten`, `tvd_under_cfl`) for a flux defined at no state; verdicts on other schemes with a value at no state | `540f739`, then `4e27cae` and the commits after it (`physverify/defined.py`); `tests/test_division_by_zero.py` | fixed: one `UNKNOWN` row |
| 2026-11-29 | A spec that divides by something that vanishes at some states was judged with no word about it | `VERIFIED` rows with no assumption about the denominator; `depth_positivity` `REFUTED_EMPIRICALLY` from a NaN; an infinite error read as superconvergence (`SUSPICIOUS`); a stated-identity refutation at a point where the expression is undefined; exceptions from three checks | `865e521`, `cd56498`, `87e4587`, `5a88c01` and neighbours; `tests/test_partial_domain.py` | fixed ([schemes.md](schemes.md#denominators)); what is not written as a division is still not seen |
| 2026-11-29 | A PDE flux equal to the shallow-water flux only after cancelling a denominator (`(…)*(m/m)`) was taken for it | Riemann studies compared the run with the exact solution at states (m = 0) where that flux has no value | `cdb1a9c` | fixed: `UNKNOWN` |
| 2026-11-29 | The TV-search candidate list yielded one state twice per n, so a failed search counted 75 states of which 73 were distinct | 750 pairs reported for `ssp_violation` where 730 were distinct | `80958ca`: 584 pairs (730 for `ssp_violation`), printed by the check; `tests/test_ssp.py` | fixed; no verdict changed |
| 2026-11-29 | This text said superbee's TVD theorem "is stated but does not replay"; the stored measurement has the theorem accepted | a stale sentence | `80958ca` ([class-theorems.md](class-theorems.md)) | corrected |
| 2026-11-29 | This text called the ENO jump bound 7/2 "our computed maximum, not a published constant"; it is published, as an upper bound (Fjordholm, Mishra and Tadmor 2013, Theorem 4.5) | wrong statement in three places | `e2ebdb6` ([reconstruction.md](reconstruction.md)) | corrected |
| 2026-11-29 | Benchmark descriptions let "blind" and "read" be taken for human readers under enforced separation | the benchmark sections of the README and the paper | `benchmark/WHO_READ_WHAT.md` ([benchmarks.md](benchmarks.md)) | corrected; several roles are "not recorded" and stay so |
| 2026-11-30 | The claim-kinds table said a gloss is "a reading a person chose, checked by review"; the glosses were written by us in an automated session and reviewed by no one | that sentence above the table | `tools/readme_kinds.py` writes the corrected sentence; `tests/test_docs.py` | corrected in README and docs; `physverify/claimkinds.py` still generates the old sentence (the file is pinned by the frozen reading-policy scorer) |
| 2026-11-30 | The front page said "Newtonian gravity passes the same check"; the run prints `NOT_REFUTED` with one finding `UNKNOWN` (the enclosure overlaps the observation) | a verdict word the tool does not print | `README.md` | corrected |
| 2026-11-30 | The FTCS paragraph said "only the exact check sees the instability" without its scope; at the spec's dt/dx = 4/5 the study prints `REFUTED_EMPIRICALLY` | an unscoped sentence | scoped to dt/dx = 1/2, T = 1/4, where the study prints `NOT_REFUTED` ([schemes.md](schemes.md#order-and-stability-of-linear-schemes)) | corrected |

## Blind spots of the tests (no wrong verdict on main)

A mutant (the checker, broken on purpose) gave a wrong or lost verdict (lost: none where main decides) and no
test noticed. Main answered correctly; no checker code changed. Each was closed post hoc, by a test written
after the survivor was read, by one automated session. 10 of 58 holes read, 57 closed (`benchmark/mutation/`).

- `ssp.py`, two wrong (`b279e70`): central flux with forward Euler unrefuted below CFL 1; a property judged by
  another's violation.
- `checks.py`, one wrong (`b279e70`): a coefficient with a free symbol read as a polynomial in nu.
- `harten_class.py`, `exactlp.py`, two wrong, one lost (`9bb8589`): a forged Farkas certificate (negative
  remainder) accepted; a denominator root beyond the coefficient ratios missed; a class with a gap unrefuted.
- `limiter.py`, two wrong, two lost (`c0b7c9b`).

Known open faults are not in this table; they are under "Known limits" in the [README](../README.md) and in the
"assumed, not proven" lists of each file here.
