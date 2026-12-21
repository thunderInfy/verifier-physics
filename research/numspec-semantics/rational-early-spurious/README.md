# Spurious local drops from 320 through 404 bits

For each precision $320 \le p \le 404$ and every rational guard
$c \ge G$, [EarlySpurious.lean](EarlySpurious.lean) proves that some
compact dyadic witness passes the rounded local Rusanov checker and
fails the exact checker. The witness may depend on $p$.

Write $E$ for `first428E`, $U=2^{-109}$ and $q=2^{-323}$. The guards satisfy

$$
G = E - 25U/4 < 2/5 < E < E+U = \texttt{asymmetricGuard}.
$$

* `earlySpurious_guard` proves $G < 2/5$ and $G \le \texttt{asymmetricGuard}$.
* `compactDyadic_early_spurious` proves the disagreement starting at $G$.
* `compactDyadic_early_lower` assumes $p \ge 1$, $c \ge \texttt{asymmetricGuard}$
  and agreement on all compact dyadic witnesses. The
  [asymmetric lower bound](../rational-asymmetric-miss/AsymmetricMiss.lean)
  gives $p \ge 320$. The new witnesses then force $p \ge 405$.

At the smaller guard $G$, this proof covers only 320 through 404.
It gives no new upper bound and does not establish agreement at 405
or optimality of either guard.

## Witnesses and proof

Each name records the first assigned precision. The maximum box product
is $b$, and the exact gap is the update at the upper triple minus the
update at the lower triple. In the table, $a+6j$ uses every integer $j$
in the indicated range. The [selector](EarlySpurious.lean) lists the
precisions explicitly.

| Witness | Step divided by $U$ | $(b-E)/U$ | Exact gap divided by $q$ | Assigned precisions | Count |
| --- | ---: | ---: | ---: | --- | ---: |
| `earlyAt320` | 3 | −15 | 12206080 | $320+6j,321+6j$ for $0\le j\le13$, plus 403 | 29 |
| `earlyAt322` | 3 | −462 | 3025141760 | $322+6j$ for $0\le j\le11$, plus 396 | 13 |
| `earlyAt323` | 3 | −2511 | 58971914240 | $323+6j,324+6j$ for $0\le j\le11$ | 24 |
| `earlyAt325` | 3 | −4431 | 211057377280 | $325+6j$ for $0\le j\le10$ | 11 |
| `earlyAt391` | 9 | −411/2 | 169410560 | 391, 394, 395, 397 | 4 |
| `earlyAt400` | 59 | −101/4 | 1091008 | 400, 401 | 2 |
| `earlyAt402` | 3 | −21 | 47595520 | 402 | 1 |
| `earlyAt404` | 11 | −25/4 | 2065408 | 404 | 1 |

The kernel reduces `earlySpuriousTest` in nine blocks of at most ten
precisions. It checks the size limits and the power-of-two denominators
of all seven reduced fields. The test takes $b$ from the upper center
and checks $b \le G$, a strict exact rise, and both Boolean verdicts at
$b$. Unpacking the rounded acceptance gives a positive step, both boxes,
componentwise order and a strict rounded drop. The two boxes prove that
the chosen product is maximal. Widening them to $c$ preserves
the rounded drop. The strict exact rise rules out exact acceptance at
any guard.

## Computational checks

[replay.py](replay.py) separately computes the two updates with
`Fraction`. For each rounded operation it rounds excess numerator bits
to nearest with ties to even. The assigned precisions partition the
interval. All 85 assigned gaps change from positive to negative.
For these eight pairs the rounded gap returns to the exact gap at
427, 428 and 429 bits.

The controls check each box and both verdicts at $b-2^{-215}$, $b$,
$b+2^{-215}$, $G-2^{-215}$, $G$, $2/5$ and the asymmetric guard.
Just below $b$ the upper triple fails its box. At $b$ both triples fit.
The 47 Lean evaluations compare the guards, all eight assignments and
the individual updates and verdicts at the first and last assigned
precisions of each pair and at the three recovery precisions. These
computations supply no proof premises.

## Offline replay

Use the [pinned toolchain](../../../lean/lean-toolchain) and set
`LEAN_PACKAGES` to the absolute directory of prebuilt packages.
Run from the repository root.

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
flock -x /tmp/numspec-boundary-E-launch.lock uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-early-spurious/replay.py
```

The driver calls the [parent](../rational-next-verdict/replay.py) once
and checks its source and expected stdout before appending this stage.
[checked_stage](../rational-shared-precision/replay.py) reconstructs the
suffix. The [verifier](../rational-diagnosis/replay.py) runs the assembled
module with `lean -j1 -DwarningAsError=true --stdin` and a 5,400-second
timeout. It requires exit zero, empty stderr and byte-exact stdout.
The 16 new axiom reports cover every declaration. `earlySpuriousStates`
uses only `propext`. The others report `propext`, `Classical.choice` and
`Quot.sound`.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 1486 | 3493 | 6883645 | 171295 |
| Suffix | 16 | 47 | 98414 | 1864 |
| Assembled | 1502 | 3540 | 6982059 | 173159 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Parent | `a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a` | `47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a` |
| Suffix | `4b482b9c91cd8ff5de3b2a8749f696045cf8a90ac5f75e899d0e0ee053a2633c` | `9abb1cf94b7cc90da49b75eeb03e347ed09c8e12e004bda26240092298ee5a38` |
| Assembled | `c571738f3f101511b75ef3c294a607ea09dc38292cbb46adeca60b7ad86547a2` | `1a7e5653243dedc34d7922b50ff6233b73a0231697218119f4caf8b360803943` |
