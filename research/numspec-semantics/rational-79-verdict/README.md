# Compact verdict agreement through steps seven and nine

[Verdict79.lean](Verdict79.lean) proves that every precision $p\ge427$
gives the same Boolean answer as the [exact checker](../Checker.lean)
on every [compact dyadic witness](../rational-dyadic-exact/DyadicExact.lean)
for the local Rusanov flux whenever

$$
c<E+3/2^{109},\qquad
E=\mathtt{first428E}=3\cdot86538280975580460475508272153669/2^{109}.
$$

The rational guard $c$ can equal either new product, $E+1/2^{110}$
or $E+3/2^{110}$. The [simultaneous transition theorem](../rational-next-verdict/README.md)
includes the endpoint $E+3/2^{109}$ and extends agreement to
$c<E+4/2^{109}$. The [427-bit range theorem](../rational-57-verdict/README.md)
includes the latter product and reaches $c<E+3081003/2^{109}$.
The [step-three range proof](../rational-three-range-verdict/README.md) gives agreement for every
$p\ge428$ and $c<\mathtt{first428E}+3081003/2^{109}$.

In the later extension, the [least individual precision and least
uniform cutoff](../rational-range-424/Range424Corollaries.lean#L21)
are both 424 for $E+6/2^{109}\le c<E+3081003/2^{109}$.
This interval starts above both products studied here.

## Statements and assumptions

All names are in `NumSpec.Edge`. Write $U=2^{-109}$, so
`first428Step` is $3U$. The [agreement predicate](../rational-first-428/First428.lean)
quantifies over steps with reduced numerator magnitude and denominator
below $10^{33}$ and six state fields with the corresponding limits
$10^{32}$. All seven denominators are powers of two. Both checks use
the exact inputs, positivity test, boxes and componentwise order.
The [rounded check](../rational-operation-rounding/OperationRounding.lean)
uses nearest rounding with ties to even and unbounded exponents for
the arithmetic in the two updates. It tests for a strict drop.

| Theorem | Conclusion |
| --- | --- |
| `compactDyadic_427_through_79` | `compactDyadicAgrees p c` for $427\le p$ and $c<E+3U$ |
| `compactDyadic_427_at_seven` | Agreement at $E+U/2$ for every $p\ge427$ |
| `compactDyadic_427_at_nine` | Agreement at $E+3U/2$ for every $p\ge427$ |
| `compactDyadic_427_cutoff_through_79` | $427\in\mathtt{compactDyadicCutoffs}\ c$ for $c<E+3U$ |
| `compactDyadic_427_mem_through_79` | $427\in\mathtt{compactDyadicPrecisions}\ c$ for $c<E+3U$ |
| `compactDyadic_427_bracket_through_79` | A least agreeing precision exists in $[235,427]$ for $\mathtt{compactMissB}\le c<E+3U$ |

The step-seven product lies below the [asymmetric guard](../rational-asymmetric-miss/README.md)
$A=E+U$ and the step-nine product lies above it. Both fall in the
[stronger bracket](../rational-precision-brackets/README.md) **[405, 427]**
for $\mathtt{earlySpuriousGuard}\le c<E+3U$.
See the [guide](../README.md#bounds-for-one-precision)
for the larger ranges. The argument uses no monotonicity in precision.

## Proof

The [step-three proof](../rational-E-verdict/README.md) covers every
$p\ge428$ throughout the interval and step $3U$ at 427 bits. At 427,
steps at most $2U$ fit the [one-third box](../rational-high-verdict/README.md)
where both verdicts are false. For equal centers, [outer monotonicity](../rational-outer-order/README.md)
rules out a drop. Otherwise the centers increase strictly and the
remaining steps satisfy $r\ge4U$.

Suppose the verdicts differ. Write $\Delta=H_r(v)-H_r(u)$.
Both endpoints fit at $13/32$. The [wide error bound](../rational-427-wide-arithmetic/README.md)
gives an error of at most $2^{-300}$ per endpoint. Thus
`threeLocGap` gives $|\Delta|\le2^{-299}$ even if one comparison ties.
Some endpoint must change. It has a field of magnitude below $5/4$
and $r=kU$ with $k$ among 5, 6, 7, 9 and 11.
[Step six](../rational-427-extension/README.md#why-step-six-is-exact)
is exact. The [step-eleven gap](../rational-427-eleven/README.md)
is at least $2^{-219}$.

For the other steps, the last three columns give product offsets from
$E$ in units of $U$. Each magnitude is at most $T$ by
[`ext427_grid`](../rational-427-extension/Extension427.lean).
The successor product is at least $E+3U$.

| $k$ | $T$ | Mesh $h$ | Offset at $T-h$ | Offset at $T$ | Offset at $T+h$ |
| --- | --- | --- | --- | --- | --- |
| 5 | $51922968585348276285304963292201$ | 1 | $-7$ | $-2$ | 3 |
| 7 | $74175669407640394693292804703145/2$ | $1/2$ | $-3$ | $1/2$ | 4 |
| 9 | $57692187317053640317005514769113/2$ | $1/2$ | $-3$ | $3/2$ | 6 |

Step five still fits at $E-2U$, so `ext427_drop` applies. At seven
and nine fix **both** neighbors at the changed endpoint. Outer
monotonicity bounds the signed gap $g$ between the two centers with
these neighbors by $\Delta$. The [sign theorem](../rational-79-centers/README.md)
needs compactness only for the centers and puts them on the same
side of zero. For negative centers, reverse the pair and send
$(a,b,d)$ to $(-d,-b,-a)$. Both exact signed gaps are unchanged.
No reflection law for rounded arithmetic is needed.

With positive centers all four fixed-comparison fields are compact.
The centers are $T-m/2,T$ with $m\in\{1,2\}$. The scaled gap
$2g/r$ is at least $-19/20$. Since $2/(r2^{299})<1/20$, the
[neighbor motion](../rational-79-motion/README.md) at the opposite
center costs $2(\Delta-g)/r\le1$. The small neighbor moves by at most
two units of $2^{-106}$. The far neighbor has half-grid indices
$m\le k'\le K\le8$. Only a small left neighbor requires $K=k'$.
The [474 integer cases](../rational-79-certificate/README.md)
all give $|\Delta|>2^{-299}$, a contradiction.

## Independent controls

[replay.py](replay.py) checks exact `Fraction` calculations against Lean.
Five evaluations test guard order and the three consecutive products
at each of steps three, five, seven and nine. They test box admission
at each product and rejection $2^{-215}$ below it, separately from
membership in the strict interval. The [inherited step-seven pairs](../rational-E-verdict/README.md#transition-controls)
remain in the primary replay.

The other 24 evaluations use step nine, $B=2^{106}$, $q=2^{-323}$
and $T,h$ from the table. Each pair runs at 427, 428 and 429 bits,
both directly and after reflection with reversed endpoints. Each
checks both boxes and both verdicts at $E+3U/2$ and $2^{-215}$
below it. Below the product one box fails. At the product both pass.

* Compare $(X/B,T-h,h-T)$ with $((X+1)/B,T,h-T)$.
  The signed gap in units of $q$ is $9(B+2)X-5B^2+18TB+9$.
  At $X=-12620165975605483819344956355744$ the gap is negative.
  Increasing the start by one makes it positive. Both updates are
  exact at all three precisions.
* Compare $(T-h,T-h,y)$ with $(T,T,1/B)$ for $y=1/B$ and $y=0$.
  Both gaps exceed $3/8$. At 427 bits only the final subtraction
  changes an output. It adds $q$ to the upper result and adds $q$
  to the lower result only for $y=1/B$. Reflection exchanges the
  errors and negates them. Both updates are exact at 428 and 429.

These examples distinguish agreement of verdicts from exactness of
individual updates. They supply no premises to the proof.

## Offline replay

Use the [pinned toolchain](../../../lean/lean-toolchain) and prebuilt
packages. From the repository root, with `LEAN_PACKAGES` set to the
absolute packages directory, run

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-79-verdict/replay.py
```

The driver runs the [primary replay](../rational-E-verdict/replay.py)
once and slices the [extension prefix](../rational-427-extension/replay.py)
from both streams. The [branch helper](../rational-three-localization/replay.py)
checks dependency identity, a single cached call and loader restoration.
[`checked_stage`](../rational-shared-precision/replay.py) reconstructs
each branch and the final stage. Only the centers, motion and certificate
suffixes join the primary, in that order. Private lemmas remain in scope
in one Lean module. Each stage and assembly checks unique commands,
byte counts and SHA-256 hashes.

The six private and six public declarations report only `propext`,
`Classical.choice` and `Quot.sound`. The [verifier](../rational-diagnosis/replay.py)
runs `lean -j1 -DwarningAsError=true --stdin` with a 3600-second timeout.
Success requires exit zero, empty stderr and byte-exact stdout.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | --- | --- | --- | --- |
| Primary | 1364 | 2857 | 5340278 | 153863 |
| Extension prefix | 1318 | 2691 | 4985343 | 148392 |
| Centers suffix | 9 | 66 | 103458 | 1291 |
| Motion suffix | 9 | 8 | 38747 | 1020 |
| Certificate suffix | 9 | 20 | 24758 | 1678 |
| Combined prefix | 1391 | 2951 | 5507241 | 157852 |
| Verdict suffix | 12 | 29 | 83904 | 1421 |
| Full module | 1403 | 2980 | 5591145 | 159273 |

| Part | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Primary | `270c4322067fc8e7037d3e7f083057c224b35303de0590c79f7df2839bf14dff` | `8295040420c71f38bcaf7a72e70686f708f4a2ad6b354897e12282b7634ebf4f` |
| Extension prefix | `0ac5b418ecb90f80f94dd313b6ed43ef74ed1615af6d89932f445120e77b1348` | `74c6be7f2a3830d6de596d3df1385b63e6a510a192a98e1541c1ec154be3a5cd` |
| Centers suffix | `088c0aeecca11ddac64473608bb59da2e0c8ba152174ddf8c7dcbdc58fcfc106` | `82f0e33d7c8313cea5c79ba9270d2551cfdae728dcd27a195dc04ade525f0bdb` |
| Motion suffix | `80b615a8329dafcb2206b121f23db250fe487dd4c7380b568ed1f8c20f6ee083` | `5c62fb3e02512bbba4f2910a5cd0606a53150d65f12a10cb3dcb83ecea760361` |
| Certificate suffix | `28152e6671684972291a3ae8a6f3711566b9f2b285325804c5d8bce2f9e2e5d2` | `4ab2e7c23070ce123ca0e7aad1b3e7c383f4fd8ce1bbf0a49244d10d3a5b6ccf` |
| Combined prefix | `b5f7f6d6bbc9e31c662d353cb90cc115d7825908d09784da8e4f4c9934c669bc` | `be3fa4d1aa13f06750cea93145433eaf9ca14b249276cc10e2237d587ae4711e` |
| Verdict suffix | `863371ef12a4927e1b2ffd2087ca4be086d47c45ebc6879cbebeeb7b31d10368` | `0806a34af1eb8dc27fae053e7438f293bf656d779446c0004901d5c161ea5208` |
| Full module | `1261a664234232d0df0c5401bb24afad8d419c0bd0767f0bc4b7c78ab5812e9f` | `fb2c8c4b790e159194b30c10a2741f866e397ae0106a99fbabd3d168f0c694d4` |
