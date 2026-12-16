# Seeded draw: supply check (2026-12-16)

Written by `draw/supply.py`; do not edit. `uv run python research/next-paper/seeded-referee/draw/supply.py --check` reproduces it byte for byte. The draw is the committed `draw/plants.json` (assembled under Amendment 2); the expected values are the pre-signing simulation's (`power/sim_out.json`, cited by POWER_SIM_SHA).

## Realised S2 supply under K2 (section 8)

| | realised | expected (pre-signing, mean) | expected 5-95% |
|---|---:|---:|---:|
| S2 plants, n | 105 | 85.11 | 70-98 |
| spec files (effective n, the analysis clusters) | 20 | 19.34 | 17-22 |
| atom O | 46 | 25.68 | |
| atom C | 39 | 31.98 | |
| atom D | 20 | 27.45 | |

Realised n 105 against the expected 85.11: outside the pre-signing 5-95% range (70-98), above it. The S2 plants fall in 20 spec files and 28 draw clusters; plants per spec file: 18, 9, 8, 8, 6, 6, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 3, 2, 1. For reference, S1 (TRUE-only) has 39 plants; S1 is not the selected stratum.

## Supply step in force

Step 3 of section 8 (the decision rule's fallback, taken at signing: S2 under K2, a smaller-n confirmatory test whose planning power is printed in the abstract, not in a footnote). The realised supply is not short of the target (105 against the expected 85.11), so section 8's shortfall record is not triggered; this file records the realised n and the power beside the planning power all the same.

## Planning power at the realised n (section 12, resampled on the actual draw)

`power/sim.py`'s model and test, unchanged (seed `seeded referee power sim`, R = 1000, B = 2000, the study's bootstrap draws, the 100th smallest replicate, margin -0.15), with only the structure changed: the 105 realised S2 plants in their 20 spec files, fixed in every replicate, in place of a draw of the expected structure. Per replicate the stream starts from the same SeedSequence as sim.py's, but without sim.py's structure draws before the outcome draws, so the two are not common random numbers. Section 12: this record never changes n or the test.

**Planning cell (p 0.7, rho 0.3, ICC 0.1): power 0.753 (MC SE 0.014) at the realised n = 105, 20 spec files; pre-signing 0.664 (MC SE 0.015) at the expected n 85.11, 19.34 spec files.**

| p | rho | ICC | power, realised draw | MC SE | power, pre-signing | MC SE |
|---:|---:|---:|---:|---:|---:|---:|
| 0.6 | 0.3 | 0.0 | 0.738 | 0.014 | 0.603 | 0.015 |
| 0.6 | 0.3 | 0.1 | 0.703 | 0.014 | 0.575 | 0.016 |
| 0.6 | 0.3 | 0.3 | 0.608 | 0.015 | 0.537 | 0.016 |
| 0.6 | 0.6 | 0.0 | 0.883 | 0.010 | 0.810 | 0.012 |
| 0.6 | 0.6 | 0.1 | 0.863 | 0.011 | 0.780 | 0.013 |
| 0.6 | 0.6 | 0.3 | 0.833 | 0.012 | 0.763 | 0.013 |
| 0.7 | 0.3 | 0.0 | 0.769 | 0.013 | 0.678 | 0.015 |
| 0.7 | 0.3 | 0.1 | 0.753 | 0.014 | 0.664 | 0.015 |
| 0.7 | 0.3 | 0.3 | 0.684 | 0.015 | 0.601 | 0.015 |
| 0.7 | 0.6 | 0.0 | 0.908 | 0.009 | 0.842 | 0.011 |
| 0.7 | 0.6 | 0.1 | 0.905 | 0.009 | 0.817 | 0.012 |
| 0.7 | 0.6 | 0.3 | 0.873 | 0.011 | 0.790 | 0.013 |
| 0.85 | 0.3 | 0.0 | 0.903 | 0.009 | 0.821 | 0.012 |
| 0.85 | 0.3 | 0.1 | 0.894 | 0.010 | 0.804 | 0.013 |
| 0.85 | 0.3 | 0.3 | 0.851 | 0.011 | 0.778 | 0.013 |
| 0.85 | 0.6 | 0.0 | 0.957 | 0.006 | 0.928 | 0.008 |
| 0.85 | 0.6 | 0.1 | 0.964 | 0.006 | 0.934 | 0.008 |
| 0.85 | 0.6 | 0.3 | 0.958 | 0.006 | 0.898 | 0.010 |

## Faithful-item constraint (sections 8, 9)

Eligible bases (usable, plus BINDER-ORDER, `bases/relabel-a1/labels.json`, one row per base text; 1 usable copy row not counted): 52 usable + 0 BINDER-ORDER = **52**, at least 50, so the faithful n is **100**. The four bases closed under Amendment 2 stay eligible: the amendment changes which plant sites are reached, not which bases are eligible.

## Inputs (sha256)

- `draw/plants.json`: `eaf7906a70bcd7194edf1015cbc2415c520c1acb346f7fdcc475f61132cd9f1b`
- `power/sim.py`: `473f739ec3ebe82d8ca132f62cd2a0c63e6038a877842ce4905ce81a9d424f5a`
- `power/sim_out.json`: `eda69e65a622da15a654842d6d629a6efcc2c4006e30ab2069b6739d7e4312c7`
- `bases/relabel-a1/labels.json`: `6939afe6d38cc8d7baf112310a6c55f58341d7f843277fd5bfd154dfcb2036a2`
