# Compact verdict agreement across 1,027,000 step-three indices

[ThreeRangeVerdict.lean](ThreeRangeVerdict.lean) proves agreement
for **every $p\ge428$ and $c<r(S+1027001)$**. The
[427-bit range theorem](../rational-57-verdict/README.md) covers the same
interval for **every $p\ge427$**.
Both statements cover every [compact dyadic witness](../rational-dyadic-exact/DyadicExact.lean)
for the local Rusanov flux. Write

$$
S=\mathtt{first428Lower}=86538280975580460475508272153669,\quad
K=1027000,\quad T=S+K,\quad B=2^{106},\quad
r=\mathtt{first428Step}=3/(8B),\quad E=rS,\quad q=2^{-323}.
$$

The bound here includes $rT$ and stops short of $r(T+1)=L$. The
[moving witness](../rational-precision-brackets/README.md#the-first-failure-at-428)
combines with this bound to give
$S+1027001\le n\le S+305989458170013$ for every `First428` index $n$.

For this comparison of guards, write $Q=L+8070558/2^{114}$ for
[`range424Next`](../rational-range-424/Range424Contact.lean#L3).
The later [`compactDyadic_424_through_next`](../rational-range-424/Range424Next.lean#L3)
gives agreement for every $p\ge424$ and $c<Q$, including $c=L$.
[`First428.range424_next_lower`](../rational-range-424/Range424Next.lean#L37)
raises the lower bound to $S+1027001+84069$, so agreement at 428 includes $Q$.
The exact index remains open. For 424 through 426 the agreement
theorem requires $c<Q$.

## Statements

The two verdict results in `NumSpec.Edge` are

```lean
theorem First428.range_lower {n : ℕ} (h : First428 n) : first428Lower + 1027001 ≤ n

theorem compactDyadic_428_through_range {p : ℕ} (hp : 428 ≤ p) {c : ℚ}
    (hi : c < first428Step * (↑(first428Lower + 1027001 : ℕ) : ℚ)) : compactDyadicAgrees p c
```

The [exact check](../Checker.lean) and [rounded check](../rational-operation-rounding/OperationRounding.lean)
test positivity, closed boxes and componentwise order exactly. Both require
a strict decrease in the update. The rounded operations use nearest rounding
with ties to even and unbounded exponents. Agreement concerns the Boolean
answer. The two update values can differ. The reduced numerator magnitude
and denominator must each be below $10^{33}$ for the step and $10^{32}$
for every state field. Each denominator must be a power of two.

## Signed exact drop

The reusable statement has no precision, rounding or disagreement premise.
The frozen neighbors must come from the same endpoint. The small-neighbor
condition is strict.

```lean
theorem compactDyadic_three_range_signed {l s d L t D x y : ℚ}
    (hl : MarginState l ∧ |l| ≤ (first428Lower : ℚ)+1027000)
    (hd : MarginState d ∧ |d| ≤ (first428Lower : ℚ)+1027000)
    (hL : MarginState L ∧ |L| ≤ (first428Lower : ℚ)+1027000)
    (hD : MarginState D ∧ |D| ≤ (first428Lower : ℚ)+1027000)
    (hs : MarginState s ∧ |s| ≤ (first428Lower : ℚ)+1027000)
    (ht : MarginState t ∧ |t| ≤ (first428Lower : ℚ)+1027000)
    (ol : l ≤ L) (od : d ≤ D) (lt : s < t)
    (side : (x = l ∧ y = d) ∨ (x = L ∧ y = D))
    (small : |x| < 5/4 ∨ |y| < 5/4)
    (drop : H Paper.localFlux first428Step (L,t,D) < H Paper.localFlux first428Step (l,s,d)) :
    |H Paper.localFlux first428Step (l,s,d)| < 2^106 ∧
    |H Paper.localFlux first428Step (L,t,D)| < 2^106 ∧
    H Paper.localFlux first428Step (L,t,D) - H Paper.localFlux first428Step (l,s,d) <
      -2/2^323
```

Write $u=(l,s,d)$, $v=(L,t,D)$, $H$ for the exact update at $r$ and
$\Delta=H(v)-H(u)$. [Outer monotonicity](../rational-high-geometry/HighGeometry.lean)
bounds the change at fixed neighbors $(x,y)$ above by $\Delta<0$.
The [center bounds](../rational-three-range-geometry/README.md) force
$0<s$ or $t<0$. In the latter case we use $(-D,-t,-L)$ and $(-d,-s,-l)$
with neighbors $(-y,-x)$. Reflection negates the exact updates and
exchanging endpoints preserves $\Delta$. The absolute bounds return in
reverse order.

For positive centers put $h=t-s$ and $W=2(H(x,s,y)-H(x,t,y))/r$.
The center bounds give $S-K<s<t\le T$, $W<h(5K+5-3h)$ and $W<3K^2$.
The cost of moving the neighbors at the other center is
$W+2\Delta/r<W$. The [motion bound](../rational-three-range-motion/README.md)
places both far fields in $[-s,-T+11K)$ and gives small fields $X/B$
and $(X+n)/B$ of magnitude at most three. The centers therefore set both
speeds, including ties. Since $B<T-11K<S-K<T<11B/10$, each
[endpoint magnitude](../rational-three-range-endpoint/README.md) is below $B$.

The centers and far fields have magnitude above $10^{32}/2$ and so
are integers. Write them as $S+a,S+b,c-S,d'-S$ respectively. Then
$h=b-a$, $|b|\le K$, $|a+b|\le2K-h$ and $1066n\le1000W$ gives
$0\le n<3K^2$. Let $e=-1$ for small left and $e=1$ for small right.
In the first case $m=d'-c=0$. In either case put

```text
Q = hB − en
A = 30h(c − 2(a+b)) − 110h + 15m(2b+c+d') + 32n
R = 5h² + n²(A + eh(22 + 15(a+b)))
J = AB² + 2n(11 + 15b)B − 15en² + 30QX.
```

If $-2q\le\Delta<0$, the [unit reduction](../rational-three-range-gap/README.md)
gives $J=-5$ and $n>0$. Thus $|J|\le10$, so the
[residue bound](../rational-three-range-size/README.md) gives $|R|<Q$.
The [integer obstruction](../rational-three-range-obstruction/README.md)
now rules out $J=-5$. This proves $\Delta<-2q$ without enumerating indices.

## From a missed drop to agreement

Suppose the [first failing index](../rational-first-428/README.md) satisfies
$n\le T$. The persistent witness from [`First428.missed`](../rational-427-verdict/README.md#a-single-persistent-miss)
has an exact drop at $rT$ that the rounded check misses. Equal centers
contradict [outer monotonicity](../rational-outer-order/README.md).
Both boxes widen to $1/2$. At least one update changed, so the
[arithmetic lemma](../rational-penultimate-arithmetic/PenultimateArithmetic.lean)
supplies a neighbor of magnitude below $5/4$ at that endpoint.

The signed result gives $\Delta<-2q$. The [error bound](../rational-three-range-endpoint/README.md#rounding-error)
applies separately to the two original triples. Each error has magnitude
at most $q$, so the rounded gap is still negative. This makes the rounded
check true, a contradiction. Hence $S+1027001\le n$. Monotonicity of
the grid product and `First428.below` give the stated interval for all
steps. No monotonicity in precision or reflection of rounded updates is used.

## Controls outside the proof

[replay.py](replay.py) compares Python Fraction calculations with Lean at
428 and 429 bits. It checks both exact and both rounded outputs, the signed
gaps, compact fields, order and the two box thresholds. The verdict checks
include reversed and repeated endpoints. Each example also runs with
reversed, negated fields and exchanged endpoints. The probes include
$rT$, $r(T+1)$, each pair's own threshold and one $2^{-215}$ step
below each of these guards.

* For $b=2,K$, take $a=b-\max(1,\lfloor7b/10\rfloor)$ and centers
  $S+a,S+b$. The small numerator increases by one from zero or one.
  The far field starts at $-S-a$, tying the first speed. On the right it
  stays fixed. On the left it increases by $\max(1,\lfloor b/8\rfloor)$.
  An integer calculation checks the Fraction update in units of $q$.
  One more fixed-right pair uses $b=K+1$ at the excluded successor.
* For $X=-54086425609737787797192670096048$ the pair
  $(X/B,S,1-S)$ and $((X+5)/B,S+1,1-S)$ gives $\Delta=-85q$.
* The exact tie $(2-S,S-2,-3/2)$ and $(3-S,S+1,-3/2)$ lies outside the
  small-neighbor hypothesis. Both checks reject it.
* The [exterior pair](../rational-pair-verdict/README.md) `pairOne`
  needs a guard larger than $r(T+1)$. Its gap $-q$ rounds to a tie at
  428 bits and remains a drop at 429 bits.

## Offline replay and trust

Use the [pinned toolchain](../../../lean/lean-toolchain) with its
[prebuilt dependencies](../../../lean/lake-manifest.json).
From the repository root, set `LEAN_PACKAGES` to the absolute package
directory and run

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
flock -x /tmp/numspec-boundary-E-launch.lock uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-three-range-verdict/replay.py
```

The driver calls the [step-seven replay](../rational-seven-next/replay.py)
once. It checks the [direct parent](../rational-next-verdict/replay.py)
prefix and supplies that same pair of byte strings to each sibling.
The obstruction driver calls its dependency `PRIMARY`. A temporary loader
also exposes it as `PARENT` after checking object identity. The branch
checks require one cached replay per sibling and restore the loaders.
[Stage reconstruction](../rational-shared-precision/replay.py) compares
both streams. Only the verified suffixes follow the complete step-seven
stream, in the order below.

Lean checks the proofs in one module. Each of the seven new declarations
has a separate axiom report listing only `propext`, `Classical.choice` and
`Quot.sound`. The evaluations supply diagnostics. Neither their answers
nor the Python calculations are proof premises. The
[verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 5400-second timeout.
It requires exit zero, empty stderr and byte-exact stdout.

| Stream | Axiom reports | Evaluations | Source bytes | Expected stdout bytes |
| --- | --- | --- | --- | --- |
| Direct parent | 1486 | 3493 | 6883645 | 171295 |
| Step seven | 1519 | 3546 | 7084026 | 175044 |
| Obstruction | 7 | 10 | 15187 | 793 |
| Size | 7 | 25 | 27096 | 889 |
| Endpoint | 4 | 16 | 20289 | 595 |
| Gap | 7 | 22 | 58751 | 800 |
| Geometry | 9 | 62 | 110680 | 1308 |
| Motion | 10 | 31 | 62401 | 1290 |
| Joint prefix | 1563 | 3712 | 7378430 | 180719 |
| Verdict suffix | 7 | 48 | 167735 | 962 |
| Full replay | 1570 | 3760 | 7546165 | 181681 |

| Stream | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Direct parent | `a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a` | `47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a` |
| Step seven | `0d3d2ff14ec7b158ea579276deb36e122e8bc8783219817611c3889e58532ed8` | `6d079c0e64540b3692d3a35251852e30b63b9d8040df2b0505db08229d8cbcac` |
| Obstruction | `0c2915f9222c7a3c3f94ef199e6fb7d4f61047929b07841053c000f1ebb0c30b` | `9aece91b1eeb447c84608d949f7140b31ece3819c2ff2e5bdde7edea92a50de3` |
| Size | `a2b15f79a2f8a26ab7171bac543019adea1aea90ef0d45380cd783390f8930c5` | `52f0c5ce822328cf0f5fb50eaba5d019ce8b6adaee099942276a2e64f84cf184` |
| Endpoint | `4db02fe6474ccfe53294e2cec2295e24821426e55a4b314380e14e28267ddc85` | `316ed492ecc5d43207c26b0ff293da0eea0495d56478664d86e835230a5f731a` |
| Gap | `5c95c45069eaa7651a3b2311124d0dd6de9dc0ad725b6b286552920b5ed50e8c` | `ac88a4d9c014f8619c19a2934c3a790ac4111fcfa7dccd7e345c072bbcab8fab` |
| Geometry | `f9b15d1bbca889ad8074dab74e4fa164c61c46ed6a3c22e5a23ec0a615e114ff` | `d61200467427c65c8a4a17cc828153b3509db97abf96a22fd3c76e32519bbd32` |
| Motion | `2294e1a77cb3b82d43eba4f14366447ec3062daee97d5c46f1b7e630a3968736` | `6c49d890adf03439558a868039b81ef5a2cccda30c033444933e5ca661d8364a` |
| Joint prefix | `d9f6cdb44facf8c57e72ac03038af61ca7d7ee7712c4e8cc71f4496495f79534` | `c6f61ac659c53d9941dc63e16991c073b622522c840124fbf55084b81927cfe3` |
| Verdict suffix | `3890d838f38095f0766bc70a6211f0be7fdcdc82d87f1b3d560104b3b42bee60` | `c1da6ab7e09cd40b77050ea529660ef0470b129bd2ef58f0eb8eb48fd002a6d6` |
| Full replay | `f56fe16e2683a907e5431f4e3053091dcf299c1f5337486ab8d6546809e92422` | `cc4a743bd2e8fe996ad6621bc1cca0176759b8f79a575b0befa7c4de53eeb86e` |
