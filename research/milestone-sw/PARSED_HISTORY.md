# Three periodic steps from the parsed shallow-water specs

**Yes.** The parsed Roe update gives cell 1 a third-step depth in
**[−0.028952989317, −0.028952989316]**. Both other cells stay positive.
HLL keeps every depth positive on the same prescribed schedule. Its final
minimum is in cell 1, in **[0.850860557063, 0.850860557064]**.
These bounds concern real arithmetic on the two specific histories.

Run [parsed_history.py](parsed_history.py) from the repository root.

```sh
UV_OFFLINE=1 OPENBLAS_NUM_THREADS=1 uv run --frozen python -B research/milestone-sw/parsed_history.py
```

## Witness and results

Number the three periodic cells from zero. Start each history with
h = (1, 1, 3), m = (0, −4, 4), g = dx = 1. Put u = m/h and c = √(gh).
For each initial face L → R the [wet criterion](ROE_WET.md) requires
2(c_L + c_R) − (u_R − u_L) > 0. The three margins in order 0 → 1,
1 → 2 and 2 → 0 are 8, [0.130768281804, 0.130768281805] and
[6.797434948471, 6.797434948472]. Wetness is required only at the start.

Each step checks positive input depths and bounds the **input state CFL**
(dt/dx) maxᵢ(|uᵢ| + cᵢ) on that scheme's own state. All six upper bounds
are strictly below 1/2. Depths below are **outputs**. All four interval
columns are in millionths, rounded outwards. The script prints twelve
decimal places and uses the full internal bounds for comparisons.

| Spec | dt | State CFL | h₀ | h₁ | h₂ |
|---|---|---:|---:|---:|---:|
| Roe | 1/11 | [454545,454546] | [1736763,1736764] | [581201,581202] | [2682035,2682036] |
| Roe | 1/13 | [475363,475364] | [2214816,2214817] | [222791,222792] | [2562392,2562393] |
| Roe | 1/24 | [471673,471674] | [2406666,2406667] | [−28953,−28952] | [2622286,2622287] |
| HLL | 1/11 | [454545,454546] | [1736763,1736764] | [894654,894655] | [2368581,2368582] |
| HLL | 1/13 | [265546,265547] | [2071548,2071549] | [849580,849581] | [2078871,2078872] |
| HLL | 1/24 | [119452,119453] | [2172181,2172182] | [850860,850861] | [1976958,1976959] |

All Roe entries fit the [independent bounds from the wave calculation](ROE_LATER.md#certified-bounds).
The third Roe depth at index 1 is strictly between −0.029 and −0.028.
There is no fourth step. After each step of either history the sum of h
lies in [5 − 10⁻¹², 5 + 10⁻¹²] and the sum of m in [−10⁻¹², 10⁻¹²].
Inclusion of 5 and 0 is a sanity check. It cannot prove equality.

## Which expressions ran

The script checks SHA-256 on each file's bytes and compares the loaded
object with the JSON decoded from those bytes.

| Spec | SHA-256 |
|---|---|
| [Roe](../../specs/shallow-water/broken-shallow-water-roe-order1.json) | `f2a6031c512179cd7f964d61320a524a414c2a1be673dbd2c03af63259a5a784` |
| [HLL](../../specs/shallow-water/shallow-water-hll-order1.json) | `a2a3a69008eb1e99f604f304458a8a09662d4ccc4e133b213a996afd99fd8a9a` |

[schemes.load](../../physverify/schemes/__init__.py) and
[systems.read](../../physverify/schemes/systems.py) supply both update
trees. The script checks state order (h, m), domain h > 0, parameter
g > 0, absence of fixed substitutions and the two-component numerical
flux form. The reader constructs the flux difference. The replay takes
both returned `update` roots as written, sharing equal subtrees with
[expr.intern](../../physverify/expr.py). Each cell has a fresh memo for
that pair of roots. Slots `m1`, `0`, `p1` use i−1, i, i+1 modulo 3,
with `lam` = dt/dx. All three stencils read the same frozen input.
Both rows become the next input together.

## Why the bounds contain the real trajectory

[The rational replay](../../physverify/schemes/replay.py) needs exact
rational square roots. Even the initial stencils here encounter √3.
This script starts with rational point intervals and uses closed intervals
with `Fraction` endpoints. Addition and negation are exact on the bounds.
Products take all four corners. Division reverses the reciprocal endpoints
after excluding zero from the divisor. Squares use both endpoint squares
and include zero as the minimum whenever the interval spans zero.
Products and squares round out to multiples of 1/D with D = 2¹²⁸,
using floor below and ceiling above.

For x ≥ 0, k = isqrt(⌊D²x⌋) gives k² ≤ D²x < (k+1)². The root uses
k/D at the lower endpoint and (k+1)/D at the upper endpoint, keeping
k/D there if exact. The parser expands min and max using √(x²) for
absolute value. This needs no guess about the sign of x. The state CFL
maximum uses the maxima of the lower and upper bounds separately.
Induction over the expression trees and then over the frozen steps gives
containment even when repeated variables widen an interval.

Every operand is visited, including divisors under zero multipliers.
Missing bindings, unsupported operations or powers, wrong arities,
possible negative radicands and possible zero divisors stop evaluation.
Strict inequalities need separated bounds, including the location of the
last HLL minimum. Checks use exceptions and remain active under `python -O`.

## Controls and scope

The script checks [−2, 1]² = [0, 4] and brackets √2 by squaring the
endpoints. It checks rejection of `0*(1/x)` and `sqrt(x)` on that same
input interval, a missing variable, a cube, a sine and a malformed sum.
In a separate in-memory control it negates just the second Roe momentum
update. Second depths stay unchanged and the totals still pass. Using
the original trees on this altered input gives third h₁ in
[0.172426507417, 0.172426507418], failing the negative-depth check.

This finite check trusts the spec reader, expression handling, stencil
mapping, interval code and Python's exact arithmetic. It uses no wave
transcription or solver execution. The [shipped claim](../../specs/shallow-water/README.md)
concerns one step from positive depths at state CFL ≤ 1. The third Roe
input here supplies one such failing step reached from a wet start.
The HLL history alone gives no universal guarantee. This prototype adds
no production verdict or Lean proof. The [interface correspondence](SYMBOLIC_LINK.md)
and [adaptive schedule and acceptance argument](ROE_CONTROLLER.md) are
separate work. This replay prescribes the times and establishes nothing
about wave CFL, controller decisions or floating-point behavior.
