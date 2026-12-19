# A sufficient precision for local Rusanov arithmetic

[DyadicExact.lean](DyadicExact.lean) proves that 650 significant bits
suffice for the [local Rusanov update](../Checker.lean) on compact dyadic
inputs, conditional on the following property of the
[rational rounder](../rational-operation-rounding/OperationRounding.lean).

```lean
(fixed : ∀ (n : ℤ) (k : ℕ), n.natAbs < 2^p →
  RN p ((n : ℚ) / 2^k) = (n : ℚ) / 2^k)
```

This is an explicit hypothesis at the chosen precision `p ≥ 650`.
The proof does not derive it from the
[binary rounding law](../rational-operation-law/OperationLaw.lean).

## Domain and conclusions

All declarations below are in `NumSpec.Edge`. A `DyadicField` has
reduced denominator `2^k` for some natural `k`, including zero.
`CompactDyadicStates` requires [CompactStates](../rational-compact/Compact.lean)
and three dyadic fields. Each absolute numerator and denominator is
strictly below `10^32`. A `CompactDyadicStep` has the same dyadic
restriction with both limits raised to `10^33`. A `CompactDyadicWitness`
requires that step and two such triples.

* `compactDyadic_inputs` proves that `RN p` fixes the step and all three states.
* `compactDyadic_HRounded` proves
  `HRounded p Paper.localFlux r u = H Paper.localFlux r u`.
* `compactDyadic_checkRounded` proves
  `checkRounded p ⟨Paper.localFlux, c⟩ w = check ⟨Paper.localFlux, c⟩ w`
  for every rational bound `c` and compact dyadic witness `w`.

No positivity, ordering or CFL hypothesis is needed for arithmetic
exactness. Both checkers apply their usual guards, which use `c` exactly.
The results concern rational operations with unbounded binary exponents.
They make no assertion about general rational inputs, parsing, file
acceptance, hardware or the least sufficient precision.

## Why 650 bits suffice

For a value `x`, the proof tracks a scale `k` such that `x * 2^k` is an
integer and a size exponent `b` such that `|x| < 2^b`. The scaled integer
then has magnitude strictly below `2^(b+k)`. Whenever `b+k ≤ p`, the
hypothesis fixes `x`. The input scales follow from `10^32 < 2^107` and
`10^33 < 2^110`, since the denominators are powers of two.

Addition and subtraction first align both scales and size bounds, then
increase the common size exponent by one. Multiplication adds scales and
size exponents separately. Absolute value and maximum preserve common
bounds. Scaling by `1/2^d` increases the scale by `d` and decreases the
size exponent by `d`, keeping the same integer numerator.

| Value | Scale k | Size b | b + k |
| --- | ---: | ---: | ---: |
| State or maximum absolute speed | 106 | 107 | 213 |
| Step | 109 | 110 | 219 |
| State square | 212 | 214 | 426 |
| Sum of squares | 212 | 215 | 427 |
| Quarter of the sum | 214 | 213 | 427 |
| State difference | 106 | 108 | 214 |
| Speed times difference | 212 | 215 | 427 |
| Half of that product | 213 | 214 | 427 |
| Interface flux | 214 | 215 | 429 |
| Flux difference | 214 | 216 | 430 |
| Step times flux difference | 323 | 326 | 649 |
| Updated center | 323 | 327 | 650 |

The proof unfolds `evalRounded` on `Paper.localFlux`, including rounding
the constants `1/4` and `1/2`. It proves exactness and the flux bound
together, then uses both interface results in `HRounded`. Rewriting the
two updates gives the Boolean equality.

## Offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory
of prebuilt packages for the [pinned toolchain](../../../lean/lean-toolchain).

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-dyadic-exact/replay.py
```

The [driver](replay.py) uses the complete
[parent replay](../rational-operation-law/replay.py) once as the exact
module and transcript prefix. It checks the parent transcript length and
digest, counts all reports and evaluations, and rejects duplicate commands.
The [verifier](../rational-diagnosis/replay.py) requires
`lean -j1 -DwarningAsError=true --stdin` to succeed with byte-exact stdout
and empty stderr. The four public predicates report only `propext`. Every
other added declaration, including each private helper, reports only
`propext`, `Classical.choice` and `Quot.sound`.

| Replay | Axiom reports | Evaluations | Transcript bytes |
| --- | ---: | ---: | ---: |
| Parent | 700 | 508 | 73,375 |
| Added stage | 20 | 15 | 2,042 |
| Combined | 720 | 523 | 75,417 |

Seven witnesses compare exact Python `Fraction` arithmetic with
[operation-by-operation rounding](../rational-operation-rounding/replay.py)
and Lean at 650 bits. The controls include the odd numerators `10^32 − 1`
and `10^33 − 1`, the smallest positive fields `2^(-106)` and `2^(-109)`,
mixed scales, negative values and zero. Both checkers detect a strict drop
at step one and bound one half when the outer states are `-3/8` and the
center rises from `3/8` to `1/2`. The update falls from `3/32` to `1/16`.
The controls also include ordered inputs with no drop. A final comparison
uses `operationWitness 53`. The exact checker returns false, the 53-bit
checker returns true and the 650-bit checker returns false. These
evaluations supply no proof premises.
