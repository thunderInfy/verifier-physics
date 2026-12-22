# What is the sharp CFL bound for the Burgers update?

[local.json](../../papers/sclit-2027/local.json) proposes **1/2** for
`monotone_under_cfl` with the local Rusanov flux. The sharp bound is **1/3**.
For λ = Δt/Δx the update is `H(a,b,d) = b − λ(F(b,d) − F(a,b))`.
Here `F(p,q) = (p² + q²)/4 − max(|p|, |q|)(q − p)/2`. Each call recomputes
both interface fluxes and their local speeds for the new triple.

**[Export and independently replay the 1/2 counterexample](rational-export/README.md)**
or [run the checker](rational-check/README.md) on the supplied 53-byte
[half.json](rational-check/half.json). `accepted` means the supplied triples
satisfy u ≤ v in the CFL box, yet the real update gives H(u) > H(v).
It also confirms that `N=12` is the least failing decoded prefix length.
Replay makes **31 checker calls**, one for the witness and 30 to rule out
failure in the first 11 slots.

The [compact checker](rational-roundtrip/README.md#check-a-supplied-file)
passes both inputs to Lean as bytes. With the pinned toolchain and prebuilt
packages, run this from the repository root.

```sh
python3 -B research/numspec-semantics/rational-roundtrip/check.py 1/2 research/numspec-semantics/rational-check/half.json
```

With rounded outputs, [how many fixed witnesses suffice](#why-one-more-denominator-digit-saves-one-fixed-witness)?

With rounded operations, [why do verdicts and values need different precisions](#verdict-agreement-and-exact-recovery-on-compact-dyadic-inputs)?

**[Follow the proofs and replay them together](burgers/README.md)** for flux
synthesis, sharp CFL one and cumulative bounds.

The [Workshop working draft](../../papers/workshop-numspec-inverse/README.md)
asks for the largest CFL bound compatible with three flux values. The same
flux must give a monotone update at every positive step ratio.

These two proofs have separate replay commands outside the 68-source combined replay.

* The [independent inverse statement](inverse-target/README.md) covers general
  feasibility, the optimal radius and simultaneous attainment at all scales.
* The [fourth-value proof](fourth-value/README.md) treats the local Rusanov
  example separately. Among consistent real fluxes matching `F(1,0) = F(0,−1) = 3/4`
  and `F(−1,1) = −1/2` at the optimal radius `1/2`, the exact range of
  `F(1,−1)` is `[3/4, 3/2]`.

For four rational values, [check synthesis and exact digit-tree representability](four-guide/README.md).
The [four-observation file theorem](four-file/README.md) gives the best
attainable radius for feasible data in either literal layout.
[Run the worked example](four-guide/README.md#why-a-refuted-proposal-still-gets-a-certificate)
to see why the checker can refute 1/2 and still certify a sharp 2/5.

## What can order comparisons miss?

The [example flux](order-grid/README.md) `F(p,q)=(P(p)²+P(−q)²)/2+(W−1)P(p)P(−q)`,
with `P(x)=max(x,0)`, differs from local Rusanov. At W=17/8 and λ=1/2, all
ordered comparisons in [−1,1]³ with centers on the quarter grid pass.
Yet with both neighbors at −1, raising the center from 7/8 to 1
**lowers H by 1/256**.

For 2 < W < 5/2, the [maximum drop](order-tolerance/README.md) over ordered
pairs in the half box (λ|x| ≤ 1/2 per coordinate) is `(W−2)²/(8λ)` in update
units, or `(W−2)²/4` after multiplying by 2λ. No fixed absolute tolerance
covers every positive λ.

Every [fixed finite suite](finite-order/README.md) of exact comparisons
misses some checked false 1/2 proposal. An [adaptive policy](adaptive-order/README.md)
chooses valid comparisons using prior answers. It sees only the bit
`H(u) ≤ H(v)` and cannot inspect syntax or numerical values.

The [randomized proof](random-order/README.md) uses false files with
`Wₙ=2+1/210^(n+1)`. Each finite run on a true proposal repeats on every
file past a seed-dependent cutoff.

Assume one seed law across files, measurable acceptance events and acceptance
only on finite runs returning true. No such policy achieves a strict uniform
acceptance gap, including ≥2/3 for every checked true proposal and ≤1/3
for every checked false one.

[Rational checker completeness](rational-complete/README.md) gives every false
`Claim` a rational counterexample. For checked false 1/2 proposals, the ratio
can be fixed at λ = 1/2. [Pointwise detection](pointwise-order/README.md)
uses a geometric seed to select one [rational comparison](rational-query/README.md).
Every seed accepts every checked true proposal. Each checked false proposal
has positive rejection probability, which can be arbitrarily small.

The symbolic checker reads the flux expression to certify the radius.

## Check the file and compare the output

From the repository root, use `uv`, Python 3, the [pinned Lean](../../lean/lean-toolchain)
and matching prebuilt Mathlib and other dependencies under `lean/.lake/packages`.
An existing `LEAN_PATH` of absolute library directories overrides that default.

```sh
uv run --offline --no-project --no-cache python -B research/numspec-semantics/pipeline/check.py papers/sclit-2027/local.json
```

```text
certified radius=1/3 z=(1, (-1, 1)) l=(0, (-1, 0)) r=(0, (0, 0)) proposal=1/2 refuted
```

For **each fixed real λ > 0** and real c ≥ 0, take any two real triples
u ≤ v componentwise with λ|x| ≤ c for every coordinate of **both** triples.
The guarantee H(u) ≤ H(v) for all such pairs holds exactly when c ≤ R,
the certified radius. Above R there is a strict drop at that same λ.

## Why the bound is sharp

* **Lower bound.** The [center proof](center/README.md) checks that raising
  either neighbor cannot lower H. When the center rises, both interfaces
  see the same center value. On the unit box their combined slope bound
  [peaks at 3 for either center sign](pick/Examples.lean). For 3c ≤ 1
  the flux correction cannot outweigh the increase in the center.
* **Upper bound.** Read each printed triple in left, center, right order.
  All nine entries are −1, 0 or 1. They define [two segments](rays/README.md)
  from z toward l and r. Move the same small fraction t along each and
  scale both points by s = c/λ. The resulting u ≤ v stay in the box.
  Here only the center rises and H(v) − H(u) = st(1 − 3c + 2ct).
  For any c > 1/3 this is negative for sufficiently small positive t.

The [archived proof replay](../replay-rusanov/README.md) proves the 1/3 bound for
every λ > 0 and uses λ = 1 to disprove a uniform guarantee above it. Its
independent bridge covers only the lower bound. The [file solver](pipeline/README.md)
proves failure above R at **every** positive λ. Its [no-argument replay](pipeline/Regression.lean)
connects both directions to the [independent statements](../next-paper/independent-target/full/target.lean).

## Why one more denominator digit saves one fixed witness

In `half.json`, H drops from −1/12 to −1/9. At precision p = 2 both round
to −1/8, hiding the drop. Round only the completed H(u) and H(v) to the
nearest multiple of `2^(−(p+1))`, with ties upward. All guards and
intermediate calculations stay exact.

Fix a list of witnesses (λ,u,v) before seeing the positive integer
precision p or decoded proposal c. For every (p,c), some member
must pass the guards and show a strict rounded drop exactly when
c exceeds the sharp CFL bound 1/3.

In lowest terms, state numerator magnitudes and denominators must be
below `10^32` and the step numerator magnitude below `10^33`. The
[minimum list length](rational-denominator-minimum/DenominatorMinimum.lean)
for all positive precisions is **106** with at most 33 decimal digits
in the reduced step denominator and **105** with at most 34. Through
precision N ≥ 1 the minima are `min(N, 106)` and `min(N, 105)`, respectively.

Take the least false decoded proposal `M/(3(M − 1))`, where `M = 10^32 − 1`.
A visible drop needs a rounding midpoint in `(H(v), H(u)]`. That midpoint
becomes a grid point at every finer precision, so a second hit needs a
different midpoint. Through 105, compact states make every drop
[too small to span both](rational-output-minimum/README.md#why-every-precision-needs-its-own-position).
Each precision needs its own witness even without a step denominator limit.

One witness detecting this proposal at 106 and any earlier precision
needs a denominator ≥ [B = 38(M − 1) + 21](rational-denominator-minimum/README.md),
a 34-digit number. The final witness in the shorter list uses λ = 13/B.
Its rounded outputs tie at 104 but separate at **both 105 and 106**.
From 107 onward the drop exceeds one grid spacing. The
[single offline replay](rational-denominator-minimum/README.md#offline-replay)
checks both lists and the proof.

## Verdict agreement and exact recovery on compact dyadic inputs

Let `N = 10^32` and `C = N/(3N − 2)`. Fix a rational bound c and choose
one precision p for all inputs. Agreement means that both checks give
the same verdict on every compact dyadic witness for the local Rusanov
update. A uniform cutoff requires agreement at every precision from
that point up. Write `r = 3/2^109`, `E = r · first428Lower`,
`L = E + 1027001r` and
[`Q = range424Next = L + 8070558/2^114`](rational-range-424/Range424Contact.lean#L3).

Write `G = earlySpuriousGuard`, `S₄₀₆ = spurious406Guard = E + 3r/4`
and `R₄₀₆ = S₄₀₆ + 2^(−133)`. For **G ≤ c < R₄₀₆**, the
[least agreeing precision is 405](rational-range-405/README.md).
Within that interval the least uniform cutoff rises from **405 to 407**
at S₄₀₆, where one pair first gives a
[false drop at 406 bits](rational-range-422/Range406Spurious.lean#L26-L30).
For **c < E + r**, [every p ≥ 422 agrees](rational-range-422/Range422Agreement.lean#L27).

The first failing guards at
427 and 428 bits are [F₄₂₇ and F](rational-paired-verdict/README.md).
Write `Low = movingLowB`,
`H₁ = movingOneB = 259614842926741382344493190971046/2^109`,
`K = movingThreeB = 259614842926741388058584580835635/2^109` and
`C₇ = pairSevenB = 259614854461831024754826741242727/2^109`.

| Guarantee and replay | Least p | Range proved for each rational c |
| --- | --- | --- |
| [Rounded and exact refutation checks agree on every witness (λ,u,v)](rational-state-classification/README.md#pinned-offline-replay) | **214** | 1/4 ≤ c ≤ C |
| [Verdict agreement and uniform cutoff](rational-range-405/Range405TailSets.lean#L50-L60) | **405** | G ≤ c < S₄₀₆ |
| [Verdict agreement at one precision](rational-range-405/Range405TailSets.lean#L3-L5) | **405** | S₄₀₆ ≤ c < R₄₀₆ |
| [Uniform cutoff](rational-range-405/Range405TailSets.lean#L29-L31) | **407** | S₄₀₆ ≤ c < R₄₀₆ |
| [Verdict agreement and uniform cutoff](rational-range-423/Range423Agreement.lean#L39) | **423** | E + r ≤ c < E + 2r |
| [Verdict agreement and uniform cutoff](rational-range-424/Range424Next.lean#L12) | **424** | E + 2r ≤ c < Q |
| [Verdict agreement and uniform cutoff](rational-paired-verdict/README.md#precision-minima) | **427** | Low ≤ c ≤ 1/2 and c < F₄₂₇ |
| [Verdict agreement and uniform cutoff](rational-paired-verdict/README.md#precision-minima) | **428** | Low ≤ c ≤ 1/2 and F₄₂₇ ≤ c < F |
| [Verdict agreement and uniform cutoff](rational-paired-verdict/README.md#precision-minima) | **429** | Low ≤ c ≤ 1/2 and F ≤ c |
| [Exact update H on every admissible triple](rational-dyadic-guard/README.md#offline-replay-and-trust) | **430** | 1/3 ≤ c ≤ 1/2 |

Only the 427 and 428 rows may be empty. We know F₄₂₇ ≤ F ≤ H₁ < 1/2
and Low < H₁, so the 429 row [max(Low, F), 1/2] contains [H₁, 1/2].
How Low compares with either paired threshold remains unknown.
In [Q, Low), [five first failures determine both minima](rational-range-424/README.md#both-minima-through-one-half).
The five numerical thresholds and whether the minima ever differ there remain open.

The fixed grid above rounds only outputs, with ties upward.
Here [each arithmetic operation](rational-operation-rounding/README.md#inputs-and-arithmetic)
rounds to nearest with p ≥ 1 binary significand bits, ties to even and
unbounded exponents. Inputs and guards stay exact. This model covers
neither hardware nor the CLI.

Reduced denominators are powers of two, including one. Each denominator
and absolute numerator must be below `10^32` for states and `10^33` for
steps. Admissibility requires λ > 0 and `λ|x| ≤ c` per coordinate.

The sharp exact CFL bound is 1/3 on unrestricted real states. On compact
dyadic states, exact local Rusanov safety holds for
[arbitrary rational steps](rational-state-limit/README.md) if and only if c ≤ C. With
[compact dyadic steps](rational-compact-exact/README.md) on the same states,
safety holds exactly for **c < M** and fails at equality. M is the attained
minimum of B(m) over the finite set of integers N/2 < m ≤ N.
The sample guard `B = B(N − 613518)` gives only an upper bound on M,
with `C < M ≤ B < C + 2/10^40`.

The [classification](rational-state-classification/README.md) extends the
[earlier 214-bit guarantee](rational-verdict-sharp/README.md#pinned-offline-replay)
from 1/3 to C.
For c ≤ C and p ≥ 214, both checks always return `false` on compact
dyadic states, even with arbitrary rational steps.
Yet for [one admissible triple](rational-dyadic-guard/README.md#one-example-for-every-smaller-precision)
at 1/3, H has an odd 430-bit numerator, ruling out shorter significands.

For each p from 1 through 213, [an equal-center witness](rational-outer-pointwise/README.md#one-witness-per-precision)
passes the guards for every c ≥ 1/4. All seven inputs round to themselves,
yet rounding reverses a strict increase. For
[`outerPoint 213`](rational-outer-pointwise/README.md#independent-numerical-checks),
H rises by `2^(−111)` while the 213-bit update falls by `2^(−107)`.

For c > C with arbitrary rational steps, no fixed positive p preserves
every verdict. Below 214 bits the witnesses above give spurious drops.
For each p ≥ 214, [a step chosen for p and c](rational-state-miss/README.md)
makes the rounded updates tie, hiding an exact drop. With compact dyadic
steps, 538 bits suffice for agreement at every c. For c ≤ 1/2 the
[guarded update proof](rational-dyadic-guard/README.md) gives agreement
from 430 bits by recovering each update exactly.

For compact dyadic steps and states, [**every p ≥ 429** preserves the
verdict for c ≤ 1/2](rational-high-verdict/README.md). At 429 bits,
positive steps up to `2/2^109` put every triple inside the box at 1/3,
where both checks return false. For larger admissible steps, each update
equals [one final rounding](rational-high-arithmetic/README.md) of its
exact value. Monotonicity prevents a spurious drop. Hiding a genuine drop
would require a rounded tie with a changed endpoint, but the
[tie theorem](rational-high-geometry/README.md) then forces the exact
values into nondecreasing order. At 429 bits a value can still change.
For 1/3 ≤ c ≤ 1/2, recovering every admissible update requires 430 bits.

For **c ≤ 2/5**, [`compactDyadic_penultimate_verdict`](rational-penultimate-verdict/README.md)
gives agreement for **every p ≥ 428**. At 428 bits, positive steps up to
`2/2^109` put both triples inside the 1/3 box. Equal centers give
[nondecreasing updates](rational-outer-order/README.md). For larger steps
and increasing centers, unchanged updates preserve the comparison directly.
If either update changes, the [arithmetic proof](rational-penultimate-arithmetic/README.md)
forces λ to be `3/2^109` or `5/2^109` and a neighbor at that endpoint
to have magnitude below 5/4. The [exact increase](rational-penultimate-secant/README.md)
is then at least `2^(−219)`, exceeding the sum of both error bounds
`2 · 2^(−300)`. Both checks return false.

The [427-bit verdict theorem](rational-427-verdict/README.md#agreement-from-427-bits)
lowers the sufficient cutoff to **427** through 2/5. The same small-step
and equal-center arguments apply. For larger steps and increasing centers,
[a changed update](rational-427-arithmetic/README.md) requires `λ = k/2^109`
and a small coordinate at the changed endpoint. This can be the center.
Its magnitude is below 5/2 for k = 3 or below 5/4 for k in {5, 6, 7, 9, 11}.
The [six exact gaps](rational-427-secant/README.md) again give an increase
of at least `2^(−219)`, larger than both errors combined.

The [compact dyadic guard grid](rational-guard-grid/README.md) separates
the two step domains just above C. With compact dyadic steps and states,
both verdicts depend on c only through `floor(Tc)`, where `T = 2^215`.
For `C < c < (floor(TC) + 1)/T`, agreement still holds exactly for
p ≥ 214, while arbitrary rational steps preclude any uniform positive p.

The same grid extends the 427-bit guarantee. Here D denotes
`compactGuardNext (2/5)`, distinct from the grid point after C in the
guard grid study. Since `(2T) mod 5 = 1`, we have
`D = 2/5 + 4/(5*2^215)` and `floor(Tc) = floor(2T/5)` for 2/5 ≤ c < D.
Both box decisions stay fixed, so
[`compactDyadic_guard_verdicts`](rational-guard-grid/GuardGrid.lean)
preserves both the exact and rounded checker values on every compact
dyadic witness. Thus **every p ≥ 427** gives agreement for **c < D**.
At D the floor increases. A [compact example](rational-427-verdict/README.md#independent-controls)
switches both verdicts from false to true there.

### Agreement below the step-three boundary

The [extension theorem](rational-427-extension/README.md) gives
**agreement for every p ≥ 427 and every rational c < E**, including D.
Here E is the first step-three box product above 2/5. At step three
every coordinate in a passing box below E still fits at 2/5.
For k ≥ 4 the [wider arithmetic bounds](rational-427-wide-arithmetic/README.md)
apply through 13/32. If an endpoint changes, the proof uses its small field
to separate the updates or to rule out the change.

* At five the box gains one integer. At seven and nine the last
  half-integers stay fixed. The secant estimate still gives the required gap.
* [Step six is exact](rational-427-extension/README.md#why-step-six-is-exact)
  throughout the wider box. A small field bounds the output tightly enough
  to represent both the correction and the final subtraction at 427 bits.
* At eleven a changed endpoint also has a large exact output.
  The [endpoint distance bound](rational-427-eleven/README.md) restores
  the gap where the old secant estimate fails.

### Agreement at and beyond E

Write U = 2^(−109), r = 3U and E = first428E. Agreement at
[422 bits](rational-range-422/Range422Agreement.lean#L3) holds exactly for c < E + r,
and at [423 bits](rational-range-423/Range423Agreement.lean#L3) exactly for
c < E + 2r. [Every p ≥ 424 agrees below Q](rational-range-424/Range424Next.lean#L3),
including at L.

The earlier [427-bit range theorem](rational-57-verdict/README.md) proves agreement on every
compact dyadic witness for **every p ≥ 427 and c < E + 3081003U**.
This is the same open interval as the [428-bit theorem](rational-three-range-verdict/README.md).
It includes E + 15U/2 at seven, E + 8U at five and rT for
T = first428Lower + 1,027,000. Those proofs stop short of r(T + 1) = L.
The original [424-bit bound](rational-range-424/Range424Corollaries.lean#L3)
also used c < L. It gave [both minima equal to 424](rational-range-424/Range424Corollaries.lean#L21)
on [E + 6U, L). The extended result covers [E + 2r, Q).

At step three below L, compactness brings each passing box back to rT.
The [427-bit reduction](rational-three-427-verdict/README.md#step-three)
uses the error and output grid to show that disagreement requires
a small neighbor and an exact change Δ with −2q ≤ Δ < 0, where q = 2^(−323).
The [signed gap proof](rational-three-range-verdict/README.md#signed-exact-drop)
forces Δ < −2q in that case. This also rules out equality at −2q.

The shorter step-three proof for c < E + 6U uses the
[64q gap bound](rational-next-three-arithmetic/README.md) to reduce
[centers](rational-next-three-centers/README.md) and
[neighbor motion](rational-next-three-motion/README.md) to
[1,060 cases](rational-next-three-certificate/README.md).
Two exact ties survive. In each, multiplying every field by 2^104
gives an integer, so both updates are exact.

At the [simultaneous transition](rational-next-verdict/README.md) at
E + 3U, step five allows a new maximum of
`51922968585348276285304963292202`. The [center bound](rational-five-next-centers/README.md)
leaves at most 7/2 for scaled neighbor motion. All
[282 gaps](rational-five-next-gap/README.md) exceed the combined error
in magnitude. The earlier results for six and eleven still apply.
At [step nine](rational-nine-next/README.md), a separate argument
covers the new product at E + 6U and reaches the closed guard 801/2000.

At seven the [previous half grid](rational-79-verdict/README.md)
gains one point at `E + 4U`. A possible disagreement leaves five pairs
of center indices. The small neighbor moves at most six steps of 2^(−106).
The [1,827 integer rows](rational-seven-next/README.md#integer-certificate)
all give an absolute gap above 2^(−299), ruling out disagreement.
The next products at five and seven are E + 8U and E + 15U/2.
Strictly below the latter, both boxes still fit at E + 4U by the
[joint verdict proof](rational-three-427-verdict/README.md).

Beyond these transitions, exact ties already occur at E + 29U/2 for
seven and E + 18U for five. The [proof for five and seven](rational-57-verdict/README.md#steps-five-and-seven)
writes the exact gap as Gq for an integer G. A disagreement would
require both |G| ≤ 4 and divisibility of G by the step index, five or
seven. This forces G = 0. Both updates use the same rounding grid, so the
rounded comparison also ties.

### The first failure at 428 bits

The [step-three grid](rational-first-428/README.md) gives the explicit
interval **c < E** and characterizes the exact boundary.
Set `r = 3/2^109`, `N₃ = 86538280975580460475508272153669` and
`Nₘₐₓ = 86538281479608847961524266048709`. There is a first failing guard
**F = r · n**. The grid proof gives N₃ ≤ n ≤ Nₘₐₓ. Its persistent witness
has step r. The [moving pair](rational-moving-pair/README.md) misses a
drop at H₁ = `movingOneB`. Thus F ≤ H₁. The earlier
[`First428.moving_bounds`](rational-precision-brackets/PrecisionBrackets.lean#L79)
and the stronger [`First428.range424_next_lower`](rational-range-424/Range424Next.lean#L37)
give **N₃ + 1,027,001 + 84,069 ≤ n ≤ N₃ + 305,989,458,170,013**.
The exact index remains open.

The earlier [`First428.range_lower`](rational-three-range-verdict/ThreeRangeVerdict.lean#L248)
rules out n ≤ N₃ + 1,027,000. Otherwise the persistent witness would miss
a drop at r · (N₃ + 1,027,000). A changed update forces a neighbor of magnitude
below 5/4. The [signed exact drop](rational-three-range-verdict/README.md#signed-exact-drop)
then exceeds twice 2^(−323) in magnitude. Each update changes by at most
2^(−323), so the rounded comparison still detects the drop.

* For every rational **c < F**, all precisions **p ≥ 428** agree.
* For **c ≤ 21/50**, a [rounded true verdict at 428](rational-427-verdict/README.md#excluding-spurious-drops)
  implies exact true on that witness. Every disagreement is a missed drop.
* A missed drop exists at 428 **iff c ≥ F**. [One compact witness](rational-427-verdict/README.md#a-single-persistent-miss)
  of step r gives exact true and rounded false throughout **c ≥ F**.
* A spurious drop exists at 428 **iff c ≥ P**. The
  [two thresholds](rational-428-directions/README.md) satisfy
  `F ≤ H₁ < K < pairOneB < 21/50 < P ≤ false428B < 39/80`. On **F ≤ c < P**
  every disagreement misses an exact drop. On **c ≥ P** both directions
  occur on distinct fixed witnesses, even above half.
* A cutoff is a positive p₀ guaranteeing agreement on every witness at
  every p ≥ p₀. For **c ≤ 1/2**, the least cutoff is **429 iff c ≥ F**.
  The failure at 428 rules out every smaller cutoff. Below F, 428 itself
  is a cutoff. This argument uses no monotonicity in precision.

Through 21/50, [localization](rational-three-localization/README.md)
uses the [index-five verdict proof](rational-five-verdict/README.md)
to force any disagreement to have step r and c > 2/5. Put
`m = floor(c/r) ≥ N₃ − 1`. Each boxed coordinate has magnitude below
m + 1. An integer then fits at m. A noninteger has reduced denominator
at least two, so its magnitude is below `10^32/2 ≤ m`. Both boxes
still pass at r · m and the verdicts are unchanged. This makes the
least failing grid point the first failure among **all** rational guards.
The definition of failure counts both directions of disagreement.

To establish the direction through 21/50, suppose rounding alone reports
a drop. Localization also gives strictly increasing centers and a small
neighbor. The [rounding proof](rational-cross-round/README.md) forces an
exact tie with exactly one correction magnitude at most `2^105`. It
excludes a common output magnitude strictly between `2^105` and `2^106`.
The [geometry proof](rational-cross-geometry/README.md) puts the magnitude
inside that interval, a contradiction. Its rational mixed ties involve
nondyadic states. Since F ≤ H₁ < C₁ < 21/50, the first failure must miss an
exact drop. Widening the boxes keeps that exact drop and the disagreement
on the same witness even above 21/50.

At 428 bits, rounding turns the exact drop of `2^(−323)` on `pairOne`
into a tie. On `false428`, the exact signed gap (lower update minus upper)
is zero. Only the upper correction rounds up, so the rounded gap is
`+2^(−323)`. Among precisions 426 through 430, only 428 reports a drop
on this tie when both boxes pass. Its [sharp guard](rational-false-428/README.md)
is `false428B`. Whether that equals P remains open.

### First failures at 424 through 426 bits

The [424-bit proof](rational-range-424/README.md#why-the-verdict-survives-rounding)
reduces a possible discrepancy to steps k/2^109 with 3 ≤ k ≤ 102.
The two endpoint errors depend on residues modulo 32. The integer
constraints force opposite residues in the only remaining case, an
exact tie. Equal errors then preserve the tie.

At each p from 424 through 426 there is a [least failing rational
guard](rational-range-424/Range424Corollaries.lean#L10) Fₚ = i/2^114 in
[Q, Low]. The [index bound](rational-range-424/Range424Next.lean#L23) is
`96(N₃ + 1,027,001) + 8,070,558 ≤ i ≤ 2^114 · Low`.
A [fixed witness](rational-range-424/Range424First.lean#L56) fails there
and at every larger guard. Its step numerator k divides i.
[New coordinates enter at Q](rational-range-424/README.md#from-the-closed-guard-to-the-next-coordinate).
The [agreement theorem](rational-range-424/Range424Next.lean#L3) assumes c < Q.

### The first failure at 427 bits

For every rational c, the [paired thresholds](rational-paired-verdict/README.md)
give agreement at 427 iff **c < F₄₂₇** and at 428 iff **c < F**. Write
`S = first428Lower = N₃` and `L = r · (S + 1,027,001)`. Then

**L < Q < F₄₂₇ = m/2^110 ≤ F = r · n ≤ H₁**.

The [improved lower bound](rational-range-424/Range424Next.lean#L30) and
[paired upper bound](rational-paired-verdict/PairedFirst.lean#L27) give
`6(S + 1,027,001) + 504,410 ≤ m ≤ 6n`.

At step r through H₁ the [two rounded checks coincide](rational-paired-verdict/PairedComparison.lean#L134).
The updates can differ. With increasing centers, either rounded drop
forces a one-sided bound on the exact rise. Freezing each pair of
neighbors in turn gives [endpoint equality under that bound](rational-paired-verdict/README.md#why-the-step-three-checks-coincide).
At F the same step-three witness misses at both precisions. It keeps
missing at every larger guard. Thus [agreement at 427 implies agreement
at every higher precision](rational-paired-verdict/PairedTransfer.lean#L48).
This proves neither the converse nor general monotonicity in precision.

Through H₁, a [427-bit disagreement](rational-paired-verdict/PairedGrid.lean#L109)
can use only step numerators 3, 5 or 7 over 2^109. On the common grid
of spacing 2^(−110), their indices are multiples of 6, 10 or 7 respectively.
The last step allows half-integer coordinates. A [fixed witness](rational-paired-verdict/PairedFirst.lean#L38)
disagrees from F₄₂₇ onward. Its direction is unspecified. If F₄₂₇ < F,
[only five or seven](rational-paired-verdict/PairedFirst.lean#L66) can fail
at F₄₂₇, even when 6 also divides m. Neither index is computed.
At 427, agreement holds through Q and failure is certain from F onward.

### The first spurious drop at 428 bits

For **c ≤ 1/2**, every false positive at 428 bits is an exact tie
with step `s = 5/2^109`. At a changed endpoint the step index can only
be three, five or seven. The [half split](rational-half-split/README.md)
forces the tie and excludes the open interval from `2^105` to `2^106`
for its magnitude. At three and seven, the signed residue supplies
[neighbor bounds](rational-half-parity/README.md) that put the magnitude
[inside that interval](rational-half-geometry-sign/README.md). For a large
negative correction the argument reflects the exact pair and swaps the
endpoints.

Put `M = 54853647272552751427537703010347` and
`U₅ = 63281117963393211722715424012369`. Below s · (M + 1) each
coordinate fits at radius M. At the changed endpoint the correction
magnitude is below `2^105` and the output magnitude is at most M.
The excluded interval then puts both magnitudes at most `2^105`,
contradicting the [arithmetic bound](rational-penultimate-arithmetic/PenultimateArithmetic.lean).

The [least failing index for spurious drops](rational-428-directions/README.md#the-lower-bound-and-the-first-grid-point)
gives **P = s · n₅** with **M + 1 ≤ n₅ ≤ U₅**. A smaller failure
would survive rounding c down to the s grid. A witness at P persists
at every larger c. This proves the global guard classification while
leaving the numerical value of P open.

### Bounds for one precision

For every c ≥ B, agreement on all compact dyadic witnesses
[requires at least **235 bits**](rational-compact-miss/README.md).
The sample’s exact decrease rounds to a tie from 214 through 234 bits.
At 235 bits the checker detects that decrease. For the
[stronger bounds](rational-precision-brackets/README.md#improved-bounds-for-one-precision-and-a-cutoff), write

* `E = r · N₃ = 259614842926741381426524816461007/2^109` and `L = r · (N₃ + 1,027,001)`
* `J = middleSpuriousGuard = E − 2745343095267/2^111` and `G = earlySpuriousGuard = E − 25/2^111`
* `A = asymmetricGuard = E + 2^(−109)`
* [`S₄₀₆ = spurious406Guard = E + 3r/4`](rational-range-422/Range406Spurious.lean#L3), `T₄₀₆ = S₄₀₆ + 2^(−215)` and `R₄₀₆ = S₄₀₆ + 2^(−133)`
* `Q = L + 8070558/2^114` and `C₁ = pairOneB = r · Nₘₐₓ`
* `Low = movingLowB = E + 25087150853441r`
* `H₁ = movingOneB = E + 305989458170013r` and `K = movingThreeB = E + 2210686588124876r`.

The guards satisfy **B < J < G < 2/5 < D < E < A < S₄₀₆ < T₄₀₆ < R₄₀₆ < E + r < E + 2r < L < Q < F₄₂₇ ≤ F ≤ H₁ < K < C₁ < C₇ < 21/50 < 1/2**.
Within this chain, the earlier products satisfy
**E + 2^(−110) < A < E + 3/2^110 < S₄₀₆ < T₄₀₆ < R₄₀₆ < E + r < E + 4/2^109 < E + 2r < E + 5r/2 < L**.
Separately, **Q < Low < H₁**. The order of Low against F₄₂₇ and F
is unknown. In the last three rows, restricted to **[Low, 1/2]**, the
[two sets of precisions coincide](rational-paired-verdict/PairedFirst.lean#L84).
Only the 427 and 428 rows may be empty. The 429 row covers
[max(Low, F), 1/2], including [H₁, 1/2].

| Guard | Necessary at one positive p | Sufficient | Uniform cutoff |
| --- | --- | --- | --- |
| B ≤ c < J | [p ≥ 235](rational-compact-miss/README.md) | [p ≥ 405](rational-range-405/README.md) | 405 suffices |
| J ≤ c < G | [p ≥ 320](rational-middle-spurious/README.md) | p ≥ 405 | 405 suffices |
| G ≤ c < S₄₀₆ | [p ≥ 405](rational-precision-brackets/README.md#four-brackets) | p ≥ 405 | [405 least](rational-range-405/Range405TailSets.lean#L50-L53) |
| S₄₀₆ ≤ c < R₄₀₆ | p ≥ 405 and p ≠ 406 | p = 405 or p ≥ 407 | [407 least](rational-range-405/Range405TailSets.lean#L50-L53) |
| R₄₀₆ ≤ c < E + r | p ≥ 405 and p ≠ 406 | [p ≥ 422](rational-range-422/Range422Agreement.lean#L27) | [≥ 407](rational-range-422/Range406Spurious.lean#L49), 422 suffices |
| E + r ≤ c < E + 2r | [p ≥ 423](rational-three-exclusions/README.md) | p ≥ 423 | [423 least](rational-range-423/Range423Agreement.lean#L39) |
| E + 2r ≤ c < Q | [p ≥ 424](rational-three-exclusions/README.md) | p ≥ 424 | [424 least](rational-range-424/Range424Next.lean#L12) |
| Q ≤ c < Low | p ≥ 424 | c < Fₚ for p = 424–428, or p ≥ 429 | [One past the last failure, or 424 if none](rational-range-424/Range424Minima.lean#L10) |
| Low ≤ c ≤ 1/2 and c < F₄₂₇ | [p ≥ 427](rational-moving-low/README.md#which-precisions-fail) | p ≥ 427 | 427 least |
| Low ≤ c ≤ 1/2 and F₄₂₇ ≤ c < F | p ≥ 428 | p ≥ 428 | 428 least |
| Low ≤ c ≤ 1/2 and F ≤ c | p ≥ 429 | p ≥ 429 | 429 least |

If F ≤ c < Low, the failures at 427 and 428 exclude every cutoff
through 428. They alone cannot exclude smaller individual precisions.

The [early witnesses](rational-early-spurious/README.md) raise the lower
bound to 405 at G once the middle witnesses exclude 214 through 319
and the quarter bound excludes smaller precisions. The
[exact sets](rational-range-405/Range405TailSets.lean#L3-L48) give both
minima on [G, R₄₀₆). The [transfer of agreement](rational-range-405/README.md#how-the-guard-changes-the-sets)
includes T₄₀₆, where the finer guard grid changes. On [R₄₀₆, E + r),
the least agreeing precision lies in [405, 422] excluding 406 and the
least cutoff lies in [407, 422].

No rational guard has 406 as its least uniform cutoff.
Below S₄₀₆, agreement at 405 extends any tail starting at 406 down
to 405. At or above S₄₀₆, [one fixed pair](rational-range-422/Range406Spurious.lean#L18) fails at 406.

On this pair, the exact update rises by 98960/2^323. The rounded updates
tie at 405 and 407 bits and fall by 524288/2^323 at 406. The
[false drop](rational-range-422/Range406Spurious.lean#L26)
occurs exactly for c ≥ S₄₀₆. There, the pair agrees at every
[p ≥ 407](rational-range-422/Range406Tail.lean#L52), so its
[least cutoff is 407](rational-range-422/Range406Tail.lean#L64). The failure at 406 gives
only a lower bound on the cutoff for all witnesses.

The [422-bit miss](rational-three-exclusions/ThreeExclusions.lean#L56)
enters at E + r and the [423-bit miss](rational-three-exclusions/ThreeExclusions.lean#L67)
at E + 2r. Write F₄₂₈ = F. Throughout [E + 2r, 1/2], the
[least individual precision](rational-range-424/Range424Minima.lean#L76)
is the first success in 424 through 429. For p = 424–428 success means
c < Fₚ. The minima differ exactly when c lies in the
[following union](rational-range-424/Range424Intervals.lean#L52) inside [Q, Low).

`[min(F₄₂₅, F₄₂₆), max(F₄₂₄, F₄₂₅)) ∪ [F₄₂₇, F₄₂₆)`.

The [classification](rational-range-424/README.md#both-minima-through-one-half)
allows either interval to be empty and the two to overlap. It assumes
no monotonicity in precision.

From Low onward, [`movingLow`](rational-moving-low/README.md) misses
at 424, 425 and 426. At H₁, `movingOne` misses at 424, 427 and 428.
Its miss at 428 alone rules out every smaller cutoff. Together with the
lower bound of 424, the two witnesses exclude every individual precision
below 429 there. The [earlier proof at K](rational-precision-brackets/README.md#two-429-bit-results)
uses `movingThree` at 425 and 426. Neither argument determines the
smallest guard for the individual result.

The [earlier 22-entry list](rational-pair-verdict/README.md#kernel-results)
`pairExceptions` remains a necessary condition below 429 from C₁.
Its entries are
`323, 330, 331, 337, 341, 342, 357, 358, 366, 375, 378, 379, 389, 393, 397, 398, 403, 407, 408, 419, 425, 426`.
Since H₁ < C₁, the new lower bound excludes the entire list there.

The [macro bounds](rational-macro-miss/README.md) remain valid special
cases. Write `Lₘ = macroMissOneB = 3 · 94679542947864866473235408207840/2^109`
and `Gₘ = macroMissB = 289443854261878612834538734617945/2^109`. Then
C₇ < Lₘ < Gₘ < 1/2. The [cutoff proof at Lₘ](rational-penultimate-verdict/README.md#a-cutoff-and-a-single-precision)
uses a miss at 428. The [single-precision proof at Gₘ](rational-half-verdict/README.md)
combines the two macro pairs covering 214 through 427 and 428 respectively
with the quarter lower bound and the upper theorem.

At one half, the [quadratic pair](rational-quadratic-miss/README.md)
ties from 214 through 421 bits and separates at 422. The
[unit drop](rational-unit-miss/README.md) reverses sign at 424 and
is detected at 426, when the [right-neighbor pair](rational-right-miss/README.md)
still ties.

### Small guards and unrestricted steps

For `0 < c ≤ 2^(−450)` and compact dyadic states, agreement with arbitrary
rational steps holds [exactly for **p ≥ 107**](rational-tiny-classification/README.md).
At every smaller positive precision, arbitrarily small steps can turn
a strict increase into a rounded drop. Compact dyadic steps give agreement
at every positive precision. The bound on c is conservative.

With compact dyadic states and compact dyadic steps, the first nonzero
guard product is `1/T`. The [first possible disagreement](rational-first-compact/README.md)
occurs at **c = 4/T**. For c < 4/T, both checks return `false` on every
witness at every positive precision. For every c ≥ 4/T, the same compact
witness gives rounded `true` and exact `false` at p = 1. This ends agreement
across all positive precisions without implying failure at every precision.
Exact safety still holds for c < M.

Without the CFL box, exact updates over all compact dyadic triples and
steps, including zero and negative steps, require
[**538 bits**](rational-dyadic-sharp/README.md#offline-replay-and-trust).

## What the restricted solver checks

Python passes one binary snapshot to Lean as a list of byte values.
[Decoding](decode/README.md) checks two exact layouts. Only `scheme.numerical_flux`
varies within each. Keep the paper's whitespace, named claim and final LF.
In the second layout replace the claims block with `"claims": {}` indented two spaces.
Lean parses the printable ASCII expression (no quotes or backslashes)
and checks that the tree reproduces its spelling byte for byte.

The [grammar](text/README.md) allows `uL`, `uR`, parentheses, `abs(E)`,
`max(E,E)`, binary `+`, `-`, `*`, division by one digit 1–9 and a single
`^2` suffix per atom. No spaces, unary signs or numeric atoms are allowed.
Lean proves compilation preserves the expression's real value.

[Discovery](discover/README.md) uses only that tree. It splits each quadrant
along |p| = |q| and tries to reduce the flux to a homogeneous quadratic
on each of the eight closed cones in both interface orientations.

* `malformed` if the layout, parsing or spelling check fails.
* `unsupported` if the syntax cannot be resolved on every cone. This gives
  no monotonicity verdict, even if rewriting the expression would help.
* `inconsistent` if resolution succeeds but F(x,x) = x²/2 fails for some real x.
* `certified` otherwise. [Pipeline.sound](pipeline/Pipeline.lean) gives a
  rational R in [0,1] and three ternary triples passing `Center.certify`.
  Lean then checks 1/2 ≤ R if the proposal is present. For either
  verdict, deleting the proposal preserves the tree and **entire certificate**
  and leaves `proposal=absent`.

[Input.checked](pipeline/Display.lean) proves by kernel reduction that
`Pipeline.run` on the supplied list equals the displayed data. The driver
checks axiom reports against `propext`, `Classical.choice` and `Quot.sound`.
I/O, Lean or report errors fail the command. Trust file selection, binary I/O,
module assembly and transport, the pinned toolchain, kernel, libraries and
output rendering. The layouts and claim semantics are manual choices.
The production `physverify.schemes` CLI checks a supplied bound in Python.
This solver covers neither general JSON nor floating-point execution.
Parser completeness, CLI equivalence and convergence remain outside the proof.

## Can point values replace the file?

Assume F(x,x) = x²/2 for all real x and a homogeneous quadratic with rational
coefficients on each of the eight closed cones, including the boundaries.
Certified files establish this promise. Using only exact values, how many
calls does a deterministic algorithm need to decide if R > 0?

* [14 rational queries](optimal/README.md) are necessary and sufficient in
  the worst case, even adaptively. Each rational position gives one rational
  value. Four axis points, two opposite-sign diagonals and eight interior
  points recover all the coefficients.
* [Eight exact field queries](paired/README.md) suffice, one per cone at an
  axis vector plus √2 times a diagonal vector. Each answer u + v√2 supplies
  two exact rationals, **16 coordinates** in all. The executable rejects
  incompatible data and requires exact pairs. Even with adaptive queries at
  arbitrary real points, a correct algorithm needs at least eight calls on
  local Rusanov. These bounds count calls, irrespective of bits or runtime.

For every certified file, [both reconstructions](observations/README.md)
agree with the flux everywhere. Equal coefficients preserve the solver's
selection among ties (here the negative center wins). Both recover the
same R and all nine entries, even at R = 0. The same proposal flag
gives the same verdict, including absence.

Finite samples cannot establish the promise. For any certified file, finite
list of extra real probes and ε > 0, **one** consistent flux g outside the
class matches both sets of answers and every extra probe simultaneously.
It satisfies g(tp,tq) = t²g(p,q) for t ≥ 0 and differs from the file flux
by less than ε on [−1,1]². Both reconstructions still return the file
certificate, yet direct discovery on this `Flux` term is `unsupported` and
its sharp radius is zero. Even if the radii coincide, the functions differ.
The proof makes no claim that the file grammar can express this term.

## From a hand-supplied counterexample to a finite search

[Checker.lean](Checker.lean) takes a manually transcribed flux tree, rational
bound and rational (λ,u,v). For the local Rusanov claim `Paper.spec` at
c = 1/2, the hand-supplied `Paper.witness` uses λ = 1. Raising the center
from 2/5 to 1/2 with both neighbors at −2/5 lowers H from 2/25 to 1/20.

`check` accepts this witness and rejects it at 1/3, with reversed slots
or with speed frozen at 2/5. Controls include λ = 2 with and without
rescaling, nonpositive λ, either triple outside the box, wrong order and
equal outputs. `eval_cast` and `H_cast` transfer the arithmetic to the reals.
By `check_iff` and `NumSpec.sound`, acceptance refutes the claim. Rejection
says nothing about other witnesses or the truth of the claim.

The [symbolic file checker](pipeline/README.md) reads two fixed layouts and
can certify a sharp radius. The
[finite rational search](rational-quadratic/README.md#recovering-the-local-rusanov-witness)
takes any Lean `Claim` and a list of rational levels. For `Paper.spec`,
`[-2/5, 2/5]` gives no witness. Adding `1/2`
recovers `Paper.witness` and refutes the proposed bound.

The miss proves H(u) ≤ H(v) for every componentwise ordered pair u ≤ v
of triples on those two physical levels at every positive real step
ratio λ satisfying λ|x| ≤ 1/2 for all six coordinates.

For local Rusanov, the [finite optimizer](rational-optimum/README.md)
gives the largest safe rational bounds **1** on `[-2/5, 2/5]` and **5/13**
on `[-2/5, 2/5, 1/2]`. The sharp bound on all real states is **1/3**.
Equality is safe throughout.

The [gap proof](rational-gap/README.md) shows that every finite cutoff
for an ordered pair exceeds 1/3. Thus every fixed finite list of rational
levels permits some rational bound above 1/3. Yet every rational proposal
c > 1/3 fails on three levels chosen for c.

On the [uniform state grid](rational-spacing/README.md) `−nh, …, 0, …, nh`
with rational `h > 0` and integer `n ≥ 1`, the sharp local Rusanov bound
is `n / (3n − 2)`, which tends to 1/3.

Decoding natural numbers as rational levels allows repeats and uneven
gaps. For each nonconstant `Flux`, prefix optima eventually become finite.
They never increase thereafter and converge to their
[real infimum](rational-limit/README.md), the sharp bound on real states.
For local Rusanov and rational `ε > 0`, a sufficient
[prefix budget](rational-modulus/README.md) is one plus the largest
encoding of −1, 1 and 1 + ε. Every prefix at least that long
gives an optimum strictly between 1/3 and 1/3 + ε.

At c = 1/2, the minimum height for a local Rusanov counterexample is
**3** when we choose states freely. Height is the largest absolute numerator
or positive denominator among the states in lowest terms.
The pinned decoder needs [**12 slots**](rational-first/README.md), counting
repeats. After 11 safe slots, +1/3 completes `[−1/3, 1/3, 1/2]`. At λ = 1
with both neighbors at −1/3, raising the center from 1/3 to 1/2
**lowers H from 1/9 to 1/12**, violating monotonicity.
The [exported witness](rational-check/half.json) gives the same drop of 1/36
at λ = 1 with both neighbors at 1/3 and the center rising from −1/2 to −1/3.

For rational c > 1/3, [`localMinHeight`](rational-minimal/README.md) gives
the least failing height. `localHeightWitness` gives a checked counterexample
using at most three states within that bound.
[`localLeast`](rational-least/README.md) gives the shortest prefix length N
admitting a counterexample. All three return `none` for rational c ≤ 1/3.

For this decoder, B ≥ 36 suffices for the largest safe bound `t_B` on the
first B slots to be finite. As B grows,
[`B(t_B − 1/3) → 4/9`](rational-rate/README.md).
For c = 1/3 + δ, safety at N − 1 and failure at N therefore give
[δN → 4/9](rational-inverse-rate/README.md) as positive rational δ tends to zero.
The least failing height h satisfies [δh² → 2/9](rational-height-limit/README.md)
independently of enumeration. For this decoder, counting repeated slots in N,
the two limits give [N/h² → 2](rational-comparison/README.md).

A **probe** starts a fresh search at one prefix length. A **candidate check**
tests one proposed witness. For local Rusanov and rational c > 1/3, all
three methods find the same least successful decoded prefix length N.

At c = 1/2, [Lean evaluations](rational-trace-cost/README.md) give N = 12.

* Linear search probes 13 lengths including zero and makes 619 checks.
* [Doubling then bisection](rational-bisect/README.md) probes 8 lengths
  and makes 483 checks.
* [Direct bisection](rational-direct/README.md) in the certified bracket
  probes 5 lengths and makes 487 checks.

The bisections share four probes. Direct bisection’s probe at length 20
requires four more checks than doubling’s probes at 1, 2, 4 and 16 combined.

Fix any positive integer A. For all rational c sufficiently close to 1/3
from above, [A times the number of candidate checks](rational-separation/README.md)
for either bisection trace is strictly less than the total for fresh
searches at just the linear misses before N.

The [direct certificate producer](rational-producer/README.md) caches the
witness at each hit and returns the one at N without searching again.
An [independent checker](rational-validation/README.md) verifies the witness
and its exact depth N, then rules out a hit at N − 1. It needs no trace.
At c = 1/2, [replay takes 91 checks](rational-certified-cost/README.md).
Discovery on the same five probes takes 260 checks with run compression
and 487 without it. Counts exclude sorting, construction, encoding and time.

At c = 1/2, [center-only discovery](rational-center-producer/README.md)
returns the same first witness at N = 12 in the same probe order
`[20, 12, 8, 10, 11]`. Skipping outer placements cuts discovery from 260
checks to 82 and independent replay from 91 to 31. On every successful
direct trace, center replay uses strictly fewer checks than center discovery.
It [saves exactly one check](rational-sharp-gap/README.md) when c > 1 and
at least three otherwise.

The sharp bound is **1/3** on all real states and **8/23** on the
[first 64 decoded slots](rational-cap/README.md). At c = 8/23,
[Lean evaluation](rational-fit/README.md#offline-replay) finds the first
failure at N = 80. The exporter reports an unsupported size even though
the real claim fails. For c > 8/23 within the [CLI limits](rational-export/README.md#export-limits),
Lean [proves the prefix and field widths fit](rational-fit/README.md).
The commands also rely on `#eval` and Python's file and process handling.

A [finite history](rational-history/README.md) of optima alone cannot
certify safety at 1 across arbitrary `Flux` expressions. One fixed flux
of radius 1 eventually gives only ones. For each finite horizon, some
flux of radius zero matches every observation through that horizon,
including early `none` entries. This example concerns neither local
Rusanov nor syntax-based methods.

A [Burgers-consistent flux `F`](rational-attainment/README.md) distinct from
local Rusanov attains its global CFL radius 1 on `[0, 1/2, 1, −1]`.
The [fixed family](rational-burgers-history/README.md)
`Gₙ(p,q) = F(p,q) + P(q)P(p−(n+1)q)`, with `P(x) = max(x,0)`, preserves
consistency and degree-two homogeneity under nonnegative scaling.
For fixed `q > 0` and `p`, eventually `n+1 ≥ p/q`, so the product vanishes.
Yet for every `c > 0`, moving from `(0,n+2,0)` to `(0,n+2,1)` lowers
the update under `Gₙ` by `λ = c/(n+2)`, forcing radius zero.

A [randomized adaptive policy](rational-mixed/README.md) can query only
exact flux values at arbitrary real pairs or any prefix’s rational optimum
value (`none` if unbounded). Each prefix uses finitely many pairs, so each
finite accepting run on `F` repeats on all `Gₙ` beyond a seed-dependent
cutoff. Under one seed law with measurable events, finite acceptance
probability on `F` cannot exceed that on every `Gₙ` by a uniform positive
margin. Sampling prefixes with full support detects each fixed `Gₙ` with
positive probability since its optimum eventually stays zero.

[Bridge.lean](Bridge.lean) identifies the independent flux, update and
monotonicity formula at every real bound and refutes 1/2. The standalone
checker and bridge neither parse JSON nor prove sharpness. Run in Bash
from `lean/` with the pinned toolchain and populated cache. The bridge
needs the combined input.

```bash
set -o pipefail
printf -v paths '%s:' .lake/packages/*/.lake/build/lib/lean
export LEAN_PATH="${paths%:}"
dir=../research/numspec-semantics
lean -j1 "$dir/Checker.lean"
cat "$dir/Checker.lean" <(echo 'noncomputable section') \
    ../research/next-paper/independent-target/full/target.lean \
    "$dir/Bridge.lean" | lean -j1 --stdin
```
