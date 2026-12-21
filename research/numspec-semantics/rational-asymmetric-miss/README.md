# Compact dyadic verdict agreement requires at least 320 bits at and above a guard near 2/5

For the local Rusanov flux, [AsymmetricMiss.lean](AsymmetricMiss.lean)
compares the [exact checker](../Checker.lean) with the
[operation-rounded checker](../rational-operation-rounding/OperationRounding.lean).
A true verdict means that the step is positive, both triples are in the
box, the triples are ordered and the update strictly decreases.

Write $A=2/5+4/(5\cdot 2^{107})$. The following results in `NumSpec.Edge`
concern agreement on **every** [compact dyadic witness](../rational-dyadic-exact/DyadicExact.lean),
including the restriction on the step.

- For each rational $c\ge A$, `compactDyadic_asymmetric_lower` proves
  that universal verdict agreement at a positive precision requires
  $p\ge320$.
- For $A\le c\le1/2$, `compactDyadic_asymmetric_bracket` proves that
  [`compactDyadicPrecisions c`](../rational-compact-miss/CompactMiss.lean)
  has a least element in $[320,430]$. The theorem
  `compactDyadic_asymmetric_half_bracket` gives this result at $c=1/2$.

## How the asymmetric neighbors cancel the unit center change

Take the integer $a=(2^{108}-1)/5=64903710731685345356631204115251$.
Set $z=a-1$, $e=2^{-106}$ and $r=2^{-107}$. The witness has step $r$.
Only the center changes, increasing by one unit.

$$
u=(-e,a,-z),\qquad v=(-e,a+1,-z).
$$

The definitions `asymmetricCenter`, `asymmetricGuard` and
`asymmetricWitness` expose the inputs. The largest box product is
$r(a+1)=A$, with $2/5<A<1/2$ by `asymmetric_guard`.
The reduced denominators of the integer states, the left neighbor and
the step are $1$, $2^{106}$ and $2^{107}$ respectively.
`asymmetric_compact` checks that the absolute numerators and denominators
are below $10^{32}$ for states and $10^{33}$ for the step.

At either center $b\in\{a,a+1\}$, both interface speeds are $b$.
For the local flux $F$, the difference between the two interface fluxes is

$$
D(b)=F(b,-z)-F(-e,b)=\frac{z^2-e^2}{4}+\frac b2(2b+z+e).
$$

Thus the effective slope over the unit change is

$$
D(a+1)-D(a)=\frac{4a+2+z+e}{2}
           =\frac{5a+1+e}{2}=\frac{2^{108}+e}{2}.
$$

The identity $5a+1=2^{108}$ (`asymmetric_cancellation`) makes the
integer contribution times $r$ exactly one. It cancels the center
increment in $H=b-rD(b)$, leaving only the left neighbor's contribution.
The kernel checks the following gap directly in `asymmetric_gap`.

$$
H(u)-H(v)=r\bigl(D(a+1)-D(a)\bigr)-1=re/2=2^{-214}.
$$

`asymmetric_exact` checks the exact verdict at $A$ and widens both
boxes to every $c\ge A$.

## Which precisions are excluded

| Precision | Witness | Exact verdict at $c\ge A$ | Rounded verdict at $c\ge A$ |
| --- | --- | --- | --- |
| 1 through 213 | [Earlier left neighbor change](../rational-outer-pointwise/OuterPointwise.lean) depending on $p$ | false | true |
| 214 through 319 | Fixed asymmetric pair | true | false |
| 320 | Fixed asymmetric pair | true | true |

Since $A>1/4$, `compactDyadic_quarter_lower` excludes the first range.
For the next range `asymmetric_equal` checks both complete `HRounded`
expressions by kernel reduction in four blocks starting at 214, 241,
268 and 295. Each block contains 27 precisions except the last, which
contains 25. Division of $p-214$ by 27 selects the block and the
remainder locates $p$ within it.
Rounding uses $p$ significant bits with ties to even at each arithmetic
operation in the fluxes and in the update. The two final values agree,
so the strict comparison fails in `asymmetric_verdicts`.
At 320 bits `asymmetric_strict` and `asymmetric_detected` establish a
strict decrease and a true rounded verdict for this pair.

When $c\le1/2$, the [guarded upper theorem](../rational-dyadic-guard/DyadicGuard.lean)
supplies a member of the precision set at 430. Applying `Nat.find`
proves the least-element bracket without assuming upward closure.
The [upper theorem](../rational-high-verdict/README.md) gives agreement
from 429 bits for $c\le1/2$. The
[two-witness theorem](../rational-pair-verdict/README.md) gives a least
individual precision of 429 for $C_7\le c\le1/2$ with $C_7=$ `pairSevenB`.
On $A\le c<C_7$ these results bound the least precision between 320 and 429.
The guard $A$ is the first bound admitting this witness. Its optimality
for a 320-bit lower bound is open. On $B\le c<A$ the
[earlier 235-bit lower bound](../rational-compact-miss/README.md)
still applies, with $B$ defined there as `compactMissB`.
Put $D=\mathtt{compactGuardNext}(2/5)$ and $E=\mathtt{first428E}$,
so $2/5<D<E<A$. The [427-bit extension](../rational-427-extension/README.md)
gives $[235,427]$ for the least individual agreeing precision on
$B\le c<E$. The [427-bit range theorem](../rational-57-verdict/README.md)
extends the upper bound to $c<E+3081003/2^{109}$. Since $A=E+2^{-109}$,
the bracket is $[235,427]$ for $B\le c<A$, $[320,427]$ for
$A\le c<E+3081003/2^{109}$ and $[320,428]$ for $E+3081003/2^{109}\le c<F$.

The [step-three range proof](../rational-three-range-verdict/README.md) places the first 428-bit failure
at some $F\in[E+3081003/2^{109},C_1]$ with
$C_1=\mathtt{pairOneB}$. For $F\le c\le1/2$, 429 is the least cutoff.
On $[C_1,C_7)$ the only remaining candidates for agreement below 429
are the 22 [listed precisions](../rational-pair-verdict/README.md#kernel-results).
The list gives a necessary condition only.

## Independent controls

[replay.py](replay.py) builds the inputs with Python `Fraction`, checks
compactness and compares the [exact flux computation](../rational-output-family/replay.py)
with the slope calculation. The [rounding trace](../rational-operation-rounding/replay.py)
locates binary exponents by repeated scaling and rounds the scaled
fractions to the nearest integer with ties to even.

All 107 precisions from 214 through 320 are tested at $A$.
Precisions 214, 319 and 320 are also tested at $A-2^{-215}$, $2/5$
and $1/2$. Only the upper triple fails its box test at the two smaller
bounds. Both verdicts there are false even when the rounded values
separate. All 116 evaluations compare the Lean inputs, four guards,
both exact values and their gap, both rounded values, signs, orders
and verdicts with the independent calculation.

## Pinned offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory
of packages already built for the [pinned toolchain](../../../lean/lean-toolchain).
With prebuilt packages in the checkout, run

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-asymmetric-miss/replay.py
```

The driver calls the [compact miss replay](../rational-compact-miss/replay.py)
once. That parent already contains the guarded upper theorem. The driver
checks the parent, appends this stage once and checks the combined
[command inventory](../rational-outcomes/replay.py) and both byte streams
with [`check_prefix`](../rational-outer-order/replay.py).
To check [`checked_stage`](../rational-shared-precision/replay.py)
compatibility separately, run

```sh
uv run --offline --no-project --no-cache python3 -B - <<'PYTHON'
from functools import cache
from runpy import run_path
from unittest.mock import patch

d = run_path("research/numspec-semantics/rational-asymmetric-miss/replay.py")
parent = d["PARENT"]
with patch.dict(parent, replay=cache(parent["replay"])):
    suffix = d["checked_stage"](d, "AsymmetricMiss.lean", *parent["replay"]())
    if suffix != d["stage"]():
        raise ValueError("Unexpected asymmetric suffix.")
PYTHON
```

| Part | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 1,010 | 1,474 | 2,613,118 | 111,642 |
| Asymmetric suffix | 16 | 116 | 221,616 | 2,042 |
| Full replay | 1,026 | 1,590 | 2,834,734 | 113,684 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Parent | `0e1be62de753051308f0bc57e276166dfa97a9f6b287e1472c8048ba5bb54aa5` | `b538bf6ec24f7883b3ee27bba1c44aac1dd20578a78aedd702921c024379fb38` |
| Asymmetric suffix | `c29193ef166db9b90da1520d70de597a8ec9b6c0cb6578801cc188133e144a31` | `d96b0c309af0df4e3507fce1dbcbdc36fb0b95caab1bb8e0cab016357d4e11e3` |
| Full replay | `30aacfa6ce7ac8a6ed0282284920bf4527cbd816c9fd52dcc10e2691cf96d300` | `42a07a1303335d8ff36aecd5395bad02f3c452434005a20dec9675f71870dfdb` |

The [inherited verifier](../rational-diagnosis/replay.py) invokes
`lean -j1 -DwarningAsError=true --stdin` with a 1,800-second timeout.
Success requires exit zero, empty stderr and byte-exact stdout.
The reports cover all 15 public declarations and the private lemma
`asymmetric_triple`. Only `propext` occurs for `asymmetricCenter`
and `asymmetric_cancellation`. The private lemma uses `propext` and
`Quot.sound`. The remaining declarations use `propext`, `Classical.choice`
and `Quot.sound`. The proofs rely on the Lean kernel and pinned libraries.
The replay also relies on the local sources, Python and subprocess
transport. The Fraction comparisons supply no proof premises.
