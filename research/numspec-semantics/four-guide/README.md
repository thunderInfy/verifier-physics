# Can a digit-division tree express the synthesized Burgers flux?

Take **(3/4, 3/4, −1/2, 17/11)** as the values of a flux F in this order.

| A | B | C | W |
| --- | --- | --- | --- |
| F(1,0) | F(0,−1) | F(−1,1) | F(1,−1) |

Synthesis returns a flux with certified CFL radius **22/45**. Yet no
successfully translated expression can even reach 17/11 at (1,−1).
The input **(1/2, 1/2, 0, 11/8)** gives a flux with a digit-division
tree, even though its certified radius **8/11** has denominator 11.

## Check your four numbers

1. For rational inputs, [synthesis](../four-synthesis/README.md) succeeds
   exactly when A and B are at least 1/2, C ≤ 0 and W ≥ max(A,B).
   Forward discovery (`Discover.burgers`) selects the returned certificate
   and its sharp radius. `Center.certify` accepts the returned flux and certificate.
2. On success, reduce each input fraction. **A single tree agrees with
   the returned flux for every real pair (p,q) exactly when each denominator
   has only prime factors from 2, 3, 5 and 7.** Equivalently each input
   belongs to ℤ[1/210], meaning multiplication by some power of 210 gives
   an integer. The radius is separate. Since 210 ≡ 1 modulo 11, neither
   17/11 nor 8/11 belongs to this ring.

[`Synthesis.tree_iff`](Link.lean) uses the four unit observations and
consistency to apply the [tree value theorem](../text-values/README.md).
For the converse, the [tree construction](../text-optimal/README.md)
expresses the [explicit flux](../four-explicit/README.md) with parameters
(2A−1, 2B−1, −2C, W). Synthesis proves pointwise equality to that function,
so the tree agrees everywhere, including away from the four samples.

The [sharp bound](../four-data/README.md) allows real data and any fixed
scale t > 0. At the four locations multiplied by t, the explicit flux
takes the four unit values multiplied by t². For measurements at scale t,
divide by t² first. Synthesis requires rational unit values, and the
ring test applies to those unit values.

Equality of meanings says nothing about literal syntax, checker acceptance
after recompiling the tree, parser completeness, acceptance of arbitrary
files, efficiency or physical validity.

## Combined offline replay

From the repository root with the pinned Lean toolchain and prebuilt
libraries under `lean/.lake/packages` (or absolute library directories
in `LEAN_PATH`), run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/four-guide/replay.py
```

The [driver](replay.py) checks 205 inherited axiom reports, the nine
synthesis evaluations and three theorems in `NumSpec.Rigidity.Synthesis` —
`tree_iff`, `certified_without_tree` and `tree_with_excluded_radius`.
Only `propext`, `Classical.choice` and `Quot.sound` are permitted.
