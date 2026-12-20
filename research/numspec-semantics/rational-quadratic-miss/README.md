# Compact dyadic verdict agreement needs at least 422 bits at one half

For a rational box bound $c\ge 1/2$, any positive precision giving the
same verdict as the [exact checker](../Checker.lean) on **every**
[compact dyadic witness](../rational-dyadic-exact/DyadicExact.lean)
for the local Rusanov flux satisfies $p\ge422$. At $c=1/2$ the least
such precision lies in **[422, 430]**.

[QuadraticMiss.lean](QuadraticMiss.lean) proves these statements in
`NumSpec.Edge` as `compactDyadic_quadratic_lower` and
`compactDyadic_quadratic_bracket`. Agreement concerns the
Boolean verdict. Both checkers require a positive step, two box guards,
componentwise order and a strict decrease in the update. The
[rounded checker](../rational-operation-rounding/OperationRounding.lean)
keeps the guards exact and rounds each arithmetic operation to $p$
significant binary bits with ties to even and unbounded exponents.

## How the linear terms cancel

Take $L=2^{104}$, $e=2^{-106}$ and $r=2^{-107}$. The fixed witness
`quadraticMissWitness` has step $r$ and states

$$
u=(-4e,3L,-2L),\qquad v=(-3e,4L,-2L).
$$

The reduced left denominators are $2^{104}$ and $2^{106}$.
The other state entries are integers of magnitude at most $2^{106}$.
All state numerators in absolute value and all state denominators
are below $10^{32}$. The step has numerator one and denominator
$2^{107}<10^{33}$. The theorem `quadraticMiss_compact` proves compactness.
The triples are ordered and their maximum box products are $3/8$ and
$1/2$, respectively.

For a center $x$ equal to $3L$ or $4L$ and a left state $-a$ as above
or zero, both interface speeds are $x$. Expanding the flux gives

$$
H(-a,x,-2L)
=x-r(x^2+Lx+L^2)-\frac{rax}{2}+\frac{ra^2}{4}.
$$

At $a=0$ the secant slope of $x^2+Lx+L^2$ between the centers is
$3L+4L+L=8L$. Since $r(8L)=1$, both updates are $11L/8$.
Restoring the left states subtracts the same linear term $3e/4$
from both because $(4e)(3L)=(3e)(4L)$. Only the squared terms differ.

$$
H(u)-H(v)=\frac{r(16-9)e^2}{4}=7\cdot2^{-321}>0.
$$

## What the kernel checks

`quadraticMiss_gap` proves the exact difference. The theorem
`quadraticMiss_exact` uses it and widens the two boxes from $1/2$
to any $c\ge 1/2$. The same guards apply to the rounded check.

| Precision | Rounded difference on this pair | Exact verdict | Rounded verdict |
| --- | --- | --- | --- |
| 214 through 421 | $0$ | true | false |
| 422 | $16\cdot 2^{-321}$ | true | true |

`quadraticMiss_equal` checks the two complete rounded expressions
using `decide +kernel` in eight blocks of 26. The quotient and
remainder of $p-214$ by 26 select the block and the element within it.
Equality precludes a strict decrease in `quadraticMiss_verdicts`.
At 422 bits `quadraticMiss_rounded_gap` and `quadraticMiss_detected`
establish the second row.

The [quarter-bound theorem](../rational-outer-pointwise/OuterPointwise.lean)
already excludes all positive precisions below 214. The new witness
excludes the next 208. At one half the
[parent bracket](../rational-compact-miss/CompactMiss.lean) supplies
an `IsLeast` member of `compactDyadicPrecisions (1/2)` bounded above
by 430 via [guarded agreement](../rational-dyadic-guard/DyadicGuard.lean).
Applying the improved lower bound to that member gives the new bracket.
The [unit witness](../rational-unit-miss/README.md) rules out universal
agreement at 422 for every $c\ge1/2$. At $c=1/2$ the
[least precision is 429](../rational-half-verdict/README.md).
The half guard is minimal for this pair. The lower bound of 422 already
holds at `macroMissB` and even at [`pairSevenB`](../rational-pair-verdict/README.md)
by the stronger 429-bit result.
The proof needs no upward closure and gives no upper bound for $c>1/2$.

## Independent controls

[replay.py](replay.py) uses Python `Fraction` to check compactness
and both [exact updates](../rational-output-family/replay.py) against
the expansion above. The [rounding trace](../rational-operation-rounding/replay.py)
finds the binary exponent by repeated scaling and uses nearest-even
integer rounding. Each comparison with Lean checks the inputs, all
four guards, both exact and both rounded values, their signs and
orders, and both verdicts.

At $c=1/2$ the controls cover all 209 precisions from 214 through 422.
At 214, 421 and 422 bits they also test $1/2-2^{-215}$ and
$1/2+2^{-215}$. Below the threshold only the box for $v$ fails and
both verdicts are false. Above it all guards pass. These 215 evaluations
supply no proof premises.

## Pinned offline replay

From the repository root, use an absolute `LEAN_PACKAGES` directory
with prebuilt libraries for the [pinned toolchain](../../../lean/lean-toolchain).

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-quadratic-miss/replay.py
```

The driver extends the [compact parent](../rational-compact-miss/replay.py)
once. That parent already includes the guard suffix.
[`check_prefix`](../rational-outer-order/replay.py) checks both byte
streams and the [inventory](../rational-outcomes/replay.py) for the
parent, new suffix and full replay. To check that
[`checked_stage`](../rational-shared-precision/replay.py) recovers the
same suffix with one parent assembly, run

```sh
uv run --offline --no-project --no-cache python3 -B - <<'PYTHON'
from functools import cache
from runpy import run_path
from unittest.mock import patch

d = run_path("research/numspec-semantics/rational-quadratic-miss/replay.py")
with patch.dict(d["PARENT"], replay=cache(d["PARENT"]["replay"])):
    parent = d["PARENT"]["replay"]()
    suffix = d["checked_stage"](d, "QuadraticMiss.lean", *parent)
    if suffix != d["stage"]():
        raise ValueError("Unexpected quadratic verdict suffix.")
PYTHON
```

| Part | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Compact parent | 1,010 | 1,474 | 2,613,118 | 111,642 |
| New suffix | 10 | 215 | 330,438 | 2,050 |
| Full replay | 1,020 | 1,689 | 2,943,556 | 113,692 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Compact parent | `0e1be62de753051308f0bc57e276166dfa97a9f6b287e1472c8048ba5bb54aa5` | `b538bf6ec24f7883b3ee27bba1c44aac1dd20578a78aedd702921c024379fb38` |
| New suffix | `a3aa988b7af6129a8e32f4682d7efc3acbd26c7aba832984e673d39852d4ca32` | `7733b5c99f5142375c6b3e3c89965a2ecf44af23e390e2bd2e886b64bdf64027` |
| Full replay | `1ea7da2090654f886bf848aa14add4e9eb827c2d34be96a433d1449381e5c985` | `11ab487b7db760c82b40698177bbed913618869c291da17ae8cfc2404519d5e4` |

The [inherited verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 1,800-second timeout.
It requires exit zero, empty stderr and byte-exact stdout. Axiom
reports cover the new definition and all nine theorems. There are
no new private declarations. The expected dependencies for each are
`propext`, `Classical.choice` and `Quot.sound`. The proofs rely on the
Lean kernel and pinned libraries. Reproducing the transcript also
relies on the local sources, Python and subprocess transport.
