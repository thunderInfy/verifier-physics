# Compact precision brackets and the two 429-bit results

[PrecisionBrackets.lean](PrecisionBrackets.lean) bounds the least positive
precision at which the [rounded check](../rational-operation-rounding/OperationRounding.lean)
agrees with the [exact check](../Checker.lean) on **every compact dyadic
witness** for the local Rusanov flux. We compare Boolean answers. Even
when both checks detect a strict drop, the two numerical gaps can differ.
For example, at 425 bits the first moving pair gives a rounded drop of
$16/2^{323}$ and an exact drop of $1/2^{323}$.

The reduced denominator of each field and step is a power of two.
Denominator and absolute numerator are each below $10^{32}$ for fields
and $10^{33}$ for steps. The positivity, box and order tests use exact
inputs. Each arithmetic operation rounds to nearest with ties to even and
unbounded binary exponents. This result concerns that model alone.

## Four brackets

Write $r=\mathtt{first428Step}=3/2^{109}$, $S=\mathtt{first428Lower}$,
$E=rS$ and $L=r(S+1027001)$. Put $B=\mathtt{compactMissB}$,
$J=\mathtt{middleSpuriousGuard}=E-2745343095267/2^{111}$,
$G=\mathtt{earlySpuriousGuard}=E-25/2^{111}$ and
$A=\mathtt{asymmetricGuard}$. The moving guards are
$H_1=\mathtt{movingOneB}$ and $K=\mathtt{movingThreeB}$.
In `NumSpec.Edge`, `compactDyadic_bracket_guard_order` checks

$$
B<J<G<2/5<E<A<E+r<E+2r<L<H_1<K<\mathtt{pairOneB}<1/2.
$$

Each row assumes **$c<L$** and includes the lower guard at equality.
It supplies a natural $p$ with `IsLeast (compactDyadicPrecisions c) p`
in the indicated interval. The theorem names share the prefix `compactDyadic_`.

| Lower guard | Necessary bound | Least precision | Bracket theorem |
| --- | --- | --- | --- |
| $J\le c$ | `middle_lower` | $[320,427]$ | `middle_bracket` |
| $G\le c$ | `spurious_lower` | $[405,427]$ | `spurious_bracket` |
| $E+r\le c$ | `three_lower` | $[423,427]$ | `three_bracket` |
| $E+2r\le c$ | `three_two_lower` | $[424,427]$ | `three_two_bracket` |

The necessary bounds apply even above $L$. Each assumes $1\le p$ and
`compactDyadicAgrees p c`. The [middle witnesses](../rational-middle-spurious/README.md)
exclude precisions through 319 together with the quarter bound. The
[early witnesses](../rational-early-spurious/README.md) give rounded
true and exact false for 320 through 404 at $G$. This uses `early_spurious`
directly because `early_lower` assumes the larger $A$.
The [step-three witnesses](../rational-three-exclusions/README.md) give
exact true and rounded false for 320 through 422 at $E+r$ and for 423
at $E+2r$.

The private `bracket_of_lower` applies the necessary bound to the least
member supplied by [`compactDyadic_427_range_bracket`](../rational-57-verdict/Range57Agreement.lean).
That theorem supplies the original upper bound 427. The proof assumes
no monotonicity in precision.

The [424-bit agreement theorem](../rational-range-424/Range424Corollaries.lean#L3)
lowers the upper bound in all four brackets to 424. The last bracket
therefore closes at **424**, also the [least uniform cutoff](../rational-range-424/Range424Corollaries.lean#L21)
on $[E+2r,L)$. At and above $L$ through half, [five first failures](../rational-range-424/README.md#both-minima-through-one-half)
determine the least individual precision and cutoff. Their numerical
indices remain unknown.

## The first failure at 428

For any [`h : First428 n`](../rational-first-428/First428.lean), put $F=rn$.
The [first moving witness](../rational-moving-pair/README.md) misses at
428 bits at $H_1$. Applying `h.bad_iff` gives `First428.moving_guard`,
$F\le H_1$. Since $H_1=r(S+305989458170013)$ and $r>0$,
`First428.moving_upper` gives the corresponding index bound.
`First428.moving_bounds` combines it with
[`h.range_lower`](../rational-three-range-verdict/ThreeRangeVerdict.lean) to give

$$
S+1027001\le n\le S+305989458170013.
$$

The exact index remains open. On $L\le c<H_1$, as everywhere,
`h.agree_iff` says 428 agrees exactly when $c<rn$. In particular, a
failure at $L$ is neither proved nor excluded.

## Two 429-bit results

* **Uniform cutoff.** A cutoff works at every precision at or above it.
  For $H_1\le c\le1/2$, `compactDyadic_moving_cutoff` gives
  `IsLeast (compactDyadicCutoffs c) 429` via `h.cutoff_iff`.
  A single miss at 428 excludes every smaller cutoff. More generally
  through $1/2$ the least cutoff is 429 exactly when $F\le c$.
* **Individual precision.** For $H_1\le c$, `compactDyadic_moving_candidates`
  leaves only 425, 426 or $p\ge429$ for positive agreeing $p$. The first
  moving witness misses at 424, 427 and 428. For $K\le c$ the second witness also
  fits, so `compactDyadic_moving_lower` requires $p\ge429$.
  Only with $c\le1/2$ do we use the [upper theorem](../rational-high-verdict/README.md)
  to obtain `compactDyadic_moving_iff` and `compactDyadic_moving_least`,
  giving the equivalence and `IsLeast (compactDyadicPrecisions c) 429`.

The [Low witness](../rational-moving-low/README.md) excludes 424 through
426 from $\mathtt{movingLowB}$ onward. Since
$L<\mathtt{movingLowB}<H_1$, this removes both remaining candidates
on $[H_1,K)$. The least individual precision is therefore 429 throughout
$[H_1,1/2]$. The order of $F$ and $\mathtt{movingLowB}$ remains open.

These guards are sufficient for the respective conclusions. The results
do not establish different optimal guards. The earlier
[`pairExceptions`](../rational-pair-verdict/README.md#kernel-results)
theorem still holds. By the time `pairOneB` is reached, the moving
witnesses and the lower bounds exclude every listed precision.

## Controls and replay

[replay.py](replay.py) adds ten evaluations. Python `Fraction` computes
the guard values and checks their strict order. Lean compares all thirteen
values and counts the applicable brackets at each start, at $L$ and one
$2^{-215}$ cell below each. Two grid checks convert both moving guards to
indices and check the preceding cell. Six evaluations combine both moving
witnesses at each precision from 424 through 429. Python reconstructs
the large fields relative to $S$ and rounds operation by operation.
Lean compares both signed gaps and whether either witness misses at each
moving threshold, one cell below it and at half. Both gaps recover their
exact values at 429. The controls supply no proof premises.

Use the [pinned toolchain](../../../lean/lean-toolchain) and prebuilt
packages. Set `LEAN_PATH` to the colon-separated absolute package
library directories. Run from the repository root.

```sh
flock -x /tmp/numspec-boundary-E-launch.lock uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-precision-brackets/replay.py
```

The [primary driver](../rational-57-verdict/replay.py) runs once.
The cached branch helper reuses the original [three](../rational-three-427-verdict/replay.py)
and [next](../rational-next-verdict/replay.py) parents with the source and
output slices below. It requires one cached call, exact `checked_stage`
reconstruction and restoration of the loader and parent. Only suffixes
are appended. Both streams are pinned by length and SHA-256. Inventory
checks reject duplicate commands after whitespace normalization.

| Stream | Reports | Evaluations | Source bytes | Output bytes |
| --- | ---: | ---: | ---: | ---: |
| Three parent | 1614 | 4130 | 8647718 | 188232 |
| Next parent | 1486 | 3493 | 6883645 | 171295 |
| Primary | 1683 | 4679 | 9784105 | 197978 |
| ThreeExclusions | 12 | 6 | 34774 | 1225 |
| EarlySpurious | 16 | 47 | 98414 | 1864 |
| MiddleSpurious | 14 | 37 | 96883 | 1622 |
| MovingPair | 20 | 48 | 313681 | 2100 |
| Joint | 1745 | 4817 | 10327857 | 204789 |
| PrecisionBrackets | 17 | 10 | 12434 | 1788 |
| Full | 1762 | 4827 | 10340291 | 206577 |

SHA-256 for each row, source first and expected stdout second.

```text
Three parent
  499d8cc5bb2924f69df67b70c2e8f6c3bd7c1ade22096ae419adc8f90effd301
  0335dd4fb0c5593a637b4c6c2dbc2ee5bba7bd28c82a4abd02c086fc8a8cbdb4
Next parent
  a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a
  47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a
Primary
  879a00ea428cad9e111e45883d5bb4a95831ca51b766be346af9d355c3988124
  8d243fecea6ce829a1e767550f768ed47813df1092155d2489061e42de400f3c
ThreeExclusions
  3864583df01fa0e70fd8d75059fd2a7105b14580dd97d806f4837a96ef117150
  ecd27c512ac0ee1e47a8e9c3f14f7c43d7501b05edbffa3b3c36964eccecb493
EarlySpurious
  4b482b9c91cd8ff5de3b2a8749f696045cf8a90ac5f75e899d0e0ee053a2633c
  9abb1cf94b7cc90da49b75eeb03e347ed09c8e12e004bda26240092298ee5a38
MiddleSpurious
  76a1073c1eec280a47a22f03e3febefb410e3ee6b9e047c730cda56d5d20d5b4
  6738158f515e30d5c83f227a7f623c38cc7c8462f9e20b575a2f87c91f2d3ee3
MovingPair
  b652c0c93675aa06fd1d3b69616b78ef65c48ed130084a3418cfc4dc4e8f6db8
  6a940bcc19645b00678932710c10ac68389b69659fbfb71b9275452c952a38e3
Joint
  f4de49f0f2bac8e3486413ae707843f8762efadecc3d633ca59217b6c9c3501a
  9e357d35d2c060051db95dae8ebd5bdf2a3691b6b673780e39ba42fc5b51e141
PrecisionBrackets
  c8426bb12dd0f28fbcf9b62de8b8b66924884f3524709ce929aa8d15003b9f47
  ad3e77e8b304292f67e77eea1b561e1d042080f9925b1a928289a9148e8d9004
Full
  acea747fbaba61d209d4248343ae7e85b052b4be74f96a04c788b46bbea08aee
  9a204756f0ca44e60f683932c20fd2e7793006a63c6403c8b3dc8a0693228c38
```

The strict replay runs `lean -j1 -DwarningAsError=true --stdin` with
a 5,400-second timeout. It requires exit zero, empty stderr and byte-exact
stdout. All 17 new declarations, including the private helper, report
only `propext`, `Classical.choice` and `Quot.sound`.
