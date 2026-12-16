# B1 clean-room spawn: what is staged, and why

Step 2 (2026-12-16): staged, NOT spawned. The brief is filled with this study's committed referee prompt, the leak
check has 0 hits (`check_brief_leaks.out.txt`), and the input is staged at `~/office-persist/b1-stage/`, outside the
repository. Nobody has run the spawn command below.

## The staging record

referee prompt: `research/next-paper/seeded-referee/referee-prompt.md`
referee prompt sha256: `6839c5396cacd1d87cd9002fee5e2da57ac81630a5bf7bd5e93ab15e0a11f516`
(PREREG.md section 11's pinned sha on main; checked equal before staging)
staged brief sha256: `900d1f676178d7bd937679925aa9210b7d494ca33e406e9c2cbe76af76ad82d6`
(`/home/quetictech/office-persist/b1-stage/brief.md`: `brief-b1-cleanroom.md` with its placeholder replaced by the
prompt's text; the run's clean-room manifest must show this sha256, PREREG.md section 15, run validity)

Staged twice from a clean checkout of this branch (nothing uncommitted), into `~/office-persist/b1-stage/` and
`~/office-persist/b1-stage-2/`, with

```
uv run python research/next-paper/seeded-referee/b1/stage_b1.py \
  --referee-prompt research/next-paper/seeded-referee/referee-prompt.md --out <DIR>
```

and every file of the two folders hashed (17 files: `brief.md` and the 16 below): byte-identical. The second folder
was only for that check; the spawn uses the first.

| `/work` path (staged file) | sha256 |
|---|---|
| `common/claimkinds-excerpt.md` | `b3c8bfe698b36aa6551087101f3df1d0b1f46c9ceb0b51b2f2e22e9b09f9feab` |
| `common/functions.md` | `e5af8885cb810a2d4b21f36f74a7a730b67540988bb3a03aa5104efacd7e6a58` |
| `common/lib/PhysVerify/Scheme.lean` | `22b6e467411c139419175148f5d3f1b8a1bd404def2004bb4a693e953a13c120` |
| `common/spec-format-excerpt.md` | `6512cc81260cc59197be3dba4dfbf2ef91d59d7ff2f059560e884721e4cb3fe0` |
| `examples/e01.json` | `423072088b5f8afb1496bfd0329028f0786ecfc92bb7247df4f73aff7124670f` |
| `examples/e02.json` | `7d2549dcc61a5cb5db4d1c00426f7cb947ce9e431df5329237c9f3b61e232969` |
| `examples/e03.json` | `170fba1185fb288b5bd8695ce2219937bf592da87254b035fbc1679c0c957d85` |
| `examples/e04.json` | `a442b6962126aeb5c88940f27f29cdb607361e04735cd3c58852bfef3583ab52` |
| `examples/e05.json` | `16bc34d88464bbf5545945c7ccd73e3adad2af43908d1dde0898382cda402913` |
| `examples/e06.json` | `10b4b8c29f0ad130c50af15c00a99180f2938993b3938790c0caf9ac5c529ce2` |
| `examples/e07.json` | `b909726ad59dbb6886384c126ee9c7daab8eba4a3a85cdaa7fdf7c232006485a` |
| `examples/e08.json` | `b8390a6d5e9c8429d8ecabb9fa839e918f827eaedb4ac0f3a3a2eb989fe2cb07` |
| `examples/e09.json` | `0bca1cc6f5782c7364e4fed1fc20b29c5d6215893e390c4565b57de6c9e1c284` |
| `examples/e10.json` | `3e4bc2ba0257a9fc7946ac4f3362c97803f1bcdbfdf06cf94345d4a993a9510d` |
| `examples/e11.json` | `1ae4c49cebcec656f3ab936e4c62e82e2e9ae92c726b9a93915f2b4759103266` |
| `examples/e12.json` | `c941d4f1490bd62614ee1ad2f0e70253e7c951986f3cde2be2f5221d320afd03` |

`stage_b1.py --dry-run` reprints these from the repository (the examples from `examples/`, the `common/` files from
the harness); `tests/test_seeded_b1_examples.py` checks this table, the prompt sha and the brief sha against them.

## The spawn command (not run)

```
office spawn --clean --codex --codex-model gpt-6.3-astra --codex-effort high --title 'Statement checker' \
  --output b1.py --save-as research/next-paper/seeded-referee/b1/author/b1.py \
  --task-file /home/quetictech/office-persist/b1-stage/brief.md \
  --file /home/quetictech/office-persist/b1-stage/work/common \
  --file /home/quetictech/office-persist/b1-stage/work/examples
```

The `--file` list is exactly two directories, which land in the session as `/work/common/` and `/work/examples/`; the
brief is the `--task-file` (not a file in `/work`). `--save-as` is where the office commits `b1.py` and its
`.clean.json` manifest on the spawning worker's branch; the session never sees it (its prompt holds the title, the
task, the staged `/work` paths and `--output` only).

Before running it: check the staged folder is unchanged (hash every file against the table above and the brief sha),
and that the atom tags (`examples/INDEX.md`, `resembles`) are committed on main, since they must predate B1.

**Why absolute paths, not repository paths on main.** The clean room stages a repository-relative `--file` at its
full path (`/work/research/next-paper/seeded-referee/b1/...`) and lists every staged path in the session's prompt.
That path names "seeded-referee", which the brief may not show. The referee bundles are staged the same way, from a
folder outside the repository (`fresh-writer/runs/pilot2/REFEREE-SPAWN.md`). The bytes still come from main: each
staged file's source is listed below, and its sha256 above.

**Engine.** PREREG.md section 10 names it: `gpt-6.3-astra` at effort high, the confirmatory rater's setting (section
11). The title is neutral on purpose: the clean room shows it to the session.

## The staged files: sources, and why each is needed

| `/work` path | source on main | why it is needed |
|---|---|---|
| `common/lib/PhysVerify/Scheme.lean` | `lean/PhysVerify/Scheme.lean`, proofs as `sorry` and comments removed (`../harness/stage_writer.py` -> `build_10ii.lib_files`); byte-identical to `../../g1enc-referee/arm-10ii/common/lib/PhysVerify/Scheme.lean` | the statement syntax: the predicates the statements use and `step` / `stepSum`, which fix the stencil layout |
| `common/spec-format-excerpt.md` | `docs/spec-format.md` lines 42-50, 271-294, 313-327, 330-333, 339-343 (`build_10ii.SPECFORMAT` through `build_v2.md_excerpt`); byte-identical to the 10.ii copy | the spec format: how a spec's flux, update and CFL keys are read |
| `common/functions.md` | `docs/spec-format.md` lines 234-238 (`stage_writer.functions_md`; PREREG-S section 15's pinned sha) | the spec language's functions (`abs`, `min` / `max`, `minmod`) as the spec format reads them |
| `common/claimkinds-excerpt.md` | `physverify/claimkinds.py` (`stage_writer.CLAIMKINDS`: 10.ii's ranges plus `entropy_stable_tadmor`, lines 61-67) | what each claim kind means (the plain mode builds what a statement should say from it) |
| `examples/e01.json` ... `examples/e12.json` | `research/next-paper/seeded-referee/b1/examples/eNN.json` (written by `check_examples.py --write`) | the example pairs: the format, the verdicts and the site convention |

These four `common/` files are the bytes the writers and the referees get under `common/` (the per-unit specs aside;
B1 gets those with each bundle it is run on).

## Not staged, and why

- `examples/INDEX.md` (with the atom tags), `candidates.json`, `check_examples.out.txt`, `check_brief_leaks.out.txt`,
  `README.md`: they name the sources, the removed pairs, the families and the atoms.
- The harness parsers (`leanterm.py`, `structure.py`): `leanterm.normalize` beta-reduces applied lambdas and turns
  `>` / `≥` around, and `structure.literal` reads `a < b` as `¬ (b ≤ a)`: parts of two faithful-item families. Staging
  them would give B1 our normalisation of those families. B1 writes its own parser (the brief says so).
- Any spec, statement, reference or record of the study; PREREG.md; the probe, census, bases and harness.

## Checks (all done for this staging)

1. `uv run python research/next-paper/seeded-referee/b1/check_examples.py --check` (examples up to date; exit 0).
2. `uv run python research/next-paper/seeded-referee/b1/check_brief_leaks.py --referee-prompt
   research/next-paper/seeded-referee/referee-prompt.md` (0 hits; its output is `check_brief_leaks.out.txt`).
3. `brief.md`'s sha256 recorded above.
