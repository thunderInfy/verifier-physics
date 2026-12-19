# Absolute rounding error and gaps on a binary grid

[RoundBinade.lean](RoundBinade.lean) proves four results in `NumSpec.Edge`
for the [rational rounding function](../rational-operation-rounding/OperationRounding.lean)
`RN p`. It rounds to nearest with ties to even, with `p` significant bits
and unbounded binary exponents. The results concern individual roundings.
They leave the full center comparison and verdict agreement at 214 bits
open. Hardware behavior and file acceptance are outside their scope.

| Theorem | Hypotheses | Conclusion |
| --- | --- | --- |
| `RN_abs_pow` | `3 ≤ p`, `abs(x) ≤ 2^k` | `abs(RN p x − x) ≤ 2^(k − p − 1)` |
| `RN_mul_zpow` | `3 ≤ p`, rational `x`, integer `k` | `RN p (2^k · x) = 2^k · RN p x` |
| `RN_binade_gap` | `3 ≤ p`, both inputs in `[2^k, 2^(k+1))`, `y − x ≤ h`, `h = 2n · 2^(k+1−p)` for integer `n` | `RN p y − RN p x ≤ h` |
| `RN_binade_gap_105` | `214 ≤ p`, both inputs in `[2^105, 2^106)`, `y − x ≤ h`, integer-valued `h` | `RN p y − RN p x ≤ h` |

## Proof

For a nonzero input of magnitude in `[2^e, 2^(e+1))`, the spacing is
`w = 2^(e+1−p)`. [Exponent bounds and uniqueness](../rational-operation-law/OperationLaw.lean)
show that multiplying the input by `2^k` adds `k` to `e`. The spacing
gains the same factor, so the signed input divided by its spacing is
unchanged. Zero rounds to zero.

When `0 < abs(x) < 2^k`, the exponent satisfies `e ≤ k − 1`. The
[nearest integer error](../rational-round-bounds/RoundBounds.lean)
bounds the error by `w/2 = 2^(e−p) ≤ 2^(k−p−1)`. At equality in the
magnitude bound, [exact rounding of one](../rational-scaled-integer/ScaledInteger.lean),
dyadic scaling and sign symmetry give zero error at both endpoints.

For a common input binade let `N` denote nearest-even integer rounding.
Adding `2n` preserves distance to the translated candidate and preserves
its parity. The nearest integer specification and uniqueness therefore
give `N(v + 2n) = N(v) + 2n`. Divide the gap hypothesis by `w > 0`
and use monotonicity to get `N(y/w) ≤ N(x/w + 2n) = N(x/w) + 2n`.
Multiplying back by `w` proves the bound even when rounding carries to
the upper endpoint. The shift can be negative. Only `x` and `y` need
to be in the binade, since the proof never rounds `x + h` with `RN`.

At exponent 105, an integer `m` spans `m · 2^(p−106)` grid intervals.
For `p ≥ 214` take `n = m · 2^(p−107)`. This supplies the required
even multiple without a claim of minimal precision.

## Controls

The [driver](replay.py) uses the independent Python
[Fraction trace](../rational-operation-rounding/replay.py), which finds
the exponent by repeated scaling and calls exact ties-to-even `round`.
At each precision in `3, 214, 215, 219` and exponent in `−7, 105`,
two Lean evaluations check the following cases.

* Signed inputs include zero, both binade endpoints, half ties of both
  parities, a non-dyadic input and a carry. Lean compares the rounded
  list with the rational results and checks absolute errors and scaling.
* The gap checks include forward, reverse and zero shifts, a loose bound
  with `x + h` above the binade, and a one-ulp counterexample. At exponent
  105 the three larger precisions use `h = 1`.

For the counterexample, let `a = 2^k + w/2`. At `a` the even neighbor is
below the tie. At `a + w` the even neighbor is above it. Thus the rounded
gap is `2w` for an input gap of just `w`. The controls supply no proof
premises.

## Offline replay

From the repository root, point `LEAN_PACKAGES` at the absolute prebuilt
package directory for the [pinned toolchain](../../../lean/lean-toolchain).

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-round-binade/replay.py
```

The driver assembles the [parent](../rational-verdict-upper/replay.py)
once and checks its inventory, byte lengths and SHA-256 hashes.
`stage()` returns only the added source and expected stdout as bytes.
The driver checks counts and duplicate commands in the prefix, stage
and full module. The [shared stage check](../rational-shared-precision/replay.py)
can reconstruct the addition from `REPORTS` and `CASES`.

The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` on the single assembled module
with a 1,800-second timeout. This lets the proofs reuse private helpers.
Success requires exit zero, exact stdout and empty stderr. The four public
theorems and private `nearestEvenInt_add_even` must each report exactly
`propext`, `Classical.choice` and `Quot.sound`. The proofs rely on the
Lean kernel and pinned libraries. Replay also trusts local sources,
Python assembly and process transport.

| Stream | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 803 | 649 | 940,904 | 85,885 |
| Added stage | 5 | 16 | 26,081 | 547 |
| Full replay | 808 | 665 | 966,985 | 86,432 |

| Stream | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Parent | `101247bf8f0256da16c466b37a11e910ff506d9f4c787906abbc243546cf911c` | `4fa55b71bcc67056ec11fd384bdd40223ce8603d603ffba38507a6bf117d921c` |
| Added stage | `8049b261028bcf48e5c22ce0537359e190fe914aa44bedc2ca44a8a1acf98d28` | `24ec5b36ab96efd47ebfae21ea8ecad6391db30a7a260c7934f28dcacddcb182` |
| Full replay | `1e6e13da19f91e5f7cf8317ad7be8d641197e0f4be8dd8084ae81aae04200488` | `a3c8b10f33d05768b1142f2d725e621c2c35b16cb9810dac2e5a85445ab46c36` |
