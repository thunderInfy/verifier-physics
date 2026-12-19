# Quadratic candidate bound for rational CFL search

[Quadratic.lean](Quadratic.lean) defines `NumSpec.Edge.searchQuadratic s xs`.
For a list of length **n**, the search has at most **3n(n − 1)** candidates.
The bound counts repeated entries and uses natural subtraction, so the
empty list and a singleton both give zero.

## Recovering the local Rusanov witness

Start with [`Paper.spec`](../Checker.lean), the local Rusanov claim at
c = 1/2. `searchQuadratic Paper.spec [-2/5, 2/5]` returns `none`.
Adding `1/2` gives two adjacent steps, −2/5 → 2/5 and 2/5 → 1/2.
Each step has three entries for each of the left, center and right slots,
so the two shortlists contain **18 entries** before early stopping.

For the center step 2/5 → 1/2, the first pair from
[`bestPairs`](../rational-pairs/Pairs.lean) maximizes the left and right
[scores](../rational-scores/Scores.lean) independently over all three levels.
Both peak at −2/5. Fixing both neighbors there gives
`u = (−2/5, 2/5, −2/5)` and `v = (−2/5, 1/2, −2/5)`.

The bound c limits λ|x| for each coordinate x. The largest magnitude m
across both triples is 1/2, so [`candidate`](../rational-search/Search.lean)
uses the largest allowed ratio λ = c/m = (1/2)/(1/2) = 1.
Both triples lie in the box and u ≤ v, yet H(v) = 1/20 < 2/25 = H(u).
Thus `check` accepts and `searchQuadratic Paper.spec [-2/5, 2/5, 1/2]`
returns `some Paper.witness`.

For this pair, H(v) − H(u) = 1/10 − 13λ/100 vanishes at λ = 10/13.
The admissible ratio λ = 2c gives a strict drop for every rational
c > 5/13. Recompute λ = c/m for any [optimizer](../rational-optimum/README.md)
witness. Its stored ratio uses bound 1.

## Why sort twice?

- **Numeric order** puts consecutive levels next to each other. The
  [adjacent-level proof](../rational-adjacent/README.md) shows that a drop
  between any two levels forces a drop on a strict consecutive step.
  Zipping the sorted list with its tail gives those steps after skipping ties.
- **Nonincreasing absolute value** lets each suffix restrict the magnitudes
  of both fixed neighbors. The [shortlist proof](../rational-shortlist/README.md)
  uses this order to preserve a hit while trying only three candidates
  per level for a given step. Numeric order alone would allow a suffix to
  include neighbors of larger magnitude.

The search computes both orders once. For each strict step it builds one
shortlist using the same magnitude order. Nested `findSome?` calls stop
at the first witness accepted by [`check`](../Checker.lean). The search
never concatenates the shortlists across steps.

## Guarantees

`searchQuadratic_sound` proves every returned witness passes the checker.
By `searchQuadratic_iff`, a hit exists exactly when
[`searchList`](../rational-search/Search.lean) finds one on the same input.
The proof applies `shortlist_iff` on each strict step, uses preservation
of membership under sorting, then relies on `searchAdjacent_iff`.
The two searches may return different first witnesses.

`searchQuadratic_eventually` guarantees a hit on `levels B` for every
sufficiently large B when the claim is false. A checked witness refutes
the claim.

For any `Claim` s, `searchQuadratic s xs = none` is equivalent to
[`HoldsOn s xs`](../rational-levels/README.md). At every positive real
step ratio λ, H(u) ≤ H(v) for all componentwise ordered triples u ≤ v
from `xs³` with λ|x| ≤ `s.bound` for all six coordinates. This alone
does not prove the claim on all real states.

`searchQuadratic_bound` sums the lengths of the shortlists over all strict
steps, including those skipped after a hit. There are at most n − 1 steps,
and `shortlist_length` gives exactly 3n entries for each. This candidate
count excludes sorting costs and the bit complexity of rational arithmetic.
It gives no stack bound. No runtime measurements are reported.

## Offline replay

From the repository root, set `LEAN_PATH` to the colon-separated absolute
library directories of the [pinned](../../../lean/lean-toolchain) prebuilt
packages and run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-quadratic/replay.py
```

[replay.py](replay.py) runs `lean -j1 -DwarningAsError=true --stdin` and
requires exactly 35 ordered axiom reports. These comprise 13 shared reports,
five for pairs, six for scores, three for the shortlist, three for adjacent
levels and five for this search. Only `propext`, `Classical.choice` and
`Quot.sound` occur. The first two pair reports use no axioms and the
third uses only `propext`.

The kernel examples check a hit for `Paper.spec` on `[1/2, 2/5, -2/5, 2/5]`,
a miss on `[-2/5, 2/5]`, a zero bound and empty input. As in
[Adjacent.lean](../rational-adjacent/Adjacent.lean), the examples rewrite
the numeric merge sort to insertion sort for kernel reduction. Opposite
signs can tie in magnitude, so the examples prove directly that their
inputs already have nonincreasing absolute value.
