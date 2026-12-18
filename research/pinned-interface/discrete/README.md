# Two sharp bounds for the same LF flux

For fixed λ > 0 and c ≥ 0, `PinnedInterface.lfComparison` pairs the following
equivalences for η(u) = u²/2. Both use `PinnedInterface.lf` from
[Interface.lean](../Interface.lean) and require λ|u| ≤ c at each input.

| Property | Holds exactly when |
| --- | --- |
| Total entropy does not increase after one simultaneous step on every nonempty periodic row | c ≤ 1 |
| The semi-discrete interface inequality holds for every ordered pair of states | c ≤ 3 |

Thus for 1 < c ≤ 3 every admissible interface passes, yet a periodic row
can gain entropy. The second equivalence is [`lfThreshold`](../LF.lean).

[`Discrete.lean`](Discrete.lean) proves the first equivalence for **each**
strictly convex real-valued η on ℝ in `lfDiscreteThreshold`, then specializes
it in `lfQuadraticThreshold`. Only the input row is constrained. `LFDecay`
quantifies over all positive lengths using `Fin n` with modular addition
and subtraction. The step is the identity at length one (`lfStep_one`) and
exchanges the entries at length two (`lfStep_two`). The threshold concerns the
guarantee over **all** lengths. Both c = 0 and c = 1 are included.

## Proof

* `lfStep` takes both fluxes from the original row. `lfStep_eq` cancels the
  center value. In scaled variables z = λu, `lfStep_scaled` gives
  (x + y)/2 + (x² − y²)/4 for the left and right neighbors x and y.
  `lfStep_sum` proves conservation by reindexing the interface fluxes.
* `lfConvexDecay` needs only convexity. On the box |u| ≤ 1/λ, the step T
  preserves order and fixes constants. This bounds the outputs and gives
  max(Tu, k) ≤ T(max(u, k)) componentwise at any input or output value k.
  Summing and using conservation proves decay for each hinge max(t, k) − k.
  The proof interpolates η on the finite union of both rows' values.
  Each new secant raises the slope by a nonnegative amount, so adding the
  corresponding hinge preserves the sum inequality. No smoothness is needed.
* For c > 1, `lfFourGrowth` checks admissibility and strict growth on the
  scaled row (c, c, 1, 1). Its scaled output is (L, H, H, L), where
  L = 1 − (c − 1)²/4 and H = c + (c − 1)²/4. The inputs 1 and c are
  strictly inside [L, H] and have the same sum as the endpoints. Two
  strict convexity inequalities in the original units give the result.

## Focused replay

From the repository root, with the Lean toolchain installed and dependencies
already built, run

```sh
uv run --offline --no-project python research/pinned-interface/discrete/replay.py
```

The default package directory is `lean/.lake/packages`. Set
`PINNED_INTERFACE_PACKAGES` to an absolute path to use another prebuilt cache.
The script selects `lean/lean-toolchain`, checks package revisions against
`lean/lake-manifest.json`, and sends `Interface.lean`, `LF.lean`, and
`Discrete.lean` in order to Lean on stdin with `-j1 -DwarningAsError=true`.
It requires axiom reports for the results above and accepts only
`propext`, `Classical.choice`, and `Quot.sound`. This check assumes a trusted
prebuilt cache and runs no builds or archive checks.
