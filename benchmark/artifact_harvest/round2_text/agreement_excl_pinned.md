# Extraction agreement (13 chunks)

| level | n | P vs Q raw agreement | Cohen's kappa P vs Q | P error rate vs adjudicated | Q error rate vs adjudicated | other |
|---|---|---|---|---|---|---|
| entry (adjudicated type-T entries) | 1974 | 0.948 | | 0.002 | 0.050 | missing P/Q 0/99, mismatch P/Q 3/0 (text equal, line differs P/Q 0/0), extra P/Q 0/0, both missing 0 |
| artifact (adjudicated type T) | 66 | 0.970 | | 0.015 | 0.015 | |
| artifact (all adjudicated) | 121 | 0.909 | | 0.017 | 0.074 | found only by adjudicator 0, extra P/Q 0/1 |
| region outcome | 479 | 0.965 | 0.911 | 0.015 (kappa 0.961) | 0.040 (kappa 0.898) | |

Blind re-adjudication vs adjudicated (GeoscienceAustralia__anuga_core__c2of2, conservation-laws__ryujin__c1of1, gimli-org__pyGIMLi__c1of1, jacobwilliams__Fortran-Astrodynamics-Toolkit__c1of1)

| level | n | error rate | other |
|---|---|---|---|
| entry | 1657 | 0.065 | extra 0 |
| artifact (type T) | 30 | 0.100 | |
| artifact (all) | 31 | 0.097 | extra 0 |
| region outcome | 87 | 0.069 | kappa 0.829 |

Region outcome table, P (rows) vs Q (columns):

| P \ Q | artifacts | duplicate: the same artifact (same file, same literal lines) is already recorded from an overlapping region | generated or computed: the coefficients are computed at run time and no literal holds them | no artifact: the hit is a name, comment, import, call or string with no coefficient data in the region | out of type: the coefficients are not of this region's type (e.g. an implicit or IMEX tableau, a flux, a nonlinear stencil, a limiter function of more than two slope ratios) |
|---|---|---|---|---|---|
| artifacts | 63 | 0 | 1 | 0 | 0 |
| duplicate: the same artifact (same file, same literal lines) is already recorded from an overlapping region | 1 | 4 | 0 | 0 | 0 |
| generated or computed: the coefficients are computed at run time and no literal holds them | 0 | 0 | 10 | 1 | 0 |
| no artifact: the hit is a name, comment, import, call or string with no coefficient data in the region | 1 | 0 | 1 | 357 | 10 |
| out of type: the coefficients are not of this region's type (e.g. an implicit or IMEX tableau, a flux, a nonlinear stencil, a limiter function of more than two slope ratios) | 0 | 0 | 0 | 2 | 28 |
