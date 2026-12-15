# Signing-time staging determinism, pilot 2 (PREREG-S revision 9, sections 4, 8 and 15)

Pilot 2 was staged twice by `harness/stage_writer.py` at the harness tree
`fe6463855cf81508c7635931d0a457c62c7080b5` (main at `ca0e90b996f302022a1eccc4755b028bf67f481b`, revision 9's final
text), on 2026-12-15, each time into a fresh empty directory outside the repository with its own `--map` file, in two
separate processes. Only hashes, counts and the yes/no are recorded here. The unit keys, the manifests and the staged
files are not committed, and both staged folders and the keys file were deleted after the check. No writer has run on
pilot 2: there is no `runs/pilot2/` folder.

**Result: identical, yes.** The two stage manifests are byte-identical and the two staged trees are byte-identical
(the same 16 files, the same bytes in every file), and the staged `common/functions.md` is section 15's file. Nothing
here blocks signing.

## Command

Pilot 2's unit keys, by section 4's rule ("Unit keys of pilot 2"), written to a file outside the repository
(`<keys.json>`):

```
uv run python research/next-paper/fresh-writer/tools/unit_keys.py research/next-paper/fresh-writer/pilot2-units.txt <keys.json>
```

It printed `population.txt`'s sha256 `01a02ce3ac6df7098466da6d14359ece3d01b624228a4a00bc7276188e602b94`, "map rows
agree: 108 of 108" and "10 unit keys from 10 rows". Then, once per run, with `<A>` and `<B>` two fresh directories
outside the repository with neutral names:

```
uv run python research/next-paper/fresh-writer/harness/stage_writer.py --units <keys.json> --out <A>/stage --map <A>/stage-map.json
uv run python research/next-paper/fresh-writer/harness/stage_writer.py --units <keys.json> --out <B>/stage --map <B>/stage-map.json
```

Seed: the stager's default, `SEED = 20261215` (no `--seed` given, as section 4 has it). Each run printed "staged 10
distinct inputs for 10 units ...; byte-identical to the plan; scan: 0 hits".

Staged-tree digest, the same command as `signing/STAGING.md` (the sha256 of the `sha256sum` listing, paths relative
to the staged folder, sorted bytewise):

```
cd <A>/stage && find . -type f -printf '%P\n' | LC_ALL=C sort | xargs -d '\n' sha256sum | sha256sum
```

The same digest was computed in Python (files sorted by relative path bytes, lines `<sha256>  <path>\n`), and the two
folders were also compared with `cmp` (manifests) and `diff -r` (trees): no difference.

`common/functions.md` was also generated on its own, as section 16 has it (`stage_writer.functions_md()` written to a
file outside the repository, then `sha256sum`), and compared with `cmp` against the staged copy of each run: the same
bytes.

## Values

| | run A | run B |
|---|---|---|
| staged distinct inputs (`ids` in the manifest) | 10 | 10 |
| unit keys staged | 10 | 10 |
| staged files | 16 | 16 |
| stage manifest (`--map`) sha256 | `0ac19c94b0ba0c688efa3649675df622a50009dd1de94e42307fdbfa46f9d689` | `0ac19c94b0ba0c688efa3649675df622a50009dd1de94e42307fdbfa46f9d689` |
| staged-tree digest | `e256e1c269a0d0d16d2a3938c77227802a00ca4d0adafbe72d861f63217efbf2` | `e256e1c269a0d0d16d2a3938c77227802a00ca4d0adafbe72d861f63217efbf2` |
| staged `common/functions.md` sha256 | `e5af8885cb810a2d4b21f36f74a7a730b67540988bb3a03aa5104efacd7e6a58` | `e5af8885cb810a2d4b21f36f74a7a730b67540988bb3a03aa5104efacd7e6a58` |

- Manifests byte-identical: **yes**. Staged trees byte-identical: **yes**.
- Staged `common/functions.md` equal to section 15's value (`e5af8885cb810a2d4b21f36f74a7a730b67540988bb3a03aa5104efacd7e6a58`)
  and byte-identical to `stage_writer.functions_md()` written on its own: **yes**, in both runs.
- The manifest's `input_sha256` of each id equals `population.txt`'s writer-input column for its row: 10 of 10, in
  both runs.
