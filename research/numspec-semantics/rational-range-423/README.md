# Compact dyadic verdicts at 423 bits

**At 423 bits the rounded and exact checks agree on every compact dyadic
witness if and only if $c<E+6U$.** Here $c$ is any rational guard. Write
$B=2^{106}$, $U=2^{-109}$, $E=(16B+11)U/5$ and $q=2^{-323}$.
In [First428.lean](../rational-first-428/First428.lean), `first428E` is
$E$ and `first428Step` is $3U$.

[Range423Agreement.lean](Range423Agreement.lean) proves the equivalence
(`compactDyadic_423_agree_iff`) and agreement at **every** $p\ge423$
below the same bound (`compactDyadic_423_through_range`). For $p>423$
it uses [`compactDyadic_424_through_range`](../rational-range-424/Range424Corollaries.lean).

On **$[E+3U,E+6U)$**, [`compactDyadic_three_lower`](../rational-precision-brackets/PrecisionBrackets.lean)
rules out every smaller positive precision. Thus for $p\ge1$ agreement
holds exactly when $p\ge423$ (`compactDyadic_423_range_iff`). The least
[agreeing precision](../rational-compact-miss/CompactMiss.lean) and the
least [cutoff](../rational-first-428/First428.lean) that works at every
precision from there up are both 423 (`compactDyadic_423_range_least`).
This argument gives neither minimum below $E+3U$. The
[424-bit guide](../rational-range-424/README.md) continues the
classification from $E+6U$ onward.

## What the checks compare

A [`CompactDyadicWitness`](../rational-dyadic-exact/DyadicExact.lean)
contains a step $\lambda$ and two triples $u,v$. Each reduced denominator
is a power of two. Both the denominator and absolute numerator must be
below $10^{33}$ for the step and below $10^{32}$ for each
[state coordinate](../rational-compact/Compact.lean).

[`check`](../Checker.lean) and [`checkRounded`](../rational-operation-rounding/OperationRounding.lean)
return false unless $\lambda>0$, $u\le v$ coordinatewise and
$\lambda|x|\le c$ for all six coordinates. These tests stay exact.
With `Paper.localFlux` as $f$, the update is
$H(a,b,d)=b-\lambda(f(b,d)-f(a,b))$. `HRounded` rounds each arithmetic
operation to $p$ binary significand bits, nearest with ties to even and
unbounded exponents.

Use **upper minus lower**. Write $G=(H(v)-H(u))/q$ and $Z$ for the
corresponding rounded gap in the same units. Once admitted, the exact
check returns true precisely for $G<0$ and the rounded check for $Z<0$.
A tie gives false.

## Which ties matter

Put $J=(4B+4)/5$, $S=(16B+11)/15$ and $\lambda=kU$. Each row first
enters its closed box at the guard shown.

| $k$ | Guard | Exact gap | Rounded gap at 423 | Exact / rounded |
| --- | --- | --- | --- | --- |
| 4 | $E+5U$ | $+20q$ | $0$ | false / false |
| 3 | $E+6U$ | $-20q$ | $0$ | true / false |
| 6 | $E+6U$ | $-10q$ | $0$ | true / false |

For $k=4$ take $X=-B-2$,
$u=(X/B,J-1,3-J)$ and $v=((X+5)/B,J+1,3-J)$.
The positive gap can round to zero without changing the verdict.

For $k=3$ take $X=-(5B+16)/3$,
$u=(X/B,S,4-S)$ and $v=((X+10)/B,S+2,4-S)$.
This is [`tExC`](../rational-three-exclusions/ThreeExclusions.lean).
Its negative gap rounds to zero, so `compactDyadic_three_miss_423`
already gives a miss at equality and for every larger guard.

An exact arithmetic trace at equality explains the tie. In units of
$q$ the lower update is exact. At the upper endpoint, rounding the
flux difference lowers the update by 12. The correction then lies
at a midpoint. Rounding it to even raises the update by 32, and
the final subtraction is exact. The rounded gap is $-20-12+32=0$.
Halving all six coordinates and doubling the step gives the $k=6$
row with $-10-6+16=0$. These traces are diagnostics.

## Why no earlier miss or false alarm is possible

1. **Normalize a disagreement.** [`compactDyadic_423_normalize`](Range423Normalize.lean)
   excludes steps at most $2U$ and equal centers. At least one update
   changed, so [localization](../rational-range-424/Range424Localize.lean)
   gives $3\le k\le204$ and a coordinate of magnitude below 10.
   The [initial error bound](../rational-range-424/Range424Error.lean)
   limits the exact gap to $2^{-299}$ in magnitude.
   [Freezing the neighbors](Range423Geometry.lean) forces centers of the
   same sign. For negative centers use $(F(v),F(u))$ with
   $F(a,b,d)=(-d,-b,-a)$. Each update negates, so swapping endpoints
   preserves order and both signed gaps.
2. **Locate the fields.** [Ordered motion](Range423Motion.lean) leaves
   the centers near $(16B+41)/(5k)$ and the far neighbors near its
   negative. The numerator limit puts these large fields on a
   [mesh](Range423Mesh.lean) of spacing $1/M$ with $M$ a power of two
   at most 64. Set $P=B/M$. [`compactDyadic_423_data`](Range423Data.lean)
   writes the centers as $(j-h)/M,j/M$ with $h>0$, and the far neighbors
   as $(i-j+h)/M,(i-j+h+m)/M$ with $i,m\ge0$. The small field goes from
   $X/B$ to $(X+n)/B$ with $n\ge0$. It stays left ($e=-1$, forcing
   $m=0$) or right ($e=1$). The strict guard gives
   $\beta=5kj-16MB<41M$.
3. **Bound physical error.** The [far flux is exact](Range423Faces.lean).
   For center $b$, rounding the two faces perturbs their difference by
   at most $(11/10)2^{-423}b^2$ before rounding the difference itself.
   [`compactDyadic_423_relative`](Range423Relative.lean) includes that
   rounding and budgets the correction and final subtraction together.
   Each update errs by at most $160q$. A disagreement therefore forces
   the [scaled integer gap](Range423Gap.lean) to satisfy $|G|\le320$.
4. **Cancel the large terms.** The [motion bound](Range423Cost.lean)
   gives $h\le576$ and $n<8192$. In [`compactDyadic_423_cancel`](Range423Cancel.lean)
   write $A$ for the coefficient of $P^2$ in the expansion of $5G$ and
   $T=A+eh(2\beta-5kh)$. The integer $5h^2G-n^2T$ has magnitude below
   $2^{59}$ and is divisible by $hP-en>2^{99}$. It must vanish. The
   resulting cancellation fixes $X$ and forces $5\mid n$.
   The condition $n=0$ fixes only the small field.
   Cancellation gives $G=0$ and $2^{79}\mid X$. Since $2^{100}\mid P$,
   all six grid numerators in units of $1/B$ are divisible by 16.
   [Alignment](Range423Aligned.lean) makes both updates exact, so a
   [disagreement requires positive motion](Range423Positive.lean) of the
   small field. For instance at $k=4$, $c=E+U$, the pair
   $(1-J,J-1,-1/2)$ and $(2-J,J,-1/2)$ has $G=Z=0$ even though the
   far left neighbor moves by one.
5. **Cover the finite cases.** Now $n\ge5$ and $n^2T=5h^2G$, so
   $n^2|T|\le1600h^2$ and $T$ has the sign of $G$. The
   [caps](Range423Caps.lean) give $k\le12$, $\beta>0$ and finite bounds
   on $h,n,m,i$. [`range423Clear`](Range423Finite.lean) uses
   $\beta\le41M-1$, recovers integral $X$ by exact division and checks
   whether $T<0$ agrees with the strict `HRounded` comparison.
   `compactDyadic_423_clear` proves this for ten steps and both sides
   by kernel decision.
   [`compactDyadic_423_coverage`](Range423Coverage.lean) puts every
   remaining candidate in those loops and
   [`compactDyadic_423_reject`](Range423Reject.lean) rules out disagreement.

**Arithmetic diagnostics.** Counting endpoint rows before reflection gives
21 under the strict bound (13 compact, 8 extra), all agreeing. Allowing
$\beta=41M$ gives 36 total (20 compact, 16 extra), including the two
misses above. The loops retain rows that fail compactness. Independent
rational and scaled integer calculations give the same rows. The Lean
proof uses strict coverage and the single $k=3$ miss. The replay also
checks the four concrete examples above.

## Strict offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory
of packages already built for the [pinned toolchain](../../../lean/lean-toolchain)
and [manifest](../../../lean/lake-manifest.json). Run

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
flock -x /tmp/numspec-boundary-E-launch.lock uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-range-423/replay.py
```

[The driver](replay.py#L462) calls the [424-bit replay](../rational-range-424/replay.py)
once. It checks the source and expected stdout of each [file stage](replay.py#L276)
and [cumulative prefix](replay.py#L364) by command counts, byte lengths
and SHA-256. The verifier runs `lean -j1 -DwarningAsError=true --stdin`
in `lean/` with a 10,800-second timeout and requires exit zero, empty
stderr and byte-exact stdout.

| Cumulative inventory | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| 424-bit parent | 2035 | 4877 | 10663071 | 232488 |
| Through Agreement | 2136 | 4877 | 10779267 | 242808 |

The final SHA-256 digests are

* Source `16466652ba40ce65ef4bc83367668631f3debcdb994426d3d47a67d5bf58a74e`
* Stdout `9d43e7dd4281e1a48063327995908882c597c5754998bf220d4a49f13cdc5337`

The [422-bit proof](../rational-range-422/README.md) shares the alignment,
geometry, motion and normalization arguments and the mesh, error and
cancellation estimates. Twelve files now cover both precisions. At 422
bits the mesh denominator can reach 128 and the gap bound doubles to
$640q$. The 423-bit proof retains its tighter bounds and finite table.

The [17 proof files](replay.py#L22) add 96 declarations, including
36 public theorems, four public definitions, 49 private theorems and
seven private definitions. The final stage also reports the axioms of
[five private helpers](replay.py#L93). The witness definitions
`edge423Tie`, `edge423Miss` and `edge423Moving` supply the four cases.
`edge423States` proves compactness from field bounds and denominator
powers. `edge423Test` tests the guards, signed gaps and verdicts.
Of the 101 reports, three use no axioms, two use `propext` and `Quot.sound`
and the remaining 96 also use `Classical.choice`.

The [25 Lean examples](replay.py#L113) add no `#eval` commands.

* At $E$ the replay checks agreement at 423, 424 and 512 bits.
* At $E+3U$ and $E+6U-2^{-215}$ it checks both minima and the agreement
  status at 422, 423, 424 and 512 bits.
* At $E+6U$ and $E+7U$ it checks failure at 422 and 423 and agreement at
  424 and 512.
* The [four concrete controls](replay.py#L194) check compactness,
  step positivity, order, both boxes, equality at the upper center,
  both upper-minus-lower gaps and both Booleans for the three rows and
  the moving neighbor example. The strict and closed row counts are
  separate arithmetic checks.
