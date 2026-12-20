# A 428-bit drop against exact weak order requires a tie

[CrossRound.lean](CrossRound.lean) proves
`NumSpec.Edge.compactDyadic_cross_round` for the local Rusanov flux at
$r=3/2^{109}$. Both triples must have [compact dyadic states](../rational-dyadic-exact/DyadicExact.lean)
and satisfy $r|z|\le 21/50$ in every coordinate. This includes any smaller
box at that step. Write $H$ for the [exact update](../Checker.lean), $R$
for the [operation-rounded update](../rational-operation-rounding/OperationRounding.lean)
at 428 bits, and $C=b-H$ for the correction at center $b$.

If $H(u)\le H(v)$ and $R(v)<R(u)$, then all three conclusions hold.

* The exact values tie at some $H_*$.
* Exactly one of $|C(u)|$ and $|C(v)|$ is at most $2^{105}$.
* The magnitude $|H_*|$ lies outside the open interval $(2^{105},2^{106})$.

This lemma assumes exact weak order. Componentwise order enters in
the [geometric argument](../rational-cross-geometry/README.md).
With [localization](../rational-three-localization/README.md) it forces
the common magnitude strictly inside the excluded interval. The
[joint proof](../rational-427-verdict/README.md#excluding-spurious-drops)
therefore rules out spurious 428-bit drops on compact dyadic witnesses
for every $c\le21/50$. The scalar examples below prescribe corrections
without satisfying all the witness hypotheses.

## Proof

Let $B=2^{106}$, $q=2^{-323}$ and $S=28B/25$. Each state has magnitude
at most $S$ since $rS=21/50$. For the right face minus the left face $D$,
[`highArithDiff`](../rational-high-arithmetic/HighArithmetic.lean) gives

$$
|C|=r|D|\le 2rS^2=\frac{588}{625}B<B.
$$

The [penultimate arithmetic lemmas](../rational-penultimate-arithmetic/PenultimateArithmetic.lean)
give exact rounded faces and subtraction via `compactDyadic_penultimate_faces`.
By `penultimateArithDiff`, $2^{214}D$ is integral. Hence $C=rD$ is a
multiple of $q$. The center has integral $2^{106}b$, so it is a multiple
of $4q$ and the exact output $H=b-C$ is on the $q$ grid.

Let $T(x)$ round $x$ on the fixed grid of spacing $2q$, with midpoint
ties going to the even index. The [grid bounds](../rational-round-bounds/RoundBounds.lean)
give monotonicity and $|x-T(x)|\le q$. Since $b/(2q)$ is even,
[even translation](../rational-round-binade/RoundBinade.lean) and
[sign symmetry](../rational-operation-law/OperationLaw.lean) give
$b-T(C)=T(b-C)$.

Write $N$ for 428-bit nearest-even rounding with unbounded binary exponents.
The value before the final rounding is $P=b-N(C)$ and $R=N(P)$.

| Correction magnitude | Reason | $P$ |
| --- | --- | --- |
| $\lvert C\rvert\le B/2$ | `penultimateArithFixed` fixes the scale 323 value, including equality | $H$ |
| $B/2<\lvert C\rvert<B$ | The exponent is 105, so the spacing is $2^{105+1-428}=2q$ | $T(H)$ |

Monotonicity of $N$ forces $P(v)<P(u)$. The two branches are separately
nondecreasing in $H$, so the endpoints use different branches. Only one
endpoint can move, by at most $q$. If $H(v)>H(u)$, the integer grid
forces a gap of at least $q$, ruling out a strict reversal even at equality.
Thus $H(u)=H(v)=H_*$.

If $B/2<|H_*|<B$, then $N(H_*)=T(H_*)$. Monotonicity of $T$ and its
fixed values at $\pm B$ give $|T(H_*)|\le B$. This value is on the
scale 322 grid, so `penultimateArithFixed` and the
[scaled integer result](../rational-scaled-integer/ScaledInteger.lean)
give $N(T(H_*))=T(H_*)$ even for a carry to $\pm B$. Both final outputs
would agree. The stated exclusion uses strict inequalities at both ends.

## Independent arithmetic controls

[replay.py](replay.py) compares 42 Python `Fraction` calculations with
Lean. It uses the [exact flux formula](../rational-output-family/replay.py),
the independent [operation trace](../rational-operation-rounding/replay.py)
and integer ties-to-even rounding of $x/(2q)$ for $T$. These evaluations
supply no proof premises.

Ten compact traces use $s=\lfloor (21/50)/r\rfloor$ and
$x=(10^{32}-1)/B$. The table gives signed errors in units of $q$.
Negating and reversing each triple gives the other five traces with both
errors negated. Checks include the box, both faces, their difference,
$H$, $C$, the branch, the rounded correction, $P$, $T(H)$ and $R$.

| Triple | Correction magnitude | $(P-H)/q$ | $(R-H)/q$ |
| --- | --- | ---: | ---: |
| $(s,s,x)$ | At most $B/2$ | 0 | −1 |
| $(x,s,s)$ | At most $B/2$ | 0 | 1 |
| $(-s,s,x)$ | Above $B/2$ | −1 | −1 |
| $(x,s,-s)$ | Above $B/2$ | 1 | 1 |
| $(-s,s,-s)$ | Above $B/2$ | 0 | 0 |

### Synthetic scalar ties

Eight synthetic calculations isolate the two roundings. They make no
claim about realizability by ordered Rusanov inputs. For $m=3B/4$ or
$B/4$, take centers $a=m$ and $b=m-5B/8$, both multiples of $4q$.
Set $H_*=m+q$ and take corrections $a-H_*$ and $b-H_*$. The first
correction is small and the second is large. Both exact outputs equal
the same odd multiple of $q$.

| $m$ | Before final rounding, in center order | After final rounding | Outcome |
| --- | --- | --- | --- |
| $3B/4$ | $(m+q,m)$ | $(m,m)$ | Tie restored |
| $B/4$ | $(m+q,m)$ | $(m+q,m)$ | Strict drop survives |

Replacing $q$ in $H_*$ by $3q$ tests the other midpoint parity and
reverses the signed split. Negating both centers and the output tests
both signs. Another 24 scalar probes check the exponent, branch
comparisons, $N$ and $T$ at and around $\pm B/2$ and $\pm B$.
They include carries and both tie directions on the wider grid above $B$.

## Offline replay

Use [Lean v4.30.0-rc1](../../../lean/lean-toolchain) and the
[locked dependencies](../../../lean/lake-manifest.json) with Mathlib
at `f369f66ea08e49c46a2fffaceb6699e6bef11555`. From the repository root,
set `LEAN_PACKAGES` to the absolute directory of prebuilt packages.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-cross-round/replay.py
```

For assembly, pins and Python controls alone, run

```sh
uv run --offline --no-project --no-cache python3 -B - <<'PY'
from runpy import run_path
driver = run_path("research/numspec-semantics/rational-cross-round/replay.py")
source, expected = driver["replay"]()
print(len(source), len(expected))
PY
```

The sole parent is the [penultimate verdict replay](../rational-penultimate-verdict/replay.py).
The driver appends its own stage in the same Lean module so private
results remain available. [`checked_stage`](../rational-shared-precision/replay.py)
reconstructs the suffix and compares both concatenations, including
when a caller supplies a cached parent. [`check_prefix`](../rational-outer-order/replay.py)
pins the [command inventories](../rational-outcomes/replay.py), lengths
and SHA-256 digests of both streams.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 1132 | 2088 | 3732746 | 126799 |
| Suffix | 10 | 42 | 60220 | 1283 |
| Full | 1142 | 2130 | 3792966 | 128082 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Parent | `6ea66cf8a12c2da285afac3a4f6b410e75bf29429423b706faaf87d3df45b5d3` | `d57f8b7d65067950198ec883950ce18b379f80e8ec2fdef3a95360216d286db3` |
| Suffix | `d48a073ba27178413f18528e9e3ee85801a4e0ed75ff40ed1fe87db6052f8217` | `39adeb5236c06f3c37a8651fec48e5382912d2864ffbdc6157198b9938506b1b` |
| Full | `8fe2ec7ee3034f3421d99c21c0a4a83cf24d0b78accc76143bab5f11fc7f9d34` | `43743b97c3fc8d5a3b78da74d2e4a2092af6e170a8565e8eb986a32b2d53cb4d` |

The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` once with a 3,600-second timeout.
It requires exit zero, empty stderr and byte-exact stdout. The theorem
and all nine private declarations must each report exactly `propext`,
`Classical.choice` and `Quot.sound`. The proof relies on the Lean kernel
and pinned libraries. Transcript reproduction also relies on Python,
local files and subprocess transport. The rational model makes no
hardware or file acceptance claim.
