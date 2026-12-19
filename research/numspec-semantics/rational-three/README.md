# Sharp CFL cutoffs for two and three physical levels

For the [local Rusanov flux](../Checker.lean), [Three.lean](Three.lean)
proves the following exact conditions for [`HoldsOn`](../rational-levels/README.md).
Every coordinate comes from the listed rational levels. The step ratio can
be any positive real number satisfying the box constraints.

| Theorem | Levels | Assumptions | Order is preserved exactly when |
| --- | --- | --- | --- |
| `local_two_iff` | `[-x, x]` | `0 < x` | `c ≤ 1` |
| `local_three_iff` | `[-x, x, y]` | `0 < x < y` | `c ≤ y / (y + 2x)` |

Both endpoints are included. Nonpositive rational bounds are allowed.
These cutoffs apply only to the indicated finite sets.

For a neighbor z, write g(b) = max(|b|, |z|)(b − z). The change in the
center update is the center increment minus the step ratio times the
average of the two g increments. The secant from −x to x is max(x, |z|).
From x to y it is y + 2x for z = −x and y for either other neighbor.
The same secants give the required signs for both outer flux changes.
With both neighbors at −x, choosing the ratio c/x or c/y respectively
gives a strict drop above each cutoff.

`searchQuadratic_local_three_iff` gives the same three-level cutoff for
the [quadratic search](../rational-quadratic/README.md). At x = 2/5
and y = 1/2, `searchQuadratic_local_example_iff` proves the search
returns `none` on the three levels exactly for c ≤ 5/13. The proposed
bound 1/2 works on the two levels. Adding 1/2 permits the center move
from 2/5 to 1/2 at ratio 1 with both neighbors at −2/5. The update
falls from 2/25 to 1/20.

## Offline replay

From the repository root, set `LEAN_PATH` to the colon-separated absolute
library directories of the [pinned](../../../lean/lean-toolchain) prebuilt
packages and run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-three/replay.py
```

[The replay](replay.py) appends the proof to the finite-level module and
runs `lean -j1 -DwarningAsError=true --stdin`. It requires exactly the 37
inherited axiom reports followed by four new reports, each listing only
`propext`, `Classical.choice` and `Quot.sound`.
