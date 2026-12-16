# Seeded referee: power simulation, extra rows (reported only)

Written by `extra.py`; do not edit. `uv run python research/next-paper/seeded-referee/power/extra.py --check` reproduces this file, `extra_out.json` and `EXTRA_SHA256SUMS` byte for byte.

**Nothing here changes the decision.** `DECISION_RULE.md` was applied by `sim.py` (`SIM.md`): S2 under K2, the fallback, planning power 0.664. These rows are reported beside it.

Seed: sha256 of `seeded referee power sim extra` as an integer (numpy SeedSequence, one spawn key per replicate). R = 4000 replicates; every row is computed on the same replicates (one shared draw of bases, sites, truth, certification, latent outcomes and faithful items per replicate). The structure, outcome model and bootstrap draws are `sim.py`'s (imported, not copied): its `realize`, `masks`, its latent threshold model and the study's SEED_B draws, the first B = 2000 (and 10000) of them. Because the seed differs, the planning-cell power here is a fresh Monte Carlo estimate of the one in `SIM.md`, not the same number.

## 1. Size of the catch NI test at the margin

Null at the boundary: true rater catch 0.55, B1 0.7 (difference -0.15 = the margin), binary per-plant correlation 0.3 (latent 0.4746), spec-file ICC 0.1. Size = the share of replicates whose lower bound exceeds -0.15 (nominal 0.05). Power = the same test at the planning cell (p 0.7 both, rho 0.3, ICC 0.1). ± is the Monte Carlo SE.

| stratum | cap | bound | size (nominal 0.05) | power at the planning cell |
|---|---|---|---:|---:|
| S2 | K2 | percentile, 100th of 2000 (section 12 as sim.py runs it) | 0.063 ± 0.004 | 0.638 ± 0.008 |
| S2 | K2 | percentile, 500th of 10000 (the study's B) | 0.063 ± 0.004 | 0.637 ± 0.008 |
| S2 | K2 | cluster-level t, df m - 1 | 0.051 ± 0.004 | 0.595 ± 0.008 |
| S2 | K2 | BCa percentile (B 2000, jackknife over spec files) | 0.071 ± 0.004 | 0.619 ± 0.008 |
| S2 | K2 | studentized bootstrap (B 2000) | 0.057 ± 0.004 | 0.572 ± 0.008 |
| S2 | K1 | percentile, 100th of 2000 (section 12 as sim.py runs it) | 0.060 ± 0.004 | 0.476 ± 0.008 |
| S2 | K1 | percentile, 500th of 10000 (the study's B) | 0.060 ± 0.004 | 0.476 ± 0.008 |
| S3 | K2 | percentile, 100th of 2000 (section 12 as sim.py runs it) | 0.050 ± 0.003 | 0.870 ± 0.005 |
| S3 | K2 | percentile, 500th of 10000 (the study's B) | 0.051 ± 0.004 | 0.870 ± 0.005 |

Size of the section 12 test at S2/K2: 0.063 ± 0.004; not above 0.07 (the alternatives are shown anyway). Bounds at S2/K2 whose size is within 2 MC SE of 0.05 or below: cluster-level t, df m - 1, studentized bootstrap (B 2000).

## 2. Power vs added spec files (S2/K2, planning cell)

Each added spec file is a copy of the median S2 spec file: `benchmark/scheme-claims/specs/advection-upwind-update-form.json` (expected S2/K2 plants 3.749, the lower median of the 21 S2 spec files, those with an O, C or D site whose route class is not `refute`; their range 0.803-13.667. The other 18 reach S2 at most through the calibration prior's leak (a `refute` site that comes out TRUE or UNKNOWN), under 0.1 plants a replicate. Its bases: pilot 1 w06, unit benchmark/scheme-claims ["specs/advection-upwind-update-form.json", {}] :: conservation :: conservation :: VERIFIED). A copy's bases are new texts, eligible with the replicate's writer-run rate; their sites, route classes, truth and certification are drawn as for the originals; each copy is its own analysis cluster with its own spec-file effect.

| added spec files k | expected n | spec files in the test | power |
|---:|---:|---:|---:|
| 0 | 85.48 | 19.35 | 0.638 ± 0.008 |
| 4 | 98.46 | 23.18 | 0.693 ± 0.007 |
| 8 | 111.56 | 27.01 | 0.742 ± 0.007 |
| 12 | 124.5 | 30.81 | 0.782 ± 0.006 |
| 16 | 137.53 | 34.64 | 0.819 ± 0.006 |

First k with power >= 0.8: 16. This informs a supply decision; it is not a rule.

## 3. False alarms on the faithful items without a leading ¬

Exact one-sided McNemar (alpha 0.05), false alarms rater 0.1 vs B1 0.25, binary correlation 0.3, items independent. The faithful items per replicate: n = 100 if >= 50 bases are eligible, else 2 x eligible; half unmutated texts (on distinct bases, drawn uniformly from the eligible), half rewrites (drawn uniformly over the remaining per-base slots: at most 2 items per base). An item has a leading ¬ iff its base does (the 20 REFUTED bases of 73: 18 of the 56 new, 2 of the 17 arm S; checked when this was written: on all 73 bases, REFUTED = the writer text and the reference statement begin with ¬), except that a rewrite of a ¬ base loses the ¬ with probability 0.3 (an assumption: the polarity rewrites can move the negation inward). A rewrite of a base without ¬ is assumed never to gain a leading one.

| set | n mean (5-95%) | power, exact over the replicates' n | power, simulated |
|---|---|---:|---:|
| full | 99.91 (100-100) | 0.944 | 0.946 ± 0.004 |
| no leading ¬ | 77.26 (72-82) | 0.870 | 0.874 ± 0.005 |

Full set at n = 100: 0.944 (SIM.md: 0.944).

## 4. Adverse count of `unclear` verdicts

Each verdict is `unclear` independently of the item with rate u (rater) or u_B1 (B1), and otherwise as in the model. Adverse count: on faithful items a rater `unclear` counts as flagged and a B1 `unclear` as not flagged; on catch targets a rater `unclear` counts as not caught and a B1 `unclear` as caught. So the rater's false-alarm rate is u + (1 - u) 0.10 and B1's (1 - u_B1) 0.25; the rater's catch (1 - u) 0.7 and B1's u_B1 + (1 - u_B1) 0.7.

| u rater | u B1 | catch NI S2/K2 power | false alarms, full set: exact over n | simulated | no-¬ subset: exact over n |
|---:|---:|---:|---:|---:|---:|
| 0.0 | 0.0 | 0.638 ± 0.008 | 0.944 | 0.946 ± 0.004 | 0.870 |
| 0.0 | 0.05 | 0.570 ± 0.008 | 0.904 | 0.905 ± 0.005 | 0.810 |
| 0.05 | 0.0 | 0.463 ± 0.008 | 0.624 | 0.635 ± 0.008 | 0.513 |
| 0.05 | 0.05 | 0.401 ± 0.008 | 0.527 | 0.534 ± 0.008 | 0.426 |
| 0.1 | 0.0 | 0.299 ± 0.007 | 0.250 | 0.250 ± 0.007 | 0.200 |
| 0.1 | 0.05 | 0.239 ± 0.007 | 0.181 | 0.185 ± 0.006 | 0.148 |
| 0.2 | 0.0 | 0.086 ± 0.004 | 0.010 | 0.009 ± 0.002 | 0.011 |
| 0.2 | 0.05 | 0.060 ± 0.004 | 0.005 | 0.006 ± 0.001 | 0.007 |

## 5. Joint (intersection-union) power

Catch NI (S2/K2, planning cell, section 12 bound) and false alarms (full set) in the same replicate, one shared draw of bases. The two tests share only the base draw (eligibility moves the faithful n); the model has no link between a rater's catch and its false alarms, so the joint rate is close to the product of the marginals.

| u rater | u B1 | catch | false alarms | both | product of marginals |
|---:|---:|---:|---:|---:|---:|
| 0.0 | 0.0 | 0.638 ± 0.008 | 0.946 ± 0.004 | 0.605 ± 0.008 | 0.604 |
| 0.05 | 0.0 | 0.463 ± 0.008 | 0.635 ± 0.008 | 0.292 ± 0.007 | 0.294 |
| 0.05 | 0.05 | 0.401 ± 0.008 | 0.534 ± 0.008 | 0.216 ± 0.006 | 0.214 |

## 6. A rule-based source of new spec files (count only)

Candidate rule: every committed scheme spec file (a JSON outside `research/` with `name`, `pde` and `scheme`) that no current base uses, that has a reference statement in the fresh-writer harness (`harness/data/references.json`; `harness/reference.py` builds it from `store_units.json`, which takes its texts only from the pinned store `papers/scheme-claims/lean_measured_key_60c39062c670.json`), and that passes the base filter (a `population.txt` unit: a whole-statement `proven (Lean)` verdict of a population check on a scalar spec, in a cluster that holds no base yet, since `bases/select_bases.py` takes one base per uncovered cluster). Files counted, nothing else: no sites, route classes or plants.

Scheme spec files committed: 121 (`benchmark/outside/specs` 8, `benchmark/outside/specs/a2` 2, `benchmark/outside_v2/posthoc_specs` 1, `benchmark/outside_v2/specs` 10, `benchmark/outside_v2/specs/a2` 2, `benchmark/published/specs` 24, `benchmark/published/specs/1b_fv` 11, `benchmark/published/specs/1b_ssp` 2, `benchmark/scheme-claims/specs` 8, `papers/sclit-2027` 2, `schemes` 17, `schemes/identity` 13, `schemes/limiters` 9, `schemes/ssp` 8, `schemes/systems` 4). Not counted: 154 spec-shaped files of other kinds (class specs, reconstructions, limiters, ...; 0 of them with a reference) and 42 copies under `research/`. Files with a reference: 48 (129 reference units).

| category | spec files |
|---|---:|
| already used by a current base | 39 |
| no reference: never measured in the pinned store (MAIN_STORE) | 54 |
| no reference: in the store, but no whole-statement `proven (Lean)` verdict of a population check | 19 |
| ineligible: system spec (the population drops systems, select_pilot.py) | 4 |
| ineligible: every unit's cluster already holds a base (same store statement; select_bases.py takes one base per uncovered cluster) | 5 |
| qualifies | 0 |

Unused files that do have a reference:

| spec file | reference units | population units | clusters | category |
|---|---:|---:|---|---|
| `schemes/ssp/advection-muscl-minmod-negative-weights.json` | 2 | 2 | cl18, cl43 | ineligible: every unit's cluster already holds a base (same store statement; select_bases.py takes one base per uncovered cluster) |
| `schemes/ssp/advection-muscl-minmod-ssprk33-max-principle.json` | 2 | 2 | cl18, cl43 | ineligible: every unit's cluster already holds a base (same store statement; select_bases.py takes one base per uncovered cluster) |
| `schemes/ssp/advection-muscl-minmod-ssprk33.json` | 2 | 2 | cl18, cl43 | ineligible: every unit's cluster already holds a base (same store statement; select_bases.py takes one base per uncovered cluster) |
| `schemes/ssp/advection-upwind-rk4.json` | 2 | 2 | cl19, cl39 | ineligible: every unit's cluster already holds a base (same store statement; select_bases.py takes one base per uncovered cluster) |
| `schemes/ssp/broken-advection-upwind-ssprk33-wide-cfl.json` | 2 | 2 | cl19, cl39 | ineligible: every unit's cluster already holds a base (same store statement; select_bases.py takes one base per uncovered cluster) |
| `schemes/systems/broken-shallow-water-elliptic.json` | 2 | 0 | - | ineligible: system spec (the population drops systems, select_pilot.py) |
| `schemes/systems/broken-shallow-water-nonconservative.json` | 1 | 0 | - | ineligible: system spec (the population drops systems, select_pilot.py) |
| `schemes/systems/shallow-water-lax-friedrichs.json` | 2 | 0 | - | ineligible: system spec (the population drops systems, select_pilot.py) |
| `schemes/systems/shallow-water-rusanov.json` | 2 | 0 | - | ineligible: system spec (the population drops systems, select_pilot.py) |

**Qualifying: 0 spec files, 0 reference units.** The rule is mechanical to state but yields nothing: every committed scheme spec with a Lean reference is already used, is a system spec, or duplicates a base's statement (same cluster). Any new spec file needs new Lean work first (a measurement in a new store, then the reference sanity run), plus a new population and base selection past their pins, or a hand pick. It is not a mechanical source of new spec files.

This count reads the repository: `--check` of the full run differs if the committed spec files, the store units, the references or the population change.

## Inputs (sha256)

- `power/sim.py`: `473f739ec3ebe82d8ca132f62cd2a0c63e6038a877842ce4905ce81a9d424f5a`
- `power/SHA256SUMS`: `2a6a2120f86438f3f6ba0655e6c0ad513a6294663626c1570b8c14e65eb1f246`
- `power/DECISION_RULE.md`: `494c7b9912a51fb527de6436f5c7645241f53fa79acab53c0260ddd630df50a8`
- `power/structure.json`: `e77202b0894ff23e15af3f46a5f33d95ef5396432b11ea93c3326b327763019f`
