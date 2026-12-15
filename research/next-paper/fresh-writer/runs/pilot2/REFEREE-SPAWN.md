# Pilot 2 (run s2): the referee spawn commands

Run by the team, not by this commit. Nothing below has been run.

| bundle id | units | bytes | brief sha256 (`briefs/<bundle id>.md`, = `bundle-map.json` `brief_sha256`) |
|---|---:|---:|---|
| r453239 | 10 | 52898 | `51198a78b072f9964d47173c8322f5c20d84be546f6a0f6c447111ed3a76b4b4` |

As `referee_bundles.py --bundle` printed them (the build with `--out /home/quetictech/office-persist/rbx`), verbatim:

```
spawn (not run here; one run per rater and bundle, review.json to referees/<bundle id>/<rater>/):
  # bundle r453239: 10 units, 52898 bytes
  office spawn --clean --codex --codex-model gpt-6.3-astra --codex-effort high --title 'Lean statement review' --output review.json --task-file /home/quetictech/dev/office/worktrees/w1460/research/next-paper/fresh-writer/runs/pilot2/briefs/r453239.md --file /home/quetictech/office-persist/rbx/r453239/common --file /home/quetictech/office-persist/rbx/r453239/bundles
  office spawn --clean --title 'Lean statement review' --output review.json --task-file /home/quetictech/dev/office/worktrees/w1460/research/next-paper/fresh-writer/runs/pilot2/briefs/r453239.md --file /home/quetictech/office-persist/rbx/r453239/common --file /home/quetictech/office-persist/rbx/r453239/bundles
```

Note: the `--task-file` path is the build worktree's copy of the brief. That worktree may be gone when the team runs
these; the same file is `research/next-paper/fresh-writer/runs/pilot2/briefs/r453239.md` in any checkout holding this
commit. Whichever path is used, its sha256 must be the one in the table (section 10 (f): the clean-room manifest's brief
sha256 must equal the bundle's, else the run is FAILED).
