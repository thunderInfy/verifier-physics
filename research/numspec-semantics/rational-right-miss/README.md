# A right-neighbor residual missed at 426 bits

For every rational bound $c\ge 1/2$, the [exact checker](../Checker.lean)
accepts a fixed compact dyadic witness for a strict decrease of the local
Rusanov update. The [operation-rounded checker](../rational-operation-rounding/OperationRounding.lean)
returns false at 426 bits and true at 427 bits on this witness.
[RightMiss.lean](RightMiss.lean) exports this miss as
`NumSpec.Edge.compactDyadic_right_miss`. The [two macro witnesses](../rational-macro-miss/README.md)
give misses at 427 and 428 bits respectively for every $c\ge1/2$.
At $c=1/2$ the [least precision for universal agreement](../rational-half-verdict/README.md)
is 429 bits.

## Exact cancellation

Take $T=2^{106}$, $e=1/T$, $r=e/2$ and the ordered triples
$u=(-3,T-1,0)$ and $v=(-3,T,e)$. The largest product $r|q|$ over their
coordinates is $rT=1/2$. The integer states have denominator one.
The remaining state and step have reduced denominators $2^{106}$ and
$2^{107}$ respectively. The absolute numerators and denominators are
below $10^{32}$ for states and $10^{33}$ for the step, as required by
[compact dyadic membership](../rational-dyadic-exact/DyadicExact.lean).

Write $D(x,b,z)=F(b,z)-F(x,b)$, so $H=b-rD$. When $b>0$ and
$|x|,|z|\le b$, both interface speeds equal $b$. Subtracting the two
local fluxes gives

$$
4D=4b^2-2b(x+z)+z^2-x^2.
$$

The center increases by one. In $4(D(v)-D(u))$ the quadratic center
term contributes $8T-4$, the fixed left neighbor contributes $6$ and
the right neighbor contributes $-2Te+e^2=-2+e^2$. Thus

$$
D(u)=T^2-T/2-11/4,\qquad
D(v)=T^2+3T/2-11/4+e^2/4.
$$

Thus $D(v)-D(u)=2T+e^2/4$. The leading term of this secant
cancels the center increment because $r(2T)=1$.
The surviving drop is $H(u)-H(v)=r(D(v)-D(u))-1=e^3/8=2^{-321}$.

## Where the residual disappears

On $v$ the exact right and left fluxes are

$$
F(T,e)=3T^2/4-1/2+2^{-214},\qquad
F(-3,T)=-T^2/4-3T/2+9/4.
$$

At 426 significant bits the right flux lies in $[2^{211},2^{212})$
with spacing $2^{-214}$. Both fluxes are exact. **Rounding their
difference** first erases the residual. The difference lies in
$[2^{212},2^{213})$, where the spacing doubles to $2^{-213}$.
Writing $A=T^2+3T/2-11/4$, the scaled index $2^{213}A$ is even
since $4A$ is an integer. Thus $A+2^{-214}$ is exactly halfway to
the next grid point and ties-to-even returns $A$.

Multiplication by $r$ and subtraction from the center are then exact.
The rounded update on $v$ rises by $r\,2^{-214}=2^{-321}$ to
$H(u)=T/2-3/4+11e/8$. The update on $u$ stays exact. Even $H(v)$
itself fits at 426 bits since its binade begins at $2^{104}$ and its
spacing is $2^{-321}$. At 427 bits the difference spacing is
$2^{-214}$, so both complete updates recover their exact values.

## Lean results

All declarations are public in `NumSpec.Edge`. The transparent
`rightMissWitness` supplies the same inputs to both checkers.

| Theorem | Result |
| --- | --- |
| `rightMiss_compact` | The step and both triples satisfy the compact dyadic bounds. |
| `rightMiss_gap` | The exact signed difference is $2^{-321}$. |
| `rightMiss_residual` | Both interface fluxes on $v$ are exact at 426 bits. Rounding $D(v)$ loses $e^2/4$ at 426 and preserves it at 427. |
| `rightMiss_equal` | The two full rounded updates coincide at 426 bits. |
| `rightMiss_recovered` | Both full rounded updates equal their exact values at 427 bits. |
| `rightMiss_exact` | The exact checker accepts for $c\ge 1/2$. |
| `rightMiss_detected` | The rounded checker accepts at 427 bits for $c\ge 1/2$. |
| `compactDyadic_right_miss` | For each $c\ge 1/2$ a compact dyadic witness passes the exact checker and fails the 426-bit checker. |

Closed rational comparisons use `decide +kernel`. Only the box tests
depend on the bound. The proof checks the exact verdict at $1/2$ and
[widens both boxes](../rational-dyadic-guard/DyadicGuard.lean).
Equality contradicts the strict rounded comparison at 426. At 427
the two update equalities transfer the exact decrease to the rounded
checker with the same guards.

## Independent controls

[replay.py](replay.py) uses Python `Fraction` with the
[exact flux and update](../rational-output-family/replay.py) and a
[rounding trace](../rational-operation-rounding/replay.py) that finds
each binary exponent by repeated scaling and rounds the scaled rational
to the nearest integer with ties to even. It checks the compact inputs,
maximum guard product, flux identity, secant and exact drop.
At each of six precisions one Lean evaluation compares the inputs,
both interface fluxes, their difference, the step correction and the
final update for both triples in both arithmetics, plus the two signed
update differences. The trace checks every inexact operand.

| Bits | Only loss | Rounded drop |
| --- | --- | ---: |
| 425 | Right flux on $v$ loses $2^{-214}$ | $0$ |
| 426 | Flux difference on $v$ loses $2^{-214}$ | $0$ |
| 427 through 430 | None | $2^{-321}$ |

Three further evaluations per precision compare step positivity, each
box, componentwise order and both verdicts at $1/2-2^{-215}$, $1/2$
and $1/2+2^{-215}$. The outer two are adjacent points to $1/2$ on
the compact product grid. The state denominators divide $2^{106}$
and the step denominators divide $2^{109}$ by the decimal bounds.
Just below, only the box on $v$ fails and both
verdicts are false. At equality and just above, all guards pass and
the exact verdict is true. The rounded verdict is true exactly for
the tested precisions with a positive rounded drop.

## Offline replay

From the repository root, set `LEAN_PACKAGES` to the absolute directory
of prebuilt packages for the [pinned toolchain](../../../lean/lean-toolchain).
For a local package tree use

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-right-miss/replay.py
```

The driver loads only the [compact miss parent](../rational-compact-miss/replay.py)
directly and calls its replay once. The inherited
[verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` with a 2,400-second timeout.
Success requires exit zero, empty stderr and byte-exact stdout.
The proof relies on Lean's kernel and the pinned libraries.
All nine new axiom reports list only `propext`, `Classical.choice`
and `Quot.sound`. The controls supply no proof premises. Reproducing
the transcript also relies on local sources, Python and subprocess I/O.

The [prefix checks](../rational-outer-order/replay.py) pin both byte
streams and invoke the [inventory check](../rational-outcomes/replay.py)
to reject duplicate axiom reports and evaluations after whitespace
normalization, including duplicates across the stage boundary.

| Part | Reports | Evaluations | Source bytes | Stdout bytes |
| --- | ---: | ---: | ---: | ---: |
| Parent | 1,010 | 1,474 | 2,613,118 | 111,642 |
| Local | 9 | 24 | 31,867 | 950 |
| Complete | 1,019 | 1,498 | 2,644,985 | 112,592 |

| Part | Source SHA-256 | Expected stdout SHA-256 |
| --- | --- | --- |
| Parent | `0e1be62de753051308f0bc57e276166dfa97a9f6b287e1472c8048ba5bb54aa5` | `b538bf6ec24f7883b3ee27bba1c44aac1dd20578a78aedd702921c024379fb38` |
| Local | `8ec2b3717bd33923ea1b74894f670b1d8f2c2de08ced9fdfb39521ff4c47114b` | `b4d92d547da3303826b129541979526917519d4865b1353b92e43aa95a71d3ca` |
| Complete | `1c63b71d2afa6b2730707126c262fb7baf98789fb17ed09b40ad589a797ae5f2` | `510194538ee162bf1653982aad8bcbe4a502b3a94136e4202ceb5177640eb305` |

To exercise [cached parent injection](../rational-mixed-precision/replay.py)
and [suffix extraction](../rational-shared-precision/replay.py) separately,
run the following from the same directory.

```sh
uv run --offline --no-project --no-cache python3 -B - <<'PYTHON'
import runpy
from unittest.mock import Mock, patch

original = runpy.run_path
parent = runpy.run_path("research/numspec-semantics/rational-compact-miss/replay.py")
original_replay = parent["replay"]
pair = original_replay()
cached = Mock(return_value=pair)
with patch.dict(parent, replay=cached):
    d = parent["SHARP"]["load_driver"]("rational-right-miss", parent)
    if d["PARENT"] is not parent or runpy.run_path is not original:
        raise ValueError("Unexpected parent or loader.")
    suffix = parent["checked_stage"](d, "RightMiss.lean", *pair)
    if suffix != d["stage"]():
        raise ValueError("Unexpected suffix.")
    cached.assert_called_once_with()
if parent["replay"] is not original_replay or runpy.run_path is not original:
    raise ValueError("Replay or loader was not restored.")
PYTHON
```
