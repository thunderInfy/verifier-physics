# One final rounding for compact dyadic updates at 429 bits

[HighArithmetic.lean](HighArithmetic.lean) proves
`NumSpec.Edge.compactDyadic_high_arithmetic` for one triple
$u=(a,b,d)$ and step $r$. Assume [compact dyadic fields](../rational-dyadic-exact/DyadicExact.lean),
$r>2/2^{109}$ and $r\max(|a|,|b|,|d|)\le 1/2$.
With the [local Rusanov flux](../Checker.lean) $F$, write
$D=F(b,d)-F(a,b)$ and $H=b-rD$.

The [operation-rounded update](../rational-operation-rounding/OperationRounding.lean)
at 429 bits equals $\mathrm{RN}_{429}(H)$. If this differs from $H$,
then all three conditions hold.

- $r=3/2^{109}$
- $|H|\ge 2^{106}$
- $|a|<2$ or $|d|<2$

The implication is one way and concerns one triple. The
[joint verdict proof](../rational-high-verdict/README.md) applies it to
both triples of a compact dyadic witness for $c\le1/2$. A missed strict
drop would force a rounded tie with a changed endpoint. The conditions
above then let the [order theorem](../rational-high-geometry/README.md)
exclude the drop. With the small steps handled separately, the two
Boolean checks agree for every $p\ge429$. Exact update recovery on all
admissible triples [still needs 430 bits](../rational-dyadic-guard/README.md)
for $1/3\le c\le1/2$. At 428 bits the [correction can also change](../rational-penultimate-arithmetic/README.md).
For $c\le2/5$, the [verdict proof](../rational-penultimate-verdict/README.md)
uses a bound on the total error and an [exact separation estimate](../rational-penultimate-secant/README.md).

## Where the bits go

Set $B=2^{106}$, $N=10^{32}$ and $S=\max(|a|,|b|,|d|)$.
Scale $j$ means that multiplication by $2^j$ gives an integer.
The reduced field limits put the states on scale 106 and the step on
scale 109. In particular $r=k/(8B)$ with integer $k\ge 3$.

The [face exactness lemma](../rational-dyadic-exact/DyadicExact.lean)
already evaluates each face exactly on scale 214. To bound their difference,
`highArithCorners` uses [monotonicity in the face inputs](../rational-strict/Strict.lean).
For $|x|\le X$, $|y|\le Y$ and $M=\max(X,Y)$, the corners $(-X,Y)$
and $(X,-Y)$ give

$$
X^2+Y^2-2M(X+Y)\le 4F(x,y)\le X^2+Y^2+2M(X+Y).
$$

Taking both radii equal to $S$ puts both faces in $[-S^2/2,3S^2/2]$.
Thus $|D|\le 2S^2\le 2N^2<2^{214}$, so the subtraction fits in
428 bits. The product $rD$ and the exact update $H$ have scale 323.
At this scale every magnitude below $B$ fits in $323+106=429$ bits.
`highArithFixed` also checks $B$ and $-B$ directly by kernel reduction.

## Why the product is exact

For $k\ge4$ the box gives $S\le B$. Also
$|rD|\le 2rS^2\le S$, and [the endpoint bound](../rational-dyadic-guard/DyadicGuard.lean)
gives $|H|\le S$. Both values round exactly, including at the endpoints.

For $k=3$ there are two cases.

1. If both outer magnitudes are at least 2, each reduced outer denominator
   is below $N/2<B$ and divides $2^{105}$. In the difference of the two
   square sums the center squares cancel. The remaining squares have
   scale 210 before division by four. Each speed times a state difference
   has scale 212 before division by two. Their combination gives $D$
   on scale 213. Now $rD$ and $H$ have scale 322, and `guard_sizes`
   bounds both magnitudes strictly below $2^{107}$. Both fit in 429 bits.
2. If either outer magnitude is below 2, apply the corner estimate with
   radii $2,N$ or $N,2$ on its face and $N,N$ on the other. Subtracting
   the bounds in both directions gives
   $|D|\le (7N^2+4N+4)/4$. Consequently
   $|rD|\le 3(7N^2+4N+4)/(32B)<B$. The product still rounds exactly.
   Only the last subtraction can change the answer, and a change requires
   $|H|\ge B$.

## Independent arithmetic controls

[replay.py](replay.py) uses Python `Fraction` with the
[exact face formula](../rational-output-family/replay.py) and the
[operation trace](../rational-operation-rounding/replay.py). The latter
finds the binary exponent by repeated scaling and rounds to nearest with
ties to even. Each control checks compactness, the box, the difference
grid and the operation trace. Lean evaluates the guard, exact and rounded
faces, rounded difference and product, exact update, final rounding and
full rounded update against those values.

| Step index | Cases | Coverage |
| --- | ---: | --- |
| 3 | 8 | Four changed outputs of both signs, two small outputs, a large exact output and a product above $B$ |
| 4 | 4 | Both signs of $B$ as products and as outputs |
| 5 | 2 | A small neighbor in each outer position with center magnitude $\lfloor 4B/5\rfloor$ |

The controls include $(B+1)/B$, whose full denominator $B$ is compatible
with magnitude above one. None of the sample computations supply proof
premises.

## Offline replay

The [parent driver](../rational-compact-miss/replay.py) supplies the entire
prefix. The new stage appends the proof, one axiom report per declaration
and 14 evaluations in the same module. This preserves access to the
parent's private lemmas. From the repository root, set `LEAN_PACKAGES`
to the absolute directory of prebuilt packages for the
[pinned toolchain](../../../lean/lean-toolchain).

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-high-arithmetic/replay.py
```

To check the assembly independently with
[`checked_stage`](../rational-shared-precision/replay.py), run

```sh
uv run --offline --no-project --no-cache python3 -B - <<'PY'
from functools import cache
from runpy import run_path
from unittest.mock import patch

d = run_path("research/numspec-semantics/rational-high-arithmetic/replay.py")
with patch.dict(d["PARENT"], replay=cache(d["PARENT"]["replay"])):
    parent = d["PARENT"]["replay"]()
    suffix = d["checked_stage"](d, "HighArithmetic.lean", *parent)
    if suffix != d["stage"]():
        raise ValueError("Unexpected high arithmetic suffix.")
PY
```

The [prefix checks](../rational-outer-order/replay.py) pin each command
inventory and both byte streams.

| Part | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 1,010 | 1,474 | 2,613,118 | 111,642 |
| New suffix | 10 | 14 | 31,752 | 1,139 |
| Full replay | 1,020 | 1,488 | 2,644,870 | 112,781 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Parent | `0e1be62de753051308f0bc57e276166dfa97a9f6b287e1472c8048ba5bb54aa5` | `b538bf6ec24f7883b3ee27bba1c44aac1dd20578a78aedd702921c024379fb38` |
| New suffix | `e38dc41ef3e4f95d0aaf72f04315dd1c545c821db3fd7fe7f8c52677996b5693` | `b8537239609732b30f9b6ed204bf430d12d9c77f043e5b831210a71d583cf4d4` |
| Full replay | `c126f08e885b3e8bbf28ca45107633578c71e798ebd798bb869c57fbb8be5e14` | `3c5c0733c16f2538a91c982d72ec7eac7408312a3e5e9b327eae484dcdfdcf8d` |

The nine private lemmas and the public theorem use only `propext`,
`Classical.choice` and `Quot.sound`. The proof relies on Lean's kernel
and the pinned libraries. The replay also relies on local source files,
Python and subprocess transport. The [verifier](../rational-diagnosis/replay.py)
runs `lean -j1 -DwarningAsError=true --stdin` with a 1,800-second timeout
and requires exit zero, empty stderr and byte-for-byte stdout agreement.
