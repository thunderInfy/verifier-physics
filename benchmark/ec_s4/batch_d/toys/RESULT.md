# Batch D truth check (rule D4)

Julia 1.10.14; r2_truth points, seed 7243, 24 per key; residuals at 60 digits; BigFloat 200 bits.

| key | system | direction | own idiom | check | intended | truth | reasons | skipped | undefined | max consistency | max Tadmor | max F64 rel |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BurgersSplitA:flux_ec | burgers | orientation | no | EC | EC | EC | - | 0 | 0 | 9.459e-59 | 4.0783e-56 | 3.1557e-16 |
| BurgersCentralB:flux_central | burgers | normal | no | not EC | not EC | not EC | - | 0 | 0 | 2.5489e-56 | 2.8499e+6 | 3.0561e-16 |
| BurgersMislabelC:flux_split | burgers | normal | no | EC | not EC | excluded | check disagrees with intended | 0 | 0 | 2.5489e-56 | 1.6313e-55 | 3.9399e-16 |
| BurgersTinyD:flux_ec_shifted | burgers | orientation | no | undecided | EC | excluded | undecided | 0 | 0 | 1.0e-35 | 1.568e-33 | 3.1557e-16 |
| EulerChandraA:flux_chandrashekar | euler2d | orientation | no | EC | EC | EC | - | 0 | 0 | 6.6884e-54 | 1.8231e-53 | 9.3739e-14 |
| EulerRanochaB:flux_ranocha | euler1d | normal | no | EC | EC | EC | - | 1 | 0 | 1.3573e-52 | 1.3438e-52 | 6.2054e-14 |
| EulerIsmailRoeC:flux_ismail_roe | euler3d | orientation | no | EC | EC | excluded | Float64 vs BigFloat differ > relative 2^-30 | 2 | 0 | 9.1876e-52 | 1.3394e-45 | 2.628e-9 |
| EulerRanochaK:flux_ranocha | euler3d | normal | no | EC | EC | EC | - | 2 | 0 | 1.0023e-51 | 1.5577e-50 | 8.289e-14 |
| EulerArithMeanD:flux_chandrashekar | euler2d | normal | no | not EC | not EC | not EC | - | 0 | 0 | 3.5237e-53 | 29636.0 | 3.8722e-14 |
| EulerSlipE:flux_chandrashekar | euler3d | orientation | no | not EC | not EC | not EC | - | 2 | 0 | 1.587e-51 | 7750.9 | 2.1824e-13 |
| EulerCentralF:flux_central | euler1d | orientation | no | not EC | not EC | not EC | - | 1 | 0 | 1.6313e-54 | 5.1209e+6 | 2.3393e-14 |
| EulerThrowsG:flux_ranocha | euler1d | orientation | no | error | EC | excluded | Julia throws at load or at a point | 1 | 0 | - | - | - |
| EulerTypeSplitH:flux_ranocha | euler1d | orientation | no | EC | EC | excluded | Float64 vs BigFloat differ > relative 2^-30 | 1 | 0 | 6.5253e-54 | 7.3583e-54 | 3.7527e-6 |
| EulerSeriesSwitchI:flux_ismail_roe | euler1d | orientation | no | EC | EC | EC | - | 1 | 0 | 6.5253e-54 | 2.2876e-50 | 5.5302e-12 |
| BurgersBadSyntaxL:flux_ec | burgers | orientation | no | error | EC | excluded | Julia throws at load or at a point | 0 | 0 | - | - | - |
| EulerBareLnMeanJ:flux_ranocha | euler2d | normal | no | undecided | EC | excluded | undecided; every point undefined | 0 | 24 | - | - | - |

Keys: 16. Distinct excluded keys: 7.

Excluded keys by intended label and reason (a key with several reasons is counted under each):

| reason | intended EC | intended not EC |
|---|---|---|
| label/check disagreement | 0 | 1 |
| fewer than 12 points after skip | 0 | 0 |
| Float64 vs BigFloat mismatch | 2 | 0 |
| invalid Julia or error at load or at a point | 2 | 0 |
| other | 2 | 0 |

The same, by D4's own reason list:

| D4 reason | intended EC | intended not EC |
|---|---|---|
| undecided | 2 | 0 |
| fewer than 12 points after skips | 0 | 0 |
| Julia throws at load or at a point | 2 | 0 |
| every point undefined | 1 | 0 |
| Float64 vs BigFloat differ > relative 2^-30 | 2 | 0 |
| check disagrees with intended | 0 | 1 |

Label/check disagreements: 1 of 16 keys (intended EC, check not EC: 0; intended not EC, check EC: 1): BurgersMislabelC:flux_split.

Power bar, all keys: 16 keys, 7 excluded, counted EC 5, counted not EC 4: UNDERPOWERED.
Power bar, own_idiom keys: 0 keys, 0 excluded, counted EC 0, counted not EC 0: UNDERPOWERED.
