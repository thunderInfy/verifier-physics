# Comparing rounded step changes on the integer grid from 214 bits

[CenterInteger.lean](CenterInteger.lean) proves a conditional bound for
the [local Rusanov flux](../Checker.lean). In `NumSpec.Edge`,
[`center214GridStep (p : ℕ) (r a b c : ℚ) : ℚ`](CenterInteger.lean#L4)
is the change subtracted from the center
when each exact flux is rounded once, followed by rounding the difference
and the product. The [rounding function](../rational-operation-rounding/OperationRounding.lean)
uses nearest even with unbounded binary exponents.

Write `F(x,y) = eval x y Paper.localFlux`, `R = RN p` and `N = 10^32`.
For each center `b` define

```text
Δ(b) = F(b,c) − F(a,b)
D(b) = R(R(F(b,c)) − R(F(a,b)))
J(b) = R(r D(b)) = center214GridStep p r a b c
```

The conclusion of [`center214_integer`](CenterInteger.lean#L169) is
**J(t) − J(s) ≤ t − s**.
The inputs are already scaled. The scope ends at this comparison.
Connecting the rounded exact fluxes to intermediate operations and
supplying the following hypotheses are separate steps.

## Hypotheses

* Precision `p ≥ 214`. The states `a, s, t, c` are rationals represented
  by integers, with `10^28 < t ≤ 1.02 N` and `0.99 t < s < t`.
  Both neighbors are less than `−0.99 t` and have magnitude at most `s`.
* The rational step has `0 < r` and `rt ≤ 1/3`. With `h = t − s`, the
  supplied exact flux estimate is `Δ(t) − Δ(s) ≤ 3th − 2h²`.
* `err` bounds `|R(x) − x|` by `2^(k−p−1)` for every integer exponent
  `k` and rational `x` of magnitude at most `2^k`.
* `bin` says that for rational `x,y` in `[2^105, 2^106)` and integral
  `h`, the inequality `y − x ≤ h` implies `R(y) − R(x) ≤ h`.

The last two properties enter as arguments to the theorem. The proof
uses integrality of the centers to get `h ≥ 1` and to supply the gap
witness for `bin`. Exactness on the left needs only the integer
representations of `a` and the current center.

## Proof

For `b = s,t`, the speed on both interfaces is `b`. Using
[local_eval, threeG and g_flip](../rational-three/Three.lean) gives

```text
4 F(a,b) = (a+b)² − 2b²
4 F(b,c) = (b−c)² + 2b²
```

Here `0 ≤ a+b ≤ 0.01t` and `1.98t ≤ b−c ≤ 2t`.
The left numerator is integral with magnitude at most `2b² < 2^214`.
[RN_fixed_scaled_int](../rational-scaled-integer/ScaledInteger.lean)
at scale two therefore fixes the left flux. The right flux has magnitude
at most `1.5t²`.

For both the right flux and the subtraction input we use the envelope
`2t² + 1`. It fits under `2^214` throughout the range and under `2^213`
when `t ≤ 0.70 N`. Apply `err` first to the right flux, then include its
error in the subtraction input and apply `err` again. Each call costs
at most `q = 1/2`, reduced to `1/4` in the smaller range. Thus
`|D(b) − Δ(b)| ≤ 2q`. The square identities and `t > 10^28` give the
closed bounds `1.9t² ≤ D(b) ≤ 2.01t²` even after these errors.

Combining the two estimates with the exact flux hypothesis gives
`D(t) − D(s) ≤ 3th − 2h² + 4q ≤ 3th`. Multiplying by `r` gives a gap
at most `h` before rounding the products. For each product,
[RN_relative](../rational-round-bounds/RoundBounds.lean) bounds the
error by `2^−214 · 2.01rt² ≤ rt² / 10^64`.

| Range | How the last two roundings are handled |
| --- | --- |
| `t ≤ 0.70 N` | After factoring out `r`, the difference errors and both product errors cost at most `1 + 2(0.70)² ≤ 2h²`. |
| `t > 0.70 N` and `3tr ≤ 0.99` | The gap before product rounding is at most `0.99h`. Both errors together cost at most `2t / (3 · 10^64) ≤ 0.01h`. |
| `t > 0.70 N` and `3tr > 0.99` | Both products exceed `0.99 · 1.9 · 0.70 N / 3 > 2^105` and are at most `2.01 · 1.02 N / 3 < 2^106`. Apply `bin` with the integral gap. |

The first two arguments allow products to cross a power of two.

## Controls and offline replay

The [driver](replay.py) computes the fluxes directly with integer
arithmetic and Python `Fraction`. The independent
[rounding trace](../rational-operation-rounding/replay.py) repeatedly
rescales magnitudes and rounds rational indices to even. Lean evaluates
both exact fluxes, both rounded fluxes, the rounded difference and the
step change at each center against those values, then compares the changes.

The 26 controls include `t = 0.70 N` and the next integer, with
`a = c = −s`, `h = 1`, precisions 214 and 215 and `3tr` equal to
0.9899, 0.99, 0.9901 and 1. A separate 214-bit example at the cutoff
uses `r = 2^105 / (2s² + 1)` to straddle `2^105`. At `10^28 + 1`,
`N − 1` and `1.02 N` the examples move either neighbor by one, or both
by different amounts with `h = 7` at 240 bits, all with `r = 1/(3t)`.
For example, at the cutoff with 214 bits and identical neighbors, the
right flux at `t` rounds down by a quarter and the subtraction rounds
up by a quarter. The controls check these intermediate results even
when their errors cancel.

Run from the repository root with the [pinned toolchain](../../../lean/lean-toolchain).
Set `LEAN_PACKAGES` to the absolute directory containing prebuilt packages.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-center-integer/replay.py
```

The driver calls the [parent replay](../rational-verdict-upper/replay.py)
once, checks its byte counts and hashes, and appends `stage()`. That
function returns just the new source and expected output as bytes.
`REPORTS` and `CASES` support independent reconstruction by
[checked_stage](../rational-shared-precision/replay.py). The
[inventory check](../rational-outcomes/replay.py) checks counts and
rejects duplicate commands for the prefix, stage and assembled module.

The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 1,800-second timeout.
Success requires exit zero, exact stdout and empty stderr. The definition,
six private lemmas and theorem must each report exactly `propext`,
`Classical.choice` and `Quot.sound`. The proof relies on the Lean kernel
and pinned libraries. Replay also depends on the local source, Python
assembly and process transport. The examples supply no proof hypotheses.

| Stream | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 803 | 649 | 940,904 | 85,885 |
| Added stage | 8 | 26 | 46,713 | 956 |
| Assembled | 811 | 675 | 987,617 | 86,841 |

| Stream | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Parent | `101247bf8f0256da16c466b37a11e910ff506d9f4c787906abbc243546cf911c` | `4fa55b71bcc67056ec11fd384bdd40223ce8603d603ffba38507a6bf117d921c` |
| Added stage | `ec704945ca5f9059cd09d5a2eb86aa775f693f56d09ed7cef7643b7a347342da` | `163d30b16eca5c1f00473484d1e8a9b5301526398fc77dcc42ffafe1df6ab1d1` |
| Assembled | `8c60ab28794dc25c4824233cd06ac8d0674cb390b090d97dd863b80e69f236eb` | `8ea0233d15fa94a2bebea5f6702d30ca08e86d2dfbcc0e62ba0f14276b3ccd6c` |
