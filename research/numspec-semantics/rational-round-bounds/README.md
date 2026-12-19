# Order and relative error for binary rounding

[RoundBounds.lean](RoundBounds.lean) proves two laws in `NumSpec.Edge` for
the executable [rational rounder](../rational-operation-rounding/OperationRounding.lean).
It rounds to nearest with ties to even and has unbounded binary exponents.

```lean
theorem RN_monotone (p : ℕ) (hp : 3 ≤ p) : Monotone (RN p)
theorem RN_relative (p : ℕ) (hp : 3 ≤ p) (x : ℚ) :
    |RN p x - x| ≤ (1 / (2 : ℚ)^p) * |x|
```

Order is weak because distinct inputs can round to the same value.
The error bound includes zero without dividing by the input. These laws
concern a single rounding operation. They give no guarantee about a
composed update, checker verdicts or hardware arithmetic. The
[compact verdict proof](../rational-verdict-upper/README.md) combines both
laws with local margins and forward errors.

## Derivation

The [rounding law proofs](../rational-operation-law/OperationLaw.lean)
supply the integer specification, exponent bounds and sign symmetry.
Write `N` for `nearestEvenInt`. Its error is at most `1/2`. If `s < t`
and the integers reversed order, then

```text
N(t) + 1 ≤ N(s) ≤ s + 1/2 < t + 1/2 ≤ N(t) + 1.
```

Equal inputs give equal outputs. For any positive spacing `h`, division
by `h` and multiplication by `h` preserve order, so the fixed grid map
`G(t) = N(t / h) h` is monotone.

For positive `x`, let `e = binaryExponent x` and `L = 2^e`.
Then `L ≤ x < 2L` and `RN p x = G(x)` with `h = 2L / 2^p`.
The endpoints `L` and `2L` have integer indices `2^(p−1)` and `2^p`.
The same map `G` fixes both, so `L ≤ RN p x ≤ 2L`. This allows a carry
to the upper endpoint even though `RN` selects a new spacing there.

Two positive inputs in the same binade share this monotone map. For
ordered inputs in distinct binades, the upper endpoint of the first
is at most the lower endpoint of the second. The two closed bounds
therefore give the required order. Scaling the integer error gives

```text
|RN p x − x| = |x / h − N(x / h)| h ≤ h / 2 = L / 2^p ≤ x / 2^p.
```

The definition fixes zero. Sign symmetry from `RN_roundLaw` transfers
both arguments to negative inputs, and comparison with zero handles
inputs of opposite signs.

## Offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory
of prebuilt packages for the [pinned toolchain](../../../lean/lean-toolchain).

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-round-bounds/replay.py
```

The [driver](replay.py) assembles the [sharp replay](../rational-dyadic-sharp/replay.py)
once, checks its source and transcript hashes, and appends only this
stage. It checks command counts and uniqueness for the prefix, new stage
and complete module.

| Stream | Axiom reports | Evaluations | Transcript bytes |
| --- | ---: | ---: | ---: |
| Parent | 763 | 595 | 81,511 |
| Round bounds | 7 | 9 | 758 |
| Complete | 770 | 604 | 82,269 |

| SHA-256 | Parent | Complete |
| --- | --- | --- |
| Module | `b90748489c458664eb786837406d1528b322db92966cfbbd5a51d6a6bb31fe64` | `6b7bdf6500431467ed47d80e74607aea19fd251adf05c07a57b28fa558ebd8a6` |
| Transcript | `5f330a00e6d446d5a28e661eb1babb057586251e4c1478db60a3be1cf6234f4d` | `4cee3809da14c248c3241c7f564529e1dd638ab05d5f91be9293c0e9e8a6fc56` |

The inherited [verifier](../rational-diagnosis/replay.py) invokes
`lean -j1 -DwarningAsError=true --stdin` with a 1,800-second timeout
and requires success, exact stdout and empty stderr. Each public
theorem and all five private helpers must report exactly `propext`,
`Classical.choice` and `Quot.sound`.

For each precision in `3, 53, 221` and exponent in `−1024, 0, 1024`,
Python constructs an ordered list of 17 rational inputs spanning zero
and two adjacent binades on each side. It uses exact `Fraction` arithmetic
and integer rounding on known grids. The lists include both endpoints,
ties with even and odd lower indices, a carry and a non-dyadic rational.
Lean compares the complete rounded list with those results and checks
order and the error inequality. These controls supply no proof premises.
