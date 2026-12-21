# Step-three endpoint rounding at 427 bits

[Three427Endpoint.lean](Three427Endpoint.lean) proves
`NumSpec.Edge.compactDyadic_three427_endpoint` for the rational local
Rusanov update. Write `B = 2^106`, `q = 2^(-323)` and
[`r = first428Step`](../rational-first-428/First428.lean) `= 3/(8B)`.
Let `h` be the [exact update](../Checker.lean) and `z` the
[operation-by-operation update](../rational-operation-rounding/OperationRounding.lean)
at 427 bits.

The compact dyadic triple has center `b` and neighbors `x,y` in either
order. Both `b` and `−y` are integers in `[1.066B, 1.067B]`, with
`|y| ≤ b` and `|x| ≤ 3`. The theorem assumes that the rounded difference
of the rounded face fluxes equals the exact flux difference. Under these
hypotheses it proves

* `|z−h| ≤ q`.
* `z·2^321` is an integer.
* If `z ≠ h` then `|x| < 5/4`.

The result concerns one endpoint. It gives no general error sign,
reflection rule, global range or verdict.

## Proof

The center sets both speeds, including a tie. Let `C` be the step times
the exact right flux minus the step times the exact left flux. The
[face identity](../rational-three/Three.lean) gives

```text
32 B C = 3 [e(x²−y²) + 2b(2b−x−y)]
```

Here `e = −1` for small left and `e = 1` for small right. Set
`L = 1066/1000`, `U = 1067/1000` and `t = 1/1024`. The absolute
difference of the squares is at most `U²B²`. Since `3 ≤ tB`, the
factor `2b−x−y` lies between `(3L−t)B` and `(3U+t)B`. Both factors
of the product are positive, so multiplying their respective bounds gives

```text
1/2 < 3/32 [−U² + 2L(3L−t)] ≤ C/B ≤ 3/32 [U² + 2U(3U+t)] < 4/5.
```

[Dyadic scaling](../rational-dyadic-exact/DyadicExact.lean) makes
`Z = Bx` integral. When `|x| ≥ 5/4`, the
[reduced numerator bound](../rational-penultimate-arithmetic/PenultimateArithmetic.lean)
already makes `2^105 x` integral, so `Z` is even. Both `c = Bb` and
`Y = By` are multiples of four. As `1/q = 32B³`, the integer

```text
P = C/q = 3 [e(Z²−Y²) + 2c(2c−Z−Y)]
```

is congruent to `3eZ²` modulo four. An even square gives residue zero
and an odd square gives one before multiplication by `3e`. Hence
`P` never has residue two.

The correction lies between `2^105` and `2^106`. Its 427-bit spacing
is `2^(-321) = 4q`. Write the rounded correction as `4Nq`. The
[nearest rounding bound](../rational-cross-round/CrossRound.lean)
gives `|P−4N| ≤ 2`. Either extreme would require residue two, so
the distance is at most one. It vanishes for even `Z`.

Finally, `b−4Nq` lies strictly between zero and `B` and belongs to
the same grid. Its scaled numerator fits in `106 + 321 = 427` bits.
[Exact rounding of scaled integers](../rational-scaled-integer/ScaledInteger.lean)
therefore preserves the subtraction, which leaves only the correction error.

## Diagnostics

[replay.py](replay.py) crosses both neighbor orders with
`b = first428Lower` or `first428Lower + 1027000`, `y = −b` or `1−b`,
and `x = X/B` for nine values of `X` including zero and both signs
of `1`, `2`, `5B/4` and `3B`. The 72 cases cover speed ties, strict
speed inequalities, both one-unit errors and exact updates with nonzero
small fields.

Python uses [exact fractions](../rational-output-family/replay.py) and an
[independent binary rounding trace](../rational-operation-rounding/replay.py).
Lean checks compactness, the input bounds and both speeds, then compares
the exact and rounded faces, the difference, the correction, the two
updates and their signed difference with the Python values. It also
checks the final grid and the implication for nonzero errors. These
evaluations supply diagnostics only. The proof uses none of the samples.

## Offline replay

Use the [pinned toolchain](../../../lean/lean-toolchain) and
[locked dependencies](../../../lean/lake-manifest.json) already built.
Set `LEAN_PATH` to the absolute package library directories and run from
the repository root.

```sh
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-three-427-endpoint/replay.py
```

The driver calls its [sole parent](../rational-next-verdict/replay.py)
once. It appends the proof and checks in the same Lean module to retain
access to private lemmas. [Prefix checks](../rational-outer-order/replay.py)
verify byte counts, SHA-256 digests and distinct command inventories for
each pair. [Stage reconstruction](../rational-shared-precision/replay.py)
checks the suffix against both assembled streams. The
[verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 5400-second timeout
and requires exit zero, empty stderr and byte-exact stdout.

All eight private helpers and the public theorem report only
`propext`, `Classical.choice` and `Quot.sound`. The combined pins
describe the assembled source and expected output. Full Lean replay
is deferred to integration.

| Pair | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 1486 | 3493 | 6883645 | 171295 |
| Suffix | 9 | 72 | 268251 | 1337 |
| Combined | 1495 | 3565 | 7151896 | 172632 |

| Pair | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Parent | `a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a` | `47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a` |
| Suffix | `383972adf34a9d3e798bc924c0870d47f316fbf397a36f3be7d886b42768d24c` | `14489a7effac38abce610bade8433f1e57f5cf39419617242b065508efa87e25` |
| Combined | `d247485000d0072de3707ddd01d4dbd40f4553056d7ab0d27460965764fe7a20` | `17ac4d76d5c6c0587ecb45159a8352677a2e4ec7cb6661effcdfc9114bdc48ed` |
