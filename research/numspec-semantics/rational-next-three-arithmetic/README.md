# Step-three rounding at the next integer radius

[NextThreeArithmetic.lean](NextThreeArithmetic.lean) proves two results in
`NumSpec.Edge` for the [local flux](../Checker.lean). Write

$$
B=2^{106},\qquad q=2^{-323},\qquad r=3/2^{109},\qquad
T=\mathtt{first428Lower}+1=86538280975580460475508272153670.
$$

Both results assume $p\ge427$ and a [compact dyadic triple](../rational-dyadic-exact/DyadicExact.lean)
$z=(a,b,d)$ in the box at $rT=\mathtt{first428E}+\mathtt{first428Step}$.
The [rounded update](../rational-operation-rounding/OperationRounding.lean)
uses binary round-to-nearest with ties to even and unbounded exponents.

* `compactDyadic_next_three_arithmetic` bounds the absolute update error
  by $32q$. If the update changes, at least one field has magnitude below $5/2$.
* `compactDyadic_next_three_coarse` proves exact equality whenever
  $2^{104}a$, $2^{104}b$ and $2^{104}d$ are integers. It accepts a separate
  integer witness for each field, including small fields.

These statements concern a single update. The pairs below are numerical
controls for the two results.

## Proof

The box bounds all three magnitudes by $T$. We have $15T=16B+26$ and
$rT<1/2$. A value at scale $k$ is an integer multiple of $2^{-k}$.
If its magnitude is below $2^m$, the [scaled integer lemma](../rational-scaled-integer/ScaledInteger.lean)
fixes it at $p\ge k+m$.

Compactness gives scale 106 and magnitudes below $2^{107}$. The face
proof tracks the squares, sum, average, jump, speed product and diffusion
through their individual roundings. The [flux bound](../rational-dyadic-sharp/DyadicSharp.lean)
gives $3T^2/2<2^{213}$ for the final face subtraction at scale 214.
For the difference $\Delta=F(b,d)-F(a,b)$, the
[rectangle bounds](../rational-high-arithmetic/HighArithmetic.lean)
give two ways to fit 427 bits.

* If $|a|<5/4$ or $|d|<5/4$, one outer magnitude is below 2.
  Then $|\Delta|\le(7T^2+4T+4)/4<2^{213}$ at scale 214.
* Otherwise [both outer fields have scale 105](../rational-penultimate-arithmetic/PenultimateArithmetic.lean).
  The center square cancels, so scale 213 suffices and
  $|\Delta|\le 2T^2<2^{214}$.

Thus the two faces and their difference are exact.
The [guard bounds](../rational-dyadic-guard/DyadicGuard.lean) give
$|C|,|H|<2^{107}$ for $C=r\Delta$ and $H=b-C$.
By [relative error](../rational-round-bounds/RoundBounds.lean),
rounding $C$ costs at most $2^{-427}2^{107}=8q$.
Hence $|b-\mathrm{RN}_p(C)|\le 2^{108}$ and the final rounding costs
at most $16q$. The sum fits the stated $32q$ bound.

At scale 104 the faces and difference have scale 210. Multiplying by
$r$ gives scale 319, which also suffices for the update. The guard
bounds now give $319+107=426$ bits. The shared lemma
`nextThreeArithExact` proves equality on this grid.
`dyadic_state_bounds` supplies the magnitude bounds for the public
coarse theorem. If every magnitude is at least $5/2$,
[`arith427Large`](../rational-427-arithmetic/Arithmetic427.lean) gives
the same grid directly from the compact numerator limit.

## Signed controls

[replay.py](replay.py) compares Lean evaluations with exact `Fraction`
arithmetic and an [independent rounding trace](../rational-operation-rounding/replay.py).
The checks cover both faces, their difference, the correction, the
final subtraction and the signed error. They test the box at $T-1,T,T+1$,
the strict cutoffs at $5/4$ and $5/2$, and the grid with $2/B$ and $4/B$.
A 426-bit control rounds the difference. Each reflected pair exchanges
the endpoints and applies $(a,b,d)\mapsto(-d,-b,-a)$ to each triple.

For $(J,x)=(4,-3/2)$ and $(5,-3)$ the controls compare
$(3-T,T-3,x)$ with $(J-T,T,x)$. All four endpoints and their reflections
lie on the coarse grid. The exact updates tie in each pair and all
rounded updates are exact at 427, 428 and 429 bits.
At 427 bits the controls also shift both copies of $x$ by $\pm1/B$.
These shifted triples **fail compactness** because their reduced
numerators are too large. Their exact and rounded gaps are $\pm18Bq$.
Around $-3$ the update changes even though every field has magnitude
above $5/2$. The controls check this failure of localization explicitly.

For compact examples put $X=-54086425609737787797192670096048$.
The table compares $u=(s/B,T-1,2-T)$ and $v=((s+5)/B,T,2-T)$.
Gaps are upper minus lower and endpoint errors are rounded minus exact,
all in units of $q$. Each error column applies at both 427 and 428 bits.

| Start $s$ | Exact gap | Errors at $u,v$ | Reflected errors |
| --- | ---: | --- | --- |
| $X$ | $-85$ | $(0,+1)$ | $(-1,0)$ |
| $X+1$ | $486777830487640090174734030864329$ | $(+1,0)$ | $(0,-1)$ |

In either orientation the first gap increases by one unit and the second
decreases by one. All these updates are exact at 429 bits.

## Offline replay and trust

Use the [pinned toolchain](../../../lean/lean-toolchain) and
[locked packages](../../../lean/lake-manifest.json). Set `LEAN_PATH` to
the absolute prebuilt library directories and run from the repository root.

```sh
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-next-three-arithmetic/replay.py
```

The driver calls the [extension parent](../rational-427-extension/replay.py)
once and checks loader restoration. It accepts the same cached parent
injection as the [sibling drivers](../rational-three-localization/replay.py).
`checked_stage` checks the appended bytes against the source, reports and
cases. The single module keeps the parent’s private lemmas available.
Each stream pair has a pinned command inventory, byte lengths and SHA-256
digests. The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 3600-second timeout and
requires exit zero, empty stderr and byte-exact stdout. All four private
and two public declarations report only `propext`, `Classical.choice` and
`Quot.sound`. The evaluations supply no proof premises.

| Stream pair | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 1318 | 2691 | 4985343 | 148392 |
| Suffix | 6 | 141 | 361639 | 1369 |
| Full module | 1324 | 2832 | 5346982 | 149761 |

| Stream pair | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Parent | `0ac5b418ecb90f80f94dd313b6ed43ef74ed1615af6d89932f445120e77b1348` | `74c6be7f2a3830d6de596d3df1385b63e6a510a192a98e1541c1ec154be3a5cd` |
| Suffix | `3a471091710436a12021673b82f1f0d3b0609b1f629fe37aa42034adbc1bcf2b` | `1425bff127a8de82603c98aac4e06eab40289e1345c5ea08c2f1627e9981364c` |
| Full module | `8c2df389a37d4cc362f9348c2414cd3f4eb62b753df8e4adebb791729af34438` | `ec75445f059bec33ae910b3229d7bc61ace5251e673215eab59394cd99fee123` |
