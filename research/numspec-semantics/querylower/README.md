# Fourteen rational queries are necessary

The oracle returns one exact rational flux value at a chosen pair of rational
states. We promise that the flux belongs to
[`Language.Quadratic`](../language/Grammar.lean) and satisfies
`F(x,x) = x²/2` for every real x. The decision problem asks whether there is
a real `c > 0` such that [`MonotoneUnderCFL F c`](../Checker.lean) holds.

## What Lean proves

In `NumSpec.QueryLower`, [`indistinguishable`](Lower.lean) takes any
`n < 14` and any `S : Fin n → ℚ × ℚ`. It produces a single promised flux g
agreeing with `Paper.localFlux` at every query in S. For **every** real
`c > 0` and **every** real `λ > 0` there are ordered triples u ≤ v, both
in the input box `λ |state| ≤ c`, for which `H g λ v < H g λ u`.
Only the two input triples are constrained. Repetitions and the empty
transcript are allowed.

The corollary [`positive_transcript`](Lower.lean) applies to any promised
flux f. If all promised fluxes matching f on S admit some positive CFL
(possibly different for each flux), then `14 ≤ n`.

## Why this covers adaptive queries

Run a deterministic value-query procedure on `Paper.localFlux`. By the
separate sharp CFL result for that flux, the answer is yes (bound 1/3).
Suppose the procedure stops after n < 14 queries and let S list them in
order. Run it again on g from `indistinguishable`. Starting from the empty
history, identical answers through each prefix force the same next query
or stop decision. The theorem supplies the identical answer at that next
query. Thus the procedure stops with the same output on g, where the
answer is no. A correct procedure therefore needs at least fourteen
queries even on this particular run. Sharp CFL discovery that distinguishes
a positive bound from no positive bound inherits the lower bound.

This transcript argument uses only deterministic access to rational point
values. The sharp local result and a matching upper bound are separate
from this replay.

## Proof

1. [Kernel.lean](Kernel.lean) uses the 16 rational coordinates of a
   [fan table](../fan/README.md). Each point evaluation is linear in the
   coordinates because one cone and one pair of weights work for all
   tables at that point. The queries together with (1,1) and (−1,−1)
   give at most n + 2 < 16 independent constraints. A nonzero vector in
   the kernel compiles to a flux h nonzero at some rational (p,q), by
   [exact recovery](../reconstruct/Samples.lean).
2. [Reversal.lean](Reversal.lean) uses `Resolved.diagonal` on both signs
   to get h(x,x) = 0 for all real x. In particular p ≠ q. For any promised
   baseline f choose the rational coefficient
   `k = (q − p − (f(p,q) − f(q,q))) / h(p,q)`. Then g = f + k h preserves
   the promise and all answers, yet g(p,q) − g(q,q) = q − p. Ordering
   p and q gives a < b with g(b,z) < g(a,z) at z = q.
3. [Lower.lean](Lower.lean) proves degree-two homogeneity for nonnegative
   scaling of every resolved flux. Set `s = c / (λ (1 + |a| + |b| + |z|))`.
   The triples (sa,sz,0) and (sb,sz,0) fit the box. The center and outgoing
   flux agree, so the update difference in that order is
   `λ s² (g(a,z) − g(b,z)) > 0`.

## Focused replay

From the repository root with the pinned dependencies already built, run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/querylower/replay.py
```

The default libraries are `lean/.lake/packages/*/.lake/build/lib/lean`.
To override them, set `LEAN_PATH` to a path-separated list of absolute
library directories. The replay feeds one concatenated module to the
pinned Lean from `lean/` with `-j1` and warnings as errors. It checks
axiom reports against `propext`, `Classical.choice` and `Quot.sound`.
