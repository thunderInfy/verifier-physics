# Ordered neighbor motion at the next step-three grid point

[NextThreeMotion.lean](NextThreeMotion.lean) proves
`NumSpec.Edge.compactDyadic_next_three_motion` over the rationals. Its
sole replay parent is the [427 extension](../rational-427-extension/replay.py).
The result supplies necessary bounds for the 1060-row certificate. It
does not check those rows, analyze rounding or decide the final gap.

## Hypotheses and conclusion

Write `B = 2^106`, `T = first428Lower + 1` and `r = first428Step = 3/(8B)`.
The centers increase from `T-i` to `T-u`. Both pairs of neighbors are
ordered, satisfy `MarginState` and have magnitudes at most `T`.
The index restrictions `u < i ≤ j` and `2(i+u)+j ≤ 11` allow 23 triples.
In particular `u ≤ 1`, `i ≤ 3` and `j ≤ 9`.

The theorem assumes that the exact upper update minus the exact lower
update is at most `64/2^323`. It also assumes that at one endpoint the
small neighbor has magnitude below `5/2` and the far neighbor equals
`j-T`. Moving both neighbors at the opposite center must cost at most
`21/2`, where cost is the increase in the exact update multiplied by
`2/r`. These hypotheses include the localization and motion budget
needed here.

On the small side the values are `X/B` and `(X+n)/B` for an integer
`X` and `0 ≤ n ≤ 9`. Both have magnitude at most four. On the far side
they are `k-T` and `K-T` with `i ≤ k ≤ K` and `2(i+u)+K ≤ 11`.
A far right neighbor must have `K = k`.

## Proof

[Outer monotonicity](../rational-high-geometry/HighGeometry.lean)
bounds the cost of any subinterval on one side by the full motion
budget. At center `b`, expanding the flux for `p,q` in `[-b,b]` gives
`(q-p)(b+(p+q)/2)` on the left and `(q-p)(b-(p+q)/2)` on the right.

A trial of length `10/B` from the known small value toward the other
endpoint stays in `[-4,4]`. Its cost is at least
`(10/B)(T-3-4) > 21/2`. The [dyadic grid](../rational-guard-grid/GuardGrid.lean)
therefore permits at most nine steps.

If the lower far value is given, reaching deficit eleven would include
the interval from nine to eleven at center `T-u`. Even the cheaper side
costs `2(10-u) ≥ 18`. If the upper far value is given, its deficit is
already at most nine. In either case the [numerator bound](../rational-rigid-side/RigidSide.lean)
forces both far values to be integral. The box makes their deficits
nonnegative, so the upper deficit is at most ten.

For a given lower far value we have `k = j ≥ i`. For a given upper far
value, `k < i` would force the exterior unit from `-b-1` to `-b` at
`b = T-i`. Its costs are `2b+1/2` and `4b+3/2`, both too large.
The whole far interval now lies inside the center speed region. On the
right a full unit there also exceeds the budget.

Holding both upper neighbors fixed can only decrease the signed gap.
Their magnitudes are at most `T-i`, so both centers set both speeds.
If the upper small value is `x'`, expansion using `2/r = 5T-26/3`
gives the scaled center change

```text
(i-u) (2(i+u) + K + x' - 26/3).
```

Order and localization give `x' > -5/2`. If `2(i+u)+K ≥ 12` the change
exceeds `5/6`, while the signed hypothesis gives an upper bound of
`128/(2^323 r) < 1/6`. This proves the tighter bound on `K`.

## Controls and replay

[replay.py](replay.py) computes each neighbor cost from a quadratic
and a speed term with Python `Fraction`. It computes the signed gap
and the fixed upper change independently from the expanded update.
Lean evaluates `H` at the corresponding triples and compares the four
quantities, the individual hypothesis flags and the proposed witnesses.

The controls exercise both orientations and both endpoint choices,
including `u = 1`, nine and ten fine steps, an exterior unit and motion
from deficit nine to eleven. A nine-step trial can meet the budget
while failing the signed bound. Other controls exercise failures of
dyadic form, the box, order, index bounds and localization.

* With `(i,u,k,K,n) = (3,0,3,4,0)` and small right value `-3/2`, the
  updates tie and the hypotheses hold.
* With `(3,0,3,5,0)` and small right value `-3`, the updates also tie.
  This point belongs to the cover but fails the small-field premise.
* With `i = 1`, `u = 0`, `k = j = 9`, `K = 10` and small right value
  fixed at zero, the cost is `19/2`. The signed gap is too large and
  the tighter bound on `K` fails.

From the repository root, use the pinned Lean toolchain and set
`LEAN_PATH` to the absolute prebuilt package library directories,
separated by the platform path separator.

```sh
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-next-three-motion/replay.py
```

The driver checks unique reports and evaluations and pins both byte
streams at each stage. It checks the appended stage against the cached
parent. The [offline verifier](../rational-diagnosis/replay.py) runs
Lean single-threaded with warnings as errors and a 3600 second timeout.
Success requires exit zero, empty stderr and byte-exact stdout.
All eleven private declarations and the public theorem have axiom
reports limited to `propext`, `Classical.choice` and `Quot.sound`.
The sample evaluations are separate from the proof.

| Stage | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | --- | --- | --- | --- |
| 427 extension | 1318 | 2691 | 4985343 | 148392 |
| Motion suffix | 12 | 33 | 72888 | 1518 |
| Full module | 1330 | 2724 | 5058231 | 149910 |

| Stage | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| 427 extension | `0ac5b418ecb90f80f94dd313b6ed43ef74ed1615af6d89932f445120e77b1348` | `74c6be7f2a3830d6de596d3df1385b63e6a510a192a98e1541c1ec154be3a5cd` |
| Motion suffix | `8f26d7ea9413bc52e9e3967e1018ace539815de167fd7eaa3c870b56aeefc27e` | `7af3cad234612fc7336efbdd54ba63722276cc4e4978af5c445689a026f24f42` |
| Full module | `c0152eeb4e3253d6142b2db9a149d0b7f2c23daed40bc948f1be024aafae5e6e` | `3736edb3544daa005c107ebdcc614e0d69eecada35d308bebffa2ea422cb2090` |
