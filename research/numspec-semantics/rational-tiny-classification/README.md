# The 107-bit verdict threshold at tiny positive CFL

Fix a rational bound $0<c\le 2^{-450}$ for the local Rusanov flux.
For [compact dyadic states](../rational-dyadic-exact/DyadicExact.lean),
the least positive precision that preserves every verdict depends on
which steps are allowed.

| Step domain | Precisions giving agreement on every witness |
| --- | --- |
| Arbitrary rational steps | Exactly $p\ge107$ |
| Compact dyadic steps | Every $p\ge1$ |

[TinyClassification.lean](TinyClassification.lean) proves both results
in `NumSpec.Edge`. **The precision threshold is sharp for each such
$c$.** The upper endpoint $2^{-450}$ is conservative. The proof leaves
open how far this classification extends above it.

Each state coordinate has a power-of-two reduced denominator. Both the
denominator and absolute reduced numerator are strictly below $10^{32}$.
A compact dyadic step has the same restrictions with $10^{33}$ in place
of $10^{32}$. In the first row only the two state triples must be compact.

The [exact check](../Checker.lean) and
[rounded check](../rational-operation-rounding/OperationRounding.lean)
use identical exact guards. The step $r$ must be positive, $r|x|\le c$
must hold for every coordinate in both triples, and $u\le v$ must hold
componentwise. A true verdict requires all guards and a strict drop
from the update at $u$ to the update at $v$. Rational inputs enter
directly. The rounded update rounds at the specified operations to
nearest with ties to even, $p$ binary significand bits and unbounded
exponents. The theorems concern verdicts only. They give no guarantee
of exact update values or of hardware, CLI or file behavior.

## Proof

`compactDyadic_tiny_iff` quantifies over all witnesses with compact
dyadic states at a fixed positive precision.

* [Necessity](../rational-tiny-midpoint/TinyMidpoint.lean) follows from
  `compactDyadic_tiny_lower`. For each $1\le p\le106$ a midpoint
  construction reverses a strict increase for arbitrarily small
  positive steps. This direction works for every positive $c$.
* [Sufficiency](../rational-tiny-upper/TinyUpper.lean) uses
  `compactDyadic_tiny_upper` for the rounded verdict. At 107 through
  213 bits the correction is too small to reverse distinct centers.
  Equal nonzero centers round back to themselves, and the rounded
  fluxes preserve the required order at zero centers. The
  [214-bit result](../rational-state-classification/StateClassification.lean)
  covers higher precisions. Thus the rounded check returns false.
  Since $2^{-450}\le 10^{32}/(3\cdot10^{32}-2)$,
  [`compactDyadic_exact_safe_iff`](../rational-state-limit/StateLimit.lean)
  gives the same exact verdict.

`compactDyadic_tiny_step_domains` uses
[`compactDyadic_below_grid_false`](../rational-guard-grid/GuardGrid.lean).
For compact dyadic steps and states each product $r|x|$ is a multiple
of $2^{-215}$. The cap lies strictly below this first positive grid
point. With a positive step, passing both boxes forces both triples
to be zero. Both checks therefore return false at every positive precision.

For each $1\le p\le106$ and rational $\varepsilon>0$,
`compactDyadic_tiny_spurious` gives a witness with $0<r<\varepsilon$,
compact dyadic triples, a strict exact increase, exact false and rounded
true. The grid result rules out a compact dyadic step for this witness.
The construction uses dyadic steps whose denominators can exceed the
compact budget.

For example, take $m=2^{106}$, $a=-m-5$, $b=-m-1$, $u=(a,b,b)$,
$v=(a+1,b,b)$ and $r=2^{-450}/(8m)$ at the cap. The exact increase
is $7r/4$. At 106 bits the center is halfway between two grid points.
The two rounded updates are $-m$ and $-m-2$. At 107 bits both round
to $b$, so the strict exact increase and rounded tie give the same verdict.

## Independent controls

[replay.py](replay.py) uses the
[parent comparison](../rational-state-classification/replay.py) to
compute guards, the reduced step denominator, both
[exact updates](../rational-output-family/replay.py), both
[rounded updates](../rational-operation-rounding/replay.py) and both
verdicts using Python `Fraction`. Lean compares all these values in
40 new evaluations. The controls supply no proof premises.

* 24 evaluations keep the same witness across 1 and 2, 105 and 106,
  or 106 and 107 bits. At each of $c=2^{-450}$ and $c=2^{-1024}$,
  the steps $c/(8m)$ and $c/|a|$ test a slack and a tight box with
  the [midpoint states](../rational-tiny-midpoint/README.md).
  Each pair changes from a spurious drop to a rounded tie.
* Eight evaluations each at 106 and 107 bits check strict increases
  with equal zero centers and with distinct centers, a compact step
  on zero triples, and isolated guard failures. They include the
  nondyadic step $2^{-450}/3$, the compact step $2^{-109}$, each box
  failing alone, zero and negative steps and reversed order.

## Pinned offline replay

Run from the repository root with prebuilt libraries for the
[pinned Lean toolchain](../../../lean/lean-toolchain). For an external
package tree set `LEAN_PACKAGES` to its absolute directory.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-tiny-classification/replay.py
```

The driver runs the [classification parent](../rational-state-classification/replay.py)
once. [`load_driver`](../rational-mixed-precision/replay.py) supplies the
cached parent to the [guard grid](../rational-guard-grid/replay.py),
[midpoint](../rational-tiny-midpoint/replay.py) and
[upper bound](../rational-tiny-upper/replay.py) in that order.
[`checked_stage`](../rational-shared-precision/replay.py) reconstructs
each suffix and checks the corresponding replay against the common
parent plus that suffix. Only the suffixes are appended.
[`check_prefix`](../rational-outer-order/replay.py) checks lengths,
SHA-256 digests and the [command inventory](../rational-outcomes/replay.py),
including duplicate reports and evaluations across stages.

| Part | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Classification parent | 968 | 1,326 | 2,318,865 | 106,739 |
| Guard grid suffix | 13 | 20 | 37,966 | 1,423 |
| Midpoint suffix | 9 | 22 | 32,820 | 1,043 |
| Upper bound suffix | 12 | 49 | 238,914 | 1,506 |
| Joint prefix | 1,002 | 1,417 | 2,628,565 | 110,711 |
| Classification suffix | 2 | 40 | 74,501 | 403 |
| Full replay | 1,004 | 1,457 | 2,703,066 | 111,114 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Classification parent | `8c8482c64b01f2ab18fd71c71e105becca37f1ae39591e073558a079ffac1603` | `a11b49fb5c5438256eecaf547ea741a8fde4504a2260b151845795436aaf484e` |
| Joint prefix | `b02c5c37b60d1ffdde6fc82270f6ae09c3251500693a39f5d442d3d11e3b2d06` | `db7759a2b01c9dab4f6811201a1620ef7eb3c86228e3fa0e9cb21423266d4a65` |
| Classification suffix | `37fe2f379c6f176ff90bef96aa07858389d90b7c0e6ae7cca88e3d5fac9a395c` | `5c3be9789ed4f85f895019ad3ec66adffc418378367aa188597de8551a734e06` |
| Full replay | `bf4d7e0d6046f245bcb66d7600b34b378eba8fe0cb9eb4284f1353121f95dfb9` | `0f10fb2967a10e5ef6006d37165c69e64d6eccd065d68d2bc54db0e634a93048` |

The inherited [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 2,400 second timeout.
It requires exit zero, byte-exact stdout and empty stderr. Each new
declaration must report exactly `propext`, `Classical.choice` and
`Quot.sound`. The proofs rely on the Lean kernel and pinned libraries.
Replay also relies on the local sources, Python and subprocess transport.
