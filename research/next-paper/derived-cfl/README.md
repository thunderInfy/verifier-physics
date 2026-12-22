# A time-step bracket with a checkable certificate, repaired

**The general checker is known to be unsound:** at exit codes 5 and 6 it can print an upper number for a failing case
where the formulas are not defined. `reports/referee-2-repaired.md` gives an example. We have not repaired it. The
result for `problem.json` is not affected.

`derive_bound.py` takes a finite-volume scheme as formulas and brackets the supremum of the time steps for which one step
keeps a density or depth positive. `derive` searches for a certificate, and `check` is the part that has to be right.

**We repaired this program after the blind run that produced it, and after seeing counterexamples.** The original
`check` accepted false certificates, so the original failed that run's success criteria on soundness. The
repaired copy is not a second attempt at those criteria. No bound here is claimed to be sharp.

`RUN_REPORT.md` reports the blind run: the bars we fixed before it, what happened, and why it missed them.

| file | content |
|---|---|
| `original/derive_bound.py` | the original, unchanged |
| `derive_bound_repaired.py` | the repaired copy |
| `ARGUMENT.md` | why a passed check is a proof, step by step, and what it assumes |
| `ROE_BOUND.md`, `roe_identities.py` | the argument for one certificate (Roe's scheme), and its identity checks |
| `fixtures/` | six false certificates (A to F), and the problem and certificate for Roe's scheme |
| `reports/` | the reports of two blind readers, unchanged |
| `independent_audit.py` | the second reader's replay of the certificate for Roe's scheme, unchanged |

The tests are in `tests/test_derived_cfl_check.py`.

## What was wrong and what changed

| | fault in the original `check` | now |
|---|---|---|
| A | dropped an outer cell for every sign case after testing the first case only | each case needs its own constraint that excludes the cell |
| B | `"kind": "zero"` accepted a speed that can vanish | only cell proofs are accepted |
| C | a float in the scaling test could make two different degrees equal | exact fractions; JSON floats are refused |
| D | assumed, without saying so, that the admissible set is open and the formulas are defined | tested by a simple sufficient rule; otherwise the verdict is `conditional`, with the expressions listed |
| E | returned success without an upper number | separate verdicts and exit codes |
| F | never evaluates the physical flux or the unused flux entry at the failing case, so the upper number can be false | **not repaired** |

A second blind reader found F in the repaired copy. We had decided in advance to stop repairing if that happened. The original
has the same fault, and passes `false_F.json` with exit code 0.

What each exit code of the repaired copy supports:

| exit code | lower number | upper number |
|---|---|---|
| 0 passed | no false certificate known | no false certificate known |
| 1 failed | nothing | nothing |
| 4 no upper number | sound | none |
| 5 no lower number | none | **unsound** |
| 6 conditional | sound only under the printed condition, which is not tested | **unsound** |

At 5 and 6 the program still prints "certified by the failing case", and its file header says the upper number is
certified at both. Don't rely on either. "Sound" here means by the written argument and one reader's audit, not by a machine proof.

`problem.json` is not affected. It gives exit code 0, every divisor and radicand in it passes the regularity test, and the
second reader verified both numbers separately.

- **Changed functions:** `check_scaling`, `walk_outer`, `check_lower`, `check`, `check_data`.
- **New functions:** `excluded_by`, `exact`, `no_duplicates`, `check_form`, `positive`, `guarded`, `show`, `irregular`.
- The file header also changed. Every other function is identical to the original.

## The two reports

| report | program it read | sha256 of the report |
|---|---|---|
| `reports/referee-1-original.md` | `original/derive_bound.py`, the same bytes | `de8979c45b7d9abfc7c0c94646bf3b2404d795aae3aee2d26d4591cbf1548c43` |
| `reports/referee-2-repaired.md` | `derive_bound_repaired.py`, under the name `check_bound.py` | `93d8b37fa870e797ac833273320a349442e70fe1eb9f150da8a222e3bd4e1c71` |

The second reader's copy had a neutral file header and differed from ours in four comments. The code was the same. Its line
numbers are about 4 lower than ours. They had `ARGUMENT.md` as it was then, without the remarks about the original and the repair.

## The second reader's replay

`independent_audit.py` checks the proof cells of the lower number. Run it in `fixtures/`, because it opens
`certificate.json` in the current folder:

    python3 ../independent_audit.py

- The second reader wrote it, from formulas they derived by hand. It imports nothing from our program.
- It does not read `problem.json`. So it checks the certificate against the hand formulas, not against the bytes of the problem.
- It relies on `assert`. Never run it with `-O`, which switches every check off.
- It does not cover the upper number. The reader checked that separately, and the code is not here.
- The file was rebuilt from the log of the reader's session. Its sha256 is
  `7c67a53e0980bdd3c1aefd6acd74489519bde6290b5bfa46f88f0e7a63805165`.

The last line should show 12 outer cells, 6 dropped cells, and leaves of three kinds: 919 (`p`), 2070 (`excl`) and 916 (`m`).

## Effect on the search

We did not change or tune the search, and we have not run it since the repair. It shares `check_scaling` (now exact)
and `check_lower` (its self-check). So `derive` can now produce, or stop on, certificates that `check` refuses:

- it still writes `"kind": "zero"` certificates when it finds nothing better, and `check` refuses them;
- it chooses dropped outer cells by the first case only, so its self-check can refuse the result;
- `selftest` still expects the old exit codes, so some of its problems (such as `constant` and `hll`) should now report a mismatch.
