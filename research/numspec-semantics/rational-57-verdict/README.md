# Compact dyadic verdict agreement from 427 bits

[Range57Agreement.lean](Range57Agreement.lean) proves that for **every
precision $p\ge427$** the [rounded](../rational-operation-rounding/OperationRounding.lean)
and [exact](../Checker.lean) local Rusanov checks agree on every
[compact dyadic witness](../rational-dyadic-exact/DyadicExact.lean) whenever

$$
c < r(S+1027001) = E+3081003U.
$$

Here $U=2^{-109}$, $r=3U$, $S=\mathtt{first428Lower}$ and $E=rS$.
Step $k$ means $kU$. The box admits a field at equality with its product.
The theorem includes $E+15U/2$ at seven, $E+8U$ at five and the last
step-three product $r(S+1027000)$. The strict upper bound leaves
$r(S+1027001)$ out. The proof gives no new lower bound on the
[first failure at 428 bits](../rational-first-428/README.md).

The result concerns Boolean verdicts. The numerical updates can change.
The proof treats 427 bits separately and uses the
[428-bit range theorem](../rational-three-range-verdict/README.md)
directly at higher precisions. It assumes no monotonicity in precision.

## Public results

In `NumSpec.Edge` the main theorem is

```lean
theorem compactDyadic_427_through_range {p : ℕ} (hp : 427 ≤ p) {c : ℚ}
    (hi : c < first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ)) :
    compactDyadicAgrees p c
```

The corollaries below share the prefix `compactDyadic_427_range_`.

| Suffix | Result |
| --- | --- |
| `seven`, `five`, `last` | Agreement for every $p\ge427$ at the three included products above, respectively |
| `cutoff` | $427\in\mathtt{compactDyadicCutoffs}\ c$ throughout the open interval |
| `mem` | $427\in\mathtt{compactDyadicPrecisions}\ c$ throughout the open interval |
| `bracket` | The least individual agreeing precision lies in $[235,427]$ when also $\mathtt{compactMissB}\le c$ |
| `asym_bracket` | The bracket narrows to $[320,427]$ when also $\mathtt{asymmetricGuard}\le c$ |

The lower bounds come from the [compact](../rational-compact-miss/README.md)
and [asymmetric](../rational-asymmetric-miss/README.md) examples. The
[precision brackets](../rational-precision-brackets/README.md)
raise the lower bound to 320 at $\mathtt{middleSpuriousGuard}$,
405 at $\mathtt{earlySpuriousGuard}$, 423 at $E+r$ and 424 at $E+2r$.
The [424-bit corollary](../rational-range-424/Range424Corollaries.lean#L21)
matches the last lower bound. For $E+2r\le c<r(S+1027001)$, the least
individual precision and least uniform cutoff are both 424.

## Steps five and seven

At 427 bits [step three](../rational-three-427-verdict/README.md#step-three)
already covers the open interval, and [step nine](../rational-nine-next/README.md)
reaches $801/2000$. Steps at most $2U$ reject, as do ordered pairs
with equal centers. Both checks use the same positivity, order and
box tests. For the remaining wide steps, suppose their strict comparisons differ.

1. [Reduction](Range57Reduction.lean) rules out six by exactness and
   eleven by separation. A changed endpoint has a small field. Reflecting
   each triple by negating and reversing it, then exchanging endpoints,
   preserves both signed gaps. We can therefore use positive increasing
   centers $s<t$ at five or seven with exact upper minus lower update
   at most $2^{-299}$.
2. Put $B=2^{106}$, $R=16B/(5k)$ and $T=R+3081006/k$. The guard gives
   $|z|\le T$ for all six fields. The [bridge](Range57Bridge.lean)
   freezes both neighbors at one endpoint. [Geometry](../rational-57-geometry/README.md)
   places the centers near $R$. The [motion bound](../rational-57-motion/README.md)
   controls the cost of moving the neighbors in order. The small field
   moves from $X/B$ to $(X+n)/B$ with $n\ge0$. The far field stays near
   $-R$ and can move only on the left. The center supplies both speeds,
   including equality.
3. The [integer data](Range57Data.lean) use $(M,P)=(1,2^{106})$ at five
   and $(2,2^{105})$ at seven. Compactness puts centers and far fields on
   the $1/M$ mesh. The [gap identity](../rational-57-gap/README.md) writes
   the signed change as $Gq$ for integer $G$ and $q=2^{-323}$.
4. Both boxes fit at $13/32$. At each end the [rounding proof](../rational-57-round/README.md)
   bounds the error by $2q$. Thus disagreement requires $|G|\le4$.
   The [size bound](../rational-57-size/README.md) forces the integer
   quotient to vanish. The [residue proof](../rational-57-quotient/README.md)
   then gives $k\mid G$, hence $G=0$.
5. [Localized comparison](Range57Verdict.lean) uses the **same** step
   and side at both endpoints. Each rounded update applies the same grid
   rounding to the exact value followed by the same final rounding.
   The grid width is $q$ at seven with the far field on the left and $2q$
   otherwise. Equal exact updates therefore stay equal even at a midpoint,
   contradicting the proposed disagreement.

## Independent checks

[The driver](replay.py) uses exact Python fractions and rounds each
operation to the nearest binary value with ties to even. Lean evaluates
both faces, their difference, the correction, the final update and the
actual checks. It compares them with these independent values. The driver
also checks reduced field and step sizes, dyadic denominators, order and
box admission at each pair's threshold and one $2^{-215}$ cell below.
It probes the last step-three product, the cell below the limit and the
limit itself on these examples only.

The following rows are compact witnesses with a moving far left field.
Gaps are upper minus lower in units of $q$.

| Step | Admission guard | Exact gap | Rounded gap at 427 |
| --- | --- | ---: | ---: |
| 5 | $E+18U$ | 0 | 0 |
| 5 | $E+63U$ | 575 | 576 |
| 5 | $E+48U$ | 1225 | 1224 |
| 7 | $E+29U/2$ | 0 | 0 |
| 7 | $E+155U/2$ | 1757 | 1757 |

Other compact pairs put a fixed far field on either side, with a speed
tie at the lower center. The sampled products are shown as offsets
$(c-E)/U$. The last two columns refer to the compact mesh near the limit.

| Step | Earlier transition | Last admitted | First excluded |
| --- | ---: | ---: | ---: |
| 5 | 8 | 3080998 | 3081003 |
| 7 | 15/2 | 6162003/2 | 3081005 |

Each pair also runs in reversed reflected order. The exterior
[`pairOne`](../rational-pair-verdict/README.md) loses its one-unit drop
at both 427 and 428 when admitted. Its guard exceeds the limit.
These 38 witness evaluations include reversed-order and identical-state
rejection checks. Six more evaluations check constants and product
inequalities. Eight synthetic grid midpoints exercise both parity choices
on positive and negative inputs. The midpoint inputs make no claim about
attainable compact states. None of these finite checks proves the interval.

## Offline replay

Use the pinned Lean toolchain and prebuilt packages. From the repository
root, set `LEAN_PATH` to the colon-separated absolute package library
directories if they are outside the usual `lean/.lake/packages` tree.

```sh
flock -x /tmp/numspec-boundary-E-launch.lock uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-57-verdict/replay.py
```

The driver assembles the [primary replay](../rational-three-427-verdict/replay.py)
once. It passes the first 6,883,645 source bytes and 171,295 output bytes
to the [common parent](../rational-next-verdict/replay.py) cache for each
sibling. Only the checked sibling suffixes enter the joint module.
The driver checks command uniqueness, counts, lengths and SHA-256 values
of both streams. The table gives cumulative inventories at the main
boundaries.

| Through | Axiom reports | Evaluations | Source bytes | Output bytes |
| --- | ---: | ---: | ---: | ---: |
| Primary | 1614 | 4130 | 8647718 | 188232 |
| Six siblings | 1657 | 4627 | 9550735 | 195106 |
| Reduction | 1670 | 4641 | 9577865 | 196490 |
| Agreement | 1683 | 4679 | 9784105 | 197978 |

Lean runs with `-j1 -DwarningAsError=true --stdin` and a 5,400-second
timeout. Success requires exit zero, empty standard error and byte-exact
standard output. Each declaration in the five local files has a
`#print axioms` check. The field projection `r57A` uses only `propext`.
The other reports list `propext`, `Classical.choice` and `Quot.sound`.
The kernel checks the proofs. Python supplies replay assembly and finite
controls.
