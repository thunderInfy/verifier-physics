# Agreement from 427 bits and missed drops at 428 bits

[Verdict427.lean](Verdict427.lean) compares the [exact](../Checker.lean)
and [operation-rounded](../rational-operation-rounding/OperationRounding.lean)
local Rusanov checks on [compact dyadic witnesses](../rational-dyadic-exact/DyadicExact.lean).
For a rational guard $c$, a true verdict requires a positive step $r$,
$r|x|\le c$ for all six coordinates, componentwise order $u\le v$ and
a strict decrease from the update at $u$ to the update at $v$.
Both checks use exact guards. Only the second rounds each arithmetic
operation to nearest with ties to even and unbounded binary exponents.

| Range | Guarantee on compact dyadic witnesses |
| --- | --- |
| $c<D=\mathtt{compactGuardNext}(2/5)$ | Every $p\ge427$ agrees with the exact check. |
| $D\le c<E=\mathtt{first428E}$ | [Every $p\ge427$ agrees](../rational-427-extension/README.md). |
| $E\le c<E+15/2^{110}$ | [Every $p\ge427$ agrees through the simultaneous step-three and step-nine product](../rational-three-427-verdict/README.md). |
| $E+15/2^{110}\le c<E+3081003/2^{109}$ | [Every $p\ge428$ agrees](../rational-three-range-verdict/README.md). |
| $c\le21/50$ | At 428 bits every rounded true verdict is exact. |
| $c\ge F$ | One fixed witness gives exact true and rounded false at 428 bits throughout this range. |

Here $F$ is the [first failing guard](../rational-first-428/README.md).
We know $2/5<D<E<E+15/2^{110}<E+3081003/2^{109}\le F\le C_1=\mathtt{pairOneB}<21/50$.
At 428 bits agreement holds precisely for $c<F$. The first failure
misses an exact drop. A [separate proof](../rational-false-428/README.md)
shows that the exact tie `false428` gives a false positive at 428 bits
iff $c\ge\mathtt{false428B}$. The [two-threshold theorem](../rational-428-directions/README.md)
places the first spurious drop at $21/50<P\le\mathtt{false428B}$. Every
disagreement on $[F,P)$ misses a drop. Both directions occur on distinct
witnesses for all $c\ge P$. Neither global threshold has been evaluated.

## Excluding spurious drops

Write $H$ for the exact update and $R$ for its operation-rounded version.
Suppose the rounded check accepts and the exact check rejects at 428 bits.
[Localization](../rational-three-localization/README.md) forces
$r=3/2^{109}$, both boxes, componentwise order, a strict center increase
and a neighbor of magnitude below $5/4$ at a changed endpoint.
Since all shared guards pass, $H(u)\le H(v)$ and $R(v)<R(u)$.

Widen both boxes to $21/50$. The [rounding proof](../rational-cross-round/README.md)
forces a tie $H(u)=H(v)=H_*$ and puts exactly one correction magnitude
$|b-H_*|$ at or below $2^{105}$, where $b$ is the corresponding center.
It also excludes $2^{105}<|H_*|<2^{106}$. The
[geometry proof](../rational-cross-geometry/README.md) puts $|H_*|$
strictly inside that very interval. This contradiction proves
`compactDyadic_428_sound`. Thus `compactDyadic_428_disagreement` gives
exact true and rounded false for **every** disagreement in this range.

The [rational mixed ties](../rational-cross-geometry/README.md#rational-controls)
satisfy the geometric hypotheses, but their centers have odd denominator
factors. The [scalar rounding examples](../rational-cross-round/README.md#synthetic-scalar-ties)
prescribe corrections directly. Neither supplies a compact dyadic
counterexample.

## A single persistent miss

Fix any `h : First428 n` and put $F=\mathtt{first428Step}\cdot n$.
By `h.bounds`, $F\le C_1<21/50$. The witness from `h.witness` disagrees
at $F$, so its exact check accepts there. Only the boxes read the bound.
`guard_widen` keeps both true for all $c\ge F$. Reusing the same
disagreement at each such $c$ forces the rounded check to reject.

* `First428.missed` puts the existential witness **before** the universal
  quantifier over rational guards. Its step is $3/2^{109}$.
* `First428.missed_iff` says some compact witness misses an exact drop at
  428 bits iff $F\le c$, for every rational $c$. A miss is a disagreement,
  so `h.bad_iff` gives necessity.

The proof never computes $n$. The [explicit witness One](../rational-pair-verdict/README.md)
starts missing at $C_1$ and gives the upper bound on $F$. Equality is open.

## Agreement from 427 bits

`compactDyadic_427_verdict` proves `compactDyadicAgrees p c` for
$427\le p$ and $c\le2/5$. The [previous theorem](../rational-penultimate-verdict/README.md)
covers $p\ge428$. At 427 bits a failed guard makes both checks false.
For $0<r\le2/2^{109}$ the size bounds put both triples in the $1/3$ box,
where [neither check can accept](../rational-verdict-sharp/README.md).
[Equal centers](../rational-outer-order/README.md) also preclude a drop.

For increasing centers and larger steps, unchanged endpoints preserve
the comparison. If either changes, [localization at 427 bits](../rational-427-arithmetic/README.md)
gives a coordinate of magnitude below $L$ at that endpoint. For
$r=k/2^{109}$ the possibilities are $k=3$ with $L=5/2$, or
$k\in\{5,6,7,9,11\}$ with $L=5/4$. The center itself can qualify.
The [six gap estimates](../rational-427-secant/README.md) give
$H(v)-H(u)\ge2^{-219}$. Each endpoint error is at most $2^{-300}$.
Since $2\cdot2^{-300}<2^{-219}$, neither comparison gives a drop.

With $T=2^{215}$ the [guard grid](../rational-guard-grid/README.md)
gives $D=(\lfloor 2T/5\rfloor+1)/T=2/5+4/(5T)$. For $2/5\le c<D$,
`Int.floor_eq_iff` gives $\lfloor Tc\rfloor=\lfloor2T/5\rfloor$.
`compactDyadic_guard_verdicts` preserves both Booleans, so
`compactDyadic_427_below_next` extends agreement to every $c<D$.
The floor changes at $D$. The [extension](../rational-427-extension/README.md)
covers $D$ and extends all three conclusions below to $c<E$ using
separate bounds at the possible step indices. The
[step-three argument](../rational-E-verdict/README.md) extends them
further to $c<E+2^{-110}$. The [half-grid proof](../rational-79-verdict/README.md)
reaches $c<E+3/2^{109}$. The [simultaneous transition theorem](../rational-next-verdict/README.md)
extends the range to $c<E+4/2^{109}$. The [joint verdict theorem](../rational-three-427-verdict/README.md)
includes this product and reaches $c<E+15/2^{110}$.

* `compactDyadic_427_cutoff` places 427 in `compactDyadicCutoffs c`.
  This covers every precision from 427 onward.
* `compactDyadic_427_mem` gives membership in `compactDyadicPrecisions c`
  at 427 itself. For $\mathtt{compactMissB}\le c<D$,
  `compactDyadic_427_bracket` combines it with the
  [lower bound](../rational-compact-miss/README.md) to put the least
  individual agreeing precision in $[235,427]$.

Neither upper bound asserts minimality of 427 or monotonicity in precision.
Agreement permits changed updates. [Exact recovery](../rational-dyadic-guard/README.md)
requires 430 bits on $[1/3,1/2]$. See the
[guide](../README.md#bounds-for-one-precision) for the other intervals.

## Independent controls

[replay.py](replay.py) uses the [Fraction oracle](../rational-state-classification/replay.py)
to compare the four guards, both exact and both rounded updates and
both verdicts with Lean. Each of the 44 evaluations also compares the
guard floor and its successor. No evaluation uses a classical choice.

* Twelve check One at 428 and 429 bits immediately below, at and immediately
  above $C_1$, then at $21/50$, $1/2$ and $1$. From $C_1$ its exact
  drop ties at 428 bits and is detected at 429.
* Eight check $2/5$, the midpoint to $D$, $D$ and $D+1/T$ at 427 and
  428 bits. A compact product attains $D$ with
  $r=(2^{107}+2^{54}+1)/2^{109}$ and
  $x=(2^{107}-2^{54}+1)/(5\cdot2^{104})$.
  The upper box opens at $D$, switching both verdicts to true.
  This change gives no disagreement.
* Twenty cover five step indices. Ten verify signed 427-bit update
  changes of one unit $2^{-323}$ with both verdicts false. Ten give
  strict drops seen at both precisions.
* Four probe the small-step case, zero step, reversed order and negative guard.

## Pinned offline replay

Use the [pinned toolchain](../../../lean/lean-toolchain) and the
[locked packages](../../../lean/lake-manifest.json). From the repository
root set `LEAN_PACKAGES` to the absolute prebuilt package directory.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project python3 -B research/numspec-semantics/rational-427-verdict/replay.py
```

The [first guard replay](../rational-first-428/replay.py) runs once.
Its first 3732746 source and 126799 stdout bytes form the pinned
[shared prefix](../rational-penultimate-verdict/replay.py).
The [branch helper](../rational-three-localization/replay.py) checks each
sibling against this cached parent with `checked_stage`, verifies a single
parent call and checks restoration of the original replay and loader.
Only the four suffixes follow the primary, in the order below.

This parent omits the separate [guard grid module](../rational-guard-grid/GuardGrid.lean).
The driver checks the reused definition and five lemmas verbatim against
that file. The new stage reports all 16 declarations including three
private helpers. Each report lists only `propext`, `Classical.choice`
and `Quot.sound`. The [verifier](../rational-diagnosis/replay.py) allows
3600 seconds for Lean with one thread and warnings as errors. It requires
exit zero, empty stderr and byte-exact stdout.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Shared prefix | 1132 | 2088 | 3732746 | 126799 |
| First guard | 1194 | 2177 | 3969148 | 133205 |
| CrossRound | 10 | 42 | 60220 | 1283 |
| CrossGeometry | 6 | 18 | 31377 | 743 |
| Arithmetic427 | 11 | 35 | 79417 | 1316 |
| Secant427 | 7 | 72 | 89305 | 1088 |
| Joint parent | 1228 | 2344 | 4229467 | 137635 |
| Verdict427 | 16 | 44 | 93656 | 1824 |
| Full module | 1244 | 2388 | 4323123 | 139459 |

| Part | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Shared prefix | `6ea66cf8a12c2da285afac3a4f6b410e75bf29429423b706faaf87d3df45b5d3` | `d57f8b7d65067950198ec883950ce18b379f80e8ec2fdef3a95360216d286db3` |
| First guard | `9fec95bb0a3510f2e1f28148c874e2da605426bad7664620e1a80327138756ae` | `a016be717fb97866f06d3fbf79be28737fe6936255d83372243c456d43aa7d42` |
| CrossRound | `d48a073ba27178413f18528e9e3ee85801a4e0ed75ff40ed1fe87db6052f8217` | `39adeb5236c06f3c37a8651fec48e5382912d2864ffbdc6157198b9938506b1b` |
| CrossGeometry | `b27f2382e4daad1b63702b693abf93a68f9a0503905341c61a8156ee1f448733` | `8a27bedb0eb11dc2bb84f354000fe9d2dcabb97da6fb3fcbc3d12fb7c7165248` |
| Arithmetic427 | `29bc07643c881365fd9a65e9570d24815110ab1a7e9a929dbc22801304ff0016` | `ec2b2c2613b3bec164b0c70db7c7ae1134a5d83b9ecf3fe099cc98ce998c65c5` |
| Secant427 | `eaf5a712a67c1528880c334edf60dcf9e2590beca8fde71ef9dc6b305346ccf7` | `115a6ae0442ec4e18114681d045eab052452372a7358e44e5af30a257d27998f` |
| Joint parent | `4a21d3360896967e7c2c675de52e7dbaa312d3d86ca1d9561f558a6c6810f568` | `43f2b6a54f09f8571ccd08dfa89f2afb69cc22d8b3226179d63ba5d96e891c49` |
| Verdict427 | `d842cc6d1f4b42a2d6bbf005a4fb3ace666989cb901ec0f81e8fce552b17051a` | `5cbf7f3a6675ebcec6a93dc4c3428fc1378dfc9255852fd36077f88e79a2cfcf` |
| Full module | `2f441083a49f7a26cc7b692ca7630916708a168460fc37ea88f5dba168fb4d3c` | `49c98a965086ec072532bcccfbf5fc46004e30dac7a6eab422c97713f16708bb` |
