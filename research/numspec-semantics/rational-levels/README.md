# What a finite CFL search miss proves

[`searchQuadratic_none_iff`](Levels.lean) proves that the
[quadratic search](../rational-quadratic/README.md) returns `none` exactly
when `HoldsOn s xs` holds. For **every positive real step ratio λ**, the
update preserves order between any two coordinatewise ordered triples from
`xs³` whose six coordinates each satisfy λ|x| ≤ s.bound. The theorem allows
any flux and bound, including nonpositive bounds, and any list order or
multiplicity.

The list fixes **physical rational values** independently of λ in all three
slots. In the [normalized center result](../finite-order/README.md), the
finite set constrains 2λ times each center and the neighbors range freely
within the box and order constraints.

## Why rational checks suffice

If the update drops strictly, keep both triples fixed and approach λ from
below by positive rationals. Both triples stay in the closed box, and
[continuity](../rational-complete/Complete.lean) preserves the strict drop
for a sufficiently close ratio. [Compression](../rational-edge/Edge.lean)
selects a dropping step in one coordinate and raises its ratio to the
largest admissible value. It uses only coordinates from the original pair.
The [list search](../rational-search/Search.lean) covers that placement,
and the quadratic search has the same hit criterion. Conversely, every
accepted placement uses listed values and the [checker](../Checker.lean)
certifies a real drop there.

`paper_holdsOn_and_refuted` proves both `HoldsOn Paper.spec [-2/5, 2/5]`
and `¬ Paper.spec.holds`. The kernel checks the finite miss. The refuting
pair at λ = 1 raises the center from 2/5 to 1/2, outside the list.

## Offline replay

From the repository root, set `LEAN_PATH` to the colon-separated absolute
library directories of the [pinned](../../../lean/lean-toolchain) prebuilt
packages and run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-levels/replay.py
```

[replay.py](replay.py) runs `lean -j1 -DwarningAsError=true --stdin` on
the combined module. It requires the 35 ordered reports from the quadratic
replay followed by exactly one for each theorem above. Both new reports
list only `propext`, `Classical.choice` and `Quot.sound`.
