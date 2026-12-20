# A one-unit compact drop missed at 422 through 425 bits

For every rational bound $c\ge 1/2$, one fixed compact dyadic witness
passes the [exact checker](../Checker.lean) and fails the
[operation-rounded checker](../rational-operation-rounding/OperationRounding.lean)
at each precision from 422 through 425. At 424 the rounded update
**increases** across the ordered pair. The other three misses are ties.
Both outcomes hide a strict decrease.

[UnitMiss.lean](UnitMiss.lean) proves `compactDyadic_unit_miss` in
`NumSpec.Edge`. The same witness gives a true rounded verdict at 426.
A [different witness](../rational-right-miss/README.md) is missed at
426 bits for every $c\ge1/2$. At $c=1/2$ the
[sharp threshold for universal agreement](../rational-half-verdict/README.md)
is 429 bits.

## Witness and guard

Set $T=2^{106}$, $e=1/T$ and $r=e/2$. The definition `unitMissWitness`
uses the step $r$ and triples

$$
u=(-1-e,T-1,-2+2e),\qquad v=(-1,T,-2+2e).
$$

The first coordinate of $u$ reduces to $-(T+1)/T$ and the common
last coordinate to $-(T-1)/2^{105}$. The remaining states are integers.
All reduced absolute numerators and denominators are at most
$T+1<10^{32}$. The step is $1/2^{107}$ with $2^{107}<10^{33}$.
These are the [compact dyadic conditions](../rational-dyadic-exact/DyadicExact.lean)
proved by `unitMiss_compact`.

The step is positive and $u\le v$ componentwise. The centers dominate
the neighbor magnitudes, so the two maximum box products are
$r(T-1)=1/2-r$ and $rT=1/2$. The theorem `unitMiss_guard` checks both
boxes and attainment of the maximum. Widening both boxes from equality
preserves the guards for every $c\ge 1/2$.

## Exact cancellation

The local Rusanov flux is
$F(a,d)=(a^2+d^2)/4-\max(|a|,|d|)(d-a)/2$.
For $b>0$ and $|x|,|z|\le b$, both interface speeds are $b$.
Writing $D(x,b,z)=F(b,z)-F(x,b)$ gives

$$
\begin{aligned}
4D(x,b,z)
 &= b^2+z^2-2b(z-b)-(x^2+b^2-2b(b-x))\\
 &= 4b^2-2b(x+z)+z^2-x^2.
\end{aligned}
$$

The common $z^2$ cancels. Since $x_v+z=-3+2e$ and $x_u+z=-3+e$,
substitution with $Te=1$ gives

$$
\begin{aligned}
4(D(v)-D(u))
 &=4(T^2-(T-1)^2)-2[T(-3+2e)-(T-1)(-3+e)]+(1+e)^2-1\\
 &=(8T-4)+(4-2e)+(2e+e^2)=8T+e^2.
\end{aligned}
$$

In $H(x,b,z)=b-rD(x,b,z)$ the adjacent centers contribute $-1$
to the signed gap. Since $2rT=1$, the leading term cancels this contribution and leaves

$$
H(u)-H(v)=-1+\frac{r}{4}(8T+e^2)=\frac{e^3}{8}=2^{-321}.
$$

The closed calculation `unitMiss_gap` and the guard proof give
`unitMiss_exact`. The positive gap means the second update is smaller.

## Signed rounded gaps

The checker rounds arithmetic inside each flux, the difference of the
fluxes, the multiplication by $r$ and the final subtraction. It uses
$p$ significant binary bits, unbounded exponents and ties to even.
The definition `unitMissRoundedGap` subtracts the rounded update of $v$
from that of $u$. The table uses $2^{-321}$ as one unit. The two error
columns give rounded minus exact updates from the rational controls.

| Theorem | Bits | Error at $u$ | Error at $v$ | Signed gap | Rounded verdict for $c\ge 1/2$ |
| --- | ---: | ---: | ---: | ---: | --- |
| `unitMiss_422` | 422 | 3 | 4 | 0 | false |
| `unitMiss_423` | 423 | 3 | 4 | 0 | false |
| `unitMiss_424` | 424 | −1 | 4 | −4 | false |
| `unitMiss_425` | 425 | −1 | 0 | 0 | false |
| `unitMiss_426` | 426 | 0 | 0 | 1 | true |

At 424 bits the four interface fluxes equal their exact values.
Rounding the two flux differences introduces errors of $+1$ and $-4$
units after scaling by $r$. Subtraction reverses those errors, leaving
a gap of $1-1-4=-4$ units. The rounded checker requires a positive gap.
The proof of `compactDyadic_unit_miss` uses nonpositivity in all four
cases, including this reversal. The theorem `unitMiss_detected` uses
the positive gap at 426 with the same guards.

## Independent controls

[replay.py](replay.py) constructs reduced Python `Fraction` inputs and
checks their sizes, denominators, maximum product and exact cancellation.
It uses the [exact flux](../rational-output-family/replay.py) and an
[independent rounding trace](../rational-operation-rounding/replay.py)
that finds the binary exponent by repeated scaling.

For each precision the controls use $1/2-2^{-213}$, $1/2$ and
$1/2+2^{-213}$. Here $2^{-213}=re$ is one product increment for this
step and the state grid of spacing $e$. Only the upper box fails at
the lower bound, so both verdicts are false there. All guards pass at
the other two bounds.

Each of the 15 evaluations compares the inputs, attained product,
four guard decisions and both checker verdicts with Lean. For each
triple it also compares the exact and rounded right and left fluxes,
their differences, the step corrections and the updates. Both signed
gaps are checked explicitly. These evaluations supply no proof premises.

## Pinned offline replay

From the repository root set `LEAN_PACKAGES` to the absolute package
directory containing the prebuilt libraries for the
[pinned toolchain](../../../lean/lean-toolchain). Run

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-unit-miss/replay.py
```

The driver loads only the [compact miss parent](../rational-compact-miss/replay.py)
and calls its replay once. The inherited
[verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 2,400-second timeout.
Success requires exit zero, empty stderr and byte-exact stdout.

To check cached parent injection and extraction of this stage, run

```sh
uv run --offline --no-project --no-cache python3 -B - <<'PYTHON'
import runpy
from unittest.mock import Mock, patch

d = runpy.run_path("research/numspec-semantics/rational-unit-miss/replay.py")
parent = d["PARENT"]
original, loader = parent["replay"], runpy.run_path
common = original()
cached = Mock(return_value=common)
with patch.dict(parent, replay=cached):
    child = parent["SHARP"]["load_driver"]("rational-unit-miss", parent)
    if child["PARENT"] is not parent or runpy.run_path is not loader:
        raise ValueError("Unexpected dependency or loader.")
    cached.assert_not_called()
    suffix = parent["checked_stage"](child, "UnitMiss.lean", *common)
    cached.assert_called_once_with()
    if suffix != d["stage"]():
        raise ValueError("Unexpected local stage.")
if parent["replay"] is not original or runpy.run_path is not loader:
    raise ValueError("Dependency restoration failed.")
PYTHON
```

The [inventory check](../rational-outcomes/replay.py) rejects duplicate
reports and evaluations after whitespace normalization. For each pair,
[`check_prefix`](../rational-outer-order/replay.py) checks that inventory,
both byte lengths and both SHA-256 digests.

| Part | Axiom reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 1,010 | 1,474 | 2,613,118 | 111,642 |
| Local | 13 | 15 | 81,855 | 1,239 |
| Complete | 1,023 | 1,489 | 2,694,973 | 112,881 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Parent | `0e1be62de753051308f0bc57e276166dfa97a9f6b287e1472c8048ba5bb54aa5` | `b538bf6ec24f7883b3ee27bba1c44aac1dd20578a78aedd702921c024379fb38` |
| Local | `fa91f180bf3cb9c6a613310682115193caf3a49f0d7d18f79be19899abc2c997` | `709459a7f1c269d2a6300eefdec1cd006b9d5d21d453868770a26ae34ea88df6` |
| Complete | `acf741fa9d28e1a41cf317e5eaf611c59b6851db84818695a9b547fb9ac520f7` | `fe283aa06a772787651dcbb5120d693fe7b0c68ff7cdefdc699ed8c8df01cac6` |

All 13 local declarations have axiom reports listing only `propext`,
`Classical.choice` and `Quot.sound`. Lean checks the closed rational
cases with `decide +kernel`. The proofs rely on the kernel and the
pinned libraries. The replay also relies on the local sources, Python
and subprocess transport.
