# Local Rusanov arithmetic at 428 bits

[PenultimateArithmetic.lean](PenultimateArithmetic.lean) proves four results in
`NumSpec.Edge`. Write $u=(a,b,d)$, $f=$ `Paper.localFlux`,
$D=f(b,d)-f(a,b)$ and $H=b-rD$. The [rounded update](../rational-operation-rounding/OperationRounding.lean)
uses binary nearest-even rounding with unbounded exponents at each arithmetic
operation. States and steps are [compact dyadics](../rational-dyadic-exact/DyadicExact.lean).
Their reduced denominators are powers of two. Both denominator and absolute
numerator are below $10^{32}$ for states and $10^{33}$ for the step.

Let $B=2^{106}$, $N=10^{32}$, $k=8Br$ and $S=\max(|a|,|b|,|d|)$.
The first result needs only compact dyadic states. The rest require a compact
dyadic step with $k>2$ and the indicated box $rS\le c$.

| Theorem | Box bound $c$ | Conclusion |
| --- | --- | --- |
| `compactDyadic_penultimate_faces` | None | Both rounded faces and their rounded difference are exact. |
| `compactDyadic_penultimate_arithmetic` | $1/2$ | A changed update requires $k\in\{3,5,7\}$, $\min(\lvert a\rvert,\lvert d\rvert)<5/4$ and $\max(\lvert rD\rvert,\lvert H\rvert)>B/2$. |
| `compactDyadic_penultimate_error` | $1/2$ | The absolute update error is at most $2^{-300}$. |
| `compactDyadic_penultimate_small` | $2/5$ | A changed update requires $k\in\{3,5\}$ and $\min(\lvert a\rvert,\lvert d\rvert)<5/4$. |

The localization results give necessary conditions for loss. This stage
makes no sufficiency or checker verdict claim at 428 bits.
[`compactDyadic_penultimate_verdict`](../rational-penultimate-verdict/README.md)
combines these bounds with the [exact gap](../rational-penultimate-secant/README.md)
for increasing centers. For $k>2$ and ordered triples in the $2/5$ box
with strictly increasing centers, a changed endpoint forces an exact
increase exceeding both errors together. The verdict theorem covers
all compact dyadic witnesses at every $p\ge428$ for $c\le2/5$.
At 427 bits the [localization](../rational-427-arithmetic/README.md)
allows six step indices and a small center. The
[verdict proof](../rational-427-verdict/README.md#agreement-from-427-bits)
handles all six.

## Proof

Scale $j$ means multiplication by $2^j$ gives an integer. States have scale
106 and the step has scale 109, so $k$ is an integer. Both terms of a face
and their intermediate operations fit in 427 bits. The
[face bound](../rational-dyadic-sharp/DyadicSharp.lean) gives magnitude at
most $3N^2/2$, and the [corner estimates](../rational-high-arithmetic/HighArithmetic.lean)
give $|D|\le 2N^2$. Both bounds are below $2^{214}$, so scale 214 gives
exact faces and difference. Writing $R=$ `RN 428`, the remaining computation
is $R(b-R(rD))$.

The correction and exact update have scale 323. Both round exactly through
magnitude $B/2$, including either signed endpoint since a power of two uses
one significant bit. Each bit saved in the scale doubles this magnitude limit.

* The [guard range](../rational-dyadic-guard/DyadicGuard.lean) gives
  $|H|\le S$, and $|rD|\le 2rS^2\le S$. For $k\ge8$ the half box gives
  $S\le B/2$. At $k=7$ the $2/5$ box gives the same bound. At $k=4,6$
  the step has scale 108, so scale 322 suffices and $S\le B$.
* If both neighbors have magnitude at least $5/4$, their denominators
  are below $B$ since $4N<5B$. They have scale 105. Canceling the center
  square gives scale 213 for $D$ by `highArithCoarse`. Scale 322 for the
  last two operations suffices for every $k\ge4$.
* At $k=3$ and $|b|\ge2$, all three states then have scale 105. The faces
  have scale 212, hence the last two operations have scale 321 and fit
  below $2^{107}$. For $|b|\le2$, the two rectangles with radii $(N,2)$
  and $(2,N)$ give $|D|\le N^2+2N$. Now $|rD|+2<B$, so scale 322 suffices.

For the error bound, `guard_sizes` gives $|rD|,|H|<2^{107}$. The correction
is exact through $B/2$ and [relative rounding error](../rational-round-bounds/RoundBounds.lean)
bounds its error by $2^{-321}$ throughout. Thus $|b-R(rD)|\le2^{108}$.
A second application gives total error at most
$2^{-321}+2^{-320}\le2^{-300}$.

## Controls and offline replay

[replay.py](replay.py) compares the Lean operations with an independent
[Fraction trace](../rational-operation-rounding/replay.py) and the
[exact flux formula](../rational-output-family/replay.py). Its 18 controls
cover $k=3$ through $8$, a small center between coarse neighbors, the $5/4$
threshold, both inclusive magnitude limits, the half box boundary and a
point just outside it. For $m=N-1$ and $x=m/B$, the largest positive
compact state with denominator $B$, the triples $(-m,m,x)$ and $(m,m,x)$
at $k=3$ isolate correction loss and final rounding loss respectively.
Both errors have magnitude $2^{-323}$. Other samples include changes inside
the $2/5$ box at $k=3,5$ and a change at $k=7$ outside that tighter box.

Use the [pinned toolchain](../../../lean/lean-toolchain) v4.30.0-rc1 and
[locked packages](../../../lean/lake-manifest.json) with Mathlib revision
`f369f66ea08e49c46a2fffaceb6699e6bef11555`. From the repository root,
set `LEAN_PACKAGES` to the absolute directory of prebuilt packages.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-penultimate-arithmetic/replay.py
```

The sole [parent](../rational-high-verdict/replay.py) runs once. The driver
appends the stage in the same Lean module to reuse private proofs. It checks
unique reports and evaluations, lengths and SHA-256 hashes on both streams.
Lean checks the proofs with warnings as errors. Each of the ten helpers and
four public theorems reports only `propext`, `Classical.choice` and
`Quot.sound`. The samples supply no proof premises. Verification requires
exit zero, empty stderr and byte-for-byte expected stdout.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 1034 | 1557 | 2737383 | 114607 |
| Suffix | 14 | 18 | 44813 | 1661 |
| Combined | 1048 | 1575 | 2782196 | 116268 |

| Part | Stream | SHA-256 |
| --- | --- | --- |
| Parent | Source | `1db2c46bdce49f3f0e364c665359c80cc48fb5a7cc5181a82cb4ee43193fb0ff` |
| Parent | Stdout | `8cdd424119424e087821a3b6f39a52dbb012e290d60f8b88962bccb38107b160` |
| Suffix | Source | `81fb87407e49398537daa1f4287aad7d99193b4efb8cb66a3d2580a0e519f2ab` |
| Suffix | Stdout | `793f725fdc2a20e6dd588ada5fe27dd1b8f471b27a3eb5158e68204158deb438` |
| Combined | Source | `7046889396c9dc269a005a092b8e8adf17f3ca215312281075f9e19ae35c7445` |
| Combined | Stdout | `f5a316b80e64b7ae00df122cc7dd4496bb1558b8cd070702550f5aaa89a69811` |
