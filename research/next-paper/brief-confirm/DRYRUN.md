# Dry run on SYNTHETIC runs

**SYNTHETIC. Every number below comes from runs that `synthetic.py` made up. No referee read any bundle, and none of
these numbers is a result of this study.** The dry run checks that the analysis runs end to end on the planned key,
gives each verdict sentence, and refuses what it should refuse.

## Inputs

- The key comes from `generate.py --key-out /tmp/w1686-key2.json`, sha256
  `22d86d02f9e64cedcc1712efe53548fea88cbc8b20820bc0e19a59a965d85231`. That is the plan in POPULATION_DRY.md: 22 bases,
  6 bundles, 36 runs, P2 method `cp-runs`. Commit 2 writes and commits the real key after Lean certification, so the
  real key will differ if any base fails.
- `synthetic.py` makes an N plant caught, or a faithful item flagged, when sha256(`brief-confirm-synthetic`, arm, run,
  item) / 2^256 is below that arm's rate. A caught N plant is a `mismatch` with one issue whose site is the planted
  term, so SR's scorer counts it as caught. Every
  manifest says `"synthetic": true`, and `synthetic.py` refuses to write inside the repository.
- Everything was written under `/tmp/w1686-dr/`, never under this directory. The commands (script `/tmp/w1686_dryrun.sh`):

```
uv run python -I research/next-paper/brief-confirm/synthetic.py --key K --out /tmp/w1686-dr/runs-pilot
uv run python -I research/next-paper/brief-confirm/analyze.py --key K --runs /tmp/w1686-dr/runs-pilot --out /tmp/w1686-dr/res-pilot --allow-synthetic
uv run python -I research/next-paper/brief-confirm/synthetic.py --key K --out /tmp/w1686-dr/runs-null --rates N_v2=0.4,neg_v2=0.02
uv run python -I research/next-paper/brief-confirm/analyze.py --key K --runs /tmp/w1686-dr/runs-null --out /tmp/w1686-dr/res-null --allow-synthetic
uv run python -I research/next-paper/brief-confirm/synthetic.py --key K --out /tmp/w1686-dr/runs-drop --drop r826693/v2/2
uv run python -I research/next-paper/brief-confirm/analyze.py --key K --runs /tmp/w1686-dr/runs-drop --out /tmp/w1686-dr/res-drop --allow-synthetic
uv run python -I research/next-paper/brief-confirm/synthetic.py --key K --out /tmp/w1686-dr/runs-break --break r738057/current/1
uv run python -I research/next-paper/brief-confirm/analyze.py --key K --runs /tmp/w1686-dr/runs-break --out /tmp/w1686-dr/res-break --allow-synthetic
uv run python -I research/next-paper/brief-confirm/analyze.py --key K --runs /tmp/w1686-dr/runs-pilot --out /tmp/w1686-dr/res-nosynth
```

## 1. SYNTHETIC, pilot rates (N caught: current 0.28, v2 0.97; faithful negated flagged: current 0.02, v2 0.08; fillers 0.02 in both arms)

| bundle | N caught current | N caught v2 | d1 | faithful neg flagged current | v2 | d2 |
|---|---:|---:|---:|---:|---:|---:|
| r895290 | 1/9 | 9/9 | +0.889 | 1/12 | 2/12 | +0.083 |
| r738057 | 5/18 | 17/18 | +0.667 | 0/6 | 1/6 | +0.167 |
| r944063 | 2/12 | 11/12 | +0.750 | 0/9 | 0/9 | +0.000 |
| r853774 | 4/12 | 12/12 | +0.667 | 0/9 | 0/9 | +0.000 |
| r778668 | 2/6 | 6/6 | +0.667 | 0/18 | 2/18 | +0.111 |
| r826693 | 4/9 | 9/9 | +0.556 | 0/12 | 1/12 | +0.083 |

- P1: 6 of 6 non-tied bundles higher, p = 0.0156. Holds.
- P2 (`cp-runs`): upper bound 0.1874 (6 flags in 66 v2 trials). The mean per-bundle difference is +0.0741, and 6 of
  22 items were flagged in some v2 run. Fails the 0.10 margin.
- Secondaries: N caught in at least 2 of 3 runs, 3/22 bases under current and 22/22 under v2; filler flags 2/198 in
  each arm.
- Verdict printed (SYNTHETIC): "P1 ONLY: on 6 bundles the v2 brief caught more N plants than the current brief (6 of
  6 non-tied bundles higher, 0 tied; p = 0.0156 <= 0.025), but the 97.5% upper bound on its extra mismatches on
  faithful negated statements is 0.187 > 0.10 (cp-runs), so we cannot rule out that v2 flags true negated statements
  too often. We do not adopt the v2 sentence. This says nothing about SR's results."

At the pilot's own rates, the planned study usually ends in P1 ONLY. POWER.md shows the same thing: joint power is
0.046.

## 2. SYNTHETIC, rates near the null (N caught v2 0.40, faithful negated flagged v2 0.02; the rest as in 1)

| bundle | N caught current | N caught v2 | d1 | faithful neg flagged current | v2 | d2 |
|---|---:|---:|---:|---:|---:|---:|
| r895290 | 1/9 | 4/9 | +0.333 | 1/12 | 1/12 | +0.000 |
| r738057 | 5/18 | 9/18 | +0.222 | 0/6 | 1/6 | +0.167 |
| r944063 | 2/12 | 5/12 | +0.250 | 0/9 | 0/9 | +0.000 |
| r853774 | 4/12 | 5/12 | +0.083 | 0/9 | 0/9 | +0.000 |
| r778668 | 2/6 | 1/6 | -0.167 | 0/18 | 2/18 | +0.111 |
| r826693 | 4/9 | 4/9 | +0.000 | 0/12 | 0/12 | +0.000 |

- P1: 4 of 5 non-tied bundles higher, 1 tied and dropped, p = 0.1875. Fails.
- P2 (`cp-runs`): upper bound 0.1480. The mean difference is +0.0463, and 4 of 22 items were flagged in some v2 run.
  Fails.
- Verdict printed (SYNTHETIC): "NEITHER: the v2 brief did not catch more N plants than the current brief by the
  preregistered test (4 of 5 non-tied bundles higher, 1 tied; p = 0.1875 > 0.025), and the 97.5% upper bound on its
  extra mismatches on faithful negated statements is 0.148 > 0.10 (cp-runs). We do not adopt the v2 sentence. This
  says nothing about SR's results."

The BOTH and P2 ONLY sentences are exercised on hand-made rates in `tests/test_brief_confirm.py`
(`test_p1_p2_on_hand_made_rates`), which also checks the p-value and the bound.

## 3. Refusals (exit 2, nothing written)

| case | printed |
|---|---|
| one run's review.json removed (`--drop r826693/v2/2`) | `REFUSED: run r826693/v2/2: review.json is missing` |
| one manifest's effort set to medium (`--break r738057/current/1`) | `REFUSED: run r738057/current/1: manifest effort 'medium'` |
| no `--allow-synthetic` (the key has no SHA256SUMS beside it) | `REFUSED: w1686-key2.json sha256 is not the one SHA256SUMS lists` |

With SHA256SUMS present and no flag, analyze.py refuses `the manifest is synthetic`
(`test_synthetic_manifest_refused_outside_test_mode`).

## Notes

- In the operator tables, the label `none (hand-written)` means the base comes from a hand-written broken scheme
  (`scheme/broken-...`), not from a mutation operator. No statement is hand-written: every item text is the checker's.
- The current and v2 tables of synthetic filler flags are equal because the synthetic filler rate is the same in both
  arms.
