# Least individual precision at the first moving guard

For the local Rusanov flux, **429 bits is the least positive precision**
at which the rounded and exact checks agree on every compact dyadic
witness for any fixed rational guard $H_1\le c\le1/2$, where
$H_1=\mathtt{movingOneB}$. The [precision brackets](../rational-precision-brackets/README.md#two-429-bit-results)
already give the least **uniform cutoff** of 429 there. A miss at 428
rules out every smaller cutoff, but leaves open which smaller precisions
work individually. [MovingLow.lean](MovingLow.lean) excludes the two
remaining candidates, 425 and 426. The [paired thresholds](../rational-paired-verdict/README.md)
use its lower bound to determine both minima throughout
$[\mathrm{Low},1/2]$.

## Model and admission

The [exact check](../Checker.lean) and the
[rounded check](../rational-operation-rounding/OperationRounding.lean)
use the same exact tests for step positivity, both closed boxes and
coordinate order. They ask whether the update at $u$ strictly exceeds
the update at $v$. Each rounded arithmetic operation uses $p$ binary
significand bits, nearest rounding, ties to even and unbounded exponents.
Each reduced denominator is a power of two. The denominator and absolute
numerator are each below $10^{32}$ for states and $10^{33}$ for steps.

Put $B=2^{106}$, $q=2^{-323}$, $r=\mathtt{first428Step}=3/2^{109}$,
$S=\mathtt{first428Lower}$, $E=rS$ and $L=r(S+1027001)$.
At step $r$, `movingLow` has these coordinates.

| State | Left | Center | Right multiplied by $B$ |
| --- | ---: | ---: | ---: |
| $u$ | −86538280975580460468607468558802 | 86538280975580460483199810821579 | −70629869532533626804374231666304 |
| $v$ | −86538280975580460445242344631128 | 86538280975580460500595423007110 | −70629869532523626804374231654401 |

All three coordinates increase strictly. The right denominators reduce
to $2^{99}$ and $2^{106}$ respectively. The upper center attains

$$
\mathrm{Low}=\mathtt{movingLowB}
=259614842926741381501786269021330/2^{109}=E+25087150853441r.
$$

In `NumSpec.Edge`, `movingLow_admission` gives both boxes iff
$\mathrm{Low}\le c$. At equality `movingLow_exact` gives a true exact
verdict and a drop of $3q$. The proof reuses the [moving pair](../rational-moving-pair/MovingPair.lean)
helpers for reduced fields and widening the two boxes.

## Which precisions fail

The signed gaps below are the update at $u$ minus the update at $v$,
in units of $q$. At $H_1$ both witnesses fit, so a positive entry
gives true and zero gives false.

| Witness | Exact | 424 | 425 | 426 | 427 | 428 | 429 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `movingLow` | 3 | 0 | 0 | 0 | 4 | 4 | 3 |
| `movingOne` | 1 | 0 | 16 | 8 | 0 | 0 | 1 |

At 427 and 428 bits Low gives the correct Boolean despite a different
gap. At 425 and 426 it misses the drop that the exact check detects.
The following theorems use the prefix `compactDyadic_`.

* `low_miss` uses [`pair_verdicts`](../rational-pair-verdict/PairVerdict.lean)
  to preserve the exact hit and rounded miss for each $424\le p\le426$
  at every $c\ge\mathrm{Low}$. Together with `three_two_lower` this
  proves `low_lower`, requiring $p\ge427$ for positive agreeing $p$.
* `low_one_lower` combines that bound with `moving_candidates` at
  $c\ge H_1$. Only $p\ge429$ remains, even above $1/2$.
* For $H_1\le c\le1/2$, `low_iff` and `low_least` use the
  [high verdict theorem](../rational-high-verdict/README.md) to give
  agreement iff $p\ge429$ for positive $p$ and
  `IsLeast (compactDyadicPrecisions c) 429`. The uniform statement is
  [`compactDyadic_moving_cutoff`](../rational-precision-brackets/PrecisionBrackets.lean).
  The earlier individual result from $K=\mathtt{movingThreeB}$ still follows
  using `movingThree` at 425 and 426.

Let $F=rn$ for [`First428 n`](../rational-first-428/First428.lean#L20)
and $F_{427}=m/2^{110}$ for [`First427 m`](../rational-paired-verdict/PairedFirst.lean#L4).
Write $Q=L+8070558/2^{114}$ for
[`range424Next`](../rational-range-424/Range424Contact.lean#L3).
Then $L<Q<F_{427}\le F\le H_1<K$ and $Q<\mathrm{Low}<H_1$.
Neither index has been computed. The order of Low against either
threshold remains unknown. At every rational guard, agreement at
[427](../rational-paired-verdict/PairedFirst.lean#L54) holds exactly for
$c<F_{427}$ and at [428](../rational-first-428/First428.lean#L126)
exactly for $c<F$. On their respective grids,
[`First427.next_lower`](../rational-range-424/Range424Next.lean#L30)
gives $F_{427}\ge Q+2/2^{114}$ and
[`First428.range424_next_lower`](../rational-range-424/Range424Next.lean#L37)
gives $F\ge Q+66/2^{114}$. Hence $[L,F)$ contains $[L,Q]$, where both
precisions agree.

The [same witness](../rational-paired-verdict/PairedTransfer.lean#L5)
misses at both precisions from $F$ onward. Agreement at
427 [extends to all higher precisions](../rational-paired-verdict/PairedTransfer.lean#L48).
From Low through half, `low_lower` therefore gives
[equality of the sets of individual precisions and uniform cutoffs](../rational-paired-verdict/PairedFirst.lean#L84).
Their [common minimum](../rational-paired-verdict/PairedFirst.lean#L90)
has three cases on $[\mathrm{Low},1/2]$. Only the 427 and 428 rows may
be empty. Since $\mathrm{Low}<H_1$ and $F\le H_1<1/2$, the 429 row
$[\max(\mathrm{Low},F),1/2]$ contains $[H_1,1/2]$.

| Additional condition | Least precision and least cutoff |
| --- | ---: |
| $c<F_{427}$ | 427 |
| $F_{427}\le c<F$ | 428 |
| $F\le c$ | 429 |

The [earlier 424-bit theorem](../rational-range-424/Range424Corollaries.lean#L21)
gave both minima equal to 424 on $[E+2r,L)$.
[`compactDyadic_424_next_least`](../rational-range-424/Range424Next.lean#L12)
extends this to $[E+2r,Q)$. The Low misses and
[`FirstRange424.next_lower`](../rational-range-424/Range424Next.lean#L23)
put the [first failures at 424–426](../rational-range-424/Range424Corollaries.lean#L10)
in $[Q,\mathrm{Low}]$. The [agreement theorem](../rational-range-424/Range424Next.lean#L3)
requires $c<Q$. Together with the paired thresholds, these first failures
[determine both minima](../rational-range-424/README.md#both-minima-through-one-half)
on $[E+2r,1/2]$. Within this range the minima can differ only in
$[Q,\mathrm{Low})$. If $F\le c<\mathrm{Low}$, 429 is the least
cutoff and any individual success below it must be at 424, 425 or 426.
These statements concern verdicts. [Exact recovery](../rational-dyadic-guard/README.md)
requires 430 bits from $1/3$ through half.

## Controls and replay

[replay.py](replay.py) uses the [Fraction trace](../rational-57-verdict/replay.py)
to round each operation independently of Lean. At 425 bits the right
flux at $v$ loses $1/(4B^2)$. At 426 both fluxes are exact and the
subtraction of the left flux from the right loses $1/(4B^2)$. In each
case the correction decreases by $r/(4B^2)=3q$, the upper update rises
by $3q$ and the lower update stays exact. The trace also finds ties at
all 107 precisions from 320 through 426. These are Python diagnostics.
The kernel proof uses only the six rounded gaps in `movingLow_gaps`.

Two Lean evaluations compare the fields, reduced bounds, order, offset,
attainment and both boxes. Seven more compare both witnesses' endpoints,
signed gaps and Boolean verdicts for exact arithmetic and 424 through
429 bits. The guards are Low and $H_1$, one $2^{-215}$ cell before each,
and $1/2$. At 429 both witnesses recover their exact endpoints.
These comparisons supply no premises to the proofs.

From the repository root, use the [pinned toolchain](../../../lean/lean-toolchain)
and set `LEAN_PACKAGES` to the absolute directory of prebuilt packages.

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
flock -x /tmp/numspec-boundary-E-launch.lock uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-moving-low/replay.py
```

The driver runs the [direct parent](../rational-precision-brackets/replay.py)
once and checks exact suffix reconstruction with `checked_stage`. It
checks distinct complete commands after whitespace normalization and
pins both streams by length and SHA-256. The verifier runs
`lean -j1 -DwarningAsError=true --stdin` with a 5400-second timeout
and requires exit zero, empty stderr and byte-identical stdout.
All 14 declarations report only `propext`, `Classical.choice` and `Quot.sound`.

| Stage | Reports | Evaluations | Source bytes | Expected bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 1762 | 4827 | 10340291 | 206577 |
| Low | 14 | 9 | 15963 | 1356 |
| Full | 1776 | 4836 | 10356254 | 207933 |

| Stage | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Parent | `acea747fbaba61d209d4248343ae7e85b052b4be74f96a04c788b46bbea08aee` | `9a204756f0ca44e60f683932c20fd2e7793006a63c6403c8b3dc8a0693228c38` |
| Low | `e170290dcd84dcc020c067b3aabb6b15d1ae7a39e322449beeef3eefbeb60afc` | `b1b5fb4499c1ff344a555402c69b23b576a8d524b994ef000182f2561fab2ebb` |
| Full | `e3ba6a4f2a0afaeed650953033188cb5119819f3573aeaccbe78f98e61409031` | `af3627443f007cb57924e3e8351bfb69f1d79efcf8d01fb10d8daba756ce565d` |
