# Two guard thresholds for 428-bit verdict errors

[Directions428.lean](Directions428.lean) compares the [exact checker](../Checker.lean)
with the [operation-rounded checker](../rational-operation-rounding/OperationRounding.lean)
at 428 significant bits for the local Rusanov flux. Both require a positive
step $s$, the box condition $s|x|\le c$ on all six fields, componentwise
order and a strict decrease in the update
from the lower triple to the upper one. The guards are exact. Each rounded
operation uses nearest with ties to even and unbounded binary exponents.
All witness quantifiers below range over [compact dyadic witnesses](../rational-dyadic-exact/DyadicExact.lean).

## What happens at each guard

For **every rational guard** $c$, `compactDyadic_428_directions` gives the
following classification. A missed drop means exact true and rounded false.
A spurious drop means exact false and rounded true.

| Guard | Universal verdict agreement | Some missed drop | Some spurious drop |
| --- | --- | --- | --- |
| $c<F$ | Yes | No | No |
| $F\le c<P$ | No | Yes | No |
| $P\le c$ | No | Yes | Yes |

There are two fixed, distinct witnesses. One misses a drop throughout
$[F,\infty)$ and the other reports a spurious drop throughout $[P,\infty)$.
Their steps are $3/2^{109}$ and $5/2^{109}$ respectively. The result
allows other witnesses to agree. Verdict agreement alone need not recover
the [exact updates](../rational-dyadic-guard/README.md).

The [first disagreement](../rational-first-428/README.md) occurs at
$F=3i/2^{109}$ for `First428 i`. By [the persistent miss theorem](../rational-427-verdict/README.md#a-single-persistent-miss),
it is a missed drop. Put $r=5/2^{109}$. The first spurious drop occurs at
$P=rn$ for `FirstPlus428 n`. The proved order includes

$$
F\le C_1=\mathtt{pairOneB}<21/50<rM<rL\le P\le rU
=\mathtt{false428B}<39/80<1/2.
$$

Here $M=54853647272552751427537703010347$, $L=M+1$ and
$U=63281117963393211722715424012369$. The two upper bounds are sharp
for the explicit witnesses [One](../rational-pair-verdict/README.md)
and [false428](../rational-false-428/README.md) respectively. The [moving witness](../rational-precision-brackets/README.md)
gives $F\le\mathtt{movingOneB}<C_1$, so One cannot attain $F$.
Neither global index is computed. Whether $P=\mathtt{false428B}$ remains open.
The [427-bit extension](../rational-427-extension/README.md)
proves universal agreement for every $p\ge427$ below $\mathtt{first428E}$,
including $D=\mathtt{compactGuardNext}(2/5)$. With $E=\mathtt{first428E}$,
the [step-three range proof](../rational-three-range-verdict/README.md) gives
$E+3081003/2^{109}\le F$. The [427-bit range theorem](../rational-57-verdict/README.md)
gives agreement from 427 bits for $c<E+3081003/2^{109}$.

## Why step five is necessary through half

`compactDyadic_plus428_localization` applies to **each** false positive
with $c\le1/2$. Let $H$ denote the exact update, $B=2^{106}$ and $q=2^{-323}$.
The rounded acceptance gives all common guards. Exact rejection therefore
means $H(u)\le H(v)$. For steps at most $2/2^{109}$ both triples fit the
box at $1/3$, where the [rounded check cannot accept](../rational-verdict-sharp/README.md).
[Equal centers](../rational-outer-order/README.md) likewise exclude a drop.
Thus the centers increase strictly. Write $b-H$ for the signed correction
at an endpoint with center $b$.

At least one endpoint changed, since the rounded order is strictly reversed.
Keep that endpoint and widen the boxes to half. The
[arithmetic lemma](../rational-penultimate-arithmetic/PenultimateArithmetic.lean)
gives a step $k/2^{109}$ with $k\in\{3,5,7\}$, a neighbor of magnitude
below $5/4$ and a strict lower bound $B/2$ on either the correction
magnitude or the output magnitude at that endpoint.

The [half split](../rational-half-split/README.md) forces an exact tie
$H(u)=H(v)=h$ and excludes $B/2<|h|<B$. Suppose $k=3$ or $7$.

* If the upper correction exceeds $B/2$, the split gives $h/q=4j+1$ for
  some integer $j$. [Parity](../rational-half-parity/README.md) gives a
  small neighbor at $v$, specifically the right one when the center
  exceeds two. [Exact geometry](../rational-half-geometry-sign/README.md)
  puts $|h|$ inside the excluded interval.
* If the lower correction is below $-B/2$, the residue is $-h/q=4j+1$.
  Use $(R(v),R(u))$ with $R(a,b,d)=(-d,-b,-a)$. Compactness and both boxes
  persist. The new pair is ordered with strictly increasing centers.
  Since $H(R(z))=-H(z)$, the new upper correction exceeds $B/2$.
  Applying parity and geometry to this pair gives the same contradiction.
  Only the exact update needs reflection.

Thus every such false positive has an exact tie and $k=5$. We make no
corresponding individual classification above half.

## The lower bound and the first grid point

Suppose a false positive occurs at $c<rL$. Every field has magnitude below $M+1$. The
[coordinate lemma](../rational-first-428/First428.lean) bounds its
magnitude by $M$ after cancellation of $r$. An integer fits immediately.
For a noninteger the reduced denominator is at least two and the absolute
numerator is below $10^{32}$, so its magnitude is below $10^{32}/2\le M$.

With the small neighbor at the changed endpoint, the
[flux bound](../rational-high-arithmetic/HighArithmetic.lean) puts the
correction magnitude at most

$$
T(M)=r(7M^2+4M+4)/4 < B/2.
$$

`compactDyadic_plus428_order` also proves $T(M+1)>B/2$. This marks the
limit of a sufficient estimate only. Since $rM\le1/2$, the
[range lemma](../rational-dyadic-guard/DyadicGuard.lean) gives $|h|\le M<B$.
The excluded interval forces $|h|\le B/2$. Neither magnitude satisfies
the strict lower bound, a contradiction. Hence $c\ge rL$.

`BadPlus c` asserts existence of a false positive. The explicit tie at
$rU$ makes the set of failing natural indices nonempty.
`compactDyadic_firstPlus428` uses `Nat.find` to obtain its least member
$n$. By `FirstPlus428.bounds`, $L\le n\le U$.

* If a smaller rational guard admits a false positive, it is below half.
  Its step is $r$ and $m=\lfloor c/r\rfloor\ge L$. Applying the same
  coordinate lemma with $m$ keeps all six fields boxed at $rm$.
  Both verdicts persist. Thus `compactDyadic_plus428_floor` gives a
  failing grid point $rm\le c<rn$, contradicting minimality.
* At $rn$, `FirstPlus428.witness` fixes the witness before quantifying
  over larger guards. Widening both boxes preserves both Booleans.
  `FirstPlus428.bad_iff` therefore gives $\mathtt{BadPlus}(c)\iff P\le c$
  without an upper restriction.

## Independent controls

[replay.py](replay.py) compares exact Fraction arithmetic with Lean.
Two controls check $T(M)$ and $T(L)$ and their strict comparisons with
$B/2$. The other 52 combine both explicit witnesses in both orientations
at the same 13 guards. With $e=2^{-215}$ these guards are

* $C_1-e,C_1,C_1+e$ and $21/50$
* $rM,rL-e,rL,r(L+1/2)$
* $rU-e,rU,rU+e,1/2,1$.

For each witness step $s$ the driver checks $m=\lfloor c/s\rfloor$,
the product $sm$ and both cell inequalities. The
[Fraction oracle](../rational-state-classification/replay.py) checks all
four common guards, the exact and rounded updates at both endpoints
and both verdicts. Reflection switches which box fails immediately
below each witness boundary. No control evaluates a classical choice.

## Pinned offline replay

Use the [toolchain pin](../../../lean/lean-toolchain) and
[locked packages](../../../lean/lake-manifest.json). From the repository
root, with the package directory set to an absolute prebuilt location, run

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project python3 -B research/numspec-semantics/rational-428-directions/replay.py
```

The [427-bit primary](../rational-427-verdict/replay.py) runs once. Its
first 3732746 source bytes and 126799 transcript bytes supply the
[penultimate prefix](../rational-penultimate-verdict/replay.py).
The [branch helper](../rational-three-localization/replay.py) checks
each suffix with `checked_stage`, verifies one call to its cached parent
and checks restoration of the loader and replay function.

[CrossRound](../rational-cross-round/replay.py) is reconstructed on the
prefix. Its two streams must equal the primary slices
`[3969148:4029368]` and `[133205:134488]`. Only HalfSplit uses this
prefix plus CrossRound as its cached parent. The other three branches
use the prefix directly. The joint module appends just False428,
HalfSplit, HalfParity and HalfGeometrySign to the complete primary, in
that order.

Each pin checks both streams and the inventory of unique reports and
evaluations. The final stage reports all 21 declarations including seven
private helpers. The three natural constants use no axioms. The remaining
reports list only `propext`, `Classical.choice` and `Quot.sound`.
The [offline verifier](../rational-diagnosis/replay.py) uses one Lean
thread with warnings as errors and a 3600 second timeout. It requires
exit zero, empty stderr and byte-exact stdout.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Verdict427 primary | 1244 | 2388 | 4323123 | 139459 |
| Penultimate prefix | 1132 | 2088 | 3732746 | 126799 |
| CrossRound | 10 | 42 | 60220 | 1283 |
| HalfSplit parent | 1142 | 2130 | 3792966 | 128082 |
| False428 | 13 | 32 | 129268 | 1327 |
| HalfSplit | 6 | 28 | 39831 | 783 |
| HalfParity | 4 | 30 | 37598 | 570 |
| HalfGeometrySign | 6 | 41 | 39679 | 848 |
| Joint parent | 1273 | 2519 | 4569499 | 142987 |
| Directions428 | 21 | 54 | 128622 | 2242 |
| Full module | 1294 | 2573 | 4698121 | 145229 |

| Part | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Verdict427 primary | `2f441083a49f7a26cc7b692ca7630916708a168460fc37ea88f5dba168fb4d3c` | `49c98a965086ec072532bcccfbf5fc46004e30dac7a6eab422c97713f16708bb` |
| Penultimate prefix | `6ea66cf8a12c2da285afac3a4f6b410e75bf29429423b706faaf87d3df45b5d3` | `d57f8b7d65067950198ec883950ce18b379f80e8ec2fdef3a95360216d286db3` |
| CrossRound | `d48a073ba27178413f18528e9e3ee85801a4e0ed75ff40ed1fe87db6052f8217` | `39adeb5236c06f3c37a8651fec48e5382912d2864ffbdc6157198b9938506b1b` |
| HalfSplit parent | `8fe2ec7ee3034f3421d99c21c0a4a83cf24d0b78accc76143bab5f11fc7f9d34` | `43743b97c3fc8d5a3b78da74d2e4a2092af6e170a8565e8eb986a32b2d53cb4d` |
| False428 | `44e3354a629aabe087a7f5b197f05f459b4d40ed4add9d1e458cc7f0d0dbe80b` | `260672c3c4ffef46ca22638140eeaf1d883b463d6ad9576c005a0e10dde3a098` |
| HalfSplit | `9a5ea0eb2cf923a6b719d1cc1d82744d4dc1417001cb99a19eff03ee438d8333` | `45807ddd032620ba6d9f099a4f891db174a1af3925ee22772f9f727a2efd2120` |
| HalfParity | `de20b98c1a2656a5447646000735beae491cefd062fa78ba26bc74d09070272c` | `dd214a8a4b473939dcfbaac67a7fd086a0832041511cfaa2ecf330892207deba` |
| HalfGeometrySign | `a376a81b36dc8daaf819f3f2c313bc111c462097fe8c74232da7d59fc9023397` | `8304ba228bfc67b4e5f7f576f4a6a1176aac5cfbe5acb5ed79dc85a5f24617b7` |
| Joint parent | `555695169bc6ec505ec64a8af5e9439bcd568fc93c77566d4b2d17991d6b2778` | `12611a04e9edb59180c88bdc34c29636d628ba89388a30a7521af9f685a1b253` |
| Directions428 | `a6f1682245c3d568625101e49c773ca306cf4815a3793e197dfd0115df0ec921` | `f4f34367704e2cbdccdba88ac752ecd847dc0d25055236cefa557a9084d873b7` |
| Full module | `ff1c1301880f62a68dfb1cc03d738f02a83a7502f9435f658bfc6810a343eaa6` | `cd67216883435257e76060b7dacfb96a18cd364ed82b88e00bd586573978f9e7` |
