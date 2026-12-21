# Step-three arithmetic and reflection at 427 bits

[Three427Arithmetic.lean](Three427Arithmetic.lean) proves three theorems in
`NumSpec.Edge` for a single [local flux](../Checker.lean) update. Write

$$
B=2^{106},\qquad q=2^{-323},\qquad r=\mathtt{first428Step}=3/2^{109},
$$

$$
S=\mathtt{first428Lower}=86538280975580460475508272153669,
\qquad T=S+1027000.
$$

Each theorem assumes `CompactDyadicStates u` and `inBox r (r*T) u`.
For $u=(a,b,d)$ this means each field has magnitude at most $T$,
a reduced numerator of magnitude below $10^{32}$ and a reduced
power-of-two denominator below $10^{32}$. Let $H$ be the exact update,
$H_r$ the [operationally rounded update](../rational-operation-rounding/OperationRounding.lean)
at the same step and $J(a,b,d)=(-d,-b,-a)$. Rounding uses 427 binary
significand bits, ties to even and unbounded exponents.

* `compactDyadic_three427_faces` proves that the two rounded face
  evaluations equal their exact values and that rounding their difference
  leaves it unchanged.
* `compactDyadic_three427_arith` proves $|H_r(u)-H(u)|\le 32q$.
  If the two values differ, at least one field has magnitude below $5/2$.
* `compactDyadic_three427_reflect` proves $H_r(Ju)=-H_r(u)$.

## Proof

A number at scale $k$ is an integer multiple of $2^{-k}$. If its magnitude
is below $2^m$ and $k+m\le427$, [scaled integer exactness](../rational-scaled-integer/ScaledInteger.lean)
fixes it under rounding. [Compact dyadic inputs](../rational-dyadic-exact/DyadicExact.lean)
have scale 106 and magnitude below $2^{107}$.

The [earlier face argument](../rational-next-three-arithmetic/NextThreeArithmetic.lean)
still works because $15T=16B+15405011$ and $rT<1/2$.
The proof checks the constants, squares, sum, average, jump, speed product
and diffusion separately. The [face bound](../rational-dyadic-sharp/DyadicSharp.lean)
gives $3T^2/2<2^{213}$ for the last subtraction at scale 214.

For $\Delta=F(b,d)-F(a,b)$ the [rectangle estimates](../rational-high-arithmetic/HighArithmetic.lean)
give two bounds.

* If either outer magnitude is below $5/4$, it is below 2. Then
  $|\Delta|\le(7T^2+4T+4)/4<2^{213}$ at scale 214.
* Otherwise [both outer fields have scale 105](../rational-penultimate-arithmetic/PenultimateArithmetic.lean).
  The center square cancels, so $\Delta$ has scale 213 and
  $|\Delta|\le 2T^2<2^{214}$.

Only the correction $C=r\Delta$ and the subtraction from $b$ can now
round. The [guard bounds](../rational-dyadic-guard/DyadicGuard.lean)
give $|C|,|H(u)|<2^{107}$. By the [relative error bound](../rational-round-bounds/RoundBounds.lean),
the correction costs at most $2^{-427}2^{107}=8q$. Thus
$|b-\mathrm{RN}(C)|\le 2^{108}$ and the final rounding costs at most
$16q$. The sum is within $32q$.

When all three magnitudes are at least $5/2$, the compact numerator
limit gives [scale 104](../rational-427-arithmetic/Arithmetic427.lean).
The faces and their difference then have scale 210. Both the correction
and the exact result have scale 319, so $319+107=426$ bits suffice for
these values.

Reflection preserves compactness and box membership. Apply the faces
theorem to $u$ and $Ju$ to write each rounded update in the form

$$
H_r(u)=\mathrm{RN}\bigl(b-\mathrm{RN}(b-H(u))\bigr).
$$

[Exact reflection](../rational-high-geometry/HighGeometry.lean) negates
$H(u)$, and $J$ negates $b$. Applying [oddness of rounding](../rational-operation-law/OperationLaw.lean)
first to the correction and then to the subtraction proves the result.

## Numerical controls

[replay.py](replay.py) compares Lean evaluations with exact fractions and
an [independent rounding trace](../rational-operation-rounding/replay.py).
Each trace checks both faces, their difference, the correction, the final
subtraction, the signed error and reflection. Pairs run as $(u,v)$ and
$(Jv,Ju)$. Gaps are second minus first. Errors are rounded minus exact.

### Compact inputs

The following pairs tie exactly and remain tied after rounding.

| First triple | Second triple | Largest magnitude |
| --- | --- | --- |
| $(2-S,S-2,-3/2)$ | $(3-S,S+1,-3/2)$ | $S+1$ |
| $(2-S,S-2,-3)$ | $(4-S,S+1,-3)$ | $S+1$ |
| $(1-S,S-1,2)$ | $(3-S,S+2,2)$ | $S+2$ |
| $(1-S,S-1,-2)$ | $(5-S,S+2,-2)$ | $S+2$ |

Shifting both last fields by $j/B$ for $j=\pm4$ preserves compactness.
The exact and rounded gaps both equal $18Bjq$. Rounding leaves each
shifted endpoint's update unchanged.

For $X=-54086425609737787797192670096048$ the pair
$(X/B,S,1-S)$ and $((X+5)/B,S+1,1-S)$ has exact gap $-85q$ and
rounded gap $-84q$. The endpoint errors are $(0,q)$ in the original
orientation and $(-q,0)$ after reflection and exchange.

For $t=S+2$ and $t=T$, put $e=1/B$. The correction alone changes by
$-q$ at $(e,t,-t)$ and by $q$ at $(-t,t,e)$. At $(t,t,e)$ only the
final subtraction changes, by $-q$. Reflection reverses each error.
The controls also check the strict cutoffs at $5/4-2e,5/4$ and
$5/2-4e,5/2$, and the corner $(-T,T,T)$.

### Outside the hypotheses

Shifts of $j=\pm1$ in the tie table are artificial. The reduced
numerators exceed the compact limit. Both endpoint errors are $-q$
before reflection, so both gaps still equal $18Bjq$. Near $-3$ every
magnitude exceeds $5/2$ despite a changed result. The compact triple
$(T+1,T+1,e)$ and its reflection both lie outside the box.

## Offline replay and trust

Use the [pinned toolchain](../../../lean/lean-toolchain) and
[locked packages](../../../lean/lake-manifest.json). Set `LEAN_PATH`
to the absolute prebuilt library directories and `LEAN_LOCK` to the
shared launch lock file. Run the full replay from the repository root.

```sh
flock -x "$LEAN_LOCK" uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-three-427-arithmetic/replay.py
```

The driver calls the [direct parent](../rational-next-verdict/replay.py)
once and checks loader restoration. It pins both streams at each stage,
checks command counts and uniqueness, and uses `checked_stage` to compare
the assembled bytes against the source, reports and evaluations. A single
module retains access to the parent's private lemmas.
The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 5400-second timeout.
It requires zero exit status, empty stderr and byte-exact stdout.
All five new reports require only `propext`, `Classical.choice` and
`Quot.sound`. Numerical controls supply no proof premises.

| Streams | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | --- | --- | --- | --- |
| Parent | 1486 | 3493 | 6883645 | 171295 |
| Suffix | 5 | 151 | 337045 | 1288 |
| Full | 1491 | 3644 | 7220690 | 172583 |

| Streams | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Parent | `a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a` | `47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a` |
| Suffix | `a4eb9c399415c4a7e075140c4c2549ddcedd3d962292658d59f457ac6094da5e` | `0b4d52fbd374fcadded495548d120a7e12fbca0fd00e28731d350695565d2712` |
| Full | `72e47434a530d5efcc9130138b8c4e76879ebc41cb607cbed6554789142cd8c4` | `6c0542b32e0ea2578fee5b0d0fcb68364e92748689dd0ae24b05a42756d34232` |
