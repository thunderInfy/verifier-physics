# Exact center geometry at the 214-bit threshold

[CenterGeometry.lean](CenterGeometry.lean) gives two rational bounds for
changing the center of a triple from `s` to `t` while holding `a` and `c`
fixed. The only precision-dependent quantity is the constant `u = 1/2^214`
in the small-margin hypothesis. The results stop at the exact flux
difference, before any step multiplication or rounding.

In `NumSpec.Edge`, write `F(x,y) = eval x y Paper.localFlux` and
`Δ(b) = center214Delta a b c = F(b,c) − F(a,b)`. For `s < t` set

```text
h = t − s                       B = max(|s|, |t|)
M = max(B, |a|, |c|)            L = 3Mh − (Δ(t) − Δ(s))
```

* `center214_far_change` applies to arbitrary rational states. If
  `B ≤ M/2`, then `Δ(t) − Δ(s) ≤ 5Mh/4`. If also `3B ≤ M`, the upper
  bound improves to `Mh`.
* `center214_localize` assumes [MarginState](../rational-verdict-margins/VerdictMargins.lean)
  for all four states, `0 ≤ s+t`, `M/2 < B` and `L < 40uM²`.
  It proves `M = t`, `s > 0.99M`, `a,c < −0.99M`, `|a|,|c| ≤ s`,
  `2h² ≤ L` and `h < M/10^28`. Each reduced absolute numerator and
  denominator must be below `N = 10^32`, with a power of two denominator.

## Two contributions to the change

For a neighbor `y`, let `m(b) = max(|b|, |y|)` and write
`I(y) = m(t)(t−y) − m(s)(s−y)`. The [local flux expansion](../rational-three/Three.lean)
cancels the center squares and gives `2(Δ(t) − Δ(s)) = I(a) + I(c)`.
Equal neighbors still contribute twice.

If `|y| ≥ B`, both speeds equal `|y|` and `I(y) = |y|h`. Otherwise
[margin_neighbor](../rational-verdict-margins/VerdictMargins.lean) with
scale `B` bounds the increment by `h(2B + |(s+t)/2|) ≤ 3Bh`, including
when the speed changes branch. In the far case `0 < B ≤ M/2`, so at
least one neighbor has magnitude `M`. Averaging `Mh` with the bound
`max(M,3B)h` gives both far inequalities.

## Localization and the exact gap

With `M/2 < B`, [margin_spacing](../rational-verdict-margins/VerdictMargins.lean)
gives `M < 2B ≤ 2Nh`. Lean checks `40u ≤ 1/10^62` by kernel computation,
so the small-margin hypothesis yields both `L < M²/10^62` and
`L < Mh/10^29`.

Set `E(y) = 3Mh − I(y)`. The midpoint estimate at scale `M` and
the orientation give `E(y) ≥ h(M − (s+t)/2) ≥ 0`. Since
`2L = E(a) + E(c)`, each contribution is at most `2L` and the common
lower bound is at most `L`. Thus `M − (s+t)/2 < M/10^29`. Using
`t ≤ M` gives both `s > 0.99M` and `h < M/10^28`.

Both centers are positive now. The speed increase `d = m(t) − m(s)`
lies in `[0,h]`. Expanding one contribution gives

```text
E(y) = (M − m(t))h + 2M(h − d) + d(M − s) + d(M + y).
```

All terms are nonnegative. Hence `M(h − d) ≤ L`, so `h − d < M/10^62`
and `d > 0.99h`. Also `d(M + y) ≤ 2L < 2Mh/10^29`, forcing
`y < −0.99M`.

If `|y| > s`, the strict speed increase first forces `|y| < t`. Then
`h − d = |y| − s`. Negation preserves the reduced field bounds, so the
spacing lemma applies again, this time to `s` and `−y = |y|`. It would
give `s ≤ N(|y| − s) < M/10^30`, contradicting the lower bound on `s`.
This argument uses just one neighbor at a time.

Consequently both magnitudes are at most `s`, and `M = t`. Substituting
the two center speeds into each contribution gives
`E(y) = 2h² + h(s+y) ≥ 2h²`. Averaging proves the claimed gap with
equality when `a = c = −s`.

## Offline replay

From the repository root use the absolute package directory for the
[pinned toolchain](../../../lean/lean-toolchain). The commands assume
the packages have already been built.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-center-geometry/replay.py
```

The [driver](replay.py) calls the [parent replay](../rational-verdict-upper/replay.py)
once and checks both prefix lengths and hashes. Its `stage()` returns
only the added source and expected transcript as bytes. The inherited
[assembler](../rational-mixed-precision/replay.py) joins the streams.
[Inventory checks](../rational-outcomes/replay.py) count commands and
reject duplicates in the prefix, stage and full module. The
[verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 1,800-second timeout.
It requires exit zero, byte-for-byte expected stdout and empty stderr.

| Stream | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 803 | 649 | 940,904 | 85,885 |
| Geometry | 9 | 17 | 23,850 | 1,014 |
| Full | 812 | 666 | 964,754 | 86,899 |

| Stream | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Parent | `101247bf8f0256da16c466b37a11e910ff506d9f4c787906abbc243546cf911c` | `4fa55b71bcc67056ec11fd384bdd40223ce8603d603ffba38507a6bf117d921c` |
| Geometry | `2df28c6f662485f5580aeeb68971311825df81f7acbf7fae7feb1366d95b826c` | `a7b061b0fc5f885b912ea578671c8a3ef9204c122f84aafc05b1e1e5a86b2655` |
| Full | `dbdcb1ca7d9239c373732000e220bb7f54f8d54ecf206f1dcb2e68c0d58edaa6` | `8e3579171d0125a9f9d7417114942c828f16f11bef02c45d2c05c6b9cf18f41e` |

The definition, two public theorems and six private lemmas must each
report exactly `propext`, `Classical.choice` and `Quot.sound`. The proof
depends on the Lean kernel and pinned libraries. Reproduction also
relies on the local sources, Python assembly and process transport.

## Exact controls

Python uses [Fraction flux arithmetic](../rational-output-family/replay.py)
to compute both differences and the margin. Lean evaluates the same
cases on the expression tree and checks the exact values and inequalities.
The examples supply no proof premises.

* At `s = N−2`, `t = N−1`, both neighbors at `−s` attain `L = 2h²`.
  A second example divides all inputs by `2^106`. Moving either neighbor
  to `−t` exceeds the small-margin threshold. Moving just one inward to
  `26−s` or `27−s` gives margins `15` and `15.5` on opposite sides of it.
* The controls include zero midpoint, speed changes in both directions
  at `M = 2B` and `M = 3B`, ties between the outer magnitudes, an
  intermediate scale where the change exceeds `Mh`, and a zero endpoint.
