# Common output for corrections across the threshold

[CrossGeometry.lean](CrossGeometry.lean) proves
`NumSpec.Edge.compactDyadic_cross_geometry` for rational states. Write
$B=2^{106}$, $r=3/2^{109}$, $H(w)$ for the [exact local Rusanov update](../Checker.lean)
at step $r$, and $C(w)=b-H(w)$ for its signed correction at center $b$.

Suppose $u\le v$ componentwise, the center increases strictly, and every
coordinate $x$ satisfies $r|x|\le 21/50$. At least one outer coordinate
of either endpoint must have magnitude strictly below $5/4$. If
$H(u)=H(v)$ and exactly one correction has magnitude at most $B/2$, then

$$
2^{105} < |H(u)| = |H(v)| < 2^{106}.
$$

The non-strict comparison includes equality on the low side. The theorem
requires neither compactness nor a rounding hypothesis. It locates the
common exact output in a case relevant to [operation rounding](../rational-operation-rounding/README.md).
The [rounding argument](../rational-cross-round/README.md) excludes this
open interval for a spurious drop at step $r$. The
[joint proof](../rational-427-verdict/README.md#excluding-spurious-drops)
uses localization to rule out such drops at 428 bits on all compact
dyadic witnesses for $c\le21/50$.

## Why the centers must be large

Put $M=28B/25$ and $e=B/100$. Since $rM=21/50$, both boxes give
$|x|\le M$. Call the centers $s<t$. We can assume $|s|\le t$.
Otherwise replace the pair by $(R(v),R(u))$ where
$R(a,b,d)=(-d,-b,-a)$. This preserves order and strict center increase,
exchanges the two absolute corrections and negates the common output.
The [reflection and outer monotonicity lemmas](../rational-high-geometry/HighGeometry.lean)
apply directly to these rational inputs.

Fix both outer coordinates $a,d$ from an endpoint with a small neighbor.
Moving only the outer coordinates from their lower to their upper values
can only increase the update. With either choice of endpoint, equality
therefore gives $H(a,t,d)\le H(a,s,d)$. Define

$$
m_y(x)=\max(|x|,|y|),\qquad G_y(x)=m_y(x)(x-y),\qquad
\Delta G_y=G_y(t)-G_y(s).
$$

By [the center increment identity](../rational-strict/Strict.lean) and
$r(16B/3)=2$, we have

$$
(16B/3)(t-s)\le \Delta G_a+\Delta G_d.
$$

The proof compares products throughout. In the chosen orientation
$0\le m_y(t)-m_y(s)\le t-s$, and

$$
\Delta G_y=m_y(t)(t-s)+(m_y(t)-m_y(s))(s-y).
$$

* If $s\le B/2$, this gives the upper bound $(M+B/2+|y|)(t-s)$.
  Since $|a|+|d|\le M+e$, the sum has coefficient at most
  $3M+B+e<16B/3$, a contradiction.
* Now $s>B/2$, so $3s>M$. For the small neighbor the coefficient
  is at most $M+s+e$. For the other neighbor put $z=|y|$.
  The coefficient is at most $M+2s$ if $z\le s$ by the same estimate,
  and if $z\ge t$ the speed stays constant. For $s\le z\le t$ the
  second term is at most $(t-z)(s+z)$. The required bound follows from

$$
2s(t-s)-(t-z)(s+z)=(z-s)(z+2s-t)\ge 0.
$$

Thus $16B/3\le 2M+3s+e$, which forces $s>B$.

## From corrections to the common output

For either center $b>B$, outer monotonicity bounds its signed correction
below by $C(M,b,M)=rM(b-M)>-B/2$. Also $C(v)-C(u)=t-s>0$.
If $|C(v)|\le B/2$, both corrections would lie in the closed interval.
The mixed hypothesis therefore gives $|C(u)|\le B/2$ and $C(v)>B/2$.
Consequently

$$
B/2<s-B/2\le H(u)=H(v)<t-B/2\le M-B/2<B.
$$

Absolute values transfer the result back through reflection.

## Rational controls

[The replay](replay.py) computes each correction independently with Python
`Fraction` using $r(d^2-a^2+2G_a(b)+2G_d(b))/4$. Each Lean evaluation
compares the eight hypotheses, both exact outputs, both signed corrections,
each threshold decision and both strict output bounds with Python.

For $s=129B/125$, $t=839B/750$, take $u=(-s,s,0)$ and $v=(-s,t,0)$.
Both this pair and its reflection satisfy all geometric hypotheses.
The reduced denominator of $s$ is 125, so neither pair has compact
dyadic states. These ties give no rounded verdict counterexample.

| Pair | $C(u)/B$ | $C(v)/B$ | Common output divided by $B$ |
| --- | ---: | ---: | ---: |
| Original | $49923/100000$ | $175769/300000$ | $53277/100000$ |
| Reflected and exchanged | $-175769/300000$ | $-49923/100000$ | $-53277/100000$ |

The other 16 controls check which hypotheses fail after perturbations.

* Halving the step, repeating an endpoint, decreasing $t$ by one and
  reversing one outer comparison exercise the step, strict center,
  equality and order tests. Setting both right neighbors to $1$ or
  $5/4$ tests the strict small-neighbor cutoff.
* Centers at $M$ and $M+1$ test the upper box. Reflection tests the lower box.
* With $x=26B/25$, the pair $(-x,x,0),(-x,83B/75,0)$ still ties
  and fails only the mixed hypothesis.
* For neighbors $-B/3$ on both sides, the correction and output equal
  $B/2$ at center $B$. Adjacent centers probe the threshold from both
  sides. Constant triples at $B-1,B,B+1$ probe the strict upper output bound.

These examples supply no proof premises or compactness claims.

## Offline replay and trust

Use the [Lean pin](../../../lean/lean-toolchain) v4.30.0-rc1 and
[locked packages](../../../lean/lake-manifest.json) with Mathlib at
`f369f66ea08e49c46a2fffaceb6699e6bef11555`. From the repository root,
point `LEAN_PACKAGES` to the absolute directory containing prebuilt packages.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-cross-geometry/replay.py
```

The driver loads only the [penultimate verdict parent](../rational-penultimate-verdict/replay.py)
and calls its replay once. The suffix shares the parent's Lean module
so the private helpers remain available. A caller can inject that same
parent with its replay cached. [`checked_stage`](../rational-shared-precision/replay.py)
reconstructs the suffix against the parent and checks both streams.
[`check_prefix`](../rational-outer-order/replay.py) verifies the sizes,
SHA-256 digests and [unique report and evaluation inventories](../rational-outcomes/replay.py)
for all three parts.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 1132 | 2088 | 3732746 | 126799 |
| Suffix | 6 | 18 | 31377 | 743 |
| Joint | 1138 | 2106 | 3764123 | 127542 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Parent | `6ea66cf8a12c2da285afac3a4f6b410e75bf29429423b706faaf87d3df45b5d3` | `d57f8b7d65067950198ec883950ce18b379f80e8ec2fdef3a95360216d286db3` |
| Suffix | `b27f2382e4daad1b63702b693abf93a68f9a0503905341c61a8156ee1f448733` | `8a27bedb0eb11dc2bb84f354000fe9d2dcabb97da6fb3fcbc3d12fb7c7165248` |
| Joint | `1161377688bb737432cb49b7f286dcec2381070e8735855cf6a997fef81be133` | `def4c6c4fbbbea4e85e8a1fba02825d4ddc31f93752ddf0e1159fc9aae0d3475` |

The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 3,600-second timeout.
It requires exit zero, empty stderr and byte-exact stdout. Each of the
five private helpers and the public theorem must report only `propext`,
`Classical.choice` and `Quot.sound`. The proof relies on the Lean kernel
and the pinned libraries. Transcript reproduction additionally depends
on Python, the local files and subprocess I/O.
