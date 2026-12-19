# Finite Burgers order comparisons across step ratios

Choose a finite suite of tests in advance. Each test specifies a positive
ratio λ and two coordinatewise ordered triples u ≤ v with λ|x| ≤ 1/2
for every coordinate of both triples. It asks whether H(u) ≤ H(v), where
H(a,b,r) = b − λ(F(b,r) − F(a,b)).

One interval of weights W works for **every comparison in the suite**.
The interval depends on the suite. For each such W and every positive λ,
there is also a pair in the proposed box with H(v) < H(u).

## How a decrease can hide between levels

Write P(x) = max(x,0). The [flux family](../order-grid/Grid.lean) is

    F(p,q) = (P(p)² + P(−q)²)/2 + (W − 1) P(p) P(−q).

For W = 17/8 and λ = 1/2, all comparisons with centers on the quarter
grid from −1 to 1 pass, even with arbitrary ordered neighbors in [−1,1].
The gap h = 1/4 gives λ(W − h/2) = 1. Now hold both neighbors at −1
and raise the center from 7/8 to 1. The update **drops by 1/256**
(`Grid.quarter_pass` and `Grid.eighth_drop`).

## Proof map

[Finite.lean](Finite.lean) proves the scaling results in `NumSpec.Pipeline`.

* `order_scale` multiplies each triple by a = 2λ. This maps the proposed
  box to the unit box. Homogeneity of degree two gives
  `H_{1/2}(au) = a H_λ(u)`. Since a > 0, `order_pass` transfers a unit-box
  comparison to the original ratio.
* `order_gap` starts with any finite set S of normalized center levels
  in [−1,1]. By `Grid.finite_gap` there is an h in (0,1] such that every
  level is an endpoint or has absolute value at most 1 − h. Whenever
  2 < W < 2 + h/2, we have (W − h/2)/2 ≤ 1. Thus `Grid.pass` applies
  at unit scale. This covers every λ > 0 and arbitrary ordered neighbors
  in the proposed box, provided both normalized centers belong to S.
* `order_suite_gap` takes the union of the images of the two centers
  under normalization, using each test's own λ. The resulting finite
  set gives one interval of weights for the whole suite.
* `order_drop` works for all 2 < W < 5/2, including that entire interval.
  Put δ = W − 2. With neighbors −1 and center increasing from 1 − δ
  to 1, `Grid.endpoint_step` gives a change of −δ²/4 at unit scale.
  Divide both triples by a to obtain a change of −δ²/(4a) at ratio λ.

These levels are state values, independent of the spatial mesh. The tests
only compare updates. Finite symbolic certification can use more information.
Even one exact value F(1,−1) = W identifies the weight in this family.
The result makes no claim about adaptive tests or algorithms inspecting
exact flux values, derivatives or syntax. It concerns real fluxes and
does not establish a file or certificate construction.

## Offline replay

From the repository root with the [pinned Lean version](../../../lean/lean-toolchain)
and prebuilt libraries under `lean/.lake/packages` or absolute library
directories in `LEAN_PATH`, run

```sh
uv run --offline --no-project --no-cache --no-python-downloads python3 -B research/numspec-semantics/finite-order/replay.py
```

The [driver](replay.py) runs `lean -j1 -DwarningAsError=true --stdin` and
checks the 49 reports from the [grid proof](../order-grid/replay.py)
followed by all five scaling results in order. It rejects extra output
and allows only `propext`, `Classical.choice` and `Quot.sound`.
