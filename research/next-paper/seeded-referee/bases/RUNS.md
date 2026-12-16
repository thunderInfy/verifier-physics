# Base writer run: records and run validity (PREREG.md sections 7 and 15)

The base writer run is three clean-room Codex runs, k1, k2 and k3, staged as `STAGING.md` records. This file
records the run-validity checks of PREREG.md section 15 and the files committed under `runs/`. Those files are the
"manifests after it" commitment of section 7. No Lean ran for this file; the labels are in `LABELS.md`.

## Files under `runs/<run>/`

The layout follows `../../fresh-writer/runs/pilot2/writer/s2/`.

- `statements.json`: the writer's `/work/statements.json`, byte for byte (its sha256 equals the manifest's
  `output_sha256`).
- `statements.clean.json`: the run's clean-room manifest in the public form the office writes for a save-as run
  (`team` in place of the agent, no prompt text, only its sha256; home and clean-room paths shortened). The runs had
  no save-as, so we built this form from the manifest with the office's own rule.
- `statements.audit.txt`: the run's `office audit` text, with the home directory written as `~`.
- `stage-manifest.json`: the stager's `--map` file, byte for byte.
- `keys.json`: the unit keys staged, byte for byte.

`runs/SHA256SUMS` lists every file under `runs/`.

## Run validity (section 15)

| check | k1 | k2 | k3 |
|---|---|---|---|
| clean-room worker | w1508 | w1509 | w1510 |
| engine | codex | codex | codex |
| `codex_model` | gpt-6.3-astra | gpt-6.3-astra | gpt-6.3-astra |
| effort | high | high | high |
| `brief_sha256` = writer-prompt.md `1dd83932...` | yes | yes | yes |
| `session_ok` | true | true | true |
| `output_sha256` = sha256 of `statements.json` | yes (`540d061b...`) | yes (`9338fee3...`) | yes (`1d681364...`) |
| audit: tool calls / outside /work / network / private /tmp | 9 / 0 / 0 / 0 | 5 / 0 / 0 / 0 | 7 / 0 / 0 / 0 |
| staged files in the manifest = files under the stage dir (sha256, in order) | 25 of 25 | 25 of 25 | 24 of 24 |
| staged-tree digest = `STAGING.md` | yes | yes | yes |
| stage manifest sha256 = `STAGING.md` | yes (`4336c5ad...`) | yes (`9fde33fb...`) | yes (`c965629a...`) |
| keys.json / rows.txt sha256 = `STAGING.md` | yes / yes | yes / yes | yes / yes |
| ids in statements.json = ids staged | 19 = 19 | 19 = 19 | 18 = 18 |

Every run passes, so none is FAILED and none was rerun. The manifests' `prompt_sha256` also equals the sha256 of the
office's clean-room prompt rebuilt from `prompts/worker_clean.md` with the staged file list and the writer brief. That
shows the brief inside the prompt is the pinned one.

k3 stages 18 inputs for 19 unit keys. Its w17 is a `duplicates` group of two keys (cl68,
`broken-advection-superbee-wide-cfl` tv_increase, and its folded spec-file copy), and both keys take w17's statement.
