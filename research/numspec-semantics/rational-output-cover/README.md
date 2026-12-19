# Counting witnesses for final output comparisons

[checkOutput_cover_length](OutputCover.lean) proves `N ≤ ws.length` for any
claim `s`, list `ws` of witnesses and natural number `N` under two hypotheses.

- For every `w ∈ ws` with [check](../Checker.lean) returning true, the
  exact outputs `a = H s.flux w.lam w.u` and `b = H s.flux w.lam w.v`
  satisfy `2^(N+2) * (a - b) < 1`.
- For each precision `1 ≤ p ≤ N`, some `w ∈ ws` satisfies
  [checkOutput](../rational-output/Output.lean) `p s w = true`.

The bound counts list positions and allows duplicate witnesses. It includes
the empty precision range at `N = 0`. The gap is a hypothesis. This proof
does not derive a physical drop estimate or require a particular flux,
compact encoding, sign or binade.

## Why one witness can cover at most one precision

The [index](../rational-proposal-rounding/ProposalRounding.lean) is
`floor(2^(p+1) * z + 1/2)`. By
[proposalIndex_lt_iff_boundary](../rational-output-comparison/OutputComparison.lean),
`proposalIndex p b < proposalIndex p a` means that the interval
`(2^(p+2) * b, 2^(p+2) * a]` contains an odd integer. Ties round upward,
so the left endpoint is excluded and the right endpoint is included.

Suppose two precisions `p < q ≤ N` separate the indices. Multiplying the
first boundary by `2^(q-p)` gives an even integer in the interval at
precision `q`. The second boundary is odd there. They differ by at least
one, so the open left endpoint forces `2^(q+2) * (a - b) > 1`.
A strict comparison implies `b < a` by monotonicity. Increasing the scale
to `2^(N+2)` therefore contradicts the gap hypothesis.

[proposalIndex_lt_unique](OutputCover.lean) gives `p = q` for any two
successful comparisons through `N`, including precision zero.
`checkOutput_unique` specializes this to the two outputs of one witness.
For the list theorem choose a successful position in `Fin ws.length` for
each `i : Fin N` at precision `i.val + 1`. If two positions coincide,
`checkOutput_implies_check` supplies the guard for the gap hypothesis.
Uniqueness gives equal precisions and hence equal inputs. This injection
proves the length bound without deciding equality of witnesses.

## Offline replay and trust

Use the [pinned Lean toolchain](../../../lean/lean-toolchain) and an absolute
path to prebuilt packages. From the repository root with local packages run

```sh
LEAN_PACKAGES="$PWD/lean/.lake/packages"
export LEAN_PATH="$(printf '%s\n' "$LEAN_PACKAGES"/*/.lake/build/lib/lean | paste -sd: -)"
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-output-cover/replay.py
```

The [driver](replay.py) calls the [family replay](../rational-output-family/replay.py)
once and appends to both its module and expected transcript. It checks the
prefix inventory of 569 axiom reports and 372 evaluations and the combined
inventory of 573 reports and 380 evaluations, rejecting duplicates. All
three public theorems and the private separation lemma report only
`propext`, `Classical.choice` and `Quot.sound`. The driver requires
`lean -j1 -DwarningAsError=true --stdin` to exit successfully with exact
stdout and empty stderr.

Independent Python `Fraction` controls compute both interface fluxes for
each triple, check the guards and compare rounded indices for `p = 0…4`.
Lean checks the two exact outputs, physical verdict, gap test and list of
successful precisions for each case. Five short intervals hit once each,
one per precision. Two more have no hits, one with positive outputs and
one with negative outputs. For the wider interval `(1/16, 3/32]` the
scaled width is two and both 3 and 4 succeed. These controls supply no
proof premises.
