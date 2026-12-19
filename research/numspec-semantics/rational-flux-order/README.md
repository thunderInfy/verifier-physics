# Conditional outer order from 214 bits

[FluxOrder.lean](FluxOrder.lean) proves two implications in `NumSpec.Edge` for a
single precision `p ≥ 214`. Write `F(x,y)` for the exact local Rusanov flux,
`P(x,y)` for [verdictFluxPre](../rational-verdict-errors/VerdictErrors.lean)
and `G(x,y) = RN p (P(x,y))` for the operation-rounded flux.
The [operation model](../rational-operation-rounding/OperationRounding.lean)
uses exact rational inputs and binary nearest-even rounding with unbounded
exponents. Each [MarginState](../rational-verdict-margins/VerdictMargins.lean)
has reduced absolute numerator and denominator below `N = 10^32`, with
denominator a power of two.

Both results take the following hypotheses for all compact dyadic pairs
at that same precision. Here `ε = 2^−214`.

* `err` bounds `|P(x,y) − F(x,y)|` by
  `ε ((x² + y²)/4 + max(|x|, |y|) |y − x|/2)`.
* `close` gives `P(x,y) = F(x,y)` whenever both magnitudes lie in
  `[9M/10, M]` for a common rational `M`.

With these hypotheses, `flux214_order hp err close hs ht hy le` gives
`G(s,y) ≤ G(t,y)` and `G(y,t) ≤ G(y,s)` for compact states with `s ≤ t`.
For the update `J = HRounded p Paper.localFlux r`,
`flux214_outer hp err close ha hb hc hd he ad ce hr` gives
`J(a,b,c) ≤ J(d,b,e)` for compact states with `a ≤ d`, `c ≤ e` and any
rational `r > 0`. Equality in either outer coordinate allows the other to
move alone. The center stays fixed. Center order and full verdict agreement
at 214 bits remain outside this result. The proofs concern rational
semantics only and make no hardware or file acceptance claim.

## Exact increase

For `s < t`, set `h = t − s`, `B = max(|s|, |t|)`, `k = |y|`,
`M = max(B,k)` and `T = 2^106`. Each denominator divides `T`, since the
next power of two exceeds `N`. Applying `margin_grid` to the two states
makes `Ts < Tt` an integer comparison, so `Th ≥ 1`.
[margin_spacing](../rational-verdict-margins/VerdictMargins.lean) also gives
`B ≤ Nh`.

Let `q(z) = z |z|` and `Δ = F(t,y) − F(s,y)`. By `margin_residual`,
`4Δ ≥ q(t+k) − q(s+k)`. The `margin_signed_square` estimate bounds this
difference below by `h (M − B + h/2)`, so `Δ ≥ h²/8`.
When the shifted endpoints have the same weak sign, factoring gives
`q(t+k) − q(s+k) = h (|s+k| + |t+k|)`. In particular, if `s+k ≥ L` or
`t+k ≤ −L` for `L ≥ 0`, then `Δ ≥ hL/2`.

## Paying for both endpoints

For any `B ≤ A ≤ M`, the triangle inequality gives the common charge
`ε ((A² + M²)/4 + M (M + A)/2)` from `err`. The comparison needs twice
this amount before rounding.

1. If `B ≤ M/100`, then `k = M`. Use `L = 99M/100` to get
   `Δ ≥ 99M/(200T)`. With `A = M/100` the two charges sum to
   `30201 M²/(80000 T²)` since `2^214 = 4T²`. This fits because
   `M < N` and `30201 N < 39600 T`.
2. If all three magnitudes reach `9M/10`, apply `close` twice. The
   quadratic increase already orders the two exact values.
3. Otherwise `M/100 < B ≤ Nh`. For `h ≥ M/100` the quadratic bound
   yields `Δ ≥ hM/800`. For smaller steps, if `k = M` one moving
   magnitude is below `9M/10`, so both are below `91M/100`. If
   `B = M`, both moving magnitudes are at least `99M/100`, forcing
   `k < 9M/10`. The small step keeps both moving states on the same
   side of zero in this latter case. Either way the shifted endpoints
   have the same sign and are at least `9M/100` from zero. Factoring
   again yields at least `hM/800`. Since `240000 N < 2^214`, this
   covers the two charges `3ε M²` at `A = M`.

The [parent comparison](../rational-verdict-upper/VerdictUpper.lean)
requires `p ≥ 219`. For 214 through 218 the proof combines the two error
inequalities directly and applies
[RN_monotone](../rational-round-bounds/RoundBounds.lean).
Reflection gives `G(y,x) = G(−x,−y)` because the rounded squares exchange
places and the speed and oriented difference stay unchanged. Increasing
both neighbors therefore weakly decreases `G(b,c) − G(a,b)`. Rounding
and multiplication by a positive step preserve that direction. Subtracting
from the fixed center reverses it before the final monotone rounding.

## Controls and offline replay

The [driver](replay.py) computes expectations in Python `Fraction` using
the [exact flux](../rational-output-family/replay.py) and the
[rounding trace](../rational-operation-rounding/replay.py). Lean evaluates
the exact flux, both rounded branches combined before final rounding,
and the rounded flux for both argument positions. Separate cases compare
updates with the left, right or both neighbors changed. At 214, 215 and
219 bits the examples include both signs, zero, equality, a crossing of
the shifted origin, the finest grid against a large integer, and steps
outside the CFL box. These evaluations supply no proof hypotheses.

For `y = 19 · 2^102 − 1`, `s = −y` and `t = s + 1`, the exact first
argument gain is `1/4`. The computed change is `−1/2` at 213 bits and
`1/4` at 214 bits.

Run from the repository root with the [pinned toolchain](../../../lean/lean-toolchain)
and prebuilt packages. Set `LEAN_PACKAGES` to their absolute location.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-flux-order/replay.py
```

The driver calls the [parent replay](../rational-verdict-upper/replay.py)
once and checks both prefix lengths and hashes. Its `stage()` returns
only the added source and expected transcript as bytes, compatible with
[checked_stage](../rational-shared-precision/replay.py). Inventory checks
reject count mismatches and duplicate commands within each part and
across the assembled module. The [verifier](../rational-diagnosis/replay.py)
runs `lean -j1 -DwarningAsError=true --stdin` with a 1,800-second timeout.
It requires zero exit status, byte-exact stdout and empty stderr.

All seven private helpers and both public theorems must report exactly
`propext`, `Classical.choice` and `Quot.sound`. The formal results rely
on the Lean kernel and pinned libraries. Reproduction also relies on the
local sources, Python assembly and process transport.

| Stream | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 803 | 649 | 940,904 | 85,885 |
| Added | 9 | 31 | 41,710 | 1,085 |
| Combined | 812 | 680 | 982,614 | 86,970 |

| Stream | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Parent | `101247bf8f0256da16c466b37a11e910ff506d9f4c787906abbc243546cf911c` | `4fa55b71bcc67056ec11fd384bdd40223ce8603d603ffba38507a6bf117d921c` |
| Added | `38ecbeb48b54a2655834c997b3668b6416050f96c98c530e063a4c71faa8bf7d` | `a3d95f23adab96d2916c8b8fb08e6beae24cd9a65916b5c423bab57a5cd69f12` |
| Combined | `ad3d49723d4655e220c4b785a4823b01922903dd1ce99037f83385bba924e9f4` | `3f9eed98817db28557a5ead824abf0bfca7227b84f60ba5a5ddc94795a3de75d` |
