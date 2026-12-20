# Six exact center gaps through two fifths

[Secant427.lean](Secant427.lean) proves `NumSpec.Edge.compactDyadic_427_gap`
for the [local Rusanov update](../Checker.lean). Write $H_r$ for
`H Paper.localFlux r`. The theorem gives

$$
H_r(v)-H_r(u) \ge 2^{-219}.
$$

The triples are ordered coordinate by coordinate and the center increases
strictly. Each [compact dyadic field](../rational-dyadic-exact/DyadicExact.lean)
has a power of two as its reduced denominator. That denominator and the
absolute reduced numerator are both less than $N=10^{32}$. Every field
satisfies $r|x|\le 2/5$, so any tighter box also works. At least one of
the six fields must satisfy $|x|<L$.

The step is $r=k/2^{109}$. The threshold $L$ is $5/2$ for $k=3$ and
$5/4$ for the other five rows below. The [427-bit arithmetic proof](../rational-427-arithmetic/README.md)
supplies these cases when an update changes and bounds each error
by $2^{-300}$. The [joint verdict theorem](../rational-427-verdict/README.md#agreement-from-427-bits)
uses the gap to preserve the strict comparison and gives agreement for
all $p\ge427$ and $c<\mathtt{compactGuardNext}(2/5)$. The
[extension](../rational-427-extension/README.md) reaches every
$c<\mathtt{first428E}$ by adapting the grid at five, proving exactness
at six and using [endpoint geometry](../rational-427-eleven/README.md)
at eleven.

## The last two possible magnitudes

Set $R=(2/5)/r$, $h=1/q$, $n=\lfloor qR\rfloor$ and $S=n/q$.
The last column measures the distance from the outer-field coefficient
$5S-3h+L$ to $5R$.

| $k$ | $q$ | $n$ | $5(R-S)+3h-L$ |
| --- | --- | --- | --- |
| 3 | 1 | 86538280975580460475508272153668 | $11/6$ |
| 5 | 1 | 51922968585348276285304963292200 | $131/20$ |
| 6 | 2 | 86538280975580460475508272153668 | $11/12$ |
| 7 | 2 | 74175669407640394693292804703144 | $23/28$ |
| 9 | 2 | 57692187317053640317005514769112 | $25/36$ |
| 11 | 4 | 94405397427905956882372660531274 | $1/11$ |

For each row `sec427_limits` checks $N/(2q)<S-h$ and
$rS\le 2/5<r(S+h)$ by kernel computation. The latter locates the floor
since $r>0$. In `sec427_grid` a denominator larger than $q$ is at least
$2q$, so [the reduced fraction](../rational-encoding/Encoding.lean)
has magnitude below $S-h$. Every smaller or equal denominator divides
$q$. Then [`margin_grid`](../rational-verdict-margins/VerdictMargins.lean)
makes $q|x|$ an integer less than $n+1$. It equals $n$ or is at most
$n-1$. Thus the only possible magnitude above $S-h$ is $S$.

## Bounding the change at fixed neighbors

Let the centers be $s<t$, put $m=\min(|s|,|t|)$ and fix one neighbor
$y$. Write $M(x)=\max(|x|,|y|)$ and $G(x,y)=M(x)(x-y)$.
Choose $e$ from the two centers with $|e|=m$ and let $f$ be the other
center. The product difference in `sec427_neighbor` satisfies

$$
\begin{aligned}
G(t,y)-G(s,y)
 &= M(f)(t-s)+(M(t)-M(s))(e-y) \\
 &\le (t-s)(S+m+|y|).
\end{aligned}
$$

Indeed $M(f)\le S$, $|M(t)-M(s)|\le t-s$ and $|e-y|\le m+|y|$.
If $|y|=S$ or $m=S$, both speeds equal $S$ and `sec427_fixed` gives
the exact increment $(t-s)S$. These arguments allow opposite signs.

[`center214_change`](../rational-center-geometry/CenterGeometry.lean)
expresses twice the change in the flux difference as the sum of the
two increments. In `sec427_sum`, three cases bound this sum by
$(t-s)K$ with $K=5R-1/11=2/r-1/11$.

* A small center gives $m<L$, so the combined coefficient is at most
  $4S+2L$.
* If $m=S$, the two constant speeds give $2S$.
* Otherwise $m\le S-h$ and one neighbor is small. Its coefficient is
  at most $2S-h+L$. The other neighbor has magnitude at most $S-h$
  or fixes the speed at $S$. Either way its coefficient is at most
  $3S-2h$. Their sum is at most $5S-3h+L$.

The row checks bound each coefficient by $K$. Thus `sec427_center`
and [`margin_spacing`](../rational-verdict-margins/VerdictMargins.lean)
give, for the neighbors $a,d$ of the endpoint supplying the small field,

$$
H_r(a,t,d)-H_r(a,s,d)
\ge (t-s)(1-rK/2)=(t-s)r/22
> \frac{3}{22\cdot 2^{109}\cdot 10^{32}}>2^{-219}.
$$

With a small field in $u$, increase the center first and then move the
neighbors. With a small field in $v$, move the neighbors first.
[`exact_outer_mono`](../rational-outer-order/OuterOrder.lean) ensures
that moving the neighbors preserves the lower bound in either order.

## Independent controls

[replay.py](replay.py) generates twelve Lean evaluations per row.
Python uses `Fraction` to recover the floor, margin and slope and to
compare the fixed-neighbor increments with the [flux formula](../rational-output-family/replay.py)
for the full update. Lean checks the same values, the six individual
smallness tests, compactness, the boxes and order.

Three boundary tests per row separate the hypotheses. Both $S-h/2$
and $S-3h/2$ lie inside the box but have odd numerators $2n-1$ and
$2n-3$ over $2q$, exceeding the numerator limit. Only the second
satisfies the magnitude alternative. Conversely $S+h$ is compact
and outside the box.

The eight ordered pairs per row include centers $S-h,S$ with the far
neighbor at a speed switch or at magnitude $S$. A third pair puts
the lower center just below $L$ and the upper one exactly at $L$.
The fourth uses $-S,S$, making both speeds constant on the endpoints.
Negating each pair and exchanging the endpoints puts the unique small
field in the upper triple instead of the lower one. Together the tests
cover all six placements. These evaluations provide no proof premises.

## Offline replay

The sole parent is the [penultimate verdict replay](../rational-penultimate-verdict/replay.py)
at base `62bee72422b4f1f5e0803b3cc8cbd75a86c11a52`. Its complete source
and this suffix run as one module so private lemmas remain available.
Use the [pinned toolchain](../../../lean/lean-toolchain) and
[locked prebuilt packages](../../../lean/lake-manifest.json).
From the repository root set `LEAN_PACKAGES` to the absolute package
directory and run

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-427-secant/replay.py
```

The [inventory checks](../rational-outer-order/replay.py) cover both
streams at every boundary. [`checked_stage`](../rational-shared-precision/replay.py)
also reconstructs the suffix from the declaration list and controls.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | --- | --- | --- | --- |
| Parent | 1132 | 2088 | 3732746 | 126799 |
| Suffix | 7 | 72 | 89305 | 1088 |
| Full | 1139 | 2160 | 3822051 | 127887 |

| Part | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Parent | `6ea66cf8a12c2da285afac3a4f6b410e75bf29429423b706faaf87d3df45b5d3` | `d57f8b7d65067950198ec883950ce18b379f80e8ec2fdef3a95360216d286db3` |
| Suffix | `eaf5a712a67c1528880c334edf60dcf9e2590beca8fde71ef9dc6b305346ccf7` | `115a6ae0442ec4e18114681d045eab052452372a7358e44e5af30a257d27998f` |
| Full | `870015b70384c2ad81bec7ff01ab33dedc4490608a9039af89f283ad20864cff` | `42c8e8b6ad2ffb3ed4e207d315a2cab076116ba1be35bba310d4d4063530074f` |

The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 3600-second timeout.
It requires exit zero, empty stderr and byte-for-byte stdout agreement.
The expected reports for the six private lemmas and the public theorem
list only `propext`, `Classical.choice` and `Quot.sound`.
