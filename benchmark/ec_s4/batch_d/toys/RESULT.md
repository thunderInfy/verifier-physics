# Batch D truth check (rule D4, Float64 rule as amended by A-D4, minimum points by A-D4b)

Julia 1.10.14; r2_truth points, seed 7243, 24 per key; residuals at 60 digits; BigFloat 200 bits.

## Primary: A-D4 (Float64 vs BigFloat at the same Float64-rounded inputs)

| key | system | direction | own idiom | check | intended | truth | reasons | usable | skipped | undefined | max consistency | max Tadmor | max F64 rel |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BurgersSplitA:flux_ec | burgers | orientation | no | EC | EC | EC | - | 24 | 0 | 0 | 9.459e-59 | 4.0783e-56 | 1.9592e-16 |
| BurgersCentralB:flux_central | burgers | normal | no | not EC | not EC | not EC | - | 24 | 0 | 0 | 2.5489e-56 | 2.8499e+6 | 2.1676e-16 |
| BurgersMislabelC:flux_split | burgers | normal | no | EC | not EC | excluded | check disagrees with intended | 24 | 0 | 0 | 2.5489e-56 | 1.6313e-55 | 3.0602e-16 |
| BurgersTinyD:flux_ec_shifted | burgers | orientation | no | undecided | EC | excluded | undecided | 24 | 0 | 0 | 1.0e-35 | 1.568e-33 | 1.9592e-16 |
| EulerChandraA:flux_chandrashekar | euler2d | orientation | no | EC | EC | EC | - | 24 | 0 | 0 | 6.6884e-54 | 1.8231e-53 | 7.8627e-14 |
| EulerRanochaB:flux_ranocha | euler1d | normal | no | EC | EC | EC | - | 23 | 1 | 0 | 1.3573e-52 | 1.3438e-52 | 4.9623e-14 |
| EulerIsmailRoeC:flux_ismail_roe | euler3d | orientation | no | EC | EC | EC | - | 22 | 2 | 0 | 9.1876e-52 | 1.3394e-45 | 1.4161e-10 |
| EulerRanochaK:flux_ranocha | euler3d | normal | no | EC | EC | EC | - | 22 | 2 | 0 | 1.0023e-51 | 1.5577e-50 | 4.9016e-14 |
| EulerArithMeanD:flux_chandrashekar | euler2d | normal | no | not EC | not EC | not EC | - | 24 | 0 | 0 | 3.5237e-53 | 29636.0 | 5.978e-14 |
| EulerSlipE:flux_chandrashekar | euler3d | orientation | no | not EC | not EC | not EC | - | 22 | 2 | 0 | 1.587e-51 | 7750.9 | 3.5323e-14 |
| EulerCentralF:flux_central | euler1d | orientation | no | not EC | not EC | not EC | - | 23 | 1 | 0 | 1.6313e-54 | 5.1209e+6 | 1.8739e-14 |
| EulerThrowsG:flux_ranocha | euler1d | orientation | no | error | EC | excluded | Julia throws at load or at a point | 23 | 1 | 0 | - | - | - |
| EulerTypeSplitH:flux_ranocha | euler1d | orientation | no | EC | EC | excluded | Float64 vs BigFloat differ > relative 2^-30 | 23 | 1 | 0 | 6.5253e-54 | 7.3583e-54 | 3.7527e-6 |
| EulerSeriesSwitchI:flux_ismail_roe | euler1d | orientation | no | EC | EC | EC | - | 23 | 1 | 0 | 6.5253e-54 | 2.2876e-50 | 4.4107e-12 |
| BurgersBadSyntaxL:flux_ec | burgers | orientation | no | error | EC | excluded | Julia throws at load or at a point | 24 | 0 | 0 | - | - | - |
| EulerBareLnMeanJ:flux_ranocha | euler2d | normal | no | undecided | EC | excluded | undecided; too few defined points; every point undefined | 0 | 0 | 24 | - | - | - |
| BurgersShiftedM:flux_ec | burgers | orientation | no | EC | EC | excluded | Float64 vs BigFloat differ > relative 2^-30 | 24 | 0 | 0 | 7.8877e-49 | 4.363e-47 | 4.8105e-5 |
| EulerPolarizeN:flux_ranocha | euler2d | orientation | no | EC | EC | EC | - | 24 | 0 | 0 | 1.9576e-54 | 1.6482e-53 | 5.6095e-14 |
| BurgersGeoMeanO:flux_ec | burgers | orientation | no | EC | EC | excluded | too few defined points | 1 | 0 | 23 | 7.4676e-60 | 1.4935e-59 | 1.7509e-16 |

Keys: 19. Distinct excluded keys: 8.

Excluded keys by intended label and reason (a key with several reasons is counted under each):

| reason | intended EC | intended not EC |
|---|---|---|
| label/check disagreement | 0 | 1 |
| fewer than 12 points after skip | 0 | 0 |
| too few defined points | 2 | 0 |
| Float64 vs BigFloat mismatch | 2 | 0 |
| invalid Julia or error at load or at a point | 2 | 0 |
| other | 2 | 0 |

The same, by D4's own reason list:

| D4 reason | intended EC | intended not EC |
|---|---|---|
| undecided | 2 | 0 |
| fewer than 12 points after skips | 0 | 0 |
| too few defined points | 2 | 0 |
| Julia throws at load or at a point | 2 | 0 |
| every point undefined | 1 | 0 |
| Float64 vs BigFloat differ > relative 2^-30 | 2 | 0 |
| check disagrees with intended | 0 | 1 |

Label/check disagreements: 1 of 19 keys (intended EC, check not EC: 0; intended not EC, check EC: 1): BurgersMislabelC:flux_split.

Power bar, all keys: 19 keys, 8 excluded, counted EC 7, counted not EC 4: UNDERPOWERED.
Power bar, own_idiom keys: 0 keys, 0 excluded, counted EC 0, counted not EC 0: UNDERPOWERED.

## Secondary: the pre-amendment reading (Float64 vs BigFloat at the exact inputs)

Shown so the effect of A-D4 can be seen; not the rule. Check, residuals and skips are as above.

| key | intended | check | truth (old reading) | reasons (old reading) | max F64 rel, exact inputs | changed by A-D4 |
|---|---|---|---|---|---|---|
| BurgersSplitA:flux_ec | EC | EC | EC | - | 3.1557e-16 | no |
| BurgersCentralB:flux_central | not EC | not EC | not EC | - | 3.0561e-16 | no |
| BurgersMislabelC:flux_split | not EC | EC | excluded | check disagrees with intended | 3.9399e-16 | no |
| BurgersTinyD:flux_ec_shifted | EC | undecided | excluded | undecided | 3.1557e-16 | no |
| EulerChandraA:flux_chandrashekar | EC | EC | EC | - | 9.3739e-14 | no |
| EulerRanochaB:flux_ranocha | EC | EC | EC | - | 6.2054e-14 | no |
| EulerIsmailRoeC:flux_ismail_roe | EC | EC | excluded | Float64 vs BigFloat differ > relative 2^-30 | 2.628e-9 | yes |
| EulerRanochaK:flux_ranocha | EC | EC | EC | - | 8.289e-14 | no |
| EulerArithMeanD:flux_chandrashekar | not EC | not EC | not EC | - | 3.8722e-14 | no |
| EulerSlipE:flux_chandrashekar | not EC | not EC | not EC | - | 2.1824e-13 | no |
| EulerCentralF:flux_central | not EC | not EC | not EC | - | 2.3393e-14 | no |
| EulerThrowsG:flux_ranocha | EC | error | excluded | Julia throws at load or at a point | - | no |
| EulerTypeSplitH:flux_ranocha | EC | EC | excluded | Float64 vs BigFloat differ > relative 2^-30 | 3.7527e-6 | no |
| EulerSeriesSwitchI:flux_ismail_roe | EC | EC | EC | - | 5.5302e-12 | no |
| BurgersBadSyntaxL:flux_ec | EC | error | excluded | Julia throws at load or at a point | - | no |
| EulerBareLnMeanJ:flux_ranocha | EC | undecided | excluded | undecided; too few defined points; every point undefined | - | no |
| BurgersShiftedM:flux_ec | EC | EC | excluded | Float64 vs BigFloat differ > relative 2^-30 | 4.8105e-5 | no |
| EulerPolarizeN:flux_ranocha | EC | EC | EC | - | 9.3739e-14 | no |
| BurgersGeoMeanO:flux_ec | EC | EC | excluded | too few defined points | 3.1557e-16 | no |

Keys: 19. Distinct excluded keys: 9.

Excluded keys by intended label and reason (a key with several reasons is counted under each):

| reason | intended EC | intended not EC |
|---|---|---|
| label/check disagreement | 0 | 1 |
| fewer than 12 points after skip | 0 | 0 |
| too few defined points | 2 | 0 |
| Float64 vs BigFloat mismatch | 3 | 0 |
| invalid Julia or error at load or at a point | 2 | 0 |
| other | 2 | 0 |

The same, by D4's own reason list:

| D4 reason | intended EC | intended not EC |
|---|---|---|
| undecided | 2 | 0 |
| fewer than 12 points after skips | 0 | 0 |
| too few defined points | 2 | 0 |
| Julia throws at load or at a point | 2 | 0 |
| every point undefined | 1 | 0 |
| Float64 vs BigFloat differ > relative 2^-30 | 3 | 0 |
| check disagrees with intended | 0 | 1 |

Label/check disagreements: 1 of 19 keys (intended EC, check not EC: 0; intended not EC, check EC: 1): BurgersMislabelC:flux_split.

Power bar, all keys: 19 keys, 9 excluded, counted EC 6, counted not EC 4: UNDERPOWERED.
Power bar, own_idiom keys: 0 keys, 0 excluded, counted EC 0, counted not EC 0: UNDERPOWERED.
