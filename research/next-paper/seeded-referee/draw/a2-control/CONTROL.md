# Amendment 2: the load control

Written by `../a2_control.py --report` from the records in this directory; do not edit. Not a draw record: these calls enter neither the draw nor any label (PREREG.md, Amendment 2, "Load control").

Each closed base's closing-site label call was rerun once with the same text, harness tree and 8,000,000 heartbeats, with leanrun's wall-clock guard doubled, two jobs at a time. leanrun passes 900 + 5 x items seconds to lean_backend, which kills Lean 120 s later; this script passed 2 x (900 + 5 x items + 120) - 120 through `leanrun._one`, so Lean is killed at twice the original limit (harness/ not edited).

| atom | base | site | entry key | items | Lean killed at, original (s) | in the control (s) | control wall (s) | outcome | load 1/5/15 min at start | at end | CPUs | original 8M call (s, outcome) |
|---|---|---:|---|---:|---:|---:|---:|---|---|---|---:|---|
| O | k1 w15 | 1 | 085b599a3f267b98 | 19 | 1115 | 2230 | 1751.0 | finished: MISMATCH | 1.52 / 2.34 / 4.51 | 5.63 / 6.27 / 5.66 | 4 | 1116.3, wall-clock guard |
| O | k1 w09 | 1 | 8e320eff4b93c1e5 | 19 | 1115 | 2230 | 2234.2 | BatchFailed at the doubled wall-clock guard | 1.52 / 2.34 / 4.51 | 5.72 / 6.02 / 5.75 | 4 | 1116.6, wall-clock guard |
| C | k1 w15 | 1 | a80e692173edd6e4 | 19 | 1115 | 2230 | 1998.6 | finished: MISMATCH | 5.63 / 6.27 / 5.66 | 4.47 / 4.47 / 4.76 | 4 | 1119.6, wall-clock guard |
| C | k1 w09 | 1 | fd5079c4f9f66dc2 | 19 | 1115 | 2230 | 2237.0 | BatchFailed at the doubled wall-clock guard | 5.72 / 6.02 / 5.75 | 3.63 / 3.88 / 4.18 | 4 | 1120.5, wall-clock guard |

Finished within twice the guard: 2 of 4.

Heartbeats used are not exposed by the harness for a batch the guard ends; the cap was 8,000,000 on every call.

System load (1-minute average) sampled every 60 s during the control (78 samples, `load-samples.txt`): 2.17-9.76, mean 4.94.

Run meta (the work-branch HEAD is recorded as data in the records; the merge rebases it, so this page does not print it): {"clean_tree": "git diff --quiet 5698904ad02481e3fcb619dc50c0a7ad0f0838d4 HEAD -- physverify lean research/next-paper/seeded-referee/harness: differs (exit 1): physverify/spec/__init__.py, physverify/spec/__main__.py, physverify/spec/plain.py", "harness_tree": "4258cad3fc5a7dc751b6820d8dbd08e9705f4121", "jobs": 2, "lean_toolchain": "leanprover/lean4:v4.30.0-rc1", "lean_version": "Lean (version 4.30.0-rc1, x86_64-unknown-linux-gnu, toolchain build 714601baf118066cbf3f282361339c6d06665b2a, Release)", "local_changes": 0, "seconds": 1750.9, "start": "2026-12-16T22:29:15Z"}

Reading (fixed in Amendment 2 before the run): the closure is load-sensitive in practice (2 of 4 finished within twice the guard).
