# Neighbor motion on the step-seven and step-nine half grids

[`NumSpec.Edge.compactDyadic_79_motion`](Motion79.lean) uses two possible
pairs of step and upper center. Write `B = 2^106` and `N = 10^32`.

| Step `r` | Twice the upper center `2T` |
| --- | --- |
| `7/2^109` | 74175669407640394693292804703145 |
| `9/2^109` | 57692187317053640317005514769113 |

The centers are `T-m/2` and `T`, with `m` equal to one or two. The ordered neighbor
pairs `(a,d)` and `(A,D)` have [compact dyadic fields](../rational-verdict-margins/VerdictMargins.lean)
in `[-T,T]`. At one endpoint, one neighbor has magnitude strictly below
`5/4` and the other equals `j/2-T` for an integer `m ≤ j ≤ 4`. Measure the change
from `(a,d)` to `(A,D)` with the center held at the **other** endpoint's
value `b`. Assume the increase in [the exact update](../Checker.lean),
multiplied by `2/r`, is at most one.

The small neighbor then goes from `X/B` to `(X+n)/B` for an integer `X`
and a natural number `n ≤ 2`. Both magnitudes are at most four.
The far neighbor goes from `k/2-T` to `K/2-T` with natural indices
`m ≤ k ≤ K ≤ 8`. A far right neighbor stays fixed.

The [verdict proof](../rational-79-verdict/README.md) derives the unit
budget from the [fixed-neighbor bound](../rational-79-centers/README.md)
and uses the [integer gaps](../rational-79-certificate/README.md)
for the resulting pairs.

## Proof

[Outer monotonicity](../rational-high-geometry/HighGeometry.lean) bounds
the cost of each subinterval of either motion by the same unit budget.
Inside `[-b,b]`, the [flux formula](../rational-strict/Strict.lean)
gives cost `(z-p)(b+s(p+z)/2)` from `p` to `z`, with `s = 1` on the left
and `s = -1` on the right.

A length of `3/B` next to the small endpoint would fit inside `[-2,2]`
and cost at least `3(b-2)/B > 1` since `b ≥ T-1` and `3(T-3) > B`. The
[dyadic scaling lemma](../rational-427-verdict/Verdict427.lean)
places both fields on the mesh `1/B` because their denominators are below
`N < 2^107`. The strict length bound leaves just zero, one or two steps.

The lower far value is at most `2-T`. Reaching `4-T` would traverse
the interval from `2-T` to `4-T`, whose cost exceeds one on either side.
Both magnitudes therefore exceed `N/4` since `4(T-10) > N`. The
[formula for the reduced fraction](../rational-encoding/Encoding.lean)
and the numerator bound force each denominator below four.
Dyadicity gives integral doubled values,
so adding the integer `2T` gives the two deficit indices.

When the lower endpoint is fixed, `k = j ≥ m`. When the upper endpoint
is fixed, `b = T-m/2` and the fixed far value is at least `-b`.
If `k < m`, the motion includes the last exterior half-step ending at
`-b`. For `p ≤ -b` the cost is the difference of values of
`b*p + (s/2-1)*p^2`. That half-step alone costs more than one.
Both far values thus lie in `[-b,4-T]`. On the right, the
first half-step of any nonzero far motion would cost at least `b/2 > 1`.

## Diagnostics and offline replay

[The driver](replay.py) groups 112 rows into eight Lean evaluations,
one for each step, choice of fixed endpoint and side of the small field.
Python uses exact fractions to compare update differences with separate
neighbor potentials. Lean recomputes the cost with `H Paper.localFlux`
and checks the expected rational and Boolean results for each row.
The controls cover both center gaps, fine displacements of zero, two
and three units, equality at `-b`, the exterior crossing and the interval
from `2-T` to `4-T`. They pair an allowed far left move with a fine step
and isolate a forbidden far right move. Other rows fail compactness,
the box, order, index bounds or the chosen endpoint condition. The
shape check tests the supplied coordinates and indices. These samples
supply no premises to the proof.

Use the [pinned toolchain](../../../lean/lean-toolchain) and
[locked dependencies](../../../lean/lake-manifest.json). With their
absolute prebuilt library directories on `LEAN_PATH` and the matching
`lean` on `PATH`, run from the repository root.

```sh
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-79-motion/replay.py
```

The sole direct parent is the [427-bit extension](../rational-427-extension/replay.py).
The driver loads it once and appends the suffix in the same module to
retain access to private lemmas. [`checked_stage`](../rational-shared-precision/replay.py)
reconstructs the suffix and compares both concatenations against the
cached result. For a separate assembly check, inject a copy of the parent
with `replay` returning its pinned source and transcript. Check one parent
load, one replay call, restoration of the loader and agreement between
`checked_stage` and `stage()`.

The driver checks distinct commands and pins both streams at each stage.
The eight private declarations and the public theorem each report
only `propext`, `Classical.choice` and `Quot.sound`.
The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 3600-second timeout.
It requires exit zero, empty stderr and byte-exact stdout.

| Stage | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 1318 | 2691 | 4985343 | 148392 |
| Motion suffix | 9 | 8 | 38747 | 1020 |
| Combined | 1327 | 2699 | 5024090 | 149412 |

| Stage | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Parent | `0ac5b418ecb90f80f94dd313b6ed43ef74ed1615af6d89932f445120e77b1348` | `74c6be7f2a3830d6de596d3df1385b63e6a510a192a98e1541c1ec154be3a5cd` |
| Motion suffix | `80b615a8329dafcb2206b121f23db250fe487dd4c7380b568ed1f8c20f6ee083` | `5c62fb3e02512bbba4f2910a5cd0606a53150d65f12a10cb3dcb83ecea760361` |
| Combined | `9cd266a9e534c38f23376b01875a9571a01a6819b6c978159426cb7cbb337bb3` | `7367cc4c2b3f7fef0b5a3644ec084a93a4516d17f7767d35e3c93e85d5e286df` |
