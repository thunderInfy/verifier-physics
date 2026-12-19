# Compact dyadic false refutations from 3 through 210 bits

For each of these 208 precisions, the [operation-rounded check](../rational-operation-rounding/OperationRounding.lean)
reports a counterexample to the same true local CFL proposal, with bound
`1/4`. The [exact check](../Checker.lean) returns false. The centers vary
with the precision. The step and both outer states stay fixed.

[CompactReversal.lean](CompactReversal.lean) defines `NumSpec.Edge.compactPair p`
and proves the following result in that namespace.

```lean
theorem compactPair_false_refutation {p : ℕ} (hp : 3 ≤ p) (cap : p ≤ 210) :
    let w := compactPair p
    CompactDyadicWitness w ∧ operationClaim.holds ∧ check operationClaim w = false ∧
      checkRounded p operationClaim w = true
```

## The witness and its field budgets

```text
S = 2^106       t = S / 2^p       r = 1/(4S) = 2^(-108)
x = −5t/4       y = −t
u = (S,x,S)     v = (S,y,S)       w = ⟨r,u,v⟩
```

`compactPair_fields` proves the [compact dyadic predicates](../rational-dyadic-exact/DyadicExact.lean).
The absolute numerator and denominator of each reduced state must be
below `10^32`. The step has a larger limit of `10^33`, which accommodates
its denominator `2^108`. Every denominator is a power of two.

Both center magnitudes have the form `n S / 2^j`, with `(n,j) = (5,p+2)`
or `(1,p)`. For `j ≤ 106` the value is an integer. Otherwise the reduced
denominator divides `2^(j−106)`. Across the range the absolute numerator
is at most `5 · 2^103` and the denominator is at most `2^106`.
`compactPair_inputs` proves that rounding fixes all seven inputs for
every `p ≥ 3`, since the only nontrivial significand is `5/4`.

## Why the order reverses

For an ordered pair with these centers, the largest CFL product is
`r S = 1/4`. The proposal holds over the reals by the
[local threshold theorem](../rational-gap/Gap.lean). The exact update
at center `−m` is `S/4 − 3m/4`. Thus `compactPair_exact` gives the
positive step, both box guards, componentwise order and the exact
increase `H(v) − H(u) = 3t/16 > 0`.

Put `d = 2^(−p) ≤ 1/8`. The [rounding law](../rational-operation-law/OperationLaw.lean)
bounds the rounded center square between zero and `2m²`, and
`2m² ≤ 2(5d/4)² S² < d S²`. This is less than half the upward spacing
at `S²`, so both rounded square sums equal `S²`. At `S` the upward
spacing is `2t`. The jump `S + 5t/4` rounds up and the halfway jump
`S + t` rounds back to the even index at `S`.

| Rounded quantity | Center x | Center y |
| --- | --- | --- |
| Positive jump | S + 2t | S |
| Right flux | −S²/4 − St | −S²/4 |
| Left flux | 3S²/4 + St | 3S²/4 |
| Right minus left | −S(S + 2t) | −S² |
| Product with r | −(S + 2t)/4 | −S/4 |
| Updated center | S/4 − 3t/4 | S/4 − t |

The differences, step products and final subtractions are exact on
these rounded operands. The last two outputs lie on the grid of spacing
`t/4` starting at `S/8`. The proof reuses the [cell and grid lemmas](../rational-operation-family/OperationFamily.lean)
and the [connection to HRounded](../rational-operation-reversal/OperationReversal.lean).
`compactPair_rounded` gives both outputs and the drop of `t/4 > 0`.

For any rational bound `c` and `p ≥ 3`, `compactPair_check` gives
the exact verdict false. By `compactPair_checkRounded_iff`, the rounded
verdict is true exactly when `1/4 ≤ c`. The outer state forces this
lower bound, and the remaining guards continue to hold as it increases.

At 211 bits `compactPair_boundary` proves that the first center has
denominator `2^107 > 10^32`. This limits this family. Whether 211 bits
suffice for verdict agreement remains open here. The [538-bit result](../rational-dyadic-sharp/README.md)
concerns uniform update equality. The rounding model uses separate
operations, nearest rounding with ties to even and unbounded exponents.
These results make no claims about hardware behavior or file acceptance.

## Offline replay and trust

From the repository root, set `LEAN_PACKAGES` to the absolute prebuilt
package directory for the [pinned toolchain](../../../lean/lean-toolchain).

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-compact-reversal/replay.py
```

The [driver](replay.py) appends one stage directly to the
[sharp replay](../rational-dyadic-sharp/replay.py). It checks both prefix
hashes, the prefix transcript length and the inventories of the prefix,
suffix and combined module, including duplicate commands. All stages run
in one module. The [verifier](../rational-diagnosis/replay.py) invokes
`lean -j1 -DwarningAsError=true --stdin` and requires success, byte-exact
stdout and empty stderr. Each new declaration, including the six private
helpers, must report exactly `propext`, `Classical.choice` and `Quot.sound`.
The compact driver allows 1,800 seconds for Lean on busy hosts. Other
callers retain the 600-second default. A timeout gives no verdict.

Independent Python `Fraction` controls check field sizes, exact inputs,
guards, both gaps and the rounded trace at every precision from 3 through
210. They reuse the [rational rounding implementation](../rational-operation-rounding/replay.py)
that finds the binade by repeated scaling. Lean evaluates both traces and
verdicts at 3, 4, 53, 104, 105, 106, 113 and 210 bits. These include the
transition from integral to fractional first centers. Both implementations
also check the first denominator at 211. The controls supply no proof premises.

| Stream | Axiom reports | Evaluations | Transcript bytes |
| --- | ---: | ---: | ---: |
| Sharp prefix | 763 | 595 | 81,511 |
| Compact reversal | 15 | 25 | 1,824 |
| Complete replay | 778 | 620 | 83,335 |

| SHA-256 | Sharp prefix | Complete replay |
| --- | --- | --- |
| Module | `b90748489c458664eb786837406d1528b322db92966cfbbd5a51d6a6bb31fe64` | `3ce1f862b864a01981bc6da4f8f8bbc13d106d2658917b082bdae7f2528f715e` |
| Transcript | `5f330a00e6d446d5a28e661eb1babb057586251e4c1478db60a3be1cf6234f4d` | `cd9291335a667b51f1933196b6c987dd7cd24e96697f3797a4e82860a523fea1` |
