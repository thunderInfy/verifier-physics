# Compact Rusanov drops missed from 214 through 428 bits

[MacroMiss.lean](MacroMiss.lean) proves that for each integer precision
$214\le p\le428$ and rational bound $c\ge B$, some
[compact dyadic witness](../rational-dyadic-exact/DyadicExact.lean) passes
the [exact checker](../Checker.lean) and fails the
[operation-rounded checker](../rational-operation-rounding/OperationRounding.lean)
for the local Rusanov flux. The common bound is

$$
B=\frac{289443854261878612834538734617945}{2^{109}}<\frac12.
$$

In `NumSpec.Edge`, `compactDyadic_macro_range` gives this result,
`macroMissB_lt_half` proves the strict bound, and
`compactDyadic_macro_miss` specializes to $427\le p\le428$ and
$c\ge1/2$. The two checkers use identical rational guards. Each missed
drop is a strict decrease erased by equal rounded updates.

Put $T=2^{106}$, $r=3/(8T)$, $L=1/(4T^2)=2^{-214}$ and
$q=1/(32T^3)=2^{-323}$. Thus $rL=3q$. Each row uses the same step $r$.

| Witness | Exact $H(u)-H(v)$ | Proved ties | Maximum $r\lvert x\rvert$ |
| --- | ---: | --- | --- |
| `macroMissThree` | $3q$ | 214 through 427 | `macroMissB` |
| `macroMissOne` | $q$ | 428 | `macroMissOneB`, strictly below $B$ |

The `_compact` proofs check the reduced step and all six state fields.
The denominators are powers of two. Absolute numerators and denominators
are strictly below $10^{33}$ for the step and $10^{32}$ for the states.
The `_exact` proofs give strict coordinatewise order, the gaps and exact
acceptance at the respective maxima. In each pair the upper center
attains that maximum. `macroMiss_verdicts` widens both box guards to
any larger bound and uses a tie to rule out the rounded strict comparison.

For `macroMissThree_equal` the kernel checks thirteen blocks of 16
precisions and a final block of six using `decide +kernel`. Subtracting
the block start gives the finite index. `macroMissOne_equal` checks the
last precision directly. `macroMiss_recovery` proves all four rounded
updates equal their exact values at 429 bits. The [joint proof](../rational-half-verdict/README.md)
combines the misses with the quarter bound and the universal upper
theorem. It proves 429 bits necessary and sufficient throughout
$B\le c\le1/2$. The guide calls this common bound $G_m$ to distinguish
it from `compactMissB`. The second pair already fits at `macroMissOneB`.
For $\mathtt{macroMissOneB}\le c\le1/2$, [429 is the least cutoff](../rational-penultimate-verdict/README.md#a-cutoff-and-a-single-precision)
that guarantees agreement at every precision from the cutoff onward.
The last pair's gaps of 4, 0 and 1 units at 427, 428 and 429 bits
illustrate the distinction. Its miss at 428 excludes every cutoff
at or below 428, while its hit at 427 settles only this pair.
The [two smaller witnesses](../rational-pair-verdict/README.md) prove
the single-precision equivalence from $\mathtt{pairSevenB}$ through
$1/2$, including the full interval from `macroMissOneB` to $B$.
The [moving witnesses](../rational-precision-brackets/README.md)
extend that equivalence to $\mathtt{movingThreeB}\le c\le1/2$.
The [Low witness](../rational-moving-low/README.md) extends it further
to $\mathtt{movingOneB}\le c\le1/2$.
The [first failing guard](../rational-first-428/README.md) gives the
exact lower endpoint for the least cutoff of 429 through $1/2$.
A [single compact witness](../rational-427-verdict/README.md#a-single-persistent-miss)
misses an exact drop at 428 bits from that endpoint onward.

## Constructing the inputs

Here is an algebraic derivation of the literals. Write
$u=(-a/T,s,-d)$ and $v=(-b/T,t,-f)$ where $a,b$ are signed integers and $a=b+3$.
Only the left entries have magnitude below one. Since $0<f<d<s<t$,
both interface speeds are $s$ for $u$ and $t$ for $v$. The largest
magnitude is $t$ and $3t<4T$. Write $h=t-s$ and $k=h+f-d$.

Let $D$ be the right flux minus the left flux, $C=rD$, and $H$ the
center minus $C$. Substitution gives

$$
4D_u=3s^2+(s+d)^2+2as/T-a^2/T^2,\qquad
K=6sh+3h^2+2k(s+d)+k^2,
$$

where $K$ is the change in the first two terms. The gap in units of $q$ is

$$
g=3\big[T^2 K+2T(bt-as)+a^2-b^2\big]-32T^3h.
$$

To prescribe $g$, set $9(2b+3)=2mT+g$ to fix the square contribution.
The remaining equation is $3TK+2(3bh-9s+m)=32T^2h$. The following
choices satisfy it by substitution.

$$
54s=(g-27)h+6m+nT,\qquad 9K=96Th-2mh+n,
\qquad d=\frac{K-6sh-3h^2-k^2}{2k}-s,\qquad f=d+k-h.
$$

| $g$ | $m$ | $n$ | $h$ | $k$ |
| ---: | ---: | ---: | ---: | ---: |
| 3 | 3 | 63 | 3294071886453136139566329968232 | 2706356843595553504419912852289 |
| 1 | −2 | 62 | 2952062052824590157706918724693 | 2772558899007913395896762256571 |

The replay checks integrality and reconstructs the literals from this
table. The symbolic derivation is explanatory. The Lean proofs use the
literal witnesses directly.

## Where rounding erases the gap

The rounded update evaluates both fluxes operation by operation,
rounds their difference, rounds its product with $r$ and rounds the
final subtraction. Rounding is to nearest with ties to even and
unbounded exponents. On $[2^e,2^{e+1})$ the spacing is $2^{e+1-p}$.

The exact exponents of $(D,C,H)$ are $(213,105,104)$, except that
$D_u$ for the $q$ pair has exponent 212. For the relevant binades the
427-bit spacings at exponents 213 and 105 are $2L$ and $4q$.
Both halve at 428 bits.

- At 427 bits, `macroMissThree_loss` proves the two fluxes of $u$ are
  exact and the rounded $D_u$ exceeds its exact value by $L$. To see
  the tie direction, $D_u/L\equiv-a^2\equiv3\pmod4$. Its nearest even
  grid index on the $2L$ grid is above it. The correction increases
  by $3q$, decreasing $H(u)$ by exactly the gap. $H(v)$ stays exact.
- At 428 bits, `macroMissOne_loss` proves both differences and the first
  correction are exact. The second correction falls by $q$. Here $b$
  is odd, so $C_v/q\equiv-3b^2\equiv1\pmod4$. The even index on the
  $2q$ grid is below the midpoint. $H(v)$ rises by $q$ while $H(u)$
  stays exact.

The spacing and residue arguments explain the concrete equalities.
The table gives independent rational calculations. Each error is the
rounded intermediate minus the exact one, including earlier errors.
The final column is the rounded update at $u$ minus that at $v$ in
units of $q$.

| $g$ | Bits | $D$ errors in $L$ for $u,v$ | $C$ errors in $q$ for $u,v$ | Rounded gap in $q$ |
| ---: | ---: | ---: | ---: | ---: |
| 3 | 426 | 1, 0 | 3, 0 | 0 |
| 3 | 427 | 1, 0 | 3, 0 | 0 |
| 3 | 428 | 0, 0 | −1, 0 | 4 |
| 3 | 429 | 0, 0 | 0, 0 | 3 |
| 3 | 430 | 0, 0 | 0, 0 | 3 |
| 1 | 426 | 0, 1 | −4, 3 | 8 |
| 1 | 427 | 0, 1 | 0, 3 | 4 |
| 1 | 428 | 0, 0 | 0, −1 | 0 |
| 1 | 429 | 0, 0 | 0, 0 | 1 |
| 1 | 430 | 0, 0 | 0, 0 | 1 |

## Independent controls

[replay.py](replay.py) uses Python `Fraction` with the
[exact flux and update](../rational-output-family/replay.py) and the
[rounding trace](../rational-operation-rounding/replay.py). The trace
locates binades by repeated scaling and uses integer ties to even.
Two Lean evaluations compare the reconstructed inputs, bounds, exact
fluxes, differences, corrections, updates and gaps. One evaluation
batches all 214 ties of the first pair, also recomputed in Python.

For each pair and each precision from 426 through 430, three further
evaluations compare the following quantities with Lean.

- Every distinct nonzero rounding operand's exponent and rounded result.
- The rounded fluxes, differences, corrections, updates and gap.
- The positive step guard, both box guards, order guard and both verdicts at the
  pair's actual maximum, one $2^{-109}$ below and above it, and $1/2$.
  Only the upper box fails at the smaller bound.

These 33 evaluations are controls. The proofs use no Python results.

## Pinned offline replay

From the repository root, use absolute package paths with libraries
for the [pinned toolchain](../../../lean/lean-toolchain).

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-macro-miss/replay.py
```

The [parent driver](../rational-compact-miss/replay.py) runs once.
The [prefix checks](../rational-outer-order/replay.py) pin both streams
and check [command counts and uniqueness](../rational-outcomes/replay.py)
for each row.

| Part | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 1,010 | 1,474 | 2,613,118 | 111,642 |
| Local | 19 | 33 | 137,444 | 1,910 |
| Complete | 1,029 | 1,507 | 2,750,562 | 113,552 |

| Part | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Parent | `0e1be62de753051308f0bc57e276166dfa97a9f6b287e1472c8048ba5bb54aa5` | `b538bf6ec24f7883b3ee27bba1c44aac1dd20578a78aedd702921c024379fb38` |
| Local | `ccf18aa53d98df725fb45b89efce179a82cc5262e7534f58f997ff391f546ded` | `c07b2b7b2788a7c067660da687a86e7564e75ac4bc3d7f2453d734995c38d584` |
| Complete | `8061298f1138ac8d8e85c3cfb78d0abf0e8e8fd43547b23f733b028317d90f3b` | `018ccbb766bf75f96579f412b0ecb0aa4d4ef11d6dcff26ac9f105ca517d26d3` |

To check the [cached loader](../rational-mixed-precision/replay.py)
and [suffix assembly](../rational-shared-precision/replay.py) separately, run

```sh
uv run --offline --no-project --no-cache python3 -B - <<'PYTHON'
import runpy
from unittest.mock import Mock

d = runpy.run_path("research/numspec-semantics/rational-macro-miss/replay.py")
parent = d["PARENT"]
original = parent["replay"]
pair = original()
cached = dict(parent, replay=Mock(return_value=pair))
loader = runpy.run_path
child = parent["SHARP"]["load_driver"]("rational-macro-miss", cached)
if child["PARENT"] is not cached or runpy.run_path is not loader:
    raise ValueError("Unexpected parent or loader after injection.")
suffix = parent["checked_stage"](child, "MacroMiss.lean", *pair)
cached["replay"].assert_called_once_with()
if suffix != d["stage"]() or parent["replay"] is not original or runpy.run_path is not loader:
    raise ValueError("Unexpected suffix or change to the parent or loader.")
PYTHON
```

The [inherited verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 3,600-second timeout.
It requires exit zero, empty stderr and byte-exact stdout. Reports
cover every new declaration. `macroMiss_states` uses `propext` and
`Quot.sound`. The other 18 also use `Classical.choice`. Proof checking
relies on Lean's kernel and pinned libraries. Replay additionally
relies on the local sources, Python and subprocess transport.
