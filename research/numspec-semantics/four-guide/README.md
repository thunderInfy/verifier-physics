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

## Why a refuted proposal still gets a certificate

The [pipeline](../pipeline/README.md) first finds the sharp CFL radius for
the expression. It refutes the proposed **1/2** if that exceeds the radius.
Fix A = B = 1/2 and C = 0. The [file theorem's cost formula](../four-file/README.md)
then has a = b = z = 0, so D = m = 0 and **cost = max(1, W)**.

Spell zero as `uL-uL` and set `X=max(uL,uL-uL)`, `Y=max(uL-uL-uR,uL-uL)`,
`E=(X^2+Y^2)/2` and `R=X*Y`. Use F = E + (W − 1)R. At (1,−1) we get
E = R = 1, so F = W. At the other three observations R vanishes, leaving
A, B and C unchanged.

At step ratio λ = 1/2 the proposed CFL box is [−1,1]³. Hold both neighbors
at −1 and raise the center u from 1/2 to 1.

| W | Hand spelling | Sharp radius 1/cost | Proposal 1/2 | H at center 1/2 | H at center 1 |
| --- | --- | --- | --- | --- | --- |
| 11/8 | `E+R/2-R/8` | 8/11 | holds | 3/32 | 5/16 |
| 5/2 | `E+R+R/2` | 2/5 | refuted | −3/16 | −1/4 |

Since F(−1,u) = 0 along this change, the update simplifies to

```text
H(−1,u,−1) = u − F(u,−1)/2 = u − (u² + 1)/4 − (W − 1)u/2.
```

One drop refutes 1/2 in the second row. One rise in the first row cannot
prove monotonicity for every ordered pair. The [checker's sharpness
theorem](../pipeline/Pipeline.lean) gives both the universal guarantee
through the certified radius and failure above it at every fixed λ > 0.
So the second file still certifies **2/5**, even though 1/2 is too large.
[`four_false_proposal`](../four-file/File.lean) gets the same radius and
verdict from a different tuple (3/4, 3/4, −1/2, 2).

Expanding the abbreviations gives these two expressions in table order.

```text
(max(uL,uL-uL)^2+max(uL-uL-uR,uL-uL)^2)/2+max(uL,uL-uL)*max(uL-uL-uR,uL-uL)/2-max(uL,uL-uL)*max(uL-uL-uR,uL-uL)/8
(max(uL,uL-uL)^2+max(uL-uL-uR,uL-uL)^2)/2+max(uL,uL-uL)*max(uL-uL-uR,uL-uL)+max(uL,uL-uL)*max(uL-uL-uR,uL-uL)/2
```

Run [examples.py](examples.py) from the repository root with the
[pinned Lean](../../../lean/lean-toolchain) and prebuilt libraries under
`lean/.lake/packages/*/.lake/build/lib/lean` or set `LEAN_PATH` to their
absolute directories.

```sh
uv run --offline --no-project --no-python-downloads python3 -B research/numspec-semantics/four-guide/examples.py
```

The script checks the observations and updates with exact fractions.
It reads [local.json](../../../papers/sclit-2027/local.json) once and
checks each hand spelling in two temporary files. Using `"claims": {}`
changes only the verdict to `proposal=absent`. The radius and all three
printed triples stay identical. Both literal layouts require the header
`Local Rusanov flux for Burgers` even though these formulas differ from
local Rusanov. The checker certifies the expression. These examples
provide no general serializer or numerical accuracy guarantee.

## From tree meanings to files

`tree_iff` stops at equality of real values. Getting a certified file takes
further steps.

* [Text completeness](../text-complete/README.md) proves that each tree's
  spelling parses back to that tree and characterizes feasible translations.
* [Checked spelling](../checked-spelling/README.md) gives a spelling for
  representable synthesis results that passes discovery with the same radius.
  Recompilation may change the certificate rays.
* [Byte roundtrip](../byte-roundtrip/README.md) recovers the flag and tree
  for either literal layout. Decoding alone gives no monotonicity verdict.
* [The four-observation file theorem](../four-file/README.md) gives one tree
  and one optimal certificate for both layouts and characterizes attainable
  positive bounds. It makes no claim about arbitrary JSON.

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
