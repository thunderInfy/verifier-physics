# Rational Burgers comparisons at step ratio 1/2

In [Query.lean](Query.lean), `probe n` decodes a pair of rational triples
with `Encodable`. It keeps componentwise ordered pairs in the half-CFL box
(each coordinate has absolute value at most one). A failed decode or an
invalid pair gives two zero triples. The ratio is always 1/2.

`probe_valid` proves validity at every index. By `probe_encode`, every valid
pair occurs at its own encoding. In particular, `probe_covers` covers every
half-step witness accepted by the [checker](../Checker.lean).

Both `probe` and `check` are executable. A kernel test encodes the doubled
triples of `Paper.witness` and checks that the resulting probe gives `true`
for `Paper.localFlux`. The cast through `toReal` in `probeQuery` is
noncomputable. For every expression tree and index, `probe_answer` proves
that the [real comparison](../adaptive-order/Boolean.lean) returns `false`
exactly when the compiled flux passes the strict-drop check.

This enumeration allows repetitions. Whether every false proposal has
such a witness is a separate question.

## Offline replay

From the repository root with prebuilt libraries in `lean/.lake/packages`
or absolute library directories in `LEAN_PATH`, run

```sh
uv run --offline --no-project --no-python-downloads python3 -B research/numspec-semantics/rational-query/replay.py
```

The [driver](replay.py) preserves the [parent replay](../random-order/replay.py)
with 276 axiom reports and nine evaluations, then checks seven new reports
in declaration order.
