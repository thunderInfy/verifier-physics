# Order at a high rounded tie

[HighGeometry.lean](HighGeometry.lean) proves `NumSpec.Edge.compactDyadic_high_order`.
Write $B=2^{106}$, $N=10^{32}$ and $r=3/2^{109}$. For a triple
$w=(a,b,d)$ let $H(w)$ be the [exact update](../Checker.lean) for the
local Rusanov flux. Let $R$ denote [binary nearest-even rounding](../rational-operation-rounding/OperationRounding.lean)
at 429 significant bits.

Suppose $u,v$ are [compact dyadic triples](../rational-dyadic-exact/DyadicExact.lean)
in componentwise order and $R(H(u))=R(H(v))$. If **one and the same**
endpoint $w$ satisfies both $|H(w)|\ge B$ and
$\min(|a|,|d|)<2$, then $H(u)\le H(v)$. The magnitude threshold includes
equality. The small-neighbor test is strict.

The [joint verdict proof](../rational-high-verdict/README.md) supplies
these hypotheses for a hypothetical missed drop at 429 bits on compact
dyadic witnesses with $c\le1/2$. Passing guards give order. Steps up to
$2/2^{109}$ already preclude a drop. For larger steps the boxes widen
to $1/2$, so the [arithmetic theorem](../rational-high-arithmetic/README.md)
identifies both updates with one final rounding. Monotonicity forces a
tie if a strict drop disappears. At least one endpoint must then change,
and the arithmetic theorem gives $r=3/2^{109}$ and both size conditions
at that endpoint. The order conclusion here contradicts the drop.

## Why the centers are positive after reflection

The [compact state bound](../rational-dyadic-sharp/DyadicSharp.lean)
gives a common bound $N$ for all six magnitudes. No additional box
hypothesis is needed since $rN<1/2$. The identity $F(-y,-x)=F(x,y)$
gives $H(Tw)=-H(w)$ for $T(a,b,d)=(-d,-b,-a)$. For a negative
exceptional update, pass to $(Tv,Tu)$. This keeps the triples ordered
and preserves the tie by [oddness](../rational-operation-law/OperationLaw.lean).
The reflected endpoint still has a small neighbor.

Now one exact update is at least $B$. The kernel checks
$R(3B/4)<R(B)$ directly. By [monotonicity](../rational-round-bounds/RoundBounds.lean)
the other exact update exceeds $3B/4$. Evaluating at the largest
possible neighbors bounds the lower triple's update by

$$
H(a,b,d)\le H(N,b,N)=b+rN(N-b)\le (b+N)/2.
$$

Since $N<5B/4$, the lower center exceeds $B/4$. Order gives the same
bound for the upper center.

## Which neighbors to hold fixed

At the positive exceptional endpoint, suppose $a\le 2$. Increasing
the neighbors to $2,N$ bounds the update above by

$$
P(b)=b+\frac r4(N^2+4+4b-2b^2-2Nb).
$$

Here $2\le b\le N$, so the two face speeds are $b$ and $N$.
The difference $P(N)-P(b)$ factors as
$(N-b)(1-r(2b+4N-4)/4)\ge0$ by $rN\le1/2$. But
$P(N)=N-r(3N^2-4N-4)/4<B$. This forces $a>2$ and hence $|d|<2$.

For centers $0\le s\le t\le N$, fix a neighbor $z$ with $|z|\le N$
and $z\ge-c$ for $c\ge0$. Set $m(x)=\max(|x|,|z|)$ and
$g_z(x)=m(x)(x-z)$. The speed increment lies between zero and $t-s$,
including when the interval crosses $|z|$. Thus

$$
\begin{aligned}
g_z(t)-g_z(s)
 &= m(t)(t-s)+(m(t)-m(s))(s-z) \\
 &\le (2N+c)(t-s).
\end{aligned}
$$

Use $c=0$ on the left and $c=2$ on the right.
The [center increment identity](../rational-strict/Strict.lean)
then gives

$$
H(a,t,d)-H(a,s,d)\ge (1-r(4N+2)/2)(t-s)\ge0.
$$

If $u$ supplies the exceptional neighbors, increase the center first
and then the neighbors. If $v$ supplies them, increase the neighbors
first and then the center. In either order the neighbor change uses
monotonicity of the flux in its first argument and antitonicity in
its second. Reflection returns the desired inequality in the
original orientation.

## Independent comparisons

[replay.py](replay.py) uses Python `Fraction`, the
[exact flux calculation](../rational-output-family/replay.py) and the
[rounding trace](../rational-operation-rounding/replay.py). The trace
finds a binary exponent by repeated scaling and applies nearest-even
integer rounding to an exact fraction. Each comparison checks both
exact and rounded outputs against Lean, along with the step, compact
fields, order, tie, both exceptional tests and conclusion. The field
test checks the reduced denominator against the power of two given
by its integer logarithm.

The 13 pairs and their 13 reflected reversals include the following.

- With $M=N-1$, the repeated triple $(M,M,-1/B)$ gives an inexact
  high update and a tie satisfying every premise.
- Changing a neighbor across the strict cutoff at $2$ or $-2$ tests
  which endpoint qualifies. Center changes, reversed order, a zero
  step, a small left neighbor and a strict drop below the threshold
  test failed premises. Constant triples sample $B-1,B,B+1$.
- Moving $2$ or $-2$ inward by $2^{-340}$ creates a strict increase
  hidden by a tie with just one qualifying endpoint. The perturbed
  state exceeds the compact field limits. The controls require that
  failure in both orientations.

The last evaluation checks both signs at $3B/4$ and $B$ and the two
half-spacing points $B-2^{-324}$ and $B+2^{-323}$ with their negatives.
The controls provide no proof assumptions.

## Offline replay

Run from the repository root with an absolute directory of prebuilt
packages for the [pinned toolchain](../../../lean/lean-toolchain).
Adjust `LEAN_PACKAGES` if those packages are elsewhere.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-high-geometry/replay.py
```

The driver appends only this suffix to the
[compact miss replay](../rational-compact-miss/replay.py). It checks
the [command counts](../rational-outcomes/replay.py) and both byte
streams with [check_prefix](../rational-outer-order/replay.py).

| Part | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 1,010 | 1,474 | 2,613,118 | 111,642 |
| High geometry | 9 | 27 | 45,264 | 1,100 |
| Full | 1,019 | 1,501 | 2,658,382 | 112,742 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Parent | `0e1be62de753051308f0bc57e276166dfa97a9f6b287e1472c8048ba5bb54aa5` | `b538bf6ec24f7883b3ee27bba1c44aac1dd20578a78aedd702921c024379fb38` |
| High geometry | `f2bc693b5d645b041ff8eaa150c3c9b7d04005d49819f28a1f091b162d6d7b70` | `000ae8287e8d5e2c52b9267ba956ce9d4e8374408cdd781ee61ec2dca58a23fc` |
| Full | `87f1f442ee8837516eefd9685973ef634f642e4b6f311fca6a89bab67934ef7d` | `73119a2062dd6d88970081469b129fcca2dded44fbce30ffbdde0ec05f6fdc79` |

To verify [checked_stage](../rational-shared-precision/replay.py)
compatibility alone, cache the parent during the assembly check.

```sh
uv run --offline --no-project --no-cache python3 -B - <<'PYTHON'
from functools import cache
from runpy import run_path
from unittest.mock import patch

d = run_path("research/numspec-semantics/rational-high-geometry/replay.py")
with patch.dict(d["PARENT"], replay=cache(d["PARENT"]["replay"])):
    parent = d["PARENT"]["replay"]()
    if d["checked_stage"](d, "HighGeometry.lean", *parent) != d["stage"]():
        raise ValueError("Unexpected high geometry suffix.")
PYTHON
```

The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 1,800-second timeout.
It requires a zero exit status, empty stderr and byte-identical stdout.
The proof relies on the Lean kernel and the pinned libraries.
Axiom reports cover the public theorem and all eight private helpers,
with only `propext`, `Classical.choice` and `Quot.sound` expected.
The assembly and output checks additionally rely on the local sources,
Python runtime and subprocess transport.
