# Nearest-even rounding on a binary grid

[OperationLaw.lean](OperationLaw.lean) proves `NumSpec.Edge.RN_roundLaw`
for the [executable rational rounder](../rational-operation-rounding/OperationRounding.lean).
For every precision `p ≥ 3`, rounding commutes with negation. For an integer
`e`, set `L = 2^e` and `h = 2L / 2^p`. On the binade `L ≤ z < 2L`,
the result is `n h` for any natural index `n` satisfying either condition.

* The distance from `z` to `n h` is less than `h/2`.
* The distance is exactly `h/2` and `n` is even.

The upper endpoint `2L` is a possible rounded result. For example, at
three bits in `[1, 2)`, the spacing is `1/4`. The midpoint `15/8` rounds
to `2` because index 8 is even. At input `2` the spacing becomes `1/2`.

The statement retains the precision bound for use by subsequent proofs.
The argument itself only needs positive spacing. It concerns rational
arithmetic with unbounded exponents and makes no hardware claim.

## How the proof works

For nonzero `t`, write `|t| = N/D` using [abs_fraction](../rational-encoding/Encoding.lean).
Both integers are positive. By `Nat.log2_eq_log_two` and the
bounds for `Nat.log`, their integer base-two logarithms `a` and `b` satisfy
`2^a ≤ N < 2^(a+1)` and `2^b ≤ D < 2^(b+1)`. Division gives

```text
2^(k−1) < |t| < 2^(k+1)    where k = a − b.
```

Thus `binaryExponent_bounds` proves that subtracting one exactly when
`|t| < 2^k` places the magnitude in the selected binade. Strict increase
of powers of two makes the exponent unique and identical for both signs.

The floor and its successor bracket the scaled input. The proof checks
that the chosen integer satisfies the half-unit distance and parity rule.
Conversely, for any integer `i` meeting that rule, the floor must be `i`
or `i − 1`. In the latter case a tie forces `i − 1` to be odd, so the
algorithm selects `i`. Negation preserves distance and parity, giving
sign symmetry. Dividing by the positive spacing converts the binade
hypothesis to this integer rule. Multiplication by the spacing restores
the requested result.

## Offline replay

From the repository root, point `LEAN_PACKAGES` at the absolute directory
of prebuilt dependencies for the [pinned toolchain](../../../lean/lean-toolchain).

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-operation-law/replay.py
```

The [driver](replay.py) includes the [parent replay](../rational-operation-rounding/replay.py)
once as the exact source and expected transcript prefix. The single module
keeps the private definitions available. The driver checks inventories
and rejects duplicates. All seven added theorems, including five private
helpers, must report only `propext`, `Classical.choice` and `Quot.sound`.
The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` and requires success, byte-exact
stdout and empty stderr.

| Replay | Axiom reports | Evaluations | Transcript bytes |
| --- | ---: | ---: | ---: |
| Parent | 693 | 503 | 72,617 |
| Added stage | 7 | 5 | 758 |
| Combined | 700 | 508 | 73,375 |

Each evaluation checks zero and 30 signed nonzero inputs at one precision
from 3, 4, 11, 53 and 113 bits. Python constructs binades directly using
`Fraction` and applies `round` to the exact scaled inputs. Lean compares
the exponent, integer index and rounded rational. Controls cover exact
midpoints of both parities, offsets of `h/101` on either side, non-dyadic
fractions and transitions across powers of two. These samples supply no
proof premises.
