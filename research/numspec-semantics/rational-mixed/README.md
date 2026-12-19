# Randomized mixed queries cannot certify unit CFL with a uniform gap

[Mixed.lean](Mixed.lean) fixes the [Burgers fluxes](../rational-burgers-history/README.md)
`F` and `bad n = G_{n+1}` before choosing a policy. Both give `x²/2` on
the diagonal and scale by `t²` for every `t ≥ 0`. For real `c`, CFL order
preservation holds exactly when `c ≤ 1` for `F` and `c ≤ 0` for each `bad n`.

At each step a [policy](../adaptive/Protocol.lean) can use the full history
to choose either an exact flux value at any real pair or the
[prefix optimum](../rational-history/History.lean) at any natural index
`B`. This returns `some r` for a finite rational optimum and `none` for
an unbounded one. Indices may jump or repeat.

The added product vanishes unless `q > 0` and `(n+1)q < p`. For each real
probe with positive `q`, eventually `n+1` exceeds `p/q`. For a prefix,
apply the same argument to every pair in [levels B](../rational-search/Search.lean).
Taking the maximum cutoff along a finite run on `F` preserves every answer,
query and output on all later `bad n` (`replay_tail`).

## Acceptance

Fix one seed measure μ and one policy per seed. Write Eₙ for the seeds
whose run on `bad n` returns true in finitely many steps. Other seeds may
reject or diverge. Each accepting seed on `F` belongs to some intersection
⋂ₙ≥N Eₙ. These sets increase with N. If μ(Eₙ) ≤ α for all n ≥ M, each
intersection lies in Eₘ for m = max(N, M). Continuity from below bounds
the measure of their union by α (`acceptance_le_tail`). The cutoff can
depend on the seed.

Thus no strict gap α < β allows acceptance at least β on `F` and at most
α on all `bad n`, even just on a tail. The proof uses outer measure on
arbitrary sets. For probabilities take a probability measure and measurable
acceptance events.

This obstruction persists in every uniform neighborhood of `F` on
`|p|, |q| ≤ 1`. Wherever the product is positive, `q < 1/(n+1)` and
`p − (n+1)q ≤ 1`. Hence `uniform_error` bounds the nonnegative difference
by `1/(n+1)` throughout the square. For any ε > 0 and any α strictly below
the acceptance measure on `F`, `nearby_counterexample` gives arbitrarily
large n with error below ε everywhere on the square and acceptance above α.

The [random-order result](../random-order/README.md) concerns Boolean
comparisons at CFL one half on checked proposals. Here the positive input
is specifically `F`. The result makes no claim about arbitrary valid fluxes,
checked files or policies with access to syntax or optimum witnesses.

## Offline replay

Set `LEAN_PATH` to the colon-separated absolute library directories of the
[pinned](../../../lean/lean-toolchain) prebuilt packages. From the repository root run

```sh
uv run --offline --no-project --no-cache --no-python-downloads python3 -B research/numspec-semantics/rational-mixed/replay.py
```

The [driver](replay.py) checks 97 inherited reports, both axiom-free
protocol reports, 14 mixed declarations and 16 evaluations in order.
