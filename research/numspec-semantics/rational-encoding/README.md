# Heights in the rational search prefix

[Encoding.lean](Encoding.lean) relates [`levels B`](../rational-search/Search.lean)
to fractions with bounded numerator and denominator. For a rational `a`,
the bound at height `H` means `|a| = p / q` for naturals `p ≤ H` and
`1 ≤ q ≤ H`.

* `mem_levels_of_height` puts every such `a` in `levels B` when
  `(2 * H + 1)² ≤ B`. The fraction may be unreduced. For example,
  `|-1/2| = 2/4` suffices at height four and budget 81.
* `height_of_mem_levels` gives the bound for every entry when `1 ≤ H`
  and `B ≤ (H + 1)²`. In particular, height two covers all of `levels 9`.

The rational encoding in [pinned Mathlib](../../../lean/lake-manifest.json)
pairs an integer code for the reduced numerator with the positive denominator.
The integer code lies between the numerator's absolute value and twice that
value. Re-encoding a successful decode recovers the original index. Thus
`mem_levels_iff_encode_lt` gives `a ∈ levels B ↔ Encodable.encode a < B` for nonzero `a`.
A failed decode contributes zero, represented by `0/1`. In particular,
`levels 1` already contains zero even though its code is 1. These bounds
concern only this enumeration and give no search rate.

## Offline replay

From the repository root, set `LEAN_PATH` to the absolute library directories
of the pinned prebuilt packages, separated by colons. Run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-encoding/replay.py
```

[replay.py](replay.py) checks the 13 inherited axiom reports followed by the
three new reports. Each must list exactly `propext`, `Classical.choice` and
`Quot.sound`, with no extra output. Kernel examples check the
failed decode at index zero and the resulting `levels 1`. They check the codes
of `[0, -1, 1, -1/2, 1/2, -2, 2]` against `[1, 3, 7, 5, 8, 13, 21]` and
`levels 9` against `[0, 0, 0, -1, 0, -1/2, 0, 1, 1/2]`.
