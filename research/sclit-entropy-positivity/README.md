# Exact replay of 20 entropy and positivity cases

Run from the repository root with Python 3.12 and its standard library. The first
command prints the ID table. The second includes exact evidence and both sets
of historical labels. Everything runs in memory without Git or solver calls.

```sh
python3 -B -S research/sclit-entropy-positivity/replay.py
python3 -B -S research/sclit-entropy-positivity/replay.py --json
python3 -B -S research/sclit-entropy-positivity/check_cases.py --self-test
python3 -B -S research/sclit-entropy-positivity/test_replay.py -v
```

## Selection and provenance

[replay.py](replay.py) pins SHA-256 digests for the files in
[benchmark/differential](../../benchmark/differential/) at
`d95dd93238ca7dce9dbd975f4f0ad31a95df5534`. We compared the working bytes with
`git show` at that commit. The replay checks bytes before use, including the
source it executes. It joins the 516 unique IDs in `results_full.json`, seeded
`gen.py` (20261201) and the two full JSONL files in `rerun_20261212T170849Z`.
It checks every archived sentence against the rerun digest.

Of 486 comparisons and 30 well-formedness controls, select only `purpose=compare`
and exclude 428 agreements. The 57 “not compared” and one “consistent (weaker
sentence)” include 38 TVD rows handled separately. This retrospective replay
excludes those 38 and keeps the other 20 in archive order.

For every row we rebuild the spec from `pde_flux`, `params`, `scheme` and `claim`
and check equality with the generator. Only `id,spec` go to [check_cases.py](check_cases.py).
The projection and result digests bind the exact two-space JSON with one final LF
(`default=str` for results). See [PROVENANCE.md](PROVENANCE.md) for the original
independent check. The replay compares answers by ID after checking the result digest.

## Reading the evidence

On December 1, 2026 all 20 checker labels were `UNKNOWN`, with relation
`equivalent` and comparison `not compared`. Both solvers on both dates report
7 `holds` and 13 `fails` for the encoded sentences. The December 12 rerun
reproduces the original checker labels and records these head results.

* **7 VERIFIED** have eight homogeneous degree-five residuals each.
* **4 REFUTED** have exact negative updates (g067, g094) or negative interface
  residuals with a valid pair (g471, g480). These four and the seven above
  have comparison `agreement` on rerun.
* **9 MALFORMED** have invalid entropy pairs. A failed prerequisite refutes
  the encoded conjunction. These remain `not compared` and give no entropy
  counterexample for a valid pair.

The replay reuses the independent checker's parser and rational arithmetic to
evaluate a domain member per row and all 26 original SAT models. The rerun
stores no model coordinates. Under [ENCODING.md](../../benchmark/differential/ENCODING.md),
positivity requires nonnegative states and a closed range for `nu = a*lam`,
with `a = f(1)-f(0)`. There is no extra sign restriction on `lam`. Original
step denominators must be nonzero even before cancellation. The code checks
`f = a*u` and evaluates both fluxes in the update.

Entropy requires `lam > 0` and any stated `lam*max(|L|,|R|) <= cfl`, even for a
step-independent flux. The checker tests convexity and compatibility globally
using polynomial coefficients or exact violating points. For each archived
model the replay separately evaluates `eta''(w) >= 0`, `q'(w) = eta'(w) f'(w)`
and `[psi] - [eta'] F >= 0`, where `psi = eta' f - q` and jumps are right minus left.

**g475 and g479** fail compatibility globally. At the Z3 models' `w = 0` both
derivative tests pass and only the jump fails (−3/2 and −5/24 respectively).
At the cvc5 models' `w = -1` compatibility and the jump both fail.

For the seven holds, the written argument in the checker covers both orders of
magnitudes `x, x+y` and both signs independently, including ties and zero.
For `x,y,h >= 0`, use `1/lam = h + (x+y)/cfl` under a bound and `h` otherwise.
These regions cover all admissible points. Code resolves flux branches,
expands the residuals and checks every displayed coefficient and degree.
Nonnegative monomials then give the interface inequality throughout each region.
An inconclusive coefficient test cannot establish failure. The covering and
monomial sign arguments are written mathematical reasoning.
