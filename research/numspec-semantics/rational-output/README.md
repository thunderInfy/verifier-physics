# The fixed local Rusanov witness needs 264 output bits

For the [297-byte witness](../rational-fixed-witness/fixed.json),
[`fixedWitness_output_correct_iff`](Output.lean) proves that the rounded
check is correct for every [decoded proposal](../rational-proposal/Proposal.lean)
if and only if `p ≥ 264`. Correctness means the check returns `true` exactly
when the real monotonicity claim is false.

`checkOutput` keeps the proposal, states, step ratio, guards and both
updates exact. Only the final comparison changes. Round each output once
to the nearest multiple of `2^(-(p+1))`, breaking ties upward. Both outputs
lie in `[1/4, 1/2)`, where this spacing gives `p` binary significant bits
including the leading bit for `p ≥ 1`. Monotonicity of
[`proposalIndex`](../rational-proposal-rounding/ProposalRounding.lean)
makes any strict rounded drop a strict exact drop. Thus for any claim and
witness, a positive result implies the [exact check](../Checker.lean)
succeeds and the real claim fails.

## Why the threshold is exact

Write `a` and `b` for the updates of the fixed triples `u` and `v`.
The kernel checks `m < 2^265 b < 2^265 a < m + 1` for a specific
integer `m`. For `p ≤ 263`, a strict drop to a lower index would put a rounding
boundary between the outputs. At scale `2^265` this boundary would be the
integer `(2j − 1) 2^(263−p)` for the index `j` of `a`, which is impossible.
At 264 bits the indices differ by one. From 265 bits onward the gap exceeds
one grid step because `2^266 (a − b) > 1`.

By [`fixedWitness_check_iff`](../rational-fixed-witness/FixedWitness.lean),
the exact check succeeds precisely on false decoded claims. The rounded
check therefore succeeds exactly when `p ≥ 264` and the claim is false.
The decoded false claim at `1/2` proves necessity.

This threshold concerns only this witness and final output rounding.
It gives no solver lower bound or guarantee for rounding intermediate
operations. The CLI and [certificate policy](../rational-fixed-witness/README.md)
are unchanged.

## Offline replay

From the repository root with the [pinned toolchain](../../../lean/lean-toolchain)
and prebuilt packages, run the following. Adjust `LEAN_PACKAGES` to the
absolute package directory if needed.

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-output/replay.py
```

The [driver](replay.py) extends the [parent replay](../rational-canonical-precision/replay.py)
once. It requires 540 distinct axiom reports and 325 distinct evaluations
in order, exact stdout, empty stderr and exit zero from
`lean -j1 -DwarningAsError=true --stdin`. All eight new reports list only
`propext`, `Classical.choice` and `Quot.sound`.

Independent Python `Fraction` controls read the file and compute both
updates directly from the flux.
They check both outputs, indices, comparisons and verdicts for the true
claim at `1/3` and false claim at `1/2` at 53, 113, 263, 264 and 265 bits.
The controls supply no proof premises.
