# Round 1, originals: loader and checkers (S = 4)

Originals are never confirmatory (prereg s1.5). Counts only; no rate is pooled across rows the prereg keeps separate.

Artifacts: 123; typed items run: 3. No stop.

### Loader rows by repository

| row | CliMA/ClimaTimeSteppers.jl | GeoscienceAustralia/anuga_core | SciML/RootedTrees.jl | code-saturne/code_saturne | conservation-laws/ryujin | flexi-framework/flexi | gimli-org/pyGIMLi | idaholab/moose | jacobwilliams/Fortran-Astrodynamics-Toolkit | mberto79/XCALibre.jl | mdolab/adflow | trixi-framework/Trixi.jl | all |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| not_type_T | 12 | 0 | 0 | 0 | 0 | 8 | 1 | 1 | 0 | 0 | 6 | 21 | 49 |
| schema_refusal | 3 | 6 | 0 | 0 | 2 | 0 | 3 | 12 | 3 | 6 | 0 | 0 | 35 |
| verbatim_refusal | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| maximal_literal_refusal | 0 | 0 | 5 | 0 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 11 |
| coverage_refusal | 0 | 4 | 0 | 4 | 5 | 0 | 0 | 0 | 4 | 0 | 0 | 0 | 17 |
| incomplete | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 3 | 0 | 0 | 5 |
| outside_input_form | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| typed | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| total | 15 | 11 | 11 | 4 | 12 | 8 | 4 | 13 | 8 | 9 | 6 | 22 | 123 |

### Loader rows by T in tables vs T in step code

| row | step_code | tables | all |
|---|---|---|---|
| not_type_T | 0 | 49 | 49 |
| schema_refusal | 13 | 22 | 35 |
| verbatim_refusal | 0 | 0 | 0 |
| maximal_literal_refusal | 0 | 11 | 11 |
| coverage_refusal | 4 | 13 | 17 |
| incomplete | 4 | 1 | 5 |
| outside_input_form | 0 | 3 | 3 |
| typed | 0 | 3 | 3 |
| total | 21 | 102 | 123 |

### Loader rows by active vs inactive

| row | active | inactive | all |
|---|---|---|---|
| not_type_T | 45 | 4 | 49 |
| schema_refusal | 25 | 10 | 35 |
| verbatim_refusal | 0 | 0 | 0 |
| maximal_literal_refusal | 5 | 6 | 11 |
| coverage_refusal | 17 | 0 | 17 |
| incomplete | 4 | 1 | 5 |
| outside_input_form | 2 | 1 | 3 |
| typed | 1 | 2 | 3 |
| total | 99 | 24 | 123 |

### Guards (type-T artifacts; every guard evaluated on every artifact)

| guard | refused by it | refused by it ALONE |
|---|---|---|
| G1 | 35 | 5 |
| G2 | 11 | 0 |
| G10 | 28 | 2 |
| sign | 1 | 0 |
| call | 4 | 0 |
| G11 | 44 | 0 |
| G8 | 34 | 3 |
| G13 | 9 | 0 |
| hidden_factor | 2 | 0 |
| reuse | 19 | 0 |
| shape | 0 | 0 |
| mapping | 32 | 3 |
| G3 (bare units; within G2) | 7 | 16 artifacts with bare units |

### Refusal causes (each refusal row has one cause, the first of its row; per repository)

| cause | CliMA/ClimaTimeSteppers.jl | GeoscienceAustralia/anuga_core | SciML/RootedTrees.jl | code-saturne/code_saturne | conservation-laws/ryujin | flexi-framework/flexi | gimli-org/pyGIMLi | idaholab/moose | jacobwilliams/Fortran-Astrodynamics-Toolkit | mberto79/XCALibre.jl | mdolab/adflow | trixi-framework/Trixi.jl | all |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| G1 invented off-schema field | 3 | 4 | 0 | 0 | 2 | 0 | 0 | 12 | 3 | 0 | 0 | 0 | 24 |
| G1 schema other | 0 | 2 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 6 | 0 | 0 | 11 |
| G10 other | 0 | 0 | 5 | 0 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 11 |
| G11 RHS subscript | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| G11 other | 0 | 3 | 0 | 4 | 5 | 0 | 0 | 0 | 4 | 0 | 0 | 0 | 16 |
| G8 incomplete | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 3 | 0 | 0 | 5 |
| arithmetic or other form | 0 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| total refusals | 3 | 11 | 8 | 4 | 12 | 0 | 3 | 12 | 8 | 9 | 0 | 1 | 71 |

The 'typed_entry refused the literal form' causes come from OUR pinned parser (physverify/typed_entry.py and the s3.3 reading rule), not from the repository: the code is valid in its language. They stay refusals in round 1 (typed_entry is pinned); the rows show what each form costs.

Every cause that applies to a refused artifact (an artifact counts once under each; guards of later rows included):

| cause | artifacts |
|---|---|
| G1 invented off-schema field | 24 |
| G1 schema other | 11 |
| G10 '/' | 2 |
| G10 other | 26 |
| G11 RHS subscript | 5 |
| G11 other | 39 |
| G13 name bound more than once | 6 |
| G13 name not resolved in the file | 3 |
| G2 verbatim | 4 |
| G3 bare unit | 7 |
| G8 incomplete | 34 |
| arithmetic or other form | 13 |
| computed | 6 |
| factor hidden in name | 1 |
| factor hidden in name: stage vector | 1 |
| literal inside call | 4 |
| occurrence reused | 19 |
| outside the given files | 2 |
| quotient (box operand, zero or signed denominator) | 3 |
| sign lost | 1 |
| step-code product with a box factor | 1 |
| typed_entry refused the literal form: other | 3 |
| typed_entry refused the literal form: trailing dot | 13 |

### Per repository: G13, literal inside call, sign lost, hidden factors, occurrence reuse, padding, name resolution, off-schema fields

| repository | via_name entries | G13 refused (artifacts) | literal inside call (artifacts) | sign lost (artifacts) | B2 factor hidden in name (artifacts) | B2 stage vector (artifacts; none expected) | occurrence reused (artifacts) | shared keyword default (artifacts) | group multipliers shared (occurrences) | padding zeros | out-of-shape nonzero (artifacts) | entries computed by per-file name resolution | invented off-schema fields | their names |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CliMA/ClimaTimeSteppers.jl | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 19 | 0 | 0 | 1 | outside_round1_forms |
| GeoscienceAustralia/anuga_core | 0 | 0 | 1 | 0 | 0 | 0 | 10 | 0 | 0 | 0 | 0 | 0 | 12 | divisors |
| SciML/RootedTrees.jl | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 70 | 0 | 0 | 0 | - |
| code-saturne/code_saturne | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - |
| conservation-laws/ryujin | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 0 | 0 | 14 | 0 | 0 | 4 | implied |
| flexi-framework/flexi | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - |
| gimli-org/pyGIMLi | 0 | 0 | 0 | 0 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | - |
| idaholab/moose | 12 | 3 | 0 | 0 | 0 | 0 | 3 | 0 | 0 | 14 | 0 | 0 | 17 | adjudicator_notes, end_line, explicit_rk_other_layouts, path, start_line |
| jacobwilliams/Fortran-Astrodynamics-Toolkit | 1402 | 6 | 1 | 0 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 | 82 | factor_sources, implicit_unit_coefficient, term_occurrences |
| mberto79/XCALibre.jl | 0 | 0 | 2 | 1 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | - |
| mdolab/adflow | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - |
| trixi-framework/Trixi.jl | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - |

'Entries computed by per-file name resolution' (requirement 14) are entries with `computed: true` whose text is a bare name: name resolution stays per FILE, so a name bound in another file is recorded as computed. B2 counts an artifact under 'factor hidden in name' if a non-stage chain name hides a factor, and under 'stage vector' if a stage vector's binding off the stage lines does (loader.py B2, stage-vector exemption).

### G11 literal coverage

| mode | artifacts | refused by G11 | G11 alone | no_code | hits (i) comments | hits (d) strings | hits (ii) LHS subscripts | hits (iii) shape/type |
|---|---|---|---|---|---|---|---|---|
| active | 54 | 32 | 0 | 0 | 65 | 24 | 30 | 3 |
| inactive | 20 | 12 | 0 | 0 | 0 | 0 | 0 | 0 |

Base used for RHS subscripts: 0: 3, 1: 3, None: 68 (None = no RHS subscript integer in the artifact)

### Mapping (s3.3)

| what | count |
|---|---|
| exponent rewrites | 55 |
| suffixes stripped | 1392 |
| integer quotients | 8 |
| structural zeros filled (Butcher A on/above the diagonal) | 1575 |
| padding zeros (recorded zeros at out-of-shape positions) | 117 |

#### Intended table, not what the code computes

##### Integer quotients: the code computes 0 (integer division); the verdict is about the table the author wrote, read rationally, not about what the code computes

| artifact | loader row | pos | text | file:line |
|---|---|---|---|---|
| T0003.1 | schema_refusal | c[2] | `1/2` | framework/include/timeintegrators/ExplicitMidpoint.h:19 |
| T0003.1 | schema_refusal | A[2][1] | `1/2` | framework/include/timeintegrators/ExplicitMidpoint.h:19 |
| T0007.1 | schema_refusal | b[1] | `1/2` | framework/include/timeintegrators/Heun.h:21 |
| T0007.1 | schema_refusal | b[2] | `1/2` | framework/include/timeintegrators/Heun.h:21 |
| T0014.1 | schema_refusal | c[2] | `2/3` | framework/include/timeintegrators/Ralston.h:19 |
| T0014.1 | schema_refusal | A[2][1] | `2/3` | framework/include/timeintegrators/Ralston.h:19 |
| T0014.1 | schema_refusal | b[1] | `1/4` | framework/include/timeintegrators/Ralston.h:21 |
| T0014.1 | schema_refusal | b[2] | `3/4` | framework/include/timeintegrators/Ralston.h:21 |

##### Precision-narrowing wrappers: the code computes the value rounded to a narrower float; the verdict is about the table the author wrote, not about what the code computes

(none)

### Entries that are the sole argument of a call (requirement 17; report only, no verdict changes)

| repository | artifact | loader row | pos | text | wrapper | precision-narrowing | adjudicator computed | file:line |
|---|---|---|---|---|---|---|---|---|
| conservation-laws/ryujin | T0023.1 | schema_refusal | alpha[2][0] | `1.0 / 2.0` | `Number` | no | False | source/discretization/time_stepping.template.h:61 |
| conservation-laws/ryujin | T0023.1 | schema_refusal | alpha[2][1] | `1.0 / 2.0` | `Number` | no | False | source/discretization/time_stepping.template.h:60 |
| conservation-laws/ryujin | T0023.1 | schema_refusal | beta[2][1] | `1.0 / 2.0` | `Number` | no | False | source/discretization/time_stepping.template.h:60 |
| conservation-laws/ryujin | T0024.1 | schema_refusal | alpha[2][0] | `3.0 / 4.0` | `Number` | no | False | source/discretization/time_stepping.template.h:92 |
| conservation-laws/ryujin | T0024.1 | schema_refusal | alpha[2][1] | `1.0 / 4.0` | `Number` | no | False | source/discretization/time_stepping.template.h:92 |
| conservation-laws/ryujin | T0024.1 | schema_refusal | beta[2][1] | `1.0 / 4.0` | `Number` | no | False | source/discretization/time_stepping.template.h:92 |
| conservation-laws/ryujin | T0024.1 | schema_refusal | alpha[3][0] | `1.0 / 3.0` | `Number` | no | False | source/discretization/time_stepping.template.h:102 |
| conservation-laws/ryujin | T0024.1 | schema_refusal | alpha[3][2] | `2.0 / 3.0` | `Number` | no | False | source/discretization/time_stepping.template.h:101 |
| conservation-laws/ryujin | T0024.1 | schema_refusal | beta[3][2] | `2.0 / 3.0` | `Number` | no | False | source/discretization/time_stepping.template.h:101 |
| mberto79/XCALibre.jl | T0010.1 | schema_refusal | alpha[2][0] | `0.5` | `TF` | no | False | src/Solvers/Solvers_4_Godunov.jl:895 |
| mberto79/XCALibre.jl | T0010.1 | schema_refusal | alpha[2][1] | `0.5` | `TF` | no | False | src/Solvers/Solvers_4_Godunov.jl:895 |
| mberto79/XCALibre.jl | T0010.1 | schema_refusal | beta[2][1] | `0.5` | `TF` | no | False | src/Solvers/Solvers_4_Godunov.jl:895 |

### Documentation vs code (requirement 16): recomputed, the adjudicator's flag is not trusted

| what | count |
|---|---|
| adjudicator's doc_code_mismatch flags (artifacts) | 8 |
| pairs compared or tried | 6 |
| pairs with a mechanical mismatch | 0 |
| flag with no single partner artifact | 2 |
| pairs: code not typable (not compared) | 3 |
| positions: consistent by overlap only | 1 |
| positions: exact-equal | 11 |

Exact-equal and consistent-by-overlap-only (a box against a point or a box) are counted apart; overlap is never called agreement. Scheme: artifact ids and lines (the label field is not read).

#### Findings about the repositories (decided values on both sides that differ)

(none)

### G12: loader refusals by the adjudicator's `ambiguous` flag

| ambiguous | refusals |
|---|---|
| absent | 0 |
| false | 59 |
| true | 12 |

Refusals with the flag ABSENT: 0; absent or false (not marked ambiguous): 59 of 71.

### Verdicts on the typed originals (not confirmatory; SEEN labelled)

#### T in tables, active: 1 items (1 SEEN)

| p | SEEN | ours | second | items |
|---|---|---|---|---|
| 1 | SEEN | VERIFIED | VERIFIED | 1 |
| 2 | SEEN | VERIFIED | VERIFIED | 1 |
| 3 | SEEN | VERIFIED | VERIFIED | 1 |
| 4 | SEEN | REFUTED | REFUTED | 1 |
| 5 | SEEN | REFUTED | REFUTED | 1 |

SSP coefficient:

| ours | second | row | items |
|---|---|---|---|
| VERIFIED | VERIFIED | decided | 1 |

#### T in tables, inactive: 2 items (2 SEEN)

| p | SEEN | ours | second | items |
|---|---|---|---|---|
| 1 | SEEN | VERIFIED | VERIFIED | 2 |
| 2 | SEEN | VERIFIED | VERIFIED | 2 |
| 3 | SEEN | REFUTED | REFUTED | 1 |
| 3 | SEEN | VERIFIED | VERIFIED | 1 |
| 4 | SEEN | REFUTED | REFUTED | 1 |
| 4 | SEEN | VERIFIED | VERIFIED | 1 |
| 5 | SEEN | REFUTED | REFUTED | 2 |

SSP coefficient:

| ours | second | row | items |
|---|---|---|---|
| VERIFIED | VERIFIED | decided | 2 |

#### T in step code, active: 0 items (0 SEEN)


#### T in step code, inactive: 0 items (0 SEEN)


### TIMEOUT, KERNEL-REACH, UNKNOWN rows (item x p for orders; items for SSP)

| row | who | count |
|---|---|---|
| (none) |  | 0 |
