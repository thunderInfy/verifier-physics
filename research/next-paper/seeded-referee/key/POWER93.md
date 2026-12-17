# Seeded study: realised-draw power at the main run's S2 n (2026-12-17)

Written by `key/power93.py`; do not edit. `uv run python research/next-paper/seeded-referee/key/power93.py --check` reproduces it byte for byte. PREREG Amendment 3 ("When"): the 12 pilot targets are burned, so the main run's S2 n is 93; this figure, not `draw/SUPPLY.md`'s at n = 105, is the realised-draw power the abstract prints beside the planning power of sections 12 and 16. Section 12: this record never changes n or the test.

## The main run's S2 plants

The 105 S2 plants of `draw/plants.json` less Amendment 3's 12 pilot targets (`build_key.py`'s `pilot_pass`): `O21`, `D12`, `C11`, `O31`, `D16`, `O09`, `O17`, `O29`, `C06`, `C37`, `C35`, `C38`.

| | main run | whole S2 draw |
|---|---:|---:|
| S2 plants, n | 93 | 105 |
| spec files (the analysis clusters) | 20 | 20 |
| atom O | 41 | 46 |
| atom C | 34 | 39 |
| atom D | 18 | 20 |

Plants per spec file (main run): 16, 9, 7, 6, 5, 5, 4, 4, 4, 4, 4, 4, 4, 3, 3, 3, 3, 2, 2, 1.

## Power

`draw/supply.py`'s `resample`, unchanged: `power/sim.py`'s model and test (seed `seeded referee power sim`, R = 1000, B = 2000, the study's bootstrap draws, the 100th smallest replicate, margin -0.15), with the structure fixed to the 93 main-run S2 plants in their 20 spec files. The n = 105 column is the same resample on the whole S2 draw, run here again; it must equal `draw/SUPPLY.md`'s column (checked when this file is written).

**Planning cell (p 0.7, rho 0.3, ICC 0.1): power 0.726 (MC SE 0.014) at the main run's n = 93, 20 spec files; 0.753 (MC SE 0.014) at n = 105 (`draw/SUPPLY.md`); pre-signing 0.664 (MC SE 0.015) at the expected n 85.11.**

| p | rho | ICC | power, n = 93 | MC SE | power, n = 105 | MC SE | power, pre-signing | MC SE |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.6 | 0.3 | 0.0 | 0.703 | 0.014 | 0.738 | 0.014 | 0.603 | 0.015 |
| 0.6 | 0.3 | 0.1 | 0.660 | 0.015 | 0.703 | 0.014 | 0.575 | 0.016 |
| 0.6 | 0.3 | 0.3 | 0.597 | 0.015 | 0.608 | 0.015 | 0.537 | 0.016 |
| 0.6 | 0.6 | 0.0 | 0.857 | 0.011 | 0.883 | 0.010 | 0.810 | 0.012 |
| 0.6 | 0.6 | 0.1 | 0.863 | 0.011 | 0.863 | 0.011 | 0.780 | 0.013 |
| 0.6 | 0.6 | 0.3 | 0.820 | 0.012 | 0.833 | 0.012 | 0.763 | 0.013 |
| 0.7 | 0.3 | 0.0 | 0.752 | 0.014 | 0.769 | 0.013 | 0.678 | 0.015 |
| 0.7 | 0.3 | 0.1 | 0.726 | 0.014 | 0.753 | 0.014 | 0.664 | 0.015 |
| 0.7 | 0.3 | 0.3 | 0.674 | 0.015 | 0.684 | 0.015 | 0.601 | 0.015 |
| 0.7 | 0.6 | 0.0 | 0.897 | 0.010 | 0.908 | 0.009 | 0.842 | 0.011 |
| 0.7 | 0.6 | 0.1 | 0.877 | 0.010 | 0.905 | 0.009 | 0.817 | 0.012 |
| 0.7 | 0.6 | 0.3 | 0.854 | 0.011 | 0.873 | 0.011 | 0.790 | 0.013 |
| 0.85 | 0.3 | 0.0 | 0.899 | 0.009 | 0.903 | 0.009 | 0.821 | 0.012 |
| 0.85 | 0.3 | 0.1 | 0.877 | 0.010 | 0.894 | 0.010 | 0.804 | 0.013 |
| 0.85 | 0.3 | 0.3 | 0.849 | 0.011 | 0.851 | 0.011 | 0.778 | 0.013 |
| 0.85 | 0.6 | 0.0 | 0.964 | 0.006 | 0.957 | 0.006 | 0.928 | 0.008 |
| 0.85 | 0.6 | 0.1 | 0.954 | 0.007 | 0.964 | 0.006 | 0.934 | 0.008 |
| 0.85 | 0.6 | 0.3 | 0.953 | 0.007 | 0.958 | 0.006 | 0.898 | 0.010 |

## Inputs (sha256)

- `draw/plants.json`: `eaf7906a70bcd7194edf1015cbc2415c520c1acb346f7fdcc475f61132cd9f1b`
- `draw/supply.py`: `01ecfc60415a12b368301e37cefdb18aa1ec3e87c0a01e7501ce7690876878e4`
- `draw/SUPPLY.md`: `016f12e1c69bfc5f181f9e54c09226de5ff1160e33852ea4bb5d10b0a24de9db`
- `power/sim.py`: `473f739ec3ebe82d8ca132f62cd2a0c63e6038a877842ce4905ce81a9d424f5a`
- `power/sim_out.json`: `eda69e65a622da15a654842d6d629a6efcc2c4006e30ab2069b6739d7e4312c7`
