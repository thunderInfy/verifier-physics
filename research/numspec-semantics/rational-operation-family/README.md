# A rounded reversal at every binary precision from three

For every natural precision `p ≥ 3` and every rational rounding map
`R` satisfying `OperationRoundLaw p R`, the [local Rusanov update](../Checker.lean)
with rounding at each arithmetic operation reverses an ordered pair.
The exact update strictly preserves the order on the same pair.

[OperationFamily.lean](OperationFamily.lean) defines `NumSpec.Edge.operationPair p`
as a witness with step `r` and triples `u` and `v`.

```
t = 1 / 2^p                   r = 2t
x = −t − 2t²                  y = −t
u = (1, x, 1)                 v = (1, y, 1)
```

| Theorem in `NumSpec.Edge` | Result |
| --- | --- |
| `operationPair_exact hp` | For `hp : 3 ≤ p`, the step satisfies `0 < r ≤ 1/4`, both triples satisfy `inBox r r`, and `ordered u v` holds. The exact gap `H Paper.localFlux r v − H Paper.localFlux r u` equals `(1−r) 2t² > 0`. |
| `operationPair_rounded hp law` | Given `law : OperationRoundLaw p R`, the inputs `1, x, y, r` are fixed by `R`. The outputs on `u, v` are `−x, −y` respectively. |
| `operationPair_reversal hp law` | The same guards hold together with strict exact increase and `operationUpdate R r v < operationUpdate R r u`. |

## Arithmetic and scope

`OperationRoundLaw` requires odd symmetry. For any integer exponent
`e`, take `L = 2^e`, `h = 2tL` and `L ≤ z < 2L`. For each natural
`n`, the law requires `R z = nh` if `|z − nh| < h/2` or if equality
holds and `n` is even. There is no separate premise at zero.

The expression follows the syntax of `Paper.localFlux`. Inputs, absolute
values and maxima are exact. With `F = operationFlux R` the two trees are

```
F(a,b) = R(R(R(1/4) * R(R(a*a) + R(b*b)))
           − R(R(1/2) * R(max(|a|,|b|) * R(b−a))))
operationUpdate R r (a,b,c) = R(b − R(r * R(F(b,c) − F(a,b))))
```

In the binade starting at `t²`, the discarded term in `x²` is
`4t⁴ < t³`, less than half a step. Both rounded squares are small
enough that adding one and rounding gives one. The jump `1−y = 1+t`
is halfway between one and `1+2t`. The index of one is `2^(p−1)`,
which is even. The jump `1−x` lies just above that midpoint.

| Center | Rounded square | Rounded right jump | Right flux | Left flux | Output |
| --- | --- | --- | --- | --- | --- |
| `x` | `(1+4t)t²` | `1+2t` | `−1/4−t` | `3/4+t` | `t+2t²` |
| `y` | `t²` | `1` | `−1/4` | `3/4` | `t` |

The remaining products, differences and outputs in the two traces
land on their binary grids. The rounded gap is `−2t²`.

The theorem is conditional on the local law with unbounded exponents.
It does not certify an executable rounder or address a compact file
format, hardware behavior, finite exponent ranges or general IEEE
arithmetic.

## Offline replay

From the repository root, use the [pinned Lean toolchain](../../../lean/lean-toolchain)
and set `LEAN_PACKAGES` to the absolute path of the prebuilt packages.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-operation-family/replay.py
```

The [driver](replay.py) takes the [denominator minimum replay](../rational-denominator-minimum/replay.py)
once as an exact prefix. It pins the module and transcript by SHA-256
and checks counts and duplicate commands for the prefix, new stage
and combined module. `REPORTS` and `CASES` describe only the new stage.

Python `Fraction` controls locate the binade by integer bit lengths and
round the exact step quotient to nearest with ties to even. They evaluate
both expression trees at every precision from 3 through 256. At 3, 4,
24, 53 and 256 bits, Lean checks the guards and exact updates and then
replays the two rounded traces using finite tables of changed values.
A separate probe adds 1/8 at each rounding call to exercise the expression
tree even at exact constants. Neither the tables nor the probe are
assumptions of the proof.

The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` once and requires success, exact
stdout bytes and empty stderr. All 12 new declarations, including five
private helpers, report only `propext`, `Classical.choice` and `Quot.sound`.

| Stream | Axiom reports | Evaluations | Transcript bytes |
| --- | ---: | ---: | ---: |
| Prefix | 679 | 485 | 71,212 |
| New stage | 12 | 11 | 1,237 |
| Combined | 691 | 496 | 72,449 |

| SHA-256 | Module | Transcript |
| --- | --- | --- |
| Prefix | `cc191b5ed17811f0971972345269027e095bd9288ed58478f396484dd9cf23ea` | `125f2962f77598b97ad351118b60cc0f25df843610b70a8a3c227a4cc05d847c` |
| Combined | `52754fe240c183a3be8c42fc8db64622f4b4c2f57e656dd39e7caffd1d261aab` | `23dfac907537c62a49c6ca6f7a0644852b3a27819a75719bfbeafbb8d38155e3` |
