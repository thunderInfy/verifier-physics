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
| sign | 0 | 0 |
| call | 0 | 0 |
| G11 | 0 | 0 |
| G8 | 0 | 0 |
| G13 | 0 | 0 |
| hidden_factor | 0 | 0 |
| reuse | 0 | 0 |
| shape | 0 | 0 |
| mapping | 0 | 0 |
| G3 (bare units; within G2) | 0 | 0 artifacts with bare units |

### Refusal causes (each refusal row has one cause, the first of its row; per repository)

| cause | syn/repo | all |
|---|---|---|
| total refusals | 0 | 0 |

The 'typed_entry refused the literal form' causes come from OUR pinned parser (physverify/typed_entry.py and the s3.3 reading rule), not from the repository: the code is valid in its language. They stay refusals in round 1 (typed_entry is pinned); the rows show what each form costs.

Every cause that applies to a refused artifact (an artifact counts once under each; guards of later rows included):

| cause | artifacts |
|---|---|
| (none) | 0 |

### Per repository: G13, literal inside call, sign lost, hidden factors, occurrence reuse, padding, name resolution, off-schema fields

| repository | via_name entries | G13 refused (artifacts) | literal inside call (artifacts) | sign lost (artifacts) | B2 factor hidden in name (artifacts) | B2 stage vector (artifacts; none expected) | occurrence reused (artifacts) | shared keyword default (artifacts) | group multipliers shared (occurrences) | padding zeros | out-of-shape nonzero (artifacts) | entries computed by per-file name resolution | invented off-schema fields | their names |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| syn/repo | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 0 | 0 | 0 | - |

'Entries computed by per-file name resolution' (requirement 14) are entries with `computed: true` whose text is a bare name: name resolution stays per FILE, so a name bound in another file is recorded as computed. B2 counts an artifact under 'factor hidden in name' if a non-stage chain name hides a factor, and under 'stage vector' if a stage vector's binding off the stage lines does (loader.py B2, stage-vector exemption).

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
| padding zeros (recorded zeros at out-of-shape positions) | 6 |

#### Intended table, not what the code computes

##### Integer quotients: the code computes 0 (integer division); the verdict is about the table the author wrote, read rationally, not about what the code computes

(none)

##### Precision-narrowing wrappers: the code computes the value rounded to a narrower float; the verdict is about the table the author wrote, not about what the code computes

(none)

### Entries that are the sole argument of a call (requirement 17; report only, no verdict changes)

No entry is the sole argument of a call (no type-wrapper shape such as TF(0.5) or Float32(..)).

### Documentation vs code (requirement 16): recomputed, the adjudicator's flag is not trusted

| what | count |
|---|---|
| adjudicator's doc_code_mismatch flags (artifacts) | 0 |
| pairs compared or tried | 0 |
| pairs with a mechanical mismatch | 0 |

Exact-equal and consistent-by-overlap-only (a box against a point or a box) are counted apart; overlap is never called agreement. Scheme: artifact ids and lines (the label field is not read).

#### Findings about the repositories (decided values on both sides that differ)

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
