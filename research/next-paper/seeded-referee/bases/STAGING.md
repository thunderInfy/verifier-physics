# Seeded-referee bases: unit selection and staging determinism (before any writer run)

PREREG.md section 7 ("Bases") calls for a new writer run with one unit for each draw cluster that has no usable arm S
base, using arm S's writer prompt and settings. This file records that run's unit selection and the check that the
stager is deterministic on its units. It was written before any writer run on these units. Per PREREG-S `OPEN.md`
item 31, only counts, sha256s and the yes/no are committed here. The unit keys, the stage manifests (`--map`) and the
staged folders stay outside the repository and are committed after the run. No writer has run and no Lean has run.

## Selection (`select_bases.py`)

`uv run python research/next-paper/seeded-referee/bases/select_bases.py` writes `units.txt`, `k1.txt`, `k2.txt`,
`k3.txt` and `uncovered.txt` next to itself. Its `--check` option reruns the selection and compares the result with
those files. The rules are in the script's docstring.

- Covered clusters: 18 clusters hold an arm S writer text, the same as `census/CENSUS.md` section 2. Of these, 15
  hold a text usable as a base: the 17 texts of `probe/PROBE.md`, judgement call 1. Pilot 2's w01 (UNDECIDED), w03
  (STRUCTURE_DIFFERS) and w09 (POLE-ONLY) are dropped bases. Their w ids are mapped to units through
  `runs/pilot2/writer/s2/stage-manifest.json` and the population map. That leaves 73 - 15 = **58 uncovered
  clusters**.
- Selection: SEED_W = `seeded referee bases`. In each uncovered cluster we take the row with the smallest
  `sha256(SEED_W + "\n" + <unit id>)`, ignoring pilot-1 and pilot-2 rows. **56 units** in 56 distinct clusters were
  selected; none is a pilot unit.
- **2 clusters stay uncovered** (`uncovered.txt`): cl65 and cl71. Each holds a single population unit, which is a
  pilot-2 unit whose writer text was dropped as a base (cl65: pilot 2 w03, STRUCTURE_DIFFERS; cl71: pilot 2 w01,
  UNDECIDED). Rule 2 never rewrites a unit the writer has already written. Pilot 2's third dropped base, w09
  (cl07), shares its cluster with other rows, so cl07 gets a new unit.
- Run split (PREREG-S section 4's rule, at most 25 per run): N = 56 gives r = 3 runs of sizes **19, 19, 18**. Each
  run takes consecutive units in ascending order of the same hash.
- Writer brief `research/next-paper/fresh-writer/writer-prompt.md` sha256
  `1dd8393205fbff8f075d63ae16dd032cd594c79f2267d4d798180f80faa619cf`, equal to PREREG-S section 15's value (the
  script refuses any other).

| file | sha256 |
|---|---|
| `units.txt` | `cad628f5b46217748c6223aa821b37341796b977372ad06989294faf7396fec0` |
| `k1.txt` | `f566a3444e45f30a2959a5fc2f2b179100521b63bbab84aa8eb9a77e9b97de47` |
| `k2.txt` | `4b331c9d1461ed00e459f7b58a39012b040cdf482dcf1250cab081c13b7a75c0` |
| `k3.txt` | `11c05341521dfc13d741f586d33ea6be849c0a7bf6f646f9a0e981985fd9eca2` |
| `uncovered.txt` | `2529c593e3817a0a5a56298dbe51843fcd2634e2e49d01190fef9215e1820a07` |

## Staging

We staged on 2026-12-16 from main at `cff195e56e7b0006f6c75b133a3725ddb0957443`. The fresh-writer harness tree there
is `fe6463855cf81508c7635931d0a457c62c7080b5`, the tree of `fresh-writer/signing-rev9/STAGING.md`, and
`stage_writer.py` sha256 is `aa9160dcb08f086ca94071ea12d76205d8a6c3da70c88a1477efd1c630116b32`. Each run was staged
twice, each time into a fresh empty directory outside the repository (`<dir>` and `<dir>-again`, with neutral
names). The steps, from the repository root:

```
grep -v '^#' research/next-paper/seeded-referee/bases/<run>.txt > <dir>/rows.txt
uv run python research/next-paper/fresh-writer/tools/unit_keys.py <dir>/rows.txt <dir>/keys.json
uv run python research/next-paper/fresh-writer/harness/stage_writer.py --units <dir>/keys.json --out <dir>/stage --map <dir>/stage-map.json --brief research/next-paper/fresh-writer/writer-prompt.md
```

No `--seed` was passed, so the stager used its default, `SEED = 20261215`. `unit_keys.py` printed `population.txt`
sha256 `01a02ce3ac6df7098466da6d14359ece3d01b624228a4a00bc7276188e602b94` and "map rows agree: 108 of 108" each
time. The stager refused no unit. Every staging printed "byte-identical to the plan; scan: 0 hits".

The staged-tree digest is the sha256 of the `sha256sum` listing, with paths relative to the staged folder and sorted
bytewise, as in `fresh-writer/signing-rev9/STAGING.md`:

```
cd <dir>/stage && find . -type f -printf '%P\n' | LC_ALL=C sort | xargs -d '\n' sha256sum | sha256sum
```

We also computed it in Python and got the same value. The two stagings of each run were compared with `cmp` (the
manifests) and `diff -r` (the trees); neither found a difference.

| run | rows | unit keys | distinct inputs staged | staged files | stage manifest sha256 | staged-tree digest | identical twice |
|---|---:|---:|---:|---:|---|---|---|
| k1 | 19 | 19 | 19 | 25 | `4336c5adc786e3121a3dfa4b0c402fa05eb13b3f33d8c0c5e6d8fb3f313e1905` | `2848bf94d0773ff1c802cb83253819c867ec2d4ef124e6185a31cf6c30f4f121` | yes |
| k2 | 19 | 19 | 19 | 25 | `9fde33fb1ef5cb7d347240f3e804a977f6a0d50627b5bf9b12c5e03a3dd10d63` | `be40504b43093169050f730f377c25757a5d1c3d383f45acd64a85d9b1097a62` | yes |
| k3 | 18 | 19 | 18 | 24 | `c965629ac0046f8412e81bb566824fb1319f5cd107c3baee709b617396206d77` | `be2267ff2cac54d9af23294619955bd5d2038cdeea9c04d5200df6a1e8a57886` | yes |

- k3's 19 keys come from 18 rows because of the folded copy: `broken-advection-superbee-wide-cfl` tv_increase (cl68)
  carries its spec-file copy. The stager puts both keys in one `duplicates` group, so 18 distinct inputs are staged.
- Each manifest's `input_sha256` agrees with `population.txt`'s writer-input column for every unit key: 19 of 19 in
  every run, in both stagings.
- Staged `common/functions.md` sha256 is `e5af8885cb810a2d4b21f36f74a7a730b67540988bb3a03aa5104efacd7e6a58`
  (PREREG-S section 15's value) in all six stagings.
- Rows files (`<dir>/rows.txt`, the run file minus its header line), sha256: k1
  `bb192769431f545ed989057c23cfcb22f50ffec1c32a33ce4b04774719de9065`, k2
  `ed9a5ca446481740f7bdf6ddb855a21e3241068e0ef03151afb12cd3c0c79094`, k3
  `cb23c91b59989408cd48ef76f9125d9d142983f438fcfefe2e1eb7677a2a7e87`.
- Keys files (`<dir>/keys.json`), sha256: k1 `0bfffe978b200264286a1945b732cbcee9d64d8975f2e5188f863c9a560caeba`, k2
  `13d5f80df28d4f3439d27038d6a39a79a33337e7f986bc05a4db44fc9137b8a8`, k3
  `bbb5eb1a6f1f1cb61d0b79e992dfe403eea9bc5e0fb5a893e050da9450e31351`.

### Spawn command printed by the stager (not run)

The same for each run, with `<dir>` that run's directory. The `--task-file` path is relative, so it must be run from
the repository root:

```
office spawn --clean --codex --codex-model gpt-6.3-astra --codex-effort high --title 'Lean statement writing' --output statements.json --task-file research/next-paper/fresh-writer/writer-prompt.md --file <dir>/stage/common --file <dir>/stage/tasks.md --file <dir>/stage/schema.md
```

## Planned bases

There will be 20 arm S texts (17 usable) plus 56 new texts, so 76 texts in all, of which at most 73 are usable (if
every new text gets a usable label). The 56 new units by stratum:

| stratum | units | superbee (left out of the O/C draws later) | entropy claim (`entropy_stable_tadmor`) |
|---|---:|---:|---:|
| conservation | 18 | 0 | 0 |
| consistency | 18 | 1 | 0 |
| positivity | 8 | 0 | 0 |
| refutation | 9 | 1 | 2 |
| lmp_claim | 2 | 0 | 0 |
| tvd_harten | 1 | 0 | 0 |
| all | 56 | 2 | 2 |

The 18 consistency units are the consistency stratum. The 9 refutation units are 4 monotonicity, 2 entropy_stability,
2 tv_increase and 1 max_principle_violation. Both entropy units are refutations: cl64 (`broken-burgers-roe-no-entropy-
fix`) and cl70 (`burgers-lax-wendroff`). The two superbee units are cl37 (`advection-superbee` consistency) and cl68
(`broken-advection-superbee-wide-cfl` tv_increase, with its copy).
