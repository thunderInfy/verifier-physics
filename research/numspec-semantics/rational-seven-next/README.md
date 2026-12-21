# Compact dyadic agreement through the next step-seven product

[SevenNext.lean](SevenNext.lean) proves that the local Rusanov checks
agree for **every precision $p\ge427$ and rational guard $c<E+6U$**.
Here $U=2^{-109}$, $S=\mathtt{first428Lower}=86538280975580460475508272153669$
and $E=\mathtt{first428E}=3US$. The interval includes the new product
at step $r=7U$.

$$
T=37087834703820197346646402351573,\qquad
rT=E+4U,\qquad r(T+1/2)=E+15U/2.
$$

## Statements and assumptions

A [compact dyadic witness](../rational-dyadic-exact/DyadicExact.lean)
has power-of-two reduced denominators. The numerator magnitude and
denominator are both strictly below $10^{33}$ for the step and $10^{32}$
for each of the six state fields. The [exact](../Checker.lean) and
[rounded](../rational-operation-rounding/OperationRounding.lean) checks
both require a positive step, two closed boxes, componentwise order
and a strict drop. Inputs and box tests stay exact. Arithmetic in the
rounded update uses nearest rounding with ties to even and unbounded
binary exponents. A tie in the outputs rejects.

These theorems are in `NumSpec.Edge`. Except for the specialization at
$E+4U$, each assumes $c<E+6U$.

| Theorem | Conclusion |
| --- | --- |
| `compactDyadic_427_through_seven_next` | `compactDyadicAgrees p c` for every $p\ge427$ |
| `compactDyadic_427_at_seven_next` | Agreement at $E+4U$ for every $p\ge427$ |
| `compactDyadic_427_seven_next_cutoff` | $427\in\mathtt{compactDyadicCutoffs}\ c$ |
| `compactDyadic_427_seven_next_mem` | $427\in\mathtt{compactDyadicPrecisions}\ c$ |
| `compactDyadic_427_seven_next_bracket` | A least agreeing precision exists in $[235,427]$ if $\mathtt{compactMissB}\le c$ |
| `compactDyadic_427_seven_next_asym_bracket` | It lies in $[320,427]$ if $\mathtt{asymmetricGuard}\le c$ |

Membership bounds the existing least element from above. The lower
bounds come from the [compact miss](../rational-compact-miss/README.md)
and [asymmetric miss](../rational-asymmetric-miss/README.md). We use
no monotonicity in precision. Agreement allows nonzero rounding errors.
The [427-bit range theorem](../rational-57-verdict/README.md)
includes $E+6U$ and extends all-step agreement from 427 bits to $c<E+3081003U$.
On the added interval $E+6U\le c<E+3081003U$, the [least individual
precision and least uniform cutoff](../rational-range-424/Range424Corollaries.lean#L21)
are both 424.
The [step-three range proof](../rational-three-range-verdict/README.md) raises the lower bound on the
[first failing index at 428](../rational-first-428/README.md) to $S+1027001$.
It gives agreement for all $p\ge428$ and $c<E+3081003U$.

## Reduction to seven

The [preceding verdict proof](../rational-next-verdict/README.md)
covers all steps at $p\ge428$ and step three at $p\ge427$ on this
interval. At 427 bits, positive steps at most $2U$ fit the one-third
box and both checks reject. [Outer monotonicity](../rational-outer-order/README.md)
handles equal centers. Otherwise the centers increase strictly and
the remaining steps are at least $4U$.

Widen the boxes to $13/32$. The [wide error estimates](../rational-427-wide-arithmetic/README.md)
and `threeLocGap` force $|\Delta|\le2^{-299}$ for any disagreement,
where $\Delta=H_r(v)-H_r(u)$. Some endpoint must have changed under
rounding. It has a field of magnitude below $5/4$ and step index
5, 6, 7, 9 or 11. [Six is exact](../rational-427-extension/README.md#why-step-six-is-exact).
[Eleven](../rational-427-eleven/README.md) has gap at least $2^{-219}$.

The last two columns give offsets from $E$ in units of $U$.

| Step index | Largest magnitude | Mesh | Current | Successor |
| --- | --- | --- | --- | --- |
| 3 | $S+1$ | 1 | 3 | 6 |
| 5 | $51922968585348276285304963292202$ | 1 | 3 | 8 |
| 7 | $T$ | $1/2$ | 4 | $15/2$ |
| 9 | $57692187317053640317005514769113/2$ | $1/2$ | $3/2$ | 6 |

For five and nine, [`ext427_grid`](../rational-427-extension/Extension427.lean)
puts both boxes inside $E+3U$. Apply `nextVerdictWide` there. For seven
the same lemma with denominator two and numerator $2T$ bounds all six
magnitudes by $T$.

## Centers

Fix the neighbors at the changed endpoint. Let $s<t$ be the centers,
$h=t-s$, $g$ the resulting signed gap and $W=2g/r$. Outer monotonicity
gives $g\le\Delta$. Write $D=5T-2/r=31/7$ and $\varepsilon=2/(r2^{299})$.
Since $h>10^{-32}$ and $D+10^{32}\varepsilon<9/2$, the two increments
of $G(b,z)=\max(|b|,|z|)(b-z)$ sum to more than $h(5T-9/2)$.

The [secant estimate](../rational-427-secant/README.md) forces a small
neighbor $|x|<5/4$ and $\min(|s|,|t|)>T-23/8$. Crossing zero would give
$|(s+t)/2|\le3/2$ and hence $5T-9/2<4T+3$, impossible. For negative
centers exchange endpoints and map $(a,b,d)$ to $(-d,-b,-a)$.
This preserves both signed exact gaps. The proof needs no reflection
property of rounded arithmetic.

For positive centers, $h<3$. The other neighbor $y$ satisfies
$3Th-(G(t,y)-G(s,y))<6h$. Apply [`center214_neighbor`](../rational-center-geometry/CenterGeometry.lean)
with $L=3h$. The checked bound $T>31\cdot10^{30}$ gives
$L<9<T^2/10^{62}$ and $3<T/10^{29}$. Thus $y<-99T/100$ and $|y|\le s$.
The [half-grid and increment lemmas](../rational-79-centers/Centers79.lean)
give $s=T-m/2$, $t=T-u/2$, $y=j/2-T$ with $0\le u<m\le j$ and
$2(m+u)+j\le11$. The 23 triples have $j\le9$ and five center pairs
$(1,0),(2,0),(2,1),(3,0),(3,1)$. Using $x>-5/4$ and $j\ge m$ gives

$$
W=\frac{m-u}{2}(m+u+j/2+x-D)>-75/28.
$$

The tightest lower estimate occurs at $(m,u,j)=(2,0,2)$.

## Neighbor motion

At the opposite center $T-3/2\le b\le T$, the scaled cost
$2(\Delta-g)/r$ is at most $11/4$. Each neighbor subinterval obeys
this bound by monotonicity. Put $B=2^{106}$. Moving the small neighbor
by $7/B$ would cost at least $7(b-2)/B>11/4$. Its endpoints therefore
have the form $X/B,(X+n)/B$ with $X$ integral and $0\le n\le6$.

The lower far field is at most $9/2-T$. Reaching $11/2-T$ costs at
least $7/2$. Both magnitudes exceed $10^{32}/4$, so their doubled
values are integral. Write them as fields $k/2-T,K/2-T$ with
$k\le K\le10$. If the lower field was fixed then $k=j\ge m$.
Otherwise $b=s$ and crossing the exterior half-step ending at $-s$
exceeds the budget, again giving $k\ge m$. On the right the first
interior half-step would cost at least $b/2$, forcing $K=k$.
The left far field can move.

## Integer certificate

Use [`grid79CertUpdate`](../rational-79-certificate/Certificate79.lean)
in units of $q=2^{-323}$, with step numerator seven, scaled cap $BT$
and $e=-1$ for small left or $+1$ for small right. Both speeds equal
the center. Subtracting the lower update at $(m,k,X)$ from the upper
at $(u,K,X+n)$ gives $C+LX$, where $C$ is the difference at $X=0$ and
$L=7((m-u)B-2en)$.

The kernel checks all five center pairs, $m\le k\le K\le10$,
$0\le n\le6$ and $K=k$ for small left. Both $C\bmod L$ and
$L-(C\bmod L)$ exceed $2^{24}$ on every row. The prior integer
distance lemma extends this to every integral $X$. Thus
$|\Delta|>2^{24}q=2^{-299}$, contradicting the necessary bound.

## Independent diagnostics

[replay.py](replay.py) computes the two integers bracketing $-C/L$
on each row and compares both updates with direct `Fraction` flux
using the maximum speed separately at each interface. All 3,654
comparisons test the signed gap as well.

| Small side | Rows | Minimum absolute gap in units of $q$ | Minimizing row $(m,u,k,K,n)$ |
| --- | --- | --- | --- |
| Left | 308 | 59495068170711566576911937105896 | $(3,0,4,4,4)$ |
| Right | 1519 | 8112963841460668169578900514429 | $(3,0,5,6,1)$ |

Both minima are positive signed gaps on the enlarged grid. Both pairs
fail compactness and the small-field condition. Requiring compactness,
a magnitude below $5/4$ and first admission at $E+4U$ leaves 252 pairs.
Including reversed reflections gives 504 comparisons at 427 bits.
There are 136 with at least one inexact output and zero verdict changes.

The Lean controls check the four product grids and 49 ordered
comparisons. They compare exact and rounded updates, errors, signed
gaps, field limits, box admission and both actual Boolean checks.
They probe one $2^{-215}$ cell below admission, admission itself,
$E+4U$ and its preceding cell, and the last cell before $E+6U$.
Reversed order and identical endpoints must reject.

Of the 49 comparisons, 34 have compact fields and an admission guard
in the theorem's range. Of the 26 at 427 bits, 14 give a strict
drop at admission and eight have an inexact update. At 428 bits,
four of the eight comparisons give a strict drop and all updates are exact.
The other 15 comparisons include 14 noncompact pairs and one compact
pair whose admission guard exceeds the bound.

* Both root neighbors and their reflections are compact for
  $(2,0,2,2,5)$ and $(2,1,2,2,0)$ on both sides. The latter row
  enters before the new product.
* The compact moving rows $(1,0,1,1,2)$ on the left and $(1,0,1,2,2)$
  on the right run at both 427 and 428 bits. The second moves both
  neighbors.
* Both neighbors of the minimizing rows and of $(3,1,10,10,6)$ on
  both sides test the enlarged grid outside the small-field condition.
  Only the negative-gap neighbor of the left minimum is compact among
  these samples, together with its reflection.
* A compact step-seven successor pair needs $E+15U/2$ and lies
  outside the guard interval. The step-three and step-nine successors
  first enter at the excluded endpoint itself.

## Offline replay and trust

Use the [pinned toolchain](../../../lean/lean-toolchain) and prebuilt
packages. From the repository root set `LEAN_PACKAGES` to the absolute
packages directory and run

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-seven-next/replay.py
```

The driver invokes the [single parent](../rational-next-verdict/replay.py)
once and appends the new stage to both streams. It checks unique commands,
counts, sizes and SHA-256 digests. [`checked_stage`](../rational-shared-precision/replay.py)
independently reconstructs the suffix. The inherited
[verifier](../rational-diagnosis/replay.py) runs the concatenated module
with `lean -j1 -DwarningAsError=true --stdin` and a 5,400-second timeout.
Success requires exit zero, empty stderr and byte-identical stdout.
The kernel checks the proofs. The 27 private and six public reports
use only subsets of `propext`, `Classical.choice` and `Quot.sound`.
The executable tests supply no proof premises.

| Stream | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | --- | --- | --- | --- |
| Parent | 1486 | 3493 | 6883645 | 171295 |
| Suffix | 33 | 53 | 200381 | 3749 |
| Full | 1519 | 3546 | 7084026 | 175044 |

| Stream | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Parent | `a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a` | `47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a` |
| Suffix | `a9f281721b03fbc67137b157d602cf689c55fb699cbed075bcb26c60ca60426b` | `53ead6aa54b5e14b0cbcec9bfcc4bd9524ed6d27d70e61c7b092c42baa471830` |
| Full | `0d3d2ff14ec7b158ea579276deb36e122e8bc8783219817611c3889e58532ed8` | `6d079c0e64540b3692d3a35251852e30b63b9d8040df2b0505db08229d8cbcac` |
