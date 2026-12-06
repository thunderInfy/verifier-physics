# R5 adapter writer dry run, attempt 1: result (DEV ONLY, not a round-5 result)

Fake repository `halfheun` (benchmark/adapters_r5/dry_run.md). Clean-room session w0767, output
`adapter_r5.json` (sha256 b9ef13e6...), manifest `adapter_r5.json.clean.json`.

## Audit (from the .clean.json manifest; `office audit` is not available to worker sessions)
- 6 tool calls, 0 naming a path outside /work. `session_ok` true.
- Only program run: `python3 -I .../pack_output.py` (as stated in the task brief; not re-read from the session log
  in this branch).

## Output
- `inputs_manifest_sha256` 89543df729c5172bdab6430b5e86a66cd1d01f96417ec65266f0b9cfe24317b6 = sha256 of
  `dev/inputs/halfheun/MANIFEST.json`: match.
- resolution `RESOLVED`, language python, step_site `halfheun/integrators.py:15`, contract `state`, SHAPE `None`,
  adapter file `adapter.py`. The resolution choice names `solve()` (integrators.py:20) and `two_half_steps`
  (kernels.py:10) as alternatives.

## Unpack and smoke
- `manifest_r5.py unpack ... --to .../attempt1`: exit 0; attempt.json, resolution.json, adapter.py written.
- `smoke.py --fixture ... --src benchmark/adapters_r5/dev/inputs/halfheun/src`: `{"status": "fail"}`, exit 1,
  stage `maps`, `ModuleNotFoundError: No module named 'halfheun'` (attempt1/smoke.json, committed as produced).

Cause: tooling. `smoke.py` `command()` passes `--src` unchanged to `smoke_run.py`, which runs in the sandbox with
cwd = `/tmp/adapters_r5_smoke/<sha>/`, so a relative `--src` (the form dry_run.md gives) points nowhere. Checks
(outputs in /tmp, not committed):
- our reference `dev/expected/adapter.py` with the same relative `--src`: fail, exit 1 (same error);
- the dry-run `attempt1/adapter.py` with an absolute `--src`: `{"status": "pass"}`, exit 0.

This is the third case in dry_run.md's last paragraph ("the smoke check failing an adapter that follows the
contract"): fix the tooling (make `src` absolute in `smoke.py` before building the command) before the first
population adapter session, then re-run the smoke as attempt1 again. Not changed in this branch.

## Compared with our reference (dev/expected/)
adapter.py:
- Same code path: `sys.path.insert(0, src)`, `from halfheun.integrators import HalfStepHeun`,
  `HalfStepHeun(f, t, y, h)` in try/except calling `_construction_failed`, then `.step()` returned; no arithmetic.
  Same GLUE, CONTRACT "state", SHAPE None, LABEL "HalfStepHeun.step", CONSTRUCTION_LOG. Within contract.
- Differences: local names (`integrator`/`y_next` vs `it`), docstrings and comments (the dry run keeps the
  template's docstrings and adds a call path with an extra hop, integrators.py:8 `__init__`). Within contract.

resolution.json:
- Same status, language, function, contract, step_site (integrators.py:15), adapter_file, null reason fields.
- `call_path`: 5 hops vs our 4 (adds integrators.py:8, `__init__`); wording differs. Within contract.
- `choices`: same two (resolution, cited integrators.py:14; state shape, SHAPE None); the dry run also lists
  `two_half_steps` as an alternative; wording differs. Within contract.
- `notes`: a sentence (no end time needed; step() returns self.u) vs our null. Within contract.
- Formatting: the file is pretty-printed by unpack; ours is hand-written compact JSON.

## 2026-12-06: smoke re-run after the tooling fix
- Tooling fix: `benchmark/adapters_r5/smoke.py` sha256
  3c73a48d32dd091aae45a65907cd63a39ae54b97eecaa8507d8ca92648110483 after the `--src` fix (was
  0a8d1306db9459736bc261afd3aa11fdaffeab24bace09fa607713de7b4d7df1 for the failed run) (`smoke.py` makes a fixture `--src` absolute before building the runner command; the
  log's `src` stays relative; the population path is unchanged). Test:
  `tests/test_adapters_r5_dev.py::test_fixture_smoke_with_relative_src_passes` (fails without the fix with the same
  `No module named 'halfheun'`).
- Re-run: the dry_run.md smoke command exactly, with `--out .../attempt1/smoke_after_fix.json`:
  `{"status": "pass", "wall_s": 0.12}`, exit 0; sandbox exit `ok`, stage `check`, constructs/called/shape_ok/finite
  true, returned `scalar`, contract_declared `state`.
- The adapter is unchanged (adapter_sha256 b0f570f1d06de9dc9210191c8aea7e583db3cfff1fab4031b84690a859ba6bbe in
  both logs); `attempt1/smoke.json` (the failed run) is kept as produced.
