# Five integer cases at step five

[FiveNextCenters.lean](FiveNextCenters.lean) bounds the change in the
[exact rational update](../Checker.lean) when only the center varies.
Write $H_r=H(\mathrm{Paper.localFlux},r)$ and fix

$$
r=5/2^{109},\qquad T=51922968585348276285304963292202.
$$

At this opening, $5T=3(\mathtt{first428Lower}+1)$ with
[`first428Lower` defined here](../rational-first-428/First428.lean).
Take $s<t$, bound $|a|,|s|,|t|,|d|$ by $T$, and require at least one
of the four magnitudes to be strictly below $5/4$. The gap hypothesis
is one-sided. It allows a large negative change.

$$
\Delta=H_r(a,t,d)-H_r(a,s,d)\le 2^{-299}.
$$

* `NumSpec.Edge.compactDyadic_fiveNext_sign` assumes
  [`MarginState`](../rational-verdict-margins/VerdictMargins.lean)
  for $s,t$ and proves $0<s$ or $t<0$. The neighbors can be any
  rationals satisfying the bounds.
* `NumSpec.Edge.compactDyadic_fiveNext_centers` also assumes
  `MarginState` for $a,d$ and $0<s$. It proves $2\Delta/r\ge-69/20$
  and gives $s=T-m$, $t=T$. Either neighbor can be the small field
  $x$, with $|x|<5/4$. The other neighbor is $y=j-T$. The public
  bounds are $1\le m\le2$ and $m\le j\le4$ for natural numbers $m,j$.
  The private lemma `fiveNextCenter_rows` also forces $j=2$ if $m=2$.

## From a small upper bound to a large secant

Let $h=t-s$, $G(b,z)=\max(|b|,|z|)(b-z)$ and $I_z=G(t,z)-G(s,z)$.
The two contributions to the [flux difference](../rational-center-geometry/CenterGeometry.lean)
give $W=2\Delta/r=h(2/r)-I_a-I_d$. By
[`margin_spacing`](../rational-verdict-margins/VerdictMargins.lean),
$h>10^{-32}$. We have

$$
D=5T-2/r=26/5,\qquad D+\frac{2\cdot10^{32}}{r2^{299}}<53/10.
$$

Thus $I_a+I_d>h(5T-53/10)$. Applying
[`sec427_neighbor`](../rational-427-secant/Secant427.lean) to each face yields

$$
5T-53/10<2T+2\min(|s|,|t|)+|a|+|d|.
$$

If a center had magnitude below $5/4$, the right side would be less
than $4T+5/2$. So a neighbor must be small. Substituting its bound
gives $\min(|s|,|t|)>T-4$. If $s\le0\le t$, the midpoint then has
magnitude at most two. The two midpoint estimates from
[`margin_neighbor`](../rational-verdict-margins/VerdictMargins.lean)
would imply $I_a+I_d\le h(4T+4)$, contradicting the lower bound.

## Recovering the integers

For $s>0$ we now have $s>99T/100>10^{32}/2$. The small neighbor
contributes at most $h(2T+5/4)$, leaving
$3Th-I_y<(53/10+5/4)h<2L$ for $L=4h$.
Since $L<16<T^2/10^{62}$ and $L<Th/10^{29}$,
[`center214_neighbor`](../rational-center-geometry/CenterGeometry.lean)
gives $y<-99T/100$ and $|y|\le s$. Both face speeds equal the center
at each endpoint, including when $|y|=s$. Hence
$I_x+I_y=h(2(s+t)-x-y)$.

The [reduced numerator](../rational-encoding/Encoding.lean) of each
margin state has magnitude below $10^{32}$. Since $s,t,|y|$ all exceed
$10^{32}/2$, all three denominators equal one. Write
$s=T-m$, $t=T-u$, $y=j-T$ with $0\le u<m\le j$. The secant bound gives

$$
2(m+u)+j<53/10-x<7.
$$

A positive $u$ would force $m,j\ge2$ and a left side of at least
eight. Thus $u=0$ and $2m+j\le6$. For the five remaining pairs the
exact deficit gives $W=m(2m+j+x-26/5)$. Substituting the excluded
endpoint $x=-5/4$ gives the lower bounds below.

| $m$ | $j$ | Lower bound on $W$ | $x$ solving $W=0$ |
| --- | --- | --- | --- |
| 1 | 1 | $-69/20$ | $11/5$ |
| 1 | 2 | $-49/20$ | $6/5$ |
| 1 | 3 | $-29/20$ | $1/5$ |
| 1 | 4 | $-9/20$ | $-4/5$ |
| 2 | 2 | $-9/10$ | $-4/5$ |

## Diagnostic cases

[replay.py](replay.py) checks the constants and 53 pairs of updates.
Python computes the [two fluxes](../rational-output-family/replay.py)
using `Fraction` and checks the change independently with $I_a,I_d$.
Lean evaluates the two outputs, the gap, $W$, the speeds against $y$,
both increments and the hypothesis flags. Separate flags track
$\Delta\le2^{-299}$ and $|\Delta|\le2^{-299}$. These finite checks
supply no premises to the proofs.

* Twenty pairs use $x=-9/8$ in every row, on each side, and under
  reflection $(a,s,t,d)\mapsto(-d,-t,-s,-a)$. They include speed
  equality and strict interior speeds.
* Sixteen pairs probe the four rows with a tie inside $|x|<5/4$.
  The tie and the point $2^{-195}$ above it fail the neighbor
  state check. Both satisfy the absolute gap bound. The adjacent
  multiples of $2^{-106}$ straddle the tie and lie outside that
  bound. Only the lower multiple passes the one-sided gap test.
* Seventeen pairs cover exterior and switching speeds, the first
  excluded offsets, intervals meeting zero, the strict $5/4$
  threshold, a box violation, equal centers and a half-integer center
  whose numerator exceeds the limit.

Of the 33 pairs satisfying the sign hypotheses, 25 have compact
neighbors and 15 of those have positive centers.

## Offline replay

The [extension](../rational-427-extension/replay.py) at
`72b4301822f3672570d97acec54dd74810843f25` is the sole direct parent.
The driver loads it once and appends the suffix in the same Lean
module so the private lemmas remain in scope.
[`checked_stage`](../rational-shared-precision/replay.py) reconstructs
both suffix streams. The driver checks distinct report and evaluation
commands and pins both streams for each part.

Use the [pinned Lean toolchain](../../../lean/lean-toolchain) and
[prebuilt packages](../../../lean/lake-manifest.json). From the repository
root, set `LEAN_PACKAGES` to the absolute packages directory and run

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-five-next-centers/replay.py
```

The [verifier](../rational-diagnosis/replay.py) calls
`lean -j1 -DwarningAsError=true --stdin` with a 3600-second timeout.
It requires exit zero, empty stderr and byte-for-byte agreement with
expected stdout. The nine new reports cover all seven private lemmas
and both public theorems. Their only axioms are `propext`,
`Classical.choice` and `Quot.sound`.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | --- | --- | --- | --- |
| Parent | 1318 | 2691 | 4985343 | 148392 |
| Suffix | 9 | 54 | 104465 | 1278 |
| Combined | 1327 | 2745 | 5089808 | 149670 |

| Part | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Parent | `0ac5b418ecb90f80f94dd313b6ed43ef74ed1615af6d89932f445120e77b1348` | `74c6be7f2a3830d6de596d3df1385b63e6a510a192a98e1541c1ec154be3a5cd` |
| Suffix | `c64abf38a823a20fc64219d227dd24b0667ac57fae1cd00e69042591bf28b993` | `0ecbf58745f579f5f94653e4e52f19424f61b1194d81aa08bfaa7d3416e43043` |
| Combined | `6877f65cb518c78c134e781ce40a36372d0b2bb0085d950e5588019d6962f3f2` | `91e7c19426e879e447b882d2c2c3271a57027bc0bc1f0a4f4528b15241ff089d` |
