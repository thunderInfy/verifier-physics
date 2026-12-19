# When a Burgers order test misses a decrease

[Grid.lean](Grid.lean) proves the following results in `NumSpec.Rigidity.Grid`.
With P(z) = max(z, 0), the consistent flux is

    F(p,q) = (P(p)² + P(−q)²)/2 + (W − 1) P(p) P(−q).

`Pass F lam S` compares the [update](../rigidity/Rigidity.lean) on every
coordinatewise ordered pair of triples in [−1,1]³ with both centers in S.
The outer states vary continuously. Spacing refers to center **values**.
It says nothing about spatial mesh size.

For W ≥ 1, λ > 0 and 0 < h ≤ 1, `Gap h S` requires every level to have
|x| ≤ 1 − h or |x| = 1. Every finite subset of [−1,1] has some such h
(`finite_gap`). Under this gap condition, `pass` proves sufficiency of
λ(W − h/2) ≤ 1. If 1 − h and 1 belong to S, `pass_iff` proves necessity too.

For 0 ≤ x < y the center loss per unit increment is
(x + y)/2 + (W − 1)P(−r), where r is the right neighbor. The gap gives
x ≤ 1 − h, so the loss is at most W − h/2. Reflection handles negative
centers and a crossing splits at zero. Both outer moves preserve order.
With both neighbors fixed at −1, the update change from 1 − h to 1 is
exactly h(1 − λ(W − h/2)) (`endpoint_step`). On the full interval arbitrarily
small steps are available, giving λW ≤ 1 exactly (`continuum_iff`).

For W = 17/8 and λ = 1/2, the threshold with the two specified levels
is h ≥ 1/4 (`threshold_iff`). Every quarter-grid comparison passes
(`quarter_pass`), even though λW = 17/16. On the eighth grid the move
(−1, 7/8, −1) to (−1, 1, −1) drops the update by 1/256 (`eighth_drop`).

This example concerns fixed order comparisons. Symbolic tests using the
flux formula, derivatives or exact flux values can use other information.
There is no general impossibility claim about finite verification.

## Offline replay

From the repository root with the pinned toolchain and prebuilt packages, run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/order-grid/replay.py
```

[The driver](replay.py) uses absolute library directories in `LEAN_PATH`
or defaults to `lean/.lake/packages/*/.lake/build/lib/lean`. It extends the
[sharp replay](../rigidity/sharp/replay.py) with `Mathlib.Data.Set.Finite.Basic`
for finite-set induction and checks all axiom reports once in order.
Only `propext`, `Classical.choice` and `Quot.sound` are allowed.
