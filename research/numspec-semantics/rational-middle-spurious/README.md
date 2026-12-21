# Spurious local Rusanov drops from 214 through 319 bits

[MiddleSpurious.lean](MiddleSpurious.lean) proves that for each precision
$214 \le p \le 319$ and each rational guard $c \ge G$, some compact dyadic
witness passes the rounded checker and fails the exact checker. The witness
depends only on $p$. With $E$ denoting `first428E`, `middleSpurious_guard`
bounds `middleSpuriousGuard` as follows.

$$
\frac14 \le G = E - \frac{2745343095267}{2^{111}} < E - \frac{25}{2^{111}}.
$$

`compactDyadic_middle_spurious` gives the witnesses. For $p \ge 1$ and
$c \ge G$, `compactDyadic_middle_lower` proves that agreement on every
compact dyadic witness requires $p \ge 320$. The
[quarter bound](../rational-outer-pointwise/OuterPointwise.lean)
first gives $p \ge 214$. The new witnesses rule out the remaining
precisions through 319. This argument gives only a necessary precision
bound and leaves the least possible guard undetermined.

## Six witnesses

The numbers in the names record the first assigned precision. Let $U=2^{-109}$,
$q=2^{-323}$, and $b$ be the largest of the six products of the step
with an absolute state value. The gap is the update at the upper triple
minus the update at the lower triple.

| Witness | Step in units of $U$ | $(b-E)/U$ | Exact gap in units of $q$ | Count |
| --- | ---: | ---: | ---: | ---: |
| `middleAt214` | 3 | −2162372867919 | 55804015833411282704437084160 | 37 |
| `middleAt216` | 3 | −34597965887310 | 14285828053353288372335893544960 | 33 |
| `middleAt217` | 11 | −2745343095267/4 | 1956570881182551404938526720 | 2 |
| `middleAt222` | 3 | −6079383041742 | 1067336427621363805764588666880 | 15 |
| `middleAt225` | 9 | −6798646898331/2 | 43497150989734357705928212480 | 3 |
| `middleAt230` | 3 | −69782337976143 | 57539453025984475177311293931520 | 16 |

In each pair the left state and center increase and the right state stays
fixed. The upper center uniquely attains $b$. For `middleAt217`, assigned
to 217 and 319 bits, $b=G$. The other five pairs fit at smaller guards.

The kernel reduces `middleSpuriousTest` in eleven blocks of at most ten
precisions. The test checks the size limits and power-of-two denominators
of all seven reduced fields, $b \le G$, a strict exact rise and both
checker results at $b$. Rounded acceptance gives a positive step, both
box conditions, componentwise order and a strict rounded drop. Widening
both boxes to $c$ preserves that drop. The strict exact rise rules out
exact acceptance at every guard.

## Controls

[replay.py](replay.py) lists the full partition, including the precisions
handled by the selector's last case. It independently evaluates each
operation with `Fraction`, rounding excess numerator bits to nearest with
ties to even for the rounded update. All 106 assigned gaps are negative
after rounding. At each of 427, 428 and 429 bits all six rounded gaps
equal the positive exact gaps, and both checkers return false.

For each assignment and recovery check the driver tests both boxes and
both verdicts at each triple's threshold and at $G$, including offsets of
$\pm 2^{-215}$ around all three values. Just below $b$ the upper triple
fails its box. At $b$ both triples fit. Additional probes use
$E-25/2^{111}$, $2/5$ and $E$.

The 37 Lean evaluations check the guard ordering, all six sets of fields
and assignments, and each pair's exact and rounded updates, signed gaps,
boxes and verdicts at its first and last assigned precisions and the
three recovery precisions. The proof uses none of these evaluations.

## Offline replay

The focused run checked the complete suffix against a short slice of the
parent, including the forward implication used by the quarter bound. Lean
exited zero with empty stderr and matched all 1,622 expected output bytes.
The assembly checks used a verified cached parent and rejected changes to
either stream. Full joint replay is deferred to integration.

Use the [pinned toolchain](../../../lean/lean-toolchain) and set
`LEAN_PACKAGES` to the absolute path of the directory of prebuilt packages.
From the repository root, run the full driver with the shared lock.

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
flock -x /tmp/numspec-boundary-E-launch.lock uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-middle-spurious/replay.py
```

The driver calls the [parent](../rational-next-verdict/replay.py) once,
checks both streams and uses [checked_stage](../rational-shared-precision/replay.py)
to reconstruct the suffix. The [verifier](../rational-diagnosis/replay.py)
runs `lean -j1 -DwarningAsError=true --stdin` with a 5,400-second timeout.
It requires exit zero, empty stderr and byte-exact stdout. The axiom
reports cover every new declaration. `middleSpuriousStates` uses only
`propext`. The others use `propext`, `Classical.choice` and `Quot.sound`.

| Part | Reports | Distinct evaluations | Source bytes | Expected stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 1486 | 3493 | 6883645 | 171295 |
| Suffix | 14 | 37 | 96883 | 1622 |
| Assembled | 1500 | 3530 | 6980528 | 172917 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Parent | `a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a` | `47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a` |
| Suffix | `76a1073c1eec280a47a22f03e3febefb410e3ee6b9e047c730cda56d5d20d5b4` | `6738158f515e30d5c83f227a7f623c38cc7c8462f9e20b575a2f87c91f2d3ee3` |
| Assembled | `e97eb0350eb276c26dbc71ff6a6d39f3df45ac0f8799b34a60ffe455e7c85c19` | `9285dc4aa20abe1075fd14542f1f3eacb52b256103587565c4ec033395d54548` |
