# A false refutation from rounding local Rusanov operations

At **11, 24, 53 and 113 significant binary digits**, rounding each operation
makes the update decrease on an ordered pair of inputs. The exact update
increases. Rounding just the two exact outputs also preserves that increase.

[OperationRounding.lean](OperationRounding.lean) proves
`NumSpec.Edge.operation_false_refutation` for each of these four precisions.
The claim `s = ⟨Paper.localFlux, 1/4⟩` satisfies real monotonicity by
[local_holds_iff](../rational-gap/Gap.lean), since `1/4 ≤ 1/3`.
On the same witness, `checkRounded p s w = true` and
[the exact checker](../Checker.lean) gives `check s w = false`.

## Inputs and arithmetic

Take `d = 2^(-(p+2))`, `x(k) = −1/4 + k*d`, step `λ = 1/4`,
`u = (1, x(4), 1)` and `v = (1, x(5), 1)`. All inputs including the step
round to themselves. Both checks require the same exact positive step,
box bounds and componentwise order. Only the two update values change.

For nonzero rational `t`, choose the integer `e` with
`2^e ≤ |t| < 2^(e+1)`. The model subtracts the denominator's integer
binary logarithm from that of the numerator magnitude and decrements
the difference if its power of two exceeds the magnitude. With
`h = 2^(e+1−p)`, `RN p t` rounds `t/h` to the nearest integer and
multiplies by `h`. At a half the floor wins if even, otherwise its
successor wins. This also works for negative ties. Zero stays zero.

Write `R` for `RN p`. The recursive evaluator follows the actual
[flux expression](../Checker.lean). It reads states exactly, converts
each literal or scale coefficient once, and leaves absolute value and
maximum exact. Each square uses one product. For interface states
`a, b` the evaluation order is

```
squares = R(R(a*a) + R(b*b))
average = R(R(1/4) * squares)
speed   = max(|a|, |b|)
product = R(speed * R(b − a))
loss    = R(R(1/2) * product)
F(a,b)  = R(average − loss)
```

For `(1, x, 1)`, compute `diff = R(F(x,1) − F(1,x))`, then
`change = R(λ * diff)`, then `R(x − change)`. No operations are fused
or reassociated.

## Where the order reverses

The speed is one. In exact arithmetic the two square terms cancel
between interfaces, giving `H = x + (1 − x)/4`. In the rounded trace
both square sums round to `17/16`. The critical spacing near `5/4`
is `8d`. For the first center, `1 − x(4) = 5/4 − 4d` is halfway.
The index of `5/4` is `5 * 2^(p−3)`, which is even. For the second
center, `1 − x(5) = 5/4 − 5d` is closer to the lower neighbor.
The opposite interface sees the corresponding negative jumps.

| Quantity | u | v |
| --- | --- | --- |
| Exact H | 1/16 + 3d | 1/16 + 15d/4 |
| R applied to exact H | 1/16 + 3d | 1/16 + 4d |
| R(1 − x) | 5/4 | 5/4 − 8d |
| F(x,1) | −23/64 | −23/64 + 4d |
| F(1,x) | 57/64 | 57/64 − 4d |
| diff | −5/4 | −5/4 + 8d |
| change | −5/16 | −5/16 + 2d |
| HRounded | 1/16 + 4d | 1/16 + 3d |

The center increases by `d` while the subtracted change increases by
`2d`. This produces a strict drop of `d`. The output-only comparison
here uses the same significant-digit rounding rule as the operation
trace. The earlier [output checker](../rational-output/Output.lean)
uses a uniform absolute grid with ties upward.

The proofs use `decide +kernel` at the four listed precisions. They
leave other precisions and a general proof of the logarithm calculation
open. The model has unbounded exponents and makes no IEEE conformance,
hardware or file acceptance guarantee. At 113 bits the reduced
denominator of `x(5)` is `2^115`, above the [compact state limit](../rational-compact/Compact.lean).

## Offline replay

From the repository root with the [pinned Lean toolchain](../../../lean/lean-toolchain)
installed, use the commands below. If the package cache is elsewhere,
set `LEAN_PACKAGES` to its absolute directory first.

```sh
LEAN_PACKAGES="${LEAN_PACKAGES:-$PWD/lean/.lake/packages}"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-operation-rounding/replay.py
```

The [driver](replay.py) keeps the [parent replay](../rational-denominator-minimum/replay.py)
once. Python normalizes exact `Fraction` magnitudes by repeated scaling,
checks the binade inequalities and uses `round` on the scaled fraction
at every rounding site. Lean compares exponents and rounded values for
each distinct nonzero operand, both interface fluxes, the difference,
the scaled change, both update paths and both checker results. Separate
controls cover zero, signed halfway cases of both parities and rounding
through the power of two at 2.

The [verifier](../rational-diagnosis/replay.py) runs
`lean -j1 -DwarningAsError=true --stdin` and requires success, byte-exact
stdout and empty stderr. All 14 new declarations including both private
helpers report only `propext`, `Classical.choice` and `Quot.sound`.

| Replay | Axiom reports | Evaluations | Transcript bytes | Transcript SHA-256 |
| --- | --- | --- | --- | --- |
| Parent | 679 | 485 | 71,212 | `125f2962f77598b97ad351118b60cc0f25df843610b70a8a3c227a4cc05d847c` |
| Added stage | 14 | 18 | 1,405 | `c979bab78bff51e17b6f6aa4243e466564a2e082fff751126bb9e0c296b0e477` |
| Combined | 693 | 503 | 72,617 | `b23e0397369c5cb92763563efe91b0184c64d35a5558efdd148f735041b78ab6` |
