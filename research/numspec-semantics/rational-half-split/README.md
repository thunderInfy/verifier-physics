# A 428-bit drop in the half box fixes the orientation and residue

[HalfSplit.lean](HalfSplit.lean) proves `NumSpec.Edge.compactDyadic_half_split`
for the local Rusanov flux. Take $r=k/2^{109}$ with $k$ in $\{3,5,7\}$.
Both triples have [compact dyadic states](../rational-dyadic-exact/DyadicExact.lean)
and satisfy $r|z|\le 1/2$ in every coordinate. Only the centers must be
strictly ordered, with $b_u<b_v$.

Write $H$ for the [exact update](../Checker.lean), $R$ for the
[operation-rounded update](../rational-operation-rounding/OperationRounding.lean)
at 428 bits, and $C=b-H$ for the signed correction. Set $B=2^{106}$ and
$q=2^{-323}$. If $H(u)\le H(v)$ and $R(v)<R(u)$, then the exact updates
tie at $h$ and $|h|\notin(B/2,B)$. Exactly one row applies.

| Small correction | Other correction | Integer residue |
| --- | --- | --- |
| $\lvert C_u\rvert\le B/2$ | $C_v>B/2$ | $h/q\equiv 1\pmod 4$ |
| $\lvert C_v\rvert\le B/2$ | $C_u<-B/2$ | $-h/q\equiv 1\pmod 4$ |

These are necessary arithmetic conditions. The theorem makes no geometric
exclusion or checker claim. The [combined proof](../rational-428-directions/README.md#why-step-five-is-necessary-through-half)
uses both rows to show that only index five can give a false positive
through half.

## Why two rounding branches suffice

Let $N$ denote 428-bit binary rounding and $T$ nearest-even rounding on the
fixed grid of spacing $2q$. The [penultimate arithmetic results](../rational-penultimate-arithmetic/PenultimateArithmetic.lean)
give exact faces and an exact difference $D$ on the scale $2^{-214}$.
Consequently $C=rD$ and $H=b-C$ are multiples of $q$. The center is a
multiple of $4q$, so the [even shift](../rational-cross-round/CrossRound.lean)
gives $b-T(C)=T(H)$. The input to the final rounding is $P=b-N(C)$.

| Correction magnitude | Reason | $P$ |
| --- | --- | --- |
| $\lvert C\rvert\le B/2$ | The scale 323 value fits, including the endpoint | $H$ |
| $B/2<\lvert C\rvert<B$ | The exponent is 105, giving spacing $2q$ | $T(H)$ |
| $\lvert C\rvert=B$ | Both roundings fix either signed power of two | $T(H)=H$ |
| $\lvert C\rvert>B$ | The correction is a multiple of $4q$ below $2B$ in magnitude | $T(H)=H$ |

For the last row, [`highArithGuard`](../rational-high-arithmetic/HighArithmetic.lean)
excludes $k=5,7$. At $k=3$, write $M=10^{32}$. If either neighbor has
magnitude below 2, `highArithSmall` bounds $|D|$ by
$(7M^2+4M+4)/4$. Since $3(7M^2+4M+4)<32B^2$, this gives $|C|<B$.
A center of magnitude at most 2 gives $|C|\le B$ by `penultimateArithCenter`.
Hence all three states have magnitude at least 2. Their numerator bounds
and dyadic denominators give scale 105 by `highArithOuter`. Each flux
then has scale 212 and the correction has scale 321. The
[guard bound](../rational-dyadic-guard/DyadicGuard.lean) gives $|C|<2^{107}$,
so $321+107=428$ suffices. The index $C/(2q)$ is integral and
`nearestEvenInt_eq` fixes it. This argument needs no size bound on $H$.

## Why the residue has a sign

[Monotonicity](../rational-round-bounds/RoundBounds.lean) of $N$ forces
$P(v)<P(u)$. The [parent split](../rational-cross-round/CrossRound.lean)
rules out two endpoints on the same branch. Only one can move and the
movement is at most $q$. Any strictly positive exact gap is at least $q$,
so a strict reversal requires a tie. In the open binade $B/2<|h|<B$,
$N(h)=T(h)=N(T(h))$ by `crossRoundBinade` and `crossRoundStable`, which
would remove the drop.

At a tie the corrections increase with the centers. If $u$ is small,
$C_v>B/2$ and $T(h)<h$. If $v$ is small, $C_u<-B/2$ and $T(h)>h$.
In the second case [sign symmetry](../rational-operation-law/OperationLaw.lean)
gives $T(-h)<-h$. Thus in either row the signed value $x$ satisfies
$T(x)<x$. Write $m=x/q$ and let $j$ be the nearest-even integer to $m/2$.
The strict inequality and the half-step error bound give
$2j<m\le 2j+1$. Integrality forces $m=2j+1$, so this is a midpoint.
The tie rule makes $j$ even, giving $m=4n+1$ for an integer $n$.

## Exact controls

[replay.py](replay.py) compares 28 Python `Fraction` calculations with
Lean evaluations. It uses the [exact update](../rational-output-family/replay.py)
and an independent [rounding trace](../rational-operation-rounding/replay.py).
The evaluations supply no proof hypotheses.

* Four compact triples $(-b,b,-b)$ test both signs. At $k=3$ take
  $|b|=10^{32}-1$ to force $|C|>B$. At $k=7$ take
  $|b|=\lfloor 4B/7\rfloor$ to put $|C|$ between $B/2$ and $B$.
  The controls check the scale 321 integer and both fixed roundings.
* Two compact $k=5$ evaluations use $u=(-p/B,s,-A)$ and $v=(p/B,t,-y/2)$
  with the integers in `oriented`. Negating and reversing each triple
  and exchanging endpoints gives the other orientation. Both traces
  check the exact tie, correction branches, signed residue, even index,
  inputs to the last rounding and $R(u)-R(v)=q$.
* Eighteen scalar probes take $b=\pm 3B/8$ and corrections of matching
  sign. The magnitudes are $B/2+i q$ for $i=-1,0,1,2,3$ and $B+i q$
  for $i=-3,-1,0,4$. Checks cover branch equality, both midpoint
  directions, grid indices of both parities and exact coarse points.
* Four scalar pairs have a positive exact gap of $q$. With centers
  $0,3B/4$ and outputs $B/8+i q,B/8+(i+1)q$ for $i=0,2$, the gap
  closes to zero or widens to $2q$. Reflection exchanges the moving
  endpoint. Neither case produces a strict drop.

The scalar controls isolate rounding behavior without assuming that a
triple realizes the prescribed correction.

## Offline replay and trust

Use the [pinned Lean toolchain](../../../lean/lean-toolchain) and
[locked packages](../../../lean/lake-manifest.json), including Mathlib
at `f369f66ea08e49c46a2fffaceb6699e6bef11555`. From the repository root,
select the absolute directory of prebuilt packages and run

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-half-split/replay.py
```

The sole direct parent is [rational-cross-round](../rational-cross-round/replay.py).
Both stages share a Lean module so private lemmas remain available.
[`checked_stage`](../rational-shared-precision/replay.py) reconstructs the
suffix and checks both concatenations, including with a cached parent.
[`check_prefix`](../rational-outer-order/replay.py) checks byte counts,
SHA-256 and [unique command inventories](../rational-outcomes/replay.py).
For assembly and Python controls alone, run

```sh
uv run --offline --no-project --no-cache python3 -B - <<'PY'
from runpy import run_path

driver = run_path("research/numspec-semantics/rational-half-split/replay.py")
source, expected = driver["replay"]()
print(len(source), len(expected))
PY
```

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 1142 | 2130 | 3792966 | 128082 |
| Suffix | 6 | 28 | 39831 | 783 |
| Joint | 1148 | 2158 | 3832797 | 128865 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Parent | `8fe2ec7ee3034f3421d99c21c0a4a83cf24d0b78accc76143bab5f11fc7f9d34` | `43743b97c3fc8d5a3b78da74d2e4a2092af6e170a8565e8eb986a32b2d53cb4d` |
| Suffix | `9a5ea0eb2cf923a6b719d1cc1d82744d4dc1417001cb99a19eff03ee438d8333` | `45807ddd032620ba6d9f099a4f891db174a1af3925ee22772f9f727a2efd2120` |
| Joint | `6b2204cd5bb3362f48f227db94d46bdaca8306749307c339123588a82d99c00e` | `ce2555db2c39d0666033b8565025ce25b4c39adf2baca672f9d3562dadeeb25c` |

The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 3600-second timeout.
Success requires exit zero, empty stderr and byte-exact stdout. The
public theorem and all five private lemmas must each report precisely
`propext`, `Classical.choice` and `Quot.sound`. Proof checking relies on
the Lean kernel and pinned libraries. Reproducing the transcript also
depends on Python, local files and subprocess transport.
