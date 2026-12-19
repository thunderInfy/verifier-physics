# Bounded search for CFL refutations

[Search.lean](Search.lean) extends [one-coordinate completeness](../rational-edge/README.md)
in `NumSpec.Edge`. For any claim `s`, `searchList s xs` tries a strictly
increasing pair and two fixed values from `xs`. Values may repeat across
slots. For each choice it tries changing the left, center and right
coordinates in order. Each candidate uses the ratio `s.bound / m x y`,
where `m` is the largest absolute coordinate of either endpoint.

Nested list searches stop at the first success without building a list of
quadruples. For a list of length N there are at most 3 N⁴ calls to the
[checker](../Checker.lean). Every returned witness passes `check` by `searchList_sound`.
A zero denominator gives ratio zero in Lean, and the checker rejects
nonpositive ratios. By `searchList_iff`, `none` means exactly that no such
edge on these levels passes at the computed ratio. A miss gives no verdict
on the full claim.

`search s B` uses `levels B`, decoding natural numbers below B as rationals
and replacing failed decodes with zero. Budget zero gives the empty list.
By `search_sound`, each returned witness passes `check`. If the claim is
false, `edge_complete` supplies an accepted edge. Every budget above the
four state codes contains all four values, so `search_eventually` guarantees
success at every such budget. Thus `search_complete` proves that a claim is
false exactly when some budget succeeds. This gives no efficiency guarantee
or stopping rule for true claims.

## Offline replay

From the repository root, set `LEAN_PATH` to the absolute library directories
of the [pinned](../../../lean/lean-toolchain) prebuilt packages, separated
by colons. Run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-search/replay.py
```

[replay.py](replay.py) runs `lean -j1 -DwarningAsError=true --stdin` and
requires the eight inherited axiom reports followed by the five search
reports in order, each listing only `propext`, `Classical.choice` and
`Quot.sound`. Kernel examples cover zero budget and nonpositive bounds.
At budget four the search finds a refutation for `F(p,q) = −p` and misses
for `F(p,q) = 0`, both at bound one. The examples also recheck witnesses
for `Paper.spec` on `[-2/5, 2/5, 1/2]` and for `F(p,q) = q` on `[1, 0]`.
