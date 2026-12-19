# A compact midpoint at 105 bits

[outputList105_iff](Output105.lean) proves that for every precision from
1 through 105 and every [decoded proposal](../rational-proposal/Proposal.lean),
some member of the same 105-entry list passes
[checkOutput](../rational-output/Output.lean) iff the real local Rusanov
monotonicity claim fails. The first 104 entries come from
[outputFamily](../rational-output-family/OutputFamily.lean). The last
entry changes the step ratio.

## Setting the midpoint through the step ratio

For a center `z ≥ 1` between two states equal to `−1`, the two
[interface fluxes](../Checker.lean) differ by `z(z + 1)`. The update
at `z = 1` is therefore `1 − 2r`. Choose its target value A and solve
for r.

```text
A = (2^107 + 1)/(3 · 2^107)
r = (1 − A)/2 = (2^108 − 1)/(3 · 2^108)
M = 10^32 − 1
y = M/(M − 1)
u = (−1, 1, −1)       v = (−1, y, −1)
```

The numerator of r before reduction is divisible by three and odd.
Its reduced denominator `2^108` fits 33 digits. The earlier
[104-bit ceiling](../rational-output-family/README.md) requires
`A = x/3` for the first center x. Here `x = 1` and `A ≠ 1/3`.
The midpoint denominator belongs to the exact output, which has no
32-digit state limit.

Writing `δ = y − 1`, the second output is
`B = A + δ(2^(−108) − rδ)`. The kernel checks `1/4 < B < A < 1/2`
and the exact midpoint identity

```text
2^107 A = 54086425609737787797192670096043 = 2j + 1
```

Since j is odd, both [ties upward](../rational-proposal-rounding/ProposalRounding.lean)
and [ties to even](../rational-proposal-ties/ProposalTies.lean) give
indices `j` for B and `j + 1` for A at 105 bits. Both indices become
`2j + 1` at 106 bits. Only the completed outputs are rounded. The
proposal, states, guards and intermediates remain exact.

Both triples satisfy the CFL bounds at `(1 + 1/M)/3`.
[refutation_gap](../rational-refutation/Refutation.lean) puts every
decoded proposal above `1/3` at least that high. Thus the strict index
drop gives a hit for every failing claim. Checker soundness gives the
converse. At 106 bits this witness always returns false.

`outputList105_length`, `outputList105_fields` and `outputList105_binade`
give the length, the [field bounds](../rational-compact/Compact.lean)
and membership of both exact outputs in `[1/4, 1/2)`. Field bounds alone
do not imply prefix acceptance. The result establishes neither minimum
list size nor behavior of a floating-point solver.

## Offline replay

From the repository root with the [pinned toolchain](../../../lean/lean-toolchain)
installed, set the package directory to the absolute path of the prebuilt
packages. For a local build run

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-cache --no-project python3 -B research/numspec-semantics/rational-output-105/replay.py
```

[The driver](replay.py) preserves the [family replay](../rational-output-family/replay.py)
once as the exact source and transcript prefix with 569 reports and
372 evaluations. It checks 585 distinct axiom reports and 382 distinct
evaluations in total. All 16 new reports use only `propext`,
`Classical.choice` and `Quot.sound`. The driver requires exact stdout,
empty stderr and success from `lean -j1 -DwarningAsError=true --stdin`.

The closed arithmetic proofs use `decide +kernel`. Independent Python
`Fraction` controls evaluate both fluxes, both rounding rules and the
verdicts at `1/3`, `heightProposal` and `1/2`. Lean also checks list
positions and verdicts at 1, 53, 104 and 105 bits. These controls supply
no proof premises.
