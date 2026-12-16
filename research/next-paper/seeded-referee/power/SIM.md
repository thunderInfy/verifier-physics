# Seeded referee: power simulation before signing

Written by `sim.py` from `structure.json` (written by `structure.py`); do not edit. `uv run python research/next-paper/seeded-referee/power/sim.py --check` reproduces this file, `sim_out.json` and `SHA256SUMS` byte for byte. The rule applied is `DECISION_RULE.md`, committed before any simulation code existed.

Seed: sha256 of `seeded referee power sim` as an integer (numpy SeedSequence, one spawn key per replicate). R = 1000 replicates per cell, B = 2000 bootstrap replicates inside the simulation (the study uses 10000), NI margin -0.15.

## Decision (DECISION_RULE.md, applied mechanically)

Planning cell: p 0.7 for rater and B1, rho 0.3, spec-file ICC 0.1, margin 0.15.

| stratum | cap | expected n (5-95%) | effective n: spec files (5-95%) | power | MC SE |
|---|---|---|---|---:|---:|
| S1 (TRUE-only) | K1 | 18.63 (13-23) | 9.85 (7-12) | 0.383 | 0.015 |
| S1 (TRUE-only) | K2 | 36.25 (26-44) | 10.47 (8-13) | 0.474 | 0.016 |
| S2 (not known false) | K1 | 43.41 (35-51) | 18.12 (15-21) | 0.501 | 0.016 |
| S2 (not known false) | K2 | 85.11 (70-98) | 19.34 (17-22) | 0.664 | 0.015 |
| S3 (all certified) | K1 | 107.71 (87-124) | 34.95 (31-38) | 0.749 | 0.014 |
| S3 (all certified) | K2 | 194.06 (159-222) | 35.4 (32-38) | 0.871 | 0.011 |

Rule: the narrowest of S1, S2 with planning power >= 0.8 under K1; else the narrowest under K2; else S2 under K2 with a smaller-n confirmatory test whose power is printed in the abstract. S3 is never selected.

**Selected: S2 under K2, the fallback** (neither S1 nor S2 reaches 0.8 under K1 or K2). Planning power of S2 K2: 0.664. The confirmatory test is the smaller-n test; this power is printed in the abstract.

Power is judged on the point estimate against 0.8; the MC SE is beside it.

## Expected structure

Bases: 73 (17 eligible arm S writer texts, 56 base writer run units), 71 draw clusters, 39 spec files. Eligible bases per replicate: mean 63.46 (53-71); share below 50: 0.019.

Sites per confirmatory atom on the study's bases (after the removals), by route class:

| atom | bases with a site | of them arm S | sites | route classes | removed |
|---|---:|---:|---:|---|---|
| O | 26 | 9 | 688 | none 285, prove:NonnegComb weights 32, prove:point 94, refute 235, telescoping only 42 | O-swap bound-variable rename 3 |
| C | 65 | 13 | 327 | none 58, prove:NonnegComb weights 4, prove:point 32, refute 200, telescoping only 33 | true literal equal to the reference's (EQUIVALENT) 33 |
| D | 16 | 7 | 45 | none 23, prove:NonnegComb weights 18, prove:point 4 | D rule a (refutation base) 1 |
| Q-b | 5 | 0 | 5 | refute 5 | none |
| N | 20 | 2 | 23 | none 8, refute 15 | none |

Calibration (probe pool, Lean truth by route class, after the removals, pooled over atoms):

| route class | TRUE | FALSE | UNKNOWN-exhausted |
|---|---:|---:|---:|
| none | 0 | 0 | 93 |
| prove:NonnegComb weights | 31 | 0 | 0 |
| prove:point | 27 | 0 | 0 |
| refute | 0 | 78 | 0 |
| telescoping only | 0 | 0 | 48 |

Certification (probe's drawn plants after the removals): C 7/7 (removed C07 (LC-PROVED)); D 11/11 (removed D01 (OS-UNDECIDED)); N 8/8; O 7/7 (removed O08 (BINDER-ORDER)); Q-b 4/4.

Expected plants per stratum and cap, and their atom composition (means over replicates):

| stratum | cap | n | spec files | O | C | D | Q-b | N |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| S1 | K1 | 18.63 | 9.85 | 5.95 | 6.01 | 6.68 | 0.0 | 0.0 |
| S1 | K2 | 36.25 | 10.47 | 11.79 | 11.06 | 13.39 | 0.0 | 0.0 |
| S2 | K1 | 43.41 | 18.12 | 12.81 | 16.88 | 13.72 | 0.0 | 0.0 |
| S2 | K2 | 85.11 | 19.34 | 25.68 | 31.98 | 27.45 | 0.0 | 0.0 |
| S3 | K1 | 107.71 | 34.95 | 21.61 | 52.48 | 13.88 | 3.72 | 16.02 |
| S3 | K2 | 194.06 | 35.4 | 43.26 | 100.8 | 27.76 | 3.72 | 18.52 |

## The grid (reported; only the planning cell decides)

| stratum | cap | p | rho | ICC | n | spec files | power | MC SE |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| S1 | K1 | 0.6 | 0.3 | 0.0 | 18.63 | 9.85 | 0.340 | 0.015 |
| S1 | K1 | 0.6 | 0.3 | 0.1 | 18.63 | 9.85 | 0.327 | 0.015 |
| S1 | K1 | 0.6 | 0.3 | 0.3 | 18.63 | 9.85 | 0.333 | 0.015 |
| S1 | K1 | 0.6 | 0.6 | 0.0 | 18.63 | 9.85 | 0.496 | 0.016 |
| S1 | K1 | 0.6 | 0.6 | 0.1 | 18.63 | 9.85 | 0.508 | 0.016 |
| S1 | K1 | 0.6 | 0.6 | 0.3 | 18.63 | 9.85 | 0.501 | 0.016 |
| S1 | K1 | 0.7 | 0.3 | 0.0 | 18.63 | 9.85 | 0.387 | 0.015 |
| S1 | K1 | 0.7 | 0.3 | 0.1 | 18.63 | 9.85 | 0.383 | 0.015 |
| S1 | K1 | 0.7 | 0.3 | 0.3 | 18.63 | 9.85 | 0.357 | 0.015 |
| S1 | K1 | 0.7 | 0.6 | 0.0 | 18.63 | 9.85 | 0.550 | 0.016 |
| S1 | K1 | 0.7 | 0.6 | 0.1 | 18.63 | 9.85 | 0.550 | 0.016 |
| S1 | K1 | 0.7 | 0.6 | 0.3 | 18.63 | 9.85 | 0.541 | 0.016 |
| S1 | K1 | 0.85 | 0.3 | 0.0 | 18.63 | 9.85 | 0.541 | 0.016 |
| S1 | K1 | 0.85 | 0.3 | 0.1 | 18.63 | 9.85 | 0.524 | 0.016 |
| S1 | K1 | 0.85 | 0.3 | 0.3 | 18.63 | 9.85 | 0.499 | 0.016 |
| S1 | K1 | 0.85 | 0.6 | 0.0 | 18.63 | 9.85 | 0.677 | 0.015 |
| S1 | K1 | 0.85 | 0.6 | 0.1 | 18.63 | 9.85 | 0.686 | 0.015 |
| S1 | K1 | 0.85 | 0.6 | 0.3 | 18.63 | 9.85 | 0.671 | 0.015 |
| S1 | K2 | 0.6 | 0.3 | 0.0 | 36.25 | 10.47 | 0.448 | 0.016 |
| S1 | K2 | 0.6 | 0.3 | 0.1 | 36.25 | 10.47 | 0.409 | 0.015 |
| S1 | K2 | 0.6 | 0.3 | 0.3 | 36.25 | 10.47 | 0.399 | 0.015 |
| S1 | K2 | 0.6 | 0.6 | 0.0 | 36.25 | 10.47 | 0.631 | 0.015 |
| S1 | K2 | 0.6 | 0.6 | 0.1 | 36.25 | 10.47 | 0.604 | 0.015 |
| S1 | K2 | 0.6 | 0.6 | 0.3 | 36.25 | 10.47 | 0.586 | 0.016 |
| S1 | K2 | 0.7 | 0.3 | 0.0 | 36.25 | 10.47 | 0.499 | 0.016 |
| S1 | K2 | 0.7 | 0.3 | 0.1 | 36.25 | 10.47 | 0.474 | 0.016 |
| S1 | K2 | 0.7 | 0.3 | 0.3 | 36.25 | 10.47 | 0.445 | 0.016 |
| S1 | K2 | 0.7 | 0.6 | 0.0 | 36.25 | 10.47 | 0.690 | 0.015 |
| S1 | K2 | 0.7 | 0.6 | 0.1 | 36.25 | 10.47 | 0.671 | 0.015 |
| S1 | K2 | 0.7 | 0.6 | 0.3 | 36.25 | 10.47 | 0.646 | 0.015 |
| S1 | K2 | 0.85 | 0.3 | 0.0 | 36.25 | 10.47 | 0.655 | 0.015 |
| S1 | K2 | 0.85 | 0.3 | 0.1 | 36.25 | 10.47 | 0.659 | 0.015 |
| S1 | K2 | 0.85 | 0.3 | 0.3 | 36.25 | 10.47 | 0.627 | 0.015 |
| S1 | K2 | 0.85 | 0.6 | 0.0 | 36.25 | 10.47 | 0.801 | 0.013 |
| S1 | K2 | 0.85 | 0.6 | 0.1 | 36.25 | 10.47 | 0.808 | 0.013 |
| S1 | K2 | 0.85 | 0.6 | 0.3 | 36.25 | 10.47 | 0.792 | 0.013 |
| S2 | K1 | 0.6 | 0.3 | 0.0 | 43.41 | 18.12 | 0.462 | 0.016 |
| S2 | K1 | 0.6 | 0.3 | 0.1 | 43.41 | 18.12 | 0.438 | 0.016 |
| S2 | K1 | 0.6 | 0.3 | 0.3 | 43.41 | 18.12 | 0.436 | 0.016 |
| S2 | K1 | 0.6 | 0.6 | 0.0 | 43.41 | 18.12 | 0.656 | 0.015 |
| S2 | K1 | 0.6 | 0.6 | 0.1 | 43.41 | 18.12 | 0.622 | 0.015 |
| S2 | K1 | 0.6 | 0.6 | 0.3 | 43.41 | 18.12 | 0.598 | 0.015 |
| S2 | K1 | 0.7 | 0.3 | 0.0 | 43.41 | 18.12 | 0.509 | 0.016 |
| S2 | K1 | 0.7 | 0.3 | 0.1 | 43.41 | 18.12 | 0.501 | 0.016 |
| S2 | K1 | 0.7 | 0.3 | 0.3 | 43.41 | 18.12 | 0.466 | 0.016 |
| S2 | K1 | 0.7 | 0.6 | 0.0 | 43.41 | 18.12 | 0.708 | 0.014 |
| S2 | K1 | 0.7 | 0.6 | 0.1 | 43.41 | 18.12 | 0.685 | 0.015 |
| S2 | K1 | 0.7 | 0.6 | 0.3 | 43.41 | 18.12 | 0.664 | 0.015 |
| S2 | K1 | 0.85 | 0.3 | 0.0 | 43.41 | 18.12 | 0.683 | 0.015 |
| S2 | K1 | 0.85 | 0.3 | 0.1 | 43.41 | 18.12 | 0.667 | 0.015 |
| S2 | K1 | 0.85 | 0.3 | 0.3 | 43.41 | 18.12 | 0.644 | 0.015 |
| S2 | K1 | 0.85 | 0.6 | 0.0 | 43.41 | 18.12 | 0.807 | 0.013 |
| S2 | K1 | 0.85 | 0.6 | 0.1 | 43.41 | 18.12 | 0.816 | 0.012 |
| S2 | K1 | 0.85 | 0.6 | 0.3 | 43.41 | 18.12 | 0.797 | 0.013 |
| S2 | K2 | 0.6 | 0.3 | 0.0 | 85.11 | 19.34 | 0.603 | 0.015 |
| S2 | K2 | 0.6 | 0.3 | 0.1 | 85.11 | 19.34 | 0.575 | 0.016 |
| S2 | K2 | 0.6 | 0.3 | 0.3 | 85.11 | 19.34 | 0.537 | 0.016 |
| S2 | K2 | 0.6 | 0.6 | 0.0 | 85.11 | 19.34 | 0.810 | 0.012 |
| S2 | K2 | 0.6 | 0.6 | 0.1 | 85.11 | 19.34 | 0.780 | 0.013 |
| S2 | K2 | 0.6 | 0.6 | 0.3 | 85.11 | 19.34 | 0.763 | 0.013 |
| S2 | K2 | 0.7 | 0.3 | 0.0 | 85.11 | 19.34 | 0.678 | 0.015 |
| S2 | K2 | 0.7 | 0.3 | 0.1 | 85.11 | 19.34 | 0.664 | 0.015 |
| S2 | K2 | 0.7 | 0.3 | 0.3 | 85.11 | 19.34 | 0.601 | 0.015 |
| S2 | K2 | 0.7 | 0.6 | 0.0 | 85.11 | 19.34 | 0.842 | 0.011 |
| S2 | K2 | 0.7 | 0.6 | 0.1 | 85.11 | 19.34 | 0.817 | 0.012 |
| S2 | K2 | 0.7 | 0.6 | 0.3 | 85.11 | 19.34 | 0.790 | 0.013 |
| S2 | K2 | 0.85 | 0.3 | 0.0 | 85.11 | 19.34 | 0.821 | 0.012 |
| S2 | K2 | 0.85 | 0.3 | 0.1 | 85.11 | 19.34 | 0.804 | 0.013 |
| S2 | K2 | 0.85 | 0.3 | 0.3 | 85.11 | 19.34 | 0.778 | 0.013 |
| S2 | K2 | 0.85 | 0.6 | 0.0 | 85.11 | 19.34 | 0.928 | 0.008 |
| S2 | K2 | 0.85 | 0.6 | 0.1 | 85.11 | 19.34 | 0.934 | 0.008 |
| S2 | K2 | 0.85 | 0.6 | 0.3 | 85.11 | 19.34 | 0.898 | 0.010 |
| S3 | K1 | 0.6 | 0.3 | 0.0 | 107.71 | 34.95 | 0.720 | 0.014 |
| S3 | K1 | 0.6 | 0.3 | 0.1 | 107.71 | 34.95 | 0.698 | 0.015 |
| S3 | K1 | 0.6 | 0.3 | 0.3 | 107.71 | 34.95 | 0.650 | 0.015 |
| S3 | K1 | 0.6 | 0.6 | 0.0 | 107.71 | 34.95 | 0.872 | 0.011 |
| S3 | K1 | 0.6 | 0.6 | 0.1 | 107.71 | 34.95 | 0.867 | 0.011 |
| S3 | K1 | 0.6 | 0.6 | 0.3 | 107.71 | 34.95 | 0.846 | 0.011 |
| S3 | K1 | 0.7 | 0.3 | 0.0 | 107.71 | 34.95 | 0.752 | 0.014 |
| S3 | K1 | 0.7 | 0.3 | 0.1 | 107.71 | 34.95 | 0.749 | 0.014 |
| S3 | K1 | 0.7 | 0.3 | 0.3 | 107.71 | 34.95 | 0.719 | 0.014 |
| S3 | K1 | 0.7 | 0.6 | 0.0 | 107.71 | 34.95 | 0.900 | 0.009 |
| S3 | K1 | 0.7 | 0.6 | 0.1 | 107.71 | 34.95 | 0.909 | 0.009 |
| S3 | K1 | 0.7 | 0.6 | 0.3 | 107.71 | 34.95 | 0.893 | 0.010 |
| S3 | K1 | 0.85 | 0.3 | 0.0 | 107.71 | 34.95 | 0.910 | 0.009 |
| S3 | K1 | 0.85 | 0.3 | 0.1 | 107.71 | 34.95 | 0.887 | 0.010 |
| S3 | K1 | 0.85 | 0.3 | 0.3 | 107.71 | 34.95 | 0.875 | 0.011 |
| S3 | K1 | 0.85 | 0.6 | 0.0 | 107.71 | 34.95 | 0.972 | 0.005 |
| S3 | K1 | 0.85 | 0.6 | 0.1 | 107.71 | 34.95 | 0.967 | 0.006 |
| S3 | K1 | 0.85 | 0.6 | 0.3 | 107.71 | 34.95 | 0.961 | 0.006 |
| S3 | K2 | 0.6 | 0.3 | 0.0 | 194.06 | 35.4 | 0.851 | 0.011 |
| S3 | K2 | 0.6 | 0.3 | 0.1 | 194.06 | 35.4 | 0.833 | 0.012 |
| S3 | K2 | 0.6 | 0.3 | 0.3 | 194.06 | 35.4 | 0.777 | 0.013 |
| S3 | K2 | 0.6 | 0.6 | 0.0 | 194.06 | 35.4 | 0.957 | 0.006 |
| S3 | K2 | 0.6 | 0.6 | 0.1 | 194.06 | 35.4 | 0.953 | 0.007 |
| S3 | K2 | 0.6 | 0.6 | 0.3 | 194.06 | 35.4 | 0.939 | 0.008 |
| S3 | K2 | 0.7 | 0.3 | 0.0 | 194.06 | 35.4 | 0.896 | 0.010 |
| S3 | K2 | 0.7 | 0.3 | 0.1 | 194.06 | 35.4 | 0.871 | 0.011 |
| S3 | K2 | 0.7 | 0.3 | 0.3 | 194.06 | 35.4 | 0.826 | 0.012 |
| S3 | K2 | 0.7 | 0.6 | 0.0 | 194.06 | 35.4 | 0.974 | 0.005 |
| S3 | K2 | 0.7 | 0.6 | 0.1 | 194.06 | 35.4 | 0.975 | 0.005 |
| S3 | K2 | 0.7 | 0.6 | 0.3 | 194.06 | 35.4 | 0.955 | 0.007 |
| S3 | K2 | 0.85 | 0.3 | 0.0 | 194.06 | 35.4 | 0.967 | 0.006 |
| S3 | K2 | 0.85 | 0.3 | 0.1 | 194.06 | 35.4 | 0.964 | 0.006 |
| S3 | K2 | 0.85 | 0.3 | 0.3 | 194.06 | 35.4 | 0.944 | 0.007 |
| S3 | K2 | 0.85 | 0.6 | 0.0 | 194.06 | 35.4 | 0.996 | 0.002 |
| S3 | K2 | 0.85 | 0.6 | 0.1 | 194.06 | 35.4 | 0.996 | 0.002 |
| S3 | K2 | 0.85 | 0.6 | 0.3 | 194.06 | 35.4 | 0.992 | 0.003 |

Latent correlations used (threshold model; binary per-plant correlation rho at true catch p): p 0.6 rho 0.3: 0.459, p 0.6 rho 0.6: 0.8118, p 0.7 rho 0.3: 0.4751, p 0.7 rho 0.6: 0.8206, p 0.85 rho 0.3: 0.5334, p 0.85 rho 0.6: 0.8493.

## False-alarm co-primary (reference)

Exact one-sided McNemar, alpha 0.05, false alarms B1 0.25 vs rater 0.1, faithful n = 100 when at least 50 bases are eligible, else 2 x the eligible bases (section 8; mean over replicates 99.9, n = 100 in a share 0.981). Items independent (the test is per item).

| rho | attainable | rho used | power at n 100 | power over the replicates' n |
|---:|---|---:|---:|---:|
| 0.3 | yes | 0.3 | 0.944 | 0.944 |
| 0.6 | no (max 0.5774) | 0.5774 | 1.000 | 1.000 |

## Model and assumptions

1. **Bases.** The study's bases are the 17 eligible arm S writer texts (their own text; 15 draw clusters) and the 56
   units of `bases/units.txt` (56 clusters). The 56 writer texts do not exist before signing, so each unit's
   reference statement stands in for its text when sites are counted and classified (the probe's population table
   did the same). A writer text keeps the reference's claim, so its sites and route classes should be close; the
   surface can differ, so the per-base site counts are approximate. One difference is known and goes against
   supply: the arm S writer texts of conservation units (cl12, cl13, cl15) are written in update form and give 14 O
   sites each (route `telescoping only`, so UNKNOWN-exhausted: S2, not S1), while the reference statements of the new
   conservation units give no O site; S2 may be undercounted there, S1 is not affected. No BINDER-ORDER base is
   expected (arm S had none in 20).
2. **Eligibility of the 56 new bases.** Per replicate, a rate r ~ Beta(17.5, 3.5) (arm S's 17 usable of 20, Jeffreys
   prior), then each new base eligible independently with probability r (a beta-binomial count). The arm S bases are
   eligible in every replicate.
3. **Sites.** `structure.py` runs the probe's revised rules (`plant4.candidates`) on every base: O and C without the
   superbee bases (rule d), D (narrowing, D-open / D-close / D-half, on non-refutation bases) together with the
   MonotoneOn3 arm (D-mono-half) as one atom D with one cap (PREREG section 5 folds both into D), Q-b on bases with
   a refutation route (rule c), N. Removed before the simulation, as DECISION_RULE.md fixes: every D rule-a site (D
   on a refutation base: rule a is dropped, so such a base gives no D narrowing site); O-swaps that are bound-variable
   renames (the two names adjacent in one ∀ / ∃ binder group, and the plant equal to the base after exchanging them
   everywhere except at the binders: O08's case; under `fun` the order matters, so O03 / O05 stay); and sites whose
   plant is EQUIVALENT whenever its route says TRUE: a parameter-free true literal (a closed true statement is
   equivalent to its true reference), or a TRUE plant of a consistency identity (the identity still holds only when
   the planted term sits under a zero factor such as `(q 0 - q 0)`, so its terms equal the reference's everywhere:
   C07's case, LC-PROVED). These are C's consistency identities (14 TRUE pairs in the probe pool).
4. **Caps and the draw.** K1: at most 1 plant per base per atom; K2: at most 2. Quotas are assumed not binding (at
   these supplies the draw takes every slot the cap allows), so every eligible base with a site gives
   min(cap, sites) plants per atom, the sites taken uniformly at random without replacement (the study takes them in
   SEED_P hash order on texts that do not exist yet, which is uniform for this purpose). The section 8 cap of 2 per
   draw cluster is not applied on top: only cl56 and cl57 have two bases (both arm S), and the cap is stated per base.
5. **Truth yield.** Each site's route class is computed in Python with the probe's `truth.full_routes`: `refute` (an
   os_refute can be stated), `prove:<route>` (a deciding os_prove: NonnegComb weights, a point, a pinned point),
   `telescoping only` (only the Conserves route), `none`. On the probe's pool (about 300 pairs, Lean truth known
   for every one) the class decided the Lean verdict without exception: refute -> FALSE, deciding prove -> TRUE,
   telescoping only / none -> UNKNOWN-exhausted. Per replicate, each class's outcome probabilities are drawn from
   Dirichlet(calibration counts + 1/2), pooled over atoms (pairs counted as independent, which overstates the
   calibration's precision a little; with no exception in about 300 pairs the leak to other outcomes is small
   anyway), and each drawn site's truth from them (a Dirichlet-multinomial count per stratum). UNKNOWN-timeout never
   occurred in the probe and is not modelled.
6. **Certification.** A drawn plant is a target only if Lean certifies it (certified-MISMATCH, or certified-FALSE for
   Q-b). Per replicate and atom, a rate c ~ Beta(k + 1/2, n - k + 1/2) from the probe's drawn plants after the
   removals (every one of them was certified), each plant certified with probability c. TRUE plants that the
   comparator would label EQUIVALENT beyond the removed closed literals fall in this uncertainty.
7. **Strata.** S1: certified and TRUE, atoms O, C, D. S2: certified and TRUE or UNKNOWN-exhausted, atoms O, C, D.
   S3: certified, any truth, atoms O, C, D, Q-b, N (certified-FALSE Q-b plants included: "all certified"). S1 is a
   subset of S2 and S2 of S3 in every replicate.
8. **Outcomes.** Latent-Gaussian threshold model. A plant in spec file j has rater latent
   Z_r = sqrt(ICC) U_j + sqrt(1 - ICC) e and B1 latent Z_b = sqrt(ICC) V_j + sqrt(1 - ICC) f; a catch is Z < the
   p-quantile. corr(U_j, V_j) = corr(e, f) = rho_lat, so corr(Z_r, Z_b) = rho_lat; rho_lat is solved so that the
   binary per-plant correlation of the two catches equals rho (table above). The ICC is on the latent scale, the
   same for both raters. p is the same for rater and B1 (true difference 0). Spec-file effects and plant noise are
   drawn once per replicate and shared by every cell, cap and stratum (common random numbers).
9. **Test.** Section 12's co-primary: analysis clusters are spec files; a cluster's score is the mean of
   (rater catch - B1 catch) over its plants in the stratum; the estimate is the mean of the m cluster scores; the
   bootstrap uses the study's own draws (SEED_B, PREREG-S section 11's scheme: replicate b, draw i = int(sha256(SEED_B
   \n b \n i)) mod m), the first B of them; the lower one-sided 95% bound is the ceil(0.05 B)-th smallest replicate
   (the 100th of 2000; the 500th of 10000 in the study, an assumption since section 12 does not name the order
   statistic). Pass iff the bound is above -0.15. A replicate with no plant in the stratum fails.
10. **False alarms.** For reference only: the faithful n follows the replicate's eligible bases (section 8); the
   binary correlation of the two alarms is capped at its attainable maximum for marginals 0.10 / 0.25 (0.577), so
   rho 0.6 is shown at that maximum.

## Inputs (sha256)

- `power/DECISION_RULE.md`: `494c7b9912a51fb527de6436f5c7645241f53fa79acab53c0260ddd630df50a8`
- `power/structure.py`: `2a68072d18ebe7cb3813a729aa172b11eb684a626f6fd01851b6c941966f3dc3`
- `power/structure.json`: `e77202b0894ff23e15af3f46a5f33d95ef5396432b11ea93c3326b327763019f`
- `bases/units.txt`: `cad628f5b46217748c6223aa821b37341796b977372ad06989294faf7396fec0`
- `probe/v4/supply.json`: `b082cbf3cac4d4a57b67d4454e223b2374fb0169552d6af83d1e1777f7aeb17b`
- `probe/v4/results.json`: `9a8bfcf97504a5288aa19bdebdc3c434a64746f30f0da8d193d2a4957e9a3fed`
- `probe/v4/truth.json`: `55a3f73fdd4f509ffa0c17771ed520ae1402666b610b18d04e5adb3639c66d45`
