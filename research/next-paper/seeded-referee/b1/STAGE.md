# B1 clean-room spawn: what is staged, and why

Not run. Step 2 (after the referee prompt is committed) stages and spawns; nothing here has been spawned.

## The command

```
uv run python research/next-paper/seeded-referee/b1/stage_b1.py --referee-prompt <PROMPT> --out <DIR>
```

`<PROMPT>` is the committed referee prompt of this study (step 2; the brief's placeholder
`<<REFEREE_PROMPT: path of the committed seeded-referee prompt>>` is replaced by its text). `<DIR>` is a new, empty
directory outside the repository (for example under `~/office-persist/`). The stager writes `<DIR>/work/common/`,
`<DIR>/work/examples/` and `<DIR>/brief.md`, runs `check_brief_leaks.py`'s scan on all of them (refusing on any hit),
and prints the spawn command:

```
office spawn --clean --codex --codex-model gpt-6.3-astra --codex-effort high --title 'Statement checker' \
  --output b1.py --task-file <DIR>/brief.md --file <DIR>/work/common --file <DIR>/work/examples
```

So the `--file` list is exactly two directories, which land in the session as `/work/common/` and
`/work/examples/`, and the brief is the `--task-file` (not a file in `/work`).

**Why absolute paths, not repository paths on main.** The clean room stages a repository-relative `--file` at its
full path (`/work/research/next-paper/seeded-referee/b1/...`) and lists every staged path in the session's prompt.
That path names "seeded-referee", which the brief may not show. The referee bundles are staged the same way, from a
folder outside the repository (`fresh-writer/runs/pilot2/REFEREE-SPAWN.md`). The bytes still come from main: each
staged file is listed below with its repository source and sha256, and `stage_b1.py --dry-run` reprints the hashes.

**Engine.** PREREG.md section 10 says "a clean-room Codex worker" and names no model or effort; the command above uses
the raters' setting (`gpt-6.3-astra`, effort `high`, section 11). That is our assumption, to be confirmed before the
run. The title is neutral on purpose: the clean room shows it to the session.

## The staged files

| `/work` path | source on main | sha256 | why it is needed |
|---|---|---|---|
| `common/lib/PhysVerify/Scheme.lean` | `lean/PhysVerify/Scheme.lean`, proofs as `sorry` and comments removed (`../harness/stage_writer.py` -> `build_10ii.lib_files`); byte-identical to `../../g1enc-referee/arm-10ii/common/lib/PhysVerify/Scheme.lean` | `22b6e467411c139419175148f5d3f1b8a1bd404def2004bb4a693e953a13c120` | the statement syntax: the predicates the statements use and `step` / `stepSum`, which fix the stencil layout |
| `common/spec-format-excerpt.md` | `docs/spec-format.md` lines 42-50, 271-294, 313-327, 330-333, 339-343 (`build_10ii.SPECFORMAT` through `build_v2.md_excerpt`); byte-identical to the 10.ii copy | `6512cc81260cc59197be3dba4dfbf2ef91d59d7ff2f059560e884721e4cb3fe0` | the spec format: how a spec's flux, update and CFL keys are read |
| `common/functions.md` | `docs/spec-format.md` lines 234-238 (`stage_writer.functions_md`; PREREG-S section 15's pinned sha) | `e5af8885cb810a2d4b21f36f74a7a730b67540988bb3a03aa5104efacd7e6a58` | the spec language's functions (`abs`, `min` / `max`, `minmod`) as the spec format reads them |
| `common/claimkinds-excerpt.md` | `physverify/claimkinds.py` (`stage_writer.CLAIMKINDS`: 10.ii's ranges plus `entropy_stable_tadmor`, lines 61-67) | `b3c8bfe698b36aa6551087101f3df1d0b1f46c9ceb0b51b2f2e22e9b09f9feab` | what each claim kind means (the plain mode builds what a statement should say from it) |
| `examples/e01.json` ... `examples/e12.json` | `research/next-paper/seeded-referee/b1/examples/eNN.json` (written by `check_examples.py --write`) | see `check_brief_leaks.out.txt` | the example pairs: the format, the verdicts and the site convention |

These four `common/` files are the bytes the writers and the referees get under `common/` (the per-unit specs aside;
B1 gets those with each bundle it is run on).

## Not staged, and why

- `examples/INDEX.md`, `candidates.json`, `check_examples.out.txt`, `check_brief_leaks.out.txt`, `README.md`: they name
  the sources, the removed pairs and the families.
- The harness parsers (`leanterm.py`, `structure.py`): `leanterm.normalize` beta-reduces applied lambdas and turns
  `>` / `≥` around, and `structure.literal` reads `a < b` as `¬ (b ≤ a)`: parts of two faithful-item families. Staging
  them would give B1 our normalisation of those families. B1 writes its own parser (the brief says so).
- Any spec, statement, reference or record of the study; PREREG.md; the probe, census, bases and harness.

## Checks before the spawn

1. `uv run python research/next-paper/seeded-referee/b1/check_examples.py --check` (examples up to date; exit 0).
2. `uv run python research/next-paper/seeded-referee/b1/check_brief_leaks.py --referee-prompt <PROMPT>` (0 hits; commit
   its output beside the prompt).
3. Record `brief.md`'s sha256 as printed: the run's clean-room manifest must show it (PREREG.md section 15, run
   validity).
