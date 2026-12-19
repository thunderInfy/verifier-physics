# Local flux rounding at 214 bits

[FluxGrid.lean](FluxGrid.lean) bounds the error in
[`verdictFluxPre`](../rational-verdict-errors/VerdictErrors.lean), the
difference of the two computed branches of the local Rusanov flux just
before rounding that difference. The model uses exact rational inputs and
[nearest-even binary rounding](../rational-operation-rounding/OperationRounding.lean)
with unbounded exponents. Each [`MarginState`](../rational-verdict-margins/VerdictMargins.lean)
has reduced absolute numerator and denominator below `N = 10^32` and a
power-of-two denominator.

Write `m = max(|x|, |y|)` and let `F` be the exact
[local flux](../Checker.lean). For every precision `p ≥ 214` the following
theorems in `NumSpec.Edge` apply to any two such states.

* `flux214_error` bounds the absolute difference between `verdictFluxPre p x y`
  and `F(x,y)` by `2^(-214) ((x² + y²)/4 + m |y − x|/2)`.
* `flux214_exact` gives equality when both magnitudes lie in `[9M/10, M]`
  for a common rational `M`. This includes `M = 0`.
* `flux214_square` and `flux214_jump` give exact rounding of `x*x` and
  `y − x`. The independent `RN_fixed_shift` applies to every rational
  input, every `p ≥ 3` and every natural shift `j`.

The results stop before the final flux rounding. They establish neither
order nor verdict agreement at 214 bits. Hardware behavior and file
acceptance are outside the model.

## Proof

Let `R = RN p`. Multiplication by a power of two shifts the
[binary exponent](../rational-operation-law/OperationLaw.lean) and scales
the rounding spacing by the same factor. The argument to nearest-even
integer rounding stays unchanged. The [index bound](../rational-dyadic-lower/DyadicLower.lean)
writes `R(x)` as `i · 2^k` with `|i| ≤ 2^p`. A strict inequality gives
a [fixed integer](../rational-scaled-integer/ScaledInteger.lean). At
equality a carry gives a signed power of two, which follows by scaling
one and using sign symmetry. Thus rounding `2^(−j) R(x)` again is exact.

For the square, the numerator on the squared input denominator has
magnitude below `N² < 2^214`. For the jump, the two denominators divide
`2^106` and both magnitudes are below `2^107`. The
[dyadic subtraction bound](../rational-dyadic-exact/DyadicExact.lean)
therefore gives an integer coefficient below `2^214` in magnitude on the
common grid. The constants `1/4` and `1/2` are exact. Applying the shift
result to each rounded branch leaves

```text
verdictFluxPre p x y = R(x² + y²)/4 − R(m (y − x))/2.
```

The triangle inequality adds the two scaled
[relative error bounds](../rational-round-bounds/RoundBounds.lean).
Replacing `2^(−p)` by `2^(−214)` gives the stated uniform bound.

For comparable magnitudes, take `D` to be the larger reduced denominator
of the two inputs. Both states are integer multiples of `1/D`. The state
whose denominator is `D` has magnitude at least `9M/10` and absolute
numerator below `N`, so `MD < 10N/9`. The square sum and speed product
are multiples of `1/D²`, each of magnitude at most `2M²`. Their grid
coefficients therefore have magnitude at most `2(MD)²`. Lean checks
`2(10N/9)² < 2^214` in the kernel. Both remaining roundings are exact.

## Offline replay

From the repository root, use an absolute path to prebuilt packages for
the [pinned Lean toolchain](../../../lean/lean-toolchain).

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-flux-grid/replay.py
```

The [driver](replay.py) calls the [parent replay](../rational-verdict-upper/replay.py)
once, checks the two prefix lengths and hashes, then appends the source and
expected transcript returned by `stage()`. It checks the counts and
uniqueness of commands within each part and across the assembled module.
The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 1,800-second timeout.
Success requires exit zero, exact stdout and empty stderr. The four private
helpers and five public theorems must each report exactly `propext`,
`Classical.choice` and `Quot.sound`. The proofs rely on the Lean kernel and
pinned libraries. Replay also relies on the local sources, Python assembly
and process transport.

The 21 Lean evaluations compare against Python `Fraction` calculations using
the [rounding trace](../rational-operation-rounding/replay.py) and
[exact formula](../rational-output-family/replay.py). At each of 214, 215
and 219 bits, one evaluation checks signed carries at ties, a zero shift
and a zero input. Six more check squares, jumps, both branches, the exact
flux, the computed difference and the error bound. They cover zero, equal
negative states, both orders of the two denominators at the `9/10` boundary
and widely separated scales where both branches round inexactly. These
examples supply no proof premises.

## Replay inventory

| Part | Axiom reports | Evaluations | Source bytes | Expected stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 803 | 649 | 940,904 | 85,885 |
| Added stage | 9 | 21 | 26,804 | 971 |
| Full module | 812 | 670 | 967,708 | 86,856 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Parent | `101247bf8f0256da16c466b37a11e910ff506d9f4c787906abbc243546cf911c` | `4fa55b71bcc67056ec11fd384bdd40223ce8603d603ffba38507a6bf117d921c` |
| Added stage | `4c4f1c85f34e9ca01e3d7120d532a9126069e21fce722caa2bbe3fb0ca15e450` | `3486b80866b1ad9de668da61408d10cd6ba175a88e1961c4c15db3ba0c3a6e99` |
| Full module | `0db9d6bacb1e1156caf1b227dcbb10157a0ba3b0956ea90ee8e0f8fc33dc9504` | `08a54ab0930f0118f9df8cbb4173030bf94729114982e684fad001013f9a4672` |
