# Seeded referee: power simulation, extra rows (reported only) (QUICK run, test fixture only)

Written by `extra.py`; do not edit. `uv run python research/next-paper/seeded-referee/power/extra.py --quick --check` reproduces this file, `extra_out_quick.json` and `EXTRA_SHA256SUMS_quick` byte for byte.

**Nothing here changes the decision.** `DECISION_RULE.md` was applied by `sim.py` (`SIM.md`): S2 under K2, the fallback, planning power 0.664. These rows are reported beside it.

Seed: sha256 of `seeded referee power sim extra` as an integer (numpy SeedSequence, one spawn key per replicate). R = 40 replicates; every row is computed on the same replicates (one shared draw of bases, sites, truth, certification, latent outcomes and faithful items per replicate). The structure, outcome model and bootstrap draws are `sim.py`'s (imported, not copied): its `realize`, `masks`, its latent threshold model and the study's SEED_B draws, the first B = 200 (and 1000) of them. Because the seed differs, the planning-cell power here is a fresh Monte Carlo estimate of the one in `SIM.md`, not the same number.

## 1. Size of the catch NI test at the margin

Null at the boundary: true rater catch 0.55, B1 0.7 (difference -0.15 = the margin), binary per-plant correlation 0.3 (latent 0.4746), spec-file ICC 0.1. Size = the share of replicates whose lower bound exceeds -0.15 (nominal 0.05). Power = the same test at the planning cell (p 0.7 both, rho 0.3, ICC 0.1). ± is the Monte Carlo SE.

| stratum | cap | bound | size (nominal 0.05) | power at the planning cell |
|---|---|---|---:|---:|
| S2 | K2 | percentile, 100th of 2000 (section 12 as sim.py runs it) | 0.025 ± 0.025 | 0.625 ± 0.076 |
| S2 | K2 | percentile, 500th of 10000 (the study's B) | 0.050 ± 0.035 | 0.575 ± 0.078 |
| S2 | K2 | cluster-level t, df m - 1 | 0.025 ± 0.025 | 0.525 ± 0.079 |
| S2 | K2 | BCa percentile (B 2000, jackknife over spec files) | 0.025 ± 0.025 | 0.600 ± 0.077 |
| S2 | K2 | studentized bootstrap (B 2000) | 0.025 ± 0.025 | 0.550 ± 0.079 |
| S2 | K1 | percentile, 100th of 2000 (section 12 as sim.py runs it) | 0.125 ± 0.052 | 0.575 ± 0.078 |
| S2 | K1 | percentile, 500th of 10000 (the study's B) | 0.125 ± 0.052 | 0.550 ± 0.079 |
| S3 | K2 | percentile, 100th of 2000 (section 12 as sim.py runs it) | 0.000 ± 0.000 | 0.875 ± 0.052 |
| S3 | K2 | percentile, 500th of 10000 (the study's B) | 0.025 ± 0.025 | 0.875 ± 0.052 |

Size of the section 12 test at S2/K2: 0.025 ± 0.025; not above 0.07 (the alternatives are shown anyway). Bounds at S2/K2 whose size is within 2 MC SE of 0.05 or below: percentile, 100th of 2000 (section 12 as sim.py runs it), percentile, 500th of 10000 (the study's B), cluster-level t, df m - 1, BCa percentile (B 2000, jackknife over spec files), studentized bootstrap (B 2000).

## 2. Power vs added spec files (S2/K2, planning cell)

Each added spec file is a copy of the median S2 spec file: `benchmark/scheme-claims/specs/advection-upwind-update-form.json` (expected S2/K2 plants 3.749, the lower median of the 21 S2 spec files, those with an O, C or D site whose route class is not `refute`; their range 0.803-13.667. The other 18 reach S2 at most through the calibration prior's leak (a `refute` site that comes out TRUE or UNKNOWN), under 0.1 plants a replicate. Its bases: pilot 1 w06, unit benchmark/scheme-claims ["specs/advection-upwind-update-form.json", {}] :: conservation :: conservation :: VERIFIED). A copy's bases are new texts, eligible with the replicate's writer-run rate; their sites, route classes, truth and certification are drawn as for the originals; each copy is its own analysis cluster with its own spec-file effect.

| added spec files k | expected n | spec files in the test | power |
|---:|---:|---:|---:|
| 0 | 86.17 | 19.1 | 0.625 ± 0.076 |
| 4 | 98.55 | 22.82 | 0.650 ± 0.075 |
| 8 | 110.47 | 26.57 | 0.625 ± 0.076 |
| 12 | 123.92 | 30.43 | 0.725 ± 0.071 |
| 16 | 136.38 | 34.27 | 0.750 ± 0.069 |

First k with power >= 0.8: not reached by k = 16. This informs a supply decision; it is not a rule.

## 3. False alarms on the faithful items without a leading ¬

Exact one-sided McNemar (alpha 0.05), false alarms rater 0.1 vs B1 0.25, binary correlation 0.3, items independent. The faithful items per replicate: n = 100 if >= 50 bases are eligible, else 2 x eligible; half unmutated texts (on distinct bases, drawn uniformly from the eligible), half rewrites (drawn uniformly over the remaining per-base slots: at most 2 items per base). An item has a leading ¬ iff its base does (the 20 REFUTED bases of 73: 18 of the 56 new, 2 of the 17 arm S; checked when this was written: on all 73 bases, REFUTED = the writer text and the reference statement begin with ¬), except that a rewrite of a ¬ base loses the ¬ with probability 0.3 (an assumption: the polarity rewrites can move the negation inward). A rewrite of a base without ¬ is assumed never to gain a leading one.

| set | n mean (5-95%) | power, exact over the replicates' n | power, simulated |
|---|---|---:|---:|
| full | 100.0 (100-100) | 0.944 | 0.875 ± 0.052 |
| no leading ¬ | 77.33 (74-82) | 0.870 | 0.825 ± 0.060 |

Full set at n = 100: 0.944 (SIM.md: 0.944).

## 4. Adverse count of `unclear` verdicts

Each verdict is `unclear` independently of the item with rate u (rater) or u_B1 (B1), and otherwise as in the model. Adverse count: on faithful items a rater `unclear` counts as flagged and a B1 `unclear` as not flagged; on catch targets a rater `unclear` counts as not caught and a B1 `unclear` as caught. So the rater's false-alarm rate is u + (1 - u) 0.10 and B1's (1 - u_B1) 0.25; the rater's catch (1 - u) 0.7 and B1's u_B1 + (1 - u_B1) 0.7.

| u rater | u B1 | catch NI S2/K2 power | false alarms, full set: exact over n | simulated | no-¬ subset: exact over n |
|---:|---:|---:|---:|---:|---:|
| 0.0 | 0.0 | 0.625 ± 0.076 | 0.944 | 0.875 ± 0.052 | 0.870 |
| 0.0 | 0.05 | 0.525 ± 0.079 | 0.904 | 0.875 ± 0.052 | 0.811 |
| 0.05 | 0.0 | 0.450 ± 0.079 | 0.625 | 0.575 ± 0.078 | 0.513 |
| 0.05 | 0.05 | 0.400 ± 0.077 | 0.527 | 0.475 ± 0.079 | 0.426 |
| 0.1 | 0.0 | 0.375 ± 0.076 | 0.250 | 0.350 ± 0.075 | 0.201 |
| 0.1 | 0.05 | 0.300 ± 0.072 | 0.181 | 0.250 ± 0.069 | 0.148 |
| 0.2 | 0.0 | 0.075 ± 0.042 | 0.010 | 0.025 ± 0.025 | 0.011 |
| 0.2 | 0.05 | 0.075 ± 0.042 | 0.005 | 0.025 ± 0.025 | 0.007 |

## 5. Joint (intersection-union) power

Catch NI (S2/K2, planning cell, section 12 bound) and false alarms (full set) in the same replicate, one shared draw of bases. The two tests share only the base draw (eligibility moves the faithful n); the model has no link between a rater's catch and its false alarms, so the joint rate is close to the product of the marginals.

| u rater | u B1 | catch | false alarms | both | product of marginals |
|---:|---:|---:|---:|---:|---:|
| 0.0 | 0.0 | 0.625 ± 0.076 | 0.875 ± 0.052 | 0.600 ± 0.077 | 0.547 |
| 0.05 | 0.0 | 0.450 ± 0.079 | 0.575 ± 0.078 | 0.300 ± 0.072 | 0.259 |
| 0.05 | 0.05 | 0.400 ± 0.077 | 0.475 ± 0.079 | 0.175 ± 0.060 | 0.190 |

## 6. A rule-based source of new spec files (count only)

Not computed in the quick run (it reads the repository's committed spec files; the full run does).

## Inputs (sha256)

- `power/sim.py`: `473f739ec3ebe82d8ca132f62cd2a0c63e6038a877842ce4905ce81a9d424f5a`
- `power/SHA256SUMS`: `2a6a2120f86438f3f6ba0655e6c0ad513a6294663626c1570b8c14e65eb1f246`
- `power/DECISION_RULE.md`: `494c7b9912a51fb527de6436f5c7645241f53fa79acab53c0260ddd630df50a8`
- `power/structure.json`: `e77202b0894ff23e15af3f46a5f33d95ef5396432b11ea93c3326b327763019f`
