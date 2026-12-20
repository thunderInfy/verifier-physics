# Fixed neighbors at steps seven and nine

[Centers79.lean](Centers79.lean) studies the exact rational
[local update](../Checker.lean) $H_r$ at two successive half-grid
caps for the respective steps.

| $2^{109}r$ | $2T$ | $D=5T-2/r$ |
| --- | --- | --- |
| 7 | 74175669407640394693292804703145 | $27/14$ |
| 9 | 57692187317053640317005514769113 | $37/18$ |

Fix $a,d$ and take $s<t$. Each field has magnitude at most $T$ and
at least one has magnitude strictly below $5/4$. Assume

$$
\Delta = H_r(a,t,d)-H_r(a,s,d) \le 2^{-299}.
$$

* `NumSpec.Edge.compactDyadic_79_sign` requires
  [`MarginState`](../rational-verdict-margins/VerdictMargins.lean)
  for $s,t$ alone. It gives $0<s$ or $t<0$.
* `NumSpec.Edge.compactDyadic_79_centers` requires all four fields to
  be margin states and $0<s$. It gives $2\Delta/r\ge -19/20$ and
  $s=T-m/2$, $t=T$. One neighbor $x$ satisfies $|x|<5/4$ and the
  other is $y=j/2-T$. The proof leaves just five possible pairs
  $(m,j)$, namely $(1,1),(1,2),(1,3),(1,4),(2,2)$.

The second theorem states the bounds $1\le m\le2$ and $m\le j\le4$.
The private lemma `centers79_rows` uses a sharper integer inequality
that forces $j=2$ when $m=2$. The one-sided hypothesis allows a
negative change of much larger magnitude than $2^{-299}$. Both
neighbors stay fixed throughout. These results make no claim about
changes in the neighbors or rounded verdicts.

The [verdict proof](../rational-79-verdict/README.md) fixes both
neighbors at the endpoint whose update changed.

## Why the centers have the same sign

Write $h=t-s$, $G(b,z)=\max(|b|,|z|)(b-z)$ and
$I_z=G(t,z)-G(s,z)$. By
[`center214_change`](../rational-center-geometry/CenterGeometry.lean),

$$
W=2\Delta/r=h(2/r)-(I_a+I_d).
$$

[Compact spacing](../rational-verdict-margins/VerdictMargins.lean)
gives $h>10^{-32}$. At either step $D+2\cdot10^{32}/(r2^{299})<21/10$,
so $I_a+I_d>h(5T-21/10)$. Applying
[`sec427_neighbor`](../rational-427-secant/Secant427.lean) twice
and cancelling $h$ gives

$$
5T-21/10 < 2T+2\min(|s|,|t|)+|a|+|d|.
$$

A center below $5/4$ in magnitude would make the right side at most
$4T+5/2$. Hence a neighbor is small and $\min(|s|,|t|)>T-2$.
If $s\le0\le t$, then $|(s+t)/2|\le1$.
The midpoint bound `margin_neighbor` now gives
$I_a+I_d\le h(4T+2)$, contradicting the strict lower bound.

## Why five rows remain

For $s>0$, the small neighbor contributes at most $h(2T+5/4)$.
Thus $3Th-I_y<4h$. With $L=2h$, we have $L<4<T^2/10^{62}$ and
$L<Th/10^{29}$. The [speed estimate](../rational-center-geometry/CenterGeometry.lean)
`center214_neighbor` forces $y<-99T/100$ and $|y|\le s$.
Both speeds follow the center at each endpoint, so
$I_x+I_y=h(2(s+t)-x-y)$.

The three magnitudes $s,t,|y|$ exceed $10^{32}/4$. Their reduced
numerators have magnitude below $10^{32}$, so their denominators
are below four by [`abs_fraction`](../rational-encoding/Encoding.lean).
For a dyadic field [`compactExact_dvd`](../rational-compact-exact/CompactExact.lean)
then gives divisibility into two. Using `margin_grid`, write
$s=T-m/2$, $t=T-u/2$, $y=j/2-T$ with integers $0\le u<m\le j$.
The strict lower bound on the increments implies

$$
2(m+u)+j < 2(21/10-x) < 7.
$$

If $u\ge1$ then $m,j\ge2$, already too large. At $u=0$,
$m=1$ allows $1\le j\le4$, and $m=2$ requires $j=2$.
In these rows

$$
W=\frac m2\left(m+\frac j2+x-D\right).
$$

Using $x>-5/4$ and $D\le21/10$ gives $W\ge-19/20$ in both cases.

## Independent controls

[replay.py](replay.py) generates 33 Lean evaluations per step. One
checks the constants. For each of the other 32, Python computes the
two outputs with the [two-face formula](../rational-output-family/replay.py)
using `Fraction` and independently expands the two increments. Lean
checks both outputs, the speeds for the large neighbor, both increments,
$\Delta$, $W$ and the hypothesis flags. The flags distinguish
$\Delta\le2^{-299}$ from $|\Delta|\le2^{-299}$.

* Each of the five rows appears with $x=-9/8$ and in its reflection,
  with the two endpoints reversed. All ten changes are negative.
  The same five rows with $x=1$ exceed the upper gap bound.
* In row $(1,1)$ the exact tie occurs at $x=D-3/2$.
  Adding $2^{-195}$ gives a strictly positive gap below $2^{-299}$.
  Both inputs fail the dyadic state check. The two adjacent points
  on the $2^{-105}$ grid straddle the tie and both have
  $|\Delta|>2^{-299}$. Only the lower one passes the one-sided test.
* The other 13 pairs test fixed and switching speeds, equality at a
  branch boundary, excluded deficits, center intervals meeting zero,
  the strict small-field threshold, a larger neighbor, box overflow
  and equal centers.

The sign theorem requires compactness only for the two centers.
Of the 64 comparisons, 26 satisfy its hypotheses. Four of those are
absolute near ties with a non-dyadic neighbor. In the other 22 all
four fields are compact and none is an absolute near tie.

## Offline replay

The sole direct parent is the [extension driver](../rational-427-extension/replay.py)
at base `4c5d70b8b01632b398b948b010ed449b1cf4ef97`. Its Lean source
and this suffix share one module so private lemmas remain available.
Use the [pinned toolchain](../../../lean/lean-toolchain) with the
[prebuilt packages](../../../lean/lake-manifest.json). Set
`LEAN_PACKAGES` to the absolute packages directory and run from the
repository root.

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-79-centers/replay.py
```

[`checked_stage`](../rational-shared-precision/replay.py) reconstructs
the suffix. The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 3600-second timeout.
Success requires exit zero, empty stderr and byte-exact stdout.
The seven private lemmas and two public theorems report only
`propext`, `Classical.choice` and `Quot.sound`. The evaluations
supply no proof premises.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | --- | --- | --- | --- |
| Parent | 1318 | 2691 | 4985343 | 148392 |
| Suffix | 9 | 66 | 103458 | 1291 |
| Full | 1327 | 2757 | 5088801 | 149683 |

| Part | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Parent | `0ac5b418ecb90f80f94dd313b6ed43ef74ed1615af6d89932f445120e77b1348` | `74c6be7f2a3830d6de596d3df1385b63e6a510a192a98e1541c1ec154be3a5cd` |
| Suffix | `088c0aeecca11ddac64473608bb59da2e0c8ba152174ddf8c7dcbdc58fcfc106` | `82f0e33d7c8313cea5c79ba9270d2551cfdae728dcd27a195dc04ade525f0bdb` |
| Full | `47f89e0e8ee22d1f3196e71db6324a0ac558006b5a78aa24d67712e4634fceb5` | `b503033240e16537b0459fa12ed95442a99791a898451ff2a17fdcc77f4f4e18` |
