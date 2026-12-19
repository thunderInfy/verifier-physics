# Scaled minimum state height for local Rusanov

For rational `0 < δ ≤ 1/6`, let `h` be the [least failing state height](../rational-minimal/README.md)
at `c = 1/3 + δ`. In [HeightLimit.lean](HeightLimit.lean), `localMinHeight_scaled`
proves that `localMinHeight c = some h` with

```text
0 < δ h² − 2/9
(δ h² − 2/9)² ≤ 27 δ
```

Thus `localMinHeight_scaled_tendsto` gives `δ h² → 2/9` as positive rational
`δ → 0`. The default height zero never applies in this range.
[Height](../rational-height/Height.lean) bounds the numerator and denominator
of each state magnitude. It excludes the step ratio. The result is independent
of enumeration and makes no claim about prefixes, meshes or runtime.

## Proof

The [minimum formula](../rational-minimal/Minimal.lean) gives `h = k + 2`
for `k = Nat.sqrt ⌊2c/(3c−1)⌋₊ ≥ 1`. Comparing with consecutive squares gives

```text
δ k² ≤ 2/9 + 2δ/3 < δ (k+1)².
```

The strict inequality gives positivity of the error. The other inequality
gives `δ k² ≤ 1/3` and bounds the error by `4δk + 14δ/3 ≤ 9δk`. Squaring
gives the stated bound. For `ε > 0`, taking `0 < δ < min(1/6, ε²/27)`
makes the error smaller than `ε`.

## Offline replay

Set `LEAN_PATH` to the absolute library directories of the
[pinned](../../../lean/lean-toolchain) prebuilt packages, separated by colons.
Run from the repository root

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-height-limit/replay.py
```

The [replay](replay.py) extends the [minimum replay](../rational-minimal/replay.py)
with `Mathlib.Topology.Instances.Rat` for the topology on ℚ. It runs
`lean -j1 -DwarningAsError=true --stdin` and checks the exact ordered output
of 85 inherited axiom reports, 10 evaluations, seven pairs of minimum and
witness checks, and the two new axiom reports.
