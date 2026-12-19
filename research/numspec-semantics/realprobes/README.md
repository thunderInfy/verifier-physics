# Eight exact real observations identify the flux

The minimum is **eight** for each of two tasks.

* Distinguish every pair of promised fluxes by their point values.
* Given the values of the local Rusanov flux, certify that every promised
  match admits some strictly positive CFL bound.

We use [`Identify.Promise`](../identify/Identify.lean) throughout. The flux
belongs to `Language.Quadratic` and satisfies F(x,x) = x²/2 for every real x.
The [eight closed cones](../fan/README.md) have rational quadratic
coefficients. Both the observation positions and the answers can be exact
reals. Identification means equality of evaluations everywhere, regardless
of the syntax used to represent a flux.

## Why eight suffice

[`probe`](Upper.lean) chooses one point per sector. For signs i,j ∈ {−1,1},
the diagonal generator is d = (i,j). The axis generator a is (i,0) for
`first = true` and (0,j) for `first = false`. The observation at a + √2 d
has weights x = 1 and y = √2 in the sector formula A x² + B xy + D y².
Hence the answer is

    (A + 2D) + B √2.

One exact real answer can encode two rational numbers. By irrationality of
√2, equal answers force equal B and equal A + 2D (`split_answer`). On
same-sign sectors the promise gives D = 1/2, so those four answers determine
all four axis coefficients. With A known, the other answers determine the
remaining D values. By [normalization](../reconstruct/Normalize.lean) and
table equality, the functions agree globally (`probe_distinguishes`).

## Why fewer fail

[`ambiguity_of_lt_eight`](Lower.lean) chooses one covering sector per
observed point. With fewer than eight points some sector goes unchosen.
Two tables have A = 0 and D = 1/2 throughout. One has B = 0 throughout,
and the other sets B = 1 only in the unchosen sector. Both satisfy the
promise. Their answers agree by the chosen representations, even on shared
rays where xy vanishes. The tables differ, so their compiled functions
differ by [`Fan.eval_compile_iff`](../reconstruct/Samples.lean).

[Minimum.lean](Minimum.lean) gives the following results in `NumSpec.RealProbes`.

* `identification_minimum` and `local_minimum` give the least cardinality
  of a distinguishing set and of a set certifying local positivity.
  `encard_probes` counts eight distinct points in the explicit construction.
* `eight_suffice` and `not_distinguishes` cover sequences indexed by
  `Fin n`, including empty sequences and repetitions. `eight_le_length`
  gives the lower bound for lists.
* `certifiesLocal_iff` combines
  [`Identify.positive_iff_distinguishes`](../identify/Identify.lean) with
  the [sharp local bound of 1/3](../join/Examples.lean).
  For every sequence of fewer than eight observations, `matching_sharp_zero`
  gives a promised flux matching the local answers with sharp radius zero.

## Scope and replay

The [fourteen-query lower bound](../querylower/README.md) requires rational
positions. The probes here use irrational positions. Ordinary floating-point
values do not provide the exact observations used in this proof. There is
no executable real decoder or claim about bit complexity, randomized
procedures, novelty, or unrestricted flux grammars.

From the repository root with prebuilt pinned dependencies, run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/realprobes/replay.py
```

[replay.py](replay.py) uses `lean/.lake/packages/*/.lake/build/lib/lean`
by default. To override it, set `LEAN_PATH` to a path-separated list of
absolute library directories. The pinned Lean runs from `lean/` on a single
module with `-j1` and warnings as errors. The replay checks axiom reports
for every new theorem and permits only `propext`, `Classical.choice`
and `Quot.sound`.
