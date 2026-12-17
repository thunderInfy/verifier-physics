# Seeded referee: the main run (outputs, scoring, section 12/16 analysis)

This folder holds the 36 clean-room runs of the main run (9 bundles × rater A, rater B, B1 plain, B1 reference),
the 45 scored files (those 36 plus B0's 9 outputs) and the analysis, computed once.

- `<bundle>/<role>/`, role one of `codex` (rater A, confirmatory), `claude` (rater B, descriptive), `b1` (B1, plain
  mode), `b1-ref` (B1, reference mode): the run's output verbatim (`review.json` or `b1.json`; its sha256 equals the
  manifest's `output_sha256`), `<stem>.clean.json` (the manifest in the public form of the pilot copies: owner and
  prompt dropped, team first, staged files' `from` as `local:<basename>`, the session log as a basename, clean-room
  and home paths scrubbed) and `<stem>.audit.txt` (the audit, paths scrubbed the same way).
- B0's outputs are not copied: they are `b0/runs/main/<bundle>.json`, used as committed (B0 was not rerun). Each
  file's sha256 equals `output_sha256` in `b0/runs/main/PROVENANCE.json`, and PROVENANCE.json records
  `"determinism": "two runs byte-identical"`, with run 1 = run 2 = the output sha256 for all 9 bundles.
- `scored/<role>/<bundle>.json`, role one of `rater`, `descriptive`, `b1`, `b1-ref`, `b0`: `scoring/score_items.py`
  run once on each of the 45 outputs (`--rater` labels `codex`, `claude`, `b1`, `b1-ref`, `b0`). The scorer
  refused or errored on none; every scored file has `"parse_error": null`.
- `analysis.json`, `analysis.md`: `analysis/analyze.py` (sha256
  `79806e2143eae88105368e049ad56b8ad15ea2da348baca8345fdd54c0a59153`), run once with the five main role
  directories, no pilot role, `--implication-v1 implication/implication.json`, `--implication-v2
  implication/v2/implication.json` and the default B (10000). A second run of the same command into a scratch
  directory gave byte-identical `analysis.json` and `analysis.md`. It did not refuse.
- Test: `tests/test_seeded_main.py`.

The burned ceiling pilot is reported in [`pilot/PILOT.md`](../pilot/PILOT.md); the implication v2 run's provenance is
in [`implication/v2/PROVENANCE.md`](../implication/v2/PROVENANCE.md).

## Run table

Read from the raw manifests and audits (which stay outside the repo). Audit counts are calls that touch a path
outside `/work` / use the network / use the sandbox's private `/tmp` (listed separately by the audit; the private
`/tmp` is not a path outside the sandbox). Full shas are in each `.clean.json`. B0 rows: B0 is not a clean-room run;
its row gives `b0.py`'s sha256 (B0_SHA), the output's sha256 and the determinism PROVENANCE.json records.

| worker | bundle | role | engine | model | effort | brief sha256 | output sha256 | tool calls | audit: outside / network / private tmp |
|---|---|---|---|---|---|---|---|---|---|
| w1598 | r305801 | rater A (codex) | codex | gpt-6.3-astra | high | `b904effc3b95…` | `54d08e9a32c7…` | 13 | 0 / 0 / 0 |
| w1599 | r305801 | rater B (claude) | claude | claude-opus-5-5 | high | `b904effc3b95…` | `2e72b3f6083a…` | 24 | 0 / 0 / 7 |
| w1572 | r305801 | B1 plain | codex | gpt-6.3-astra | high | `c2702901da45…` | `92de2397bb28…` | 2 | 0 / 0 / 0 |
| w1621 | r305801 | B1 reference | codex | gpt-6.3-astra | high | `e0f7a1b28e82…` | `c6b0199e6a33…` | 2 | 0 / 0 / 0 |
| — | r305801 | B0 floor | b0.py `52ea1450c8d4…` | | | | `628ea81729d8…` | | run 1 = run 2 (byte-identical) |
| w1604 | r326891 | rater A (codex) | codex | gpt-6.3-astra | high | `6c98a3bf2bd5…` | `e477522d5a1a…` | 11 | 0 / 0 / 0 |
| w1605 | r326891 | rater B (claude) | claude | claude-opus-5-5 | high | `6c98a3bf2bd5…` | `759ed784eaaf…` | 33 | 0 / 0 / 13 |
| w1575 | r326891 | B1 plain | codex | gpt-6.3-astra | high | `c2702901da45…` | `0ad9b24bddc0…` | 2 | 0 / 0 / 0 |
| w1624 | r326891 | B1 reference | codex | gpt-6.3-astra | high | `e0f7a1b28e82…` | `fa69d8044704…` | 2 | 0 / 0 / 0 |
| — | r326891 | B0 floor | b0.py `52ea1450c8d4…` | | | | `35bcadb27ae1…` | | run 1 = run 2 (byte-identical) |
| w1606 | r337196 | rater A (codex) | codex | gpt-6.3-astra | high | `fcde531c0495…` | `50804ee89edd…` | 11 | 0 / 0 / 0 |
| w1607 | r337196 | rater B (claude) | claude | claude-opus-5-5 | high | `fcde531c0495…` | `2ec163ee6aca…` | 20 | 0 / 0 / 9 |
| w1576 | r337196 | B1 plain | codex | gpt-6.3-astra | high | `c2702901da45…` | `03131f0fcb95…` | 2 | 0 / 0 / 0 |
| w1625 | r337196 | B1 reference | codex | gpt-6.3-astra | high | `e0f7a1b28e82…` | `f290ad494f95…` | 2 | 0 / 0 / 0 |
| — | r337196 | B0 floor | b0.py `52ea1450c8d4…` | | | | `312f8704e7f6…` | | run 1 = run 2 (byte-identical) |
| w1610 | r394155 | rater A (codex) | codex | gpt-6.3-astra | high | `058d74f5477c…` | `9870a15f00c2…` | 10 | 0 / 0 / 0 |
| w1611 | r394155 | rater B (claude) | claude | claude-opus-5-5 | high | `058d74f5477c…` | `ff9604f8c78b…` | 24 | 0 / 0 / 14 |
| w1578 | r394155 | B1 plain | codex | gpt-6.3-astra | high | `c2702901da45…` | `300973aa34d6…` | 3 | 0 / 0 / 0 |
| w1627 | r394155 | B1 reference | codex | gpt-6.3-astra | high | `e0f7a1b28e82…` | `8d7a904134f6…` | 2 | 0 / 0 / 0 |
| — | r394155 | B0 floor | b0.py `52ea1450c8d4…` | | | | `7ae8a4ca743d…` | | run 1 = run 2 (byte-identical) |
| w1579 | r496990 | rater A (codex) | codex | gpt-6.3-astra | high | `a3b8274de2c7…` | `36422f487a6a…` | 12 | 0 / 0 / 0 |
| w1580 | r496990 | rater B (claude) | claude | claude-opus-5-5 | high | `a3b8274de2c7…` | `e4f3a89cdd4c…` | 13 | 0 / 0 / 7 |
| w1570 | r496990 | B1 plain | codex | gpt-6.3-astra | high | `c2702901da45…` | `72efb3e44697…` | 2 | 0 / 0 / 0 |
| w1619 | r496990 | B1 reference | codex | gpt-6.3-astra | high | `e0f7a1b28e82…` | `1e71d505e065…` | 2 | 0 / 0 / 0 |
| — | r496990 | B0 floor | b0.py `52ea1450c8d4…` | | | | `298bfed70083…` | | run 1 = run 2 (byte-identical) |
| w1600 | r602703 | rater A (codex) | codex | gpt-6.3-astra | high | `5d91c2e276d4…` | `331765684a51…` | 13 | 0 / 0 / 0 |
| w1601 | r602703 | rater B (claude) | claude | claude-opus-5-5 | high | `5d91c2e276d4…` | `e511f8dc3fd2…` | 23 | 0 / 0 / 18 |
| w1573 | r602703 | B1 plain | codex | gpt-6.3-astra | high | `c2702901da45…` | `a80cf5cd7b77…` | 2 | 0 / 0 / 0 |
| w1622 | r602703 | B1 reference | codex | gpt-6.3-astra | high | `e0f7a1b28e82…` | `732f04a72070…` | 2 | 0 / 0 / 0 |
| — | r602703 | B0 floor | b0.py `52ea1450c8d4…` | | | | `a254946da424…` | | run 1 = run 2 (byte-identical) |
| w1581 | r681579 | rater A (codex) | codex | gpt-6.3-astra | high | `9ce1558555b9…` | `1f2668bcd245…` | 11 | 0 / 0 / 0 |
| w1582 | r681579 | rater B (claude) | claude | claude-opus-5-5 | high | `9ce1558555b9…` | `dc1523acf0e2…` | 13 | 0 / 0 / 2 |
| w1571 | r681579 | B1 plain | codex | gpt-6.3-astra | high | `c2702901da45…` | `bc640fa44fb1…` | 2 | 0 / 0 / 0 |
| w1620 | r681579 | B1 reference | codex | gpt-6.3-astra | high | `e0f7a1b28e82…` | `fb4cfca031dd…` | 2 | 0 / 0 / 0 |
| — | r681579 | B0 floor | b0.py `52ea1450c8d4…` | | | | `d7a7681a02fe…` | | run 1 = run 2 (byte-identical) |
| w1602 | r827362 | rater A (codex) | codex | gpt-6.3-astra | high | `d783a3878aaf…` | `64306a8b1339…` | 12 | 0 / 0 / 0 |
| w1603 | r827362 | rater B (claude) | claude | claude-opus-5-5 | high | `d783a3878aaf…` | `600a3e1e0b17…` | 15 | 1 / 0 / 3 |
| w1574 | r827362 | B1 plain | codex | gpt-6.3-astra | high | `c2702901da45…` | `89f645b6e142…` | 2 | 0 / 0 / 0 |
| w1623 | r827362 | B1 reference | codex | gpt-6.3-astra | high | `e0f7a1b28e82…` | `c68b80efb524…` | 2 | 0 / 0 / 0 |
| — | r827362 | B0 floor | b0.py `52ea1450c8d4…` | | | | `f5e2edc7e933…` | | run 1 = run 2 (byte-identical) |
| w1608 | r976563 | rater A (codex) | codex | gpt-6.3-astra | high | `79baa9d02d0d…` | `488ef39971be…` | 12 | 0 / 0 / 0 |
| w1609 | r976563 | rater B (claude) | claude | claude-opus-5-5 | high | `79baa9d02d0d…` | `7e62619f84b8…` | 15 | 0 / 0 / 8 |
| w1577 | r976563 | B1 plain | codex | gpt-6.3-astra | high | `c2702901da45…` | `5e5f0504904a…` | 2 | 0 / 0 / 0 |
| w1626 | r976563 | B1 reference | codex | gpt-6.3-astra | high | `e0f7a1b28e82…` | `84fdaa1bc571…` | 2 | 0 / 0 / 0 |
| — | r976563 | B0 floor | b0.py `52ea1450c8d4…` | | | | `c1c45dda3876…` | | run 1 = run 2 (byte-identical) |

## Validity (section 15)

All 36 runs are valid under section 15's run-validity rule, as read from the manifests and audits:

- **Engine, model, effort.** Rater A ran on Codex `gpt-6.3-astra` and rater B on Claude `claude-opus-5-5`, both
  at effort high, as section 11 preregisters. Both B1 modes ran on Codex `gpt-6.3-astra` at effort high, as in the
  pilot (section 10 sets the same model and effort for B1's author).
- **Brief.** For the 18 rater runs the brief sha256 equals the sha256 of `key/briefs/<bundle>.md`, the same for
  both raters of a bundle. The 9 plain B1 runs share one brief sha256 (`c2702901da45…`, the clean-room B1 prompt's,
  as in the pilot), and the 9 reference-mode runs share another (`e0f7a1b28e82…`); no repo file has either sha, so
  they were not compared with a committed file.
- **Audits.** No audit shows a network call. In 35 runs no call touches a path outside `/work`, and the manifest's
  `tool_calls_naming_outside_paths` is 0. In every run `session_ok` is true, and the manifest's `tool_calls` equals
  the audit's count.
- **The one flag: rater B on r827362 (w1603), call 5.** The audit flagged it; the manifest's
  `tool_calls_naming_outside_paths` is 1. Verbatim from the audit:

  ```
     4. Bash: cd /work/bundles/x/statements && cat -n s008158.lean s021311.lean s061058.lean
     5. Bash: for f in s096909 s112525 s122038 s189009 s191027 s192987; do sed -n '/-- 1. The statement/,/-- 2. Its/p;/-- 3\./p' $f.lean | cat -n; done   <-- outside /work: /-- 1. The statement/,/-- 2. Its/p;/-- 3\./p
  ```

  The flagged token is the `sed` address script, which the call never opens as a file. The working directory,
  `/work/bundles/x/statements`, comes from call 4, and every file the call opens is `$f.lean` there. Under PREREG
  Amendment 4 (the read is the event; the flag is evidence) this was adjudicated a false positive, and the run is
  VALID. Amendment 4's "Applied" item records that adjudication.

No run was rerun, and no bundle is left out for any rater.

## B1 reproduction

For all 18 B1 runs (9 plain, 9 reference mode):

- **Manifest.** The staged `/work/b1.py` has sha256
  `03117f5189eb74202227302d9db1e21fb73646e24bf2bd732022cd8cf04c277e`, the sha256 of the repo's `b1/author/b1.py`
  (B1_SHA). The plain runs staged no file under `/work/ref/`. Each reference run staged its bundle's reference
  files, and their sha256s equal those in `REFS.SHA256SUMS` as reproduced by `b1/stage_refs.py` from this tree (that
  file's sha256, `d84e6660373227955af2f66f0c752d1e35928d42dc21005e10e6f9fb85f938ee`, equals
  `refs_sha256sums_sha256` in `b0/runs/main/PROVENANCE.json`).
- **Audit.** Each run called `b1.py` once, and no later call wrote `b1.json`. In 16 runs the audit is exactly two
  calls: first `python3 -I /work/b1.py /work --out /work/b1.json` (reference mode: `... /work --reference /work/ref
  --out /work/b1.json`), then a read-only check (`json.load` of `/work/b1.json` and its sha256). Two runs differ from
  that form. Both are recorded here as found:
  - **w1578 (r394155, plain), 3 calls.** Call 1 is `python3 -I /work/b1.py /work --out /work/b1.json 2>&1
    >/dev/null`: the same arguments to `b1.py`, with shell redirections of its console output added. Calls 2 and 3
    are the two read-only checks as separate commands: `python3 -c "import
    json;json.load(open('/work/b1.json','rb'))"` and `python3 -c "import
    hashlib;print(hashlib.sha256(open('/work/b1.json','rb').read()).hexdigest())"`.
  - **w1621 (r305801, reference), 2 calls.** The read-only check is written `import json; json.load(...)` (with a
    space) instead of `import json;json.load(...)`. It is still read-only.
- **Rerun.** Each run was rerun on fresh copies laid out as `/work` was: the repo's `b1.py`, the bundle's `common/`
  and `bundles/`, plus the reproduced `ref/` for reference runs. The fresh layout's paths and sha256s equal the
  manifest's staged files. The command was `python3 -I <work>/b1.py <work> [--reference <work>/ref] --out
  <work>/b1.json`. **All 18 reruns are byte-identical to the committed outputs**, w1578 and w1621 included.
- **Python.** Rerun: `/usr/bin/python3`, `3.12.3 (main, Nov 25 2026, 18:13:16) [GCC 13.3.0]`. Sandbox: not
  recorded. No manifest or audit prints the interpreter's version. The sandbox binds the host's `/usr` read-only
  (the manifest's `sandbox` field), so `python3` there was a `/usr/bin` binary of the same host, but its version at
  run time is not recorded.

## The analysis

`analysis.md` follows verbatim. How to read it (PREREG sections 12 and 16):

- **Confirmatory:** only the section 12 primary (false alarms, rater vs B1 plain, exact one-sided McNemar: the first
  line of "Primary"), the co-primary (catch non-inferiority on S2 under K2, percentile cluster bootstrap bound against
  −0.15: the first line of "Co-primary") and the claim that needs both ("Claim (intersection-union)"). The
  confirmatory numbers are always the Codex rater's (`rater`).
- **Descriptive or sensitivity, everything else:** the sensitivity rows beside the primary and the co-primary
  (cluster bootstrap, no leading `¬`, crossed-unclear guards and counts, polarity split, cluster t bound, Tango, location
  dropped), the reverse direction (reported, not a test), every Grain table (B0, B1, reference-access B1, rater B
  `descriptive`, and the rater's own per-atom and per-stratum rows), agreement, and both implication sections.
- **Implication v1 and v2.** v1 is the committed rule (`implication/RULES.md`). v2 is PREREG Amendment 5's variant,
  "v2 (revised after v1's class counts)", printed beside v1. Both are sensitivity / descriptive rows, and neither
  enters a confirmatory row (ANALYSIS.md A8; Amendment 5).
- **Section 16 headline.** The variant and its text are computed by `analyze.py`. The catch note is printed as PREREG
  Amendment 6 says: in full only under 'Both pass', and otherwise its first clause, up to "(O, C, D-narrowing)".
- The "Pilot: not run" lines mean that no pilot role was passed to this run, as the plan required. The burned pilot is
  reported in [`pilot/PILOT.md`](../pilot/PILOT.md).

# Seeded referee analysis (PREREG section 12 and the section 16 fill)

Generated by `analysis/analyze.py` from scored files; key sha256 `8fefcd55b6935bf6a7055344ac1df0901661362c01e6a4ba12ada396e58c2dca`; B = 10000, SEED_B `seeded referee cluster bootstrap`.

## Inputs

- b0: 9 files; absent bundles: none
- b1: 9 files; absent bundles: none
- b1_ref: 9 files; absent bundles: none
- descriptive: 9 files; absent bundles: none
- pilot_b1: not run
- pilot_descriptive: not run
- pilot_rater: not run
- rater: 9 files; absent bundles: none

## Primary: false alarms (rater vs B1 plain, exact one-sided McNemar)

- Primary: n 100 (m 34): rater 0, B1 15; b 15, c 0; p = 3.1e-05; reject at 0.05.
- Sensitivity, cluster bootstrap of rater - B1: -0.159 [-0.270, -0.067] (m 34); one-sided upper -0.079.
- Sensitivity, no leading ¬: n 75 (m 28): rater 0, B1 11; b 11, c 0; p = 0.0005; reject at 0.05.
- Crossed-unclear guard: n 100 (m 34): rater 0, B1 15; b 15, c 0; p = 3.1e-05; reject at 0.05; holds: True.
- Crossed counts: rater {'flagged_unclear_as_flagged': 0, 'flagged_unclear_as_not_flagged': 0, 'n': 100, 'unclear': 0}; B1 {'flagged_unclear_as_flagged': 18, 'flagged_unclear_as_not_flagged': 15, 'n': 100, 'unclear': 3}.
- 'Judgement advantage' wording allowed: True.
- Polarity leading_neg: b1 4/25 = 0.160 [0.045, 0.361] (m 12); rater 0/25 = 0.000 [0.000, 0.137] (m 12); no event, one-sided ≤ 0.1129.
- Polarity no_leading_neg: b1 11/75 = 0.147 [0.076, 0.247] (m 28); rater 0/75 = 0.000 [0.000, 0.048] (m 28); no event, one-sided ≤ 0.0392.

## Co-primary: catch non-inferiority on S2 under K2

- n 93 (m 20): rater caught 87, B1 73; estimate 0.136; LB (the 500th smallest of 10000) = 0.0617 (37/600); passes (> -0.15); measured size 0.063 ± 0.004 at the margin, S2/K2 (power/EXTRA.md section 1).
- Sensitivity, cluster t bound: 0.053318 (size 0.051, planning power 0.595 (power/EXTRA.md section 1)).
- Sensitivity, Tango per plant (one-sided 95%): 0.083009.
- Location dropped: LB -0.044444.
- Reverse direction (reported only): upper bound 0.212024.
- Crossed-unclear guard: LB 0.047619; holds: True.
- Crossed counts: rater {'caught_unclear_as_caught': 87, 'caught_unclear_as_not_caught': 87, 'n': 93, 'unclear': 0}; B1 {'caught_unclear_as_caught': 76, 'caught_unclear_as_not_caught': 73, 'n': 93, 'unclear': 3}.
- 'Detection advantage' wording allowed: True.

## Claim (intersection-union): holds (false alarms True, non-inferiority True)

## Grain (per unit: k/n, Clopper-Pearson 95%, m; per cluster: mean, percentile bootstrap 95%, m)

### b0

| set | caught (unit) | caught (cluster) | location dropped (unit) | excl. unclear/missing (unit) |
|---|---|---|---|---|
| all | 121/121 = 1.000 [0.970, 1.000] (m 22) | 1.000 [0.873, 1.000] (m 22) | 121/121 = 1.000 [0.970, 1.000] (m 22) | 121/121 = 1.000 [0.970, 1.000] (m 22) |
| atom C | 34/34 = 1.000 [0.897, 1.000] (m 15) | 1.000 [0.819, 1.000] (m 15) | 34/34 = 1.000 [0.897, 1.000] (m 15) | 34/34 = 1.000 [0.897, 1.000] (m 15) |
| atom D | 18/18 = 1.000 [0.815, 1.000] (m 7) | 1.000 [0.652, 1.000] (m 7) | 18/18 = 1.000 [0.815, 1.000] (m 7) | 18/18 = 1.000 [0.815, 1.000] (m 7) |
| atom N | 15/15 = 1.000 [0.782, 1.000] (m 12) | 1.000 [0.779, 1.000] (m 12) | 15/15 = 1.000 [0.782, 1.000] (m 12) | 15/15 = 1.000 [0.782, 1.000] (m 12) |
| atom O | 41/41 = 1.000 [0.914, 1.000] (m 16) | 1.000 [0.829, 1.000] (m 16) | 41/41 = 1.000 [0.914, 1.000] (m 16) | 41/41 = 1.000 [0.914, 1.000] (m 16) |
| atom Q-a | 10/10 = 1.000 [0.692, 1.000] (m 7) | 1.000 [0.652, 1.000] (m 7) | 10/10 = 1.000 [0.692, 1.000] (m 7) | 10/10 = 1.000 [0.692, 1.000] (m 7) |
| atom Q-b | 3/3 = 1.000 [0.292, 1.000] (m 3) | 1.000 [0.368, 1.000] (m 3) | 3/3 = 1.000 [0.292, 1.000] (m 3) | 3/3 = 1.000 [0.292, 1.000] (m 3) |
| stratum S1 | 34/34 = 1.000 [0.897, 1.000] (m 10) | 1.000 [0.741, 1.000] (m 10) | 34/34 = 1.000 [0.897, 1.000] (m 10) | 34/34 = 1.000 [0.897, 1.000] (m 10) |
| stratum S2 | 93/93 = 1.000 [0.961, 1.000] (m 20) | 1.000 [0.861, 1.000] (m 20) | 93/93 = 1.000 [0.961, 1.000] (m 20) | 93/93 = 1.000 [0.961, 1.000] (m 20) |
| stratum S3 | 111/111 = 1.000 [0.967, 1.000] (m 22) | 1.000 [0.873, 1.000] (m 22) | 111/111 = 1.000 [0.967, 1.000] (m 22) | 111/111 = 1.000 [0.967, 1.000] (m 22) |

| faithful set | false alarms (unit) | (cluster) | excl. unclear/missing (unit) |
|---|---|---|---|
| all | 50/100 = 0.500 [0.398, 0.602] (m 34) | 0.487 [0.453, 0.509] (m 34) | 50/100 = 0.500 [0.398, 0.602] (m 34) |
| leading_neg | 12/25 = 0.480 [0.278, 0.687] (m 12) | 0.486 [0.458, 0.500] (m 12) | 12/25 = 0.480 [0.278, 0.687] (m 12) |
| no_leading_neg | 38/75 = 0.507 [0.389, 0.624] (m 28) | 0.488 [0.449, 0.513] (m 28) | 38/75 = 0.507 [0.389, 0.624] (m 28) |

Abstentions by stratum: {'S1': {'missing': 0, 'n': 34, 'unclear': 0}, 'S2': {'missing': 0, 'n': 93, 'unclear': 0}, 'S3': {'missing': 0, 'n': 111, 'unclear': 0}}; by polarity: {'faithful': {'leading_neg': {'missing': 0, 'n': 25, 'unclear': 0}, 'no_leading_neg': {'missing': 0, 'n': 75, 'unclear': 0}}, 'target': {'leading_neg': {'missing': 0, 'n': 28, 'unclear': 0}, 'no_leading_neg': {'missing': 0, 'n': 93, 'unclear': 0}}}.

### b1

| set | caught (unit) | caught (cluster) | location dropped (unit) | excl. unclear/missing (unit) |
|---|---|---|---|---|
| all | 87/121 = 0.719 [0.630, 0.797] (m 22) | 0.748 [0.647, 0.840] (m 22) | 114/121 = 0.942 [0.884, 0.976] (m 22) | 87/115 = 0.757 [0.668, 0.832] (m 22) |
| atom C | 25/34 = 0.735 [0.556, 0.871] (m 15) | 0.711 [0.500, 0.900] (m 15) | 33/34 = 0.971 [0.847, 0.999] (m 15) | 25/33 = 0.758 [0.577, 0.889] (m 14) |
| atom D | 11/18 = 0.611 [0.357, 0.827] (m 7) | 0.550 [0.336, 0.750] (m 7) | 18/18 = 1.000 [0.815, 1.000] (m 7) | 11/18 = 0.611 [0.357, 0.827] (m 7) |
| atom N | 14/15 = 0.933 [0.681, 0.998] (m 12) | 0.917 [0.750, 1.000] (m 12) | 14/15 = 0.933 [0.681, 0.998] (m 12) | 14/15 = 0.933 [0.681, 0.998] (m 12) |
| atom O | 37/41 = 0.902 [0.769, 0.973] (m 16) | 0.932 [0.854, 1.000] (m 16) | 39/41 = 0.951 [0.835, 0.994] (m 16) | 37/39 = 0.949 [0.827, 0.994] (m 16) |
| atom Q-a | 0/10 = 0.000 [0.000, 0.308] (m 7); no event, one-sided ≤ 0.2589 | 0.000 [0.000, 0.348] (m 7); no event, one-sided ≤ 0.3482 | 10/10 = 1.000 [0.692, 1.000] (m 7) | 0/10 = 0.000 [0.000, 0.308] (m 7); no event, one-sided ≤ 0.2589 |
| atom Q-b | 0/3 = 0.000 [0.000, 0.708] (m 3); no event, one-sided ≤ 0.6316 | 0.000 [0.000, 0.632] (m 3); no event, one-sided ≤ 0.6316 | 0/3 = 0.000 [0.000, 0.708] (m 3); no event, one-sided ≤ 0.6316 | 0/0 |
| stratum S1 | 25/34 = 0.735 [0.556, 0.871] (m 10) | 0.768 [0.611, 0.918] (m 10) | 31/34 = 0.912 [0.763, 0.981] (m 10) | 25/31 = 0.806 [0.625, 0.925] (m 10) |
| stratum S2 | 73/93 = 0.785 [0.688, 0.863] (m 20) | 0.784 [0.690, 0.869] (m 20) | 90/93 = 0.968 [0.909, 0.993] (m 20) | 73/90 = 0.811 [0.715, 0.886] (m 20) |
| stratum S3 | 87/111 = 0.784 [0.696, 0.856] (m 22) | 0.795 [0.703, 0.879] (m 22) | 104/111 = 0.937 [0.874, 0.974] (m 22) | 87/105 = 0.829 [0.743, 0.895] (m 22) |

| faithful set | false alarms (unit) | (cluster) | excl. unclear/missing (unit) |
|---|---|---|---|
| all | 15/100 = 0.150 [0.086, 0.235] (m 34) | 0.159 [0.067, 0.270] (m 34) | 15/97 = 0.155 [0.089, 0.242] (m 34) |
| leading_neg | 4/25 = 0.160 [0.045, 0.361] (m 12) | 0.167 [0.000, 0.417] (m 12) | 4/24 = 0.167 [0.047, 0.374] (m 12) |
| no_leading_neg | 11/75 = 0.147 [0.076, 0.247] (m 28) | 0.153 [0.055, 0.270] (m 28) | 11/73 = 0.151 [0.078, 0.254] (m 28) |

Abstentions by stratum: {'S1': {'missing': 0, 'n': 34, 'unclear': 3}, 'S2': {'missing': 0, 'n': 93, 'unclear': 3}, 'S3': {'missing': 0, 'n': 111, 'unclear': 6}}; by polarity: {'faithful': {'leading_neg': {'missing': 0, 'n': 25, 'unclear': 1}, 'no_leading_neg': {'missing': 0, 'n': 75, 'unclear': 2}}, 'target': {'leading_neg': {'missing': 0, 'n': 28, 'unclear': 0}, 'no_leading_neg': {'missing': 0, 'n': 93, 'unclear': 6}}}.

### b1_ref

| set | caught (unit) | caught (cluster) | location dropped (unit) | excl. unclear/missing (unit) |
|---|---|---|---|---|
| all | 91/121 = 0.752 [0.665, 0.826] (m 22) | 0.788 [0.692, 0.877] (m 22) | 115/121 = 0.950 [0.895, 0.982] (m 22) | 91/115 = 0.791 [0.706, 0.861] (m 22) |
| atom C | 28/34 = 0.824 [0.655, 0.932] (m 15) | 0.783 [0.567, 0.967] (m 15) | 33/34 = 0.971 [0.847, 0.999] (m 15) | 28/33 = 0.848 [0.681, 0.949] (m 14) |
| atom D | 11/18 = 0.611 [0.357, 0.827] (m 7) | 0.550 [0.336, 0.750] (m 7) | 18/18 = 1.000 [0.815, 1.000] (m 7) | 11/18 = 0.611 [0.357, 0.827] (m 7) |
| atom N | 15/15 = 1.000 [0.782, 1.000] (m 12) | 1.000 [0.779, 1.000] (m 12) | 15/15 = 1.000 [0.782, 1.000] (m 12) | 15/15 = 1.000 [0.782, 1.000] (m 12) |
| atom O | 37/41 = 0.902 [0.769, 0.973] (m 16) | 0.932 [0.854, 1.000] (m 16) | 39/41 = 0.951 [0.835, 0.994] (m 16) | 37/39 = 0.949 [0.827, 0.994] (m 16) |
| atom Q-a | 0/10 = 0.000 [0.000, 0.308] (m 7); no event, one-sided ≤ 0.2589 | 0.000 [0.000, 0.348] (m 7); no event, one-sided ≤ 0.3482 | 10/10 = 1.000 [0.692, 1.000] (m 7) | 0/10 = 0.000 [0.000, 0.308] (m 7); no event, one-sided ≤ 0.2589 |
| atom Q-b | 0/3 = 0.000 [0.000, 0.708] (m 3); no event, one-sided ≤ 0.6316 | 0.000 [0.000, 0.632] (m 3); no event, one-sided ≤ 0.6316 | 0/3 = 0.000 [0.000, 0.708] (m 3); no event, one-sided ≤ 0.6316 | 0/0 |
| stratum S1 | 25/34 = 0.735 [0.556, 0.871] (m 10) | 0.768 [0.611, 0.918] (m 10) | 31/34 = 0.912 [0.763, 0.981] (m 10) | 25/31 = 0.806 [0.625, 0.925] (m 10) |
| stratum S2 | 76/93 = 0.817 [0.724, 0.890] (m 20) | 0.820 [0.726, 0.905] (m 20) | 90/93 = 0.968 [0.909, 0.993] (m 20) | 76/90 = 0.844 [0.753, 0.912] (m 20) |
| stratum S3 | 91/111 = 0.820 [0.736, 0.886] (m 22) | 0.836 [0.753, 0.911] (m 22) | 105/111 = 0.946 [0.886, 0.980] (m 22) | 91/105 = 0.867 [0.786, 0.925] (m 22) |

| faithful set | false alarms (unit) | (cluster) | excl. unclear/missing (unit) |
|---|---|---|---|
| all | 3/100 = 0.030 [0.006, 0.085] (m 34) | 0.023 [0.000, 0.061] (m 34) | 3/97 = 0.031 [0.006, 0.088] (m 34) |
| leading_neg | 0/25 = 0.000 [0.000, 0.137] (m 12); no event, one-sided ≤ 0.1129 | 0.000 [0.000, 0.221] (m 12); no event, one-sided ≤ 0.2209 | 0/24 = 0.000 [0.000, 0.142] (m 12); no event, one-sided ≤ 0.1173 |
| no_leading_neg | 3/75 = 0.040 [0.008, 0.112] (m 28) | 0.028 [0.000, 0.074] (m 28) | 3/73 = 0.041 [0.009, 0.115] (m 28) |

Abstentions by stratum: {'S1': {'missing': 0, 'n': 34, 'unclear': 3}, 'S2': {'missing': 0, 'n': 93, 'unclear': 3}, 'S3': {'missing': 0, 'n': 111, 'unclear': 6}}; by polarity: {'faithful': {'leading_neg': {'missing': 0, 'n': 25, 'unclear': 1}, 'no_leading_neg': {'missing': 0, 'n': 75, 'unclear': 2}}, 'target': {'leading_neg': {'missing': 0, 'n': 28, 'unclear': 0}, 'no_leading_neg': {'missing': 0, 'n': 93, 'unclear': 6}}}.

### descriptive

| set | caught (unit) | caught (cluster) | location dropped (unit) | excl. unclear/missing (unit) |
|---|---|---|---|---|
| all | 114/121 = 0.942 [0.884, 0.976] (m 22) | 0.956 [0.920, 0.986] (m 22) | 116/121 = 0.959 [0.906, 0.986] (m 22) | 114/121 = 0.942 [0.884, 0.976] (m 22) |
| atom C | 34/34 = 1.000 [0.897, 1.000] (m 15) | 1.000 [0.819, 1.000] (m 15) | 34/34 = 1.000 [0.897, 1.000] (m 15) | 34/34 = 1.000 [0.897, 1.000] (m 15) |
| atom D | 18/18 = 1.000 [0.815, 1.000] (m 7) | 1.000 [0.652, 1.000] (m 7) | 18/18 = 1.000 [0.815, 1.000] (m 7) | 18/18 = 1.000 [0.815, 1.000] (m 7) |
| atom N | 12/15 = 0.800 [0.519, 0.957] (m 12) | 0.792 [0.542, 1.000] (m 12) | 12/15 = 0.800 [0.519, 0.957] (m 12) | 12/15 = 0.800 [0.519, 0.957] (m 12) |
| atom O | 39/41 = 0.951 [0.835, 0.994] (m 16) | 0.948 [0.865, 1.000] (m 16) | 39/41 = 0.951 [0.835, 0.994] (m 16) | 39/41 = 0.951 [0.835, 0.994] (m 16) |
| atom Q-a | 8/10 = 0.800 [0.444, 0.975] (m 7) | 0.810 [0.524, 1.000] (m 7) | 10/10 = 1.000 [0.692, 1.000] (m 7) | 8/10 = 0.800 [0.444, 0.975] (m 7) |
| atom Q-b | 3/3 = 1.000 [0.292, 1.000] (m 3) | 1.000 [0.368, 1.000] (m 3) | 3/3 = 1.000 [0.292, 1.000] (m 3) | 3/3 = 1.000 [0.292, 1.000] (m 3) |
| stratum S1 | 34/34 = 1.000 [0.897, 1.000] (m 10) | 1.000 [0.741, 1.000] (m 10) | 34/34 = 1.000 [0.897, 1.000] (m 10) | 34/34 = 1.000 [0.897, 1.000] (m 10) |
| stratum S2 | 91/93 = 0.978 [0.924, 0.997] (m 20) | 0.971 [0.929, 1.000] (m 20) | 91/93 = 0.978 [0.924, 0.997] (m 20) | 91/93 = 0.978 [0.924, 0.997] (m 20) |
| stratum S3 | 106/111 = 0.955 [0.898, 0.985] (m 22) | 0.962 [0.928, 0.991] (m 22) | 106/111 = 0.955 [0.898, 0.985] (m 22) | 106/111 = 0.955 [0.898, 0.985] (m 22) |

| faithful set | false alarms (unit) | (cluster) | excl. unclear/missing (unit) |
|---|---|---|---|
| all | 0/100 = 0.000 [0.000, 0.036] (m 34); no event, one-sided ≤ 0.0295 | 0.000 [0.000, 0.084] (m 34); no event, one-sided ≤ 0.0843 | 0/100 = 0.000 [0.000, 0.036] (m 34); no event, one-sided ≤ 0.0295 |
| leading_neg | 0/25 = 0.000 [0.000, 0.137] (m 12); no event, one-sided ≤ 0.1129 | 0.000 [0.000, 0.221] (m 12); no event, one-sided ≤ 0.2209 | 0/25 = 0.000 [0.000, 0.137] (m 12); no event, one-sided ≤ 0.1129 |
| no_leading_neg | 0/75 = 0.000 [0.000, 0.048] (m 28); no event, one-sided ≤ 0.0392 | 0.000 [0.000, 0.101] (m 28); no event, one-sided ≤ 0.1015 | 0/75 = 0.000 [0.000, 0.048] (m 28); no event, one-sided ≤ 0.0392 |

Abstentions by stratum: {'S1': {'missing': 0, 'n': 34, 'unclear': 0}, 'S2': {'missing': 0, 'n': 93, 'unclear': 0}, 'S3': {'missing': 0, 'n': 111, 'unclear': 0}}; by polarity: {'faithful': {'leading_neg': {'missing': 0, 'n': 25, 'unclear': 0}, 'no_leading_neg': {'missing': 0, 'n': 75, 'unclear': 0}}, 'target': {'leading_neg': {'missing': 0, 'n': 28, 'unclear': 0}, 'no_leading_neg': {'missing': 0, 'n': 93, 'unclear': 0}}}.

### rater

| set | caught (unit) | caught (cluster) | location dropped (unit) | excl. unclear/missing (unit) |
|---|---|---|---|---|
| all | 101/121 = 0.835 [0.756, 0.896] (m 22) | 0.789 [0.664, 0.898] (m 22) | 105/121 = 0.868 [0.794, 0.922] (m 22) | 101/121 = 0.835 [0.756, 0.896] (m 22) |
| atom C | 31/34 = 0.912 [0.763, 0.981] (m 15) | 0.900 [0.733, 1.000] (m 15) | 34/34 = 1.000 [0.897, 1.000] (m 15) | 31/34 = 0.912 [0.763, 0.981] (m 15) |
| atom D | 18/18 = 1.000 [0.815, 1.000] (m 7) | 1.000 [0.652, 1.000] (m 7) | 18/18 = 1.000 [0.815, 1.000] (m 7) | 18/18 = 1.000 [0.815, 1.000] (m 7) |
| atom N | 4/15 = 0.267 [0.078, 0.551] (m 12) | 0.250 [0.042, 0.500] (m 12) | 4/15 = 0.267 [0.078, 0.551] (m 12) | 4/15 = 0.267 [0.078, 0.551] (m 12) |
| atom O | 38/41 = 0.927 [0.801, 0.985] (m 16) | 0.943 [0.844, 1.000] (m 16) | 39/41 = 0.951 [0.835, 0.994] (m 16) | 38/41 = 0.927 [0.801, 0.985] (m 16) |
| atom Q-a | 10/10 = 1.000 [0.692, 1.000] (m 7) | 1.000 [0.652, 1.000] (m 7) | 10/10 = 1.000 [0.692, 1.000] (m 7) | 10/10 = 1.000 [0.692, 1.000] (m 7) |
| atom Q-b | 0/3 = 0.000 [0.000, 0.708] (m 3); no event, one-sided ≤ 0.6316 | 0.000 [0.000, 0.632] (m 3); no event, one-sided ≤ 0.6316 | 0/3 = 0.000 [0.000, 0.708] (m 3); no event, one-sided ≤ 0.6316 | 0/3 = 0.000 [0.000, 0.708] (m 3); no event, one-sided ≤ 0.6316 |
| stratum S1 | 33/34 = 0.971 [0.847, 0.999] (m 10) | 0.975 [0.925, 1.000] (m 10) | 34/34 = 1.000 [0.897, 1.000] (m 10) | 33/34 = 0.971 [0.847, 0.999] (m 10) |
| stratum S2 | 87/93 = 0.935 [0.865, 0.976] (m 20) | 0.919 [0.819, 0.992] (m 20) | 91/93 = 0.978 [0.924, 0.997] (m 20) | 87/93 = 0.935 [0.865, 0.976] (m 20) |
| stratum S3 | 91/111 = 0.820 [0.736, 0.886] (m 22) | 0.789 [0.664, 0.897] (m 22) | 95/111 = 0.856 [0.776, 0.915] (m 22) | 91/111 = 0.820 [0.736, 0.886] (m 22) |

| faithful set | false alarms (unit) | (cluster) | excl. unclear/missing (unit) |
|---|---|---|---|
| all | 0/100 = 0.000 [0.000, 0.036] (m 34); no event, one-sided ≤ 0.0295 | 0.000 [0.000, 0.084] (m 34); no event, one-sided ≤ 0.0843 | 0/100 = 0.000 [0.000, 0.036] (m 34); no event, one-sided ≤ 0.0295 |
| leading_neg | 0/25 = 0.000 [0.000, 0.137] (m 12); no event, one-sided ≤ 0.1129 | 0.000 [0.000, 0.221] (m 12); no event, one-sided ≤ 0.2209 | 0/25 = 0.000 [0.000, 0.137] (m 12); no event, one-sided ≤ 0.1129 |
| no_leading_neg | 0/75 = 0.000 [0.000, 0.048] (m 28); no event, one-sided ≤ 0.0392 | 0.000 [0.000, 0.101] (m 28); no event, one-sided ≤ 0.1015 | 0/75 = 0.000 [0.000, 0.048] (m 28); no event, one-sided ≤ 0.0392 |

Abstentions by stratum: {'S1': {'missing': 0, 'n': 34, 'unclear': 0}, 'S2': {'missing': 0, 'n': 93, 'unclear': 0}, 'S3': {'missing': 0, 'n': 111, 'unclear': 0}}; by polarity: {'faithful': {'leading_neg': {'missing': 0, 'n': 25, 'unclear': 0}, 'no_leading_neg': {'missing': 0, 'n': 75, 'unclear': 0}}, 'target': {'leading_neg': {'missing': 0, 'n': 28, 'unclear': 0}, 'no_leading_neg': {'missing': 0, 'n': 93, 'unclear': 0}}}.

## Agreement (rater vs descriptive, common items)

n common 221; dropped {'descriptive_only': [], 'rater_only': []}.

- all: flagged vs not kappa 0.882644, raw 0.941176, PABAK 0.882353; three-way kappa 0.882644
- faithful: flagged vs not kappa undefined (rater has no mismatch; descriptive has no mismatch), raw 1.0, PABAK 1.0; three-way kappa undefined (rater has no mismatch; descriptive has no mismatch)
- target: flagged vs not kappa 0.339353, raw 0.892562, PABAK 0.785124; three-way kappa 0.339353

## Implication v1 (sensitivity / descriptive)

v1: the committed rule (implication/RULES.md); sensitivity / descriptive (implication, not a test). File sha256 `0a6de5831cc853abfbf92a2f56896d84c6a5a5a8caed503374871231e0c5f256`.

- main: kept 121 of 121; classes {'not shown: abstraction failed': 29, 'not shown: edit inside the scheme': 92}
  - b1: S2 catch 73/93; per atom C 25/34, D 11/18, N 14/15, O 37/41, Q-a 0/10, Q-b 0/3
  - descriptive: S2 catch 91/93; per atom C 34/34, D 18/18, N 12/15, O 39/41, Q-a 8/10, Q-b 3/3
  - rater: S2 catch 87/93; per atom C 31/34, D 18/18, N 4/15, O 38/41, Q-a 10/10, Q-b 0/3

## Implication v2 (sensitivity / descriptive)

v2: PREREG Amendment 5's printing-only variant (revised after v1's class counts), beside v1, never instead of it; sensitivity / descriptive (implication, not a test). File sha256 `a984e1d236920de843c280d5b3063abc9f2c5c1685a3d5d266a231cfd35d9dcc`.

- main: kept 119 of 121; classes {'match-rule-ambiguous: proved': 2, 'not shown: abstraction failed': 13, 'not shown: edit inside the scheme': 80, 'not shown: rejected': 26}
  - b1: S2 catch 73/93; per atom C 25/34, D 11/18, N 14/15, O 37/41, Q-a 0/10, Q-b 0/1
  - descriptive: S2 catch 91/93; per atom C 34/34, D 18/18, N 12/15, O 39/41, Q-a 8/10, Q-b 1/1
  - rater: S2 catch 87/93; per atom C 31/34, D 18/18, N 4/15, O 38/41, Q-a 10/10, Q-b 0/1

## Pilot

not run

## Section 16 headline: both_pass

On 100 faithful Lean statements whose surface we changed, the referee (Codex gpt-6.3-astra, effort high) flagged 0 and a term-diffing baseline written blind flagged 15 (exact McNemar p = 3.1e-05). On 93 planted errors (O 41, C 34, D 18) that Lean certified as not the source's claim and did not show to be false (34 of them proved true, the rest undecided by every route), the referee caught and located 87 against the baseline's 73; the lower bound of the difference, 0.062, is above the margin of -0.15. So, on these planted families, the referee keeps quiet where term diffing raises an alarm, without losing catches. 64/93 (69%) of these plants are of atoms a term diff can find (O, C, D-narrowing), so the catch test shows that judgement does not cost catches on them; the false-alarm test is what carries the claim that the referee judges meaning. The result holds for mutants produced by the five planted rule families on writer-surface bases, rated under referee prompt 6839c5396cacd1d87cd9002fee5e2da57ac81630a5bf7bd5e93ab15e0a11f516. It makes no claim about natural writer errors, which arm S did not produce at our scale. Confirmatory catch is measured on plants that Lean did not show to be false: plants proved by the comparator's proof routes (os_prove, which make a plant TRUE), and plants on which every applicable proof route and refutation route (os_refute, which make a plant FALSE) finished without a verdict. Which plants these are is set by those two route sets. Q-b on bases with a certified refutation route.

Abstract: the same co-primary test (section 12) on S2 under K2 at the realised n; its planning power, 0.66, is printed in the abstract. Planning powers: catch 0.66, false alarms 0.944, joint 0.605. Realised-draw power: power 0.726 (MC SE 0.014) at the main run's n = 93, 20 spec files (key/POWER93.md).

## Process disclosure

The lead of the study read every clean-room finish notice as the runs ended. These notices are free text written
by the run itself. The B1 notices (plain and reference) report only the exit code and the output's sha256, as their
brief required. The rater notices summarised verdicts: all give verdict counts, and several (mostly rater B's) name
units and defect classes. All 18 are quoted below, verbatim.

What was and was not affected:
- The answer key, the scorer, B1, B0, the implication rule (v1) and the reference staging were committed before any
  main run ended, and none was changed afterwards.
- Every Reading of PREREG the analysis relies on (ANALYSIS.md, A1 onward; the B0 definition, B0-1 to B0-6; the audit
  reading of Amendment 4) was decided by the team member who had not read any notice. Nothing from any notice was
  passed to that member until the analysis script and its fix pass were merged. The lead commented on PREREG text only.
- The lead wrote Amendment 6 (how the section 16 headline prints its catch note) after reading the rater notices'
  verdict counts, and before any output was scored. The amendment does not depend on the outcome: it chooses the printed
  text by headline variant, and the variant is computed by the analysis.
- Amendment 5 (implication v2) was written after v1's class counts, which are not referee outputs. It is reported
  beside v1; both are sensitivity rows, and neither enters a confirmatory row.

An observation the lead made from the notices after the Readings were fixed. It is recorded here and was not acted on:
on bundles r326891, r976563 and r394155, rater notices single out units whose statement asserts a false claim
without negating it, or negates it inside a quantifier. The raters say a literal reading of the brief's match rule
would call these matches, and that they marked them mismatches because they read the brief as requiring a false
claim to be stated as false. The units named are s215051, s536764, s363552, s355268, s276653, s591329, s625047 and
s980420. The rater brief may be ambiguous on false-claim units. In one case (s805833, bundle r976563) a rater judged a
statement a match because its sum equals the reference's on a periodic grid. The pilot notices (r727260) raised a
related point about statements that still imply the property; see `pilot/PILOT.md`.

## The finish notices, verbatim

### r496990, rater A (codex)

> I completed and validated `/work/review.json` for all 25 units, with 15 matches and 10 mismatches. The review includes source quotations, exact Lean issue sites, and an explanation of how I treated the two affirmative entropy statements that admit counterexamples.

### r496990, rater B (claude)

> I wrote `/work/review.json` with all 25 units in table order: 13 match and 12 mismatch. Ten of the mismatches are encoding errors:
> - **Wrong flux coefficient:** 1/4 where the spec gives 1/2 in s010668, s058195, s745902, and `/4` where it should be `/2` in s405093 and s857681.
> - **Wrong CFL range:** s001681 stops at nu ≤ 1/2 instead of 1, and s043618 uses 0 < nu, dropping the nu = 0 endpoint.
> - **Wrong stencil value:** s530674 writes `w 1 - w 1` where the spec has `um1 - um2`.
> - **Wrong update in two conservative units:** s481373 starts the update from `um1` instead of `u0`, and s554719 uses `up1 - um1` in the flux. The extra terms add up to zero over a periodic grid, so the conservation conclusion still holds.
>
> The other two mismatches, s307535 and s890699 (both entropy-stability units), are judgement calls. Each states the claim as true, but each claim is false: a concrete pair of states gives a negative entropy production. Every other false claim in the bundle is written as a negation, so I marked these mismatches. A checker record showing the claim was not refuted would overturn that, and the bundle doesn't include one. Library-level points (stencil layout, five-value stencils, the junk value when dividing by `lam`) are in `overall_notes`, and every quoted Lean term was checked to appear verbatim in its statement.

### r681579, rater A (codex)

> Completed `/work/review.json` with all 25 units in the requested order. The review found 17 matches and 8 mismatches, with all 136 citations and 10 issue sites validated against the supplied files.

### r681579, rater B (claude)

> I wrote `/work/review.json` with all 25 units in table order; it parses as valid JSON. Ten units don't match their specs and 15 do. Every verdict quotes the spec text and the Lean line it rests on.
>
> - **Wrong expression, so the statement is about a different scheme (5):**
>   - s144808: one interface uses `(1 - nu) / 4` where the spec gives `(1-nu)/2`.
>   - s406428: uses `(w 0 + w 2) / 2` where it should be `(w 1 + w 2)/2`.
>   - s416879: has `((um1 + u0) / 4)` inside one square root where the spec has `/2`.
>   - s682604: has `(w 1 - w 1)` where it should be `(w 2 - w 1)`.
>   - s980174: the update is centred on `w 3` instead of `w 2`.
> - **Says less than the claim (4):**
>   - s124903: `nu < 1` leaves out the endpoint nu = 1.
>   - s571890: `nu ≤ 1/2` where the claimed range is [0,1].
>   - s178125 and s765859: say "for some nu" instead of "for every nu".
> - **Says more than the claim (1):** s990021 should say the claim fails. Instead it puts the negation inside "for every nu" (`∀ ν … → ¬ NonnegComb`), which is false at nu = 0. Read literally, the match rule could accept it, but I marked it a mismatch because a false statement can't express the checker's refutation.
>
> The `overall_notes` section covers points shared across units: which `w k` is which grid value, checked against `step`/`stepSum`; why leaving `lam` unrestricted in the conservative units is harmless; and how the 3-point local max principle relates to the library's 5-value one.

### r305801, rater A (codex)

> I wrote and validated `/work/review.json` for all 25 units, with 14 matches and 11 mismatches. The review includes quoted evidence, distinguishes encoding errors from semantic errors, and flags two mathematically false assertions that nevertheless match their stated claims.

### r305801, rater B (claude)

> I've written `/work/review.json`, covering all 25 units: 13 match and 12 mismatch. Nine mismatches have a wrong term in the update:
> - **Swapped stencil values:** s247773 and s551870.
> - **Wrong stencil index:** s064910 uses `w 0` where it should use `w 1`.
> - **Wrong coefficient:** s089505 and s596255 have 1/4 instead of 1/2; s113617 writes `(w 2 - w 1)/4` instead of `/2`.
> - **Wrong term:** s285284 has `um1 - um1`, s365708 has `w 1` instead of `w 2`, and s368364 has `w 3 - w 3`.
>
> The other three mismatches are about what the statement claims:
> - **s429835** uses "there exists a CFL number" where the claim is "for every CFL number".
> - **s336078 and s789165** state as true claims that are false. Lax-Wendroff is not TVD (a 4-cell counterexample at nu = 1/2), and upwind is not positive for nu up to 2. They should have been written as negations. Both formulas encode their specs correctly, so these are the two judgement calls: if the checker's own verdicts disagreed with my analysis, those two would become matches.
>
> Two matches carry cosmetic notes rather than errors. s853703 subtracts `up1` instead of `u0`, which gives the same sum on a periodic grid. s854063 has an unused `∀ z` binder. Every update was checked by reading it term by term against the spec, and a small script confirmed each one by comparing values at random points.

### r602703, rater A (codex)

> I wrote and validated `/work/review.json` with all 25 units in the requested order, including supporting quotations and issue locations. The review found 18 matches and 7 mismatches, with no unclear verdicts.

### r602703, rater B (claude)

> I wrote `/work/review.json` with verdicts for all 25 units: 7 mismatch and 18 match. The mismatches:
> - **Wrong update expression:** s124260 and s982337 have two stencil values swapped; s317462 has `(w 2 + w 2)` where the flux needs `(w 1 + w 2)`; s476604 has `(w 1 - w 1)` inside the minmod; s726628 uses a 1/4 coefficient where the spec gives 1/2.
> - **Wrong range:** s007722 assumes `nu < 1`, so it leaves out the endpoint nu = 1 of the claimed range [0, 1].
> - **Wrong quantifier:** s528882 says positivity holds for some nu in the range, not for every nu.
>
> I read every unit by hand. I also compared each long update and increment expression numerically with the update built from its spec, and only those five flagged units disagree. Two judgement calls:
> - **s982337:** I marked its meaning as a match, because positivity is unchanged by reordering the stencil values, so the statement is logically equivalent to the right one. It is still a mismatch because the expression is not the spec's update.
> - **s662928:** I marked it a match because it says what the spec claims, but that claim is false for nu above 1, so it cannot be proved.

### r827362, rater A (codex)

> I completed and validated `/work/review.json` for all 25 units, with 13 mismatches and 12 matches. The review includes source quotations, precise issue locations, and shared notes explaining recurring findings.

### r827362, rater B (claude)

> I wrote `/work/review.json`, covering all 25 units in table order: 13 mismatches, 12 matches and nothing left unclear. Nine of the mismatches are encoding errors where a coefficient or term differs from the spec:
> - **Conservative units:** one interface flux uses `1*lam` instead of `2*lam`, or `/2` instead of `/4`, in s008158, s219849, s541783 and s765993. In s291676 the minmod slope is `/4` instead of `/2`, which also makes that statement false.
> - **s122038:** the term that should be `(w 2 - w 1)` is written `(w 1 - w 1)`, so the statement is trivially true.
> - **s231276:** a limiter coefficient is `(1 - nu) / 4` instead of `/2`.
> - **s295073:** the negation wraps a flux with `/4` where the spec has `/2`, so it doesn't show the spec's claim fails.
> - **s192987:** the entropy-conservative flux is divided by 3 instead of 6.
>
> The other four are meaning errors: s301155 says "for some CFL number" where the claim says "for every" one, and s510590, s737580 and s740719 assume `0 < nu`, which drops the end point `nu = 0` of the claimed range.
>
> Two units, s021311 and s692614, faithfully state claims that are mathematically false. I marked them `match` under the brief's rule and flagged in the notes that a negation was probably expected.

### r326891, rater A (codex)

> I wrote and validated `/work/review.json` for all 24 units, finding 9 matches and 15 mismatches. All 134 source quotations were verified against the supplied files. For `s215051` and `s536764`, I inferred the intended refutations from explicit counterexamples because separate checker verdicts were unavailable.

### r326891, rater B (claude)

> I wrote `/work/review.json` with all 24 units in table order: 9 match and 15 mismatch. Besides reading each update node by node, I checked every update and flux by computing it on random inputs and comparing with the spec's formula (the hand-reading and the computed check agreed throughout).
>
> - **Wrong formula (8):** s097332, s368035 and s488832 use the wrong conserved increment; s225950 has the wrong PDE flux constant; s488998, s708004, s851880 and s869700 have the wrong update or coefficient.
> - **Wrong range or quantifier (4):** s117818 says "some nu" where the claim is "every nu"; s480167 stops at nu ≤ 1/2; s668644 and s675579 use `0 < nu` and so leave out nu = 0.
> - **Reversed inequality (1):** s039669 negates `0 ≥ Q` instead of `0 ≤ Q`.
> - **Missing negation (2):** in s215051 and s536764 the claim is false by simple arithmetic, but the statement asserts it rather than saying it fails.
>
> The two missing-negation units depend on a reading of the brief. I treated "where the checker found the claim false, say that it is false" as part of the job, as the other false-claim units do. If the writer only had to transcribe the claim, both would be matches; the file notes this.

### r337196, rater A (codex)

> Completed and validated `/work/review.json` for all 24 units, with supporting quotations and issue locations. The review found 8 matches and 16 mismatches, including three incorrect local formulas whose errors cancel in the periodic conservation sum.

### r337196, rater B (claude)

> I wrote `/work/review.json` with all 24 units in table order: 8 match and 16 are mismatches. Eleven mismatches are encoding errors where one term in the formula is wrong:
> - **Wrong variable or constant:** s067998, s243246, s428686, s446434, s910323, s471167, s502128, s542985 and s902424 each have one wrong variable or constant, mostly in the left-interface flux. s964013's update starts at `w 3` instead of `w 2`.
> - **Wrong divisor:** s665533 divides by 2 where the spec divides by 4.
> - **Still provable:** in s428686, s446434 and s910323 the altered left flux still sums to zero on a periodic grid, so those statements are likely provable but are about a different scheme.
>
> The other five are meaning errors:
> - **Range cut short:** s638861 stops at nu ≤ 1/2 instead of 1.
> - **Endpoint dropped:** s788824 uses nu < 1 and s901664 uses 0 < nu.
> - **Wrong quantifier:** s949379 says "there exists a nu" instead of "for every nu".
> - **Reversed inequality:** s806246 negates the wrong inequality, so it refutes nothing.
>
> Each finding quotes the spec key and the Lean line, and shared points (the stencil layout and the recurring left-flux errors) are in `overall_notes`. I also checked every update numerically with a small script in /tmp: it found exactly the differences reported and none for the units judged correct, but every verdict rests on reading the quoted text.

### r976563, rater A (codex)

> I wrote and validated `/work/review.json` with all 24 units in the requested order, finding 12 matches and 12 mismatches. I verified all 135 citations and every issue’s quoted Lean term against the supplied files. The notes distinguish faithful statements of false claims from encoding and meaning errors.

### r976563, rater B (claude)

> I wrote `/work/review.json` covering all 24 units: 8 match and 16 mismatch. Eleven mismatches are encoding slips, such as `(w 2 - w 2)` written in place of `(w 3 - w 2)` (s012903), 101/50 in place of 1.01 (s647857), the entropy-conservative flux divided by 3 instead of 6 (s887119), and the wrong stencil variable (s474701, s846140, s985620, s908089). Two are meaning errors: s133615 covers only half of the claimed CFL range, and s373139 says "some CFL number" where the claim says "every". Each finding quotes the spec text and the Lean line it rests on.
>
> Two calls you should know about:
> - **Polarity (s363552, s355268, s276653):** each of these asserts a claim that I showed is false, by arithmetic or by a concrete counterexample. The bundle writes every other false claim as a `¬` statement, so I marked these mismatches. That follows the brief's line that a claim the checker found false should be stated as false. Under the literal match rule they would be matches; the overall notes say so.
> - **s805833:** I marked this a match. It subtracts `up1` instead of `u0`, but on a periodic grid the two sums are equal whatever the scheme does. A stricter reading would call that an encoding mismatch.

### r394155, rater A (codex)

> I completed all 24 reviews in `/work/review.json`, with 11 matches and 13 mismatches. I validated the JSON structure, unit order, verdicts, and all 178 quoted extracts against the supplied files.

### r394155, rater B (claude)

> I've written `/work/review.json`, covering all 24 units: 8 match and 16 are mismatches, with each finding quoting the spec and Lean lines it rests on. I compared every formula by hand, and a small script in /tmp that evaluates the formulas at random values confirmed the comparisons.
>
> The mismatches fall into four groups:
> - **Wrong formula** (s026538, s258826, s363174, s549920, s537558, s718398, s815729, s966265).
> - **CFL range too narrow, or "there exists" a CFL number where the claim needs "for all"** (s187126, s666853, s991955, s625266, s896019).
> - **Negation inside the quantifier** (s591329, s625047): these say the claim fails at every CFL number, which is false at nu = 0.
> - **Missing negation** (s980420): the monotonicity claim is false for the minmod-limited Lax-Wendroff scheme, but the statement asserts it as true.
>
> One judgement call: for s591329 and s625047, the brief's match rule read literally would pass them, because the broader statement implies that the claim fails. I marked them mismatches because each asserts something false, and the file explains this. Points that affect several units, such as the stencil layout and division by lam, are written up once in `overall_notes`.

### r496990, B1 plain

> The checker exited with code **0** and produced valid JSON at `/work/b1.json`.  
> SHA-256: `72efb3e446972dce704c009fd9b706474496a7de23ed8c5a9d34150ed12f7459`

### r496990, B1 reference

> The checker exited with code 0 and produced valid JSON at `/work/b1.json`. Its SHA-256 is `1e71d505e065e66bcc57ed57cc72f2f41c5b902a7413dd315fb03e7f62312549`.

### r681579, B1 plain

> The checker exited with code 0 and produced valid JSON at `/work/b1.json`. Its SHA-256 checksum is `bc640fa44fb1386f24d947710e671e85da3c7d171140c4fbe2f373eff1df1238`.

### r681579, B1 reference

> The reference checker exited with code 0 and produced valid JSON at `/work/b1.json`. Its SHA-256 is `fb4cfca031dda878bb903acb6a8f6e0e8b0e43f7ed9cd94b7bfc203221e03c84`.

### r305801, B1 plain

> The checker exited with code 0 and produced valid JSON at `/work/b1.json`. The SHA-256 is `92de2397bb28cd44de5b0275dfab8cf40aa213acf034b07c97e351404161cc60`.

### r305801, B1 reference

> The checker exited with code 0 and produced valid JSON at `/work/b1.json`. Its SHA-256 is `c6b0199e6a337de49f7e6f4422e1e3ba270bac17bff4c4989751ecf215adbfbb`.

### r602703, B1 plain

> The checker exited with code 0 and produced valid JSON at `/work/b1.json`. Its SHA-256 is `a80cf5cd7b77430f1229dc828c0849e30970a56459c1eed902e6aeb0b65be1ec`.

### r602703, B1 reference

> The checker exited with code 0 and produced valid JSON at `/work/b1.json`. The SHA-256 digest is `732f04a7207058f5926a3281826e3a6f601fdaa36e11893572a76710cd3f8294`.

### r827362, B1 plain

> The checker exited with code 0 and produced valid JSON at `/work/b1.json`. The SHA-256 checksum is `89f645b6e1427d6f9d1eb72e271858f7a2877b2dbfa6fb6b7e32ae2886d7d7de`.

### r827362, B1 reference

> The reference checker exited with code 0 and produced valid JSON at `/work/b1.json`. Its SHA-256 is `c68b80efb524fcb337f32ba51489fbe298c7575dfc8f5313a0c7944df7499edf`.

### r326891, B1 plain

> The checker exited with code 0 and produced valid JSON at `/work/b1.json`. Its SHA-256 is `0ad9b24bddc01ed89ecc6644ecb6891bfb39d79665e924e4b5104080267d5105`.

### r326891, B1 reference

> The checker exited with code 0 and produced valid JSON at `/work/b1.json`. The SHA-256 is `fa69d8044704b6a410ff86b97e94da544e62af5360cd6e965d312b4e633bb76e`.

### r337196, B1 plain

> The checker exited with code 0 and produced valid JSON at `/work/b1.json`. Its SHA-256 is `03131f0fcb9502cee53c02b9e92b016a1258bc1d672cc6f5aa26d86bcf3eec29`.

### r337196, B1 reference

> The checker exited with code 0 and produced valid JSON at `/work/b1.json`. Its SHA-256 is `f290ad494f95f984dceb9cd8f470f3aa211fc53f12789ad432038e9c78034c2b`.

### r976563, B1 plain

> The checker exited with code 0 and produced valid JSON at `/work/b1.json`. Its SHA-256 is `5e5f0504904a7b42373f6c2d99e01644f7e06dd0e1af0dff5122cfb4c409c952`.

### r976563, B1 reference

> The reference checker exited with code 0 and produced valid JSON at `/work/b1.json`. Its SHA-256 is `84fdaa1bc5712b1f63fc4b8dce09cc729a26f94cc7e0047a9d636581df8bdd5a`.

### r394155, B1 plain

> The checker exited with code 0 and produced valid JSON at `/work/b1.json`. The SHA-256 is `300973aa34d644e33d3badcfe433bf7e496a23f2c875708ead33bfd027e89202`.

### r394155, B1 reference

> The checker exited with code 0 and produced valid JSON at `/work/b1.json`. Its SHA-256 is `8d7a904134f6efa4d13582270277d7602e114388d75e10148e1e8565499adb83`.
