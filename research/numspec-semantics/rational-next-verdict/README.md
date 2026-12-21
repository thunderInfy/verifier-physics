# Compact verdict agreement at the simultaneous transition

[NextVerdict.lean](NextVerdict.lean) proves that the exact and rounded
local Rusanov checks agree for **every precision $p\ge427$ when
$c<E+4U$**. Here $U=2^{-109}$, $S=\mathtt{first428Lower}=86538280975580460475508272153669$, $r=3U$ and $E=rS$.
At steps $3U$ and $5U$, the next integer magnitudes first pass at
the same guard inside this interval.

$$
r(S+1)=5UT=E+3U,\qquad T=(3S+3)/5=51922968585348276285304963292202.
$$

## Scope and statements

The guard $c$ is rational. A [compact dyadic witness](../rational-dyadic-exact/DyadicExact.lean)
has seven power-of-two denominators. Each reduced numerator magnitude
and denominator is below $10^{33}$ for the step and below $10^{32}$
for each state field. The [exact check](../Checker.lean) and the
[rounded check](../rational-operation-rounding/OperationRounding.lean)
share the positivity test, both closed boxes and componentwise order.
The latter rounds the update operations to nearest with ties to even
and unbounded exponents. Both require a strict drop. A tie rejects.

All declarations are in `NumSpec.Edge`. The last four rows assume $c<E+4U$.

| Theorem | Conclusion |
| --- | --- |
| `compactDyadic_next_three_verdict` | Both Booleans coincide on compact witnesses with step $r$ for $p\ge427$ and $c<E+6U$ |
| `First428.next_two_lower` | $S+2\le n$ whenever `First428 n` |
| `compactDyadic_428_through_next` | All steps agree for $p\ge428$ and $c<E+6U$ |
| `compactDyadic_427_through_next` | All steps agree for $p\ge427$ and $c<E+4U$ |
| `compactDyadic_427_at_simultaneous` | All steps agree at $E+3U$ for $p\ge427$ |
| `compactDyadic_427_cutoff_through_next` | $427\in\mathtt{compactDyadicCutoffs}\ c$ |
| `compactDyadic_427_mem_through_next` | $427\in\mathtt{compactDyadicPrecisions}\ c$ |
| `compactDyadic_427_bracket_through_next` | A least agreeing precision exists in $[235,427]$ if $\mathtt{compactMissB}\le c$ |
| `compactDyadic_427_next_asymmetric_bracket` | It lies in $[320,427]$ if $\mathtt{asymmetricGuard}\le c$ |

The compact and asymmetric examples give the displayed lower bounds.
The [stronger brackets](../rational-precision-brackets/README.md)
already require 405 at $A=E+U$ and 423 at $E+3U$.
No monotonicity in precision is assumed. The [step-seven theorem](../rational-seven-next/README.md)
includes $E+4U$ and extends all-step agreement at every $p\ge427$ to
$c<E+6U$. The [427-bit range theorem](../rational-57-verdict/README.md)
covers every step for $c<E+3081003U$ from 427 bits.
It uses the [step-three range proof](../rational-three-range-verdict/README.md)
for $p\ge428$.

The [424-bit theorem](../rational-range-424/README.md) gives agreement
for every $p\ge424$ throughout $c<E+3081003U$. On $[E+6U,E+3081003U)$
the least agreeing precision and the least uniform cutoff are both 424.
For $c<E+6U$ the theorem gives an upper bound of 424 for both minima.
The exact first failing index at 428 remains open. Agreement allows
nonzero rounding errors.

## Step three

For $c<r(S+2)$, `first428_coord` at $S+1$ shrinks passing boxes to
$r(S+1)$. A noninteger field is already smaller in magnitude than
$10^{32}/2$. If the centers coincide, [outer monotonicity](../rational-outer-order/README.md)
rules out a strict drop in either arithmetic. Otherwise ordered inputs
have increasing centers.

Write $q=2^{-323}$ and $\Delta=H_r(v)-H_r(u)$. A disagreement needs a
changed endpoint. [Its arithmetic bound](../rational-next-three-arithmetic/README.md)
gives a field of magnitude below $5/2$ there and an error of at most
$32q$ at each endpoint. Hence $|\Delta|\le64q$. Hold both neighbors
of the changed endpoint fixed and change only the center. The signed
gap $g$ of that comparison satisfies $g\le\Delta$ by outer monotonicity.

The [sign lemma](../rational-next-three-centers/README.md) uses compactness
of both centers and both fixed neighbors. For positive centers it follows
from the center bound that $2g/r\ge-31/3$. Since $128q/r<1/6$, the
remaining cost $2(\Delta-g)/r$ is at most $21/2$.
[Neighbor motion](../rational-next-three-motion/README.md) uses that
budget and the separate signed bound $\Delta\le64q$.

The [1,060 integer cases](../rational-next-three-certificate/README.md)
give $|\Delta|>64q$ except for two small-right ties. In the notation
of that certificate, $i=k=3$ and $u=n=0$, with $(K,x)=(4,-3/2)$
or $(5,-3)$. The small fields coincide because $n=0$. All six fields
are half-integers, so each times $2^{104}$ is integral. The second tie
also lies outside the small-field premise.

For negative centers, exchange endpoints and send each triple
$(a,b,d)$ to $(-d,-b,-a)$. This preserves both signed exact gaps.
Reverse and negate the six grid facts to obtain them on the original
triples. Now `compactDyadic_next_three_coarse` gives exact updates on
both, contradicting a change. This avoids any assumption about reflection
of rounded updates.

The [first failing witness](../rational-first-428/README.md) at 428 bits
has step $r$ and guard $rn$. The step-three result rules out $n<S+2$.
Then `First428.below` gives agreement at every $p\ge428$ below $E+6U$.

## The remaining steps at 427 bits

Steps at most $2U$ fit the one-third box when positive, so both checks
reject. After excluding equal centers and step three, the step is at
least $4U$. Widen the boxes to $13/32$. A disagreement forces
$|\Delta|\le2^{-299}$ by the [wide arithmetic bounds](../rational-427-wide-arithmetic/README.md).
A changed update needs a field of magnitude below $5/4$ and step index
5, 6, 7, 9 or 11. [Six is exact](../rational-427-extension/README.md#why-step-six-is-exact)
and [eleven](../rational-427-eleven/README.md) has signed gap at least $2^{-219}$.

The last three columns give product offsets from $E$ in units of $U$.

| Step index | Largest magnitude | Mesh | Previous | Current | Next |
| --- | --- | --- | --- | --- | --- |
| 3 | $S+1$ | 1 | 0 | 3 | 6 |
| 5 | $T$ | 1 | −2 | 3 | 8 |
| 7 | $74175669407640394693292804703145/2$ | 1/2 | −3 | 1/2 | 4 |
| 9 | $57692187317053640317005514769113/2$ | 1/2 | −3 | 3/2 | 6 |

For seven and nine, `ext427_grid` puts both boxes inside $E+3U/2$,
so [`verdict79Wide`](../rational-79-verdict/Verdict79.lean) applies.
The strict bound at $E+4U$ excludes the next step-seven product.

For five, the same grid lemma bounds each magnitude by $T$.
Again fix both neighbors at the changed endpoint. The
[sign proof](../rational-five-next-centers/README.md) needs compactness
only for the centers. After reflection if needed, the scaled fixed gap
is at least $-69/20$. Since $2\cdot2^{-299}/(5U)<1/20$, the remaining
scaled motion is at most $7/2$. The [motion and gap lemmas](../rational-five-next-gap/README.md)
then give one of 282 cases, all with absolute gap above $2^{-299}$.

## Independent controls

[replay.py](replay.py) compares Python `Fraction` arithmetic with Lean
on the adjacent products above and on 84 pairs. For each pair it checks
both exact guard thresholds, compactness, order, both exact and rounded
updates, their errors, signed gaps and the actual Boolean checks. It
tests the transition guard, one $2^{-215}$ cell below and above first
admission, identical endpoints and reversed order. Every family runs
at 427, 428 and 429 bits in both orientations. Reflection exchanges the
two endpoints and reverses and negates each triple.

Write $B=2^{106}$. At step three, use $(2-S,S-2,x)$ and
$(K-S-1,S+1,x)$ at both tie roots and shift both small fields by
$d/B$ with $d=0,\pm1,\pm4$. The signed gap in units of $q$ is $18Bd$.
The two roots give exact ties in both checks. Shifts by four stay
compact. Shifts by one exceed the numerator limit and serve only as
out-of-scope controls. For those shifts both unreflected updates lose
$q$ at 427 and 428 bits.

For five, let $X=22716298756089870874820921440334$ and
$Y=-47055190280471875383557622983561$. The first two rows use
$(z/B,T-1,1-T)$ and $((z+3)/B,T,1-T)$. The third uses
$(1-T,T-1,Y/B)$ and $(2-T,T,(Y+2)/B)$. Errors are rounded minus exact.

| Row | Exact signed gap divided by $q$ | Errors divided by $q$ at 427 | Verdict at $E+3U$ |
| --- | --- | --- | --- |
| $z=X$ | 32451855365842672678315602057553 | $(0,-1)$ | Reject |
| $z=X-1$ | −778844528780224144279574449383117 | $(-1,0)$ | Accept |
| $Y$ | −519229685853482762853049632921952 | $(1,1)$ | Accept |

All three pairs have exact updates at 428 and 429. A separate pair
$(1-T,T,0)$ and $(2-T,T+1,0)$ needs $E+8U$ and falls outside the
proved guard interval.

## Offline replay

Use the [pinned toolchain](../../../lean/lean-toolchain) and prebuilt
packages. From the repository root, set `LEAN_PACKAGES` to the absolute
packages directory and run

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-next-verdict/replay.py
```

The driver calls the [primary replay](../rational-79-verdict/replay.py)
once. It takes the original [extension](../rational-427-extension/replay.py)
prefix from both streams. The [branch loader](../rational-three-localization/replay.py)
checks the cached parent identity, exactly one cached call per sibling
and restoration of the loader, including the direct import of `run_path`.
Each sibling sees the same prefix. Only the six suffixes join the
complete primary stream in the order below.
[`checked_stage`](../rational-shared-precision/replay.py) reconstructs
the sibling stages and the final stage. The driver checks unique commands,
counts, byte sizes and SHA-256 digests for both streams.

The [verifier](../rational-diagnosis/replay.py) runs the single module
with `lean -j1 -DwarningAsError=true --stdin` and a 3,600-second timeout.
Success requires exit zero, empty stderr and byte-exact stdout.
The kernel checks the proofs. All ten private and nine public declarations
report only `propext`, `Classical.choice` and `Quot.sound`.
The executable comparisons test the examples and stream assembly.
They supply no proof premises.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | --- | --- | --- | --- |
| Primary | 1403 | 2980 | 5591145 | 159273 |
| Extension prefix | 1318 | 2691 | 4985343 | 148392 |
| Three arithmetic | 6 | 141 | 361639 | 1369 |
| Three centers | 10 | 170 | 404959 | 1982 |
| Three motion | 12 | 33 | 72888 | 1518 |
| Three certificate | 10 | 10 | 19532 | 1021 |
| Five centers | 9 | 54 | 104465 | 1278 |
| Five gap | 17 | 16 | 44537 | 2304 |
| Combined prefix | 1467 | 3404 | 6599165 | 168745 |
| Verdict suffix | 19 | 89 | 284480 | 2550 |
| Full module | 1486 | 3493 | 6883645 | 171295 |

| Part | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Primary | `1261a664234232d0df0c5401bb24afad8d419c0bd0767f0bc4b7c78ab5812e9f` | `fb2c8c4b790e159194b30c10a2741f866e397ae0106a99fbabd3d168f0c694d4` |
| Extension prefix | `0ac5b418ecb90f80f94dd313b6ed43ef74ed1615af6d89932f445120e77b1348` | `74c6be7f2a3830d6de596d3df1385b63e6a510a192a98e1541c1ec154be3a5cd` |
| Three arithmetic | `3a471091710436a12021673b82f1f0d3b0609b1f629fe37aa42034adbc1bcf2b` | `1425bff127a8de82603c98aac4e06eab40289e1345c5ea08c2f1627e9981364c` |
| Three centers | `d0faec3be7e7f309e3770282cab8f1fc966c315f45a055fa8592e32c8403917b` | `925ed1d0f789574a0054012ca6b8fe6543aa55bfe6d5afadb508f83cb0714fef` |
| Three motion | `8f26d7ea9413bc52e9e3967e1018ace539815de167fd7eaa3c870b56aeefc27e` | `7af3cad234612fc7336efbdd54ba63722276cc4e4978af5c445689a026f24f42` |
| Three certificate | `7a498a57b66fb54b99c0131fb1d0c8dabf23c631b6d40f42d77aea6d9f127344` | `dc34e4d2ba71d7f5cf8cabc07cec1856c6afa1d87c51a8983c6d577822396414` |
| Five centers | `c64abf38a823a20fc64219d227dd24b0667ac57fae1cd00e69042591bf28b993` | `0ecbf58745f579f5f94653e4e52f19424f61b1194d81aa08bfaa7d3416e43043` |
| Five gap | `fd59a468a9dbee6b9e0d56022aedd7748bacb7bd3f29cf67cb89ba5e96a14c55` | `66ae19d0a93114899cd52feb042abadb01b42c4b66ee7aa6bc410ce73968d9ac` |
| Combined prefix | `5f41e56d59e4960059bbffac4dd53b13eec7234dd3802af7e3aab3271f8c15e9` | `32d50f5b4692ba43edae6fdaee65e811c2f7ed9efaca3d2e94c711763b3d258a` |
| Verdict suffix | `59170ae25dc86688cc10cc2bfe47b31e04d1d70b99a5dcfd8a6186a38ad8ab05` | `3e7fdf58b9db9fe9d90e303f5fba8977cb015173fc08c6e5eafb1c57011ebae0` |
| Full module | `a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a` | `47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a` |
