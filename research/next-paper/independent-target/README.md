# Independent target for the Rusanov flagship (W9)

The write-up (prompt, inputs, model, result, differences) is `../independent-target.md`.

- `codex_inputs/`: the only files the blind session had (`paper.tex` excerpt, `INSTRUCTIONS.md`).
- `codex_target.lean`, `codex_last_message.txt`, `codex_events.jsonl`: its output and full event log, verbatim.
- `RusanovFlagship.lean`: imports the generated u7 gluing module, pastes the target, proves it from `u7_monotone3`.
- `run.sh`: regenerates and sha-checks the generated file, compiles it to an .olean outside the repo, checks the
  flagship file. `run.log`: the accepted run.
- `clean/`: the same blind step rerun in the clean-room sandbox (same two inputs, same prompt).
  - `target.lean`: its output, verbatim (sha256 = the manifest's `output_sha256`).
  - `manifest.json`: the run's manifest. Two fields are redacted: `owner`, and the host paths the inputs were
    copied from. Their sha256s are kept, and they equal `codex_inputs/`.
  - `audit.txt`: the sandbox audit.
  - `w1369.jsonl`: the session's event log. It was transcribed, not copied. Its two `cat` outputs hash to the
    manifest's input sha256s, and its final message holds the target with `output_sha256`.
  - `Equiv.lean` + `equiv.log`: both targets pasted verbatim, the clean one with its namespace renamed, and
    `clean_iff_first : CleanTarget.target ↔ IndependentTarget.target`.
