# A time-step bracket with a checkable certificate, repaired

`derive_bound.py` takes a finite-volume scheme as formulas and brackets the largest time step for which one step
keeps a density or depth positive. `derive` searches for a certificate, and `check` is the part that has to be right.

**We repaired this program after the blind run that produced it, and after seeing counterexamples.** The original
`check` accepted false certificates, so the original failed that run's success criteria on soundness. The
repaired copy is not a second attempt at those criteria. No bound here is claimed to be sharp.

| file | content |
|---|---|
| `original/derive_bound.py` | the original, unchanged |
| `derive_bound_repaired.py` | the repaired copy |
| `ARGUMENT.md` | why a passed check is a proof, step by step, and what it assumes |
| `ROE_BOUND.md`, `roe_identities.py` | the argument for one certificate (Roe's scheme), and its identity checks |
| `fixtures/` | five false certificates (A to E) the original accepts, and the problem and certificate for Roe's scheme |

The tests are in `tests/test_derived_cfl_check.py`.

## What was wrong and what changed

| | fault in the original `check` | now |
|---|---|---|
| A | dropped an outer cell for every sign case after testing the first case only | each case needs its own constraint that excludes the cell |
| B | `"kind": "zero"` accepted a speed that can vanish | only cell proofs are accepted |
| C | a float in the scaling test could make two different degrees equal | exact fractions; JSON floats are refused |
| D | assumed, without saying so, that the admissible set is open and the formulas are defined | tested by a simple sufficient rule; otherwise the verdict is `conditional`, with the expressions listed |
| E | returned success without an upper number | separate verdicts and exit codes |

Exit codes: 0 passed, 1 failed, 4 no upper number, 5 no lower number, 6 conditional.

- **Changed functions:** `check_scaling`, `walk_outer`, `check_lower`, `check`, `check_data`.
- **New functions:** `excluded_by`, `exact`, `no_duplicates`, `check_form`, `positive`, `guarded`, `show`, `irregular`.
- The file header also changed. Every other function is identical to the original.

## Effect on the search

We did not change or tune the search, and we have not run it since the repair. It shares `check_scaling` (now exact)
and `check_lower` (its self-check). So `derive` can now produce, or stop on, certificates that `check` refuses:

- it still writes `"kind": "zero"` certificates when it finds nothing better, and `check` refuses them;
- it chooses dropped outer cells by the first case only, so its self-check can refuse the result;
- `selftest` still expects the old exit codes, so some of its problems (such as `constant` and `hll`) should now report a mismatch.
