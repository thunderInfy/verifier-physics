# Localized rounding at 427 bits for steps five and seven

[Range57Round.lean](Range57Round.lean) proves
`NumSpec.Edge.compactDyadic_57_round`. Write `B = 2^106`,
`q = 2^(-323)`, `r = k/(8B)` and `R = 16B/(5k)` for step 5 or 7.
The center `b` and the negated far field `-y` must each be within
20,000,000 of `R`. We require `|x| ≤ 2`, `|y| ≤ b` and integral `2b`.
The small field `x` is on the left for `e = -1` and on the right for
`e = 1`. The rounded face difference must equal the exact difference.
There is no mesh assumption on either neighbor and no compactness,
order or guard premise.

For the exact update `h` and operational update `z`, the theorem gives

```
|z - h| ≤ 2q
z = RN 427 (crossRoundGrid w h)
```

Here `w = q` for `(k,e) = (7,1)` and `w = 2q` otherwise. Two localized
endpoints with the same step and side therefore preserve an exact tie.
By the triangle inequality their signed gap changes by at most `4q`,
so a change in the strict comparison requires an exact gap of magnitude
at most `4q`. This stage makes no global guard, verdict or precision claim.

## Proof

Both interface speeds equal `b`. Expanding the local flux gives the
following identity for the correction `C` before rounding.

```
32 B C = k (e (x² - y²) + 2 b (2 b - x - y))
```

Set `t = B/1000`. Both `b` and `-y` lie in `[L,U]`, with endpoints
`639t, 641t` at five and `456t, 458t` at seven. Since `|x| ≤ t`,
the product `b (2 b - x - y)` lies between `L (3L - t)` and
`U (3U + t)`, while `x² - y²` lies between `-U²` and `t² - L²`.
After scaling by `32B`, these bounds give `B/10 < b-C < 2B/5`.
They place `C` strictly between `B/8` and `B/4` for step seven with
the small field on the right, and between `B/4` and `B/2` otherwise.

The correction thus has binary exponent 103 or 104. Its rounding uses
the stated spacing `w`. Integral `2b` makes `b/w` even, so the parent's
`crossRoundShift` preserves nearest-even midpoint decisions when
subtracting from `b`. This gives the common grid representation before
the final rounding. The grid error is at most `w/2 ≤ q`, which keeps the
grid result within magnitude `B/2`. Applying `RN_abs_pow` at exponent
105 bounds the final rounding error by another `q`.

## Diagnostic controls

The [driver](replay.py) computes exact Fraction traces with nearest-even
rounding at each arithmetic operation. Lean checks the localization and
side conditions, both exact and rounded faces, the rounded difference,
the exact and operational updates, and both grid identities. Five paired
evaluations also check upper minus lower updates in units of `q`.

| Step | Exact gap | Operational gap |
| --- | --- | --- |
| 5 | 0 | 0 |
| 7 | 0 | 0 |
| 5 | 575 | 576 |
| 5 | 1225 | 1224 |
| 7 | 1757 | 1757 |

The first two pairs have distinct centers and small fields `1/2` and
`-1/4`, respectively. Four synthetic evaluations cover both sides of
both steps with seven endpoints each. They use half-integer centers
within one unit of the localization limits, speed ties, small fields
`±2`, zero, and signed odd and even numerators over `B`. The traces
include both signs of error and exact results. These are diagnostics
only and supply no proof premises.

## Offline replay

Use the [pinned toolchain](../../../lean/lean-toolchain) and already
built [locked dependencies](../../../lean/lake-manifest.json).
Set `LEAN_PATH` to the absolute package library directories and run
from the repository root.

```sh
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-57-round/replay.py
```

The driver runs [the sole direct parent](../rational-next-verdict/replay.py)
once and appends the suffix in the same Lean module to retain the private
helpers. [check_prefix](../rational-outer-order/replay.py) checks the
lengths, hashes and distinct command counts for all three stream pairs.
[checked_stage](../rational-shared-precision/replay.py) reconstructs the
suffix and checks the concatenation. The [verifier](../rational-diagnosis/replay.py)
runs `lean -j1 -DwarningAsError=true --stdin` with a 5400-second timeout
and requires exit zero, empty stderr and byte-exact stdout.

The inventories below describe the assembled streams. Local checks use
the pinned parent capture and a focused Lean module with the required
parent declarations. Full combined Lean execution is deferred to integration.

The seven reports cover all six private helpers and the public theorem.
Each report is expected to list only `propext`, `Classical.choice` and
`Quot.sound`.

| Pair | Reports | Evaluations | Source bytes | Expected stdout bytes |
| --- | --- | --- | --- | --- |
| Parent | 1486 | 3493 | 6883645 | 171295 |
| Suffix | 7 | 9 | 50202 | 777 |
| Combined | 1493 | 3502 | 6933847 | 172072 |

| Pair | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Parent | `a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a` | `47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a` |
| Suffix | `426d3f86231ba5decd0e3515b745cfa9384cca8951d9aa036a576078fea937e4` | `444307372d3742577210012c83eea42786ce75a7ceba9c851eacb1e6f533dc5a` |
| Combined | `773a282de1666c2d3d8da8d6f73e4bd9147b0253edeb99baa84d3cbcf240ba30` | `dabce6685cd3f13939e6db12d748eb9de4fcebfcd447a8fa63fcddd910e65f1b` |
