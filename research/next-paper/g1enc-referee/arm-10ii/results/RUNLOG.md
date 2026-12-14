# Private run log, G1-enc arm 10.ii (PREREG-10ii.md sec 4: run id -> bundle, written before each spawn)

Signed: rev3, commit 55ef26ed (rebased as fa564115 by the gate; arm-10ii tree 7b8e5d7b identical), prompt sha256
27d360c3...ea1f, key sha256 e7380669...1c37. Registered order: Codex P, Codex F, Claude P, Claude F.

| run | referee | bundle | staged dir | prompt sha (checked) | worker id | result |
|---|---|---|---|---|---|---|
| 1 | Codex gpt-6.3-astra high | b10p (P) | /tmp/g10ii/run1 | 27d360c3...ea1f @ 2026-12-14T15:18Z | w1401 (spawned 15:18Z) | VALID: manifest engine codex, gpt-6.3-astra, effort high, brief_sha 27d360c3, session_ok, ended 15:22:46Z; review.json sha f6698878..., 29 units in order; audit 15 calls, 0 outside /work, 0 network |
| 2 | Codex gpt-6.3-astra high | b10f (F) | /tmp/g10ii/run2 | 27d360c3...ea1f (stager sec-9 verify) @ 2026-12-14T15:30Z | w1406 (spawned 15:31Z) | VALID: manifest engine codex, gpt-6.3-astra, effort high, brief_sha 27d360c3, session_ok, ended 15:28:14Z; review.json sha 3fbf72e4..., 29 units in order; audit 12 calls, 0 outside /work |
| 3 | Claude claude-opus-5-5 high (account b) | b10p (P) | /tmp/g10ii/run3 | 27d360c3...ea1f (stager sec-9 verify) @ 2026-12-14T15:40Z | w1408 (spawned 15:40Z) | VALID: manifest engine claude, claude-opus-5-5, effort high, brief_sha 27d360c3, session_ok, ended 15:32:48Z; review.json sha afc434a6..., 29 units in order; audit 19 calls, 0 outside /work |
| 4 | Claude claude-opus-5-5 high (account b) | b10f (F) | /tmp/g10ii/run4 | 27d360c3...ea1f (stager sec-9 verify) @ 2026-12-14T15:44Z | w1409 (spawned 15:44Z) | VALID: manifest engine claude, claude-opus-5-5, effort high, brief_sha 27d360c3, session_ok, ended 15:39:31Z; review.json sha b11deb8b..., 29 units in order; audit 26 calls, 0 outside /work |

Correction (2026-12-14, after the runs): the "spawned" / "@" times for runs 2-4 were written by hand and are wrong.
They come out later than the manifest end times. The manifests' times are authoritative. The order of the runs is right
(each run was spawned only after the one before it finished).

Scoring, done ONCE, 2026-12-14 after run 4. Inputs (sha256), copied to /tmp/g10ii-score:
- codex/b10p.json <- w1401  f66988787c07e245870bd72db59d55ac6c2b7b6ad06a27dad35843b91802ea39
- codex/b10f.json <- w1406  3fbf72e4be159dba85b27716b99a750d614ffab169e80a60ed9ea83ca77b62c8
- claude/b10p.json <- w1408 afc434a6f21a6c83591269cda5eb1d7021991ce7f47dc4fc65b5ac7d73d683e3
- claude/b10f.json <- w1409 b11deb8b4ad531ac2b1d3357f766db205c25f21577709d069f2f2c00bf747598
Command (main fa564115): score_10ii.py --reviews codex --second claude --json score-codex-first.json
JSON sha256 e4c2b24808722351fd2d5a16bb1554f027a10dad38873753aa01499e983b9c31.
Both referees: targets 9/9 in P; paired F flagged 0/2; standing 7/7 in F; decoys 0/11 in P and in F; retest 27/27.
Only disagreement: u09 and u18 (ambiguous, nu0-pole). Codex said mismatch, Claude said match. Agreement 0.931, kappa 0.840.
Noticed-but-excused: 0 of 0 misses (no misses, so the lower bound is empty).

Stager output run 1: verified sec 9; 61 files staged; scan 0 hits; every brief path exists.

Stager output run 2 (from w1399 worktree, main lacks rev3 yet): verified sec 9; 61 files staged; scan 0 hits; every brief path exists.

Stager output run 3 (from w1399 worktree): verified sec 9; 61 files staged; scan 0 hits; every brief path exists.

Stager output run 4 (from w1399 worktree): verified sec 9; 61 files staged; scan 0 hits; every brief path exists.
