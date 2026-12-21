# Fixed neighbors at steps five and seven

[Range57Geometry.lean](Range57Geometry.lean) compares two exact rational
[updates](../Checker.lean) with common neighbors $a,d$ and centers $s<t$.
Write $B=2^{106}$, $k\in\{5,7\}$ and

$$
r=k/2^{109},\qquad R=16B/(5k),\qquad T=R+3081006/k,\qquad L=3090000.
$$

Every field has magnitude at most $T$ and some magnitude is strictly
below $5/4$. The signed gap $g=H(a,t,d)-H(a,s,d)$ satisfies
$g\le\varepsilon=2^{-299}$. This includes zero and small positive gaps.
A [MarginState](../rational-verdict-margins/VerdictMargins.lean) has
reduced numerator of magnitude below $10^{32}$ and denominator a power
of two below $10^{32}$.

* `NumSpec.Edge.compactDyadic_57_sign` requires only the two centers
  to be margin states. It proves $0<s$ or $t<0$.
* `NumSpec.Edge.compactDyadic_57_centers` also requires margin states
  at both neighbors and $0<s$. It proves $s>T-2000000$ and
  $|k(s-R)|,|k(t-R)|\le L$. In one of the two assignments of $a,d$
  to $x,y$, we have $|x|<5/4$, $y<-T+8000000$ and $|y|\le s$.
  For $h=t-s$ the full budget $C=2(\varepsilon-g)/r$ satisfies
  $C<10^{12}$ and $C\le h(5L/k-3h)$.

These are necessary conditions for fixed neighbors. They give no
conclusion about moving neighbors, rounding, verdicts or guard validity.

## Proof

Put $I(z)=G(t,z)-G(s,z)$ with $G(b,z)=\max(|b|,|z|)(b-z)$.
The [center identity](../rational-three/Three.lean) and $5R=2/r$ give
$2g/r=5Rh-I(a)-I(d)$. By `margin_spacing`,
$2\varepsilon/r<10^{-32}<h$, hence

$$
0\le C<I(a)+I(d)-h(5R-1).
$$

With $m=\min(|s|,|t|)$ the [secant estimate](../rational-427-secant/Secant427.lean)
gives $I(z)/h\le T+m+|z|$. Since $5R-1>4T+2000000$, we get
$m>5/4$. A neighbor must be small. Using this in the sum gives
$m>T-2000000$. If $s\le0\le t$, then $|(s+t)/2|\le1000000$.
Now `margin_neighbor` bounds the sum of the two quotients by
$4T+2000000$, a contradiction.

For $0<s$ the small neighbor contributes at most $h(2T+5/4)$.
For the other neighbor set $D=\max(t,|y|)-\max(s,|y|)$, so $0\le D\le h$.
Expanding the increment gives

$$
h(T+y)\le 2T(h-D)+D(T+y)\le 3Th-I(y)<4000000h.
$$

The first inequality uses $(h-D)(T-y)\ge0$. It gives an even stronger
upper bound on $y$ than needed. Since $h<2000000$ and $T>8\cdot10^{12}$,
the middle expression forces $D>0$ and $h-D<1/2$.
Thus $|y|<t$ and $|y|-s<1/2$. If $|y|>s$, both magnitudes exceed
$10^{32}/4$. The numerator limit forces both denominators below four,
so [dyadic divisibility](../rational-compact-exact/CompactExact.lean)
places both magnitudes on the half-unit grid. Their positive difference
would be at least $1/2$. Therefore $|y|\le s$.

Both [increments](../rational-next-three-centers/NextThreeCenters.lean)
now equal $h(s+t-z)$ for their respective neighbors $z$. Consequently

$$
0\le C<h(3s+2t-5R+9/4).
$$

The positive coefficient and $k(t-R)\le3081006$ give
$3k(s-R)>-2\cdot3081006-9k/4$. Order gives the other two bounds.
Substitution of $s=t-h$ and $5\cdot3081006+9k/4<5L$ gives the
quadratic estimate. Its maximum is at most $3090000^2/12<10^{12}$.

## Exact controls

[replay.py](replay.py) evaluates the two updates independently with
`Fraction` using $(a^2+b^2)/4+\max(|a|,|b|)(a-b)/2$ for each flux.
Lean compares the updates, signed gap, budget, field compactness flags,
hypotheses and conclusions. Each sample runs on both sides and under
$(a,s,t,d)\mapsto(-d,-t,-s,-a)$.

| Step | Pairs | Meet sign hypotheses | Meet center hypotheses |
| ---: | ---: | ---: | ---: |
| 5 | 152 | 84 | 30 |
| 7 | 144 | 72 | 24 |

The speed samples include $|y|=s$, $|y|=t$ and one grid step on
either side of each equality. Only the points with $|y|\le s$ in
this group meet the signed gap bound. Other controls test both signs
of the strict $5/4$ cutoff, zero and reversed centers, and reduced
numerators or denominators across the compactness limits.

For the cap samples put $S=(16B+11)/15$ and use the last grid point
$z$ with $kz<3(S+1027001)$. The mesh is one at five and one half
at seven. The first grid point beyond that strict cutoff still fits
$T$ at five and exceeds it at seven. The intervening half mesh fails
compactness in both cases.

Solving for the small neighbor gives gaps $-\varepsilon,0,\varepsilon,
2\varepsilon$. The first three meet the sign hypotheses. All four use
a noncompact neighbor. The adjacent dyadic samples straddle zero.
All 54 center-eligible samples have negative gaps. The five additional
endpoint pairs in `FROZEN` each supply two choices of common neighbors.
All 40 resulting comparisons satisfy the sign hypotheses and the 20
positive ones also meet the center hypotheses. These comparisons do
not establish ties between endpoints with different neighbors.

## Offline replay

Use the [pinned toolchain](../../../lean/lean-toolchain) and
[locked packages](../../../lean/lake-manifest.json) with absolute
prebuilt library directories on `LEAN_PATH`. For a full replay from
the repository root run

```sh
flock -x /tmp/numspec-boundary-E-launch.lock uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-57-geometry/replay.py
```

The driver calls the [parent](../rational-next-verdict/replay.py)
once and appends the suffix in the same module to retain private
lemmas. It checks loader identity and unique command inventories.
`checked_stage` reconstructs the suffix independently from the source,
reports and cases. The [verifier](../rational-diagnosis/replay.py)
runs `lean -j1 -DwarningAsError=true --stdin` with a 5400-second timeout.
It requires exit zero, empty stderr and byte-exact stdout. All seven
private and two public reports require exactly `propext`,
`Classical.choice` and `Quot.sound`. The evaluations are regression
checks. The proofs use no sample data.

| Stage | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 1486 | 3493 | 6883645 | 171295 |
| Suffix | 9 | 296 | 576485 | 2413 |
| Full | 1495 | 3789 | 7460130 | 173708 |

| Stage | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Parent | `a9e01b571d1d62a425a4a8c9bfb7ecea7593abe8e95b8bd3cfd1f989d787c97a` | `47812678b960d149f0e734f653668abac9ddf888f939fdc29e3e68c54d22761a` |
| Suffix | `f089730043a2875ec09e2b8bcb2b94f3c7471e539188abc02235ba423a6e6a67` | `9e1baae239ee6e77dbddaec73b50126b0a9ae31f2c40576e9d20677709cd1e3a` |
| Full | `62baec835454b8bb03cc3805ae03fbe26c52a30f411ffc63675bfb5e231fea17` | `4ae2a1797a92bb0b83e4cafa84d25e787ff5b4b08c4fb58ed36f2bac91661c4e` |
