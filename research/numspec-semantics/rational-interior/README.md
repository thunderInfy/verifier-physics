# Both decisive Rusanov prefixes lie inside the square bracket

If [`localLeast c`](../rational-least/Least.lean) returns `some N`, then
[`localLeast_interior`](Interior.lean) sharpens the
[square bracket](../rational-bracket/Bracket.lean) for `r = localBracketIndex c`.

```text
(2r)² < N − 1 < N < (2r + 4)²
```

At a positive lower square `m²`, the [decoder](../rational-encoding/Encoding.lean)
sees the pair `(0, m)`. Only zero can be added, and it is already present.
At `r = 0` the first prefix is `[0]`, so both triples coincide.

For `n = r + 1 ≥ 2`, the [window](../rational-window/Window.lean) fits by
length `(2n + 1)² + (2n + 1)`. The numerator code is at most `2n` and the
denominator is at most `2n + 1`. The [three-level bound](../rational-three/Three.lean)
and [prefix identity](../rational-prefix/Prefix.lean) give a cutoff strictly
below `c`. This includes `r = 1`, where the window fits by length 30.
For `r = 0`, the first eight slots contain `[-1, 1]` and `c > 1`.

## Offline replay

Set `LEAN_PATH` to the colon-separated absolute library directories of the
[pinned prebuilt packages](../../../lean/lake-manifest.json). From the repository root run

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/rational-interior/replay.py
```

[The replay](replay.py) preserves the [bracket replay](../rational-bracket/replay.py)
transcript of 144 axiom reports and 32 evaluations, then checks four new
reports in order. Any extra output fails the check.
