# A finite search budget for local Rusanov

[Modulus.lean](Modulus.lean) proves that the sharp real CFL radius of
`Paper.localFlux` is 1/3. For any positive rational tolerance ε, every
prefix of length `B ≥ localBudget ε` returns a finite optimum t with
`1/3 < t < 1/3 + ε`. For a rational proposal c above 1/3, use
`ε = c - 1/3`. At every such B, `searchQuadratic` returns a witness
that passes [the checker](../Checker.lean).

The [enumeration](../rational-search/Search.lean) decodes indices below B.
The budget is one more than the largest encoding of −1, 1 and 1 + ε.
The [three-level optimum](../rational-gap/Gap.lean) is
`(1 + ε) / (3 + ε) < 1/3 + ε`. Including more levels can
[lower the optimum](../rational-refine/Refine.lean), but every finite
optimum stays strictly above 1/3. Thus the [infimum](../rational-limit/Limit.lean)
is rational and admissible, yet no prefix attains it and the values never
stabilize.

With the pinned encoding, `localBudget (1/2) = 45` and
`localBudget (1/4) = 115`. These are sufficient prefix lengths.
A uniform physical grid formula uses the spacing between consecutive
levels. Here the decoded levels can repeat and have uneven gaps.
The budget gives no runtime guarantee.

## Offline replay

Set `LEAN_PATH` to the colon-separated absolute library directories of
the [pinned](../../../lean/lean-toolchain) prebuilt packages. From the
repository root run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-modulus/replay.py
```

[The replay](replay.py) checks 61 inherited limit reports, ten additional
gap reports and seven new reports in order. It checks the nine inherited
evaluations and evaluates only the two budget numbers for the new examples.
