# Exact CFL cutoff for a rational candidate

[Cutoff.lean](Cutoff.lean) fixes the flux and the two endpoint triples.
It ignores the ratio stored in the witness. For a proposed bound `c`,
[`candidate`](../rational-search/Search.lean) recomputes the ratio as
`c / m`, where [`m`](../rational-edge/Edge.lean) is the largest absolute
coordinate of either endpoint.

Write `d` for the increase in the center coordinate and `k` for the
increase in flux imbalance. When the endpoints are ordered and both
`m` and `k` are positive, the strict drop condition becomes `d * m < c * k`.
Then `cutoff` returns `some (d * m / k)`. In all other cases it returns
`none`. By `cutoff_nonneg` and `cutoff_iff`, every returned cutoff is
nonnegative and the [checker](../Checker.lean) accepts the recomputed
candidate exactly for bounds strictly above it. With `none`, no bound works.

For `Paper.witness` the cutoff is `5/13`. At that bound the updates tie.
At `2/5` the candidate passes with ratio `4/5`, while the original witness
with ratio `1` fails the box constraint.

The [scores](../rational-scores/Scores.lean) depend on the flux and levels
alone. Hence `shortlist_rebind` recovers the [shortlist](../rational-shortlist/Shortlist.lean)
at any bound by recomputing each candidate from the list at bound `1`.
This preserves order and duplicates for arbitrary endpoints and input lists.

## Offline replay

Set `LEAN_PATH` to the colon-separated absolute library directories of the
[pinned](../../../lean/lean-toolchain) prebuilt packages. From the repository root run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-cutoff/replay.py
```

[replay.py](replay.py) appends the fragment to the
[quadratic search module](../rational-quadratic/README.md) and checks
the 35 inherited axiom reports followed by four new reports in order.
