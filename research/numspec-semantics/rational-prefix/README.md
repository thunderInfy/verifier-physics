# Bounds for the local Rusanov prefix optimum

For every `B ≥ 36`, [Prefix.lean](Prefix.lean) proves that
`levelOptimum Paper.localFlux (levels B)` returns `some (t, w)` with

```text
U / (3U − 2) ≤ t ≤ D / (3D − 2)
U = (n + 2)(2n + 3)      D = n(2n − 1)
```

Here `n = windowIndex B = Nat.sqrt B / 2 - 1`. The [window lemma](../rational-window/Window.lean)
gives `2 ≤ n` and `(2n + 2)² ≤ B < (2n + 4)²`. Theorems
`local_levelOptimum_window` and `local_levelOptimum_prefix` take the
window hypotheses and the single budget hypothesis respectively.
Their `_real` versions cast the same rational optimum to the reals and
form the bounds in real arithmetic.

* Every [decoded level](../rational-search/Search.lean) has magnitude
  `p/q` with `p ≤ n + 2` and `1 ≤ q ≤ 2n + 3`. The
  [rectangle bound](../rational-rectangle/Rectangle.lean) makes
  `U/(3U − 2)` safe, so the [optimizer specification](../rational-optimum/Optimum.lean)
  gives the lower inequality.
* The prefix contains `[-x, x, y]` for `x = (n − 1)/(2n − 1)` and
  `y = n/(2n + 1)`. Since `x/y = 1 − 1/D`, the
  [three-level optimum](../rational-gap/Gap.lean) is
  `y/(y + 2x) = D/(3D − 2)`. [Refinement](../rational-refine/Refine.lean)
  guarantees a finite optimum at most this large on the full prefix.

For example, budgets 36 through 63 give `14/41 ≤ t ≤ 3/8`.
The proof uses the triple only for an upper bound. The scaled limit
is separate work.

## Offline replay

Set `LEAN_PATH` to the colon-separated absolute library directories of
the [pinned packages](../../../lean/lake-manifest.json). From the repository root run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-prefix/replay.py
```

[The replay](replay.py) checks exactly 104 axiom reports and 16 evaluations.
It retains the [modulus replay](../rational-modulus/replay.py), adds the
[rectangle](../rational-rectangle/replay.py) and
[window](../rational-window/replay.py) dependencies once, and evaluates the triples for
`n = 2` and `n = 3` without enumerating the full prefixes.
All four new reports list exactly `propext`, `Classical.choice` and
`Quot.sound`. Any extra output fails the replay.
