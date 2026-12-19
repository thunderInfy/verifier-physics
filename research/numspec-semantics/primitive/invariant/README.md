# Infinite prefix and suffix bounds from file bytes

[NumSpec.Primitive.Invariant.sound](Invariant.lean) starts with
`Decision.run bytes = some (radius, z, b)`. It gives the pipeline result and
`Pipeline.Spec` for the same certificate and decoded tree. The certificate
has positive radius `radius`, and the decoded real flux satisfies
`F (−1) 1 = z`.

For each real `0 < c ≤ radius` and `λ > 0`, consider all summable rows
`u` on ℤ with `λ |u j| ≤ c` at every site. The [prefix and suffix](../cumulative/Cumulative.lean)
at site `k` sum over `j ≤ k` and `j ≥ k`, respectively.

* `Guarantees.invariant` characterizes a true bit by equality of the sets
  of real prefix lower bounds and suffix upper bounds with their initial
  sets at every finite iterate. `Guarantees.step` gives the equivalent
  one-step test using only prefix lower bounds. Neither needs attained extrema.
* For either bit, `evolution` gives [Prefix.Evolution](../prefix/Prefix.lean)
  at every iterate, including summability and conserved mass.
  `persists` keeps every old prefix lower bound.
* For a false bit, `failure` gives a zero-mass row with values
  `−R, −R, R, R` at sites `−1, 0, 1, 2` and zero elsewhere, where `R = c/λ`.
  One step gains the prefix lower bound `B = min(−λ R² z, R/2) − 2R`
  and suffix upper bound `−B`.

## Worked files

For `Decision.localBytes`, `rusanov` uses `c = 1/3`, `λ = 1` and
`z = −1/2`. The initial prefix at 0 is `−2/3` and the suffix at 1 is
`2/3`. The new bounds are `B = min(1/18, 1/6) − 2/3 = −11/18`
and `−B = 11/18`. For `Decision.endpointBytes`, `endpoint` proves
invariance for every `0 < c ≤ 1/2` and `λ > 0`.

## Offline replay

From the repository root with the pinned toolchain and prebuilt packages
in `lean/.lake/packages` or absolute library directories in `LEAN_PATH`, run

```sh
uv run --offline --no-project --no-cache python -B research/numspec-semantics/primitive/invariant/replay.py
```

The [driver](replay.py) reads `papers/sclit-2027/local.json` and Lean
checks that the supplied byte list equals `Decision.localBytes`. One
serial process checks the proofs with warnings as errors. The driver
checks the displayed decisions, report names, counts, uniqueness and
the axiom allowlist (`propext`, `Classical.choice`, `Quot.sound`).
File I/O, source assembly and display are outside the proof.
