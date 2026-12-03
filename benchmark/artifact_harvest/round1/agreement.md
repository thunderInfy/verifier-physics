# Extraction agreement (31 chunks)

| level | n | P vs Q raw agreement | Cohen's kappa P vs Q | P error rate vs adjudicated | Q error rate vs adjudicated | other |
|---|---|---|---|---|---|---|
| entry (adjudicated type-T entries) | 1984 | 0.944 | | 0.038 | 0.028 | missing P/Q 60/28, mismatch P/Q 15/28 (text equal, line differs P/Q 0/20), extra P/Q 16/9, both missing 0 |
| artifact (adjudicated type T) | 74 | 0.514 | | 0.351 | 0.243 | |
| artifact (all adjudicated) | 123 | 0.642 | | 0.228 | 0.211 | found only by adjudicator 0, extra P/Q 1/1 |
| region outcome | 1568 | 0.990 | 0.921 | 0.001 (kappa 0.990) | 0.009 (kappa 0.931) | |

Blind re-adjudication vs adjudicated (CliMA__ClimaTimeSteppers.jl__c1of1, code-saturne__code_saturne__c3of3, trixi-framework__Trixi.jl__c12of14, usnistgov__fipy__c1of1)

| level | n | error rate | other |
|---|---|---|---|
| entry | 64 | 0.297 | extra 0 |
| artifact (type T) | 7 | 0.429 | |
| artifact (all) | 19 | 0.158 | extra 0 |
| region outcome | 191 | 0.052 | kappa 0.730 |

Region outcome table, P (rows) vs Q (columns):

| P \ Q | artifacts | duplicate: the same artifact (same file, same literal lines) is already recorded from an overlapping region | generated or computed: the coefficients are computed at run time and no literal holds them | no artifact: the hit is a name, comment, import, call or string with no coefficient data in the region | out of type: the coefficients are not of this region's type (e.g. an implicit or IMEX tableau, a flux, a nonlinear stencil, a limiter function of more than two slope ratios) |
|---|---|---|---|---|---|
| artifacts | 58 | 3 | 3 | 1 | 0 |
| duplicate: the same artifact (same file, same literal lines) is already recorded from an overlapping region | 0 | 4 | 0 | 0 | 0 |
| generated or computed: the coefficients are computed at run time and no literal holds them | 0 | 0 | 9 | 1 | 0 |
| no artifact: the hit is a name, comment, import, call or string with no coefficient data in the region | 3 | 1 | 0 | 1456 | 2 |
| out of type: the coefficients are not of this region's type (e.g. an implicit or IMEX tableau, a flux, a nonlinear stencil, a limiter function of more than two slope ratios) | 0 | 0 | 0 | 2 | 25 |
