# Byte roundtrip for the two Burgers layouts

[Roundtrip.lean](Roundtrip.lean) proves three theorems in `NumSpec.Decode`.

- `spell_safe` proves that every character code in a tree's spelling satisfies
  `File.safe`, for every grammar category. Induction handles concatenation,
  and finite checks cover the literal characters and division digits 1 through 9.
- `decode_spell` recovers the layout flag and the original expression tree,
  including every pair of parentheses, from `layout flag (t.spell.map Char.toNat)`.
- `decode_spell_iff` shows that these are exactly the bytes for which
  `decode bytes = some (flag, t)`. The proof uses `decode_iff`, spelling safety
  and `Text.parse_complete`.

The two layouts have a proposed CFL of `1/2` (`true`) or an empty claims
object (`false`). Both retain the named claim and final line feed. The result
is specific to these layouts. It implies neither acceptance by the later
checker nor a general JSON roundtrip.

## Reuse and offline replay

The fragment needs the following sources in order, relative to
`research/numspec-semantics/`.

1. `Checker.lean`, `text/Grammar.lean`, `text/Parser.lean`
2. `layout` and `safe` from `file/File.lean` in `NumSpec.File`
3. `decode/Decode.lean`, `text-complete/Complete.lean`, `byte-roundtrip/Roundtrip.lean`

The [driver](replay.py) uses [the discovery source helper](../discover/replay.py)
to assemble the full [Pipeline core](../pipeline/check.py), including the
unchanged `File.lean`, then appends `Complete.lean` and `Roundtrip.lean`.
It needs no display code, paper input or generated data.

From the repository root, use prebuilt packages under
`lean/.lake/packages/*/.lake/build/lib/lean` or set `LEAN_PATH` to absolute
library directories for the toolchain pinned in `lean/lean-toolchain`.

```sh
uv run --no-project --offline --no-cache python3 -B research/numspec-semantics/byte-roundtrip/replay.py
```

The driver runs `lean -j1 -DwarningAsError=true --stdin` and checks exactly
108 axiom reports in order. It expects 101 inherited reports, four from
`Complete` and three from `Roundtrip`. It rejects missing or duplicate names,
extra output and axioms outside `propext`, `Classical.choice` and `Quot.sound`.
