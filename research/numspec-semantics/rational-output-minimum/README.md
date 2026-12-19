# Exactly N fixed witnesses for precisions 1 through N

For every `1 ≤ N ≤ 105`, [output_minimum](OutputMinimum.lean) proves in
`NumSpec.Edge` that the least length of a `List Witness` satisfying
`CompactOutputCover N` is **N**. In particular, `output_minimum_105`
gives the exact minimum of 105.

Choose the list once, before both precision and input. Each witness has
two [compact triples](../rational-compact/Compact.lean) with reduced numerator
magnitudes and denominators below `10^32`. Both fields of the step ratio
obey the same bounds with `10^33`. For every `1 ≤ p ≤ N` and every
[decoded proposal](../rational-proposal/Proposal.lean) with value c, the
disjunction of [checkOutput](../rational-output/Output.lean) over the list
must be true exactly when the real local Rusanov monotonicity claim fails.

All arithmetic and guards are exact until each completed update is rounded
on the [uniform grid](../rational-proposal-rounding/ProposalRounding.lean)
with index `floor(2^(p+1) z + 1/2)` and ties upward. Before rounding,
[one fixed witness](../rational-fixed-witness/FixedWitness.lean) suffices.
The length bound applies only to the fixed disjunction. It leaves programs
free to generate witnesses by precision or test the [exact threshold](../rational-gap/Gap.lean)
directly. It makes no claim about solvers, file acceptance or command lines.

## Why every precision needs its own position

Take the single false decoded [heightProposal](../rational-probe-height/ProbeHeight.lean)
`c = M/(3(M − 1))` with `M = 10^32 − 1`. A rounded hit implies an exact
hit. Write `D = H(u) − H(v) > 0` for its drop at step ratio r. Compact
states force `r M > 1/3`, since otherwise the same witness would refute
the true claim at `1/3`. The [sharp drop bound](../rational-drop-envelope/DropEnvelope.lean)
`8 r D ≤ (3c − 1)²` then gives `D < 3M/(8(M − 1)²) < 2^(−107)`.
Hence `2^(N+2) D < 1` because `N + 2 ≤ 107`.

A hit at p puts an [odd integer](../rational-output-comparison/OutputComparison.lean)
in `(2^(p+2) H(v), 2^(p+2) H(u)]`. At a finer precision q that boundary
scales to an even integer. Another hit would put an odd integer in the
same interval at q, forcing width greater than one. Thus a witness hits
at most once through 105. The [counting lemma](../rational-output-cover/OutputCover.lean)
injects precisions into list positions. Even with duplicates, compact
states alone suffice for this lower bound, with no ratio field limit,
binade, midpoint assumption or prescribed triples.

Below 105, take `(List.range' 1 N).map outputFamily`. The member indexed
by p detects every false decoded claim there, and soundness excludes false
positives. At 105 use [outputList105](../rational-output-105/Output105.lean)
directly. The [104-bit ceiling](../rational-output-family/OutputFamily.lean)
requires the first output to be a midpoint of the form `x/3` for compact
center x. The last witness instead uses `x = 1` and adjusts r so that
`1 − 2r ≠ 1/3` is a 105-bit midpoint.

## Offline replay

From the repository root with the [pinned toolchain](../../../lean/lean-toolchain)
installed, set the absolute prebuilt package directory as appropriate.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --offline --no-project --no-cache python3 -B research/numspec-semantics/rational-output-minimum/replay.py
```

The [driver](replay.py) checks each parent module and transcript against
the [shared prefix](../rational-output-family/replay.py) plus its exact
stage. Keeping that prefix once gives 595 reports and 400 evaluations.
The final inventory rejects duplicates and requires 601 axiom reports
and 404 evaluations. All six new declarations including the private helper
use only `propext`, `Classical.choice` and `Quot.sound`. The verifier requires
successful `lean -j1 -DwarningAsError=true --stdin`, exact stdout and empty stderr.

Independent Python `Fraction` calculations evaluate both interface fluxes
and check all 105 × 105 comparisons at the height proposal. Every row and
column hits only on the diagonal. Lean samples true and false decoded claims.
Removing member 53 loses the hit at 53 and preserves the hit at 54.
These checks supply no proof premises.
