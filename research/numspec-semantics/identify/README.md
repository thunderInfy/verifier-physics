# What positive CFL evidence determines

Fix a promised flux f and any set S of real input pairs. A flux is promised
if it belongs to [`Language.Quadratic`](../language/Grammar.lean) and satisfies
F(x,x) = x²/2 for every real x. Write `Positive f` when some real c > 0
satisfies [`MonotoneUnderCFL f c`](../Checker.lean).

In [Identify.lean](Identify.lean), `NumSpec.Identify.positive_iff_distinguishes`
proves the equivalence of these statements.

1. Every promised g agreeing with f on S is positive. The bound may depend on g.
2. f is positive and **any two** promised fluxes agreeing with each other
   on S agree on every real input pair.

`positive_iff_unique` gives the equivalent condition that f is positive
and its answers determine f everywhere. Equality throughout means equality
of the evaluated functions. The syntax trees can differ.

## Why one set of answers determines all pairs

Suppose promised a and b agree on S but differ somewhere. Their difference
h vanishes both on S and on the whole diagonal. By
[`Fan.sampleFlux_eq_iff`](../reconstruct/Normalize.lean), some rational
(p,q) has h(p,q) ≠ 0, so p ≠ q. For **any** promised baseline f, take

    k = (q − p − (f(p,q) − f(q,q))) / h(p,q)
    g = f + k h

The coefficient is rational, so g stays in the grammar. It preserves the
diagonal and f's answers on S, yet g(p,q) − g(q,q) = q − p. In either
ordering of p and q the first input increases while the flux decreases.
[`QueryLower.violation`](../querylower/Lower.lean) gives strict violations
at every positive bound and every positive step ratio. Monotonicity at
zero then gives `Join.Sharp g 0`. This is `sharp_zero_of_ambiguity`.
Conversely, agreement everywhere preserves both evaluations in the update H.

The same result covers the semantic class with rational homogeneous
quadratic coefficients on each of the eight closed cones.
`promise_of_coneQuadratic` uses [`Fan.represent`](../fan/Represent.lean)
and `Fan.compile_mem` to realize every consistent `Fan.ConeQuadratic`
function by promised syntax. In the other direction, `Quadratic.resolved`
and `Fan.resolved_coneQuadratic` give the cone formulas.

## Sharp radii and rational queries

[Examples.lean](Examples.lean) proves three consequences.

* For any sequence of fewer than 14 rational input pairs,
  `matching_sharp_radii` gives two promised fluxes with identical rational
  answers and sharp radii 1/3 and 0. It combines
  [`QueryLower.indistinguishable`](../querylower/Lower.lean) with
  [`Join.Examples.local_third`](../join/Examples.lean) in one Lean module.
* `one_answer_forces_zero` uses F(−1,0) = 1/4 and the known F(0,0) = 0.
  The promised flux (L² + R²)/4 realizes this answer (`central_witness`).
* `empty_cannot_force_zero` uses the local flux with sharp radius 1/3.

The identification theorem places no cardinality restriction on S. The
14-query lower bound concerns rational inputs only. The single answer
certifies zero in this example and gives no general upper bound for zero cases.

## Replay

From the repository root with the pinned packages already built, run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/identify/replay.py
```

The default search path uses `lean/.lake/packages/*/.lake/build/lib/lean`.
Override it with a path-separated `LEAN_PATH` of absolute library directories.
The replay runs Lean from `lean/` with `-j1` and warnings as errors.
It checks axiom reports for every new theorem and allows only `propext`,
`Classical.choice` and `Quot.sound`.
