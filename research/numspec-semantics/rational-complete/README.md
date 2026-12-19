# Rational counterexamples for every flux expression

[Complete.lean](Complete.lean) proves two results for the unchanged
[checker](../Checker.lean), with no extra assumptions on `Flux` or the bound.

* `NumSpec.fixed_ratio_witness` preserves a given positive rational ratio.
  Each real coordinate is approximated by rationals between zero and that
  coordinate, so even boundary points stay in the box. Equal coordinates
  share a sequence. Strict comparisons and the strict drop in `H` persist
  for all sufficiently late terms by convergence.
* `NumSpec.check_complete` proves `(¬ s.holds) ↔ ∃ w : Witness, check s w = true`.
  Approaching a positive real ratio from below keeps the states in the box
  and eventually preserves the drop. The fixed-ratio result then applies.
  The converse uses `NumSpec.sound`.

Every false claim has a finite refutation. This gives no finite stopping
rule for a search when the claim is true.

## Offline replay

From the repository root, set `LEAN_PATH` to the absolute library directories
of the pinned prebuilt packages, separated by colons. Run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-complete/replay.py
```

[replay.py](replay.py) adds `Mathlib.Topology.Instances.Real.Lemmas` at the
top of the module and appends the proof to `Checker.lean`. It runs
`lean -j1 -DwarningAsError=true --stdin` and requires exactly the three
original axiom reports followed by the two above, each listing only
`propext`, `Classical.choice` and `Quot.sound`.
