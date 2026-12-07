# Round 5: the OUT OF DOMAIN `other` claims, sub-coded

Report-side reading of the 49 claims in benchmark/adapters_r5/QUEUE.json `no_adapter` whose 15.A5 reasons include
`other` (41 with `other` as the first, counted code; 8 where it follows another first code). It changes no verdict,
prediction, threshold or pinned file.

- SUBCODES.md: the closed set of 6 sub-codes, committed before any claim was assigned.
- ood_other.json: one row per claim (claim key, repo, slots the resolved claim came from, function, scheme, first
  code, all codes, whether the writers disagreed on method_class, sub-code, one-sentence reason quoting the claim).
- FIPY_W1_CITATION.md: why usnistgov/fipy w1 claim 0 cites lines 169-176 of a 151-line file.
- tests/test_ood_other_r5.py: the JSON covers exactly the QUEUE.json claims carrying `other`, the first codes match,
  every sub-code is defined in SUBCODES.md, and the table below matches the JSON.

| sub-code | first code `other` | `other` not first | total |
|---|---:|---:|---:|
| `implicit_labelled_other` | 14 | 2 | 16 |
| `multirate` | 8 | 0 | 8 |
| `euler_labelled_other` | 7 | 0 | 7 |
| `needs_problem_structure` | 5 | 4 | 9 |
| `relaxation_rk` | 4 | 0 | 4 |
| `no_scheme_stated` | 3 | 2 | 5 |
| total | 41 | 8 | 49 |

The 8 where `other` is not first: code-saturne/code_saturne#1 (no_function_named; implicit_labelled_other),
cselab/aphros#1 (compiled; no_scheme_stated), cselab/aphros#2 (compiled; needs_problem_structure),
flexi-framework/flexi#8 (compiled; implicit_labelled_other), INSIGNEO/openBF#0 and #1 (no_function_named;
needs_problem_structure), jacobwilliams/Fortran-Astrodynamics-Toolkit#0 (compiled; no_scheme_stated),
mdolab/adflow#4 (no_function_named; needs_problem_structure).

Seven of the 41 are `other` because the two writers disagreed on method_class (one wrote `explicit_rk`): flexi#9-11
(ESDIRK schemes, so `implicit_labelled_other`) and Trixi.jl#3-6 (relaxation RK, `relaxation_rk`). The 7
`euler_labelled_other` claims are forward Euler written as `other`; had a writer used `explicit_rk` they would have
been IN DOMAIN candidates. That is a labelling difference in the writers' output, and we record it here without
changing any classification.
