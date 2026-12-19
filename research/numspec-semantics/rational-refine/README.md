# Refining finite CFL bounds

[The proofs](Refine.lean) apply to any flux expression and any list of rational
levels, including empty lists and duplicates.

- `levelOptimum_refine` shows that adding levels preserves finiteness and can
  only lower or preserve the optimum. Every bound safe on the larger list
  [restricts](../rational-levels/Levels.lean) to the smaller one. In particular,
  the old optimum plus one still fails, and the new optimum is safe on the old
  list. The attaining witness can change.
- `levelOptimum_table` characterizes [an unbounded optimum](../rational-optimum/Optimum.lean)
  by equality of each table entry with both corresponding diagonal entries.
  Any increase in [flux imbalance](../rational-edge/Edge.lean) along ordered
  triples gives a [checked failure](../Checker.lean) at a sufficiently large
  rational ratio λ with bound λ times the largest absolute coordinate.
  For x ≤ y the outer moves therefore put both diagonal entries between
  F(x,y) and F(y,x). Raising the center with both neighbors fixed at x forces
  F(y,x) ≤ F(x,y). Conversely, equal entries give zero imbalance at every
  triple, so the update returns its center.
- `levels_subset` proves that the [enumerated lists](../rational-search/Search.lean)
  are nested. By [eventual search success](../rational-quadratic/Quadratic.lean)
  and checker soundness, `levelOptimum_eventually_lt` equates failure of the
  real claim at c with finite optima strictly below c at every sufficiently
  large enumeration bound. There is no rate or guarantee of finite stabilization.

## Executable controls

Local Rusanov gives `none` on the empty list. Adding the same third level
to two flux tables illustrates both ways a refinement can lower the bound.

| Flux | `[-1, 1]` | `[-1, 1, 2]` |
| --- | --- | --- |
| F(p,q) = p² | Unbounded (`none`) | `2/3` |
| Local Rusanov | `1` | `1/2` |

The square takes the same value at −1 and 1, so the first table is constant
on two levels even though the expression varies elsewhere.

## Offline replay

Set `LEAN_PATH` to the colon-separated absolute library directories of the
[pinned](../../../lean/lean-toolchain) prebuilt packages. From the repository root run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-refine/replay.py
```

[The replay](replay.py) appends the fragment to the [optimum replay](../rational-optimum/replay.py)
and checks exactly 47 inherited and four new axiom reports followed by four
inherited and five new evaluations.
