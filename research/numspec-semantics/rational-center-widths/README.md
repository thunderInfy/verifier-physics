# Absolute rounding budgets from 214 bits

[CenterWidths.lean](CenterWidths.lean) proves one public theorem in
`NumSpec.Edge`. It supplies two error budgets for a later comparison of
small center changes at a large scale. The power-of-two rounding estimate
`err` is an explicit premise. Integration must supply its proof.

```lean
theorem center214_widths {p : ℕ} (hp : 214 ≤ p)
    (err : ∀ {x : ℚ} {k : ℤ}, |x| ≤ (2 : ℚ)^k →
      |RN p x - x| ≤ (2 : ℚ)^(k - (p : ℤ) - 1))
    {M : ℚ} (lo : 17/100 * (2 : ℚ)^106 ≤ M) (hi : M ≤ 1234/1000 * (2 : ℚ)^106) :
    ∃ U A : ℚ, 0 ≤ U ∧ 0 ≤ A ∧
      5*U/4 + A + 1/1000 ≤ 13/8 * (M / (2 : ℚ)^106) ∧
      (∀ z : ℚ, |z| ≤ 1001/1000 * M^2 → |RN p z - z| ≤ U/2) ∧
      (∀ x y : ℚ,
        -(251/1000)*M^2 ≤ x → x ≤ 751/1000*M^2 →
        -(251/1000)*M^2 ≤ y → y ≤ 751/1000*M^2 →
        |RN p (RN p x - RN p y) - (x-y)| ≤ A/2)
```

[RN](../rational-operation-rounding/OperationRounding.lean) rounds a
rational to nearest at binary precision `p` with ties to even and unbounded
exponents. The theorem needs just the stated scale interval, precision
and error estimate. It assumes neither a step bound nor a grid condition
on the inputs. The result ends at the absolute errors of the two branch
inputs and the rounded subtraction. Center order, verdict agreement,
hardware behavior and file acceptance are outside its scope.

## Five overlapping intervals

Write `T = 2^106`, `S = T²` and `m = M/T`. All decimals denote exact
rationals. For each row the last column gives the remaining budget
`13m/8 − (5U/4 + A + 1/1000)` at its lower endpoint. The coefficient
`13/8` already allows for the separate step rounding cost of `3m/8`.

| Closed interval for m | U | A | Cap in units of S | Remaining budget |
| --- | --- | --- | --- | --- |
| [0.17, 0.38] | 1/16 | 3/16 | 1/4 | 77/8000 |
| [0.38, 0.70] | 1/8 | 3/8 | 1/2 | 341/4000 |
| [0.70, 0.99] | 1/4 | 3/4 | 1 | 37/500 |
| [0.99, 1.14] | 1/2 | 7/8 | 2 | 431/4000 |
| [1.14, 1.234] | 1/2 | 9/8 | 2 | 203/2000 |

For `C = 4U = 2^k`, apply `err` at exponent `k + 212` to any magnitude
at most `C S`. Monotonicity in the exponent bounds the error by
`2^(k − 3) = C/8 = U/2` for every `p ≥ 214`. This works even when
the interval crosses a power of two. The upper endpoint of each row
gives `1.004 M² ≤ 4U S`, covering the branch bound `1.001 M²` and
both flux inputs.

Each flux input incurs at most `U/2 ≤ 1/4` absolute error. Put
`d = RN p x − RN p y`. If both inputs lie in `[l,h]`, then
`|d| ≤ h − l + 1/2` in either order. In particular
`|d| ≤ 1.002 M² + 1/2 ≤ 1.004 M²` since `M² ≥ 250`.
The triangle inequality adds the errors on `x`, `y` and `d`. The first
three rows use `A = 3U`. For the last two rows, the negative endpoint
is at least `−S/2` because `0.251 M² ≤ 4U S/4 ≤ S/2`. Any magnitude
above `S/2` therefore comes from a positive input.

| Row | Input magnitudes | Full widths for the two inputs, in either order | Full width for d | Sum |
| --- | --- | --- | --- | --- |
| 4 | At least one ≤ S/2 | 1/8, 1/4 | 1/2 | 7/8 |
| 4 | Both > S/2 | 1/4, 1/4 | 1/8 | 5/8 |
| 5 | At least one ≤ S/2 | 1/8, 1/2 | 1/2 | 9/8 |
| 5 | Both > S/2 and at least one ≤ S | 1/4, 1/2 | 1/4 | 1 |
| 5 | Both > S | 1/2, 1/2 | 1/16 | 17/16 |

In row four, `0.751 M² ≤ 0.98 S`, so two inputs above `S/2` give
`|d| ≤ 0.48 S + 1/2 ≤ S/2`. In row five, `0.751 M² ≤ 1.15 S`.
The same calculation gives `|d| ≤ 0.65 S + 1/2 ≤ S`, improving to
`0.15 S + 1/2 ≤ S/4` when both inputs exceed `S`. Here `S ≥ 100`
suffices. Halving each width sum gives the asserted error bound.

## Offline replay

Run from the repository root with the [pinned Lean toolchain](../../../lean/lean-toolchain)
and prebuilt packages. Set `LEAN_PACKAGES` to their absolute directory.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-center-widths/replay.py
```

The [driver](replay.py) calls the [upper replay](../rational-verdict-upper/replay.py)
once, checks both prefix lengths and hashes, and appends only the bytes
returned by `stage()`. Its `REPORTS` and `CASES` also support independent
reconstruction by [checked_stage](../rational-shared-precision/replay.py).
[Inventory checks](../rational-outcomes/replay.py) count reports and
evaluations and reject duplicate commands in each stream of Lean source.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | --- | --- | --- | --- |
| Upper prefix | 803 | 649 | 940904 | 85885 |
| Widths stage | 6 | 59 | 61866 | 930 |
| Combined | 809 | 708 | 1002770 | 86815 |

| Part | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Upper prefix | `101247bf8f0256da16c466b37a11e910ff506d9f4c787906abbc243546cf911c` | `4fa55b71bcc67056ec11fd384bdd40223ce8603d603ffba38507a6bf117d921c` |
| Widths stage | `48f5f7df5d0d27bc994041fe89f61d69c3b9fc36afc7aa72e339bdde988efda5` | `09958b0cb68e9790ad73c3e25c314e0ad40b616c8bf528056cef48cb3561df89` |
| Combined | `170f025eba5c23c6b4e018527739d7017566baf7f2cca3bcf50bd40b26b0decb` | `01929102a262323699496eb5b859e5c6c0439673190d425b7acaf5b4f46e46ee` |

Five evaluations check the table with exact arithmetic. At each of
214 and 221 bits, another 27 cover both endpoints of every row, both
signs, zero, both subtraction orders at the refined thresholds and
the four power-of-two caps. Each cap check includes the last two
midpoints below the cap and their negatives, exercising both even
neighbors. The independent [Fraction trace](../rational-operation-rounding/replay.py)
uses repeated scaling and integer rounding. Lean evaluates the operations
and compares them with the exact expected results. These examples
supply no proof premises.

The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 1800-second timeout.
It requires exit zero, byte-for-byte stdout equality and empty stderr.
The public theorem and all five private helpers must each report exactly
`propext`, `Classical.choice` and `Quot.sound`. The proof relies on the
Lean kernel and pinned libraries. The replay also relies on local
sources, Python assembly and process transport.
