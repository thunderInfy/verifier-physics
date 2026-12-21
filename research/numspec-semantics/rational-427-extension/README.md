# Compact dyadic verdict agreement below the step-three boundary

[Extension427.lean](Extension427.lean) proves that every precision
$p\ge427$ preserves the [exact local Rusanov verdict](../Checker.lean)
for every rational guard $c<E$ on [compact dyadic witnesses](../rational-dyadic-exact/DyadicExact.lean).
The [rounded checker](../rational-operation-rounding/OperationRounding.lean)
rounds each arithmetic operation to nearest with ties to even and
unbounded exponents. Both checkers require a positive step, two passing
boxes, coordinatewise order and a strict decrease in the update.

Write $T=2^{215}$ and use the [guide](../README.md#bounds-for-one-precision)
notation

$$
D=\mathtt{compactGuardNext}(2/5)=2/5+4/(5T),\qquad
E=\mathtt{first428E}=3\cdot86538280975580460475508272153669/2^{109}.
$$

We have $2/5<D<E<13/32$. The [guard grid study](../rational-guard-grid/README.md)
uses the same letter $D$ for the smaller successor of
`compactStateLimit`. Agreement at 427 bits now includes both successors.
This leaves the 214-bit question at the smaller successor open.

## Public results

All six declarations are in `NumSpec.Edge`.

| Theorem | Conclusion |
| --- | --- |
| `compactDyadic_427_below_first428E` | `compactDyadicAgrees p c` for $p\ge427$ and $c<E$ |
| `compactDyadic_427_at_next` | The same agreement at $D$ |
| `compactDyadic_427_cutoff_below_first428E` | $427\in\mathtt{compactDyadicCutoffs}\ c$ for $c<E$ |
| `compactDyadic_427_mem_below_first428E` | $427\in\mathtt{compactDyadicPrecisions}\ c$ for $c<E$ |
| `compactDyadic_427_bracket_below_first428E` | The least individual agreeing precision exists and lies in $[235,427]$ for $\mathtt{compactMissB}\le c<E$ |
| `compactDyadic_427_six_exact` | For $r=6/2^{109}$ every compact dyadic triple in the $13/32$ box has its exact update at 427 bits |

The [lower bound](../rational-compact-miss/README.md) concerns a single
agreeing precision. The upper bound also works at every higher precision
by a separate [theorem from 428 bits](../rational-first-428/README.md).
We assume no monotonicity in precision. The [step-three range proof](../rational-three-range-verdict/README.md)
places the [first missed drop at 428](../rational-428-directions/README.md)
at or above $E+3081003/2^{109}$. The [427-bit range theorem](../rational-57-verdict/README.md)
extends the agreement, cutoff, membership and bracket results to
$c<E+3081003/2^{109}$.

The [424-bit theorem](../rational-range-424/README.md) gives agreement
for every $p\ge424$ throughout $c<E+3081003/2^{109}$, so 427 is never
minimal there. On $[E+6/2^{109},E+3081003/2^{109})$ the least agreeing
precision and the least uniform cutoff are both 424.

## From a changed update to agreement

At 427 bits we follow the [earlier proof](../rational-427-verdict/README.md#agreement-from-427-bits)
for steps up to $2/2^{109}$ and for equal centers. In both cases the
common guards preclude a strict drop. Otherwise write $r=k/2^{109}$.
The compact step gives an integer $k\ge3$. At three the bound $c<E$
forces each field magnitude below `first428Lower`. An integer fits at
$m=\mathtt{first428Lower}-1$. A noninteger has magnitude below
$10^{32}/2\le m$ by the numerator bound. Thus both boxes still pass at
$2/5$ and `verdict427_drop` applies.

For $k\ge4$ widen both boxes to $13/32$. Two unchanged endpoints
preserve the comparison directly. Otherwise [wide arithmetic](../rational-427-wide-arithmetic/README.md)
gives a field of magnitude below $5/4$ at the changed endpoint and
restricts $k$ to $5,6,7,9,11$. It also bounds each endpoint error by
$2^{-300}$. Step six is exact by the argument below. At eleven the same
endpoint satisfies $|H|>2^{104}$, so the [distance argument](../rational-427-eleven/README.md)
gives $H(v)-H(u)\ge2^{-219}$.

For five, seven and nine use the original boxes. Write $h=1/q$,
$S=n/q$. The table gives the last grid points with $rS<E\le r(S+h)$.
The first and last rows also show the boundaries for the separate arguments.

| $k$ | $q$ | $n$ |
| --- | --- | --- |
| 3 | 1 | 86538280975580460475508272153668 |
| 5 | 1 | 51922968585348276285304963292201 |
| 7 | 2 | 74175669407640394693292804703144 |
| 9 | 2 | 57692187317053640317005514769112 |
| 11 | 4 | 94405397427905956882372660531275 |

For any $c<r(S+h)$ a passing field whose reduced denominator divides
$q$ has $q|x|$ integral and below $n+1$. Any larger dyadic denominator
is at least $2q$, giving $|x|<10^{32}/(2q)<S-h$. Thus every field
is at the top in magnitude or at least one mesh below it.
At five the extra integer leaves $2/r-(5S-3h+5/4)=31/20$.
Seven and nine retain the old tops. The [secant bounds](../rational-427-secant/README.md)
`sec427_sum` and `sec427_center` again give an increase of at least
$2^{-219}$. That exceeds both error bounds combined, so both verdicts
are false. At eleven the corresponding coefficient margin is $-51/44$,
which explains the need for the separate distance argument.

## Why step six is exact

Put $B=2^{106}$, $r=6/2^{109}=3/2^{108}$, $L=5/4$, $S=13B/24$.
Every magnitude is at most $S$ in the wider box. Suppose an update
changes. Localization gives a field of magnitude below $L$.
The two faces and their difference $\Delta$ are exact, with
$2^{214}\Delta$ integral. Hence $C=r\Delta$ and $H=b-C$ lie on the
$2^{-322}$ grid. The [difference bound](../rational-high-arithmetic/HighArithmetic.lean)
gives $|C|\le2rS^2=169B/384<B/2$.

For $b\le2$ we have $H\le2+2rS^2<B/2$. Otherwise one neighbor is small.
[Outer monotonicity](../rational-high-geometry/HighGeometry.lean) bounds
the update by $H(L,b,S)$ or $H(S,b,L)$. The local numerical flux obeys
$F(x,b)+F(b,x)=(x^2+b^2)/2$ by symmetry of the speed. Consequently

$$
H(S,b,L)-H(L,b,S)=r(S^2-L^2)/2\ge0.
$$

Since $0\le b\le S$, $L<2<S$ and $r(4S+2)\le2$, `highGeom_center`
bounds the larger expression by $H(S,S,L)=S-r(S-L)^2/4$.
Its margin below $B/2$ is $41B/3072-65/256+75/(256B)>0$.
The reflected triple $(-d,-b,-a)$ gives the lower bound by negating $H$.
At scale 322 both magnitudes now fit the inclusive $2^{105}$ limit.
[Exact rounding](../rational-427-arithmetic/Arithmetic427.lean) fixes
the correction first and the subtraction second, contradicting a change.
The envelope $S$ has reduced denominator three. The signed compact tests
use $\lfloor2S\rfloor/2$ instead.

## Independent controls

[replay.py](replay.py) compares 57 Lean evaluations with exact Python
`Fraction` calculations, including [operation traces](../rational-operation-rounding/replay.py)
and [guard and verdict checks](../rational-state-classification/replay.py).
It tests the grid tops, predecessors, successors and finer denominators,
each small-field position and its signed reflection at six, a box failure
and a nondyadic envelope. It isolates failed positivity and order.
At $D$ the upper box opens and both verdicts become true on a genuine
drop. At $E$ a step-three upper box opens and both checks stay false
on the chosen pair. A newly reachable box alone proves no disagreement.

At eleven take $s$ from the last row, $h=1/4$, $e=1/B$, $q=2^{-323}$,
$G=rs=2/5+29/(20\cdot2^{109})$. Then $D<G<E$.
For $v=(s,s,e)$ we have $H(v)=s-r(s-e)^2/4$ between $B/4$ and $B/2$,
with $H(v)/q\equiv1\pmod4$. Only final subtractions change.
The table gives signed 427-bit errors in units of $q$. Reflection
reverses each triple, negates it and exchanges the endpoints.

| Lower triple | Exact increase | Errors | Reflected errors | Boxes failing at $G-1/T$ |
| --- | --- | --- | --- | --- |
| $(s,s-h,e)$ | $h(1-r(3s-h-e)/2)$ | $(-1,-1)$ | $(1,1)$ | Both in either orientation |
| $(s-h,s-h,0)$ | $h-r(h(2s-h)-2se+e^2)/4$ | $(0,-1)$ | $(1,0)$ | Upper only, lower only after reflection |

The first gap stays fixed and the second shrinks by $q$. The second
lower triple fits at $2/5$. At 428 bits all four pairs have zero errors.
Both exact and rounded increases exceed $3/32$. At $G$ all guards pass.
Both checks remain false below and at $G$ in each case.

## Offline replay

Use the [pinned toolchain](../../../lean/lean-toolchain) and
[locked packages](../../../lean/lake-manifest.json) with absolute
prebuilt library directories on `LEAN_PATH`. Run from the repository root.

```sh
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-427-extension/replay.py
```

The [directions driver](../rational-428-directions/replay.py) runs once.
Its first 4323123 source bytes and 139459 expected stdout bytes give
the [verdict parent](../rational-427-verdict/replay.py). The
[branch helper](../rational-three-localization/replay.py) injects that
cached pair into each sibling, checks one parent call per sibling and
checks loader restoration. Each sibling verifies its full replay and
`checked_stage` recovers only its suffix. Append wide arithmetic,
then eleven, then this extension. The single module retains access
to the private proofs.

| Stream pair | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Verdict prefix | 1244 | 2388 | 4323123 | 139459 |
| Directions | 1294 | 2573 | 4698121 | 145229 |
| Wide arithmetic suffix | 7 | 40 | 109482 | 952 |
| Eleven suffix | 5 | 21 | 49029 | 647 |
| Joint input | 1306 | 2634 | 4856632 | 146828 |
| Extension suffix | 12 | 57 | 128711 | 1564 |
| Full module | 1318 | 2691 | 4985343 | 148392 |

The driver checks distinct command inventories, byte counts and SHA256
digests for both streams. The [verifier](../rational-diagnosis/replay.py)
runs `lean -j1 -DwarningAsError=true --stdin` with a 3600-second timeout
and requires exit zero, empty stderr and byte-exact stdout. The six
private and six public results each report only `propext`,
`Classical.choice` and `Quot.sound`. The evaluations test the formulas
and the replay pipeline. None supplies a proof premise.

| Stream pair | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Verdict prefix | `2f441083a49f7a26cc7b692ca7630916708a168460fc37ea88f5dba168fb4d3c` | `49c98a965086ec072532bcccfbf5fc46004e30dac7a6eab422c97713f16708bb` |
| Directions | `ff1c1301880f62a68dfb1cc03d738f02a83a7502f9435f658bfc6810a343eaa6` | `cd67216883435257e76060b7dacfb96a18cd364ed82b88e00bd586573978f9e7` |
| Wide arithmetic suffix | `2c14698c3f2a06b8880b16a8ddfcaaa19130570fe00075e83c397bb8494f048b` | `07e717833aba6f8f35fe641e2a118cff98311034d4bf33b9c4feca01316d188d` |
| Eleven suffix | `478f9212228681ce073c676544a110422ff0cac7bb710a5d4b004ad218cf7133` | `d1fe57e4de6761f56775879aac11929bc8a8691d05883eabe0a78de554a71062` |
| Joint input | `4856cbeac4293d0894c11e15313e7bf25bd4ff760a473a3bfe42f1c970e2542b` | `e92df47fbb148f84fe3325da0d31b6dfeb18c7f9ba0cbf697b0fad1433cac1c8` |
| Extension suffix | `5d28c366634b4d6c4a8eb949a80a1f513e899be309abf984d95a314fa2ed265a` | `648a87fda22b760935651f6004e8fcd8e551ac213643c85a155d8ddffa903f34` |
| Full module | `0ac5b418ecb90f80f94dd313b6ed43ef74ed1615af6d89932f445120e77b1348` | `74c6be7f2a3830d6de596d3df1385b63e6a510a192a98e1541c1ec154be3a5cd` |
