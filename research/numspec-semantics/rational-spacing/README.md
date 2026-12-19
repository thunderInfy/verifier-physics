# Sharp local Rusanov cutoff on a uniform state grid

For a natural number `n ≥ 1` and rational scale `h > 0`, the grid
`−nh, …, −h, 0, h, …, nh` preserves order for the
[local Rusanov flux](../Checker.lean) exactly when

```text
c ≤ n / (3n − 2).
```

[`local_uniform_iff`](Spacing.lean) also covers any list drawn from this
grid that contains `−(n−1)h`, `(n−1)h` and `nh`. The bound c is rational.
[`HoldsOn`](../rational-levels/Levels.lean) allows every positive real
step ratio for which both triples lie in the box. The grid fixes physical
state values independently of the spatial mesh. By `uniform_cutoff_error`
the cutoff exceeds the [global cutoff](../rational-gap/Gap.lean) of 1/3
by exactly `2 / (3(3n − 2))`.

## Proof

`MagnitudeGap xs ρ` requires `|a| ≤ ρ |b|` whenever two listed states
satisfy `|a| < |b|`. For `ρ ≥ 0`, `local_spacing_safe` proves safety
through `1 / (1 + 2ρ)` for arbitrary signs and multiplicities.

Fix a neighbor z and write `s(p) = max(|p|, |z|)` and
`g(p) = s(p)(p − z)`. Orient the endpoints so that `s(p) ≤ s(q)`. Then

```text
g(q) − g(p) = s(q)(q − p) + (s(q) − s(p))(p − z).
```

Equal speeds cancel the second term. Otherwise both speeds are listed
magnitudes, so `|p − z| ≤ 2s(p) ≤ 2ρ s(q)`. The speed difference is at
most `|q − p|`, so `|g(q) − g(p)| ≤ (1 + 2ρ)s(q)|q − p|`. Since either
endpoint can have the larger speed, we use both box bounds to limit the
absolute increment times the step ratio to `|q − p|`. Averaging the two
neighbor contributions preserves center order. The
[outer flux inequalities](../rational-strict/Strict.lean) handle the
remaining moves.

For `0 < x < y` and `ρ = x/y`, inclusion of `−x, x, y` suffices for
sharpness by [restriction to three states](../rational-three/Three.lean).
`local_spacing_iff` gives the equivalent cutoff `y / (y + 2x)`.
On the grid, `j < k ≤ n` implies `nj ≤ n(k−1) ≤ (n−1)k`, giving
`ρ = (n−1)/n`. For `n ≥ 2`, take `x = (n−1)h` and `y = nh`.

At `n = 1`, the required triple of states degenerates to `0, 0, h`.
The list must contain `0` and `h` and may also contain `−h`. The only
magnitudes are `0` and `h`, so `ρ = 0` gives safety through `c = 1`.
For sharpness, change the center from `0` to `h` with both neighbors
fixed at `0`. Each neighbor contributes `g(h) − g(0) = h²`. At step
ratio `c/h`, the update changes by `h(1 − c)`, which is negative for
`c > 1`. The two-state list `[−h, h]` omits zero and is covered separately
by [`local_two_iff`](../rational-three/Three.lean).

The two `local_levelOptimum` corollaries identify the
[optimizer](../rational-optimum/Optimum.lean) values for the spacing
and uniform grid cutoffs.

## Offline replay

Set `LEAN_PATH` to the colon-separated absolute library directories of the
[pinned](../../../lean/lean-toolchain) prebuilt packages. From the repository
root run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-spacing/replay.py
```

[The replay](replay.py) appends the fragment to the
[gap module](../rational-gap/replay.py) and runs
`lean -j1 -DwarningAsError=true --stdin`. It requires all 57 inherited
axiom reports, seven new reports listing only `propext`, `Classical.choice`
and `Quot.sound`, the four inherited evaluations and the optimizer results
`some (1 / 2)` for `[-2, -1, 0, 1, 2]` and `some 1` for `[-1, 0, 1]`, in order.
