# Signing-time staging determinism (PREREG-S revision 8, section 15; OPEN.md item 31)

The pilot was staged twice by `harness/stage_writer.py` at the harness tree
`c1b16b5100b1cbe82cbcf8f73dd29daa163f1af9` (main at `e203d7549684bbd5365ce4cea84a448a1b666358`), on 2026-12-15, each
time into a fresh empty directory under `/tmp` with its own `--map` file, in two separate processes. Only the
hashes and the yes/no are recorded here. The manifests, the id maps and the staged files are not committed, and both
staged folders were deleted after the check.

**Result: identical, yes.** The two stage manifests are byte-identical and the two staged trees are byte-identical
(the same 15 files, the same bytes in every file). Nothing here blocks signing.

## Command

The pilot's unit keys: each row of `pilot-units.txt` (column 1, the unit id) mapped to its harness unit key through
`harness/controls-v3c/population_map.json` (`units[<unit id>].key`, plus any `copies`; the 10 pilot rows have no
copies). That gives 10 keys, written as a sorted JSON list to a file outside the repository (`<keys.json>`). Then,
once per run, with `<A>` and `<B>` two fresh directories under `/tmp` with neutral names:

```
uv run python research/next-paper/fresh-writer/harness/stage_writer.py --units <keys.json> --out <A>/stage --map <A>/stage-map.json
uv run python research/next-paper/fresh-writer/harness/stage_writer.py --units <keys.json> --out <B>/stage --map <B>/stage-map.json
```

Seed: the stager's default, `SEED = 20261215` (no `--seed` given, as section 4 has it). Each run printed "staged 10
distinct inputs for 10 units ...; byte-identical to the plan; scan: 0 hits".

Staged-tree digest (the sha256 of the `sha256sum` listing, paths relative to the staged folder, sorted bytewise):

```
cd <A>/stage && find . -type f -printf '%P\n' | LC_ALL=C sort | xargs -d '\n' sha256sum | sha256sum
```

The same digest was computed in Python (files sorted by relative path bytes, lines `<sha256>  <path>\n`), and the two
folders were also compared with `cmp` (manifests) and `diff -r` (trees): no difference.

## Values

| | run A | run B |
|---|---|---|
| staged distinct inputs (`ids` in the manifest) | 10 | 10 |
| unit keys staged | 10 | 10 |
| staged files | 15 | 15 |
| stage manifest (`--map`) sha256 | `06c5a7d8e9b9412fba1b1f390db07e78c94b70ed07d98c0110a9129f63cb1da7` | `06c5a7d8e9b9412fba1b1f390db07e78c94b70ed07d98c0110a9129f63cb1da7` |
| staged-tree digest | `712705b5ae329e5e359bf365d0da0e073d305c1eb8d014c5c33ef9e6e6dfe7eb` | `712705b5ae329e5e359bf365d0da0e073d305c1eb8d014c5c33ef9e6e6dfe7eb` |
| staged `schema.md` sha256 | `37d3d04db7d1ae46f3cec9384c7b000339f0504f043febc633142dee52a08586` | `37d3d04db7d1ae46f3cec9384c7b000339f0504f043febc633142dee52a08586` |

- Manifests byte-identical: **yes**. Staged trees byte-identical: **yes**.
- Staged `schema.md` against `uv run python research/next-paper/fresh-writer/tools/schema_sha.py HEAD` (HEAD = main
  above): `37d3d04db7d1ae46f3cec9384c7b000339f0504f043febc633142dee52a08586`, **the same**; it is also section 15's value.
- The manifest's `input_sha256` of each id equals `population.txt`'s last column for that pilot row: 10 of 10.
