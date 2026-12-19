# Exact step denominator cutoff for 105 output witnesses

Let `M = 10^32 − 1`. Among fixed lists of at most 105 witnesses that
succeed for every precision ceiling, the smallest possible maximum
reduced step denominator is

```
B = outputDenominatorMinimum = 38(M − 1) + 21
  = 3799999999999999999999999999999945
```

[OutputCoverBelow](../rational-output-wide/OutputWide.lean) requires
`w.lam.den < D` for every member. The first strict cap that permits
a denominator of B is **D = B + 1**, or `3799999999999999999999999999999946`.

[DenominatorMinimum.lean](DenominatorMinimum.lean) proves three results in
`NumSpec.Edge`. The list is fixed before choosing the precision and decoded
proposal. Its disjunction of [output checks](../rational-output/Output.lean)
must succeed exactly for false claims. Repeated positions count separately.

| Theorem | Range | Result |
| --- | --- | --- |
| `output_denominator_cutoff` | Every natural D | One list of length at most 105 works for every ceiling iff B < D |
| `output_denominator_minimum_all` | D ≥ 10^33 | The least length for all ceilings is 105 if B < D and 106 otherwise |
| `output_denominator_minimum` | D ≥ 10^33 and N ≥ 1 | The least length through N is the smaller of N and that simultaneous minimum |

Both triples retain reduced numerator magnitudes and denominators below
`10^32`. The step numerator magnitude stays below `10^33`. All arithmetic
and guards are exact through the completed updates. Only their outputs
use the uniform absolute grid with index `floor(2^(p+1) z + 1/2)` and ties
upward. These results concern fixed lists only. They give no adaptive
lower bound or conclusion about solvers or file acceptance.

## Proof

One [decoded false proposal](../rational-denominator-witness/DenominatorWitness.lean)
suffices for the lower bound. Its value is `heightProposal = M/(3(M − 1))`.
Compact states alone force [unique hits through 105](../rational-output-minimum/OutputMinimum.lean).
Suppose a member also hits at 106 after a hit at some p < 106.
The [reduction](../rational-output-saturation/OutputSaturation.lean)
preserves both index drops in one orientation and gives a positive center
x and ratio r with `x + 1 ≤ M` and `r(x + 1) ≤ heightProposal`.

The [unit bound](../rational-rigid-side/RigidSide.lean) gives `3rx ≤ 1`.
For `3rx < 1`, [integrality](../rational-quantized-step/QuantizedStep.lean)
and the [denominator obstruction](../rational-denominator-obstruction/DenominatorObstruction.lean)
give `r.den ≥ B`, allowing `r.den = B`. If `3rx = 1`, the box forces
`x = M − 1` and the ratio is `r = 1/(3x)`. At that ratio the two indices
coincide at 106 in both orientations.
This argument uses no step numerator bound. For D ≤ B the 106 positive
precisions therefore inject into distinct list positions.

For D > B, append `denominatorWitness` to the first 104 members of
[outputFamily](../rational-output-family/OutputFamily.lean). Its step is
`13/B` in lowest terms and it covers all false decoded claims from 105
onward. For D ≥ 10^33 the [106-position list](../rational-output-all/OutputAll.lean)
and the shorter finite covers transfer by monotonicity. The same state
bound gives the matching lower bounds through 105.

## Offline replay

From the repository root, use the installed [pinned toolchain](../../../lean/lean-toolchain).
Set `LEAN_PACKAGES` to the absolute directory containing the prebuilt packages.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-denominator-minimum/replay.py
```

The [driver](replay.py) keeps the full [decimal replay](../rational-output-wide/replay.py)
once and verifies its [shared prefix](../rational-output-minimum/replay.py)
in both source and transcript. It compares each complete sibling replay
against that prefix plus its own stage before appending just the
[witness](../rational-denominator-witness/replay.py) and
[obstruction](../rational-denominator-obstruction/replay.py) suffixes in order.
The combined parents have 671 axiom reports and 470 evaluations with
70,173 transcript bytes and SHA-256
`4b74e16b7ea9a7f5a92a8ca5f040008ea0002b31b7020c13e3af57ae913d2bad`.

Python `Fraction` controls compute both interface fluxes and the hit
positions for both lists through 108. Lean checks the actual fields at B
and B + 1 and the decoded true claim at 1/3 and false height claim at
104 through 108. The [verifier](../rational-diagnosis/replay.py) runs one
`lean -j1 -DwarningAsError=true --stdin` process and requires success,
byte-exact stdout and empty stderr. Duplicate reports and evaluations
are rejected.

The new stage adds 8 reports and 15 evaluations. The constant uses no
axioms. All seven theorems report only `propext`, `Classical.choice` and
`Quot.sound`. The full replay has 679 reports and 485 evaluations with
71,212 transcript bytes and SHA-256
`125f2962f77598b97ad351118b60cc0f25df843610b70a8a3c227a4cc05d847c`.
