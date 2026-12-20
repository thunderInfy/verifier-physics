# Neighbor motion at the step-three guard

[EMotion.lean](EMotion.lean) proves `NumSpec.Edge.compactDyadic_E_motion` over
the rationals. Its sole replay parent is
[Directions428](../rational-428-directions/replay.py).

## Scope

Write `S = first428Lower`, `B = 2^106` and `r = first428Step = 3/(8B)`.
The centers are `S-i` and `S`. Both neighbor pairs are ordered, belong to
`MarginState` and have magnitude at most `S`. At one endpoint a neighbor
has magnitude below `5/2` and the other equals `j-S`. The possible pairs
`(i,j)` are `(1,1)` through `(1,4)` and `(2,2)`.

The hypothesis bounds the increase of the exact update `H` due to the
two neighbor changes, multiplied by `2/r`, by seven. If the given pair
is at the lower endpoint, the changes are measured at center `S`. If
the pair is at the upper endpoint, they are measured at center `S-i`.
This stage assumes that localization and budget. The proof needs no
rounding estimate and applies unchanged when the budget comes from a
gap bound of `64q` with `q = 2^-323`. The [verdict proof](../rational-E-verdict/README.md)
derives the budget from the [center bound](../rational-E-centers/README.md)
and applies the [integer certificate](../rational-E-certificate/README.md)
to both layouts below.

The small values are `X/B` and `(X+n)/B` for a signed integer `X` and
`0 ≤ n ≤ 6`. Both have magnitude at most four. The far values are
`k-S` and `K-S` for natural numbers with `i ≤ k`, `2i+k ≤ 6` and
`k ≤ K ≤ 8`. A far right neighbor has `K = k`. These are necessary
conditions. A point in this cover may exceed the budget.

## Proof

The inherited [outer monotonicity lemma](../rational-high-geometry/HighGeometry.lean)
bounds the cost of any subinterval on one side by the total cost. For
a positive center `b` and points `p,q` in `[-b,b]`, expanding the two
squares gives the cost `(q-p)(b+(p+q)/2)` on the left and
`(q-p)(b-(p+q)/2)` on the right.

* Starting at the known small value, a trial step of length `7/B`
  toward the other value stays in `[-4,4]`. Both factors multiplying
  the length exceed `B`. The actual distance must be shorter. The
  [dyadic grid lemma](../rational-427-verdict/Verdict427.lean) then gives
  the integer displacement bound.
* At center `S`, reaching deficit nine would include the interval from
  deficit four to nine. Even on the left its cost is `65/2`.
  At center `S-i` the final deficit is already at most four. In both
  cases the [numerator bound](../rational-rigid-side/RigidSide.lean)
  forces integral far coordinates. The box makes their deficits nonnegative.
* At the lower center `b = S-i`, a starting deficit below `i` would
  include the exterior unit from `-b-1` to `-b`. Expanding with the
  actual endpoint speeds gives costs `2b+1/2` on the left and
  `4b+3/2` on the right. Both exceed seven.
* The far interval is now inside the center speed region and entirely
  negative. On the right the factor multiplying its length exceeds
  seven, so it cannot span a full integer unit.

## Controls and offline replay

[The driver](replay.py) computes signed changes of each neighbor's
quadratic and speed terms independently with Python `Fraction`. Lean
evaluates the exact update at the initial, intermediate and final
triples and compares both changes. The controls include a displacement
of six and a trial of seven grid units in both positions and at both
centers. With the small value fixed at zero, a left deficit change
from two to four costs six at center `S`. From one to four the cost is
`15/2` at `S` and `9/2` at `S-1`. Tests also cover a moving far right
neighbor, the exterior unit, deficit nine and failures of compactness,
box membership, order, index bounds and the endpoint condition.

From the repository root, use the pinned Lean toolchain and prebuilt
packages. Set `LEAN_PATH` to absolute package library directories if
they are outside the usual local package tree.

```sh
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-E-motion/replay.py
```

The driver checks unique reports and evaluations, byte counts and
SHA-256 hashes for both streams at each stage. It also checks the
appended stage against the cached parent. The
[offline verifier](../rational-diagnosis/replay.py) runs Lean on one
thread with warnings as errors and a 3600 second timeout. Success
requires exit zero, empty stderr and byte-exact stdout. All ten private
declarations and the public theorem have axiom reports. The only
axioms allowed by the transcript are `propext`, `Classical.choice` and
`Quot.sound`. The controls test examples separately from the proof.

| Stage | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | --- | --- | --- | --- |
| Directions428 parent | 1294 | 2573 | 4698121 | 145229 |
| EMotion suffix | 11 | 41 | 67239 | 1356 |
| Full module | 1305 | 2614 | 4765360 | 146585 |

| Stage | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Directions428 parent | `ff1c1301880f62a68dfb1cc03d738f02a83a7502f9435f658bfc6810a343eaa6` | `cd67216883435257e76060b7dacfb96a18cd364ed82b88e00bd586573978f9e7` |
| EMotion suffix | `355c0357ae1b0f888f97befd4111b8831a81df4041bc800e80c72e93d7f897cd` | `3f3adaf2657ba77be2387c49e8f0a4997320a82d776327097845377cf86fc71d` |
| Full module | `3287d54c87d7ff5acbd313c059faeec86eb5048b47112258dbbf6bd383681f9c` | `d937f45ee032bd2820c4a598a1db3a056181ad0ca5d313a4da4d37bc6ca027de` |
