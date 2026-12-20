# Compact 427-bit Rusanov arithmetic through 13/32

[WideArithmetic427.lean](WideArithmetic427.lean) proves three results in
`NumSpec.Edge` about one update of a triple $u=(a,b,d)$. Write $B=2^{106}$,
$k=8Br$, $S=\max(|a|,|b|,|d|)$ and $f=$ `Paper.localFlux`. Let $D=f(b,d)-f(a,b)$,
$C=rD$, $H=b-C$ and $T=$ `HRounded 427 Paper.localFlux r u`. Write $P$
for [binary nearest-even rounding](../rational-operation-rounding/OperationRounding.lean)
to 427 significant bits with unbounded exponents.

The [compact dyadic conditions](../rational-dyadic-exact/DyadicExact.lean)
require power-of-two reduced denominators. The absolute numerator and
denominator are each below $10^{32}$ for a state and $10^{33}$ for the step.
Throughout, $k\ge4$ and $rS\le13/32$.

* `compactDyadic_427_wide_localize` proves that $T\ne H$ requires both
  $k\in\{5,6,7,9,11\}$ and $\min(|a|,|b|,|d|)<5/4$.
* `compactDyadic_427_wide_error` proves $|T-H|\le2^{-300}$.
* `compactDyadic_427_wide_eleven` fixes $r=11/2^{109}$ directly.
  Its proof establishes $P(C)=C$ for every permitted triple at that step.
  The public conclusion is that $T\ne H$ implies $|H|>2^{104}$.

The [step-six proof](../rational-427-extension/README.md#why-step-six-is-exact)
excludes $k=6$ throughout this box. The controls below exhibit losses
at each remaining candidate. At eleven the small field and large output
at the changed endpoint give the [exact gap](../rational-427-eleven/README.md)
needed for [verdict agreement](../rational-427-extension/README.md).

## Why the larger box fits

Scale $j$ means multiplication by $2^j$ gives an integer. The states have
scale 106 and the step has scale 109, so $k$ is an integer. From the box,
$S\le13B/(4k)\le R=13B/16$. This lies below the $16B/15$ limit of
[arith427Flux](../rational-427-arithmetic/Arithmetic427.lean). Both faces
are exact at scale 214. The [difference bound](../rational-high-arithmetic/HighArithmetic.lean)
gives $|D|\le2R^2<2^{213}$. Thus $P(D)=D$ and $T=P(b-P(C))$.

The [range estimate](../rational-dyadic-guard/DyadicGuard.lean) gives
$|H|\le S$ and $|C|\le2rS^2\le S$. At scale $j$, the inclusive limit
$2^{427-j}$ suffices for exactness since either signed endpoint is a
power of two in magnitude. The following rows each ensure $P(C)=C$ and
$P(H)=H$.

| Step $k$ | Sufficient scales for $r,D$ | Scale for $C,H$ | Inclusive limit |
| --- | --- | --- | --- |
| $4$ | 107, 214 | 321 | $B$ |
| $8,10,12$ | 108, 214 | 322 | $B/2$ |
| $k\ge13$ | 109, 214 | 323 | $B/4$ |
| $5,6,7,9,11$ with all magnitudes at least $5/4$ | 109, 212 | 321 | $B$ |

The third row includes equality since $(13/2^{109})2^{104}=13/32$.
In the last row each denominator is at most $4|\mathrm{num}|/5<B$.
The [coarser state grid](../rational-penultimate-arithmetic/PenultimateArithmetic.lean)
therefore has scale 105, giving scale 212 for both faces and $D$.

At $k=11$, $S\le13B/44$ gives $|C|\le2r(13B/44)^2=169B/704<B/4$.
Even on the full scale 323 the correction is exact. Only the final
subtraction can change the update, and it is exact through $|H|=B/4$.

For the error bound, $|C|,|H|<2^{107}$. The
[relative error estimate](../rational-round-bounds/RoundBounds.lean)
bounds $|P(C)-C|$ by $2^{-320}$. Then $|b-P(C)|\le2^{108}$ and the
last rounding adds at most $2^{-319}$. Their sum is below $2^{-300}$.

## Diagnostic controls

[replay.py](replay.py) compares Lean evaluations with the independent
[Fraction flux and update](../rational-output-family/replay.py) and
[operation trace](../rational-operation-rounding/replay.py). It checks
the step, both boxes, the maximum product, the small-coordinate test,
both faces, their difference, the correction, the update, signed errors,
the error bound and the step-eleven implication.

Let $e=1/B$ and $s$ be the largest compact dyadic at most $13B/(4k)$.
The driver rounds down on successively finer binary grids until the
next numerator would reach $10^{32}$. Any larger point on a finer grid
would also exceed the numerator budget. For every $4\le k\le14$ the
sample $(s,s,e)$ satisfies $2/5<rs\le13/32$. The signed errors below
are $T-H$ in units of $2^{-323}$.

| Triple | Steps in order | Errors in order | Changed operation |
| --- | --- | --- | --- |
| $(s,s,e)$ | $5,7,9,11$ | $+1,-1,+1,-1$ | Final subtraction |
| $(-e,-s,-s)$ | $5,7,9,11$ | $-1,+1,-1,+1$ | Final subtraction |
| $(-s,s,e)$ | $5$ | $+1$ | Correction |
| $(e,s,-s)$ | $7,9$ | $+1,-1$ | Correction |
| $(s,s,e)$ | $4,6,8,10,12,13,14$ | All zero | Neither |

At $k=11$ the endpoint is $95880481762716987458659733352075/4$.
Constant triples at $\pm B/4$ test equality in the update threshold at
steps 11 and 13. The 40 controls also cover coarse triples, each
coordinate at $5/4$ in magnitude and on either side, equality at the box
ceiling for $k=4,8,13$ and a rejected input just beyond each of those
boundaries. A final sample at $k=3$ loses one unit and fails the lower
step guard. These diagnostics supply no proof premises.

## Offline replay and trust

Use the [pinned toolchain](../../../lean/lean-toolchain) v4.30.0-rc1 and
[locked packages](../../../lean/lake-manifest.json) with Mathlib revision
`f369f66ea08e49c46a2fffaceb6699e6bef11555`. With prebuilt packages at the
indicated location, run from the repository root.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-427-wide-arithmetic/replay.py
```

The sole [parent replay](../rational-427-verdict/replay.py) loads once
and can be supplied from a cache. The suffix shares its Lean module to
reuse private proofs. The driver checks distinct reports and evaluations
and pins both byte streams for each part and their concatenation.
It runs `lean -j1` with warnings as errors and a 3600 second timeout,
requiring exit zero, empty stderr and byte-exact stdout. All four new
private helpers and all three public theorems report only `propext`,
`Classical.choice` and `Quot.sound`.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | --- | --- | --- | --- |
| Parent | 1244 | 2388 | 4323123 | 139459 |
| Suffix | 7 | 40 | 109482 | 952 |
| Combined | 1251 | 2428 | 4432605 | 140411 |

| Part | Stream | SHA-256 |
| --- | --- | --- |
| Parent | Source | `2f441083a49f7a26cc7b692ca7630916708a168460fc37ea88f5dba168fb4d3c` |
| Parent | Stdout | `49c98a965086ec072532bcccfbf5fc46004e30dac7a6eab422c97713f16708bb` |
| Suffix | Source | `2c14698c3f2a06b8880b16a8ddfcaaa19130570fe00075e83c397bb8494f048b` |
| Suffix | Stdout | `07e717833aba6f8f35fe641e2a118cff98311034d4bf33b9c4feca01316d188d` |
| Combined | Source | `cdd35f0a281bac096e271ad0655e6cbde3e71cca7057eb892ef7831600c25604` |
| Combined | Stdout | `719bdfbd7af870812e5432892eeb5b68efc1507b3d26de26b1b126593d7fe060` |
