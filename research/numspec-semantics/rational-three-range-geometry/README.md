# Fixed neighbors over 1,027,000 step-three guard indices

[ThreeRangeGeometry.lean](ThreeRangeGeometry.lean) studies two exact
[local updates](../Checker.lean) with the same neighbors $a,d$ and centers
$s<t$. Set $S=\mathtt{first428Lower}=86538280975580460475508272153669$,
$K=1027000$, $T=S+K$ and $r=\mathtt{first428Step}=3/2^{109}$.
Write $H(b)$ for the update at $(a,b,d)$ with this step. A drop means
$H(t)<H(s)$. We use $h=t-s$ and the positive scaled drop
$W=2(H(s)-H(t))/r$.

The range enters through one common magnitude bound $T$. The proof
covers the entire box at once. It leaves neighbor motion, rounding,
guard index classification and verdicts open.

## Statements in NumSpec.Edge

* `compactDyadic_three_range_int` proves that a [MarginState](../rational-verdict-margins/VerdictMargins.lean)
  with magnitude above $10^{32}/2$ is a signed integer. A denominator
  of at least two would violate the strict numerator bound.
* `compactDyadic_three_range_sign` assumes a drop, all four magnitudes
  at most $T$ and at least one neighbor of magnitude below $5/4$.
  It proves $0<s$ or $t<0$ for rational fields without compactness assumptions.
* `compactDyadic_three_range_centers` adds $0<s$ and `MarginState` for
  $a,d,s$. The upper center $t$ may be any rational satisfying the other
  hypotheses. For one ordering $(x,y)$ of the neighbors,
  $|x|<5/4$, $y<-T+7K$ and $|y|\le s$. The centers and drop satisfy

$$
S-K<s,\qquad h<2K,\qquad W<h(5K+5-3h),\qquad W<3K^2.
$$

## Proof

Let $A_z$ be the increase from $s$ to $t$ of
$\max(|b|,|z|)(b-z)$. The [fixed-neighbor identity](../rational-next-three-centers/NextThreeCenters.lean)
gives $W=A_a+A_d-h(5T-5K-11/3)$ because $2/r=5S-11/3$.
For $m=\min(|s|,|t|)$ the [secant estimate](../rational-427-secant/Secant427.lean)
bounds each $A_z$ by $h(T+m+|z|)$. Adding the estimates and using the
small neighbor gives $m>T-3K$. If $s\le0\le t$ then
$|(s+t)/2|\le2K$. Two applications of `margin_neighbor` would give
$A_a+A_d\le h(4T+4K)$, too little for a drop.

Now take $s>0$. Then $h<3K$ and the small neighbor's secant bound gives
$3Th-A_y<6Kh$. Put $D=\max(t,|y|)-\max(s,|y|)$. We have $0\le D\le h$.
Expanding the loss as in [center214_neighbor](../rational-center-geometry/CenterGeometry.lean)
and discarding nonnegative terms gives

$$
2T(h-D)+D(T+y)<6Kh.
$$

Since $T>300K$, the first term forces $D>99h/100$. The second gives
$T+y<7K$. Also $D>0$ implies $|y|<t$ and $T(h-D)<3Kh<9K^2<T$.
If $|y|>s$, then $h-D=|y|-s$ would be strictly between zero and one.
Both fields would have magnitude above $10^{32}/2$, so the integer
theorem rules this out. Thus the center determines both speeds, including
the tie at $|y|=s$.

With $b=t-S$, the inequalities $y\ge-s$ and $x>-5/4$ give

$$
0<W=h(2(s+t)-x-y-2/r)<h(5b+5-3h).
$$

Combining $3h<5b+5$ with $b\le K$ gives $s>S-K$ and $h<2K$.
Completing the square gives $12W<(5K+5)^2<36K^2$.

## Exact controls

[replay.py](replay.py) computes each endpoint independently with Python
`Fraction` and the flux $(p^2+q^2)/4+\max(|p|,|q|)(p-q)/2$.
Lean compares both updates, the signed value of $W$, all four speeds,
field bounds, premise flags and conclusions. The 62 evaluations cover
the constants, 15 samples in both neighbor positions and both orientations,
and one crossing of zero. Reflection sends $(a,s,t,d)$ to $(-d,-t,-s,-a)$.

For $x=0$, $y=-s$ and $h=1$, the drops at $t=S+1$ and $t=T$ give
$W=17/3$ and $W=5K+2/3$. With $t=T$, $x=-1$ and $y=-s$, a drop at
$h=1711668$ becomes a non-drop at $1711669$. The tests include a tie
and magnitudes one unit below and above it. A fractional $t=S+1/2$
with $s=S$ satisfies the positive-center premises.

Synthetic controls separate the hypotheses. A neighbor just beyond the
tie by $2^{-110}$ can still give a drop but fails compactness. The sign
theorem still applies there and to the reflected drops within the box
with a small neighbor. The strict small-field test excludes both signs
of $5/4$. A pair reaching $T+1$ fails the box test. Neither non-drops
nor excluded pairs serve as positive-center witnesses.

## Replay and trust

The direct parent is [rational-next-verdict](../rational-next-verdict/README.md).
The driver checks unique commands, byte lengths and SHA256 hashes of the
Lean source and expected stdout for each stream pair. It also checks
the suffix against a separate assembly from the file, reports and cases.

| Stage | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | --- | --- | --- | --- |
| Parent | 1486 | 3493 | 6883645 | 171295 |
| Geometry | 9 | 62 | 110680 | 1308 |
| Combined | 1495 | 3555 | 6994325 | 172603 |

Each of the six private and three public theorems has an axiom report
for `propext`, `Classical.choice` and `Quot.sound`. The finite evaluations
check examples. Lean checks the universal statements.

For full integration, use the pinned Lean toolchain with `LEAN_PATH`
set to the absolute prebuilt package library directories. From the
repository root run the following under the shared Lean launch lock.

```sh
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-three-range-geometry/replay.py
```

The verifier uses one Lean process with warnings treated as errors and a
5400 second timeout. It requires exit zero, empty stderr and byte-exact
stdout. The independent stage checks the complete suffix with a slice
of its parent dependencies in one Lean file. It checks combined assembly
against the pinned saved parent streams separately. Full Lean replay
belongs to joint integration.
