# Round 5 adapter writer: one clean-room dry run (DEV ONLY)

What it tests: that a clean-room session given only the round-5 adapter-writer inputs (a source subtree, the neutral
template, CONTRACT.md, FUNCTION.txt) and ADAPTER_WRITER_BRIEF.md produces a valid `adapter_r5.json` that unpacks,
and that the adapter passes the smoke check. It is run on a fake repository, never on a population repository, and
nothing it produces is a round-5 result.

The fake repository is the 13.5 fixture `benchmark/stepmap/equivalent/composition_heun.py` (two Heun steps of h/2)
packaged as a tiny Python package `halfheun` by `dev/make_fake_repo.py`: the fixture's two functions copied verbatim
into `halfheun/kernels.py`, an integrator class `HalfStepHeun` whose `step()` calls them once, a `solve()` loop,
and tests/, docs/ and examples/ files that the input builder cuts. Function string: `HalfStepHeun`.

The input folder is committed: `benchmark/adapters_r5/dev/inputs/halfheun/` (built by
`make_adapter_inputs.py dev`; `tests/test_adapters_r5_dev.py` rebuilds it byte for byte). It holds `src/halfheun/`
(3 files, 943 bytes), `adapter_template.py`, `CONTRACT.md`, `pack_output.py`, `FUNCTION.txt` (`HalfStepHeun`, no
newline) and `MANIFEST.json`.

## Command (the team runs it, after this branch is on main: `--file` repo paths are copied from main)

From the physics repository checkout (`--task-file` is read from the caller's disk):

```
office spawn --clean --title "R5 adapter writer dry run (DEV ONLY, halfheun)" \
  --task-file benchmark/adapters_r5/ADAPTER_WRITER_BRIEF.md \
  --file benchmark/adapters_r5/dev/inputs/halfheun \
  --output adapter_r5.json \
  --save-as benchmark/adapters_r5/dev/dry_run/adapter_r5.json
```

The session sees `/work/benchmark/adapters_r5/dev/inputs/halfheun/...` (the brief tells it to find the folder that
holds FUNCTION.txt) and writes `/work/adapter.py`, `/work/resolution.json` and, by running
`python3 -I <inputs>/pack_output.py`, the one output `/work/adapter_r5.json`, which the office commits to the
worker branch with its `.clean.json` manifest.

## Afterwards (a normal session, in this order)

```
office audit <worker id>
uv run python benchmark/adapters_r5/manifest_r5.py unpack \
  --output benchmark/adapters_r5/dev/dry_run/adapter_r5.json \
  --inputs benchmark/adapters_r5/dev/inputs/halfheun \
  --to benchmark/adapters_r5/dev/dry_run/attempt1
uv run python benchmark/adapters_r5/smoke.py --fixture \
  --adapter benchmark/adapters_r5/dev/dry_run/attempt1/adapter.py \
  --src benchmark/adapters_r5/dev/inputs/halfheun/src \
  --out benchmark/adapters_r5/dev/dry_run/attempt1/smoke.json
```

(`--fixture` because the fake repository has no round-4 environment: the worktree's .venv Python runs it, under
sb.sh as for a repository.)

## Expected outputs

- `office audit`: 0 tool calls naming a path outside /work; the only program run is `python3 -I
  .../pack_output.py` (any other python3 call, e.g. importing halfheun or the adapter, breaks the NO EXECUTION
  rule of the brief and voids the run).
- `adapter_r5.json`: `schema` "adapters_r5/output v1"; `inputs_manifest_sha256` equal to the sha256 of
  `dev/inputs/halfheun/MANIFEST.json`; `resolution.status` "RESOLVED", `language` "python", `step_site`
  `halfheun/integrators.py` line 15 (the `two_half_steps(...)` call inside `HalfStepHeun.step`; line 14, the
  `def step` line, is an acceptable reading and is recorded as it is), `contract` "state", a `resolution` choice
  (we expect it to mention `solve()` as the multi-step alternative), `adapter.file` "adapter.py".
- the adapter builds `HalfStepHeun(f, t, y, h)` (argument order rhs, t0, u0, dt), calls `.step()` once and returns
  its result, with no arithmetic of its own; SHAPE None or a small tuple (either works: the code only adds and
  scales).
- `unpack`: exit 0, attempt1/ holds attempt.json, resolution.json, adapter.py.
- `smoke.py`: `{"status": "pass"}`, exit 0.

Our reference answer (written by us, never shown to the session) is `dev/expected/adapter.py` and
`dev/expected/resolution.json`; `tests/test_adapters_r5_dev.py` packs, unpacks and smoke-checks it.

What would count as a problem with the tooling (not with the session): pack_output.py refusing a record that
follows CONTRACT.md; unpack refusing a pack_output.py output of unchanged inputs; the smoke check failing an adapter
that follows the contract. Any of these: fix the tooling before the first population adapter session.
