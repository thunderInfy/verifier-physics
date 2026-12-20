# Fixed neighbors at the next step-three grid point

[NextThreeCenters.lean](NextThreeCenters.lean) gives a necessary condition
on two exact [local updates](../Checker.lean) with the same neighbors
$a,d$ and ordered centers $s<t$. Put

$$
T=\mathtt{first428Lower}+1=86538280975580460475508272153670,\quad
r=\mathtt{first428Step}=3/2^{109},\quad
G=H(a,t,d)-H(a,s,d),\quad W=2G/r.
$$

Both theorems in `NumSpec.Edge` require [MarginState](../rational-verdict-margins/VerdictMargins.lean)
for all four fields. Each reduced numerator has magnitude below $10^{32}$
and each denominator is a power of two below $10^{32}$. Every magnitude
is at most $T$, at least one is strictly below $5/2$, and $G\le64/2^{323}$.
This last inequality is one-sided.

* `compactDyadic_next_three_sign` proves $0<s$ or $t<0$.
* `compactDyadic_next_three_centers` assumes $0<s$ and proves
  $W\ge-31/3$. One neighbor $x$ satisfies $|x|<5/2$. For the other
  neighbor $y$, there are natural numbers $u<i\le j$ with
  $s=T-i$, $t=T-u$, $y=j-T$ and $2(i+u)+j\le11$.

The inequalities give 23 triples. Five have $t=T-1$.

| $i$ | $u$ | Inclusive range of $j$ | Count |
| ---: | ---: | --- | ---: |
| 1 | 0 | 1 through 9 | 9 |
| 2 | 0 | 2 through 7 | 6 |
| 2 | 1 | 2 through 5 | 4 |
| 3 | 0 | 3 through 5 | 3 |
| 3 | 1 | 3 | 1 |

The triple alone does not determine whether the gap hypothesis holds.
For example, at $(1,0,9)$ the scaled gap is $7/3+x$. It is negative
at $x=-19/8$ and too large at $x=0$.

## Proof

Write $h=t-s$ and $A_z=\mathtt{threeG}(t,z)-\mathtt{threeG}(s,z)$.
The [center identity](../rational-center-geometry/CenterGeometry.lean)
and $5T-2/r=26/3$ give
$W=h(5T-26/3)-(A_a+A_d)$. By `margin_spacing`, $h>10^{-32}$.
The gap bound gives $W\le128/(r2^{323})<10^{-32}/3<h/3$,
so $A_a+A_d>h(5T-9)$.

Set $m=\min(|s|,|t|)$. The [secant bound](../rational-427-secant/Secant427.lean)
gives $A_z\le h(T+m+|z|)$ for each neighbor. Adding first gives
$m>5/2$, so a neighbor must be small. Using that fact in the same
inequality gives $m>T-6$. If $s\le0\le t$, then $|(s+t)/2|\le3$.
Applying `margin_neighbor` twice gives $A_a+A_d\le h(4T+6)$,
contradicting the strict lower bound.

For positive centers $h<6$. The small neighbor contributes at most
$h(2T+3)$, so $3Th-A_y<12h$. Take $L=6h$ in `center214_neighbor`.
Both budgets hold since $36<T^2/10^{62}$ and $6<T/10^{29}$.
Hence $y<-99T/100$ and $|y|\le s$. The center sets both speeds at
both endpoints. Each of $s,t,|y|$ exceeds $10^{32}/2$, forcing
denominator one by the numerator bound. The integer deficits therefore
satisfy $u<i\le j$.

Now $A_z=h(s+t-z)$ for either neighbor, giving

$$
2(i+u)+j<9-x<12,\qquad W=(i-u)(2(i+u)+j+x-26/3).
$$

For $k=i-u$ we have $3k\le2(i+u)+j\le11$, hence $k=1,2,3$.
Using $x>-5/2$ gives respective lower bounds $-49/6,-31/3,-13/2$.
The smallest bound comes from $i=j=2$, $u=0$ at the excluded
boundary $x=-5/2$.

## Exact controls

[replay.py](replay.py) checks the constants and enumerates the 23 rows
in Lean and Python. It also compares 168 endpoint pairs against an
independent `Fraction` calculation of the flux
$(a^2+b^2)/4+\max(|a|,|b|)(a-b)/2$. Each of 42 samples uses both
neighbor positions and both signs. Reflection replaces $(a,s,t,d)$
by $(-d,-t,-s,-a)$ and preserves the signed gap.

The first 92 pairs use every row with $x=-19/8$ before reflection.
Further samples cross the integer cap, switch speed inside the interval,
tie at the upper center or keep the outer speed fixed. They include
equal centers, a box failure, a zero center, opposite signs and fields
on both sides of the strict $5/2$ boundary. At $(1,0,9)$ the nondyadic
$x=-7/3$ gives zero gap. Two dyadic controls separately exceed the
denominator and numerator limits.

| Test across the 168 pairs | Passing pairs |
| --- | ---: |
| All four field compactness flags | 156 |
| Integer inequalities on the supplied parameters | 128 |
| Signed gap bound | 128 |
| Absolute gap bound | 8 |
| All sign theorem hypotheses together | 96 |
| All center theorem hypotheses including $0<s$ | 48 |

Each compactness flag combines the reduced numerator, denominator and
power-of-two tests for one field in $(a,s,t,d)$. There are 660 true
flags out of 672, counting repeated fields in separate pairs. The
step, box, order, strict smallness and gap checks contribute no flags
to this count. The parameter test uses the original orientation before
reflection. Its passing pairs differ from those passing the signed
gap test. None of the 96 pairs satisfying all sign hypotheses passes
the absolute gap test.

## Offline replay

Use the [pinned toolchain](../../../lean/lean-toolchain) and
[locked packages](../../../lean/lake-manifest.json) with absolute
prebuilt library directories on `LEAN_PATH`. From the repository root run

```sh
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-next-three-centers/replay.py
```

The only direct parent is the [427 extension](../rational-427-extension/replay.py).
The driver calls its replay once, accepts an injected cached parent and
checks that loading and replay preserve the loader. It appends this
suffix to the same module so the parent’s private lemmas remain available.
`checked_stage` reconstructs the suffix from its file, reports and cases.
The driver pins distinct command inventories, byte counts and SHA-256
digests of the Lean source and expected stdout at each stage.

| Stage | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 1318 | 2691 | 4985343 | 148392 |
| Suffix | 10 | 170 | 404959 | 1982 |
| Full | 1328 | 2861 | 5390302 | 150374 |

| Stage | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Parent | `0ac5b418ecb90f80f94dd313b6ed43ef74ed1615af6d89932f445120e77b1348` | `74c6be7f2a3830d6de596d3df1385b63e6a510a192a98e1541c1ec154be3a5cd` |
| Suffix | `d0faec3be7e7f309e3770282cab8f1fc966c315f45a055fa8592e32c8403917b` | `925ed1d0f789574a0054012ca6b8fe6543aa55bfe6d5afadb508f83cb0714fef` |
| Full | `3045d536ef0ce892436d135508ffb85da975783000dfe4dbcb0cee03f47549f7` | `63f1fb28066f4955c3a1a8ad5aaf2f3258e1c6002c0beea60d0ac155a5dbac1a` |

The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 3600-second timeout.
It requires exit zero, empty stderr and byte-exact stdout. Each of the
eight private lemmas and two public theorems must report only
`propext`, `Classical.choice` and `Quot.sound`. The evaluations check
the formulas and assembly independently of the proofs.
