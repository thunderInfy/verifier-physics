# Exactly 430 bits inside the CFL box

[DyadicGuard.lean](DyadicGuard.lean) proves a sharp precision threshold for
the [operation-rounded](../rational-operation-rounding/OperationRounding.lean)
local Rusanov update. The results live in `NumSpec.Edge`.

* `compactDyadic_guarded_update` proves that `HRounded p` equals
  [`H`](../Checker.lean) at `Paper.localFlux` for every positive compact
  dyadic step and compact dyadic triple in the box at `1/2` when `430 ≤ p`.
* `compactDyadic_guarded_iff` proves that, for each rational
  `1/3 ≤ c ≤ 1/2`, equality on all such inputs in the box at `c` holds
  if and only if `430 ≤ p`.
* `compactDyadic_guarded_verdict` proves that `checkRounded p` and `check`
  agree for every compact dyadic witness when `c ≤ 1/2` and `430 ≤ p`.
  If positivity, either box or componentwise order fails, both checks
  return false. When the guards pass, both triples lie in the box at
  `1/2`, so the two updates agree separately.

The [compact dyadic predicates](../rational-dyadic-exact/DyadicExact.lean)
require reduced rationals with power-of-two denominators, including one.
The absolute numerator and denominator are each below `10^32` for a state
and below `10^33` for a step. A witness contains one step and two triples.
The [unguarded threshold](../rational-dyadic-sharp/README.md) is 538 bits.

## Why 430 bits suffice

Write `u = (a,b,d)`, `M = 10^32 − 1` and `S = max(|a|,|b|,|d|)`.
The state bound gives `S ≤ M`. Positivity and the box give `rS ≤ 1/2`.
Using the interface bound from [DyadicSharp.lean](../rational-dyadic-sharp/DyadicSharp.lean)
at the actual maximum speed gives

```text
ΔF = F(b,d) − F(a,b)
|F(x,y)| ≤ 3S²/2
|rΔF| ≤ 3rS² ≤ 3S/2 ≤ 3M/2 < 2^107.
```

To bound the final subtraction, keep the center fixed. The
[interface inequalities](../rational-strict/Strict.lean) `local_mono` and
`local_anti` give

```text
H(−S,b,−S) ≤ H(a,b,d) ≤ H(S,b,S).
```

For either endpoint `z = ±S` both interface speeds equal `S`.
Hence `H(z,b,z) = b + rS(z−b)` is a convex combination of `b` and `z`.
This proves `|H| ≤ S < 2^107` without varying the center.

A value at scale `k` is an integer divided by `2^k`. States have scale
106 and the step has scale 109. The dyadic flux proof gives exact
interface evaluations from 429 bits, each at scale 214 with magnitude
below `2^215`. Their difference at scale 214 has magnitude below
`2^216`, so it rounds exactly at 430 bits. Multiplication by the step
and subtraction from the widened center give integer representations
at scale 323. The two magnitude bounds above put both scaled integers
strictly below `2^(323+107)` in absolute value. `DyadicBound.round` and
[`RN_fixed_scaled_int`](../rational-scaled-integer/ScaledInteger.lean)
therefore fix both remaining operations.

## One example for every smaller precision

Take `r = 1/2^109`, `t = 1/2^106` and `u = (M,M,−t)`. The box holds
already at `1/3` since `rM ≤ 1/3`. Direct substitution gives

```text
F(M,−t) − F(M,M) = (M+t)²/4
H = n / 2^323
n = M 2^323 − (M 2^106 + 1)².
```

`dyadicGuard_fields` and `dyadicGuard_exact` use `decide +kernel` to
check the fields, denominator powers, positivity, box and exact output.
The reduced numerator is odd and satisfies `2^429 < n < 2^430`.

`dyadicGuard_ne` uses the [rounding index and shift lemmas](../rational-dyadic-lower/DyadicLower.lean).
The last rounding must return `i 2^k` with integral `i,k` and
`|i| ≤ 2^p`, even at precision zero. For `p < 430`, equality would give
`i 2^(k+323) = n`. A nonpositive shift leaves the magnitude too small
and a positive shift makes the result even. This excludes every
smaller precision independently of the intermediate roundings.

Sharpness concerns uniform update equality for `1/3 ≤ c ≤ 1/2`.
The [429-bit verdict proof](../rational-high-verdict/README.md) shows
that both checks agree on compact dyadic witnesses for every `p ≥ 429`
and `c ≤ 1/2`, even when one update changes. The
[first guard theorem](../rational-first-428/README.md) gives agreement
for all `p ≥ 428` below the first failure at 428 bits, in particular
for `c < first428E + 3081003/2^109` by the
[step-three range proof](../rational-three-range-verdict/README.md). The [427-bit theorem](../rational-427-extension/README.md)
covers every `p ≥ 427` for `c < first428E`.
The [427-bit range theorem](../rational-57-verdict/README.md) reaches
`c < first428E + 3081003/2^109` from 427 bits.
The [least single agreeing precision](../rational-precision-brackets/README.md)
is 429 from `movingThreeB` through 1/2. The [Low proof](../rational-moving-low/README.md)
extends this to `movingOneB`. Both the individual minimum and the least
uniform cutoff are 429 from `movingOneB` through 1/2, including the
[macro range](../rational-half-verdict/README.md). These verdict results give no CFL
monotonicity result. The model uses
separate binary operations, ties to even and unbounded exponents.
It makes no hardware or file acceptance claims.

## Offline replay and trust

Run from the repository root with `LEAN_PACKAGES` pointing to the absolute
prebuilt package directory for the [pinned toolchain](../../../lean/lean-toolchain).

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-dyadic-guard/replay.py
```

The [driver](replay.py) calls the [sharp replay](../rational-dyadic-sharp/replay.py)
once and verifies its source and transcript hashes, counts and transcript
length before appending this stage. It checks command counts and uniqueness
in the suffix and full module. The [verifier](../rational-diagnosis/replay.py)
runs `lean -j1 -DwarningAsError=true --stdin` and requires success, byte-exact
stdout and empty stderr. All eleven new declarations, including the three
private helpers, must report exactly `propext`, `Classical.choice` and
`Quot.sound`.

| Stream | Axiom reports | Evaluations | Transcript bytes |
| --- | ---: | ---: | ---: |
| Sharp prefix | 763 | 595 | 81,511 |
| Guard stage | 11 | 20 | 1,175 |
| Complete replay | 774 | 615 | 82,686 |

| SHA-256 | Sharp prefix | Complete replay |
| --- | --- | --- |
| Module | `b90748489c458664eb786837406d1528b322db92966cfbbd5a51d6a6bb31fe64` | `f254d8e7395a0f05c0e13a2b8b1d456dae303ef805df13b32cd4cc77e39f81c7` |
| Transcript | `5f330a00e6d446d5a28e661eb1babb057586251e4c1478db60a3be1cf6234f4d` | `db86d7be22a1bee10b637ada24bf29cc3554d35628bae5b439385470a345d06b` |

Independent Python `Fraction` calculations check both fluxes, the rounded
coefficients, difference, product and final result at 0, 1 and 427 through
432 bits. At zero bits both coefficients round to zero. At 430 and 431
bits the verdict controls cover a strict drop at `1/2`, an ordered pair
at `1/3` and failures of each guard in isolation. The negative step
produces unequal updates while both checks reject. These finite checks
supply no proof premises.
