# Independent target for the Rusanov flagship (W9)

The write-up (prompt, inputs, model, result, differences) is `../independent-target.md`.

- `codex_inputs/`: the only files the blind session had (`paper.tex` excerpt, `INSTRUCTIONS.md`).
- `codex_target.lean`, `codex_last_message.txt`, `codex_events.jsonl`: its output and full event log, verbatim.
- `RusanovFlagship.lean`: imports the generated u7 gluing module, pastes the target, proves it from `u7_monotone3`.
- `run.sh`: regenerates and sha-checks the generated file, compiles it to an .olean outside the repo, checks the
  flagship file. `run.log`: the accepted run.
