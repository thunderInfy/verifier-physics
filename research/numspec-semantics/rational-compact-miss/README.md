# Compact dyadic verdict agreement requires at least 235 bits at and above the sample guard

For the local Rusanov flux, fix a rational bound $c$ and compare the
[exact checker](../Checker.lean) with the
[operation-rounded checker](../rational-operation-rounding/OperationRounding.lean)
on every [compact dyadic witness](../rational-dyadic-exact/DyadicExact.lean).
Both the step and the states are restricted. A true verdict means the
pair passes all guards and exhibits a strict decrease.

[CompactMiss.lean](CompactMiss.lean) proves the following in `NumSpec.Edge`.

- For every $c\ge B$, `compactDyadic_sample_lower` shows that any positive
  precision giving universal verdict agreement satisfies $p\ge235$.
- For $B\le c\le1/2$, `compactDyadic_sample_bracket` proves that the set
  `compactDyadicPrecisions c` of such precisions has a least element
  between 235 and 430 inclusive. `compactDyadic_half_bracket` specializes
  this result to $c=1/2$.

## The fixed sample

Take the [exact threshold sample](../rational-compact-exact/CompactExact.lean)
with $N=10^{32}$, $T=2^{215}$ and $m=N-613518$. Write

$$
k=\left\lfloor\frac{T}{3m-2}\right\rfloor+1,\quad
s=\frac{m-1}{2^{106}},\quad t=\frac{m}{2^{106}},\quad
r=\frac{k}{2^{109}},\quad B=rt=\frac{km}{T}.
$$

The definitions `compactMissM`, `compactMissB` and `compactMissWitness`
give the index, bound and witness $w=(r,u,v)$, with
$u=(-s,s,-s)$ and $v=(-s,t,-s)$. The reduced denominators of $s,t,r$
are $2^{106},2^{105},2^{109}$ respectively. The absolute numerator and
denominator of each state are below $N$ and those of the step are below
$10^{33}$. The theorem `compactMiss_compact` uses these field checks
and the parent's triple lemma.

The maximum box product is $rt$. The step is positive, $u\le v$
componentwise and the exact drop is

$$
H(u)-H(v)=(t-s)(r(t+2s)-1)=\frac{k(3m-2)-T}{2^{321}}>0.
$$

The kernel checks the exact verdict at $B$. Only the box comparisons
depend on $c$, so widening both boxes gives `compactMiss_exact` for
every $c\ge B$.

## Two directions of disagreement

| Positive precision | Witness | Exact order | Rounded order | Exact and rounded verdicts for $c\ge B$ |
| --- | --- | --- | --- | --- |
| 1 through 213 | Precision-dependent left neighbor change | Increase | Decrease | false, true |
| 214 through 234 | Fixed sample | Decrease | Equal | true, false |
| 235 | Fixed sample | Decrease | Decrease | true, true |

In the [earlier construction](../rational-outer-pointwise/OuterPointwise.lean)
only the left neighbor increases. The rounded calculation creates a
drop on a pair whose exact update increases. The new sample increases
the center instead. Its exact update already decreases and rounding
erases that decrease at every precision from 214 through 234.

The theorem `compactMiss_equal` checks both full `HRounded` expressions
by kernel reduction over $214+i$ for $i$ in `Fin 21`. The offset
$p-214$ covers the whole interval. The calculation rounds each arithmetic
operation in both fluxes, then the flux difference, its product with the
step and the final subtraction, with ties to even. Equal outputs rule
out the strict comparison in `compactMiss_verdicts`.
At 235 bits `compactMiss_detected` checks the strict rounded comparison
and reuses the same exact guards.

Since $B\ge1/4$, `compactDyadic_quarter_lower` excludes all positive
precisions below 214. The fixed witness excludes the next 21.
For $c\le1/2$ the [guarded update proof](../rational-dyadic-guard/DyadicGuard.lean)
supplies `compactDyadic_guarded_verdict` at 430. Applying `Nat.find`
to this nonempty set gives the bracket without assuming upward closure.
The [joint verdict theorem](../rational-high-verdict/README.md) gives
agreement for every $p\ge429$ and $c\le1/2$ on compact dyadic witnesses.
It reuses the least element above to narrow the bracket to **[235, 429]**
for $B\le c\le1/2$. The [427-bit extension](../rational-427-extension/README.md)
tightens the bracket to **[235, 427]** for $B\le c<\mathtt{first428E}$.
The [427-bit range theorem](../rational-57-verdict/README.md) keeps that
bracket for $B\le c<\mathtt{first428E}+3081003/2^{109}$.
The [asymmetric pair](../rational-asymmetric-miss/README.md)
raises the lower bound to 320 for $c\ge A$ with $A=$ `asymmetricGuard`.
The [step-three range proof](../rational-three-range-verdict/README.md) gives agreement for every
$p\ge428$ and $c<\mathtt{first428E}+3081003/2^{109}$.
The [stronger bounds](../rational-precision-brackets/README.md) already
exclude 235 from $\mathtt{middleSpuriousGuard}$ onward. Sufficiency of
235 remains unresolved on $B\le c<\mathtt{middleSpuriousGuard}$.
The least precision is 429 from $\mathtt{movingThreeB}$ through $1/2$.
The [Low proof](../rational-moving-low/README.md) extends this down to
$\mathtt{movingOneB}$.

For $C=N/(3N-2)$ the [exact compact threshold](../rational-compact-exact/README.md)
satisfies $C<M\le B$. The sample gives only an upper bound on $M$.
At $c<B$ the upper triple fails its box guard, so this sample gives
no lower bound there. The [guard grid](../rational-guard-grid/README.md)
already gives a sharp 214-bit result on $[1/4,(\lfloor TC\rfloor+1)/T)$
for compact dyadic witnesses.

## Independent controls

[replay.py](replay.py) computes the sample with Python `Fraction` and
checks the reduced fields. It uses the [exact update](../rational-output-family/replay.py)
and a [separate rounding trace](../rational-operation-rounding/replay.py)
that locates the binary exponent by repeated scaling and rounds the
scaled rational to the nearest even integer on ties.

Each precision from 214 through 235 is tested at $B$, the previous
product grid point $B-1/T$, $C$ and $1/2$. At the two smaller bounds
only the upper box fails. At the other two all four guards pass.
All 88 evaluations compare Lean with the independently computed inputs,
individual guards, both exact and both rounded values, signs, orders
and verdict pairs. The rational calculation gives an exact drop of
$30883433103420121930514172/2^{321}$ and a rounded drop of $2^{-235}$
at 235 bits. The controls supply no proof premises.

## Pinned offline replay

From the repository root, point `LEAN_PACKAGES` at the absolute package
directory with prebuilt libraries for the [pinned toolchain](../../../lean/lean-toolchain).

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-compact-miss/replay.py
```

The driver runs the [exact parent](../rational-compact-exact/replay.py)
once. That replay includes the [sharp dyadic module](../rational-dyadic-sharp/replay.py)
as its initial 777,373 source bytes and 81,511 transcript bytes.
The [guard driver](../rational-dyadic-guard/replay.py) checks this shared
prefix against its original hashes and inventories.
[`checked_stage`](../rational-shared-precision/replay.py) extracts just
the guard suffix. Appending it to the exact parent gives `parents()`,
the common input for checking the new suffix with `checked_stage`.
To check the assembly alone with a single parent replay, run

```sh
uv run --offline --no-project --no-cache python3 -B - <<'PYTHON'
from functools import cache
from runpy import run_path
from unittest.mock import patch

d = run_path("research/numspec-semantics/rational-compact-miss/replay.py")
with patch.dict(d["PARENT"], replay=cache(d["PARENT"]["replay"])):
    suffix = d["checked_stage"](d, "CompactMiss.lean", *d["parents"]())
    if suffix != d["stage"]():
        raise ValueError("Unexpected compact verdict suffix.")
PYTHON
```

[`check_prefix`](../rational-outer-order/replay.py) checks both byte
streams and the [command inventory](../rational-outcomes/replay.py)
at each stage.

| Part | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Exact parent | 987 | 1,366 | 2,399,020 | 108,919 |
| Guard suffix | 11 | 20 | 30,524 | 1,175 |
| Combined parents | 998 | 1,386 | 2,429,544 | 110,094 |
| New suffix | 12 | 88 | 183,574 | 1,548 |
| Full replay | 1,010 | 1,474 | 2,613,118 | 111,642 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Exact parent | `2f13d42c4263e928ecdc66c516d47b7e05ed4b907cd416b40e588f38f362ed28` | `5200228c32ce4fcc0857e994eaed84818f1bd827f55ecc717faa63e22172c127` |
| Guard suffix | `b38cac7178ab281a6d0e2de1687c851a18d639171039ae91c452e2cd1294da85` | `e2dfffb5974b2f3eca3c99f15d2c20d51a42c6ed7d322ce216327efaa51fe2c5` |
| Combined parents | `014711bced1451f8e40df526a983d84ccf1b61753a0650756069e4ace3042dfc` | `4ffab8c4515475ad355b1d42bccd2622b1d51951ef3b1feaf99db22ca1a4a94a` |
| New suffix | `9d93ce583948d4b0eab0ecad7fb359258d376f1fde497df09fd99e3e2942bcf6` | `7bbfc865067d6b204e788d1a58227da29d6f2218a103012bfddd7d01a232f01e` |
| Full replay | `0e1be62de753051308f0bc57e276166dfa97a9f6b287e1472c8048ba5bb54aa5` | `b538bf6ec24f7883b3ee27bba1c44aac1dd20578a78aedd702921c024379fb38` |

The [inherited verifier](../rational-diagnosis/replay.py) uses
`lean -j1 -DwarningAsError=true --stdin` with a 1,800-second timeout.
Success requires exit zero, empty stderr and byte-exact stdout.
Reports cover all 12 new declarations and all 11 guard declarations,
including the three private guard lemmas. Only `propext` occurs for
`compactMissM`. The other new declarations use `propext`,
`Classical.choice` and `Quot.sound`. The proofs rely on the Lean kernel
and pinned libraries. The replay additionally relies on the local
sources, Python and subprocess transport.
