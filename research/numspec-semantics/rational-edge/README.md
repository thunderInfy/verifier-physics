# One-coordinate CFL refutations

[Edge.lean](Edge.lean) extends [rational completeness](../rational-complete/Complete.lean)
for the unchanged [checker](../Checker.lean). All new declarations live in
`NumSpec.Edge`.

Given an accepted witness, `compress` walks from `(a,b,d)` to `(A,B,D)`
through `(A,b,d)` and `(A,B,d)`. Each coordinate comes from an original
endpoint, so the path stays in the box. At the input ratio the first strict
drop in `H` wins. If neither of the first two steps drops, the last must.
A drop rules out equal endpoints, so the changed coordinate strictly
increases (`OneCoord`) and the largest absolute coordinate `m` is positive.

For these endpoints `boxes_iff` gives the largest admissible ratio
`s.bound / m`. The change in `H` is `Δcenter − λ K`, where `K` is the
change in the outgoing minus incoming flux. Since `Δcenter ≥ 0` and the
change in `H` is negative at a positive ratio, `K > 0`. Raising the ratio
preserves the drop. `compress_spec` proves acceptance, the coordinate
condition, nondecrease of the ratio, positivity of `m` and the exact formula.

By `edge_complete`, a claim is false exactly when such an accepted edge
exists. A coordinate tag and four rational state values suffice. Two
values fix the unchanged coordinates and two give the increasing pair.
Values may repeat across slots. The ratio follows from the states and the
claim. No extra assumptions on the bound or flux are needed.

## Offline replay

From the repository root, set `LEAN_PATH` to the absolute library directories
of the pinned prebuilt packages, separated by colons. Run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-edge/replay.py
```

[replay.py](replay.py) appends the proof and four kernel examples to the
inherited module. It runs `lean -j1 -DwarningAsError=true --stdin` and
requires the five inherited axiom reports followed by `boxes_iff`,
`compress_spec` and `edge_complete`, each listing only `propext`,
`Classical.choice` and `Quot.sound`.
