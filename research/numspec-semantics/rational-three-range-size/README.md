# Step-three residue size for 1,027,000 guard indices

[ThreeRangeSize.lean](ThreeRangeSize.lean) proves
`NumSpec.Edge.compactDyadic_three_range_size` over the integers.
It supplies the strict size hypothesis $|R|<Q$ for a separate
obstruction argument. It gives no new `First428` bound, establishes
no geometry or rounding behavior and leaves open whether a miss can occur.

## Hypotheses

Set $B=2^{106}$ and $K=1027000$. The side $e$ is $-1$ for a small
left neighbor and $1$ for a small right neighbor. The intended motion
is from $X/B$ to $(X+n)/B$. For centers $S+a,S+b$ the intended
difference is $h=b-a$, but the proof needs neither that identity
nor a formula for $A$.

$$
0<h<2K,\quad 0\le n<3K^2,\quad
1066n\le1000h(5K+5-3h)
$$

$$
|b|\le K,\quad |a+b|\le2K-h,\quad |X|\le3B
$$

Define $Q=hB-en$ and $R=5h^2+n^2(A+eh(22+15(a+b)))$. The last
hypothesis is $|G|\le10$, where

$$
G=AB^2+2n(11+15b)B-15en^2+30QX.
$$

In the step-three application, $G$ represents five times the signed
update difference in units of $2^{-323}$.

## Proof

Write $N=3K^2$. Since $h\ge1$ and $|en|\le hN$, we have
$h(B-N)\le Q$ and $|Q|\le h(B+N)$. Isolating $AB^2$ in $G$
and bounding the other terms gives

$$
|A|B^2\le h\big(10+2N(11+15K)B+15N^2+90(B+N)B\big)<91hB^2.
$$

Use $5h^2\le10Kh$, the sum bound and $91+22\le15\cdot11$ to get

$$
|R|\le h\big(10K+15n^2(2K+11-h)\big).
$$

Let $u=25h$, $v=6(5K+7-3h)$ and $z=14(2K+11-h)$.
The cost forces $5K+5-3h\ge0$, so all three factors are nonnegative.
Their weighted sum $T=2u+2v+z=88K+238$ is independent of $h$.
With $x=5(u+v)$ and $M=2T$, the square $(u-v)^2$ gives
$100uv\le x^2$ and $10z=5M-4x$. The identity

$$
M^5-x^4(10z)=(M-x)^2(M^3+2M^2x+3Mx^2+4x^3)
$$

gives $10^5u^2v^2z\le x^4(10z)\le M^5$, hence $5^5u^2v^2z\le T^5$.
Squaring $1066\cdot25\cdot6n\le1000uv$ now bounds the motion term.
For $D=5^5(1066\cdot25\cdot6)^2\cdot14$, the final comparison is

$$
D\big(10K+15n^2(2K+11-h)\big)
\le D(10K)+15\cdot1000^2 T^5 < D(B-N).
$$

Lean checks the closed numerical inequalities with `decide +kernel`.
Cancel $D$ and multiply by $h>0$ to conclude $|R|<Q$.

## Exact controls

[replay.py](replay.py) generates 25 distinct Lean evaluations.
Python computes both numerical bounds with rational arithmetic.
Lean compares the exact integer margins after clearing denominators.
The coefficient bound for $A$ holds at both values of $K$. The final
margin is positive at $K=1027000$ and negative at $1028000$.
Failure of this estimate at the larger value leaves the residue
question there open.

Seven synthetic cost tests take the largest allowed $n$ at
$h=1,2,513500,855834,1027000,1711667,1711668$.
The last value is the largest feasible $h$. Each test checks that
$n+1$ exceeds the budget and compares the scaled product and the
fifth-power identity. These tests assume no gap data.

Eight examples satisfy every premise. For both signs we take
$n=X=A=a=b=0$ and $h=1$, then $n=0$, $h=1711668$, $b=K$,
$a=K-h$, $X=3eB$ and $A=-90eh$. In the four moving examples
below, $a=b-h$ and solving for $X$ gives an integer. Python
recomputes $G/B^2$ using fractions and Lean evaluates $G$ directly.

| $h$ | $n$ | $e$ | $b$ | $A$ | $G$ |
| --- | --- | --- | --- | --- | --- |
| 1 | 2 | -1 | -1 | -22 | 4 |
| 4 | 2 | -1 | 0 | -184 | -8 |
| 3 | 1 | 1 | -1 | 168 | 1 |
| 4 | 1 | 1 | 0 | 136 | -1 |

Shifting each moving example by $X\mapsto X\pm1$ gives eight
synthetic failures of the gap premise. The gap changes by $\pm30Q$.
Where $h=b-a$, the controls also compare the exact quotient in

$$
h^2(G+5)-R=Q\big(A(hB+en)+2nh(11+15b)+30h^2X\big).
$$

This cancellation check concerns the samples only. The examples
supply no proof premises and make no claim about realizable updates.

## Offline replay

Use the [pinned toolchain](../../../lean/lean-toolchain) with prebuilt
packages. Set `LEAN_PACKAGES` to the absolute packages directory.
From the repository root run

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
flock -x /tmp/numspec-boundary-E-launch.lock uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-three-range-size/replay.py
```

The driver calls [the direct parent](../rational-next-verdict/replay.py)
once and appends the proof, seven axiom reports and 25 evaluations.
[`checked_stage`](../rational-shared-precision/replay.py) independently
reconstructs the suffix. The driver checks unique commands and pins
both streams by count, byte length and SHA-256 at all three levels.
The transcript count treats two indented continuation lines in the
parent as part of their preceding evaluations.

The [full verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 5,400-second timeout.
Success requires exit zero, empty stderr and byte-exact stdout.
The kernel checks the proofs. The six private lemmas and the public
theorem report only `propext`, `Classical.choice` and `Quot.sound`.

For the independent check, the focused input consists of the five
import lines from the pinned parent followed by the entire suffix.
The cached assembly uses the saved parent source and stdout after
checking both against the parent pins. It checks the combined streams
without rerunning Lean on the parent. Full elaboration of the combined
module remains a separate integration check.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | --- | --- | --- | --- |
| Parent | 1486 | 3493 | 6883645 | 171295 |
| Suffix | 7 | 25 | 27096 | 889 |
| Full | 1493 | 3518 | 6910741 | 172184 |

| Part | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Parent | `a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a` | `47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a` |
| Suffix | `a2b15f79a2f8a26ab7171bac543019adea1aea90ef0d45380cd783390f8930c5` | `52f0c5ce822328cf0f5fb50eaba5d019ce8b6adaee099942276a2e64f84cf184` |
| Full | `f76f3391e8314a97e553db9218a3042824f02f236016c415c70e24a181fd08c2` | `671157935b9cd9b6d9a1d5a45b82d1fe8a1a121575710df28533194a0abf9e0d` |
