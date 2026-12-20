# An exact tie reported as a drop at 428 bits

For the local Rusanov flux, the compact dyadic witness `false428` gives a
**false positive** for every rational guard $c\ge C$, where

$$
C=\mathtt{false428B}=\frac{316405589816966058613577120061845}{2^{109}},
\qquad \frac{21}{50}<C<\frac{39}{80}<\frac12.
$$

The [exact checker](../Checker.lean) rejects the pair for every $c$.
The [operation-rounded checker](../rational-operation-rounding/OperationRounding.lean)
accepts it at 428 bits exactly when $c\ge C$. Here acceptance means a
strict drop from the lower endpoint $u$ to the upper endpoint $v$.
The exact update is the same at both endpoints. A missed drop would have
the opposite verdicts, with exact acceptance and rounded rejection.

Write $q=2^{-323}$ and measure gaps as lower minus upper in units of $q$.
The following verdicts assume $c\ge C$.

| | Exact | 426 | 427 | 428 | 429 | 430 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Signed gap | 0 | −4 | 0 | 1 | 0 | 0 |
| Strict drop | no | no | no | yes | no | no |

Only 428 gives a false positive in this five-precision window. At 426
the rounded update strictly increases. The guard is sharp for this
witness because the upper center attains it. This gives an upper bound
on the [first spurious drop](../rational-428-directions/README.md) $P$,
where $21/50<P\le C$. Whether $P=C$ is open. The proof assumes no
monotonicity in precision.

## Constructing the tie

Set $B=2^{106}$, $r=5/(8B)$ and $f=\mathtt{Paper.localFlux}$. Take

$$
u=(-p/B,s,-A),\qquad v=(p/B,t,-y/2).
$$

At $(a,b,-X)$ with $b>0$ and $b\ge\max(|a|,X)$ for $X>0$, both face
speeds equal $b$. Expanding $D=f(b,-X)-f(a,b)$ gives

$$
4D(a,b,-X)=4b^2+2b(X-a)+X^2-a^2,\qquad H=b-rD.
$$

Flipping the sign of the left entry cancels its square in the difference.
Multiplying by 16 to clear the half in $y/2$ gives

$$
16(D(v)-D(u))=16(t-s)(s+t)+y^2+4ty-8sA-4A^2-8(s+t)p/B.
$$

Since a tie requires $D(v)-D(u)=(t-s)/r$, choose

$$
t=\lfloor 78B/100\rfloor,\qquad s=11B/8-t,\qquad A=B/2+21.
$$

Then $8(s+t)/B=11$ and $5$ divides $t-s$, so the target

$$
M=8sA+4A^2+16(t-s)(8B/5-s-t)
$$

is integral. The tie equation becomes $y^2+4ty=M+11p$.
Take the first integer above the positive root for $p=0$ and solve for $p$,

$$
y=1+\lfloor\sqrt{4t^2+M}\rfloor-2t,\qquad p=(y^2+4ty-M)/11.
$$

The division by 11 is exact for this choice.

| Parameter | Integer |
| --- | ---: |
| $s$ | 48272134856690975608994458060719 |
| $t$ | 63281117963393211722715424012369 |
| $A$ | 40564819207303340847894502572053 |
| $y$ | 79953732749909245494494235393403 |
| $p$ | 28243607351630552943213545352635 |

Here $0<p/B<y/2<A<s<t$, so the assumed speeds apply, all coordinates
increase strictly and the largest box product is $rt=C$.

## Why the gap opens

Let $h=H(u)=H(v)$ and write $K(z)=b-H(z)=rD(z)$ for the signed correction.
The model rounds each operation to nearest with ties to even, $j$
significand bits and unbounded exponents. The exact corrections satisfy

$$
B/4<K(u)<B/2<K(v)<B,\qquad K(u)/q\equiv K(v)/q\equiv 3\pmod 8.
$$

At 428 bits the spacing is $q$ at $K(u)$ and $2q$ at $K(v)$.
The lower correction is representable. The upper one is halfway between
indices that are odd below and even above, so rounding adds $q$.
The update subtracts that correction, giving $h$ at $u$ and $h-q$ at $v$.
Both outputs are positive and below $B/2$.

The independent traces give the following spacings and errors in units of
$q$. Errors are computed minus exact. Both face values and their difference
are exact throughout this table. The final subtraction introduces no
further error, so the gap is the upper correction error minus the lower one.

| Bits | Spacing at $K(u)$ | Spacing at $K(v)$ | Error at $u$ | Error at $v$ |
| ---: | ---: | ---: | ---: | ---: |
| 426 | 4 | 8 | 1 | −3 |
| 427 | 2 | 4 | 1 | 1 |
| 428 | 1 | 2 | 0 | 1 |
| 429 | 1/2 | 1 | 0 | 0 |
| 430 | 1/4 | 1/2 | 0 | 0 |

## Kernel proof

[False428.lean](False428.lean) works in `NumSpec.Edge` and uses the
literal fields directly. Closed calculations use `decide +kernel`.

* `false428_compact` proves the [compact dyadic condition](../rational-dyadic-exact/DyadicExact.lean).
  The absolute reduced numerator and denominator are each below $10^{33}$
  for the step and $10^{32}$ for every state. The denominator exponents
  are 109 for the step, $(106,0,0)$ for $u$ and $(106,0,1)$ for $v$.
* `false428B_eq`, `false428B_bounds` and `false428_guard` prove the
  formula and inequalities for $C$, step positivity, both boxes at $C$,
  tightness and strict coordinate order.
* `false428_tie` and `false428_gaps` prove the exact equality and five
  rounded gaps. `false428_corrections` identifies the products before
  rounding with $b-H$ and proves their signs, bounds relative to $B/2$
  and $B$, and rounding at 428. `false428_outputs` certifies the final
  values and their bounds.
* `false428_exact` rules out exact acceptance at every rational $c$ by
  the tie. `false428_rounded_iff` reads $C\le c$ from the upper box in
  one direction. Conversely, widen both boxes to $c$ and use the positive
  428-bit gap. `compactDyadic_false428` supplies the same compact witness
  for every such $c$.

## Independent controls

[replay.py](replay.py) reconstructs the integers with `isqrt` and
`Fraction`, checks divisibility and integrality, compares the expansion
with the [rational flux](../rational-output-family/replay.py) and checks
the exact tie. It also checks the reflected pair $(T(v),T(u))$ for
$T(a,b,d)=(-d,-b,-a)$. Exchanging the endpoints restores increasing
order. The signed corrections exchange and negate, preserving the gap.

The 32 evaluations comprise one exact comparison for each orientation
and three more per orientation and precision from 426 to 430.

1. The [rounding trace](../rational-operation-rounding/replay.py) checks
   the binary exponent and rounded value of every distinct nonzero
   operand of rounding against Lean. Python finds the exponent by
   repeated scaling and uses nearest-even integer rounding on fractions.
2. The endpoint comparisons check both fluxes, the difference,
   correction, final update and signed gap against Lean.
3. The guard comparisons check the positive step, both boxes, order and
   both Booleans at $C-2^{-109}$, $C$ and $C+2^{-109}$. Just below $C$
   the original upper box fails, or the reflected lower box. At and above
   $C$ the only disagreements are `(false, true)` at 428 in both
   orientations, in exact then rounded order.

## Offline replay and trust

Use the [pinned Lean toolchain](../../../lean/lean-toolchain) and
[prebuilt dependencies](../../../lean/lake-manifest.json) including
Mathlib revision `f369f66ea08e49c46a2fffaceb6699e6bef11555`. From the
repository root the following command checks the controls and assembles
the module and transcript without launching Lean.

```sh
uv run --offline --no-project --no-cache python3 -B - <<'PY'
from runpy import run_path
driver = run_path("research/numspec-semantics/rational-false-428/replay.py")
source, expected = driver["replay"]()
print(len(source), len(expected))
PY
```

For full verification, use the absolute path to the prebuilt packages
in `LEAN_PACKAGES`.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-false-428/replay.py
```

The sole direct [parent](../rational-penultimate-verdict/replay.py)
supplies the common streams. A caller can inject a cached parent with
the same streams. [checked_stage](../rational-shared-precision/replay.py)
reconstructs the suffix from the local source, reports and cases.
[check_prefix](../rational-outer-order/replay.py) checks command counts,
uniqueness, byte counts and SHA-256 digests.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 1132 | 2088 | 3732746 | 126799 |
| Suffix | 13 | 32 | 129268 | 1327 |
| Full | 1145 | 2120 | 3862014 | 128126 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Parent | `6ea66cf8a12c2da285afac3a4f6b410e75bf29429423b706faaf87d3df45b5d3` | `d57f8b7d65067950198ec883950ce18b379f80e8ec2fdef3a95360216d286db3` |
| Suffix | `44e3354a629aabe087a7f5b197f05f459b4d40ed4add9d1e458cc7f0d0dbe80b` | `260672c3c4ffef46ca22638140eeaf1d883b463d6ad9576c005a0e10dde3a098` |
| Full | `4101627e34964ccc875c8d58b6ebd73cf504062f30cead6116e733e37adba573` | `6a1454860a93905420f70fcd048fd070307f76f79791e7664c447ea6955ef0dc` |

The [verifier](../rational-diagnosis/replay.py) invokes
`lean -j1 -DwarningAsError=true --stdin` with a 3600-second timeout and
requires exit zero, empty stderr and byte-exact stdout. All 13 new
declarations report only `propext`, `Classical.choice` and `Quot.sound`.
The proofs rely on the kernel and pinned libraries. Python calculations
and evaluations supply no proof premises. Transcript reproduction also
relies on the local inputs, Python and subprocess transport. The result
concerns the rational rounding model.
