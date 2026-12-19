# Exact rounding of signed scaled integers

[ScaledInteger.lean](ScaledInteger.lean) proves `NumSpec.Edge.RN_fixed_scaled_int`
for the [executable rational rounder](../rational-operation-rounding/OperationRounding.lean).
For every precision `p ≥ 3`, integer `n` with `|n| < 2^p` and natural `k`,

```text
RN p (n / 2^k) = n / 2^k.
```

The bound applies to the supplied numerator. The fraction may be unreduced,
and `k` may exceed `p`. For example, three bits suffice for `−6/2^20`.

The bound is sufficient only. At scale `k = 0`, the next binade starts at
`2^p` with spacing 2. Its first point is exact. The midpoint `2^p + 1`
rounds down to `2^p` because the lower index `2^(p−1)` is even. The next
midpoint `2^p + 3` rounds up to `2^p + 4`. The theorem concerns one rational
rounding operation with unbounded exponents. It makes no claim about
hardware, file formats or a global update.

## Proof

Zero follows from the definition of `RN`. For a positive magnitude `m`,
let `a = m.log2`. The [logarithm bounds and rounding law](../rational-operation-law/OperationLaw.lean)
give the ingredients for the positive case. Since `2^a ≤ m < 2^(a+1)`
and `m < 2^p`, we have `a + 1 ≤ p`. Division by `2^k` places `z = m/2^k`
in the binade `L ≤ z < 2L` with `L = 2^(a−k)`. The exponent subtraction
takes place in the integers.

The spacing is `h = 2L / 2^p`. The natural index `i = m · 2^(p−(a+1))`
satisfies

```text
i h = m · 2^(p−(a+1)) · 2 · 2^(a−k) / 2^p = m / 2^k.
```

The distance is zero, strictly below `h/2`. The binade clause of
`RN_roundLaw` gives exact rounding. Its sign symmetry clause extends the
result to negative numerators.

## Offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory of
prebuilt packages for the [pinned toolchain](../../../lean/lean-toolchain).
For a local package cache, run

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-scaled-integer/replay.py
```

The [driver](replay.py) calls the [parent replay](../rational-operation-law/replay.py)
once and checks the SHA-256 digests of both prefix streams. It appends the
proof and checks in the same module so the private logarithm lemma remains
available. It checks command counts and uniqueness for the prefix, suffix
and combined module.

| Stage | Axiom reports | Evaluations | Transcript bytes |
| --- | ---: | ---: | ---: |
| Parent | 700 | 508 | 73,375 |
| Added | 2 | 3 | 221 |
| Combined | 702 | 511 | 73,596 |

The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` and requires success, byte-exact
stdout and empty stderr. Both the private positive case and the public
theorem must report exactly `propext`, `Classical.choice` and `Quot.sound`.

Each evaluation checks 30 inputs at one precision from 3, 53 and 650 bits.
For each of `k = 0` and `k = p + 17`, Lean constructs the fraction from zero
and both signs of `1`, `6` and every integer from `2^p − 1` through `2^p + 3`.
Python independently rounds the numerator using its bit length and exact
`Fraction` arithmetic before applying the binary scale. It also checks the
two midpoint outcomes explicitly. These controls supply no proof premises.
