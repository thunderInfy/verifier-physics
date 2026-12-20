# Local Rusanov verdicts at step index five

[FiveVerdict.lean](FiveVerdict.lean) rules out a verdict disagreement at
428 bits for [compact dyadic witnesses](../rational-dyadic-exact/DyadicExact.lean)
with $r=5/2^{109}$ and $c\le 21/50$. Both results are in `NumSpec.Edge`.
Write $u=(a,b,d)$, $f=$ `Paper.localFlux`, $D=f(b,d)-f(a,b)$ and $H=b-rD$.
The [operation model](../rational-operation-rounding/OperationRounding.lean)
rounds to nearest with ties to even and unbounded exponents. Write $R$ for
its 428-bit rounding function.

* `compactDyadic_five_arithmetic` proves that on compact dyadic states in
  the $21/50$ box, the operation-rounded update equals $R(H)$. The
  correction $rD$ is exact. The final subtraction can round.
* `compactDyadic_five_verdict` proves equality of the rounded and exact
  Boolean checkers for every such witness and every $c\le 21/50$,
  including inputs that fail a guard. Both verdict values occur.

The step index is $2^{109}r$. The [localization proof](../rational-three-localization/README.md)
uses the index-five result to show that every disagreement through
$21/50$ must have index three. The [first guard theorem](../rational-first-428/README.md)
then finds the first failure on that grid. The
[direction theorem](../rational-427-verdict/README.md#excluding-spurious-drops)
identifies every disagreement through $21/50$ as a missed exact drop.

## Exact correction

Set $B=2^{106}$ and $S=(21/50)/r=84B/125$. Every coordinate in the box
has magnitude at most $S$. Scale $j$ means that multiplication by $2^j$
gives an integer. The [parent proof](../rational-penultimate-arithmetic/PenultimateArithmetic.lean)
gives exact faces and difference, with $D$ at scale 214. The step has scale
109, so $rD$ has scale 323.

* With both neighbor magnitudes at least $5/4$, the compact numerator
  bound forces their power-of-two denominators below $B$. Canceling the
  center square gives scale 213 for $D$. The
  [coarse difference and guard bounds](../rational-high-arithmetic/HighArithmetic.lean)
  give scale 322 for $rD$ and magnitude at most $B$.
* With either magnitude below $5/4$, the same arithmetic estimates give
  $|rD|\le r(7S^2+4S+4)/4 < B/2$. Scale 323 suffices here.

Both cases fit in 428 bits, including powers of two on the boundary.
Consequently the only possible change is at $R(H)$. The parent's loss
criterion now implies that a changed endpoint has $|H|>B/2$ and a neighbor
of magnitude below $5/4$.

## Why rounding preserves a strict drop

[Monotonicity of rounding](../rational-round-bounds/RoundBounds.lean)
excludes a spurious drop. Missing an exact strict drop would require a
rounded tie and at least one changed endpoint. For a negative changed
update, reflect each triple by $(a,b,d)\mapsto(-d,-b,-a)$ and exchange the
two triples. The [reflection identity](../rational-high-geometry/HighGeometry.lean)
negates $H$. Oddness of rounding preserves the tie, and the exchange
preserves coordinate order and the direction of the drop.

The changed endpoint now has $H>B/2$. Since $R(49B/100)<R(B/2)$, the tie
forces the other exact update above $49B/100$ too. Increasing the outer
coordinates gives $H\le H(S,b,S)=b+rS(S-b)$. For $b\le 2$ this is at most
$2+rS^2<49B/100$. Thus both centers exceed two.

At the changed endpoint, if both neighbors were at most two, then

$$
H\le H(2,b,2)=b-rb(b-2)\le S(1-rS)+2rS<B/2.
$$

The middle inequality follows from $(S-b)(1-r(S+b)+2r)\ge0$. Thus one
neighbor exceeds two, and the other has magnitude below $5/4$. In
particular both are at least $-2$.

Hold these two neighbors fixed as the center increases from $s$ to $t$.
The two secant estimates from `highGeom_secant` give
$2(D(t)-D(s))\le(4S+4)(t-s)$. Since $r(4S+4)<2$, the update cannot
decrease. Increase the outer coordinates before this comparison if the
changed endpoint is the upper triple, or afterwards if it is the lower
triple. Outer monotonicity then contradicts the exact strict drop.

## Controls and offline replay

[replay.py](replay.py) uses independent Python fractions for the
[exact flux](../rational-output-family/replay.py), the
[rounded trace](../rational-operation-rounding/replay.py) and the
[guards and verdicts](../rational-state-classification/replay.py).
Four arithmetic controls check the faces, difference, correction and
updates. For $t=\lfloor16B/25\rfloor$ and $x=(10^{32}-1)/B$, both
$(t,t,x)$ and its reflection have exact corrections and final errors of
magnitude $2^{-323}$. Ten witness controls include equal centers, ties,
changes at either or both endpoints, a failed ordering guard and strict
drops. With $m=\lfloor S\rfloor$, moving a center from $m$ to $m+1$
crosses the box boundary. The controls also set $c=rm$ for exact equality
at the guard.

Use the [pinned toolchain](../../../lean/lean-toolchain) v4.30.0-rc1 and
[locked dependencies](../../../lean/lake-manifest.json) with Mathlib
revision `f369f66ea08e49c46a2fffaceb6699e6bef11555`. From the repository root
set `LEAN_PACKAGES` to the absolute prebuilt packages directory.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-five-verdict/replay.py
```

The driver loads the [sole parent](../rational-penultimate-arithmetic/replay.py)
once and appends this stage in the same Lean module to reuse private proofs.
It checks inventories, byte counts and SHA-256 digests for all three parts.
The inherited verifier runs Lean with one thread, warnings as errors and
a 3600-second timeout. Success requires exit zero, empty stderr and
byte-exact stdout. All eleven private helpers and both public theorems
report only `propext`, `Classical.choice` and `Quot.sound`. The controls
supply no proof premises.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 1048 | 1575 | 2782196 | 116268 |
| Suffix | 13 | 14 | 30547 | 1484 |
| Combined | 1061 | 1589 | 2812743 | 117752 |

| Part | Stream | SHA-256 |
| --- | --- | --- |
| Parent | Source | `7046889396c9dc269a005a092b8e8adf17f3ca215312281075f9e19ae35c7445` |
| Parent | Stdout | `f5a316b80e64b7ae00df122cc7dd4496bb1558b8cd070702550f5aaa89a69811` |
| Suffix | Source | `032d40557c34688e33def2ad923f0fe891cfbddbfc244c5fe0132b87d718841f` |
| Suffix | Stdout | `0eb61e4b75394a6063b198fe57a5b6976be8a8742859ee3b9a5b04846bd1e934` |
| Combined | Source | `24adc128f4a497106268a9a2f2b7865ddab2a2ff6537753abc8e3bb05630acc9` |
| Combined | Stdout | `5bc6f6a4b9530ea72d97d14ac8b4cf9ae532f8856b78e1289396901af2fc599a` |
