# Exact rational margins for compact dyadic states

[VerdictMargins.lean](VerdictMargins.lean) proves three bounds in
`NumSpec.Edge` for the [local Rusanov flux and update](../Checker.lean).
Write `N = 10^32`. The abbreviation `MarginState x` requires the reduced
absolute numerator and denominator of a rational `x` to be below `N` and
the denominator to be a power of two, including one. This matches one
field of [CompactDyadicStates](../rational-dyadic-exact/DyadicExact.lean).

For compact states `s < t`, set `h = t − s` and `B = max(|s|, |t|)`.
Write `F(x,y) = eval x y Paper.localFlux` and
`H(a,x,c) = H Paper.localFlux r (a,x,c)`.

| Theorem | Additional hypotheses | Conclusion |
| --- | --- | --- |
| `margin_spacing` | None | `1/N < h` and `B ≤ N h` |
| `margin_outer` | Compact `y`, with `M = max(B, abs(y))` | `F(t,y) − F(s,y) ≥ M²/(8 N²)` |
| `margin_center` | Compact `a,c`, with `M = max(B, abs(a), abs(c))`, `0 < r` and `r M ≤ 1/3` | `H(a,t,c) − H(a,s,c) ≥ M/(6 N²)` |

The step can be any rational satisfying the two center hypotheses.
The outer theorem treats the first coordinate only. The
[compact verdict proof](../rational-verdict-upper/README.md) uses reflection
for the second coordinate and combines these margins with rounding errors.
It makes no claim of optimality, hardware behavior or file acceptance.
The checker is unchanged.

## A common estimate

Take the larger reduced denominator `d`. Both denominators divide it,
so the integer difference `td − sd` is at least one. Hence
`h ≥ 1/d > 1/N`. One endpoint has denominator `d` and magnitude at most
`(N − 1)/d ≤ (N − 1)h`. The other magnitude differs by at most `h`,
giving `B ≤ N h` even for zero or opposite signs.

For either choice of `M`, the [state bound](../rational-dyadic-sharp/DyadicSharp.lean)
gives `B ≤ M < N`, so `M ≤ N² h`. Put `W = h (M − B + h/2)`.
The nonnegative square `(M − B)²` and the two spacing estimates give

```text
M² ≤ B² + 2 M (M − B) ≤ N² h² + 2 N² h (M − B) = 2 N² W.
```

Thus `margin_weight` can use the common lower bound
`M²/(8 N²) ≤ W/4` without a case split on the ratio of `B` to `M`.

## Outer flux

Let `k = |y|`, `P(x) = (x+k) |x+k|` and `R(x) = 4 F(x,y) − P(x)`.
Using [local_formula and split_at](../rational-strict/Strict.lean),
`margin_residual` proves that `R` is nondecreasing. On each closed
interval, expansion for `l ≤ q` gives the following increments.

```text
q ≤ −k          R(q) − R(l) = 2 (q−l) (y+k)
−k ≤ l ≤ q ≤ k  R(q) − R(l) = 0
k ≤ l           R(q) − R(l) = 2 (q−l) (l+q−y−k)
```

Each expression is nonnegative. The branches agree at both endpoints,
so the same ordering holds across the joins. For `k ≥ B`, the signed
square gains `h (s+t+2k) ≥ W`. For `k ≤ B`, we have `W = h²/2`.
On one side of `−k` the gain is at least `h²`. Across it the gain is
`(s+k)² + (t+k)² ≥ h²/2`. Thus the flux gains at least `W/4`.

## Center update

For either neighbor `y`, set `m(x) = max(|x|, |y|)`, `G(x) = m(x)(x−y)`
and `z = (s+t)/2`. The reverse triangle inequality and taking a maximum
with the fixed magnitude give `|m(t) − m(s)| ≤ h`. Expanding at the
midpoint yields

```text
G(t) − G(s) = h (m(t)+m(s))/2 + (m(t)−m(s)) (z−y)
            ≤ h (2 M + |z|).
```

By [center_change](../rational-three/Three.lean) the update gains `h`
minus `r` times the average of these two increments. With `r M ≤ 1/3`
and `|z| ≤ B − h/2`, multiplying the update gain by `3 M` gives at
least `h (M − |z|) ≥ W`. Since `s < t` implies `M > 0`, the common
estimate gives the stated center margin.

## Offline replay and trust

From the repository root, set `LEAN_PACKAGES` to the absolute directory
of prebuilt packages for the [pinned toolchain](../../../lean/lean-toolchain).

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-verdict-margins/replay.py
```

The [driver](replay.py) calls the [parent replay](../rational-dyadic-sharp/replay.py)
once, checks its inventory and hashes, and appends `stage()` with the
parent's `assemble`. The standalone `stage()` returns just the additional
source and expected output as a pair of byte strings. Inventory checks
reject duplicate reports or evaluations within the stage and across
the complete module.

| Stream | Reports | Evaluations | Source bytes | Transcript bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 763 | 595 | 777,373 | 81,511 |
| Stage | 11 | 18 | 32,570 | 1,165 |
| Complete | 774 | 613 | 809,943 | 82,676 |

| Stream | Source SHA-256 | Transcript SHA-256 |
| --- | --- | --- |
| Parent | `b90748489c458664eb786837406d1528b322db92966cfbbd5a51d6a6bb31fe64` | `5f330a00e6d446d5a28e661eb1babb057586251e4c1478db60a3be1cf6234f4d` |
| Stage | `c2d139f5093bb6440c70f3413d2a0c694f9eb93a6d6e0af585053d7b30ebaa8e` | `2fb23058c852ad582b0b29622692ba711cf32c8cbecc36f9f110ba785c2155d8` |
| Complete | `98d7fd22541e3cde65f72168b3f5176c866938805af9ea65a770e689002740f6` | `3e7577a45a5e56cc747fed83ebf4ceed9d12662442789040fe4069b421176319` |

The [verifier](../rational-diagnosis/replay.py) runs the single module
through `lean -j1 -DwarningAsError=true --stdin` with a 1,800-second
timeout. It requires exit zero, byte-exact stdout and empty stderr.
The expected reports require only `propext` for `MarginState` and exactly
`propext`, `Classical.choice` and `Quot.sound` for the ten theorems, including all seven private helpers.

The controls compare Lean with independent [Fraction calculations](../rational-output-family/replay.py)
of both fluxes and updates. They check spacing, both margins and the box
at equality and in its interior. Cases include both signs of the fixed
state, sonic endpoints and crossings, zero, opposite signs, the largest
allowed numerator magnitude, and grid spacing `2^−106`. Two cases attain
`B = N h` with different endpoints on the finer grid. The evaluations
supply no proof premises.
