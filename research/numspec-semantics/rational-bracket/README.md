# Square bounds for the first local Rusanov refutation

For every rational `c > 1/3`, [`localLeast_bracket`](Bracket.lean) locates the
[first successful prefix](../rational-least/Least.lean) of the
[pinned decoder](../rational-search/Search.lean) using integer arithmetic after a rational floor.

```text
r = localBracketIndex c = (1 + Nat.sqrt ⌊1 + 16c/(3c − 1)⌋) div 4
localLeast c = some N       (2r)² < N ≤ (2r + 4)²
```

`searchQuadratic_local_bracket_lower` gives `none` at the lower square.
`searchQuadratic_local_bracket_upper` gives `some w` with `check = true`
at the upper square. By `localBracket_width`, the difference between
the squares is exactly `16(r + 1)`. This counts candidate prefix lengths
only and gives no runtime estimate.

| Proposal | Index | Possible first lengths |
| --- | ---: | ---: |
| `2` | 0 | 1–16 |
| `1` or `1/2` | 1 | 5–36 |
| `3/8 − 1/1000` or `3/8` | 2 | 17–64 |
| `3/8 + 1/1000` | 1 | 5–36 |
| `15/43` | 3 | 37–100 |

## Proof

For `n ≥ 1`, put `D = n(2n − 1)`. The floor and square root preserve
the non-strict comparison in `le_localBracketIndex_iff`.

```text
n ≤ r  ↔  (4n − 1)² ≤ 1 + 16c/(3c − 1)
       ↔  D ≤ 2c/(3c − 1)  ↔  c ≤ D/(3D − 2)
```

At the lower square with `r ≥ 2`, the [decoder bound](../rational-window/Window.lean)
places every magnitude in the [rectangle](../rational-rectangle/Rectangle.lean)
with numerator at most `r` and denominator at most `2r − 1`. The cutoff
at `n = r` therefore gives safety, including equality. For `r = 1`,
`c ≤ 1` and the first four levels are `[0, 0, 0, −1]`. For `r = 0` the prefix is empty.

At the upper square with `r ≥ 1`, the [prefix optimum](../rational-prefix/Prefix.lean)
is at most the cutoff at `n = r + 1`, strictly below `c`.
For `r = 0`, the first 16 slots contain `[0, 1]` and `c > 1`.
The [height-one results](../rational-height/Height.lean) handle the small nonempty
cases. [Search completeness](../rational-levels/Levels.lean) and `localLeast_spec`
turn the endpoint results into the stated bounds.

## Offline replay

Set `LEAN_PATH` to the colon-separated absolute library directories of the
[pinned prebuilt packages](../../../lean/lake-manifest.json). From the repository root run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-bracket/replay.py
```

[The replay](replay.py) appends the fragment once to the
[InverseRate sources](../rational-inverse-rate/replay.py). It checks all inherited
examples, 138 inherited axiom reports and 24 evaluations, plus six new reports
and eight index evaluations. The last proposal `1/3 + 1/10^18` gives `r = 333333333`
without constructing either prefix. Any extra output fails the replay.
