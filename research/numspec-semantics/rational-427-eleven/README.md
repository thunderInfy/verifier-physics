# An exact center gap at step eleven

[Eleven427.lean](Eleven427.lean) proves
`NumSpec.Edge.compactDyadic_427_eleven_gap` for the
[local Rusanov update](../Checker.lean) $H_r$ over the rationals.
Take $r=11/2^{109}$. Let $u$ and $v$ be coordinatewise ordered
[compact dyadic triples](../rational-dyadic-exact/DyadicExact.lean)
with strictly increasing centers and $r|x|\le 13/32$ for every field.
If **one and the same endpoint** has a field of magnitude below $5/4$
and an exact output of magnitude above $2^{104}$, then

$$
H_r(v)-H_r(u)\ge 2^{-219}.
$$

The hypothesis named `changed` records those two exact inequalities.
The [wide arithmetic proof](../rational-427-wide-arithmetic/README.md)
derives both at the same endpoint from a change at 427 bits. The
[extension](../rational-427-extension/README.md) compares this gap with
the two error bounds to prove verdict agreement below $\mathtt{first428E}$.

## Why a large output limits the distances

Write $(a,e,d)$ for the indicated endpoint and let
$S=(13/32)/r=13\cdot 2^{106}/44$. All magnitudes are at most $S$,
and $5/4<S/100$. We show that

$$
|e-a|+|e-d|\le 2.9S.
$$

If $|e|\le S/100$, the sum is at most $2.02S$. Otherwise a neighbor
has magnitude at most $S/100$. Suppose the sum exceeds $2.9S$.
The distance to this small neighbor is at most $1.01S$, forcing the
other distance above $1.89S$ and $|e|$ above $0.89S$. Each distance
exceeds $0.9S$ since neither can exceed $2S$.

For $e\ge 0$, both differences $e-y$ are positive. A neighbor above
$e$ would be less than $0.11S$ away. Put
$G(x,y)=\max(|x|,|y|)(x-y)$ and write $F$ for the numerical flux.
Both speeds exceed $0.89S$, so the flux difference satisfies

$$
\begin{aligned}
D &= F(e,d)-F(a,e)
   = (d^2-a^2)/4 + (G(e,a)+G(e,d))/2 \\
  &> (-1/4+0.89\cdot 2.9/2)S^2
   = (2081/2000)S^2 > S^2.
\end{aligned}
$$

The [upper bound](../rational-high-arithmetic/HighArithmetic.lean)
`highArithDiff` gives $|D|\le 2S^2$. As $2rS=13/16<0.89$,
the update $e-rD$ stays positive and is at most
$(19/32)S=(247/352)2^{104}$. For $e<0$,
[`highGeom_reflect`](../rational-high-geometry/HighGeometry.lean)
replaces the triple by $(-d,-e,-a)$, preserving the distance sum and
negating the update. Either sign contradicts the output hypothesis.

## From distances to an update gap

Fix both neighbors of the indicated endpoint. Write $s<t$ for the
centers, with $e$ the indicated one and $f$ the other. For either
neighbor $y$ the speed $M(x)=\max(|x|,|y|)$ is 1-Lipschitz.
Expanding at $e$ gives

$$
\begin{aligned}
G(t,y)-G(s,y)
  &= M(f)(t-s)+(M(t)-M(s))(e-y) \\
  &\le (t-s)(S+|e-y|).
\end{aligned}
$$

This holds even if the centers have opposite signs.
By [`center214_change`](../rational-center-geometry/CenterGeometry.lean),
adding both increments gives twice the change in $D$.
The combined coefficient is at most $4.9S$, strictly below
$K=2/r-1/11$ because $2-4.9rS=3/320>r/11$.

Only now do we use the compact dyadic grid.
[`margin_spacing`](../rational-verdict-margins/VerdictMargins.lean)
gives $t-s>10^{-32}$. The [secant proof](../rational-427-secant/Secant427.lean)
supplies `sec427_center`, yielding

$$
H_r(a,t,d)-H_r(a,s,d)\ge (t-s)(1-rK/2)
=(t-s)r/22>2^{-219}.
$$

By [`exact_outer_mono`](../rational-outer-order/OuterOrder.lean),
increasing the neighbors with the center held fixed preserves the bound.
When $u$ supplies the hypothesis we move the neighbors after the center.
When $v$ supplies it we move them first.

## Independent controls

[replay.py](replay.py) generates 21 evaluations. The first checks the
constants. For the remaining 20 pairs Python uses `Fraction` to compute
the distance sum, the signed flux difference, the two increments and
the gap with the indicated neighbors fixed. It computes both exact
outputs separately with the [two-face formula](../rational-output-family/replay.py).
Lean compares these values and the hypothesis tests against the parent
definitions. The evaluations supply no premises to the proof.

* Six pairs meet all the hypotheses. They use the largest quarter
  $x=\lfloor4S\rfloor/4$ inside the box, both choices of endpoint,
  both signs and a center move across zero. The small neighbor can be
  as close as $2^{-104}$ to the strict threshold.
* Two pairs put a small center and a high output on different triples.
  Four more put a small neighbor opposite a distant one. These four
  exceed the distance bound and have low outputs with the predicted sign.
* Eight pairs test a different step, a box overflow, a non-dyadic field,
  an oversized numerator, reversed outer order, equal centers and the
  two strict thresholds at equality.

## Offline replay

The sole parent is [the verdict driver](../rational-427-verdict/replay.py)
at base `fb6e06e7bc56b7786bb7b9a011c5c4121e6c9518`. The suffix shares
its Lean module so the private lemmas remain accessible.
Use the [pinned toolchain](../../../lean/lean-toolchain) and
[prebuilt packages](../../../lean/lake-manifest.json). From the repository
root, with `LEAN_PACKAGES` set to the absolute packages directory, run

```sh
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-427-eleven/replay.py
```

[`checked_stage`](../rational-shared-precision/replay.py) independently
reconstructs the suffix. The [verifier](../rational-diagnosis/replay.py)
runs `lean -j1 -DwarningAsError=true --stdin` with a 3600-second timeout
and requires exit zero, empty stderr and byte-for-byte stdout agreement.
The four private lemmas and the public theorem report only `propext`,
`Classical.choice` and `Quot.sound`.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | --- | --- | --- | --- |
| Parent | 1244 | 2388 | 4323123 | 139459 |
| Suffix | 5 | 21 | 49029 | 647 |
| Full | 1249 | 2409 | 4372152 | 140106 |

| Part | Source SHA-256 | Stdout SHA-256 |
| --- | --- | --- |
| Parent | `2f441083a49f7a26cc7b692ca7630916708a168460fc37ea88f5dba168fb4d3c` | `49c98a965086ec072532bcccfbf5fc46004e30dac7a6eab422c97713f16708bb` |
| Suffix | `478f9212228681ce073c676544a110422ff0cac7bb710a5d4b004ad218cf7133` | `d1fe57e4de6761f56775879aac11929bc8a8691d05883eabe0a78de554a71062` |
| Full | `e8faa41925e80476cfd8b4303a1bfcd6dbe40f9ca834e1b260df5007560c3f82` | `128806e94ba5c747685289bde2c0e905614d22c84ac98ec5bbd68702d1b46ae7` |
