# Check an inferred pair against the independent real formula

Run from the repository root in Bash with Python 3.11+, the pinned Lean
toolchain and previously built Mathlib dependencies. Set `LEAN_PATH` once
using the absolute location of the populated packages directory. For example,
for a local cache use

```bash
printf -v paths '%s:' "$PWD"/lean/.lake/packages/*/.lake/build/lib/lean
export LEAN_PATH="${paths%:}"
```

One command runs discovery, certificate replay, witness generation, pair
replay and kernel checking in memory.

```bash
uv run --offline --no-project python -B research/numspec-semantics/inferred/check.py 17/50 7/3
```

The arguments are c and λ as reduced fractions with positive denominators
or integers as printed by Python's `Fraction`. Require c above the replayed
finite radius and λ > 0. The command prints the replay summary, pair, Python
updates and Lean axiom reports only on success. For example the radius was
1/3 on 32 full cells. At 17/50 and 7/3 the center rises from −1017/7000 to
−1011/7000 with both neighbors at 501/3500. H falls from −332559/7000000
to −47517/1000000.

## What the check binds

* [check.py](check.py) reads [local.json](../../../papers/sclit-2027/local.json)
  with duplicate keys rejected. It requires the original 1/2 claim, deletes
  only `claims.monotone_cfl` and checks the entire resulting object against
  a fixed literal, including the PDE, flux spelling, named claim and absence
  of restrictions. Only the display name can vary. The [optimizer](../../numspec-sharp/infer.py)
  receives that bound-free object. [Replay](../../numspec-sharp/verify.py)
  validates the certificate and constructs the pair. The driver checks the
  pair against the requested c and λ and replays both updates.
* **Trusted translation.** We manually identify the exact flux string with
  `NumSpec.Paper.localFlux` in [Checker.lean](../Checker.lean) and the
  named Burgers claim with the signed box and componentwise order in
  [Bridge.lean](../Bridge.lean). Lean proves equality to the independent
  flux and update. The JSON reader, text-to-tree interpretation and
  serialization of the request and pair remain outside that proof.
* From `lean/` the driver runs `lean -j1 -DwarningAsError=true --stdin`
  on the checker, a noncomputable section, the [verbatim target](../../next-paper/independent-target/full/target.lean),
  bridge and [fixed harness](Harness.lean.in). Only the request and the six
  coordinates enter the harness as signed integer numerators and positive
  denominators. No certificate, reported H values or proof text enter it.
  Trust the fixed sources, kernel and pinned dependencies. A failed process
  or missing or unexpected axiom report for the new theorems fails the run.
* `NumSpec.Inferred.accepted` recomputes the checks by kernel reduction.
  `violation` proves positive λ, both box memberships, order and strict
  decrease of the independent real H on these points at this λ.
  `refutation` proves `¬ NumSpec.Paper.independent (bound : ℝ)` for this c.
  The earlier fixed example in the imported files is unused by these proofs.
  The radius and certificate remain Python results. Individual refutations
  do not prove universal optimality, monotonicity at the boundary or
  `IndependentTargetFull.target_ii`. Resource limits can prevent checking
  large rationals.

## Focused tests

```bash
uv run --offline --no-project python -B -O research/numspec-semantics/inferred/test_inferred.py -v
```

The tests check both requests (17/50, 7/3) and (2/5, 5/11), including the
actual slots passed to Lean. They cover changed flux, malformed fields,
request mismatches, certificate mutations, the inferred boundary and missing
Lean output. One test sets v = u and equalizes the reported updates. After
confirming Python rejection it bypasses pair replay in the test alone and
requires Lean to fail specifically at the kernel acceptance proof.
