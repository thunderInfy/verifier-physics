# Midpoint reversals for every positive rational CFL bound

For any rational $c>0$ and any precision $1\le p\le106$, a pair of
compact dyadic states gives **exact false and rounded true** for the
local Rusanov check. The step can be smaller than any prescribed
positive rational $\varepsilon$. Consequently, uniform verdict agreement
over these states and arbitrary rational steps requires **at least 107 bits**.

[TinyMidpoint.lean](TinyMidpoint.lean) exports two theorems in `NumSpec.Edge`.

* `compactDyadic_tiny_spurious` constructs a witness with
  $0<\lambda<\varepsilon$. Its exact update strictly increases and the
  rounded update strictly decreases.
* `compactDyadic_tiny_lower` applies this witness with $\varepsilon=1$
  to rule out agreement at every positive precision through 106.

The result applies even below the $1/4$ bound in the
[earlier equal-center construction](../rational-outer-pointwise/OuterPointwise.lean).
It gives no sufficiency result at 107 bits and makes no claim about
reversals at higher precisions. The step may have an arbitrarily large
denominator. There is no compact-step conclusion.

## Domain and construction

Each [compact dyadic state](../rational-dyadic-exact/DyadicExact.lean)
has a power-of-two reduced denominator. That denominator and the
absolute reduced numerator are both strictly below $10^{32}$.
The [exact check](../Checker.lean) and
[rounded check](../rational-operation-rounding/OperationRounding.lean)
require a positive step, $\lambda |x|\le c$ in both triples and
componentwise order. After those guards a true verdict means a strict
drop from the first update to the second. The rounded computation reads
rational inputs directly. It rounds at the specified operations to
nearest with ties to even and unbounded binary exponents. Inputs need
not be fixed points of rounding.

Put $m=2^p$, $b=-m-1$, $u=(a,b,b)$ and $v=(a+1,b,b)$.
All coordinates are integers and $2^{106}+5<10^{32}$. Write $F$ for
the exact flux and $D$ for the [rounded right flux minus left flux,
including rounding the subtraction](../rational-center-bounds/CenterBounds.lean).

| Precision | $a$ | $F(a+1,b)-F(a,b)$ | $(D(u),D(v))$ |
| --- | ---: | ---: | ---: |
| 1 | $-4$ | $1/4$ | $(-4,0)$ |
| 2 | $-5$ | $1/4$ | $(0,m)$ |
| 4 | $-m-5$ | $7/4$ | $(-m,m)$ |
| All other cases through 106 | $-m-5$ | $7/4$ | $(0,m)$ |

The right flux and center are common, so the exact update increases
by the left flux increment times $\lambda$. In four blocks of at most
32 cases, `tinyMidRange` uses `decide +kernel` to check the facts the
proof needs. These include compactness, coordinate bounds, strict
flux order, the signs and bounds of both differences, their exact
representability, and the parity of the selected index whenever a
difference vanishes.

Choose a power-of-two step satisfying

$$
0<\lambda=2^{-n}<\min\left(\varepsilon,\frac{\min(c,1)}{4m}\right).
$$

Every coordinate has magnitude at most $4m$, so both boxes hold.
By [power-of-two scaling](../rational-flux-grid/FluxGrid.lean),
rounding $\lambda D$ leaves it unchanged even at one bit.
The correction $t=\lambda D$ lies strictly between $-1$ and $1$.

For the final rounding, $m<|b-t|<m+2\le 2m$ gives exponent $p$ and
spacing two. The center $b$ is halfway between $-m$ and $-m-2$.
A negative correction selects $-m$ and a positive correction selects
$-m-2$. At zero correction the even index selects $-m-2$ at one bit
and $-m$ otherwise. The proof uses
[`binaryExponent_eq` and `nearestEvenInt_eq`](../rational-operation-law/OperationLaw.lean)
to obtain the rounded pair $(-m,-m-2)$ in every case.

## Independent controls

[replay.py](replay.py) uses Python `Fraction` arithmetic for the
[exact flux and update](../rational-output-family/replay.py) and
[operation-by-operation rounding](../rational-operation-rounding/replay.py).
It checks all 106 rows of the construction with $\lambda=2^{-p-3}$
and $c=|a|\lambda$, so one box is tight. It verifies the table,
the exact increment, the midpoint tie, exact scaling and the final
rounded pair. The controls supply no proof premises.

The 22 additional Lean evaluations cover the following cases.

* Thirteen traces sample 1 through 5 bits, both sides of the block
  boundaries at 32, 64 and 96, and 105 and 106 bits. Lean compares
  the guards, step denominator, left fluxes, rounded right flux,
  rounded differences and corrections, tie, both exact and rounded
  updates and both verdicts with the independent calculations.
* Three traces repeat the comparisons at 1, 4 and 106 bits with
  $c=10^{-100}$ and $\lambda=2^{-512}$, outside the compact step budget.
* One evaluation checks the actual largest numerator at 106 bits,
  accepts $10^{32}-1$ in magnitude and rejects $10^{32}$.
* Five controls isolate zero and negative steps, reversed order
  and each failed box. They compare guards, updates and verdicts.

## Pinned offline replay

Run from the repository root with prebuilt packages matching the
[pinned Lean toolchain](../../../lean/lean-toolchain). For an external
package tree set `LEAN_PACKAGES` to its absolute path.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-tiny-midpoint/replay.py
```

The driver loads the [classification parent](../rational-state-classification/replay.py)
once and appends the suffix to the same Lean module. The
[prefix check](../rational-outer-order/replay.py) checks byte counts
and SHA-256 digests for both streams and calls the
[inventory check](../rational-outcomes/replay.py) to count commands
and reject duplicates in each part and across the combined module.

| Part | Axiom reports | Evaluations | Source bytes | Expected stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Classification parent | 968 | 1,326 | 2,318,865 | 106,739 |
| Midpoint suffix | 9 | 22 | 32,820 | 1,043 |
| Full replay | 977 | 1,348 | 2,351,685 | 107,782 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Classification parent | `8c8482c64b01f2ab18fd71c71e105becca37f1ae39591e073558a079ffac1603` | `a11b49fb5c5438256eecaf547ea741a8fde4504a2260b151845795436aaf484e` |
| Midpoint suffix | `8e7625cf063103c3db6b29fca5ba7777d423e00a188abdf4b43b554f278fa6a0` | `25b6075f45b21f7871a82e7ed3c1391daa81a713dddb96180a33ffb1328326ff` |
| Full replay | `eea5b4693c3680efe01c707048e51b60c2c1d47e6f2b93a1822d7c5d9e9dc82c` | `5fd3f86eab70a0aff6b3b2d6df65641dab6ec3a88704eaed948597fa7bb924ab` |

The inherited [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 2,400 second timeout.
It requires exit zero, byte-exact stdout and empty stderr. All nine
new declarations, including private helpers, must report exactly
`propext`, `Classical.choice` and `Quot.sound`. The proofs rely on
Lean's kernel and the pinned libraries. The replay additionally trusts
the local sources, Python and subprocess transport.
