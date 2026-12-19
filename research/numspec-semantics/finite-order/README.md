# A checked Burgers counterexample for each fixed finite order suite

Choose a finite suite in advance. Each test specifies a positive step ratio λ
and two coordinatewise ordered triples u ≤ v with λ|x| ≤ 1/2 for every
coordinate of both triples. It asks whether H_λ(u) ≤ H_λ(v), where

    H_λ(ℓ,b,r) = b − λ(F(b,r) − F(ℓ,b)).

[`finite_suite`](Finite.lean) gives **one file for the entire suite**.
Every comparison passes, even if each uses a different λ. The checker
certifies a sharp positive radius below 1/2 and rejects the proposed 1/2.
For that same expression, at every positive λ some ordered pair in the
box gives a strict decrease. The choice of file depends on the suite.

## How a decrease can hide between levels

Write P(x) = max(x,0). The [flux family](../order-grid/Grid.lean) is

    F(p,q) = (P(p)² + P(−q)²)/2 + (W − 1) P(p) P(−q).

For W = 17/8 and λ = 1/2, all comparisons with centers on the quarter
grid from −1 to 1 pass, even with arbitrary ordered neighbors in [−1,1].
The gap h = 1/4 gives λ(W − h/2) = 1. Now hold both neighbors at −1
and raise the center from 7/8 to 1. The update **drops by 1/256**
(`Grid.quarter_pass` and `Grid.eighth_drop`). This example uses the
boundary W = 2 + h/2. The general construction chooses W strictly inside
the passing interval.

## From a finite set to a checked file

[Finite.lean](Finite.lean) proves the results in `NumSpec.Pipeline`.

* `order_scale` multiplies each triple by a = 2λ. This maps the proposed
  box to the unit box. Homogeneity of degree two gives
  `H_{1/2}(au) = a H_λ(u)`. Since a > 0, `order_pass` transfers a unit-box
  comparison to the original ratio.
* `order_gap` starts with any finite set S of normalized center levels
  in [−1,1]. By `Grid.finite_gap` there is an h in (0,1] such that every
  level is an endpoint or has absolute value at most 1 − h. Whenever
  2 < W < 2 + h/2, we have (W − h/2)/2 ≤ 1. Thus `Grid.pass` applies
  at unit scale.
* `finite_order` uses [`order_weight_close` and `order_weight`](../order-file/Family.lean)
  to choose W = 2 + 1/210ⁿ in that interval, hence W < 5/2. Then
  `order_file` gives a grammar tree t with `meaning t = Grid.flux W`
  everywhere and a certificate d. This single t passes **all** comparisons
  at **every** λ > 0 with both centers multiplied by 2λ in S. The neighbors
  vary freely subject to the box and ordering.
* `order_drop` takes δ = W − 2. With neighbors −1 and center increasing
  from 1 − δ to 1, `Grid.endpoint_step` gives a change of −δ²/4 at unit
  scale. Divide both triples by a to obtain a change of −δ²/(4a) at ratio λ.
* `finite_suite` takes S to be the union of the two sets of normalized
  centers in the given `Finset`, using each test's own λ. This is the
  same reduction used in `order_suite_gap`.

`finite_order` and `finite_suite` both supply an `OrderFile` witness.
The flux satisfies F(x,x) = x²/2 for every real x.
`Center.certify t.compile d` succeeds, 0 < d.radius = 1/W < 1/2,
and for every real c > 0, `UnderCFL (meaning t) c` holds exactly when c ≤ 1/W.

For each flag, the bytes `Decode.layout flag (t.spell.map Char.toNat)`
decode to `(flag, t)` and run to the same certificate d. The proposal layout
returns `some false` and the empty claims layout returns `none`. Both
[literal layouts](../decode/Decode.lean) retain the fixed header
`Local Rusanov flux for Burgers`. The header alone establishes no method
identity. The proof gives byte lists without a serializer, an efficiency
bound or a general JSON guarantee.

The levels are state values, independent of the spatial mesh. The tests
only compare updates. Finite symbolic certification can use more information.
Even one exact value F(1,−1) = W identifies the weight in this family.
The [adaptive extension](../adaptive-order/README.md) handles deterministic
tests that see only these comparison bits. Algorithms inspecting exact flux
values, derivatives or syntax remain outside its scope.

## Offline replay

From the repository root with the [pinned Lean version](../../../lean/lean-toolchain)
and prebuilt libraries under `lean/.lake/packages` or absolute library
directories in `LEAN_PATH`, run

```sh
uv run --offline --no-project --no-python-downloads python3 -B research/numspec-semantics/finite-order/replay.py
```

The [driver](replay.py) runs `lean -j1 -DwarningAsError=true --stdin` once.
It checks the 245 [file family](../order-file/replay.py) reports and nine
exact synthesis evaluations, then the nine additional [grid](../order-grid/replay.py)
reports, five scaling results and two combined theorems. The 40 shared
reports appear once. It checks names in order, rejects extra output and
allows only `propext`, `Classical.choice` and `Quot.sound`.
