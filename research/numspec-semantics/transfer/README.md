# From a resolved sector to two endpoint rays

Run from the repository root with the pinned Lean toolchain already installed
and its dependencies prebuilt under `lean/.lake/packages`.

```bash
bash research/numspec-semantics/transfer/check.sh
```

For a separate dependency tree, use

```bash
LEAN_PACKAGES=/absolute/path/to/packages bash research/numspec-semantics/transfer/check.sh
```

[The replay](check.sh) sets `ELAN_TOOLCHAIN` from `lean/lean-toolchain` and
joins the packages' `*/.lake/build/lib/lean` directories into `LEAN_PATH`.
It sends one source to `lean -j1 -DwarningAsError=true --stdin`, with one
noncomputable section around `sectors/Common.lean`. The source includes
the checker, ray evaluator and certificate, sector definitions and proofs,
then the transfer proofs and [examples](Examples.lean). The script checks
the full axiom report against `propext`, `Classical.choice` and `Quot.sound`.

## Using the lemmas

In `NumSpec.Transfer`, [Substitution.lean](Substitution.lean) defines
`subLine U V` and `subQuad U V` for the change of weights
`x = U.1 X + U.2 Y` and `y = V.1 X + V.2 Y`.
Given componentwise nonnegative rational rows and a successful resolution,
`linear_subst` and `quadratic_subst` prove the new evaluator returns
`some` of the transformed coefficients. The rows may vanish or be dependent.
If a strict maximum becomes a tie, `selectMax_subst` uses equality of
the two transformed lines. An unresolved expression may resolve after
restriction, so the implication only goes from success to success.

[Endpoints.lean](Endpoints.lean) uses `sideQuad` for the quadratic of
`F(p,q)` when `rev = false` and `−F(q,p)` when `rev = true`.
Given `h : Sectors.coefficients f rev i j first = some (u,v)`, use
`endpoint_transfer h diag` for both successful resolutions, equality of
their X² coefficients and the right minus left XY coefficient.
Equivalently, `endpointDelta_eq h diag` gives a rational `d` with

```lean
endpointDelta f rev i j first diag = some (0, if diag then v else u, d)
```

Here X weights the anchor and Y weights the comparison endpoint. The
table gives unsigned magnitudes before applying signs `i` and `j`.

| first | diag | anchor (p,q) | endpoint q | selected slope |
| --- | --- | --- | --- | --- |
| true | false | (1,0) | 0 | u |
| true | true | (1,1) | 0 | v |
| false | false | (0,1) | 1 | u |
| false | true | (1,1) | 1 | v |

The signed endpoint p values are `pL i` and `pR i`, the sorted pair
of zero and `Sectors.sign i`. Their gap is one by `endpoint_gap`.
Each endpoint and anchor is the origin or a generator of the closed
triangle. The chosen anchor is always a non-origin vertex.

The transfer works for either vertex and either sign of the selected
slope. Choosing an extremum, combining interfaces and establishing a
CFL bound are outside the theorem.
