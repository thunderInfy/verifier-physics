# Ordered neighbor motion over the step-three guard range

[ThreeRangeMotion.lean](ThreeRangeMotion.lean) proves
`NumSpec.Edge.compactDyadic_three_range_motion` over the rationals.
The single replay parent is [rational-next-verdict](../rational-next-verdict/replay.py).
The proof uses a single inequality for the whole range of 1,027,000
guard indices. It takes the cost budget as an input. A separate center
argument must supply that budget.

## Statement

Write `S = first428Lower`, `K = 1027000`, `T = S + K`, `B = 2^106` and
`r = first428Step = 3/2^109`. The centers satisfy `S-K < s < t`.
Both neighbors increase weakly from `(a,d)` to `(A,D)`. All four
neighbors and `s` satisfy `MarginState`.

At the frozen endpoint one neighbor has magnitude below `5/4`.
The other lies below `-T+7K` and has magnitude at most `s`.
For a frozen lower endpoint use center `b = t`. For a frozen upper
endpoint use `b = s`. At this common center assume

```text
2 (H(A,b,D) - H(a,b,d)) / r ≤ C < 3K²
```

where `H` uses the local flux and step `r`. The intended budget is the
magnitude of the negative frozen gap scaled by `2/r`.

The small neighbor moves from `X/B` to `(X+n)/B`. Both numerators use
signed integers, both values have magnitude at most three and
`0 ≤ n` with `1066 n ≤ 1000 C`. Both far values lie in
`[-s, -T+11K)`. A far right neighbor stays fixed. A far left neighbor
can move.

## Proof

[Outer monotonicity](../rational-high-geometry/HighGeometry.lean) bounds
the cost of each neighbor on any subinterval by `C`. When both endpoints
`p ≤ q` belong to `[-b,b]`, expanding the flux gives the left cost
`(q-p)(b+(p+q)/2)` and the right cost `(q-p)(b-(p+q)/2)`.

* A unit interval starting or ending at the known small value stays in
  `[-3,3]`. It would cost at least `b-3 > 3K²`. The displacement is
  therefore less than one and both small values lie in that same box.
  The [dyadic grid](../rational-guard-grid/GuardGrid.lean) gives signed
  numerators `X,Y`. Set `n = Y-X`. The full interval costs at least
  `(n/B)(b-3)`. Since `b-3 > 1066 B/1000`, the bound follows even when
  `n = 0`.
* With the lower far value `x` frozen, a trial from `x` to `x+4K`
  lies in `[-b,0]`. Both slopes are at least `2K`, so the trial would
  cost at least `8K²`. The upper value is thus below `-T+11K`.
  With the upper value frozen, localization already gives this bound.
* The [numerator bound](../rational-rigid-side/RigidSide.lean) forces
  the far values and `s` to be integers at these magnitudes. When the
  upper value is frozen, starting below `-s` would include the exterior
  unit `[-s-1,-s]`. Its cost is `2s+1/2` on the left and `4s+3/2`
  on the right. Both exceed the budget. When the lower value is frozen,
  it already lies at or above `-s`. Any strict far right motion would
  now span a unit inside `[-b,0]` and cost at least `b`.

## Controls

[replay.py](replay.py) uses Python `Fraction` to compute each interface
flux directly. Lean evaluates `H` before either change, after the small
change and after both changes. It compares both component costs and
their sum, the hypothesis flags and the proposed signed witnesses.

Fifteen examples meet all hypotheses. Both positions and both choices
of frozen endpoint include zero, one and `K²` grid steps. Examples at
the speed tie include a fixed far right neighbor and a far left unit
costing `1/2`. Two examples move the far left and small right together.

Fourteen synthetic trials exceed the chosen cost budget. They include
a one-step budget of `1066/1000`, a small unit, a far right unit,
both exterior unit costs and trials of length `4K`. The left trial
starting at the tie costs exactly `8K²`. Two further controls test
equality at the strict cap and the strict far localization threshold.
These evaluations check examples independently of the proof.

## Replay and trust

From the repository root, use the pinned toolchain and set `LEAN_PATH`
to the absolute prebuilt package library directories joined by the
platform path separator. On a shared host, hold the exclusive Lean
launch lock through completion. The full integration command is

```sh
flock -x /tmp/numspec-boundary-E-launch.lock uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-three-range-motion/replay.py
```

The [offline verifier](../rational-diagnosis/replay.py) runs Lean
single-threaded with warnings as errors and a 5400 second timeout.
It requires exit zero, empty stderr and byte-exact stdout. The driver
checks unique reports and evaluations, pins both streams and checks
the appended stage against its parent. The nine private declarations
and public theorem each report only `propext`, `Classical.choice` and
`Quot.sound`.

The independent check uses the actual parent dependency slice and
the complete suffix in one Lean file so private declarations remain
available. It checks the full assembly separately with the saved
parent source and stdout. A fresh full Lean run belongs to integration.

| Stage | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | --- | --- | --- | --- |
| Parent | 1486 | 3493 | 6883645 | 171295 |
| Motion suffix | 10 | 31 | 62401 | 1290 |
| Full assembly | 1496 | 3524 | 6946046 | 172585 |

| Stage | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Parent | `a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a` | `47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a` |
| Motion suffix | `2294e1a77cb3b82d43eba4f14366447ec3062daee97d5c46f1b7e630a3968736` | `6c49d890adf03439558a868039b81ef5a2cccda30c033444933e5ca661d8364a` |
| Full assembly | `ac4bc187f7899481cfb03ec70c61b90a036bbe05a0f474e7fc8527a77547c037` | `ae761cc49ea1e1c9c7603abc7f08ffd287ec73af158ff06c2e6b53dd9654a4ba` |
