# Least successful local Rusanov prefix

[`localLeast`](Least.lean) takes a rational CFL proposal `c` for
[`Paper.localFlux`](../Checker.lean). A prefix of length `B` contains
the [decoded states](../rational-search/Search.lean) at indices below
`B`, counting repetitions and using zero for failed decodes.

* If `c ≤ 1/3`, the result is `none`. By
  [`local_holds_iff`](../rational-gap/Gap.lean), every prefix is safe and
  [`searchQuadratic`](../rational-quadratic/Quadratic.lean) returns `none`
  at every length.
* If `1/3 < c`, `localLeast_spec` gives `some N` with
  `N ≤ localBudget (c - 1/3)`. The search returns a witness accepted by
  `check` exactly at lengths `B ≥ N`.

The tail-recursive scan starts at zero and stops at the first hit.
It keeps the [guaranteed endpoint](../rational-modulus/Modulus.lean)
equal to the current length plus remaining fuel. Each miss raises the
lower bound on all successful lengths by one. At zero fuel the scan
returns the endpoint directly. It builds neither a list of budgets nor
any prefix beyond the first hit.

Success persists because [safety on a longer prefix implies safety on
every shorter one](../rational-refine/Refine.lean), and
[absence of a hit is equivalent to safety](../rational-levels/Levels.lean).
At `c = 1/2`, comparing this threshold with
[`paper_first_prefix_iff`](../rational-first/First.lean) gives both
`N ≤ 12` and `12 ≤ N`. These results concern decoder lengths only.
They give no bound on total runtime or bit complexity and make no claim
about physical mesh refinement.

## Offline replay

Set `LEAN_PATH` to the colon-separated absolute library directories of
the [pinned prebuilt packages](../../../lean/lake-manifest.json).
From the repository root run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-least/replay.py
```

[The replay](replay.py) appends Spacing, Height, First and Least to the
[modulus module](../rational-modulus/replay.py). It checks the complete
ordered output of `lean -j1 -DwarningAsError=true --stdin` against 103
inherited and seven new axiom reports, 19 distinct inherited evaluations
and two new evaluations. The latter return `some 12` at `1/2` and
`none` at `1/3`.
