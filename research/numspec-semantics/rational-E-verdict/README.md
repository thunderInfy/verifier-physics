# Compact verdict agreement at the step-three boundary

For [compact dyadic witnesses](../rational-dyadic-exact/DyadicExact.lean),
[EVerdict.lean](EVerdict.lean) proves that the [rounded local Rusanov check](../rational-operation-rounding/OperationRounding.lean)
equals the [exact check](../Checker.lean) on two open intervals.
Write $S=\mathtt{first428Lower}=86538280975580460475508272153669$,
$r=\mathtt{first428Step}=3/2^{109}$ and $E=\mathtt{first428E}=rS$.

| Witness steps | Precision | Rational guard |
| --- | --- | --- |
| Only $r$ | $p\ge427$ | $c<E+r$ |
| All compact dyadic steps | $p\ge428$ | $c<E+r$ |
| All compact dyadic steps | $p\ge427$ | $c<E+2^{-110}$ |

All three statements include $E$. They concern the Boolean refutation
verdict. An update can change even when both checks report a drop.
Inputs and box comparisons stay exact. Arithmetic operations round to
nearest with ties to even and unbounded binary exponents. The [half-grid proof](../rational-79-verdict/README.md)
extends the third row to $c<E+r$. This includes both transitions.
The [simultaneous transition theorem](../rational-next-verdict/README.md)
includes $E+r$ and reaches $c<E+2r$ in the first two rows.
The [step-seven theorem](../rational-seven-next/README.md) also reaches $c<E+2r$
in the third row. The [step-three range proof](../rational-three-range-verdict/README.md)
extends the second row to $c<E+1027001r$. The [427-bit range theorem](../rational-57-verdict/README.md)
extends the first and third rows to the same interval.

The [424-bit theorem](../rational-range-424/README.md) gives agreement
for all steps at every $p\ge424$ throughout $c<E+1027001r$, so 427 is
never minimal there. On $[E+2r,E+1027001r)$ the least agreeing precision
and the least uniform cutoff are both 424.

## Public results

All declarations are in `NumSpec.Edge`. Write $F=rn$ for the
[first failure](../rational-first-428/README.md).

| Theorem | Conclusion |
| --- | --- |
| `compactDyadic_E_verdict` | The first row for any compact witness with `w.lam = first428Step` |
| `First428.next_lower` | Every `First428 n` satisfies $S+1\le n$ |
| `compactDyadic_428_beyond_E` | `compactDyadicAgrees p c` in the second row |
| `compactDyadic_427_beyond_E` | `compactDyadicAgrees p c` in the third row |
| `compactDyadic_427_at_E` | `compactDyadicAgrees p first428E` for $p\ge427$ |
| `compactDyadic_427_cutoff_beyond_E` | $427\in\mathtt{compactDyadicCutoffs}\ c$ for $c<E+2^{-110}$ |
| `compactDyadic_427_mem_beyond_E` | $427\in\mathtt{compactDyadicPrecisions}\ c$ on the same interval |
| `compactDyadic_427_bracket_beyond_E` | The least individual agreeing precision lies in $[235,427]$ for $\mathtt{compactMissB}\le c<E+2^{-110}$ |

The [235-bit lower bound](../rational-compact-miss/README.md) still
applies. The [asymmetric guard](../rational-asymmetric-miss/README.md)
is $A=E+2^{-109}$, so $E+2^{-110}<A<E+r<E+4/2^{109}<E+2r<E+5r/2<E+1027001r\le F$.
The [precision brackets](../rational-precision-brackets/README.md) give
$[405,427]$ at both $E$ and $A$, $[423,427]$ from $E+r$ and $[424,427]$
from $E+2r$ up to the strict limit $E+1027001r$. From there to $F$
(excluded) the bracket is $[424,428]$.
The [guide](../README.md#bounds-for-one-precision) gives the wider ranges.

## Why the verdict survives

Both checks require a positive step, two passing boxes, componentwise
order and a strict drop. A failed guard rejects both. With equal centers
[outer monotonicity](../rational-outer-order/README.md) rules out a drop
for both operations. Suppose the centers increase strictly at step $r$.
Every coordinate that passes below $E+r$ also passes at $E$.
Indeed, `first428_coord` with $m=S$ bounds its magnitude by $S$.
An integer is below $S+1$ in magnitude and a noninteger has magnitude
below $10^{32}/2$ by the compact numerator bound.

Put $B=2^{106}$ and $q=2^{-323}$. If the verdicts differ, some endpoint
changes. By [the arithmetic theorem](../rational-E-arithmetic/README.md)
each error is at most $32q$ and the changed endpoint has at least one
field of magnitude below $5/2$. Write $\Delta=H(v)-H(u)$. A disagreement
forces $|\Delta|\le64q$ by `threeLocGap`, including either type of tie.

1. Fix both neighbors at the changed endpoint. Outer monotonicity bounds
   the resulting signed center gap by $\Delta$. The small field could
   be a center. [The sign theorem](../rational-E-centers/README.md)
   forces both centers to be positive or both negative. For negative
   centers, swap the endpoints and send $(a,b,d)$ to $(-d,-b,-a)$.
   This preserves order, smallness and the exact signed gaps. The
   argument needs no reflection law for rounding.
2. With positive centers the fixed-neighbor result gives centers $S-i,S$
   and one of five deficit pairs. The fixed gap scaled by $2/r$ is at
   least $-6$, while $2\Delta/r\le128q/r<1$. This leaves at most seven
   for [neighbor motion](../rational-E-motion/README.md) at the other
   center. Freezing the lower neighbors charges motion at $S$.
   Freezing the upper neighbors charges it at $S-i$.
3. The small neighbor moves from $X/B$ to $(X+n')/B$ with
   $0\le n'\le6$ and both magnitudes at most four. The other moves
   from $k-S$ to $K-S$ with $i\le k\le K\le8$ and $2i+k\le6$.
   For a small left neighbor $K=k$. In both layouts the
   [integer certificate](../rational-E-certificate/README.md) gives
   $|\Delta|>64q$, a contradiction. The polynomial minimum of $665q$
   uses $|X/B|>4$, outside the allowed range. It gives no compact
   example or sharp margin.

The witness from `First428.witness` has step $r$ and fails at $F$.
If $F<E+r$ the first row rules out that failure. Thus $n\ge S+1$.
Now `First428.below` uses agreement at 428 before $F$ and the
[429-bit theorem](../rational-high-verdict/README.md) at higher
precisions. This reasoning assumes no monotonicity in precision.

## Other steps at 427 bits

The [earlier extension](../rational-427-extension/README.md) handles
small steps and equal centers. At indices $k\ge4$ a changed endpoint
in the $13/32$ box [restricts the index](../rational-427-wide-arithmetic/README.md)
to 5, 6, 7, 9 or 11. Step six is exact there. The
[step-eleven gap](../rational-427-eleven/README.md) exceeds both
errors combined. Only the three remaining cases need smaller boxes.

For step $k/2^{109}$, the last two columns give the offsets of the
products at $s$ and $s+h$ from $E$ in units of $2^{-109}$.

| $k$ | $s$ | $h$ | Last | Next |
| --- | --- | --- | --- | --- |
| 5 | $51922968585348276285304963292201$ | 1 | $-2$ | $3$ |
| 7 | $74175669407640394693292804703144/2$ | $1/2$ | $-3$ | $1/2$ |
| 9 | $57692187317053640317005514769112/2$ | $1/2$ | $-3$ | $3/2$ |

Below $E+2^{-110}$, `ext427_grid` bounds each magnitude by $s$.
The coordinate either lies on the indicated grid or has a larger
denominator and fits below $s-h$. Thus both boxes fit at the common
guard $E-2/2^{109}$ and `ext427_drop` applies there.

## Transition controls

[replay.py](replay.py) compares independent `Fraction` calculations
with Lean. Five evaluations check guard order and grid products
including the successors at 3, 5, 7 and 9. Another 34 check the
following pairs and their reflections. Each checks the two boxes
separately from the exact and rounded verdicts. Reflection exchanges
which box opens. All gaps below are upper minus lower in units of $q$.

At step three take $X=-32451855365842672678315602057626$ and

$$
u=(X/B,S-1,1-S),\qquad v=((X+1)/B,S,1-S).
$$

At $E-2^{-215}$ exactly one box fails, so both checks reject.
At $E$ both boxes pass and both checks report the drop in either
orientation. The gap is $X+1$ exactly and $X+2$ at 427 and 428 bits.
Only correction rounding changes the upper output by $+q$ or the
reflected lower output by $-q$. Replacing $X$ by $X+1$ increases
the exact gap by $6(B+1)$, giving a rise that rounding shortens by
$q$. At 429 and 430 bits both pairs have exact updates.

At step seven put $t=(3S+1/2)/7$ and $h=1/2$. Use centers $t-h,t$
and common right field $h-t$. The lower box passes at $E$ and the
upper first passes at $E+2^{-110}$. With both left fields $1/B$,
both outputs rise by $q$ at 427 bits, preserving the drop. With
left fields $X/B,(X+1)/B$ the exact gap is

$$
7(B+2)X-3B^2+14tB+7.
$$

At $X=-39405824372808959680811802498546$ this gives a drop.
The next integer gives an increase. At 427 bits rounding shortens each
gap by $q$ in magnitude. The reflected pairs have the same gaps. At 428 and
429 bits all these updates are exact. The [half-grid theorem](../rational-79-verdict/README.md)
establishes agreement at this guard for all compact dyadic witnesses.

## Offline replay

Run from the repository root with the pinned Lean toolchain and
prebuilt packages. Set `LEAN_PACKAGES` to their absolute package
directory if needed.

```sh
LEAN_PACKAGES="${LEAN_PACKAGES:-$PWD/lean/.lake/packages}"
export ELAN_TOOLCHAIN="$(cat lean/lean-toolchain)"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-E-verdict/replay.py
```

The driver runs the [extension](../rational-427-extension/replay.py)
once and takes the pinned [directions prefix](../rational-428-directions/replay.py)
from both streams. The [branch helper](../rational-three-localization/replay.py)
checks the cached dependency, loader restoration and a single call per
branch. [`checked_stage`](../rational-shared-precision/replay.py) compares
both streams of each branch with the common prefix plus its suffix.
Only the suffixes join the extension, in the order below. The verdict
stage also checks its own reconstruction. Each assembly checks distinct
reports and evaluations, byte counts and SHA-256 hashes.

All six helpers and eight public theorems have axiom reports using
only `propext`, `Classical.choice` and `Quot.sound`. The
[verifier](../rational-diagnosis/replay.py) runs a single Lean thread
with warnings as errors and a 3600 second timeout. Success requires
exit zero, empty stderr and byte-for-byte equality with expected stdout.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | --- | --- | --- | --- |
| Extension primary | 1318 | 2691 | 4985343 | 148392 |
| Directions prefix | 1294 | 2573 | 4698121 | 145229 |
| Arithmetic suffix | 3 | 44 | 140902 | 528 |
| Centers suffix | 9 | 31 | 35071 | 1098 |
| Motion suffix | 11 | 41 | 67239 | 1356 |
| Certificate suffix | 9 | 11 | 15179 | 843 |
| Combined prefix | 1350 | 2818 | 5243734 | 152217 |
| Verdict suffix | 14 | 39 | 96544 | 1646 |
| Full module | 1364 | 2857 | 5340278 | 153863 |

| Part | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Extension primary | `0ac5b418ecb90f80f94dd313b6ed43ef74ed1615af6d89932f445120e77b1348` | `74c6be7f2a3830d6de596d3df1385b63e6a510a192a98e1541c1ec154be3a5cd` |
| Directions prefix | `ff1c1301880f62a68dfb1cc03d738f02a83a7502f9435f658bfc6810a343eaa6` | `cd67216883435257e76060b7dacfb96a18cd364ed82b88e00bd586573978f9e7` |
| Arithmetic suffix | `251217394f1ecb150751e0d4078bf74ac757115a9c53f5a3d2d3456c37b28101` | `fe98a4d2e0bf7cfe121242a7c03fe31003fadf4e3b64cbeb81de1f4d2e7d38b5` |
| Centers suffix | `59a72a6314860cbd128788715279845c135775feef56260a98b5c5f4a6ffd65d` | `1a4713fb865dfd396f427e82a881967e9c67ee4e099153eb2ba5e2db99089a7d` |
| Motion suffix | `355c0357ae1b0f888f97befd4111b8831a81df4041bc800e80c72e93d7f897cd` | `3f3adaf2657ba77be2387c49e8f0a4997320a82d776327097845377cf86fc71d` |
| Certificate suffix | `a0275982b753dd0639e522d90e951d804eb1fe465a0e3c33e250732865af75f7` | `366901ae03826ea86d4cff3fca4388fdc03b53a4e7cdae9d8f6428dc9ffec3d9` |
| Combined prefix | `48898d2a238f14dcb3b24087efdb1a54fbb89a4305d71ebf96479a608d37eef5` | `5c38bf57d6023c5ef176ae02127cd39cca56318d188d47887d69047383d0ca29` |
| Verdict suffix | `29a4f6ddfcd338a896da6b82626f419d0b503ba475cada7d0072c972a27a5316` | `e8abef63801472713c483c67e08c39355d6677ca0faa3e40db3bcdf1f3a34911` |
| Full module | `270c4322067fc8e7037d3e7f083057c224b35303de0590c79f7df2839bf14dff` | `8295040420c71f38bcaf7a72e70686f708f4a2ad6b354897e12282b7634ebf4f` |
