# The first failing guard at 428 bits

For [compact dyadic witnesses](../rational-dyadic-exact/DyadicExact.lean)
at `Paper.localFlux`, the [rounded](../rational-operation-rounding/OperationRounding.lean)
and [exact](../Checker.lean) verdicts agree universally at 428 bits
precisely for **$c<F$**. At $F$ one compact witness disagrees and that
same witness disagrees at every larger rational guard.
[The direction theorem](../rational-427-verdict/README.md#excluding-spurious-drops)
identifies every disagreement through $21/50$ as a missed exact drop.
In particular `First428.missed` proves that one witness gives exact true
and rounded false for **all** $c\ge F$. The [paired proof](../rational-paired-verdict/PairedTransfer.lean#L5)
shows that this same witness misses at 427 throughout that range.

A different witness, [an exact tie](../rational-false-428/README.md),
gives exact false and rounded true at 428 bits iff $c\ge\mathtt{false428B}$.
The [two-threshold theorem](../rational-428-directions/README.md) gives
a first spurious drop at $P$ with $F\le C_1<21/50<P\le\mathtt{false428B}$.
Thus only missed drops can occur on $[F,P)$ and both directions occur on
distinct witnesses for every $c\ge P$. The numerical indices remain open.

[First428.lean](First428.lean) proves that $F=rn$ for a natural index
$n$ in a closed interval. Write

$$
r=3/2^{109},\quad N=86538280975580460475508272153669,\quad
U=86538281479608847961524266048709.
$$

This gives $N\le n\le U$ and agreement for $p\ge428$ below $E=rN$.
The [boundary theorem](../rational-E-verdict/README.md) excludes $n=N$.
The [simultaneous transition theorem](../rational-next-verdict/README.md)
excludes $n=N+1$ as well. The [427-bit range theorem](../rational-57-verdict/README.md)
gives agreement for every $p\ge427$ and $c<E+1027001r$.
The [step-three range proof](../rational-three-range-verdict/README.md) gives **$N+1027001\le n\le U$**.
By `First428.below`, every $p\ge428$ agrees for $c<E+1027001r$.
The [moving witness](../rational-precision-brackets/README.md#the-first-failure-at-428)
tightens the upper bound to $N+305989458170013$. The exact index remains open.
Write $H_1=\mathtt{movingOneB}$ and $K=\mathtt{movingThreeB}$.
The [first 427-bit failure](../rational-paired-verdict/README.md#the-common-grid)
is $F_{427}=m/2^{110}$. Write $L=r(N+1027001)$ and $Q=L+8070558/2^{114}$
for [`range424Next`](../rational-range-424/Range424Contact.lean#L3).
With $A=E+2^{-109}$ the guard order is

$$
2/5 < D < E < E+2^{-110} < A < E+3/2^{110} < E+r < E+4/2^{109} < E+2r < E+5r/2 < L < Q < F_{427} \le F \le H_1 < K < C_1=rU < C_7 < 21/50 < 1/2.
$$

| Symbol | Lean name | Value |
| --- | --- | --- |
| $D$ | `compactGuardNext (2/5)` | $2/5+4/(5\cdot2^{215})$ |
| $E$ | `first428E` | $259614842926741381426524816461007/2^{109}$ |
| $A$ | `asymmetricGuard` | $2/5+4/(5\cdot2^{107})$ |
| $C_1$ | `pairOneB` | $259614844438826543884572798146127/2^{109}$ |
| $C_7$ | `pairSevenB` | $259614854461831024754826741242727/2^{109}$ |

## Public results

All declarations below are in `NumSpec.Edge`. The constants
`first428Step`, `first428Lower` and `first428Upper` denote $r,N,U$.
`compactDyadic_first428_order` gives $2/5<D<E<A<C_1<C_7<21/50<1/2$ and $C_1=rU$.
Its local `compactGuardNext` uses the exact [guard grid formula](../rational-guard-grid/GuardGrid.lean)
$z\mapsto(\lfloor2^{215}z\rfloor+1)/2^{215}$ because the shared replay
prefix omits that separate stage.
`Bad428 c` means some compact witness gives unequal Booleans in **either**
direction. `compactDyadicAgrees p c` means equality on every such witness.
`First428 n` says $n$ is the least natural index with `Bad428` at $rn$.

| Theorem | Conclusion |
| --- | --- |
| `compactDyadic_first428` | Some $n$ satisfies `First428 n` and $N\le n\le U$. |
| `First428.bounds` | Every such index has these bounds. |
| `First428.witness` | One compact witness with step $r$ disagrees for all $c\ge rn$. |
| `First428.bad_iff` | For every rational $c$, `Bad428 c` iff $rn\le c$. |
| `First428.agree_iff` | Universal agreement at 428 iff $c<rn$. |
| `First428.below` | Every $p\ge428$ agrees for $c<rn$. |
| `First428.cutoff_iff` | For $c\le1/2$, 429 is least in `compactDyadicCutoffs c` iff $rn\le c$. |
| `compactDyadic_below_first428E` | For $c<E$ and $p\ge428$ agreement follows without an index hypothesis. |

## Proof

1. At $C_1$, [`pairOne`](../rational-pair-verdict/README.md) passes
   both boxes. Its exact drop is $2^{-323}$ and its 428-bit updates tie.
   Thus the set of failing grid indices contains $U$. Classical
   decidability and `Nat.find` give a least member $n\le U$.
   At $rn\le C_1$, [localization](../rational-three-localization/README.md)
   forces $rn>2/5$. Since $r(N-1)<2/5$, this gives $n\ge N$.
2. Take any disagreement with $c\le21/50$. Localization gives $c>2/5$,
   step $r$ and both boxes. The [index-five proof](../rational-five-verdict/README.md)
   is needed to exclude another possible step. Put $m=\lfloor c/r\rfloor$.
   Then $m\ge N-1\ge10^{32}/2$ and $rm\le c<r(m+1)$.
3. For each of the six coordinates, $r|x|\le c$ implies $|x|<m+1$.
   An integer therefore has magnitude at most $m$. Otherwise its
   reduced denominator is at least two and its absolute numerator is
   below $10^{32}$, so $|x|<10^{32}/2\le m$. This adapts the
   [secant bound](../rational-penultimate-secant/PenultimateSecant.lean)
   to a variable guard. Both boxes pass at $rm$. Only the boxes read
   $c$, so the disagreement survives. This is `compactDyadic_bad428_floor`.
4. Minimality gives $rn\le rm\le c$. For $c>21/50$ we already have
   $rn\le C_1<c$. Conversely, at $rn$ choose a failing witness.
   Its boxes stay true as the guard widens, so its disagreement persists
   without an upper bound on $c$. No localization above $21/50$ is needed.

## Cutoffs and individual precisions

A cutoff is a positive $p_0$ such that **every** $p\ge p_0$ agrees on
all compact witnesses. The [high verdict theorem](../rational-high-verdict/README.md)
supplies this property at 429 for $c\le1/2$. A failure at 428 excludes
every cutoff through 428. Below $F$, combining agreement at 428 with
the high theorem makes 428 a cutoff. Neither argument assumes monotonicity
in precision.

Write $\mathrm{Low}=\mathtt{movingLowB}$.
[`First427.agree_iff`](../rational-paired-verdict/PairedFirst.lean#L54)
gives agreement at 427 exactly when $c<F_{427}$, for every rational $c$.
By [`First427.bounds`](../rational-paired-verdict/PairedFirst.lean#L27)
and [`First428.moving_guard`](../rational-precision-brackets/PrecisionBrackets.lean#L66),
$F_{427}\le F\le H_1$. On the two grids,
[`First427.next_lower`](../rational-range-424/Range424Next.lean#L30)
gives $F_{427}\ge Q+2/2^{114}$ and
[`First428.range424_next_lower`](../rational-range-424/Range424Next.lean#L37)
gives $F\ge Q+66/2^{114}$. Thus $[L,F)$ contains $[L,Q]$, where both
precisions agree. Neither first index has been computed.

| Guard | At 427 | At 428 | Uniform cutoff through $1/2$ |
| --- | --- | --- | --- |
| $c<L$ | Agreement | Agreement | [427 suffices](../rational-57-verdict/README.md) |
| $L\le c<F_{427}$ | Agreement | Agreement | [427 suffices](../rational-paired-verdict/PairedTransfer.lean#L48) |
| $F_{427}\le c<F$ | Disagreement | Agreement | 428 least |
| $F\le c\le1/2$ | Miss | Miss | 429 least |

If $F_{427}<F$, the [earlier failures](../rational-paired-verdict/PairedFirst.lean#L66)
at $F_{427}$ can only have steps $5/2^{109}$ or $7/2^{109}$.
Their direction is unspecified. Even an index divisible by six can
lie on another step's grid.

The [Low witness](../rational-moving-low/README.md) excludes 424
through 426 from Low. Together with the earlier lower bounds and
the [transfer theorem](../rational-paired-verdict/PairedTransfer.lean#L56)
this makes the sets of individual positive precisions and uniform
cutoffs [equal on the whole interval](../rational-paired-verdict/PairedFirst.lean#L84)
$[\mathrm{Low},1/2]$. **Within that interval** the common minimum is
427 for $c<F_{427}$, 428 for $F_{427}\le c<F$, and 429 for $F\le c$.
Only the 427 and 428 cases may be empty. Neither threshold is ordered
against Low. Since $\mathrm{Low}<H_1$ and $F\le H_1<1/2$, the 429
interval $[\max(\mathrm{Low},F),1/2]$ contains $[H_1,1/2]$.
Below Low the failures at 427 and 428 from $F$ alone cannot exclude
lower individual precisions. The [moving witnesses](../rational-precision-brackets/README.md#two-429-bit-results)
and Low still give 429 individually from $H_1$ through half.

The [earlier candidate list](../rational-pair-verdict/README.md#kernel-results)
is still necessary below 429 from $C_1$, where all its entries are now excluded.
[Exact recovery](../rational-dyadic-guard/README.md)
of every admissible update still needs 430 bits on $[1/3,1/2]$.
The [guide](../README.md#verdict-agreement-and-exact-recovery-on-compact-dyadic-inputs)
also gives the lower bounds at smaller guards.

## Independent controls

[replay.py](replay.py) uses Python `Fraction` and the
[guard and update comparisons](../rational-state-classification/replay.py).
One evaluation checks the constants. Five compare the step-three floors at
$2/5,D,E-2^{-215},E,C_1$. Ten check two ordered pairs at those guards.
Both upper boxes open at $E$. With zero neighbors both verdicts stay
false. With neighbors $1-N$ both switch to true. Neither box change
produces disagreement. Eight further checks compare One at 428 and 429
bits at $C_1-2^{-215},C_1,C_1+2^{-215},1/2$, including the verdicts
after flooring each guard to the step-three grid. At 428 its missed drop
starts at $C_1$. The controls never evaluate the classical choice of $n$.

## Offline replay and trust

Use the [pinned Lean toolchain](../../../lean/lean-toolchain) and the
[locked packages](../../../lean/lake-manifest.json) with Mathlib revision
`f369f66ea08e49c46a2fffaceb6699e6bef11555`. From the repository root
set `LEAN_PACKAGES` to the absolute directory of prebuilt packages.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project python3 -B research/numspec-semantics/rational-first-428/replay.py
```

The [localization driver](../rational-three-localization/replay.py) runs
once. Its first 3732746 source bytes and 126799 output bytes are the
[shared parent](../rational-penultimate-verdict/replay.py). The localization
driver's `branch` helper supplies this cached parent to the
[pair driver](../rational-pair-verdict/replay.py), checking its identity,
one cached call, restoration and `checked_stage`. The pair driver checks
its own full pins. Only its suffix follows localization. The new stage
then checks the joint parent and its own concatenation.

The [verifier](../rational-diagnosis/replay.py) runs one module with
one Lean thread, warnings as errors and a 3600-second timeout. Success
requires exit zero, empty stderr and byte-exact stdout. The 22 new
reports cover eight definitions, four private lemmas and ten public
theorems. The two natural constants use no axioms. The other reports
list only `propext`, `Classical.choice` and `Quot.sound`.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Shared prefix | 1132 | 2088 | 3732746 | 126799 |
| Localization | 1151 | 2118 | 3789101 | 128993 |
| Pair suffix | 21 | 35 | 140142 | 2073 |
| Joint parent | 1172 | 2153 | 3929243 | 131066 |
| First guard suffix | 22 | 24 | 39905 | 2139 |
| Full module | 1194 | 2177 | 3969148 | 133205 |

| Part | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Shared prefix | `6ea66cf8a12c2da285afac3a4f6b410e75bf29429423b706faaf87d3df45b5d3` | `d57f8b7d65067950198ec883950ce18b379f80e8ec2fdef3a95360216d286db3` |
| Localization | `3e1552298ade1443315eab53362e9df228cd9d20c2a6b7f27c61c2dbfb9d985e` | `cf06a9fae37251ea8f0e9d08b6290753ea7dacec30880cb0d6111e232fd49380` |
| Pair suffix | `0a693db38fba6652dbb7ca745ab2b6705fdc94cb1ade6f2ba4a9b3c0db4c9cea` | `56310da171cfc866fa5dbba5f1f252c7852c31ff8406b4ed2666f4efdc0ee542` |
| Joint parent | `09635a8f4e94ebf07bae23b824d55da4ad9153a8d1391b71f3a0b24a52b95d77` | `698d404c3b40beeee73a1dbef0aab8b7195a75a2d5c3bcc4b2a34039810da07b` |
| First guard suffix | `585f79b930ed38ea38b64b216f9830c9b62b83c649b06666269be9aa403141fd` | `13d5329f1762be4b055908930ac3856a335e65a662aa3d613d1477365906a334` |
| Full module | `9fec95bb0a3510f2e1f28148c874e2da605426bad7664620e1a80327138756ae` | `a016be717fb97866f06d3fbf79be28737fe6936255d83372243c456d43aa7d42` |
