- 2026-12-11 STEP 3 ENTRY PAPER 2 CROSS-FAMILY READER, EVAL SESSIONS RECORDED + STEP 4 TYPING + STEP 5 MEASURES (follows the STEP 0 entry `20261211T110633Z-p2-cross-family-reader-step0.md`, the STEP 2 predictions entry `20261211T125431Z-p2-cross-family-reader-step2-predictions.md` and the STEP 1 entry `20261211T144559Z-p2-cross-family-reader-step1-pilot.md`, changes none of them; no reader call is made for this entry; changes no earlier reading, verdict, scoring rule, layer-B file, measure or paper number; no interpretation and no comparison with the predictions: the team's C2 check and then the result entry follow): the four eval sessions as run, their manifests, audits and cost, the after-run checks, the typing, the STEP 5 report and one disclosed test change.
  Sessions. One clean-room Codex session per set, STEP 0's commands unchanged, staged from main at caab4c91619472250c0976be200d5f87f33b2e34 (every manifest's `repo_main`: the STEP 1 entry's commit, so after the STEP 2 predictions and the STEP 1 freeze). Run one after another in the order set 4, 3, 1, 2 (the manifests' times). Each session's output and manifest were committed by the office on its worker's branch (one commit each, not on main, so named here by branch and file sha256 only) and are brought here by cherry-pick, unchanged, in set order 1, 2, 3, 4:
  | set | office worker | branch | readings.json sha256 | manifest sha256 |
  |---|---|---|---|---|
  | 1 | w1243 | work/w1243-reading-r1 | 53a7bd254541cf19d669f69a2729ec7f059a500beb2e3fc0e07a331672d2d646 | c68b9cc6c51ea66289807779a0e799a308f1bc36ac831879034bb11618906f70 |
  | 2 | w1244 | work/w1244-reading-r1 | d7c9c0a242225f6aff3d6d26393aa6917441c259ecfdf2d91caa4ae31dccb01d | 4659e231edf565893f5e8373acabbbddcc19d30318602264c2cfc8a60913cf90 |
  | 3 | w1242 | work/w1242-reader-v3 | 8a3657717fcadafa7a56fc19ac3ca7a7e129de9a5a48f0ad65f75f91ff4703a5 | 26810cc950c18deb76ea9e12d48bc00f6e017f2de73d917a4b3ccdc50c6c0baf |
  | 4 | w1241 | work/w1241-reading-r1 | 26c158c76d7fbbe961777802ac24b8e6ccdc5607385286997efaba22f949eb0a | d5f696c15833c7f7ff17743814f19dc9fe2300366fa7972a43c782e94f175096 |
  Each file's bytes equal the same path on its worker's branch (`git show <branch>:<path>`, checked when this entry was written), and each manifest's `output_sha256` equals its readings.json's sha256 (tested). Neither file is edited, ever.
  Manifests (recomputed from the files). Every one: engine codex, codex_model gpt-6.2-sol, effort high, codex_version codex-cli 0.177.0, session_ok true, output readings.json, the three staged files of STEP 0 with their pinned sha256 in STEP 0's order, `measures.manifest_errors` empty. Per set (brief sha256 and prompt sha256 each equal to the STEP 1 entry's fixed value; sets 3-4's prompt equal to the primary manifest's, so neither is VOID):
  | set | brief sha256 | prompt sha256 | staged / started / ended (UTC) | tool calls (naming outside paths) |
  |---|---|---|---|---|
  | 1 | 29d985edf132e03dc6b8e6c4b185634472ef30b0c45472959b4809f5f717b7c6 | ec97a91e37e6e943c11ca5d2867d3f80646043d3c3638b664dc7bf3bcf4bd9b9 | 2026-12-11T15:45:46Z / 2026-12-11T15:45:52Z / 2026-12-11T15:51:01Z | 21 (0) |
  | 2 | 3291f53eff8e93f2421fdd348402c4dceb46bd188a5abe3a8f8c9860f40f5edc | 94ca1ee9207ec35bf63aa4f7968bf60ce460e5140e1fb6b21e6457379734f965 | 2026-12-11T15:51:18Z / 2026-12-11T15:51:23Z / 2026-12-11T15:59:37Z | 28 (0) |
  | 3 | b10d81455aec8b9ba6597c241e9bf5d2b301077ef13e52609a3b46412789b76a | 77b7a38ca60446e3d565368e113cb0c829d36968a65004f3248961e0bfec1f61 | 2026-12-11T15:38:12Z / 2026-12-11T15:38:18Z / 2026-12-11T15:45:37Z | 19 (0) |
  | 4 | 849d22bf828071c55c9971071f93916c51234c0a2e602ccb9fd704cc70816bb6 | 1c709c1285fcf1bbc3d9f08e9307f69e578315950edf8f182fd8d24a690c99ae | 2026-12-11T15:30:09Z / 2026-12-11T15:30:15Z / 2026-12-11T15:37:56Z | 31 (0) |
  Audits. `office audit` was read by the team, not by the worker that wrote this entry: w1241 31 calls, w1242 19, w1243 21, w1244 28; 0 paths outside /work in each. These equal the manifests' `tool_calls` above.
  Cost (a measured row, STEP 1's rule). The office's Codex usage line (owner's ChatGPT plan), as the team read it before and after each session, verbatim:
    `=== SET 4 BEFORE: 2026-12-11T15:30:09Z 5-hour window reset since the last reading, weekly 10% (resets 2026-12-18 00:09 UTC); read 74 min ago`
    `=== SET 4 AFTER (w1241): 2026-12-11T15:38:11Z 5-hour window 8% (resets 2026-12-11 20:30 UTC), weekly 12% (resets 2026-12-18 00:09 UTC); read 0 min ago`
    `=== SET 3 BEFORE: 2026-12-11T15:38:12Z 5-hour window 8% (resets 2026-12-11 20:30 UTC), weekly 12% (resets 2026-12-18 00:09 UTC); read 0 min ago`
    `=== SET 3 AFTER (w1242): 2026-12-11T15:45:45Z 5-hour window 14% (resets 2026-12-11 20:30 UTC), weekly 12% (resets 2026-12-18 00:09 UTC); read 0 min ago`
    `=== SET 1 BEFORE: 2026-12-11T15:45:45Z 5-hour window 14% (resets 2026-12-11 20:30 UTC), weekly 12% (resets 2026-12-18 00:09 UTC); read 0 min ago`
    `=== SET 1 AFTER (w1243): 2026-12-11T15:51:18Z 5-hour window 19% (resets 2026-12-11 20:30 UTC), weekly 13% (resets 2026-12-18 00:09 UTC); read 0 min ago`
    `=== SET 2 BEFORE: 2026-12-11T15:51:18Z 5-hour window 19% (resets 2026-12-11 20:30 UTC), weekly 13% (resets 2026-12-18 00:09 UTC); read 0 min ago`
    `=== SET 2 AFTER (w1244): 2026-12-11T15:59:51Z 5-hour window 27% (resets 2026-12-11 20:30 UTC), weekly 15% (resets 2026-12-18 00:09 UTC); read 0 min ago`
  | set | 5-hour before -> after | weekly before -> after | read before / after (UTC) |
  |---|---|---|---|
  | 4 | reset (no per cent) -> 8% | 10% -> 12% | 15:30:09 (value 74 min old) / 15:38:11 |
  | 3 | 8% -> 14% | 12% -> 12% | 15:38:12 / 15:45:45 |
  | 1 | 14% -> 19% | 12% -> 13% | 15:45:45 / 15:51:18 |
  | 2 | 19% -> 27% | 13% -> 15% | 15:51:18 / 15:59:51 |
  As for the pilot, these are coarse (whole per cent; any other Codex use in the window counts too) and are readings, not estimates. No session hit the usage limit; nothing is under `limit/` or `void/`.
  After-run checks (STEP 0's rule, `measures.session_check` and `measures.load_output`, recomputed from the files): every session usable, none VOID, no mechanical failure, no re-run. Per set, the first session's file used, no parse error, `validate_file` errors empty:
    set 1 (w1243): 42 valid, 0 invalid, 0 missing, 0 duplicate, 0 extra
    set 2 (w1244): 91 valid, 0 invalid, 0 missing, 0 duplicate, 0 extra
    set 3 (w1242): 69 valid, 0 invalid, 0 missing, 0 duplicate, 0 extra
    set 4 (w1241): 84 valid, 0 invalid, 0 missing, 0 duplicate, 0 extra
  Exposed ids (read, in their own row, out of (a)-(d)): set 1 4, set 2 4, set 3 0, set 4 2; their cross-family outcomes are in the report's session rows.
  STEP 4 typing, as STEP 0 says. Every layer-A reading (the cross-family reader on all sets, set 4's r1 and r2, set 3's re-read r1 and r2) is typed by the frozen layer B 52ebb6cfff259f2d20139ff9bea90b59c428263413bd6f09a6864f9f2a53cdcf (headline), and again by the secondary 221fc12182bac72eb74c977c6924528e17caffc2f6015e148c6c16be65cb1562 in its own rows (pinned false). Sets 1-3's A1 and A2 are named claims, not typed. The typed cross-family items are written by the report script to `benchmark/crossfamily/typed/set<N>.primary.json` and `set<N>.secondary.json` (the valid items as `load_output` assembles them). Tested: the frozen layer B still gives `layer_b_v4_r1.json` and `layer_b_v4_r2.json` byte for byte, and the secondary one still moves exactly the three set 4 r1 items the baseline lists.
  STEP 5. `benchmark/crossfamily/report_step5.py` runs `measures.cross_report` and `measures.report_text` unchanged and writes `benchmark/crossfamily/out/REPORT_STEP5.md`: the session table, the session rows with the exposed ids, every comparison row in both typings (pinned flag, labels verbatim, (a) with its Wilson interval and 3x3 table, (b), (c), (c') and (d) lists), (a) on each within-family pair's own ids with both Wilson intervals and whether they overlap (the input of STEP 0's rule; the report says nothing about which rate is lower), the (c) and (c') ids for C2 in two separate tables (each id once, with each row that lists it, its sentence and view fields, and the cross-family reading next to every compared reader's reading as written), and `measures.report_text` verbatim. No total across sets. `--check` reproduces every file (tested). Counts from the report, primary typing (the secondary typing's are in the report):
    set 1 vs A1: (a) 29/38, (c) 6, (c') 3, (d) 27 [pinned: false]
    set 1 vs A2: (a) 10/13, (c) 2, (c') 1, (d) 10 [pinned: false]
    set 2 vs A1: (a) 78/87, (c) 0, (c') 1, (d) 78 [pinned: false]
    set 2 vs A2: (a) 15/18, (c) 0, (c') 0, (d) 15 [pinned: false]
    set 3 vs re-read r1: (a) 68/69, (c) 0, (c') 0, (d) 68 [pinned: true]
    set 3 vs re-read r2: (a) 69/69, (c) 0, (c') 0, (d) 68 [pinned: true]
    set 3 vs A1: (a) 66/69, (c) 1, (c') 0, (d) 66 [pinned: false]
    set 3 vs A2: (a) 11/12, (c) 0, (c') 0, (d) 11 [pinned: false]
    set 4 vs r1: (a) 82/82, (c) 0, (c') 0, (d) 78 [pinned: true]
    set 4 vs r2: (a) 81/82, (c) 0, (c') 1, (d) 78 [pinned: true]
  C2 work list: 9 distinct (c) ids and 6 distinct (c') ids over every row of both typings (the report's two tables). Each row carries the measured difference "model + CLI + effort (gpt-6.2-sol via Codex CLI at effort high vs claude-opus-5-5 via Claude Code at effort medium)". These are counts, not findings: agreement is not correctness, no specialist read any sentence, and only the team's C2 check gives a (c) or (c') id a verdict.
  Disclosed test change. STEP 1's `tests/test_crossfamily.py::test_out_holds_only_the_dev_pilot_until_the_eval_sessions` (out/ holds only dev/) is replaced (not deleted) by `test_out_holds_the_dev_pilot_and_the_four_eval_sessions`: `benchmark/crossfamily/out/` holds dev/ and set1..set4, each with exactly readings.json and readings.json.clean.json, all ten pinned by sha256, plus the generated `REPORT_STEP5.md`. No other existing test changed.
  What follows. The team's C2 check (a written verdict per (c) id, and per (c') id in its own table, labelled "checked by the team, no specialist"), committed before the result entry; then the result entry, which reads this report against the STEP 2 predictions. Nothing here edits the paper.
  Code (sha256 at this entry). `benchmark/crossfamily/measures.py` 8023f1694944af33d968e2f15b588b535773ffbcd4cee74364071cb6490f9ea8 (unchanged since STEP 1), `benchmark/crossfamily/staging.py` 7a53d0bbc0d5c6cde96af17b12241d420094b0bdee775cb864ecc2394bb396fe (unchanged, frozen), `benchmark/crossfamily/report_step5.py` (new; its sha256 and the report's are pinned in `tests/test_p2_crossfamily_step3.py`, which also checks every number of this entry against the files).
