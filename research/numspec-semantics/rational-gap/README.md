# One third is an unattained infimum for local Rusanov

[Gap.lean](Gap.lean) proves that every fixed finite list of rational
physical levels admits a CFL bound above 1/3. No single larger bound
works for all lists.

- `local_levelOptimum_strict` applies the [strict pair bound](../rational-strict/Strict.lean)
  to the [optimizer](../rational-optimum/Optimum.lean). Every finite result
  exceeds 1/3. In the unbounded case every rational bound works, so
  `local_holdsOn_above_third` covers all lists.
- `local_levelOptimum_three` identifies the optimum on `[-x, x, y]` for
  `0 < x < y` with the [three-level cutoff](../rational-three/Three.lean)
  `y / (y + 2x)`. For any rational `c > 1/3`, `local_three_between` takes
  `x = 1` and `y = 1 + (c - 1/3)`. The optimum lies strictly between
  1/3 and c. For example, c = 1/2 gives y = 7/6 and optimum 7/19.
- `local_holds_iff` proves that [Claim.holds](../Checker.lean) on all real
  states is equivalent to `c ≤ 1/3`. Larger bounds fail on three levels.
  Any failure at or below 1/3 would yield a [rational refutation](../rational-complete/Complete.lean)
  whose six coordinates form a finite list that must pass.

Both [HoldsOn](../rational-levels/Levels.lean) and `Claim.holds` quantify
over all positive real step ratios subject to the box constraints.
`Claim` takes a rational bound c. The theorem does not quantify over
arbitrary real proposed bounds.

## Offline replay

Set `LEAN_PATH` to the colon-separated absolute library directories of
the [pinned](../../../lean/lean-toolchain) prebuilt packages. From the
repository root run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-gap/replay.py
```

[The replay](replay.py) requires exactly 52 inherited axiom reports,
five new reports and four optimizer evaluations in order.
