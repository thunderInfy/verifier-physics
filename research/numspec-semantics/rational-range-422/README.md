# Compact dyadic verdicts at 422 bits

**For any rational guard $c$, the 422-bit and exact checks agree on every
compact dyadic witness if and only if $c<J$.** Write $B=2^{106}$,
$U=2^{-109}$, $E=(16B+11)U/5$, $J=E+3U$ and $q=2^{-323}$.
In [the definitions](../rational-first-428/First428.lean#L3),
`first428E` is $E$ and `first428Step` is $3U$.

[Agreement at 422](Range422Agreement.lean#L3) combines with the
[423-bit bound](../rational-range-423/Range423Agreement.lean#L28) to give
[agreement at every $p\ge422$](Range422Agreement.lean#L27) below $J$.
Thus 422 belongs to [the cutoff set](../rational-first-428/First428.lean#L26)
exactly when $c<J$, since a cutoff must work at its own precision too.
Below $J$ this gives an upper bound on both minima. The
[405-bit result](../rational-range-405/README.md) determines the least
agreeing positive precision on part of that range. At $J$
[both minima are 423](../rational-range-423/Range423Agreement.lean#L39).
Verdict agreement implies neither exact endpoint values nor general
monotonicity in precision.

## What counts as a drop

A [compact dyadic witness](../rational-dyadic-exact/DyadicExact.lean#L12)
consists of a step $\lambda$ and two triples $u,v$. Reduced denominators
are powers of two. The denominator and absolute numerator are each below
$10^{33}$ for the step and $10^{32}$ for each
[state coordinate](../rational-compact/Compact.lean#L4).

The [exact check](../Checker.lean#L68) and
[rounded check](../rational-operation-rounding/OperationRounding.lean#L40) return false unless $\lambda>0$,
$u\le v$ coordinatewise and $\lambda|x|\le c$ for all six coordinates.
These tests stay exact. With [local flux](../Checker.lean#L112)
$f(x,y)=(x^2+y^2)/4-\max(|x|,|y|)(y-x)/2$, the
[update](../Checker.lean#L50) is $H(a,b,d)=b-\lambda(f(b,d)-f(a,b))$.
[The rounded update](../rational-operation-rounding/OperationRounding.lean#L35)
uses [binary rounding](../rational-operation-rounding/OperationRounding.lean#L16)
after each arithmetic operation, nearest with ties to even, $p$ significand
bits and unbounded exponents.

Take **upper minus lower**. Let $G=(H(v)-H(u))/q$ and $Z$ be the
corresponding gap between rounded updates in the same units. Once admitted,
the checks return true for $G<0$ and $Z<0$ respectively. Equality gives false.

## Two pairs at the boundary

For [`tExA`](../rational-three-exclusions/ThreeExclusions.lean#L7) and
[`tExB`](../rational-three-exclusions/ThreeExclusions.lean#L8),
put $S=(16B+11)/15$, $\lambda=3U$, $u=(X/B,S,d-S)$ and
$v=((X+5)/B,S+1,d-S)$. Both enter the box at $\lambda(S+1)=J$.

| Pair | $X$ | $d$ | $G$ | $Z$ at 422 | $Z$ at 423 |
| --- | --- | --- | --- | --- | --- |
| A | $-(2B+16)/3$ | 1 | $-85$ | $0$ | $-64$ |
| B | $(B-31)/3$ | 0 | $-235$ | $-256$ | $-256$ |

At 422 bits only A’s upper update and B’s lower update change. Measure
face errors in units of $2^{-214}$. The left sum of squares
rounds down by 4, lowering the left flux by 1 after division by four.
Subtracting that flux adds 1 to the right-minus-left difference.
Rounding the difference subtracts 8, leaving $1-8=-7$.
Multiplying by $3U$ gives a correction error of $-21q$.

* In A the correction lands halfway between two representable values.
  Rounding to even subtracts another $64q$. Subtracting the correction
  raises the upper update by $85q$, giving $Z=-85+85=0$.
* In B the product is exact on its rounded input. The lower update rises
  by $21q$, giving $Z=-235-21=-256$.

Final subtractions are exact. A’s equal outputs hide a genuine drop,
so [agreement fails for every $c\ge J$](../rational-three-exclusions/ThreeExclusions.lean#L56).
B still reports the drop. At 423 bits A’s upper and B’s lower flux differences
round at midpoints, again leaving $-7$. Both products are exact on those inputs.
A gives $Z=-85+21=-64$ and B keeps $Z=-256$.

**Diagnostic.** Reversing just A’s 422-bit midpoint decision gives
$Z=-128$ and restores the true verdict.

## Why no disagreement fits below $J$

**Suppose the verdicts differ.** [Normalization](../rational-range-423/Range423Normalize.lean#L213)
rules out equal centers and steps at most $2U$. Rounding changed at least one update.
[Localization](../rational-range-424/Range424Localize.lean#L147) gives
$\lambda=kU$, $3\le k\le409$, and a coordinate of magnitude below 10.
At $k\ge410$ the box forces all magnitudes below $2^{99}$,
making the updates exact. The
[initial error bound](../rational-range-424/Range424Error.lean#L23) limits
the absolute exact gap to $2^{-299}$. [Freezing the neighbors](../rational-range-423/Range423Geometry.lean#L189)
forces both centers to have the same sign. For negative centers,
[reflect](../rational-range-424/Range424Error.lean#L40) by $\rho(a,b,d)=(-d,-b,-a)$
and take $(\rho(v),\rho(u))$. Negation and the swap preserve both signed gaps.

**Locate the large fields.** [Ordered motion](../rational-range-423/Range423Motion.lean#L186)
puts the centers near $J/\lambda$ and the far neighbors near $-J/\lambda$.
Compactness forces a [mesh](../rational-range-423/Range423Mesh.lean#L89)
of spacing $1/M$ with $M$ a power of two at most 128. Set $P=B/M$.
[The coordinates](../rational-range-423/Range423Data.lean#L144) in mesh
units are $j-h,j$ for the centers and $i-j+h,i-j+h+m$ for the far
neighbors, with $h>0$ and $i,m\ge0$. The small neighbor goes from
$X/B$ to $(X+n)/B$, $n\ge0$. On the left ($e=-1$) it forces $m=0$.
On the right ($e=1$) the far neighbor may move. Since $\lambda j/M\le c<J$,
$\beta=5kj-16MB<26M$. Both boundary pairs have $\beta=26M$.

**Force cancellation.** The [far flux is exact](../rational-range-423/Range423Faces.lean#L9).
[Bounding the other face](../rational-range-423/Range423Faces.lean#L152)
and [the remaining operations](../rational-range-423/Range423Relative.lean#L66)
limits each update error to $320q$. A disagreement in either direction
therefore requires an [integer gap](../rational-range-423/Range423Gap.lean#L134)
$|G|\le640$. Let $A$ be the coefficient of $P^2$ in the expansion of
$5G$ and $T=A+eh(2\beta-5kh)$. The [motion bounds](../rational-range-423/Range423Cancel.lean#L5)
give $h\le1152$ and $n<16384$. Now $5h^2G-n^2T$ is
[smaller than $2^{62}$ in magnitude](../rational-range-423/Range423Cancel.lean#L48)
and divisible by $hP-en>2^{98}$. Both the difference and its
[integer quotient](../rational-range-423/Range423Cancel.lean#L158) vanish.

$$
n^2T=5h^2G,\qquad A(hP+en)+2nh\beta+10kh^2X=0.
$$

[Reducing the second modulo five](../rational-range-423/Range423Cancel.lean#L80) leaves
$32e(Mn)^2\equiv0$, so $5\mid n$. If $n=0$, only the small neighbor is necessarily fixed. Cancellation gives $G=0$ and $2^{76}\mid X$.
Since $2^{99}\mid P$, all six numerators on the
$1/B$ grid are multiples of 16. [Alignment](../rational-range-423/Range423Aligned.lean#L3)
makes both updates exact, so [disagreement requires $n>0$](../rational-range-423/Range423Positive.lean#L52).

**Exclude positive motion.** [The integer exclusion](Range422Exclude.lean#L120)
uses the first identity to obtain $T\le zh^2$ with
$z=32$ for $n\ge10$ but only $z=128$ for $n=5$.
Dropping nonnegative terms gives $A\ge-10h\beta+30kh^2+32M^2n$, hence

$$
32M^2n\le (10-2e)\beta h-((30-5e)k-z)h^2.
$$

For $n\ge10$, or $n=5$ with $k\ge6$, [completing the square](Range422Exclude.lean#L76)
puts the right side strictly below the left using
[the guard and the residue of $\beta$ modulo $5k$](Range422Exclude.lean#L97).

For $n=5,k\le5$ the coefficient $(30-5e)k-128$ can be nonpositive.
Here $M=1$, and one of $X,X+5$ is odd, so compactness gives
$|X|\le10^{32}+5$. Put $D=hB+5e$. Then $2D+X>0$.
The [residue bound](Range422Exclude.lean#L3) gives $\beta\le b$ with
$0\le b$ and $b^2\le64k$. [Combining the $\beta$ terms](Range422Exclude.lean#L35)
before applying this bound gives a positive lower bound for the second
identity’s left side, since $10kh^2-10bh+160\ge0$.

$$
(10kh^2-10bh+160)D+10hb+10kh^2(2D+X)>0.
$$

This contradiction [rules out disagreement](Range422Reject.lean#L3).
No candidates remain for the [423-bit finite table](../rational-range-423/Range423Finite.lean#L57).

## Why 406 bits gives a false drop

In this section write $r=3U$ and [$S_{406}=\mathtt{spurious406Guard}$](Range406Spurious.lean#L3)
$=E+9U/4=E+3r/4$. For $c\ge S_{406}$ the rounded checker reports no drop at
405 bits, a drop at 406, then no drop at 407 on the following pair.
It always asks whether the upper output minus the lower output is strictly
negative. The exact gap is positive, $98960q$, where $q=2^{-323}$.

The [compact dyadic pair `spurious406`](Range406Spurious.lean#L5-L15) uses $\lambda=31U$ and $D=33498689409902113732454815027223$.

$$
\begin{aligned}
u&=(-D/4,\ D/4,\ -11020381831016381409785855285449/2^{101}),\\
v&=(-D/4,\ D/4+1,\ -88163054648131051278286842283587/2^{104}).
\end{aligned}
$$

Both checkers require $\lambda>0$, $u\le v$ coordinatewise and $\lambda |x|\le c$ for every coordinate. The largest scaled magnitudes are $S_{406}-31U$ for $u$ and $S_{406}$ for $v$. The upper center therefore sets the exact admission threshold.

For $(a,b,d)$ let $f_p$ be `evalRounded` for `Paper.localFlux`. Compute $\Delta_p=\mathrm{RN}_p(f_p(b,d)-f_p(a,b))$. To see what correction rounding does, first form $b-\lambda\Delta_p$. Then compare it with `HRounded`, which rounds $\lambda\Delta_p$ before subtracting and rounds the result again. Subtract the common 405-bit output from each endpoint and measure everything in units of $8192q$. Pairs list lower first.

| Bits | Before correction rounding | Correction spacing | Final outputs |
| --- | --- | --- | --- |
| 405 | (56, −36) | 128 | (0, 0) |
| 406 | (−6, −36) | 64 | (0, −64) |
| 407 | (−6, −5) | 32 | (0, 0) |

Why does the more negative intermediate gap (−92 versus −30) give equal outputs? Each endpoint rounds separately. All six corrections lie in $[2^{101},2^{102})$, so their spacing is $2^{102-p}$. The centers and reference output align with all three grids. At 405 both offsets lie within 64 of zero. At 406 the half-step shrinks to 32, so −36 rounds to −64, a gap of $-524288q$. At 407 both offsets lie within 16. No correction hits a midpoint in these rows, and the final subtraction is exact.

At 406 the right face of $v$, next to the small state, hits a midpoint. Rounding to even selects the higher neighbor. As a diagnostic only, choosing the other neighbor lowers that face by $2^{-200}$. The upper offset rises by $\lambda 2^{-200}/(8192q)=62$ to 26, giving equal outputs.

For $c\ge S_{406}$, [`spurious406_gaps`, `spurious406_verdicts` and `compactDyadic_406_cutoff`](Range406Spurious.lean) imply that every universal compact dyadic cutoff is at least 407. For this pair, [`spurious406_tail` and `spurious406_least_cutoff`](Range406Tail.lean#L52) prove agreement at every precision from 407 onward. The failure at 406 makes 407 its least tail cutoff. The upper endpoint is still inexact at 420 (gap $98944q$). Both endpoints are exact from 421 by [`spurious406_exact_tail`](Range406Tail.lean#L46).

Write $G_{405}=\mathtt{earlySpuriousGuard}=E-25U/4$ and
$T_{406}=S_{406}+2^{-215}$. For $c<T_{406}$, [405 bits suffice for every witness](../rational-range-405/README.md).
On $[G_{405},T_{406})$ the [least positive agreeing precision](../rational-range-405/Range405Least.lean#L3)
is 405. No rational guard has 406 as its least uniform cutoff.
Below $S_{406}$, any tail starting at 406 extends to 405. At or above
$S_{406}$, the pair rules out 406.

On $[S_{406},T_{406})$ the least uniform cutoff lies in $[407,422]$.
Whether 407 bits suffice for every witness in this cell remains open.
On $[T_{406},J)$ the least cutoff has the same bounds and the least agreeing
precision lies in $[405,422]$ excluding 406. The 405-bit theorem requires $c<T_{406}$.
A [separate deduction outside the replay](../rational-range-405/README.md#agreement-beyond-the-grid-cell)
shows that 405 is the least agreeing precision for $T_{406}\le c<S_{406}+2^{-133}$ as well.

## Strict offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory
of packages already built for the [pinned toolchain](../../../lean/lean-toolchain)
and [manifest](../../../lean/lake-manifest.json). Run

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
flock -x /tmp/numspec-boundary-E-launch.lock uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-range-422/replay.py
```

[The driver](replay.py#L309) calls the [423-bit replay](../rational-range-423/replay.py)
once. It checks the source and expected stdout of each [file stage](replay.py#L243)
and [cumulative prefix](replay.py#L271) by command counts, byte lengths
and SHA-256. The verifier runs `lean -j1 -DwarningAsError=true --stdin`
in `lean/` with a 10,800-second timeout and requires exit zero, empty
stderr and byte-exact stdout.

| Cumulative inventory | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| 423-bit parent | 2136 | 4877 | 10779267 | 242808 |
| Through Agreement | 2145 | 4877 | 10794395 | 243744 |
| Through Tail | 2160 | 4877 | 10804754 | 245195 |

The final SHA-256 digests are

* Source `b459b22d094b9130ebe2b08095d4eda37292b236ad6db5359f799f2ca4404fc9`
* Stdout `1447ab4fc871208fc98efc9f3968baf5f230fd4f848a913c35729571d6a34ca2`

The [five proof files](replay.py#L22) add 24 declarations, including 11
public theorems, two public definitions, eight private theorems and three
private definitions. Only `r406TailFits` uses `propext` alone.
`r422ExcludeResidue` uses `propext` and `Quot.sound`. The other 22
also use `Classical.choice`.

The parent stages supply the [localization and initial error estimates](../rational-range-424/README.md)
and the [shared geometry and cancellation proofs](../rational-range-423/README.md).
The [33 examples after Agreement](replay.py#L53) test cutoff membership,
guards on either side of $J$, equality and the two boundary pairs.
The [seven examples after Tail](replay.py#L157) check the fixed pair,
including the midpoint diagnostic, the admission threshold, exactness
from 421 and the distinction between its least cutoff and the universal
lower bound. These examples add no named declarations or evaluations.
