# Compact dyadic verdict agreement from 219 bits

[VerdictUpper.lean](VerdictUpper.lean) proves that **219 significant bits suffice**
for weak order of the operation-rounded local Rusanov update on the CFL
box of bound `1/3`. Both checkers return `false` at every rational bound
`c ≤ 1/3` on witnesses with compact dyadic states. This is a sufficient
precision. The proof does not determine the least one.

The two results in `NumSpec.Edge` have these signatures.

```lean
theorem compactDyadic_rounded_mono {p : ℕ} (hp : 219 ≤ p) {r : ℚ} {u v : Triple ℚ}
    (hu : CompactDyadicStates u) (hv : CompactDyadicStates v) (hr : 0 < r)
    (bu : inBox r (1/3) u) (bv : inBox r (1/3) v) (ord : ordered u v) :
    HRounded p Paper.localFlux r u ≤ HRounded p Paper.localFlux r v

theorem compactDyadic_true_verdict {p : ℕ} (hp : 219 ≤ p) {c : ℚ} (hc : c ≤ 1/3)
    {w : Witness} (hu : CompactDyadicStates w.u) (hv : CompactDyadicStates w.v) :
    checkRounded p ⟨Paper.localFlux,c⟩ w = check ⟨Paper.localFlux,c⟩ w ∧
    checkRounded p ⟨Paper.localFlux,c⟩ w = false ∧ check ⟨Paper.localFlux,c⟩ w = false
```

[CompactDyadicStates](../rational-dyadic-exact/DyadicExact.lean) requires
each reduced absolute numerator and denominator to be below `N = 10^32`
and each denominator to be a power of two. The step is an arbitrary
rational. Only the order theorem needs step positivity and box hypotheses.
The [operation model](../rational-operation-rounding/OperationRounding.lean)
takes the states and step as exact inputs and rounds individual operations
to nearest with ties to even and unbounded binary exponents.

Verdict agreement permits different numerical updates. For example, at
`r = 1/3` the update of `(−1,−1,1)` is exactly `−2/3`, which differs
from its binary rounded value. The [538-bit theorem](../rational-dyadic-sharp/README.md)
addresses uniform equality of updates over all compact dyadic states and
compact dyadic steps without box guards. The present result leaves bounds
above `1/3` open and makes no hardware or file acceptance claim.

## Why comparing before rounding works

Write `F` for the exact local flux, `G` for its operation-rounded value
and `E = 2^−219`. If two computed values have errors bounded by `e` and
the exact increase is at least `2e`, the computed values are ordered.
[RN_monotone](../rational-round-bounds/RoundBounds.lean) preserves that
weak order, allowing ties. This saves the error of the last rounding
in each comparison. The same file supplies `RN_relative` for the
[forward error bounds](../rational-verdict-errors/README.md).

For a strict change `s < t`, put `h = t − s`, `B = max(|s|, |t|)` and
`W = h (M − B + h/2)`. The [spacing proof](../rational-verdict-margins/README.md)
gives `M² ≤ B² + 2 M (M − B) ≤ 2 N² W`. The local choice of `M` matters.

| Change | Scale M | Exact gain | Error per endpoint before rounding |
| --- | --- | --- | --- |
| First flux argument with fixed y | max(B, abs(y)) | ≥ W/4 ≥ M²/(8 N²) | (81/16) E M² |
| Center with neighbors a and d | max(B, abs(a), abs(d)) | ≥ W/(3 M) ≥ M/(6 N²) | (27/4) E M |

Lean checks `81 · 10^64 < 2^219` by `decide +kernel`. Thus
`81 E ≤ 1/N²`. Dividing by eight or six and multiplying by the
corresponding scale covers both endpoint errors in each row.

* The first comparison uses the difference of the two rounded flux
  branches. Each branch has three roundings. Their combined magnitude
  bound is `3 M²/2`. For the second argument, negation preserves compactness
  and `F(y,x) = F(−x,−y)` transfers the exact gain to a decrease. Both
  errors are measured on the original inputs. Rounding the differences
  now gives the two weak orders for `G`.
* The center comparison uses
  `b − RN(r · RN(G(b,d) − G(a,b)))`. It includes four roundings for
  each flux and two more for the difference and step product. The box
  gives `3 r M² ≤ M`. Subtracting from the exact center adds zero error.
  Rounding this ordered pair gives the desired center order.
* Move the center first. The mixed triple satisfies the box because
  every coordinate comes from one of the two endpoints. At fixed center,
  increasing both outside states decreases the flux difference weakly.
  Positive scaling and monotone rounding preserve this direction, and
  subtraction from the center reverses it. Equal endpoints use reflexivity.

A rounded refutation would pass the guards, so both triples would also
be in the larger box of bound `1/3`. The order theorem rules out the
required strict drop. For the exact checker, [sound](../Checker.lean)
and [local_holds_iff](../rational-gap/Gap.lean) rule out a refutation.

## Offline replay and trust

From the repository root, set `LEAN_PACKAGES` to the absolute directory
of prebuilt packages for the [pinned toolchain](../../../lean/lean-toolchain).

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-verdict-upper/replay.py
```

The [driver](replay.py) runs the [sharp prefix](../rational-dyadic-sharp/replay.py)
once. Each sibling receives this cached prefix independently. The inherited
[checked_stage](../rational-shared-precision/replay.py) compares each
standalone replay with the prefix followed by its reconstructed suffix,
byte for byte on both streams. Only the suffixes are appended, in the
order below. Counts, duplicate commands and combined parent hashes are
checked before the [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` on one module with a 1,800-second
timeout. Success requires exit zero, exact stdout and empty stderr.

| Stream | Reports | Evaluations | Source bytes | Transcript bytes |
| --- | ---: | ---: | ---: | ---: |
| Sharp prefix | 763 | 595 | 777,373 | 81,511 |
| [Round bounds](../rational-round-bounds/replay.py) | 7 | 9 | 73,509 | 758 |
| [Margins](../rational-verdict-margins/replay.py) | 11 | 18 | 32,570 | 1,165 |
| [Errors](../rational-verdict-errors/replay.py) | 16 | 10 | 33,426 | 1,725 |
| Combined parents | 797 | 632 | 916,878 | 85,159 |
| Upper stage | 6 | 17 | 24,026 | 726 |
| Full replay | 803 | 649 | 940,904 | 85,885 |

| Stream | Source SHA-256 | Transcript SHA-256 |
| --- | --- | --- |
| Combined parents | `ac8d83fccd666f0da3fcdf997f36f390692eac8bc821c30e0c64bd067a309048` | `a12bf5a8b9a31ac380c0e776fb659b4b35e87fc5e66c42c9c85fb7ec52a1f3fa` |
| Upper stage | `9cfd120db55b84154b1425b1763a569e85f6017f5f94439e293e41171419d060` | `5cc09d9217a8ce56ce51f29b94c41fcb157e8bc24b16f9b936ebb9ed6322edde` |
| Full replay | `101247bf8f0256da16c466b37a11e910ff506d9f4c787906abbc243546cf911c` | `4fa55b71bcc67056ec11fd384bdd40223ce8603d603ffba38507a6bf117d921c` |

The four private lemmas and two public theorems must each report exactly
`propext`, `Classical.choice` and `Quot.sound`. The proof relies on the Lean
kernel and pinned libraries. Replay additionally trusts local source
files, Python assembly and process transport.

## Rational controls

Independent Python `Fraction` calculations use the
[exact formulas](../rational-output-family/replay.py) and a
[rounding trace](../rational-operation-rounding/replay.py) that normalizes
by repeated scaling. Lean checks the guards, both exact updates, both
values before final rounding, both rounded updates and both verdicts.
These examples supply no proof premises.

At 219 bits the controls cover both signs, zero, equality, separate and
joint changes of the outer arguments at sonic points, grid spacing
`q = 2^−106` with `B = N h`, widely different scales, and failed guards.
The steps include `1/3` and `1/(10^50 + 1)`.

For `T = 2^106`, use neighbors `19 T/16` and `−19 T/16`, centers
`90 q` and `91 q`, and step `q/4`. The 212-bit updates decrease from
`64 q` to `63 q`. At 219 bits both equal their respective exact values,
`2025 q/32` and `4095 q/64`, in increasing order. The driver constructs
this pair directly.
