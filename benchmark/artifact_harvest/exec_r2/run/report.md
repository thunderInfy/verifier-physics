# Route (b), round 2: execution as a guard-clearing second method

Rules: exec_r2/run_route_b.py docstring; ARTIFACT_PREREG.md s12 (DESIGN round 2, AMENDMENT route (b)).

Of the 74 type-T artifacts: typed by (a) 12, by (b) 3, by either (union of ids) 15; round 1 typed 3.

| repository | artifacts | round 1 | (a) | (b) | either |
|---|---|---|---|---|---|
| CliMA/ClimaTimeSteppers.jl | 3 | 0 | 3 | 0 | 3 |
| GeoscienceAustralia/anuga_core | 11 | 0 | 0 | 0 | 0 |
| SciML/RootedTrees.jl | 11 | 3 | 6 | 0 | 6 |
| code-saturne/code_saturne | 4 | 0 | 0 | 0 | 0 |
| conservation-laws/ryujin | 12 | 0 | 0 | 0 | 0 |
| gimli-org/pyGIMLi | 3 | 0 | 0 | 3 | 3 |
| idaholab/moose | 12 | 0 | 3 | 0 | 3 |
| jacobwilliams/Fortran-Astrodynamics-Toolkit | 8 | 0 | 0 | 0 | 0 |
| mberto79/XCALibre.jl | 9 | 0 | 0 | 0 | 0 |
| trixi-framework/Trixi.jl | 1 | 0 | 0 | 0 | 0 |

seen_by_spike (extracted by the EXPLORATORY spike): 21 artifacts, typed by (b) 3, by either 10; the rest: 53 artifacts, (b) 0, either 5.

Manifest status of the 74: ACCEPTING 9, NON-ACCEPTING 12, not code 10, not executable on this VM 42, not executable with exact types 1.

PRE-STATED INTERPRETATION: triggered by the AMENDMENT route (b) line before (b) ran (ceiling 15 of 74 < 20): the union here is 15 of 74. Text extraction into a fixed form is not the bottleneck to fix next; round 3 changes the unit of verification. Beside it: 35 of the 74 (Fortran, C, C++) are not executable on this VM (no C++ or Fortran compiler, no root), a toolchain limit, not a limit of the method.

## ACCEPTING adapters

| artifact | qualifies r1 / v2 | v2 row | typed (b) | why not |
|---|---|---|---|---|
| CliMA__ClimaTimeSteppers.jl__c1of1:T0007.1 | False / False | typed | False | not refused for lexical causes only under either loader |
| CliMA__ClimaTimeSteppers.jl__c1of1:T0007.2 | False / False | typed | False | not refused for lexical causes only under either loader |
| CliMA__ClimaTimeSteppers.jl__c1of1:T0007.3 | False / False | typed | False | not refused for lexical causes only under either loader |
| gimli-org__pyGIMLi__c1of1:T0002.1 | False / True | verbatim_refusal | True |  |
| gimli-org__pyGIMLi__c1of1:T0002.2 | False / True | verbatim_refusal | True |  |
| gimli-org__pyGIMLi__c1of1:T0002.3 | False / True | v2_field_refusal | True |  |
| idaholab__moose__c1of1:T0030.1 | False / False | schema_refusal | False | not refused for lexical causes only under either loader |
| idaholab__moose__c1of1:T0030.2 | False / False | schema_refusal | False | not refused for lexical causes only under either loader |
| idaholab__moose__c1of1:T0030.3 | False / False | schema_refusal | False | not refused for lexical causes only under either loader |

## Verdicts (table_kind COMPUTED)

- gimli-org__pyGIMLi__c1of1:T0002.1 c observed (time argument); p=1: VERIFIED / VERIFIED; p=2: COMPUTED-OUTSIDE-BOUND / COMPUTED-OUTSIDE-BOUND; p=3: COMPUTED-OUTSIDE-BOUND / COMPUTED-OUTSIDE-BOUND; p=4: COMPUTED-OUTSIDE-BOUND / COMPUTED-OUTSIDE-BOUND; p=5: COMPUTED-OUTSIDE-BOUND / COMPUTED-OUTSIDE-BOUND
  stage times: row 1 CONSISTENT
- gimli-org__pyGIMLi__c1of1:T0002.2 c observed (time argument); p=1: VERIFIED / NOT-CERTIFIED; p=2: VERIFIED / NOT-CERTIFIED; p=3: VERIFIED / NOT-CERTIFIED; p=4: COMPUTED-OUTSIDE-BOUND / NOT-CERTIFIED; p=5: COMPUTED-OUTSIDE-BOUND / NOT-CERTIFIED
  stage times: row 1 CONSISTENT, row 2 INCONSISTENT, row 3 INCONSISTENT
- gimli-org__pyGIMLi__c1of1:T0002.3 c observed (time argument); p=1: COMPUTED-WITHIN-BOUND / COMPUTED-WITHIN-BOUND; p=2: COMPUTED-WITHIN-BOUND / COMPUTED-WITHIN-BOUND; p=3: COMPUTED-WITHIN-BOUND / COMPUTED-WITHIN-BOUND; p=4: COMPUTED-WITHIN-BOUND / COMPUTED-WITHIN-BOUND; p=5: COMPUTED-OUTSIDE-BOUND / COMPUTED-OUTSIDE-BOUND
  stage times: row 1 CONSISTENT, row 2 CONSISTENT, row 3 CONSISTENT, row 4 CONSISTENT

## CANDIDATE defects (none is called a defect before an independent check)

- gimli-org__pyGIMLi__c1of1:T0002.2 pygimli/solver/solver.py:2774-2783 p=1 non-autonomous: NOT-CERTIFIED: order 1 certified for autonomous problems only; non-autonomous order NOT CERTIFIED (stage times inconsistent in rows [2, 3])
- gimli-org__pyGIMLi__c1of1:T0002.2 pygimli/solver/solver.py:2774-2783 p=2 non-autonomous: NOT-CERTIFIED: order 2 certified for autonomous problems only; non-autonomous order NOT CERTIFIED (stage times inconsistent in rows [2, 3])
- gimli-org__pyGIMLi__c1of1:T0002.2 pygimli/solver/solver.py:2774-2783 p=3 non-autonomous: NOT-CERTIFIED: order 3 certified for autonomous problems only; non-autonomous order NOT CERTIFIED (stage times inconsistent in rows [2, 3])
