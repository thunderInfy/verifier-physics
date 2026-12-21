# Paired verdict thresholds at 427 and 428 bits

For the local Rusanov flux, agreement means that the [rounded check](../rational-operation-rounding/OperationRounding.lean#L40)
and the [exact check](../Checker.lean#L68) give the same Boolean on
**every** [compact dyadic witness](../rational-dyadic-exact/DyadicExact.lean#L12).
At each rational guard $c$ the two criteria are strict.

| Precision | Agreement exactly when | From equality onward |
| --- | --- | --- |
| 427 | [$c<F_{427}$](PairedFirst.lean#L54) | [One fixed witness disagrees](PairedFirst.lean#L38) |
| 428 | [$c<F$](../rational-first-428/First428.lean#L126) | [One fixed witness misses at both precisions](PairedTransfer.lean#L5) |

Write [$r=\mathtt{first428Step}=3/2^{109}$ and $S=\mathtt{first428Lower}$](../rational-first-428/First428.lean#L3),
$E=rS$, $L=r(S+1027001)$, [$H_1=\mathtt{movingOneB}$](../rational-moving-pair/MovingPair.lean#L17)
and [$\mathrm{Low}=\mathtt{movingLowB}$](../rational-moving-low/MovingLow.lean#L10).
For [`First428 n`](../rational-first-428/First428.lean#L20) put $F=rn$.
For [`First427 m`](PairedFirst.lean#L4) put $F_{427}=m/2^{110}$. Write $Q=L+8070558/2^{114}$
for [`range424Next`](../rational-range-424/Range424Contact.lean#L3). Then

$$
L<Q<F_{427}\le F\le H_1,\qquad Q<\mathrm{Low}<H_1.
$$

The upper bounds follow from [`First427.bounds`](PairedFirst.lean#L27),
[`First428.moving_guard`](../rational-precision-brackets/PrecisionBrackets.lean#L66)
and the [Low guard order](../rational-moving-low/MovingLow.lean#L15).
The [Low offset](../rational-moving-low/MovingLow.lean#L12) gives $Q<\mathrm{Low}$.

[`First427.next_lower`](../rational-range-424/Range424Next.lean#L30)
gives $F_{427}\ge Q+2/2^{114}$ and
[`First428.range424_next_lower`](../rational-range-424/Range424Next.lean#L37)
gives $F\ge Q+66/2^{114}$. Thus $[L,F)$ contains $[L,Q]$, where both
precisions agree. At 427 only $[Q+2/2^{114},F)$ can remain uncertain.
Neither first index has been computed. We do not know how Low compares
with either threshold.

## Precision minima

An [individual precision](../rational-compact-miss/CompactMiss.lean#L68)
is a positive $p$ that agrees at $c$. A [uniform cutoff](../rational-first-428/First428.lean#L26)
is a positive $p$ for which every precision at least $p$ agrees at $c$.
On $[\mathrm{Low},1/2]$ these [sets are equal](PairedFirst.lean#L84).
Their [common minimum](PairedFirst.lean#L90) is as follows. Only the
427 and 428 rows may be empty. Since $\mathrm{Low}<H_1$ and
$F\le H_1<1/2$, the 429 row $[\max(\mathrm{Low},F),1/2]$ contains
$[H_1,1/2]$.

| Guards | Least individual precision and least cutoff |
| --- | ---: |
| $[\mathrm{Low},1/2]\cap\{c:c<F_{427}\}$ | 427 |
| $[\mathrm{Low},1/2]\cap[F_{427},F)$ | 428 |
| $[\mathrm{Low},1/2]\cap[F,\infty)$ | 429 |

The [Low bound](../rational-moving-low/MovingLow.lean#L55) rules out
every positive precision below 427 there. At 427 and above,
[agreement implies cutoff membership](PairedTransfer.lean#L56) through
half. The two strict tests decide between 427 and 428, and the
[high verdict theorem](../rational-high-verdict/HighVerdict.lean#L39)
supplies all precisions from 429 through this guard range.

On all of $[F,1/2]$, [429 is the least cutoff](../rational-first-428/First428.lean#L139)
because 428 fails. If $F\le c<\mathrm{Low}$, failures at 427 and 428
alone cannot exclude smaller individual precisions. The [five-threshold
classification](../rational-range-424/README.md#both-minima-through-one-half)
uses the first failures at 424, 425 and 426 as well. By
[`compactDyadic_424_next_least`](../rational-range-424/Range424Next.lean#L12)
both minima are 424 on $[E+2r,Q)$. Agreement at $Q$ remains open for
424 through 426. For $E+2r\le c\le 1/2$, the minima can differ only in
$[Q,\mathrm{Low})$, [exactly when](../rational-range-424/Range424Intervals.lean#L3)
a success at 424, 425 or 426 is followed by a failure one bit higher.
Whether this occurs is open.

[Exact recovery](../rational-dyadic-guard/README.md)
of every admissible numerical update requires 430 bits on $[1/3,1/2]$.

## Why the step-three checks coincide

A witness gives a step $\lambda$ and two triples $u,v$. Each reduced
denominator is a power of two. It and the absolute numerator are below
$10^{32}$ for state fields and $10^{33}$ for the step. Both checks require
$\lambda>0$, $\lambda |x|\le c$ for all six fields and coordinatewise
$u\le v$. They then test for a strict drop, $H(u)>H(v)$. For $(a,b,d)$
the [update](../Checker.lean#L50) subtracts the correction
$\lambda(f(b,d)-f(a,b))$ from $b$, with $f$ given by `Paper.localFlux`.
The [rounded version](../rational-operation-rounding/OperationRounding.lean#L35)
rounds each arithmetic operation to nearest with $p$ significand bits,
ties to even and unbounded exponents. The admission tests stay exact.

[`compactDyadic_paired_check`](PairedComparison.lean#L134) compares the
two rounded Booleans **only for $\lambda=r$ and $c\le H_1$**. Equal
centers cannot give a rounded drop. For increasing centers $s<t$, put
$q=2^{-323}$ and $\Delta=H(v)-H(u)$.

1. A disagreement between the rounded checks would require one rounded
   drop. An exact drop already gives $\Delta<0$. Otherwise the
   [427-bit endpoint errors](PairedArithmetic.lean#L56) are at most
   $32q$ each, so a 427-bit drop gives $\Delta\le64q$. A 428-bit
   drop against weak exact order [forces an exact tie](../rational-cross-round/CrossRound.lean#L116).
   This one-sided bound still applies to drops larger than $64q$.
2. [Freeze the two neighbors](PairedComparison.lean#L116) first at their
   values in $u$, then at their values in $v$. In each case change only
   the center from $s$ to $t$. Exact monotonicity in the neighbors bounds
   each resulting increment above by $\Delta$. The first freeze controls
   the update at $u$, the second the update at $v$.
3. If the two rounded values at that endpoint differed, at least one
   would differ from the exact value. [The arithmetic bounds](PairedComparison.lean#L36)
   force a field of magnitude below $5/2$. [The centers have the same
   strict sign](PairedGeometry.lean#L20). For [positive centers](PairedGeometry.lean#L90)
   one neighbor is small, the other large and negative with magnitude
   at most $s$. Compactness makes the center and large neighbor integral.
   For negative centers, [reverse and negate](PairedComparison.lean#L79)
   each triple and swap the endpoints. This preserves the increment and
   negates the updates, including the [427-bit update](PairedArithmetic.lean#L97).
4. In this geometry the [flux difference is exact](PairedComparison.lean#L10)
   at both precisions. Let $C$ be the exact correction and $z$ the
   427-bit update. The [endpoint proof](PairedEndpoint.lean#L25) gives
   $2^{105}<C<2^{106}$, $b-z$ a multiple of $4q$, and
   $|C-(b-z)|\le q$. The 428-bit correction spacing is $2q$.
   At either halfway point $b-z$ has even index, so it
   [wins both ties](PairedEndpoint.lean#L4). Subtraction returns $z$
   exactly at 428 bits.

Thus under the strict center and gap hypotheses both numerical endpoints
match across precisions. Outside those hypotheses the updates can differ
even when the Boolean answers coincide.

## Transfer from 427

[`First428.missed`](../rational-427-verdict/Verdict427.lean#L31) gives a
step-three witness with exact true and rounded false at $F$. Since
$F\le H_1$, comparison gives false at 427 as well. Only the boxes depend
on $c$, so [this one witness](PairedTransfer.lean#L5) keeps missing at
both precisions for every $c\ge F$, even above $H_1$. Conversely, a
[joint miss of this kind](PairedTransfer.lean#L29) requires $c\ge F$.

Agreement at 427 therefore forces $c<F$ and
[agreement at 428](PairedTransfer.lean#L40). By [`First428.below`](../rational-first-428/First428.lean#L131),
[every higher precision agrees](PairedTransfer.lean#L48). This proves
neither general monotonicity in precision nor a reverse implication.

## The common grid

Through $H_1$, [`compactDyadic_427_steps`](PairedGrid.lean#L39) restricts
a disagreement to three step numerators. Set $h=2^{-110}$.

| Step $\lambda$ | Scaled magnitude | Guard spacing | Divisor of the grid index |
| --- | --- | --- | ---: |
| $3/2^{109}$ | $\lvert x\rvert$ | $6h$ | 6 |
| $5/2^{109}$ | $\lvert x\rvert$ | $10h$ | 10 |
| $7/2^{109}$ | $2\lvert x\rvert$ | $7h$ | 7 |

For spacing $d h$, put $j=\lfloor c/(d h)\rfloor$. A failure requires
$c>2/5$, so $j\ge10^{32}/2$. Each scaled magnitude is less than $j+1$.
If integral it fits at $j$. Otherwise the [strict numerator cap](PairedGrid.lean#L88)
puts it below $10^{32}/2$ because its reduced denominator before scaling
is at least two, or at least four for step seven. This retains half units
at seven. Thus [both boxes still pass](PairedGrid.lean#L109) at $djh$,
and the same disagreement persists for every larger guard.

The failed index $6n$ at $F$ makes the set of failing indices nonempty.
[`compactDyadic_first427`](PairedFirst.lean#L21) takes its least member $m$.
The [open range theorem](../rational-57-verdict/Range57Agreement.lean#L79)
excludes indices below $6(S+1027001)$. Flooring any earlier disagreement
would contradict minimality. At $m$ the [persistent witness](PairedFirst.lean#L38)
gives unequal Booleans, with no direction specified.

If $m<6n$, 428 agrees at $mh$. The step-three comparison excludes that
step for **every** witness failing there. [`First427.earlier`](PairedFirst.lean#L66)
leaves five or seven, so $10\mid m$ or $7\mid m$. The grids overlap.
For example, a multiple of 30 belongs to both the step-three and
step-five grids. The proof does not exclude $6\mid m$.

## Controls and offline replay

[replay.py](replay.py) uses the parent's exact `Fraction` traces to
predict both endpoints and all three verdicts independently of Lean.
The 19 new Lean evaluations compare those predictions and the guard
arithmetic.

* Four fixed-neighbor pairs put the small field on either side and
  use both center signs. Their corrections exercise both halfway
  parities. The exact drops exceed $64q$, testing the one-sided bound.
  A fifth pair has a large rise and different numerical updates at
  427 and 428, with identical verdicts.
* [`movingOne` and `movingThree`](../rational-moving-pair/MovingPair.lean)
  and their signed reflections give four more pairs. For each of the
  nine pairs we check verdicts at its admission guard, a $2^{-215}$
  cell to either side and at half. For the signed gaps, `compare` uses
  $(H(u)-H(v))/q=-\Delta/q$ and the corresponding rounded differences
  at 427 and 428 bits. At admission the gaps in that order are
  $(1,0,0)$ for `movingOne` and $(3,4,4)$ for `movingThree`. The latter
  enters above $H_1$, outside the comparison theorem. Neither admission
  test determines a first index.
* Three box tests check the grid spacing, strict numerator cap and
  admission at equality and one cell below, including an odd half-unit
  numerator at step seven. Seven hypothetical index pairs test strict
  comparisons at both thresholds and one cell below each, at Low and
  at half. They include coincident thresholds, overlapping grids and
  Low on either side of or equal to a threshold. The model compares
  individual and cutoff membership from 427 through 429 on
  $[\mathrm{Low},1/2]$. A zero below Low marks an omitted minimum.
  These tests supply no witnesses and never evaluate a classical index.

From the repository root, set `LEAN_PACKAGES` to the absolute path of
the prebuilt packages for the [pinned toolchain](../../../lean/lean-toolchain)
and [manifest](../../../lean/lake-manifest.json). Run

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
flock -x /tmp/numspec-boundary-E-launch.lock uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-paired-verdict/replay.py
```

The driver loads the [Low parent](../rational-moving-low/replay.py)
once and calls its replay once per assembly. Each row after the parent
and before the total is an appended stage. `checked_stage` reconstructs
each one against its actual prefix. The inventory counts distinct
commands after whitespace normalization. The 39 new axiom queries
cover 16 private helpers, 22 public theorems and `First427`. Each
reports only `propext`, `Classical.choice` and `Quot.sound`.
The inherited verifier runs `lean -j1 -DwarningAsError=true --stdin`
with a 5400-second timeout. It requires exit zero, empty stderr and
byte-for-byte agreement with expected stdout.

| Stage | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 1776 | 4836 | 10356254 | 207933 |
| Endpoint | 2 | 2 | 10510 | 221 |
| Geometry | 5 | 2 | 13435 | 538 |
| Arithmetic | 4 | 1 | 9583 | 418 |
| Comparison | 6 | 2 | 17375 | 643 |
| Transfer | 5 | 2 | 10795 | 515 |
| Grid | 5 | 3 | 10395 | 532 |
| First | 12 | 7 | 10818 | 1214 |
| Full | 1815 | 4855 | 10439165 | 212014 |

| Stage | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Parent | `e3ba6a4f2a0afaeed650953033188cb5119819f3573aeaccbe78f98e61409031` | `af3627443f007cb57924e3e8351bfb69f1d79efcf8d01fb10d8daba756ce565d` |
| Endpoint | `005c8c2cb888dd37e068a02566fa8a9108b1bb49218a08b61ac075de98b20241` | `b55d0ca57b9800db99b1f57aca053004fe69ab0d131220574202073de3e253a3` |
| Geometry | `f936f41bcde8ed90a902fd57c83b48b39548481ac0a5fd734c51e8c1c4f8929a` | `5714066f818590adc37bbe246a2ff9aba05daf55967ab213c208543c027c69f3` |
| Arithmetic | `28be5b3077eec522948c0bda11f2bc3767d55192753cb68c48dd88a801290c97` | `e373f09c4d095e1c4e0e90488f748ad3cb0b7469b8871561f70c72bad7928c38` |
| Comparison | `78f1e73d84f5767b6d3126a7d99d241f7a83063e85f54f52dc216aebbd2be875` | `aaa96ce4115585a63cbef838596663f45949e96704601c048deeba58ca96f326` |
| Transfer | `98d73c06f8a9ca46c5e6aeca41511d7bf9297a18b0155a23dc65a5bfd1fe5945` | `37b29c7613ac94bf09164ab6f587bdef9c4c6d809a8336b1eb9f3d74b2d7c564` |
| Grid | `0910c8687efd9e0d5732752ea993bdaf69b66729dc334ad66a7de510d8f3c536` | `f22af7973da57f74201c19421af2448180956f98280918547fd5830d762c489f` |
| First | `f5a225fb05e32e65e62e656dff6c7bd6f2a215ed74663207ba387dad35749ea1` | `18ff517e797b498e0449447223f183384841001667d0e81b790d7e2571daddd3` |
| Full | `e2e760eec05c2cfad44a68a4497cec941fadcc0279a5afe2f00e294c65b1dd03` | `5cd211c779e5c1adc9aac8cb2f3fa8c96b9bf3c789b9288125e68b4d93b8ad62` |
