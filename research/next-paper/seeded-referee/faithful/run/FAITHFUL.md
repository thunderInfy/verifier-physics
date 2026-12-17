SHA256SUMS (this directory) sha256: `51764c33c958d39f1ca0cbf929757af55deeca7dfa7356af8d938dccf1ecc42b`

# Faithful items: built and proved (2026-12-17)

PREREG.md section 15's step "faithful items built and proved", as `faithful/prover.py` ran it on the 52 eligible
bases. Every figure here is read from the records in this directory (`items.json`, `cache.json`, `log/`, `load.txt`,
`prover.out`). `SHA256SUMS` lists every file of the run except this one, which cannot be listed because it carries
that file's sha256 on its first line.

## Run

- Source: the work branch on main 843a0414, at the commit "Seeded faithful items: the eligible bases (...)", which
  adds `make_bases.py` and `bases.json`. The working tree had no change under `physverify/`, `lean/` or
  `research/next-paper/seeded-referee/` (only this step's untracked test file). Rule pin: `faithful/SHA256SUMS`
  sha256 `9b903978ce248bb607dc04817337b909c4114540561a417f7bdf0bb35875ce50` = FAITHFUL_RULES_SHA. The selection
  records `rules_sha256` `25968aa9fe5145b08bffec8b40868447fc749cda2ee664e2ccb11a2f6aee8a50` (RULES.md) and seed
  "seeded referee plants".
- Command, from the repository root:
  `uv run python research/next-paper/seeded-referee/faithful/prover.py --bases <run>/bases.json --out <run>/items.json --cache <run>/cache.json --log-dir <run>/log`,
  where `<run>` = `research/next-paper/seeded-referee/faithful/run`. Before it, `lake exe cache get` and
  `lake build PhysVerify.Scheme` in `lean/` (PROVER_SMOKE.md).
- Bases: `bases.json`, 52 texts, written by `make_bases.py` (supply.py's rule: usable or BINDER-ORDER rows of
  `bases/relabel-a1/labels.json` with no copy row; 0 BINDER-ORDER, so the set is draw.py's usable bases).
- Pin (from `cache.json`; the same in `items.json`, on every decision record and on the `run_start` line):

| field | value |
|---|---|
| toolchain | leanprover/lean4:v4.30.0-rc1 |
| mathlib | f369f66ea08e49c46a2fffaceb6699e6bef11555 |
| preamble at 4,000,000 | 7812c55ceae90c92cc551bb0a0df7d48e1c84f653cd988b9c3aa0f1954b393fd |
| preamble at 8,000,000 | acae62593eeb01dcffab1b474ee9b7e36342098cd7024d4d43e6415846f792e0 |
| lean/PhysVerify/Harten.lean | ecb9f27c2aeb1d0ae24f52c1d7de6c13ee2f1d72d0b537dd91e71712ec49ab4a |
| lean/PhysVerify/Scheme.lean | 6a750f373d26b038438e4a1ede8fc368fcc80db8c59b324f612a779f4b8742b3 |
| physverify/lean_backend.py | f17b3d4a9624d69485022974e42a7896155651acff9616aa526951403ebdbb87 |
| faithful/prover.py | 6d056a2a135b4457afd354679fe80ac2f9dea3409a1c41d74a28dc8135ce748d |
| harness/leanrun.py | 38bf509475db150802780ea11f23a3a11a81d6cb38e57a8fe725e7045cf75f21 |

- Wall time: `run_start` 2026-12-17T01:32:36Z; `prover.out` records exit 0 at 01:33:36Z, which is when the
  sampling loop next woke (it sleeps 60 s between samples), so the run took at most 60 s. The output files were
  written at 01:33:16Z, about 40 s after the start (file times on the VM, which git does not keep). Two Lean calls, both at
  4,000,000 heartbeats: batch 1, 56 obligations, 26.3 s, 3 rejected; batch 2, 6 obligations, 9.2 s, 0 rejected.
  62 statements decided, one run start, no resume, no environment abort, no duplicate decision, one pin.
- VM load (4 CPUs): `load.txt` holds one sample, taken at the start (1/5/15-minute averages 3.49 / 4.67 / 4.34);
  the prover had finished before the second sample was due, 60 s later. Min, mean and max of the 1-minute average over the
  samples: 3.49. No call ended `timeout`, so there is no load at the start of a timeout call to report.

## Placed against the targets

Placed: main 50 rewrites / 50 unmutated; pilot 6 PR / 2 PU.

| set | kind | target | placed | shortfall |
|---|---|---:|---:|---:|
| main | rewrites (R) | 50 | 50 | 0 |
| main | unmutated (U) | 50 | 50 | 0 |
| pilot | rewrites (PR) | 6 | 6 | 0 |
| pilot | unmutated (PU) | 6 | 2 | 4 |

Main n = 100 of the target 100, from 52 eligible bases. Main items per base: 48 bases hold 2, 4 hold 1, none hold 0.
The four with one: k2 w10 (U50), k3 w11 (U49), s2 w04 (R02), s2 w07 (R01).

The pilot shortfall follows RULES.md section 4 ("Ceiling pilot"): pilot unmutated texts come only from bases whose
unmutated text is not a main item. With 50 main unmutated texts on 52 bases, two bases qualify, s2 w04 and s2 w07,
so 2 PU are placed and the pilot has 8 faithful items. PREREG.md section 14 says 12.

## Per family

Selected is the final selection (main + pilot). Tried counts the statements proved in Lean (decisions.jsonl; each
statement once). Proved at 4M and at 8M, rejected, heartbeat (sent to 8,000,000, `heartbeat_to_8M` +
`kernel_heartbeat_retry`), timeout (`solo_timeout`) and silent come from the decision records and `path_counts`.

| family | selected (main + pilot) | tried | proved at 4M | proved at 8M | rejected | heartbeat | timeout | silent |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| F1 | 6 (5 + 1) | 6 | 6 | 0 | 0 | 0 | 0 | 0 |
| F2 | 9 (8 + 1) | 9 | 9 | 0 | 0 | 0 | 0 | 0 |
| F3 | 13 (11 + 2) | 13 | 13 | 0 | 0 | 0 | 0 | 0 |
| F4 | 13 (11 + 2) | 13 | 13 | 0 | 0 | 0 | 0 | 0 |
| F5 | 8 (8 + 0) | 11 | 8 | 0 | 3 | 0 | 0 | 0 |
| F6 | 7 (7 + 0) | 10 | 10 | 0 | 0 | 0 | 0 | 0 |
| all | 56 (50 + 6) | 62 | 59 | 0 | 3 | 0 | 0 | 0 |

Every other `path_counts` counter is 0 in every family (batchfailed_to_solo, batch8M_batchfailed_to_solo,
not_reached_to_solo, not_reached_solo_rejected, silent_to_solo, silent_solo). 59 statements proved and 56 rewrites
selected: three proved F6 rewrites of the first selection were left out of the final one when it was reselected (next
section). `items.json` `per_family` counts the final selection: F5 8 proved, 3 failed; F6 7 proved.

Claim-invisible (RULES.md section 3; reported apart, in no item and no rate): 30 sites, all F1, on four bases
(k1 w02, k1 w07, k3 w10, s2 w10), listed in `items.json` `selection.claim_invisible`.

## Failed rewrites and the fixpoint's replacements

Three rewrites failed, all F5-premises on `Scheme.LocalMaxPrinciple` statements, all rejected in batch 1 at
4,000,000 heartbeats with the error `line 2: `simp` made no progress` (no heartbeat error, so not retried at
8,000,000):

| item (first selection) | base | site | reason |
|---|---|---|---|
| R04 | s1 w02 | F5-premises@0.1 | rejected: `simp` made no progress |
| R12 | k2 w17 | F5-premises@0.1 | rejected: `simp` made no progress |
| R40 | k3 w02 | F5-premises@1 | rejected: `simp` made no progress |

The fixpoint reselected with these three sites failed (RULES.md section 6). Six main rewrites changed (the family is
chosen greedily, least-used first). All six new statements were proved in batch 2:

| item | base | first selection | final selection |
|---|---|---|---|
| R04 | s1 w02 | F5-premises@0.1 (failed) | F6-negate@0.1.1.0 (`nu ≤ 2` to `¬ (2 < nu)`) |
| R12 | k2 w17 | F5-premises@0.1 (failed) | F6-negate@0.1.0 (`0 ≤ ν` to `¬ (ν < 0)`) |
| R40 | k3 w02 | F5-premises@1 (failed) | F6-negate@1.0 (`0 ≤ nu` to `¬ (nu < 0)`) |
| R05 | k1 w08 | F6-negate@1.1.0 (proved) | F5-and@1 |
| R15 | s2 w02 | F6-negate@1.0 (proved) | F5-premises@1 |
| R47 | k3 w09 | F6-negate@0.1.1.0 (proved) | F5-premises@0.1 |

The pilot was the same in both selections. `items.json` `selection.listed` gives the three failed sites with reason
"proof failed".

## Polarity (read on the item as presented, PREREG.md section 9)

| main items | leading `¬` | no leading `¬` | total |
|---|---:|---:|---:|
| rewrites | 12 | 38 | 50 |
| unmutated | 13 | 37 | 50 |
| all | 25 | 75 | 100 |

13 of the 52 bases begin with `¬`. 12 main rewrites are of negated bases (k2 w10, the thirteenth, holds only U50).
No rewrite, main or pilot, gained or lost a leading `¬` against its base: 0 gained, 0 lost. Each of the three F6
replacements above puts a `¬` inside its statement, not at the start.

Section 9's planning figures beside the realised ones:

| | planning (section 9, `power/EXTRA.md` section 3) | realised |
|---|---|---|
| main items without a leading `¬` | about 77 (5-95%: 72-82) | 75 |
| negated-base rewrites that lose the `¬` | probability 0.3 (planning assumption) | 0 of 12 |
| rewrites of bases without `¬` that gain one | never (planning assumption) | 0 of 38 |
| planning power of the no-negation row | 0.87 | not recomputed here |

## Pilot items (burned: in no rate of the main run, RULES.md section 4 and PREREG.md section 14)

| id | kind | base | family | site |
|---|---|---|---|---|
| PU01 | unmutated | s2 w07 | | |
| PU02 | unmutated | s2 w04 | | |
| PR01 | rewrite | k2 w10 | F3 | F3-add@0 |
| PR02 | rewrite | k3 w11 | F4 | F4-abstract@1.0:u |
| PR03 | rewrite | k1 w19 | F1 | F1@1.2.1.0.1.1.0.1.0.0.1.0.0.0.1>abs |
| PR04 | rewrite | k2 w14 | F2 | F2-swap@1.0.1.1.1.2.1.1.2 |
| PR05 | rewrite | k3 w04 | F3 | F3-add@0 |
| PR06 | rewrite | k1 w12 | F4 | F4-abstract@1.2.1:lam |

The two PU bases hold no main unmutated text. No pilot rewrite uses a site of a main rewrite. Each pilot base holds one
pilot item.

## Files

`bases.json`, `make_bases.py`, `items.json` (the selection, failed set, per-family and path counts, pin), `cache.json`
(pin and the 62 results: 59 true, 3 false), `log/decisions.jsonl` (62 records), `log/batches.jsonl` (run start and
two call lines), `log/errors/` (the Lean errors per batch), `load.txt`, `prover.out` (the prover's printed counters),
`SHA256SUMS`. `tests/test_seeded_faithful_run.py` checks these records with no Lean.
