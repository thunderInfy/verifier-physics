# Compact dyadic verdicts from 424 bits below the next coordinate boundary

**Every precision $p\ge424$ gives the correct Boolean verdict for every
rational guard $c<Q$**, where $Q$ is [`range424Next`](Range424Contact.lean#L3).
This [agreement theorem](Range424Next.lean#L3) covers every
[compact dyadic witness](../rational-dyadic-exact/DyadicExact.lean#L12)
for [`Paper.localFlux`](../Checker.lean#L112). On **$[E+2r,Q)$** the
[positive precisions that agree](Range424Next.lean#L7) are exactly
$p\ge424$. Both the [least individual precision and least uniform
cutoff](Range424Next.lean#L12) are therefore **424**. A cutoff must
work at every precision from there up.

Use [$r=3/2^{109}$, $S=\mathtt{first428Lower}$ and $E=rS$](../rational-first-428/First428.lean#L3).
The [earlier bound for 427 bits and up](../rational-57-verdict/Range57Agreement.lean#L79)
used $c<L$ with $L=E+1027001r$. Write
[$\mathrm{Low}=E+25087150853441r$](../rational-moving-low/MovingLow.lean#L12)
and [$H_1=E+305989458170013r$](../rational-moving-pair/MovingPair.lean#L20).
Measure guards in units of $2^{-114}$, so $T=2^{114}L=96(S+1027001)$
and $U=2^{114}\mathrm{Low}$. The proof first covers $c\le W$
with $W$ defined as `range424Guard` in [Localize](Range424Localize.lean#L115).
It then covers the gap $W<c<Q$.

$$
W=\frac{16\cdot2^{106}/5+3333210}{2^{109}}
 =\frac{T+8070553+3/5}{2^{114}},\qquad Q=\frac{T+8070558}{2^{114}}.
$$

Thus $2/5<E<E+2r<L<W<Q<\mathrm{Low}<H_1<1/2$. Agreement includes
$L$ itself. At $Q$ the 427 and 428 grids force agreement.
For 424 through 426 the [first failure is at least $Q$](Range424Next.lean#L23). The
bounds leave the order of the 427 and 428 thresholds relative to
$\mathrm{Low}$ open.
The [423-bit guide](../rational-range-423/README.md) gives the exact
agreement threshold $E+2r$ at the preceding precision.

## What the checks compare

Each reduced denominator is a power of two. Both the denominator and
the absolute numerator are below $10^{32}$ for a state coordinate and
$10^{33}$ for a step. The [exact](../Checker.lean#L68) and [rounded](../rational-operation-rounding/OperationRounding.lean#L40)
checks require a positive step $\lambda$, coordinatewise $u\le v$ and
$\lambda|x|\le c$ for all six coordinates. These tests stay exact.
The [update](../Checker.lean#L50) is
$H(a,b,d)=b-\lambda(f(b,d)-f(a,b))$. Each rounded operation uses $p$
binary significand bits, nearest with ties to even and unbounded
exponents. The question is whether the update drops strictly from $u$
to $v$. [Exact numerical recovery](../rational-dyadic-guard/README.md)
for every admissible triple requires 430 bits on $[1/3,1/2]$.

## Why the endpoints matter

Use **upper minus lower** throughout. Put $G=2^{323}(H(v)-H(u))$ and
write $Z$ for the corresponding rounded gap. Once the pair is admitted,
the exact test is $G<0$ and the rounded test is $Z<0$. The table shows
two witnesses at their first admission.

| Guard | Witness | Precision | $G$ | $Z$ | Verdict |
| --- | --- | --- | --- | --- | --- |
| $E+2r$ | [`tExC`](../rational-three-exclusions/ThreeExclusions.lean#L9) | 423 | [−20](../rational-three-exclusions/ThreeExclusions.lean#L24) | 0 | Miss |
| $\mathrm{Low}$ | [`movingLow`](../rational-moving-low/MovingLow.lean#L3) | 424–426 | [−3](../rational-moving-low/MovingLow.lean#L27) | 0 | Miss |
| $\mathrm{Low}$ | [same pair](../rational-moving-low/MovingLow.lean#L37) | 427 | −3 | −4 | Both detect a drop |

The boxes include equality, so the [423-bit miss](../rational-three-exclusions/ThreeExclusions.lean#L67)
applies already at $E+2r$. Together with the earlier exclusions it
[rules out every positive precision below 424](../rational-precision-brackets/PrecisionBrackets.lean#L27)
from that point on. The [Low misses](../rational-moving-low/MovingLow.lean#L43)
give upper bounds on the first failures at 424–426.

## Why the verdict survives rounding

The [closed guard proof](Range424Agreement.lean#L19) treats 424 through
427 bits together. Suppose the Booleans differ at $c\le W$.

1. **Localize the pair.** Very small steps cannot give a drop. At least
   one update changed, so `compactDyadic_424_localize` in
   [Localize](Range424Localize.lean#L117) forces $\lambda=k/2^{109}$ with
   $3\le k\le102$ and a field of magnitude below 5. In
   [Error](Range424Error.lean#L57), `compactDyadic_424_error` bounds each
   update error by $2^{-300}$. The [normalization](Range424Normalize.lean#L32)
   gives an exact gap of magnitude at most $2^{-299}$ before scaling
   and strictly increasing centers of the same sign. For negative
   centers, `compactDyadic_424_reflect` lets us reverse and negate each
   triple and swap the endpoints. Both signed gaps survive.
2. **Bound the motion.** Put $R=16\cdot2^{106}/(5k)$. The
   [box bound](Range424Bridge.lean#L4) gives $|x|\le R+3333210/k$.
   [Freeze the neighbors](Range424Geometry.lean#L207) to bound the
   increase $\delta=t-s$ between the positive centers. The
   [slope estimate](Range424Geometry.lean#L151) uses $J=3333333$ and
   $5\cdot3333210+6k<5J$. At $k=102$ the difference is 3.
   Raising 3333210 by one would make it $-2$. With the stated guard,
   both centers lie within $J/k$ of $R$. The proof bounds the budget
   for [ordered neighbor motion](Range424Motion.lean#L180) by
   $\delta(5J/k-3\delta)$.
3. **Locate the neighbors.** The [combined bounds](Range424Bridge.lean#L20)
   put the far neighbors near $-R$. The small neighbor stays on the
   same side at both endpoints, left for $e=-1$ and right for $e=1$.
   In units of $2^{-106}$ its values are $X$ and $X+n$ with $n\ge0$.
   The centers and far neighbors are [multiples of 64](Range424Pair.lean#L4)
   in these units. With $z=k\delta$, motion satisfies
   $319kn\le100z(5J-3z)$. A [tangent bound](Range424Size.lean#L5)
   with its intercept rounded up gives
   $kn\le5210000000000+800000z$. The two scaled center offsets
   $k(s-R)$ and $k(t-R)$ differ by $z$, so their sum has magnitude
   at most $2J-z$. Twice the tangent bound plus $1600000$ times
   this last bound cancels $z$. That leaves [room for the residual
   terms](Range424Size.lean#L107) in the integer calculation.
4. **Round on five grids.** The [input bounds](Range424Bounds.lean#L72)
   let both endpoints use the same five widths for the near sum of
   squares, near flux, flux difference, correction and final update.
   The [endpoint identity](Range424Endpoint.lean#L53) converts rational
   rounding to integer rounding. Each width divides 32. The final width
   divides the correction width $w$, so the last subtraction is exact
   on that grid. The [integer trace](Range424Trace.lean#L25) translates
   large terms by even numbers of cells, preserving tie parity.
   Only the [small coordinate's error](Range424Round.lean#L8) remains.
   It is [periodic modulo 32 and even](Range424Round.lean#L45), so
   [17 representatives](Range424Residues.lean#L11) suffice.
5. **Use the sign of the gap.** Write error as rounded minus exact in
   scaled units. Then $Z=G+\mathrm{err}(X+n)-\mathrm{err}(X)$.
   Equal errors preserve the verdict, forcing $n>0$ in any discrepancy.
   A rounded tie misses a drop when $G<0$. An exact tie has no drop,
   so a discrepancy then requires $Z<0$. The error spread is below
   $2w$ and $w$ divides $Z$. A discrepancy consequently has
   $Z\in\{-w,0,w\}$. The [coverage test](Range424Cover.lean#L24)
   leaves $G=0$ or a row keyed by $(k,\mathtt{range424Mesh}(k),e,-G)$.
6. **Exclude the candidates.** The [pair reduction](Range424Pair.lean#L58)
   also constrains $G$ by the exact integer update. For positive motion,
   [size bounds](Range424Size.lean#L168) and [divisibility](Range424Reduction.lean#L63)
   give [finite bounds](Range424Caps.lean#L52) on the center increment
   and reduced denominator. The [certified rows](Range424Rows.lean#L269)
   and [sieve](Range424Sieve.lean#L33) exclude every listed nonzero
   case. For an exact tie, [parity](Range424Parity.lean#L27) forces
   $X+n\equiv-X\pmod{32}$. Thus the [integer conclusion](Range424Integer.lean#L5)
   gives opposite residues and hence equal errors. This contradicts
   the [necessary condition for a mismatch](Range424Trace.lean#L54).

The [424–426 table](Range424Table.lean#L399) checks $100\cdot2\cdot3=600$
width choices indexed by step, side and precision. They yield 173 distinct nonzero
keys. At 427 bits the [additional 200 choices](Range424Tail.lean#L21)
need just five keys, each with $-G=1$.

$$
(3,1,-1,1),\quad (3,1,1,1),\quad (5,1,-1,1),\quad
(5,1,1,1),\quad (7,2,-1,1).
$$

[All five](Range424Tail.lean#L27) already occur among the 173.
The [combined table](Range424Tail.lean#L48) therefore uses the same
sieve. Agreement at 427 [transfers to every higher precision](../rational-paired-verdict/PairedTransfer.lean#L48),
giving [agreement through $W$](Range424Agreement.lean#L43) for all $p\ge424$.

## From the closed guard to the next coordinate

A coordinate makes contact when $\lambda|x|=c$. A discrepancy at
$W<c<Q$ would still require $3\le k\le102$ by `r424GridStep` in
[Grid](Range424Grid.lean#L3), since $Q<\mathrm{Low}$. Any coordinate
outside the box at $W$ would be large enough for the
[mesh bound](Range424Data.lean#L37). With $q=\mathtt{range424Mesh}(k)$
it would have $|x|=j/q$ for some integer $j$. Its contact index
$2^{114}\lambda|x|=32kj/q$ is integral because $q$ divides 32.

The [gap calculation](Range424Contact.lean#L10) checks the first
multiple of $32k/q$ above $T+8070553$ for each of the 100 steps.
None lands at offsets $8070554,8070555,8070556,8070557$ from $T$.
Thus [every coordinate](Range424Contact.lean#L25) admitted below $Q$
at these steps already fits at $W$. The [contact theorem](Range424Contact.lean#L53)
moves both triples back to $W$ without changing either comparison.
This rules out discrepancies throughout the open gap.

An exact coordinate check at $Q$ gives just two steps in this range, $k=51$ and
$102$. Their coordinate magnitudes are $81447793859369845153419551307989$
divided by 16 and 32 respectively. A coordinate entering the box
does not show that a pair of updates disagrees.

## First failures over rational guards

For $p=424,425,426$, [a first failing guard exists](Range424Corollaries.lean#L10).
The [definition](Range424First.lean#L4) takes the minimum over all
rational guards. Here is why it lies on a grid.

* At a failure between $2/5$ and Low, `compactDyadic_424_grid` in
  [Grid](Range424Grid.lean#L45) rounds the guard down to a multiple of
  $k/2^{114}$. In those units each box tests $32|x|$. If this is
  integral it fits the floor. Otherwise the dyadic denominator of $x$
  is at least 64, so the numerator cap puts $32|x|$ below $10^{32}/2$,
  which still fits.
* Low is a failing grid point. Take the [least failing index](Range424First.lean#L15).
  Agreement below $Q$ bounds it from below. Any earlier rational failure
  would round down to an earlier failing index. At the minimum $i/2^{114}$
  a [fixed witness](Range424First.lean#L56) has step $k/2^{109}$ with
  $3\le k\le102$ and $k\mid i$. Widening the boxes preserves its
  discrepancy. Hence [agreement holds exactly below the threshold](Range424First.lean#L73),
  with failure at equality.

At a first failure at least one coordinate must make contact.
Otherwise the largest of the six products $\lambda|x|$ would admit
the same discrepancy at a smaller rational guard.

Write $F_p$ for the first failing guard at precision $p$. Use
$(A,B,D,M,N)=(F_{424},F_{425},F_{426},F_{427},F_{428})$. The
[paired guide](../rational-paired-verdict/README.md) calls $N$ simply
$F$. The [427](../rational-paired-verdict/PairedFirst.lean#L54) and
[428](../rational-first-428/First428.lean#L126) tests are strict too.

$$
(A,B,D,M,N)=2^{-114}(a,b,d,16m,96n),\qquad
A,B,D\in[Q,\mathrm{Low}],\quad Q<M\le N\le H_1.
$$

The [paired bounds](../rational-paired-verdict/PairedFirst.lean#L27)
and [moving upper bound](../rational-precision-brackets/PrecisionBrackets.lean#L66)
give $m\le6n$ and $n\le S+305989458170013$. Each lower bound rounds
$Q$ up to the first point on the corresponding grid.

| Precision | First index on its own grid | Bounds in units of $2^{-114}$ |
| --- | --- | --- |
| [424–426](Range424Next.lean#L23) | $i\in\{a,b,d\}$ | $T+8070558\le i\le U$ |
| [427](Range424Next.lean#L30) | $m\ge6(S+1027001)+504410$ | $T+8070560\le16m\le96n$ |
| [428](Range424Next.lean#L37) | $n\ge S+1027001+84069$ | $T+8070624\le96n\le2^{114}H_1$ |

Indeed $\lceil8070558/16\rceil=504410$ and
$\lceil8070558/96\rceil=84069$. The [427 witness](../rational-paired-verdict/PairedFirst.lean#L38)
uses one of $k=3,5,7$ with $6\mid m$, $10\mid m$, $7\mid m$ respectively.
If $M<N$, [only five or seven is possible](../rational-paired-verdict/PairedFirst.lean#L66)
at $M$, even if $6\mid m$. The [428 witness](../rational-first-428/First428.lean#L103)
uses $k=3$. None of the five first indices has been computed.

## Both minima through one half

Fix $E+2r\le c\le1/2$. For $p=424,\ldots,428$ mark success when
$c<F_p$. Every positive precision below 424 fails, and
[every precision from 429 succeeds](../rational-high-verdict/HighVerdict.lean#L39).
The [minimum theorem](Range424Minima.lean#L76) gives two short rules.

* [`range424Least`](Range424Minima.lean#L3) returns the first success,
  or 429 if all five fail.
* [`range424Cutoff`](Range424Minima.lean#L10) returns one past the last
  failure, or 424 if all five succeed.

The minima differ exactly when a [success is immediately followed by
a failure](Range424Intervals.lean#L3) at $p+1$ for $p=424,425,426$.
Such a step prevents a cutoff at the first success. Without one,
success persists since agreement at 427 implies agreement at every
higher precision. The three possibilities are $[B,A)$, $[D,B)$ and
$[M,D)$. Splitting at $B$ combines the first two. The
[exceptional set](Range424Intervals.lean#L52) is exactly

$$
[\min(B,D),\max(A,B))\ \cup\ [M,D).
$$

Either interval can be empty and they can overlap. Both lie in
$[Q,\mathrm{Low})$. The minima coincide throughout the full range
exactly when $A\le B\le D\le M$. Whether they ever differ remains
open. Below $Q$ in this range both are 424. From Low through half
the [paired classification](../rational-paired-verdict/PairedFirst.lean#L90)
applies.

## Which guards can admit a new coordinate?

The following arithmetic test helps check proposed indices outside
the Lean proof. Put $C=10^{32}$. We have $83C<T\le i\le U<84C$
for the indices considered here. At guard $i/2^{114}$ and step
$k/2^{109}$, contact requires magnitude $i/(32k)$.

For $3\le k\le102$, double $k$ until it first reaches at least 84.
Call the result $h$. Contact is possible exactly when $h\mid i$.
Indeed, write the reduced magnitude as $x/2^s$ with $x<C$. If $s\ge6$
then $x\ge2i/k>C$. Otherwise $i=xk2^{5-s}$. The factor multiplying
$x$ exceeds 83 and is therefore a multiple of $h$. Conversely
$h\mid32k$ since $32k\ge96$. If $h\mid i$, the fraction
$(i/h)/(32k/h)$ has numerator below $C$ and power-of-two denominator
at most 32.

The earlier indices illustrate why $k\mid i$ alone is insufficient.
Agreement now covers all three.

* At $T$ the step-$r$ coordinate $S+1027001$ enters the box.
* At $T+1$ only 7 divides the index in this step range. The numerator
  of $1186810710522246315092684889334903/32$ exceeds the cap.
* At $T+2$ the divisors are 29, 58 and 73. The first two give numerator
  $143235775407857313890496452161109$ over 16 and 32 respectively.
  Only 73 permits contact, at $56901883381203590449649275516057/16$.

## Hypothetical thresholds

Use the first multiple of 480 at or above $2^{114}Q$ as the common
origin $O$. Since $480\mid T$,

$$
O=480\left\lceil\frac{T+8070558}{480}\right\rceil=T+8070720.
$$

Add each tuple to $O$ componentwise to obtain $(a,b,d,16m,96n)$.
All offsets in the examples are measured from $O$ in units of
$2^{-114}$. They satisfy the bounds and coordinate tests. They describe coordinate
admission alone. They give no failing witnesses or evidence of minimality.

* $(96,0,192,160,288)$ gives two disjoint exceptional intervals at
  offsets $[0,96)$ and $[160,192)$.
* $(0,192,288,160,384)$ gives `01101` at offset 160, reading success
  from 424 through 428. Equality at $M$ means failure at 427.
  The first success is 425 and the first successful suffix starts at 428.

In each tuple the first three and last entries allow step three, and
the fourth allows step five. These choices work because the respective
indices are multiples of 96 and 160. More generally, assign each distinct
rank $j$ starting at zero the index $O+480j$. Even the fifth rank
fits since $O+1920<U$. Dividing any rank index by 96 or 160 gives
an integer below $10^{32}$. Thus step three is available at $N$ and
step five is available at $M$ even when $M<N$ excludes step three
there. Coordinate admission alone cannot decide the order.

An independent arithmetic check covered all 308 weak orders satisfying
$M\le N$ (1, 22, 93, 132 and 60 with one through five distinct ranks).
Testing each distinct guard and half a grid cell to either side gave
3,456 probes and 24 success patterns. This includes a probe below the
first guard and one above the last in every order. Direct enumeration
of successes and successful suffixes matched both formulas and the
exceptional interval test.

## Strict offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory
of packages already built for the [pinned toolchain](../../../lean/lean-toolchain)
and [manifest](../../../lean/lake-manifest.json). Run

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
flock -x /tmp/numspec-boundary-E-launch.lock uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-range-424/replay.py
```

[The driver](replay.py#L757) calls the [paired replay](../rational-paired-verdict/replay.py)
once. It checks the source and expected stdout of each [file stage](replay.py#L411)
and [cumulative prefix](replay.py#L579) by command counts, byte lengths
and SHA-256. The verifier runs `lean -j1 -DwarningAsError=true --stdin`
in `lean/` with a 10,800-second timeout and requires exit zero, empty
stderr and byte-exact stdout.

| Cumulative inventory | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Paired parent | 1815 | 4855 | 10439165 | 212014 |
| Through First | 2011 | 4865 | 10628486 | 230053 |
| Through Next | 2035 | 4877 | 10663071 | 232488 |

The final SHA-256 digests are

* Source `8e7a424007b595fa968257a9f00e909935d4ef79cc7d8613abd7d8c28ffaa79d`
* Stdout `88788cf9273293b8a0b32af94f9aab84010e6871dca52c19bf2a20633951596e`

Two of the 33 files also supply lemmas for the [422-bit proof](../rational-range-422/README.md).
[Localization](Range424Localize.lean#L147) allows steps through $k=409$
at 422 bits. The [error bound](Range424Error.lean#L23) and
[reflection identity](Range424Error.lean#L40) hold from 422 bits on.
The tighter 424-bit localization still gives $k\le102$.

The [220 declarations](replay.py#L23) include 66 public theorems,
22 public definitions and 132 private helpers (69 theorems, 58
definitions and five abbreviations). Of the 220 reports, 12 use no
axioms, 48 use only `propext`, 29 use `propext` and `Quot.sound` and
131 also use `Classical.choice`.

The 22 new Lean evaluations compare with exact Python predictions.

* [Nine witness checks](replay.py#L225) compare both updates, the gaps
  and verdicts at admission and $2^{-215}$ below. They include the Low
  reflection at each precision from 424 to 427.
* [Nine coordinate checks](replay.py#L236) compare divisors and reduced
  coordinates at $T,T+1,T+2,U$ and $T+8070554$ through $T+8070558$.
* [One integer check](replay.py#L256) uses synthetic residues and gaps
  for a rounded tie, an exact tie and strict reversals in both directions.
* [Three minimum checks](replay.py#L279) test coincident thresholds and
  both hypothetical tuples above. Starting from $O=T+8070720$, they use
  3, 15 and 15 probes respectively. Each threshold is tested at equality
  and half a cell to either side.

[Six Lean examples](replay.py#L306) check agreement and both minima
at $W$ and one grid cell below $Q$, the strict hypothesis at $Q$ and the
three shifted lower bounds. The exhaustive order and width calculations
are separate arithmetic checks.
