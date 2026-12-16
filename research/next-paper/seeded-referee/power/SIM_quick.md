# Seeded referee: power simulation before signing (QUICK grid, test fixture only)

Written by `sim.py` from `structure.json` (written by `structure.py`); do not edit. `uv run python research/next-paper/seeded-referee/power/sim.py --quick --check` reproduces this file, `sim_out_quick.json` and `SHA256SUMS_quick` byte for byte. The rule applied is `DECISION_RULE.md`, committed before any simulation code existed.

Seed: sha256 of `seeded referee power sim` as an integer (numpy SeedSequence, one spawn key per replicate). R = 40 replicates per cell, B = 200 bootstrap replicates inside the simulation (the study uses 10000), NI margin -0.15.

## Decision (DECISION_RULE.md, applied mechanically)

Planning cell: p 0.7 for rater and B1, rho 0.3, spec-file ICC 0.1, margin 0.15.

| stratum | cap | expected n (5-95%) | effective n: spec files (5-95%) | power | MC SE |
|---|---|---|---|---:|---:|
| S1 (TRUE-only) | K1 | 18.95 (13-25) | 10.32 (8-13) | 0.375 | 0.076 |
| S1 (TRUE-only) | K2 | 36.5 (25-47) | 10.68 (8-13) | 0.425 | 0.078 |
| S2 (not known false) | K1 | 44.15 (36-53) | 18.0 (15-21) | 0.525 | 0.079 |
| S2 (not known false) | K2 | 86.6 (73-101) | 19.32 (17-22) | 0.575 | 0.078 |
| S3 (all certified) | K1 | 107.55 (93-124) | 34.75 (31-38) | 0.800 | 0.063 |
| S3 (all certified) | K2 | 193.8 (161-223) | 35.2 (31-38) | 0.925 | 0.042 |

Rule: the narrowest of S1, S2 with planning power >= 0.8 under K1; else the narrowest under K2; else S2 under K2 with a smaller-n confirmatory test whose power is printed in the abstract. S3 is never selected.

**Selected: S2 under K2, the fallback** (neither S1 nor S2 reaches 0.8 under K1 or K2). Planning power of S2 K2: 0.575. The confirmatory test is the smaller-n test; this power is printed in the abstract.

Power is judged on the point estimate against 0.8; the MC SE is beside it.

## Expected structure

Bases: 73 (17 eligible arm S writer texts, 56 base writer run units), 71 draw clusters, 39 spec files. Eligible bases per replicate: mean 63.3 (52-71); share below 50: 0.0.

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
| S1 | K1 | 18.95 | 10.32 | 6.08 | 6.08 | 6.8 | 0.0 | 0.0 |
| S1 | K2 | 36.5 | 10.68 | 11.95 | 10.93 | 13.62 | 0.0 | 0.0 |
| S2 | K1 | 44.15 | 18.0 | 13.47 | 16.5 | 14.18 | 0.0 | 0.0 |
| S2 | K2 | 86.6 | 19.32 | 26.98 | 31.32 | 28.3 | 0.0 | 0.0 |
| S3 | K1 | 107.55 | 34.75 | 22.25 | 51.3 | 14.35 | 3.67 | 15.97 |
| S3 | K2 | 193.8 | 35.2 | 44.5 | 98.53 | 28.6 | 3.67 | 18.5 |

## The grid (reported; only the planning cell decides)

| stratum | cap | p | rho | ICC | n | spec files | power | MC SE |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| S1 | K1 | 0.7 | 0.3 | 0.1 | 18.95 | 10.32 | 0.375 | 0.076 |
| S1 | K2 | 0.7 | 0.3 | 0.1 | 36.5 | 10.68 | 0.425 | 0.078 |
| S2 | K1 | 0.7 | 0.3 | 0.1 | 44.15 | 18.0 | 0.525 | 0.079 |
| S2 | K2 | 0.7 | 0.3 | 0.1 | 86.6 | 19.32 | 0.575 | 0.078 |
| S3 | K1 | 0.7 | 0.3 | 0.1 | 107.55 | 34.75 | 0.800 | 0.063 |
| S3 | K2 | 0.7 | 0.3 | 0.1 | 193.8 | 35.2 | 0.925 | 0.042 |

Latent correlations used (threshold model; binary per-plant correlation rho at true catch p): p 0.7 rho 0.3: 0.4751.

## False-alarm co-primary (reference)

Exact one-sided McNemar, alpha 0.05, false alarms B1 0.25 vs rater 0.1, faithful n = 100 when at least 50 bases are eligible, else 2 x the eligible bases (section 8; mean over replicates 100.0, n = 100 in a share 1.0). Items independent (the test is per item).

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
