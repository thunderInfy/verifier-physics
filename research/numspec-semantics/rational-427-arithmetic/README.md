# Local Rusanov update losses at 427 bits

[Arithmetic427.lean](Arithmetic427.lean) proves three theorems in
`NumSpec.Edge` for a single triple $u=(a,b,d)$ and step $r$.
The [compact dyadic](../rational-dyadic-exact/DyadicExact.lean) assumptions
require power-of-two reduced denominators. The absolute numerator and
denominator are both below $N=10^{32}$ for each state and below $10^{33}$
for the step. All three results assume $r>2/2^{109}$ and
$r\max(|a|,|b|,|d|)\le 2/5$.

Write $B=2^{106}$, $k=8Br$, $f=$ `Paper.localFlux`, $D=f(b,d)-f(a,b)$,
$C=rD$ and $H=b-C$. Let $P$ denote [binary nearest-even rounding](../rational-operation-rounding/OperationRounding.lean)
at 427 significant bits with unbounded exponents.

* `compactDyadic_427_faces` proves simultaneous exactness of both computed
  faces and $P(D)$. The remaining update is $T=P(b-P(C))$.
* `compactDyadic_427_localize` proves that $T\ne H$ requires either $k=3$
  and $\min(|a|,|b|,|d|)<5/2$, or $k\in\{5,6,7,9,11\}$ and
  $\min(|a|,|b|,|d|)<5/4$. The center counts here. The
  [428-bit result](../rational-penultimate-arithmetic/README.md) requires a
  small neighbor.
* `compactDyadic_427_error` proves $|T-H|\le 2^{-300}$.

The [verdict proof](../rational-427-verdict/README.md#agreement-from-427-bits)
combines these necessary conditions and the two endpoint error bounds
with the [six exact gaps](../rational-427-secant/README.md).
The [extension](../rational-427-extension/README.md) gives agreement
for every $p\ge427$ and $c<\mathtt{first428E}$, even if an update changes.

## Where the bits go

Scale $j$ means that multiplying by $2^j$ gives an integer. The compact
bounds give scale 106 for states and 109 for the step. Hence $k$ is an
integer at least 3. Each field magnitude is bounded by
$R=16B/(5k)\le U=16B/15$.

The field subtraction has scale 106 and magnitude at most $2U$.
The squares, square sum and speed product have scale 212 and magnitude
at most $2U^2$. These intermediates and their binary shifts fit. The
[face bound](../rational-dyadic-sharp/DyadicSharp.lean) gives
$3U^2/2<2^{213}$ at scale 214, enough for the face subtraction.

For the difference, write $G(x,y)=\max(|x|,|y|)(x-y)$. Then

$$
D=(d^2-a^2)/4+(G(b,a)+G(b,d))/2.
$$

If both neighbors have magnitude at least $5/4$, their denominators are
below $B$ since $4N<5B$. They have scale 105. Cancellation of the center
square gives scale 213 for $D$ by [highArithCoarse](../rational-high-arithmetic/HighArithmetic.lean).
Now $|D|\le 2U^2<2^{214}$. Otherwise a neighbor has magnitude below 2,
so the same file's `highArithSmall` gives
$|D|\le(7U^2+4U+4)/4<2^{213}$, enough even at scale 214.

Let $S=\max(|a|,|b|,|d|)$. The [range lemma](../rational-dyadic-guard/DyadicGuard.lean)
gives $|H|\le S$, and $|C|\le2rS^2\le S$. At scale $j$, a magnitude at
most $2^{427-j}$ fits, including either signed endpoint since a power of
two uses one significant bit. When both $C$ and $H$ fit, rounding fixes
$C$ first and then $H$. The proof exhausts the integer interval from 3
through 12 and treats the remaining tail together.

| Step $k$ | Sufficient grid information | Scale of $C,H$ | Inclusive limit |
| --- | --- | --- | --- |
| $k\ge13$ | Original grids | 323 | $B/4$ |
| $4$ | Step at scale 107 | 321 | $B$ |
| $8,10,12$ | Step at scale 108 | 322 | $B/2$ |
| $5,6,7,9,11$ | All magnitudes at least $5/4$ give scale 105 for states and 212 for $D$ | 321 | $B$ |
| $3$ | All magnitudes at least $5/2$ give scale 104 for states and 210 for $D$ | 319 | $4B$ |

In the last row the reduced denominators are below $2N/5<B/2$.
Each limit covers $R$ in its row. The contrapositive gives the localization.

Finally, $|C|,|H|<2^{107}$. The [relative error bound](../rational-round-bounds/RoundBounds.lean)
gives $|P(C)-C|\le2^{-320}$, including zero. Thus $|b-P(C)|\le2^{108}$
and the final rounding adds at most $2^{-319}$. Their sum is below
$2^{-318}$, which suffices for the stated bound.


## Exact controls

[replay.py](replay.py) compares Lean with the independent
[Fraction flux](../rational-output-family/replay.py) and
[operation trace](../rational-operation-rounding/replay.py). Each case
checks the step and box guards, both exact and rounded faces, the raw
and rounded difference, the exact and rounded correction, $H$, $T$ and
the signed error $T-H$.

For $3\le k\le13$, take $e=1/B$ and let $s$ be the largest compact
state in the box. The driver rounds $R$ down on successively finer binary
grids until the next numerator would reach $N$. A finer grid with a
permitted numerator cannot improve the last value. The following errors
are in units of $2^{-323}$.

| Triple | Step $k$ in order | Signed errors in order | Changed operation |
| --- | --- | --- | --- |
| $(s,s,e)$ | $3,5,7,9,11$ | $-1,+1,-1,+1,-1$ | Final subtraction |
| $(-e,-s,-s)$ | $3,5,7,9,11$ | $+1,-1,+1,-1,+1$ | Final subtraction |
| $(-s,s,e)$ | $3,5$ | $-1,+1$ | Correction |
| $(e,s,-s)$ | $7$ | $+1$ | Correction |
| $(s,s,e)$ | $4,6,8,10,12,13$ | All zero | Neither |

The 35 cases include 13 changed updates. All sampled $k=6$ updates are
exact. The [step-six proof](../rational-427-extension/README.md#why-step-six-is-exact)
now excludes every such loss, even in the larger $13/32$ box.
The remaining cases cover coarse triples, a fine center with coarse
neighbors, equality at both field thresholds, constant triples at
$\pm B,\pm B/2,\pm B/4$, the excluded lower step $k=2$ and three
out-of-box inputs. Exact equality to the box ceiling $2/5$ is impossible
for a dyadic product. The cases at $k=3,13$ include the next integer
magnitude above the box.

## Replay and trust

Use the [pinned toolchain](../../../lean/lean-toolchain) v4.30.0-rc1 and
[locked packages](../../../lean/lake-manifest.json) with Mathlib revision
`f369f66ea08e49c46a2fffaceb6699e6bef11555`. With prebuilt packages in
the indicated absolute directory, run from the repository root.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-427-arithmetic/replay.py
```

The driver loads the sole [parent](../rational-penultimate-verdict/replay.py)
once and appends the suffix in the same Lean module to reuse private
lemmas. It also accepts a cached parent. Each part and the combined
module have pinned byte counts and SHA-256 hashes for source and expected
stdout, with distinct reports and evaluations checked separately.
The verifier runs `lean -j1` with warnings as errors and a 3600 second
timeout. It requires exit zero, empty stderr and byte-for-byte stdout
agreement. The eight private helpers and three public theorems each
report only `propext`, `Classical.choice` and `Quot.sound`. The
Fraction controls supply no premises to the proofs.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | --- | --- | --- | --- |
| Parent | 1132 | 2088 | 3732746 | 126799 |
| Suffix | 11 | 35 | 79417 | 1316 |
| Combined | 1143 | 2123 | 3812163 | 128115 |

| Part | Stream | SHA-256 |
| --- | --- | --- |
| Parent | Source | `6ea66cf8a12c2da285afac3a4f6b410e75bf29429423b706faaf87d3df45b5d3` |
| Parent | Stdout | `d57f8b7d65067950198ec883950ce18b379f80e8ec2fdef3a95360216d286db3` |
| Suffix | Source | `29bc07643c881365fd9a65e9570d24815110ab1a7e9a929dbc22801304ff0016` |
| Suffix | Stdout | `ec2b2c2613b3bec164b0c70db7c7ae1134a5d83b9ecf3fe099cc98ce998c65c5` |
| Combined | Source | `7f6a2f39a1e945dabbbaab7c6e953e2c34b999f54c8c328ee05d1b545572e578` |
| Combined | Stdout | `e240fa4bdba122a2502341e18cbcaacf8943e85be2617bbdc6699c788716be26` |
