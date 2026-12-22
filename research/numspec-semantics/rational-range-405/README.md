# When do compact Burgers verdicts agree?

For rational guards $G_{405}\le c<R_{406}$, the least agreeing precision
is **405**. The least uniform cutoff jumps from **405 to 407** at $S_{406}$.

Here $G_{405}$ is [`earlySpuriousGuard`](../rational-early-spurious/EarlySpurious.lean#L3),
$S_{406}$ is [`spurious406Guard`](../rational-range-422/Range406Spurious.lean#L3)
and $R_{406}=S_{406}+2^{-133}$. A positive integer $p$ is an
[agreeing precision](../rational-compact-miss/CompactMiss.lean#L68-L70) if the
rounded and exact Boolean checks agree on every compact dyadic witness at $p$.
It is a [uniform cutoff](../rational-first-428/First428.lean#L22-L27) if they
agree at every precision from $p$ onward.

| Rational guard | [Agreeing precisions](Range405TailSets.lean#L3-L27) | [Uniform cutoffs](Range405TailSets.lean#L29-L48) | [Minima in that order](Range405TailSets.lean#L50-L60) |
| --- | --- | --- | --- |
| $G_{405}\le c<S_{406}$ | $p\ge405$ | $p\ge405$ | 405, 405 |
| $S_{406}\le c<R_{406}$ | $p=405$ or $p\ge407$ | $p\ge407$ | 405, 407 |

In the second row, 405 preserves every verdict. At 406, rounding turns a
strict increase into a drop on [one pair](#one-pair-three-precisions).
That failure rules out every cutoff through 406. Agreement resumes for
**all** witnesses at 407 and holds at every higher precision.

**No rational guard has 406 as its least uniform cutoff.** For every
$c<S_{406}$, even below $G_{405}$, [405 through 421 agree](Range405TailAgreement.lean#L38-L40)
and [so does every $p\ge422$](../rational-range-422/Range422Agreement.lean#L27-L31).
Thus 405 is a cutoff, though smaller ones may work below $G_{405}$.
For every $c\ge S_{406}$, even at and above $R_{406}$, the pair
[excludes 406](../rational-range-422/Range406Spurious.lean#L49-L54).

Put $U=2^{-109}$, $B=2^{106}$ and
[$E=(16B+11)U/5$](../rational-first-428/First428.lean#L3-L6).
Then $G_{405}=E-25U/4$ and $S_{406}=E+9U/4$.
The [two guard grids](#how-the-guard-changes-the-sets) explain the strict
upper endpoint.

## What the checks compare

A [compact dyadic witness](../rational-dyadic-exact/DyadicExact.lean#L3-L13) has a step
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
[rounded check](../rational-operation-rounding/OperationRounding.lean#L15-L42) uses the
same strict test. Each arithmetic operation rounds to nearest with ties to even, $p$
binary significand bits and unbounded exponents. Equal outputs give false.
Agreement concerns the Boolean verdict. It allows inexact updates and
gives no hardware guarantee.

## One pair, three precisions

Measure gaps in units of $q=2^{-323}$. The
[fixed pair](../rational-range-422/Range406Spurious.lean#L5-L15) has $\lambda=31U$ and
$D=33498689409902113732454815027223$.

$$
\begin{aligned}
u&=(-D/4,D/4,-11020381831016381409785855285449/2^{101}),\\
v&=(-D/4,D/4+1,-88163054648131051278286842283587/2^{104}).
\end{aligned}
$$

The upper center sets the largest product, $\lambda(D/4+1)=S_{406}$. For $c\ge S_{406}$ the
[gaps and verdicts](../rational-range-422/Range406Spurious.lean#L18-L30) are

| Evaluation | Gap in units of $q$ | Drop? |
| --- | --- | --- |
| Exact | $98960$ | No |
| 405 | $0$ | No |
| 406 | $-524288$ | Yes |
| 407 | $0$ | No |

The [rounding calculation](../rational-range-422/README.md#why-406-bits-gives-a-false-drop)
explains the reversal. Each update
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
[least cutoff is 407](../rational-range-422/Range406Tail.lean#L64-L72). Its gaps stay
nonnegative from 407 through 420, and both updates are
[exact from 421](../rational-range-422/Range406Tail.lean#L46-L62).

## How one search covers 405 through 421

[`compactDyadic_tail_agree`](Range405TailAgreement.lean#L38-L74) covers
$405\le p\le421$ and $c\le S_{406}$, with $c<S_{406}$ required only at 406.
Suppose the verdicts differ. [Step reduction](Range405Reduce.lean#L69-L94)
rules out steps at most $2U$. For even multiples of $U$ above $4U$,
[halving the step and doubling the states](Range405Halve.lean#L85-L107)
preserves admission and doubles both gaps. Repetition gives a reduced
step $r=kU$ with $3\le k\le53687091$ and $k$ odd or four.

[The error bounds](Range405Reduce.lean#L3-L26) force an exact gap of
magnitude below $2^{-293}$ and a coordinate of magnitude below 6000 at
a changed endpoint. After reflection and swapping endpoints if needed,
both centers lie near $S_{406}/r$ and the far neighbors near $-S_{406}/r$.
The small neighbor moves from $X/B$ to $(X+n)/B$. If it is on the left
($e=-1$), the far right stays fixed. On the right ($e=1$), the far left may move.

The [centers and far neighbors](Range405Join.lean#L21-L49) lie on a mesh of
spacing $1/M$ with $M$ a power of two. Write the centers as $(j-h)/M$ and
$j/M$, and put $P=B/M$. A discrepancy requires $n>0$. In units of $q$,
the [exact and rounded gaps](Range405Pair.lean#L55-L78) are $G$ and
$G+L_p(X+n)-L_p(X)$, where $L_p$ is the signed update error for fixed $k,e$.

The [cancellation identity](Range405Cancel.lean#L26-L37) gives
$(hP-en)W=5h^2G-n^2C$, with $C$ independent of $X$ and
$W\equiv32e(Mn)^2\pmod5$. For the pair above, $h=M=8$, $n=20$,
$W=0$ and $G=98960$.

### When $W=0$

The congruence gives $n=5t$ with $t\ge1$. A discrepancy
[forces $G>0$ and $kt\le1024$](Range405Low.lean#L3-L22), so only a false
drop is possible. [`Direct.tailCheck_closed` in `TailClosed`](Range405TailClosed.lean#L26-L57)
covers 512 step indices, the odd integers from 3 through 1023
and $k=4$. The [`Tail` stage](direct.py#L30-L50) runs [one search](Range405Search.lean#L138-L143)
per $k$ and [tests each retained row at all 17 precisions](Range405Tail.lean#L10-L20).

The test requires a nonnegative scaled gap except when both $p=406$ and
$4\beta=89M$, where $\beta=5kj-16MB$. This equality puts the upper
center exactly at the guard, $rj/M=S_{406}$. When $c<S_{406}$, admission of the upper center
[forces $4\beta<89M$](Range405TailAgreement.lean#L5-L36).
[Rescaling the mesh](RangeTailBridge.lean#L45-L62) preserves it.
The lemma [`tailAccept_member`](Range405Tail.lean#L22-L35) gives nonnegativity
in every required case. [`TailEnumeration`](RangeTailEnumeration.lean#L3),
[`TailRefinement`](RangeTailRefinement.lean#L3) and
[`TailBridge`](RangeTailBridge.lean#L64) connect these rows to the original
gap. [`TailZero`](RangeTailZero.lean#L3-L39) then rules out the discrepancy.

At 405 the exception is impossible. Both tests accept rows that fail
`refine`. On the remaining rows, the [`Projection` stage](Range405Projection.lean#L114-L136)
uses [`err_eq`](Range405Bridge.lean#L66-L72) to recover the
[405-bit test](Range405Search.lean#L145-L150) and lifts that
implication through the search. This gives `Direct.check_closed` for the
[405-bit proof](Range405Result.lean#L3-L5) without a second traversal.

### When $W\ne0$

Let $g$ be the largest power of two dividing both $X$ and $n$. In
[this case](Range405Join.lean#L38-L50), a discrepancy forces $g\in\{1,2\}$,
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

The row certificate, [`compactDyadic_405_rows`](Range405Closed.lean#L918),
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

[`TailAgreement`](Range405TailAgreement.lean#L65-L74) supplies both
certificates, `Direct.tailCheck_closed` for $W=0$ and
`compactDyadic_405_exhaust` for $W\ne0$. For $p\ge422$ the
[earlier theorem](../rational-range-422/Range422Agreement.lean#L27-L31)
applies whenever $c<E+3U$. [`TailSets`](Range405TailSets.lean#L16-L27)
combines the two precision ranges at and below $S_{406}$, then transfers
agreement from $S_{406}$ to the rest of the cell.

## How the guard changes the sets

The step and state grids have spacings $2^{-109}$ and $2^{-106}$, so
$2^{215}\lambda|x|$ is integral. Equal floors at scale $2^{215}$ preserve
[both individual verdicts](../rational-427-verdict/Verdict427.lean#L144-L151).
The [earlier proof](Range405Separation.lean#L16-L27) uses that fact to show
[separation](Range405Least.lean#L14-L20) on
$[S_{406},T_{406})$ with $T_{406}=S_{406}+2^{-215}$ and bound the least
cutoff there between 407 and 422.

For $p\ge405$ and guards at most $1/2$, [`GuardSets`](Range405GuardSets.lean#L69-L79)
only needs equal floors at scale $2^{133}$ to preserve **agreement**.
A discrepancy requires admission. Let $R$ be the largest absolute coordinate.
If $R<2^{82}$, [both updates are exact](Range405Localize.lean#L39-L44)
since $82+2\cdot106+111=405$. Otherwise
[compactness puts $R$ on the $2^{-24}$ grid](Range405GuardSets.lean#L5-L30).
Then $\lambda R$ is a multiple of $2^{-133}$, so the same witness
[still disagrees](Range405GuardSets.lean#L33-L67) at the other guard.
This argument transfers discrepancies in both directions. It does not
assert that each verdict stays fixed on the coarser grid.

Since $2^{133}S_{406}$ is integral, the coarse floor stays fixed on
$[S_{406},R_{406})$, including $T_{406}$. The
[lower bound](../rational-precision-brackets/PrecisionBrackets.lean#L12-L17)
excludes every positive precision below 405 from $G_{405}$ onward.
Thus [both full sets equal their values at $S_{406}$](Range405GuardSets.lean#L81-L115).
The [common cutoff bound](Range405GuardSets.lean#L118-L123) alone leaves
its value between 407 and 422. Applying the [precision criterion](Range405TailSets.lean#L3-L5)
at every later precision [gives exactly 407](Range405TailSets.lean#L29-L53)
as the least cutoff throughout this cell.

At $R_{406}$ the coarse floor increases by one. The classification stops
there without establishing a maximal interval. On $[R_{406},E+3U)$ the
bounds above still put the least agreeing precision in $[405,422]$ excluding
406 and the least cutoff in $[407,422]$. At $E+3U$,
[422 itself fails](../rational-range-422/Range422Agreement.lean#L3-L11).

## Pinned offline replay

Use the [pinned Lean toolchain](../../../lean/lean-toolchain)
(`leanprover/lean4:v4.30.0-rc1`) with the [manifest](../../../lean/lake-manifest.json)
dependencies already built. From the repository root, set `LEAN_PACKAGES`
to the absolute path of the package directory and run

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
flock -x /tmp/numspec-boundary-E-launch.lock uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-range-405/replay.py
```

The [driver](replay.py#L641-L657) opts into synchronous elaboration. The
[shared verifier](../rational-diagnosis/replay.py#L63-L80)
leaves the command unchanged for earlier callers. For this replay it
runs `lean -j1 -DwarningAsError=true -DElab.async=false --stdin` once in
`lean/` with a 10,800-second timeout. It requires exit zero, empty stderr
and byte-for-byte agreement with the expected stdout.

We ran the joint input once to capture the expected streams. A second,
separate run, on the same machine and toolchain, then reproduced them. It used
the integrated driver and proof files as they stood in the commit that added
`Range405TailClosed.lean`, which this command finds:

```sh
git log --diff-filter=A -- research/numspec-semantics/rational-range-405/Range405TailClosed.lean
```

Lean's exit status was 0,
stderr was empty and all 275,342 stdout bytes matched the pinned hash below.
The final exit status of the outer wrapper supervising that second run was
not recorded, because the launch replaced the shell that logs it. Our strict
archive check requires that line, so it refuses this run. Every other check
in it passes.

The opening comments of [`GuardSets`](Range405GuardSets.lean#L1),
[`Tail`](Range405Tail.lean#L5) and [`TailClosed`](Range405TailClosed.lean#L3)
still say "Unrun". They predate both runs and are kept because the replay
input pins the bytes of those files.

| [Pinned stream](replay.py#L550-L553) | Bytes | SHA-256 |
| --- | ---: | --- |
| Lean stdin | 11,158,499 | `84deec3b8da06fdbe462782e3be5226d0ffad4a752366b9a901063eceae81a58` |
| Lean stdout | 275,342 | `1da797eb2c20e6f75bf2ca65a45ab2438965df67b5f96a935f378ef022feb5b9` |

The [422-bit prefix](replay.py#L8-L13) supplies 2,160 axiom reports and
all 4,877 evaluations. The [405-bit stages](replay.py#L545-L552) add 357
reports for 2,517 total. [Direct](direct.py#L183-L191) adds 126 and
`NumSpec.Edge` adds 231. The [driver inserts `TailZero`](replay.py#L599-L606)
after the Direct stages and [appends `GuardSets`, `TailAgreement`, `TailSets`
and `TailExamples`](replay.py#L641-L647) after `Least`.

The [five examples after `Result`](Examples.lean#L3-L31) and
[three in `Least`](Range405Least.lean#L22-L32) remain.
[`TailExamples`](Range405TailExamples.lean#L3-L35) adds four after the last
report. They check both minima at $G_{405}$, membership of 406 and cutoff
minimum 405 at $S_{406}-2^{-133}$, exclusion of 406 and both minima at
$S_{406}$, and both minima at $S_{406}+2^{-134}$. These examples add no
reports or evaluations.

After the 422-bit prefix, 286 of the previous 316 reports remain.
The new stages replace 30 private `Direct` reports with 60 new `Direct`
reports and eleven `NumSpec.Edge` reports. Only one retained report
changed. [`Direct.check_closed`](Range405Projection.lean#L133-L136)
(query 2421) now [reports](direct.py#L75-L89) `Classical.choice` alongside
`propext` and `Quot.sound`. `Direct.tailCheck_closed` reports just
`propext` and `Quot.sound`. The [new `NumSpec.Edge` reports](replay.py#L400-L424)
list all three. These lists describe transitive dependencies. They do
not identify a unique source of `Classical.choice` or show that it is necessary.
