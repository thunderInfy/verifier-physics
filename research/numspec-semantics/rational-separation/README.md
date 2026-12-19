# Bisection versus a fresh linear scan near CFL 1/3

For every natural number `A`, both verified local Rusanov bisections beat
the unsuccessful part of a fresh linear scan by a factor greater than `A`
for all rational proposals sufficiently close to `1/3` from above.

[`LocalCheckSeparation A c`](Separation.lean) says that
[`localLeast`](../rational-least/Least.lean) returns a least successful
prefix length `N`, [direct bisection](../rational-direct/Direct.lean)
returns `(N, ds)` and [doubling then bisection](../rational-bisect/Bisect.lean)
returns `(N, bs)`. For the claim `s = ⟨Paper.localFlux, c⟩`, the two
returned traces satisfy

```text
A * scheduleChecks s ds < scheduleChecks s (List.range N)
A * scheduleChecks s bs < scheduleChecks s (List.range N)
```

[`scheduleChecks`](../rational-counted/Counted.lean) counts calls to
[`check`](../Checker.lean) in a fresh [quadratic search](../rational-quadratic/Quadratic.lean)
at every recorded probe length, including repeats. The linear side counts
only misses at lengths zero through `N − 1`. The comparison holds whether
or not the scan calls the search at its guaranteed fuel endpoint. It gives
no ordering between the bisections and no bounds on runtime, sorting,
prefix construction, bit complexity or allocation.

## Explicit bound

[`local_check_separation`](Separation.lean) assumes `1/3 < c` and
`(1215 A + 16)² ≤ r`, where `r = localBracketIndex c`. Set `k = ⌊√r⌋`.
Then `1215 A + 16 ≤ k` and `k² ≤ r < (k + 1)²`. Starting at `k = 16`,
induction using `(k + 2)² ≤ 2(k + 1)²` gives
`16(r + 1) ≤ 16(k + 1)² ≤ 2^k`.

The [trace bounds](../rational-trace-cost/TraceCost.lean) give at most
`243 k r⁴` checks for direct bisection and `4860 k r⁴` for doubling then
bisection. Since `1215 A k < k² ≤ r`, even the larger bound satisfies
`A (4860 k r⁴) = (1215 A k) (4 r⁴) < 4 r⁵`.

The [square bracket](../rational-bracket/Bracket.lean) gives
`4 r² = (2r)² < N`. Any success at `B < N` would yield a checked witness
by `searchQuadratic_sound`, contradicting `localLeast_spec`.
Thus [`linear_miss_checks`](../rational-linear-cost/LinearCost.lean)
gives at least `4 r⁵` checks on the linear side.

## A whole interval for each factor

[`local_check_separation_near`](Separation.lean) takes any `A`, including
zero. Choose `n = (1215 A + 16)²`, form `D = n(2n − 1)` in the rationals
and set `c₀ = D / (3D − 2)`. Since `D ≥ 1`, the denominator is positive
and `c₀ > 1/3`. For every rational `1/3 < c ≤ c₀`,
[`le_localBracketIndex_iff`](../rational-bracket/Bracket.lean) gives
`n ≤ localBracketIndex c`, so the explicit bound applies even at `c₀`.
These constants suffice and may be conservative.

## Offline replay

From the repository root, set `LEAN_PATH` to the colon-separated absolute
library directories of the [pinned prebuilt packages](../../../lean/lake-manifest.json)
and run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-separation/replay.py
```

The [replay](replay.py) includes each source and kernel example once.
It requires the 177 [trace reports](../rational-trace-cost/replay.py),
four miss and three linear reports from the [linear replay](../rational-linear-cost/replay.py),
58 trace evaluations, three miss evaluations and four new axiom reports
in that order. Warnings and extra output fail the replay. The proof
uses symbolic bounds and evaluates no large prefixes.
