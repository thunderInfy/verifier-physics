# When do compact Burgers verdicts agree?

1. What is the first positive precision $a$ at which every compact dyadic witness gives
   the exact verdict?
2. What is the first positive precision $b$ from which all precisions agree?

Fix a rational guard $c$. Write $A_p(c)$ for
[agreement](../rational-first-428/First428.lean#L22) of the rounded and exact
Boolean checks on every compact dyadic witness at precision $p$. Put
$U=2^{-109}$, $B=2^{106}$ and [$E=(16B+11)U/5$](../rational-first-428/First428.lean#L6).
Write $G_{405}=E-25U/4$ for [`earlySpuriousGuard`](../rational-early-spurious/EarlySpurious.lean#L3)
and $S_{406}=E+9U/4$ for [`spurious406Guard`](../rational-range-422/Range406Spurious.lean#L3).
The next grid point is $T_{406}=S_{406}+2^{-215}$.
The 405-bit agreement theorems cover $c<T_{406}$. A
[separate deduction](#agreement-beyond-the-grid-cell) extends agreement beyond this cell.

1. For every $c<T_{406}$, $A_{405}(c)$ holds. For $G_{405}\le c<T_{406}$,
   the [least positive agreeing precision](../rational-compact-miss/CompactMiss.lean#L68)
   is **$a=405$**. Below $G_{405}$, 405 still works and smaller precisions
   may work too.
2. The [least uniform cutoff](../rational-first-428/First428.lean#L26) is the
   smallest positive integer $b$ such that $A_p(c)$ holds for every integer
   $p\ge b$. For $G_{405}\le c<S_{406}$, either $b=405$ or $407\le b\le422$.
   Throughout the grid cell $S_{406}\le c<T_{406}$, **$407\le b\le422$**.
   The exact value there remains open.

In that cell, fixing the precision at 405 bits preserves every verdict.
Allowing any precision from 405 upward would also allow 406 bits, where
the rounded check reports a [false drop on one pair](../rational-range-422/Range406Spurious.lean#L26).

**No rational guard has 406 as its least uniform cutoff.** If $c<S_{406}$,
agreement at every $p\ge406$ would extend to every $p\ge405$ because
$A_{405}(c)$ holds. If $c\ge S_{406}$, the pair fails at 406 and
[rules out every cutoff through 406](../rational-range-422/Range406Spurious.lean#L49).

## What the checks compare

A [compact dyadic witness](../rational-dyadic-exact/DyadicExact.lean#L12) has a step
$\lambda$ and triples $u,v$. In lowest terms each denominator is a power of two. Both
denominator and absolute numerator are below $10^{33}$ for the step and $10^{32}$ for
each [state coordinate](../rational-compact/Compact.lean#L4). Both checks test
admission exactly. They return false unless $\lambda>0$, $u\le v$ coordinatewise and
$\lambda|x|\le c$ for all six coordinates.

The [local flux](../Checker.lean#L112) and [update](../Checker.lean#L50) are

$$
f(x,y)=\frac{x^2+y^2}{4}-\frac{\max(|x|,|y|)(y-x)}2,\qquad
H(a,b,d)=b-\lambda(f(b,d)-f(a,b)).
$$

After admission the [exact check](../Checker.lean#L68) reports a drop precisely when
the upper-minus-lower gap $H(v)-H(u)$ is negative. The
[rounded check](../rational-operation-rounding/OperationRounding.lean#L40) uses the
same strict test. Each arithmetic operation rounds to nearest with ties to even, $p$
binary significand bits and unbounded exponents. Equal outputs give false.

## One pair, three precisions

Measure gaps in units of $q=2^{-323}$. The
[fixed pair](../rational-range-422/Range406Spurious.lean#L5) has $\lambda=31U$ and
$D=33498689409902113732454815027223$.

$$
\begin{aligned}
u&=(-D/4,D/4,-11020381831016381409785855285449/2^{101}),\\
v&=(-D/4,D/4+1,-88163054648131051278286842283587/2^{104}).
\end{aligned}
$$

The upper center sets the largest product, $\lambda(D/4+1)=S_{406}$. For $c\ge S_{406}$ the
[gaps and verdicts](../rational-range-422/Range406Spurious.lean#L18) are

| Evaluation | Gap in units of $q$ | Drop? |
| --- | --- | --- |
| Exact | $98960$ | No |
| 405 | $0$ | No |
| 406 | $-524288$ | Yes |
| 407 | $0$ | No |

Each update
[rounds its own correction](../rational-operation-rounding/OperationRounding.lean#L35).
Write $\Delta_p=\mathrm{RN}_p(f_p(b,d)-f_p(a,b))$ where $f_p$ is the rounded flux.
Measure $b-\lambda\Delta_p$ from the common 405-bit output in units of $8192q$. Before
product rounding the offsets (lower, upper) at 405, 406 and 407 are $(56,-36)$,
$(-6,-36)$ and $(-6,-5)$ respectively. Product magnitudes in $[2^{101},2^{102})$ give
spacings $128,64,32$ in these units. The centers and reference output align on all
three grids. Both offsets round to zero at 405 and 407. At 406 the upper offset $-36$ crosses the
half-step of 32, giving $-64\cdot8192q=-524288q$ for the gap. The final subtractions
are exact.

For $c\ge S_{406}$ this pair's
[least cutoff is 407](../rational-range-422/Range406Tail.lean#L64). Its gaps stay
nonnegative from 407 through 420, and both updates are
[exact from 421](../rational-range-422/Range406Tail.lean#L46). Whether 407 bits
suffice for every witness on $[S_{406},T_{406})$ remains open.

## Why 405 bits suffice through the guard

For $c\le S_{406}$, [the agreement proof](Range405Agreement.lean#L3) reduces
$A_{405}(c)$ to two finite checks.

Suppose the verdicts differ at 405. [Normalization](Range405Normalize.lean#L98)
excludes steps at most $2U$. For even multiples of $U$ above $4U$, halving the step while
doubling all states preserves admission and doubles both gaps. Repetition gives a
reduced step $r=kU$, with $3\le k\le53687091$ and $k$ odd or four. All subsequent gaps
use $r$.

[Rounding error bounds](Range405Reduce.lean#L20) force an exact gap smaller than $2^{-293}$ in magnitude. An
inexact update requires [a field of magnitude below 6000](Range405Reduce.lean#L3). Freezing that endpoint's
neighbors isolates the center change. After reflection and swapping endpoints if
necessary, the centers lie near $S_{406}/r$ and the far neighbor lies near
$-S_{406}/r$. The small neighbor moves from $X/B$ to $(X+n)/B$. If it is on
the left ($e=-1$), the far right stays fixed. If it is on the right ($e=1$),
the far left may move.

The centers and far neighbors occupy a [coarser mesh](Range405Join.lean#L4) of
spacing $1/M$ for a power of two $M$. Zero small-field motion would make both updates
exact, so $n>0$. Mesh alignment lets the [rounding trace](Range405Pair.lean#L41)
express the two gaps in units of $q$ as $G$ and $G+L(X+n)-L(X)$. For fixed $k,e$, $L$
measures the signed update error through the sum of squares, near flux, flux difference
and correction.

For center separation $h/M$ and $P=B/M$, the [cancellation identity](Range405Cancel.lean#L23) gives
$(hP-en)W=5h^2G-n^2C$, where $C$ is a mesh coefficient independent of $X$.
The integer $W$ satisfies $W\equiv32e(Mn)^2\pmod5$. For the pair above,
$h=M=8$, $n=20$, $W=0$ and $G=98960$.

### When $W=0$

Since $M$ is a power of two, the congruence gives $n=5t$ with $t\ge1$.
A discrepancy [forces $G>0$ and $kt\le1024$](Range405Low.lean#L3).
Only a false drop is possible. Motion bounds and divisibility tests keep
every candidate that could produce one.

The first certificate, [`Direct.check_closed`](Range405DirectClosed.lean#L53),
gives `Direct.check k true false = true` for all 512 possible step indices
after this reduction. They are the 511 odd integers from 3 through 1023
and $k=4$. This supplies the [`closed` premise](Range405Zero.lean#L3).
[`Direct.corrected_of_low`](Range405Bridge.lean#L74)
uses the check to show that the rounded gap is nonnegative for every
retained candidate.

### When $W\ne0$

Let $g$ be the largest power of two dividing both $X$ and $n$. In
[this case](Range405Nonzero.lean#L3), a discrepancy forces $g\in\{1,2\}$,
$kg\ge10889036$ and [$G=-g^2$](Range405High.lean#L3). With
[$s=2^{23}/(Mg)$](Range405Sizes.lean#L23), set $H=sh$, $V=-s^2W/g$ and
$N=n/g$. The [candidate bounds](Range405Candidate.lean#L3) require an odd
integer $N$ with $61447<N<1600000$. The integers $H,V$ satisfy
$0<H<3600000$, $V\ne0$ and $1800000000|V|\le N^2$. For $T=2^{83}$ the
[`compactDyadic_405_residue` theorem](Range405Sieve.lean#L3) gives the
divisibility condition below. The gcd bound follows because $k\ge5444518$
divides both arguments.

$$
\begin{aligned}
N^2 &\mid 5eH-eVT+5N((N+1)/2)^{83},\\
5444518 &\le \gcd(32B^2HT+g,\ 5g(HT+eN)-gVT^2-32eB^2N^2).
\end{aligned}
$$

The second certificate, [`compactDyadic_405_rows`](Range405Closed.lean#L918),
gives $\mathtt{row405}\ 5444518\ N=\mathtt{true}$ for all 769276 odd
values $N=61449+2j$ with $0\le j<769276$, ending at 1599999.
For each row put $w=\lfloor N^2/1800000000\rfloor$.
[`compactDyadic_405_residue_hit`](Range405Residue.lean#L14) turns the
divisibility condition into a hit in that row. The bound on $|V|$ puts the
index $i=w+eV$ in $[0,2w]$. At that index the
[row calculation](Range405IntervalDefs.lean#L41) gives the residue
$18000000+5eH$ modulo $N^2$, below $36000001$.

[`compactDyadic_405_exhaust`](Range405Exhaust.lean#L3) takes
$j=(N-61449)/2$. The [interval proof](Range405IntervalProofs.lean#L101)
shows that the certified row accepts this hit. Since $V\ne0$ and $H>0$,
[acceptance forces the gcd](Range405Divisor.lean#L26) below 5444518 for
either choice of $g$. This contradicts the required bound and supplies
the `exhaust` premise.

[`compactDyadic_405_through_guard`](Range405Result.lean#L3) applies the
agreement proof with both premises, giving $A_{405}(c)$ for every
rational $c\le S_{406}$.

## Where the grid transfer stops

The denominator limits give grids $2^{-109}$ and $2^{-106}$. Hence $2^{215}\lambda|x|$
is integral and [both verdicts](../rational-427-verdict/Verdict427.lean#L144) depend on
$c$ only through $\lfloor2^{215}c\rfloor$. Since $2^{215}S_{406}$ is integral,
the floor stays fixed on $[S_{406},T_{406})$. At $T_{406}$ it increases by
one, so the grid transfer stops there. The pair still fails at 406.

For every $c<T_{406}$ we have $c<E+3U$, so
[every $p\ge422$ agrees](../rational-range-422/Range422Agreement.lean#L27).
Thus 422 belongs to both the set of positive agreeing precisions
[`compactDyadicPrecisions c`](../rational-compact-miss/CompactMiss.lean#L68)
and the set of uniform cutoffs
[`compactDyadicCutoffs c`](../rational-first-428/First428.lean#L26).
Both sets therefore have minima.
[`compactDyadic_405_distinct`](Range405Result.lean#L7) uses
[grid transfer](Range405Separation.lean#L16) from $S_{406}$ and the
406-bit failure to give $A_{405}(c)$, $\neg A_{406}(c)$ and
$a\le405<407\le b\le422$ throughout the cell.

For every $c\ge G_{405}$, [`compactDyadic_spurious_lower`](../rational-precision-brackets/PrecisionBrackets.lean#L12)
excludes every positive precision below 405. Combining this with agreement
through $S_{406}$ and across the cell gives
[`compactDyadic_405_least`](Range405Least.lean#L3) on $[G_{405},T_{406})$.
On $[S_{406},T_{406})$, [`compactDyadic_405_minima`](Range405Least.lean#L14)
gives $\neg A_{406}(c)$ and

$$
a=405<407\le b\le422.
$$

## Agreement beyond the grid cell

**Mathematical deduction outside the replay.** Write $S=S_{406}$ and
suppose $S<c<S+2^{-133}$. A discrepancy at 405 bits requires a positive
step, ordered triples and both box tests to pass, since rejection gives
false twice. Let $R$ be the largest absolute value of the six coordinates.
If $\lambda R\le S$, both triples also fit at $S$. Neither comparison
changes, contradicting [agreement at $S$](Range405Result.lean#L3).
Thus $S<\lambda R\le c$.

If the reduced denominator of $R$ is at most $2^{24}$, the $2^{-109}$ step grid
puts $\lambda R$ on the $2^{-133}$ grid. Since $2^{111}S$ is integral,
$S$ lies on the same grid. No grid point lies strictly between $S$ and $S+2^{-133}$.
Otherwise the denominator is at least $2^{25}$, so compactness gives
$R<10^{32}/2^{25}<2^{82}$. All six coordinates lie on the $2^{-106}$
grid. Since $c<1/2$, [`r405LocExact`](Range405Localize.lean#L39)
applies to each triple at $p=405$. Its parameters $b=82\le108$ and
$j=106$ give $82+2\cdot106+111=405$. Both updates are exact,
again ruling out a discrepancy.

Thus $A_{405}(c)$ holds throughout that open interval, including
$T_{406}$. Since $G_{405}<S$ and $S+2^{-133}<E+3U$, the same
[lower bound](../rational-precision-brackets/PrecisionBrackets.lean#L12),
[406-bit failure](../rational-range-422/Range406Spurious.lean#L49) and
[tail from 422](../rational-range-422/Range422Agreement.lean#L27)
give $a=405$ and $407\le b\le422$ there. The argument does not establish
whether $S+2^{-133}$ is sharp.

## Pinned offline replay

Use the [pinned Lean toolchain](../../../lean/lean-toolchain)
(`leanprover/lean4:v4.30.0-rc1`) with the [manifest](../../../lean/lake-manifest.json)
dependencies already built. From the repository root, set `LEAN_PACKAGES`
to the absolute path of the package directory and run

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
flock -x /tmp/numspec-boundary-E-launch.lock uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-range-405/replay.py
```

The [driver](replay.py#L555) extends the [422-bit replay](../rational-range-422/README.md#strict-offline-replay)
by 316 axiom reports and no evaluations. It [checks the final counts, lengths
and hashes](replay.py#L532) after appending the least-precision and minima
theorems. The [verifier](../rational-diagnosis/replay.py#L63) runs
`lean -j1 -DwarningAsError=true --stdin` once in `lean/` with a 10,800-second
timeout. It requires exit zero, empty stderr and byte-for-byte agreement
with the expected stdout.

The joint run passed with 2,476 axiom reports and 4,877 evaluations.

| Stream | Bytes | SHA-256 |
| --- | ---: | --- |
| Lean stdin | 11,118,592 | `2482e7dfae56eddc53ed91666fb0be8959f41dd24aaf1d09fdbf9cac7f6e4cba` |
| Lean stdout | 272,030 | `7def687aa305ab1db79057ca997c5f414b3ed74b530b227aafaf1c248a26b32a` |

On this Linux run, Lean alone took 7,025.28 seconds of wall time.
Peak child RSS was 10,686,996 KiB. The timing excludes input assembly
and output verification. Resource use can vary across systems.
