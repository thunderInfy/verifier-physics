# Rusanov CFL pilot

`Goals.lean` freezes the original target bytes in a noncomputable section
and appends the supplied propositions. It imports only Mathlib's real
number basics. Keep this file fixed for independent proofs.

`Direct.lean` proves the three propositions for this known case using the
supplied strategy and Mathlib. It splits the flux comparison at the fixed
state and bounds the center increment by cancellation and the Lipschitz
bound on the speed. For every positive λ and c > 1/3, the proof of
`sharp` uses a family with centers (3c + 1)/(6λ) and c/λ. The separate
`pair` proof evaluates the prescribed centers 2/5 and 1/2 at λ = 1 exactly.

## Offline replay

From `lean/`, with the pinned toolchain installed in Elan and `LEAN_PATH`
containing the compiled Mathlib and dependency directories, run

```sh
sh ../research/rusanov-pilot/replay.sh
```

The script checks the toolchain pin and both source hashes, compiles the
frozen goals in a temporary directory, then checks the exact theorem types
and axiom reports. It runs Lean directly and removes the temporary files.
