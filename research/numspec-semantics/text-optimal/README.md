# Optimal Burgers radii for digit-division trees

For a `Text.Tree .expr` with real meaning F, prescribe the unit values

```text
F(1, 0) = x    F(0, −1) = y    F(−1, 1) = w    F(1, −1) = k.
```

In [Optimal.lean](Optimal.lean), `NumSpec.Text.Optimal.exists_iff` proves
that for c > 0 a tree with these values, F(u,u) = u²/2 for every real u,
and `Rigidity.UnderCFL F c` exists exactly when

- x, y, w, k belong to ℤ[1/210],
- x, y ≥ 1/2, w ≤ 0 and k ≥ max(x,y),
- M ≤ 1/c, where `cost` is [Four.M](../four-data/Four.lean) with

```text
a = 2x − 1    b = 2y − 1    z = −2w
D = max(a, b, (a + b + z)/2)    m = max(z, |a − b| − 1)
M = max(1 + D, k + m/2).
```

By `positive_iff`, the first two conditions characterize feasibility for
some positive c. Under those conditions `radius_isGreatest` gives **one
tree** attaining 1/M and all four values multiplied by t² at the respective
inputs scaled by t, simultaneously for every real t > 0. At each such t
the upper bound covers every consistent real flux matching at that scale
alone. Only the unit observations carry the ring condition. For example,
(1/2, 1/2, 0, 11/8) has radius 8/11.

## Proof and separation

Necessity combines [Values.four_iff](../text-values/Values.lean) with
`Four.exists_iff`. For sufficiency `flux_representable` realizes the
[explicit optimal flux](../four-explicit/Explicit.lean) on all real inputs.
Coefficient minima and maxima select one of two allowed values. The proof
chooses the core branch from the parameters, substitutes tree meanings
for both inputs and handles reflection by swapping and negating them.
It uses `Values.scale_exists` for coefficients and negated maxima for
pointwise minima. `Explicit.flux_spec` supplies the optimal CFL guarantee.

For (3/4, 3/4, −1/2, 3/4), `separation` uses the actual `Values.interpolate`
tree with its p − q factor. It gives F(1/2,−1) = 25/32 > 3/4 = F(1,−1),
violating left monotonicity at every positive CFL number. Another tree
attains the optimal 1/2 for those same data.

`translated_necessary` uses `Text.sound` for successful translations.
Sufficiency concerns grammar meanings only. There is no claim of parser
completeness, byte serialization or checker acceptance.

## Focused offline replay

From the repository root, use prebuilt pinned libraries under
`lean/.lake/packages` or set `LEAN_PATH` to absolute library directories.

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/text-optimal/replay.py
```

The [driver](replay.py) joins both parent assemblies in one module, sharing
Checker and retaining private lemmas. It runs pinned
`lean -j1 -DwarningAsError=true --stdin` and requires exactly 95 inherited
and six new axiom reports in order. Only `propext`, `Classical.choice` and
`Quot.sound` are permitted.
