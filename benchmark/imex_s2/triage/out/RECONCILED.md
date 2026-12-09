# IMEX stage 2 triage, reconciled

Built by benchmark/imex_s2/reconcile_triage.py from the two blind writers' outputs, by the rule of benchmark/prereg/20261209T105719Z-imex-stage2.md step (c) and benchmark/prereg/20261209T125137Z-prereg-imex-s2-triage.md (e). Same model, same brief: blind but not independent; the agreement count is a consistency measure, not inter-rater reliability.

## Inputs (sha256)

- triage_out_w1.json: ffcc4bbe933839c6fb9b3bb13a64fb18597e95fe9e19db5db96f9204ca221d9e
- triage_out_w2.json: 674c943639c74cd64182e56aeb4b651868938d5c4b8a94a1865e79293472f91a
- frozen_keys.json: e3afc4f511e0c491f9b6e2eab038c90cbbdb42e6a429e4789e3904ca753ce801
- triage_controls_key.json: 14b61302b505691c4b345196982db8f9a5ee0d395e247b8f7637c6fa988f8762
- TRIAGE_ITEMS_w1.json: 3c81f66fc1d5d2ec159f0beefb6bf827ec999df1735dda6aab0f8a034dc70689
- TRIAGE_ITEMS_w2.json: 1a00b6400f5267e7744594b7c569e8bc38cbb571596dda1968b942254936e91f
- ID_MAP.json: 5c3b36dce37236dd8ecb37bcb7af0a851cee41d5de5000f53e563c2242580666

## Counts (74 keys; controls excluded)

- reconciled 74 of 74; unresolved 0
- OUT 11 keys; in scope 63 keys, 63 claims
- by branch: out 11, agree 63, stricter 0, unordered 0
- keys with class: order 1, IMEX order 62, OUT: rosenbrock_w 2, OUT: parametrised_family 5, OUT: not_a_tableau_claim 4

## Agreement

Definition: a key agrees when both writers give the same class set (order ignored); on the 74 stage 2 keys only, controls excluded.

Pooled: 72 of 74.

| repository | agree | n |
|---|---|---|
| CliMA/ClimaTimeSteppers.jl | 66 | 66 |
| WIAS-PDELib/VoronoiFVM.jl | 1 | 1 |
| gimli-org/pyGIMLi | 0 | 2 |
| mberto79/XCALibre.jl | 2 | 2 |
| sintefmath/Jutul.jl | 1 | 1 |
| vavrines/Kinetic.jl | 2 | 2 |

## LIMIT

Definition: reconciled IMEX order claims whose item stated_order is above 3: LIMIT, counted on their own line, never graded.

LIMIT (IMEX order > 3): 4 keys: CliMA/ClimaTimeSteppers.jl#19, CliMA/ClimaTimeSteppers.jl#20, CliMA/ClimaTimeSteppers.jl#71, CliMA/ClimaTimeSteppers.jl#72
IMEX order with no stated order (LIMIT not fixed by the entry): 0 keys

## Unresolved (no verdict; the entry does not decide these)

None.

## Controls (scored per writer by the key's hit_rule; never in the 74)

| id | control | expected | w1 classes | w1 | w2 classes | w2 |
|---|---|---|---|---|---|---|
| T001 | control-order | order | order | hit | order | hit |
| T002 | control-multistep | OUT: multistep | OUT: multistep | hit | OUT: multistep | hit |
| T025 | control-lstable | L-stable | L-stable | hit | L-stable | hit |

## Keys

| key | id | w1 | w2 | branch | reconciled | stated order |
|---|---|---|---|---|---|---|
| CliMA/ClimaTimeSteppers.jl#10 | T032 | IMEX order | IMEX order | agree | IMEX order | 1 |
| CliMA/ClimaTimeSteppers.jl#11 | T008 | IMEX order | IMEX order | agree | IMEX order | 1 |
| CliMA/ClimaTimeSteppers.jl#12 | T031 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#13 | T033 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#14 | T049 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#15 | T075 | IMEX order | IMEX order | agree | IMEX order | 3 |
| CliMA/ClimaTimeSteppers.jl#16 | T061 | IMEX order | IMEX order | agree | IMEX order | 3 |
| CliMA/ClimaTimeSteppers.jl#17 | T019 | IMEX order | IMEX order | agree | IMEX order | 3 |
| CliMA/ClimaTimeSteppers.jl#18 | T063 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#19 | T053 | IMEX order | IMEX order | agree | IMEX order | 4 |
| CliMA/ClimaTimeSteppers.jl#20 | T020 | IMEX order | IMEX order | agree | IMEX order | 5 |
| CliMA/ClimaTimeSteppers.jl#21 | T004 | IMEX order | IMEX order | agree | IMEX order | 3 |
| CliMA/ClimaTimeSteppers.jl#22 | T028 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#23 | T039 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#24 | T015 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#25 | T021 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#26 | T058 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#27 | T065 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#28 | T009 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#29 | T052 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#30 | T041 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#31 | T047 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#32 | T043 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#33 | T030 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#34 | T018 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#35 | T026 | IMEX order | IMEX order | agree | IMEX order | 3 |
| CliMA/ClimaTimeSteppers.jl#36 | T029 | IMEX order | IMEX order | agree | IMEX order | 3 |
| CliMA/ClimaTimeSteppers.jl#37 | T067 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#38 | T036 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#39 | T003 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#40 | T046 | OUT: parametrised_family | OUT: parametrised_family | out | OUT: parametrised_family | 3 |
| CliMA/ClimaTimeSteppers.jl#41 | T023 | IMEX order | IMEX order | agree | IMEX order | 3 |
| CliMA/ClimaTimeSteppers.jl#46 | T013 | OUT: rosenbrock_w | OUT: rosenbrock_w | out | OUT: rosenbrock_w | 2 |
| CliMA/ClimaTimeSteppers.jl#47 | T074 | IMEX order | IMEX order | agree | IMEX order | 1 |
| CliMA/ClimaTimeSteppers.jl#48 | T057 | IMEX order | IMEX order | agree | IMEX order | 1 |
| CliMA/ClimaTimeSteppers.jl#49 | T045 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#50 | T064 | IMEX order | IMEX order | agree | IMEX order | 3 |
| CliMA/ClimaTimeSteppers.jl#51 | T007 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#52 | T070 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#53 | T060 | IMEX order | IMEX order | agree | IMEX order | 3 |
| CliMA/ClimaTimeSteppers.jl#54 | T024 | IMEX order | IMEX order | agree | IMEX order | 3 |
| CliMA/ClimaTimeSteppers.jl#55 | T012 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#56 | T027 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#57 | T048 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#58 | T038 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#59 | T068 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#60 | T050 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#61 | T016 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#62 | T062 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#63 | T077 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#64 | T044 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#65 | T071 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#66 | T014 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#67 | T076 | IMEX order | IMEX order | agree | IMEX order | 3 |
| CliMA/ClimaTimeSteppers.jl#68 | T022 | IMEX order | IMEX order | agree | IMEX order | 3 |
| CliMA/ClimaTimeSteppers.jl#69 | T037 | IMEX order | IMEX order | agree | IMEX order | 3 |
| CliMA/ClimaTimeSteppers.jl#70 | T011 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#71 | T034 | IMEX order | IMEX order | agree | IMEX order | 4 |
| CliMA/ClimaTimeSteppers.jl#72 | T055 | IMEX order | IMEX order | agree | IMEX order | 5 |
| CliMA/ClimaTimeSteppers.jl#73 | T040 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#74 | T051 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#75 | T069 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#76 | T072 | IMEX order | IMEX order | agree | IMEX order | 2 |
| CliMA/ClimaTimeSteppers.jl#77 | T017 | IMEX order | IMEX order | agree | IMEX order | 3 |
| CliMA/ClimaTimeSteppers.jl#78 | T066 | OUT: parametrised_family | OUT: parametrised_family | out | OUT: parametrised_family | 3 |
| CliMA/ClimaTimeSteppers.jl#83 | T073 | OUT: rosenbrock_w | OUT: rosenbrock_w | out | OUT: rosenbrock_w | 2 |
| WIAS-PDELib/VoronoiFVM.jl#0 | T035 | OUT: not_a_tableau_claim | OUT: not_a_tableau_claim | out | OUT: not_a_tableau_claim | - |
| gimli-org/pyGIMLi#3 | T042 | OUT: parametrised_family | OUT: not_a_tableau_claim | out | OUT: parametrised_family | - |
| gimli-org/pyGIMLi#5 | T056 | OUT: parametrised_family | OUT: not_a_tableau_claim | out | OUT: parametrised_family | - |
| mberto79/XCALibre.jl#0 | T005 | order | order | agree | order | 1 |
| mberto79/XCALibre.jl#1 | T054 | OUT: parametrised_family | OUT: parametrised_family | out | OUT: parametrised_family | 2 |
| sintefmath/Jutul.jl#0 | T059 | OUT: not_a_tableau_claim | OUT: not_a_tableau_claim | out | OUT: not_a_tableau_claim | - |
| vavrines/Kinetic.jl#0 | T010 | OUT: not_a_tableau_claim | OUT: not_a_tableau_claim | out | OUT: not_a_tableau_claim | - |
| vavrines/Kinetic.jl#1 | T006 | OUT: not_a_tableau_claim | OUT: not_a_tableau_claim | out | OUT: not_a_tableau_claim | - |
