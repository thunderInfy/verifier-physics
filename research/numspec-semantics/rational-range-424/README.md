# Compact dyadic verdicts from 424 bits

**Every precision $p\ge424$ gives the correct Boolean verdict for every
rational guard $c<L$.** This [agreement theorem](Range424Corollaries.lean#L3)
covers every [compact dyadic witness](../rational-dyadic-exact/DyadicExact.lean#L12)
for `Paper.localFlux`. On **$[E+2r,L)$** the [positive precisions that
agree](Range424Corollaries.lean#L15) are exactly $p\ge424$. Thus the
[least individual precision and least uniform cutoff](Range424Corollaries.lean#L21)
are both **424**. A cutoff must work at every precision from there up.

Use [$r=3/2^{109}$, $S=\mathtt{first428Lower}$ and $E=rS$](../rational-first-428/First428.lean#L3).
The other guards are $L=E+1027001r$,
[$\mathrm{Low}=E+25087150853441r$](../rational-moving-low/MovingLow.lean#L12)
and [$H_1=E+305989458170013r$](../rational-moving-pair/MovingPair.lean#L20).
They satisfy $2/5<E<E+2r<L<\mathrm{Low}<H_1<1/2$.

Each reduced denominator is a power of two. Both the denominator and
the absolute numerator are below $10^{32}$ for a state coordinate and
$10^{33}$ for a step. The [exact](../Checker.lean#L68) and [rounded](../rational-operation-rounding/OperationRounding.lean#L40)
checks require a positive step $\lambda$, coordinatewise $u\le v$ and
$\lambda|x|\le c$ for all six coordinates. These tests stay exact.
The [update](../Checker.lean#L50) is
$H(a,b,d)=b-\lambda(f(b,d)-f(a,b))$. Each rounded operation uses $p$ binary significand
bits, nearest with ties to even and unbounded exponents. The question
is whether the update drops strictly from $u$ to $v$. [Exact numerical
recovery](../rational-dyadic-guard/README.md) for every admissible triple
requires 430 bits on $[1/3,1/2]$.

## Why the endpoints matter

Use **upper minus lower** throughout. Put $G=2^{323}(H(v)-H(u))$ and
write $Z$ for the corresponding rounded gap. Once admitted, the exact
test is $G<0$ and the rounded test is $Z<0$. Here are two different
witnesses at their first admission.

| Guard | Witness | Precision | $G$ | $Z$ | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
| $E+2r$ | [`tExC`](../rational-three-exclusions/ThreeExclusions.lean#L24) | 423 | −20 | 0 | Miss |
| $\mathrm{Low}$ | [`movingLow`](../rational-moving-low/MovingLow.lean#L27) | 424–426 | −3 | 0 | Miss |
| $\mathrm{Low}$ | [same pair](../rational-moving-low/MovingLow.lean#L37) | 427 | −3 | −4 | Both detect a drop |

The closed boxes include equality. The [423-bit miss](../rational-three-exclusions/ThreeExclusions.lean#L67)
therefore applies already at $E+2r$. Together with the earlier exclusions
it [rules out every positive precision below 424](../rational-precision-brackets/PrecisionBrackets.lean#L27)
from that point on. The upper bound uses $c<L$ strictly in the
[coordinate bound](Range424Bridge.lean#L4). At $L$ the next step-$r$
coordinate $S+1027001$ enters the box. This leaves agreement at $L$
open. The [Low misses](../rational-moving-low/MovingLow.lean#L43) give
upper bounds on the first failures at 424–426, without locating them.

## Why the verdict survives rounding

The [main proof](Range424Agreement.lean#L19) covers 424, 425 and 426.
The [earlier range theorem](../rational-57-verdict/Range57Agreement.lean#L79)
covers every higher precision. For the three new precisions, suppose
the Booleans differ.

1. **Localize the pair.** Very small steps cannot give a drop. At least
   one update changed, so [localization](Range424Localize.lean#L82)
   forces $\lambda=k/2^{109}$ with $3\le k\le102$ and a field of
   magnitude below 5. The [error bound](Range424Error.lean#L23) and
   [normalization](Range424Normalize.lean#L32) give an exact gap of
   magnitude at most $2^{-299}$ before scaling and strictly increasing
   centers of the same sign. For negative centers [reverse and negate](Range424Error.lean#L40)
   each triple and **swap the endpoints**. Both signed gaps survive.
2. **Locate the fields.** [Freeze the neighbors](Range424Geometry.lean#L206)
   to bound the center increment. [Ordered neighbor motion](Range424Motion.lean#L180)
   can use only the remaining gap. The [combined bounds](Range424Bridge.lean#L19)
   put both positive centers near $R=16\cdot2^{106}/(5k)$ and the far
   neighbors near $-R$. The small neighbor stays on the same side at
   both endpoints, left for $e=-1$ and right for $e=1$. In units of
   $2^{-106}$ its values are $X$ and $X+n$ with $n\ge0$. The centers
   and far neighbors are [multiples of 64](Range424Pair.lean#L4).
3. **Round on five grids.** The [input bounds](Range424Bounds.lean#L72)
   let both endpoints use the same five widths for the near sum of
   squares, near flux, flux difference, correction and final update.
   The [endpoint identity](Range424Endpoint.lean#L53) converts rational
   rounding to integer rounding. Each width divides 32. The final width
   divides the correction width $w$, so the last subtraction is exact
   on that grid. The [integer trace](Range424Trace.lean#L25) translates
   the large terms by even numbers of cells, preserving tie parity.
   Only the [small coordinate's error](Range424Round.lean#L8) remains.
   It is [periodic modulo 32 and even](Range424Round.lean#L45), so
   [17 representatives](Range424Residues.lean#L11) suffice.
4. **Use the sign of the gap.** Write error as rounded minus exact in
   scaled units. Then $Z=G+\mathrm{err}(X+n)-\mathrm{err}(X)$.
   Equal errors preserve the verdict, forcing **$n>0$** in any
   discrepancy. A rounded tie misses a drop when $G<0$. An exact tie
   has no drop, so a discrepancy then requires $Z<0$. The error spread
   is below $2w$ and $w$ divides $Z$. A discrepancy consequently has
   $Z\in\{-w,0,w\}$. The [coverage test](Range424Cover.lean#L24)
   leaves $G=0$ or a row keyed by **$-G$**. The [table](Range424Table.lean#L399)
   checks $100\cdot2\cdot3=600$ choices of step, side and precision.
   Across precisions these yield 173 distinct nonzero keys
   $(k,\mathtt{range424Mesh}(k),e,-G)$.
5. **Exclude the candidates.** The [pair reduction](Range424Pair.lean#L58)
   also constrains $G$ by the exact integer update. For positive motion,
   [size bounds](Range424Size.lean#L158) and [divisibility](Range424Reduction.lean#L63)
   give [finite bounds](Range424Caps.lean#L52) on the center increment
   and reduced denominator. The [certified rows](Range424Rows.lean#L269)
   and [sieve](Range424Sieve.lean#L33) exclude every listed nonzero
   case. For an exact tie, [parity](Range424Parity.lean#L27) forces
   $X+n\equiv-X\pmod{32}$. Thus the [integer conclusion](Range424Integer.lean#L5)
   gives opposite residues and hence equal errors. This contradicts
   the [necessary condition for a mismatch](Range424Trace.lean#L54).

## First failures over rational guards

For $p=424,425,426$, [Lean proves existence](Range424Corollaries.lean#L10)
of a first failing guard in $[L,\mathrm{Low}]$. The [definition](Range424First.lean#L4)
takes the minimum over **all rational guards**. The grid enters the
proof as follows.

* At a failure between $2/5$ and Low, the [grid reduction](Range424Grid.lean#L45)
  rounds the guard down to a multiple of $k/2^{114}$. In those units
  each box tests $32|x|$. If this is integral it fits the floor.
  Otherwise the dyadic denominator is at least 64, so the numerator
  cap puts $32|x|$ below $10^{32}/2$, which still fits.
* Low is a failing grid point. Take the [least failing index](Range424First.lean#L15).
  Agreement below $L$ bounds it from below. Any earlier rational
  failure would round down to an earlier failing index. At the minimum
  $i/2^{114}$ a [fixed witness](Range424First.lean#L56) has step
  $k/2^{109}$ with $3\le k\le102$ and $k\mid i$. Widening the boxes
  preserves its discrepancy. Hence [agreement holds exactly below
  the threshold](Range424First.lean#L73), with failure at equality.

Write $A,B,D$ for these thresholds in increasing **precision** order.
Use $M=F_{427}$ and $N=F_{428}$ (called $F$ in the [paired guide](../rational-paired-verdict/README.md)).
The [427](../rational-paired-verdict/PairedFirst.lean#L54) and
[428](../rational-first-428/First428.lean#L126) tests are strict too.

$$
(A,B,D,M,N)=2^{-114}(a,b,d,16m,96n),\qquad
A,B,D\in[L,\mathrm{Low}],\quad L\le M\le N\le H_1.
$$

The [paired bounds](../rational-paired-verdict/PairedFirst.lean#L27)
and [moving upper bound](../rational-precision-brackets/PrecisionBrackets.lean#L66)
give the last chain. If $M<N$, [step five or seven is required](../rational-paired-verdict/PairedFirst.lean#L66)
at $M$. None of the five first indices has been computed. The formulas
below require no further ordering.

## Both minima through one half

Fix $E+2r\le c\le1/2$. For $p=424,\ldots,428$ mark success when
$c<F_p$, using the five thresholds above. Every positive precision below
424 fails, and [every precision from 429 succeeds](../rational-high-verdict/HighVerdict.lean#L39).
The [minimum theorem](Range424Minima.lean#L76) gives two short rules.

* [`range424Least`](Range424Minima.lean#L3) returns the first success,
  or 429 if all five fail.
* [`range424Cutoff`](Range424Minima.lean#L10) returns one past the last
  failure, or 424 if all five succeed.

The minima differ exactly when a [success is immediately followed by
a failure](Range424Intervals.lean#L3) at $p+1$ for $p=424,425,426$.
Indeed such a step prevents a cutoff at the first success. Without
one, success persists since 427 already [implies agreement at every
higher precision](../rational-paired-verdict/PairedTransfer.lean#L48).
The three possibilities are $[B,A)$, $[D,B)$ and $[M,D)$. Splitting
at $B$ combines the first two. The [exceptional set](Range424Intervals.lean#L52)
is exactly

$$
[\min(B,D),\max(A,B))\ \cup\ [M,D).
$$

Each interval can be empty and they can overlap. Both lie in
$[L,\mathrm{Low})$. Below $L$ in this range both minima are 424.
From Low through half the [paired classification](../rational-paired-verdict/PairedFirst.lean#L90)
applies. Whether the minima ever differ remains open.

## Which guards can admit a new coordinate?

This is an elementary calculation outside the Lean proof. It sharpens
the necessary divisibility test for **one coordinate**. Put $T=2^{114}L$,
$U=2^{114}\mathrm{Low}$ and $C=10^{32}$. The constants give
$83C<T\le i\le U<84C$. At guard $i/2^{114}$ and step $k/2^{109}$,
contact requires magnitude $i/(32k)$.

For $3\le k\le102$, double $k$ until it first reaches at least 84.
Call the result $h$. Contact is possible exactly when $h\mid i$.
Indeed, write the reduced magnitude as $x/2^s$ with $x<C$. If $s\ge6$
then $x\ge2i/k>C$. Otherwise $i=xk2^{5-s}$. The factor multiplying
$x$ exceeds 83 and is therefore a multiple of $h$. Conversely
$h\mid32k$ since $32k\ge96$. If $h\mid i$, the fraction
$(i/h)/(32k/h)$ has numerator below $C$ and power-of-two denominator
at most 32.

* At $T+1$ only 7 divides the index in this step range. The numerator
  of $1186810710522246315092684889334903/32$ exceeds the cap.
* At $T+2$ the divisors are 29, 58 and 73. The first two give numerator
  $143235775407857313890496452161109$ over 16 and 32 respectively.
  Only 73 permits contact, at $56901883381203590449649275516057/16$.

Contact alone says nothing about a disagreement between two states.

## Hypothetical thresholds

All offsets below are in units of $2^{-114}$, measured from $L$.
Add each tuple to $T$ componentwise to obtain $(a,b,d,16m,96n)$.
These examples satisfy the bounds and coordinate tests. They supply
no failing witnesses or evidence of minimality.

* $(96,0,192,160,288)$ gives two disjoint exceptional intervals at
  offsets $[0,96)$ and $[160,192)$.
* $(0,192,288,160,384)$ gives `01101` at offset 160, reading success
  from 424 through 428. Equality at $M$ means failure at 427.
  The first success is 425 and the first successful suffix starts at 428.

In each tuple the first three and last entries allow step three, and
the fourth allows step five. More generally $480\mid T$ and
$U-T=2408366383338240>1920$. Assign each distinct rank $j=0,\ldots,4$
the index $T+480j$. Dividing by 96 or 160 gives an integer strictly
below $10^{32}$, so both steps work even when $M<N$ requires an
alternative to step three. Thus coordinate admission alone cannot
decide the order.

An independent arithmetic check used all 308 weak orders satisfying
$M\le N$ (1, 22, 93, 132 and 60 with one through five distinct ranks).
At each distinct guard and half a grid cell to either side, 3,456
probes gave 24 success patterns. Direct enumeration of successes and
successful suffixes matched both formulas and the interval test,
including separate probes in the two outer cells for each order.

## Strict offline replay

From the repository root set `LEAN_PACKAGES` to the absolute directory
of packages already built for the [pinned toolchain](../../../lean/lean-toolchain)
and [manifest](../../../lean/lake-manifest.json). Run

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
flock -x /tmp/numspec-boundary-E-launch.lock uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-range-424/replay.py
```

[The driver](replay.py#L609) calls the [paired replay](../rational-paired-verdict/replay.py)
once. It reconstructs each file's stage against its actual prefix and
pins both streams for [each stage](replay.py#L290) and [every cumulative
prefix](replay.py#L443) by command counts, byte lengths and SHA-256.
The verifier runs `lean -j1 -DwarningAsError=true --stdin` in `lean/` with
a 5,400-second timeout and requires exit zero, empty stderr and exact stdout.

| Cumulative inventory | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Paired parent | 1815 | 4855 | 10439165 | 212014 |
| Through First | 1992 | 4860 | 10614680 | 228193 |
| Through Intervals | 2004 | 4872 | 10640763 | 229468 |

The [189 declarations](replay.py#L22) include 49 public theorems, 20
public definitions and 120 private helpers (61 theorems, 54 definitions
and five abbreviations). The [expected axiom sets](replay.py#L136)
are empty for eight, `propext` alone for 48, `propext` and `Quot.sound`
for 26 (including [`r424IntervalCases`](Range424Intervals.lean#L31)),
and those two plus `Classical.choice` for 107.

The 17 additional Lean evaluations compare with exact Python predictions.

* [Nine witness checks](replay.py#L202) compare both updates, the gaps
  and verdicts at admission and $2^{-215}$ below. They include the Low
  reflection at each precision from 424 to 427.
* [Four coordinate checks](replay.py#L213) test $T,T+1,T+2,U$.
  [One integer check](replay.py#L230) uses synthetic residues and gaps
  for a rounded tie, an exact tie and strict reversals in both directions.
  An independent calculation reproduced all 600 choices and 173 signed
  keys. Substituting $G$ for $-G$ misses 165 distinct keys.
* [Three minimum checks](replay.py#L253) evaluate the actual functions
  on coincident thresholds and both hypothetical tuples above, at and
  around every threshold. The exhaustive order and table calculations
  are separate arithmetic checks outside the replay.
