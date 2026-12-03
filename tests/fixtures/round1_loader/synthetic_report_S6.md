# Round 1, originals: loader and checkers (S = 6)

Originals are never confirmatory (prereg s1.5). Counts only; no rate is pooled across rows the prereg keeps separate.

Artifacts: 3; typed items run: 3. No stop.

### Loader rows by repository

| row | syn/repo | all |
|---|---|---|
| not_type_T | 0 | 0 |
| schema_refusal | 0 | 0 |
| verbatim_refusal | 0 | 0 |
| maximal_literal_refusal | 0 | 0 |
| coverage_refusal | 0 | 0 |
| incomplete | 0 | 0 |
| outside_input_form | 0 | 0 |
| typed | 3 | 3 |
| total | 3 | 3 |

### Loader rows by T in tables vs T in step code

| row | tables | all |
|---|---|---|
| not_type_T | 0 | 0 |
| schema_refusal | 0 | 0 |
| verbatim_refusal | 0 | 0 |
| maximal_literal_refusal | 0 | 0 |
| coverage_refusal | 0 | 0 |
| incomplete | 0 | 0 |
| outside_input_form | 0 | 0 |
| typed | 3 | 3 |
| total | 3 | 3 |

### Loader rows by active vs inactive

| row | active | all |
|---|---|---|
| not_type_T | 0 | 0 |
| schema_refusal | 0 | 0 |
| verbatim_refusal | 0 | 0 |
| maximal_literal_refusal | 0 | 0 |
| coverage_refusal | 0 | 0 |
| incomplete | 0 | 0 |
| outside_input_form | 0 | 0 |
| typed | 3 | 3 |
| total | 3 | 3 |

### Guards (type-T artifacts; every guard evaluated on every artifact)

| guard | refused by it | refused by it ALONE |
|---|---|---|
| G1 | 0 | 0 |
| G2 | 0 | 0 |
| G10 | 0 | 0 |
| G11 | 0 | 0 |
| G8 | 0 | 0 |
| mapping | 0 | 0 |
| G3 (bare units; within G2) | 0 | 0 artifacts with bare units |

### G11 literal coverage

| mode | artifacts | refused by G11 | G11 alone | no_code | hits (i) comments | hits (d) strings | hits (ii) LHS subscripts | hits (iii) shape/type |
|---|---|---|---|---|---|---|---|---|
| active | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| inactive | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Base used for RHS subscripts: None: 3 (None = no RHS subscript integer in the artifact)

### Mapping (s3.3)

| what | count |
|---|---|
| exponent rewrites | 0 |
| suffixes stripped | 0 |
| integer quotients | 0 |
| structural zeros filled (Butcher A on/above the diagonal) | 0 |

#### Integer quotients: the code computes 0 (integer division); the verdict is about the table the author wrote, read rationally, not about what the code computes

(none)

### G12: loader refusals by the adjudicator's `ambiguous` flag

| ambiguous | refusals |
|---|---|
| absent | 0 |
| false | 0 |
| true | 0 |

Refusals with the flag ABSENT: 0; absent or false (not marked ambiguous): 0 of 0.

### Verdicts on the typed originals (not confirmatory; SEEN labelled)

#### T in tables, active: 3 items (3 SEEN)

| p | SEEN | ours | second | items |
|---|---|---|---|---|
| 1 | SEEN | VERIFIED | VERIFIED | 3 |
| 2 | SEEN | VERIFIED | VERIFIED | 3 |
| 3 | SEEN | REFUTED | REFUTED | 2 |
| 3 | SEEN | VERIFIED | VERIFIED | 1 |
| 4 | SEEN | REFUTED | REFUTED | 3 |
| 5 | SEEN | REFUTED | REFUTED | 3 |

SSP coefficient:

| ours | second | row | items |
|---|---|---|---|
| KERNEL-REACH | KERNEL-REACH | KERNEL-REACH | 1 |
| VERIFIED | VERIFIED | decided | 2 |

#### T in tables, inactive: 0 items (0 SEEN)


#### T in step code, active: 0 items (0 SEEN)


#### T in step code, inactive: 0 items (0 SEEN)


### TIMEOUT, KERNEL-REACH, UNKNOWN rows (item x p for orders; items for SSP)

| row | who | count |
|---|---|---|
| KERNEL-REACH | ssp | 1 |
