# Quantitative squeeze for the scaled CFL error

[Squeeze.lean](Squeeze.lean) assumes natural numbers `n ≥ 2` and `B` with
`(2n + 2)² ≤ B < (2n + 4)²`. In real arithmetic let `D = n(2n − 1)` and
`U = (n + 2)(2n + 3)`. Assume a real `t` satisfies
`U/(3U − 2) ≤ t ≤ D/(3D − 2)`. These are scalar hypotheses.
The proof makes no claim that an optimizer satisfies them.

For `E = B(t − 1/3)`, `NumSpec.Edge.scaled_cutoff_squeeze` proves
`1/4 < E < 3` and `|E − 4/9| < 5/n`. Subtracting `1/3` from each cutoff
and applying the square bounds gives

```text
2(2n + 2)²/(9U − 6) ≤ E ≤ 2(2n + 4)²/(9D − 6).
```

After clearing positive denominators, all four comparisons follow from
`n ≥ 2` and `(n − 2)² ≥ 0`.

For real `ε > 0` and natural `m ≥ 2` with `5 < εm`,
`NumSpec.Edge.scaled_cutoff_epsilon` additionally assumes `(2m + 2)² ≤ B`.
The strict upper bound on `B` forces `m ≤ n`, so `|E − 4/9| < 5/n < ε`.

## Offline replay

Set `LEAN_PATH` to the colon-separated absolute library directories of the
[pinned](../../../lean/lean-toolchain) prebuilt packages. From the repository root run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-squeeze/replay.py
```

[replay.py](replay.py) checks this fragment alone with warnings as errors.
It requires exactly two axiom reports in order, each listing only
`propext`, `Classical.choice` and `Quot.sound`.
