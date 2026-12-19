# Burgers primitive minimizers stabilize after one step

[Persistence.lean](Persistence.lean) fixes one flux F satisfying
`Rigidity.Consistent F` and `Rigidity.UnderCFL F 1`, then fixes λ > 0.
Write R = 1/λ and T = T F λ. Let P be any admissible primitive on ℤ
and r any real lower bound of P.

For every n ≥ 0, `eq_lower_initial_iff` gives

```text
T^(n+1) P j = r  ↔  P j = r  or
                    [P(j−1) = P(j+1) = r, P j = r + R, F(R,−R) = R²].
```

If P j = r, each neighbor k has height v = P k − r in [0,R].
One of D P k and −D P (k+1) equals v, so
[Shock.bounds](../../shock/Shock.lean) gives

```text
T P k − r ≤ v − λv²/2 = R/2 − λ(v − R)²/2 ≤ R/2.
```

If T P j = r but P j > r, [Transfer.eq_lower_iff](../transfer/Transfer.lean)
forces both neighbors to start at r and stay there. Thus `neighbor_bounds`
excludes any full-height peak next to a contact after an update.
The step from 0 on i ≤ 0 to R on i > 0 attains the bound at site 1
because F(R,0) = R²/2 (`sharp_step`).

Consequently the contacts at r stabilize after the first step
(`eq_lower_after_one_iff`). All iterates have the same lower bounds,
so their minimizing sets agree from step one onward, even when empty
(`minimizers_after_one`). No strict CFL or summability assumption is needed.

## Offline replay

From the repository root with prebuilt packages, run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/primitive/persistence/replay.py
```

[The driver](replay.py) uses `LEAN_PATH` or defaults to the libraries under
`lean/.lake/packages`. It runs the pinned `lean -j1 -DwarningAsError=true --stdin`
and checks all 83 inherited and five new axiom reports exactly against
`propext`, `Classical.choice` and `Quot.sound`.
