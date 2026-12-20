# Compact dyadic false refutations from 1 through 212 bits

At every positive precision through 212 bits the [operation-rounded check](../rational-operation-rounding/OperationRounding.lean)
reports a counterexample to the **same true local Rusanov bound `1/3`**.
The [exact check](../Checker.lean) returns false. All seven rational inputs
are fixed by rounding. The exact update strictly increases between the two
ordered triples while the rounded update strictly decreases.

In fact, one witness per precision works simultaneously for every rational
bound in `[19/64, 1/3]`. The exact box guards hold at `19/64` and remain
true as the bound increases. The [local threshold theorem](../rational-gap/Gap.lean)
proves the proposal over the reals up to and including `1/3`.

[CompactReversal.lean](CompactReversal.lean) proves both results below
in `NumSpec.Edge`.

```lean
theorem compactDyadic_false_refutation (p : ℕ) (hp : 1 ≤ p) (cap : p ≤ 212) :
    ∃ w : Witness, CompactDyadicWitness w ∧ RN p w.lam = w.lam ∧
      Prod.map (RN p) (Prod.map (RN p) (RN p)) w.u = w.u ∧
      Prod.map (RN p) (Prod.map (RN p) (RN p)) w.v = w.v ∧
      H Paper.localFlux w.lam w.u < H Paper.localFlux w.lam w.v ∧
      ∀ c : ℚ, 19/64 ≤ c → c ≤ 1/3 →
        let s : Claim := ⟨Paper.localFlux, c⟩
        check s w = false ∧ checkRounded p s w = true ∧ s.holds

theorem compactDyadic_verdict_lower {p : ℕ} (hp : 1 ≤ p)
    (agree : ∀ w : Witness, CompactDyadicWitness w →
      checkRounded p ⟨Paper.localFlux, 1/3⟩ w = check ⟨Paper.localFlux, 1/3⟩ w) :
    213 ≤ p
```

Thus **213 bits are necessary** for uniform verdict agreement at `1/3`
among positive precisions. The later [equal-center examples](../rational-outer-pointwise/README.md)
exclude 213 as well, and the [sharp verdict theorem](../rational-verdict-sharp/README.md)
proves sufficiency at 214.
The [538-bit result](../rational-dyadic-sharp/README.md) concerns uniform
equality of updates. The model rounds separate operations to nearest with
ties to even and unbounded exponents. These results make no claims about
hardware behavior or file acceptance.

## The two smallest precisions

Write `u = (a,x,b)` and `v = (a,y,b)`. Both witnesses have step `r = 1/4`
and maximum CFL product `1/4`. The proof uses `decide +kernel` directly
at 1 and 2 bits. The proof of `RN_operationRoundLaw` assumes `3 ≤ p`.

| Bits | Witness | (a,b) | (x,y) | Exact outputs | Rounded outputs |
| ---: | --- | --- | --- | --- | --- |
| 1 | `compactOne` | (−1,−1/2) | (1/4,1/2) | (3/32,19/64) | (1/8,0) |
| 2 | `compactTwo` | (−1,−1) | (−3/16,−1/8) | (−25/64,−11/32) | (−1/4,−3/8) |

## The family from 3 through 210 bits

For these 208 precisions `compactPair_false_refutation` also gives a
false refutation of `operationClaim` at `1/4`. Only the centers vary.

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

### Why the order reverses

For an ordered pair with these centers, the largest CFL product is
`r S = 1/4`. The exact update at center `−m` is `S/4 − 3m/4`.
`compactPair_exact` gives the positive step, both box guards,
componentwise order and the exact increase `H(v) − H(u) = 3t/16 > 0`.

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
denominator `2^107 > 10^32`. This limits the family `compactPair`.
A different compact witness gives false refutations at both 211 and 212.

## One pair at 211 and 212 bits

```text
T = 2^106       q = 1/T       S = 19T/16       r = q/4
u = (S,90q,−S)                v = (S,91q,−S)
```

For `compactHigh`, the outer states are integers of magnitude below
`10^32`. The two centers have reduced denominators `2^105` and `2^106`.
The step denominator is `2^108`. The maximum CFL product is `r S = 19/64`.
At center `m`, the exact right and left fluxes are
`(3S² + m²)/4 + Sm/2` and `(3S² + m²)/4 − Sm/2`. Their difference is
`Sm`, so the exact update is `45m/64`. The exact increase is `45q/64`.

The jumps have magnitudes `S ± m`. At 211 bits the spacing near `S` is
`4q`. The offset `90q` is halfway and rounds to an offset of `88q` by
even parity, while `91q` rounds to `92q`. At 212 bits the spacing is
`2q`, so `90q` is exact and `91q` rounds to `92q` by even parity.

At both precisions the rounded flux difference grows by 8 between
centers. Its product with the step grows by `2q`, twice the increase
in the center itself. Thus the rounded update drops by `q`.
`compactHigh_trace` proves the product `r S`, exact gap and rounded
outputs by kernel computation.

| Bits | Rounded flux differences | Rounded step products | Rounded outputs | Rounded verdict at 1/3 |
| ---: | --- | --- | --- | --- |
| 210 | (96,96) | (24q,24q) | (66q,67q) | false |
| 211 | (104,112) | (26q,28q) | (64q,63q) | true |
| 212 | (104,112) | (26q,28q) | (64q,63q) | true |
| 213 | (108,108) | (27q,27q) | (63q,64q) | false |

Each row uses the same `compactHigh` witness. At 210 bits the distinct
witness `compactPair 210` still reverses the order. The 213-bit control
only determines what happens on this pair.

## Offline replay and trust

From the repository root, set `LEAN_PACKAGES` to the absolute prebuilt
package directory for the [pinned toolchain](../../../lean/lean-toolchain).
Adjust the first line if the prebuilt packages are elsewhere.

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
stdout and empty stderr. Each new declaration, including the seven private
helpers, must report exactly `propext`, `Classical.choice` and `Quot.sound`.
The compact driver allows 1,800 seconds for Lean on busy hosts. Other
callers retain the 600-second default. A timeout gives no verdict.

Independent Python `Fraction` controls check field sizes, exact inputs,
guards, both gaps and the rounded trace at every precision from 3 through
210. They reuse the [rational rounding implementation](../rational-operation-rounding/replay.py)
that finds the binade by repeated scaling. Lean evaluates both traces and
verdicts at 3, 4, 53, 104, 105, 106, 113 and 210 bits. These include the
transition from integral to fractional first centers. Both implementations
also check the first denominator at 211.

For the two small witnesses and all four rows of the high pair table,
`Fraction` checks the budgets and dyadic denominators. Lean compares
inputs, both rounded fluxes, their rounded difference, step product and
outputs against the exact rational traces. For each row two `true` trace
checks precede a tuple reporting the exact guards and gap test, exact
verdict at `1/3` and rounded verdicts at `1/4`, `19/64` and `1/3`.
The controls supply no proof premises.

| Stream | Axiom reports | Evaluations | Transcript bytes |
| --- | ---: | ---: | ---: |
| Sharp prefix | 763 | 595 | 81,511 |
| Compact reversal | 22 | 43 | 2,753 |
| Complete replay | 785 | 638 | 84,264 |

| SHA-256 | Sharp prefix | Complete replay |
| --- | --- | --- |
| Module | `b90748489c458664eb786837406d1528b322db92966cfbbd5a51d6a6bb31fe64` | `cb810f803859147a84702d3808e79051057c5642a3280654d0371a49090e70c8` |
| Transcript | `5f330a00e6d446d5a28e661eb1babb057586251e4c1478db60a3be1cf6234f4d` | `ddfdfff9a914f66bb38ff94631c1785db2d9ecee937e6a0d80ec675a5a742652` |
