# Round 5 report (skeleton)

Docs-derived claims are not author-written claims (15.A7). A COMPUTED-WITHIN-BOUND order is written 'within the rounding bound, not certified'; ACCEPTED counts are given table-exact first, old-state-exact second. Every count carries its 'order via closed list' part.

13.5 gate: identical

## Denominators (IN DOMAIN at queue time and after adapter-stage resolution)

- every rate uses the IN DOMAIN count after adapter-stage resolution (queue time minus the claims resolved to compiled at adapter stage) as its denominator; the figure on the queue-time count is printed once beside it.
- s15 CLARIFICATION, LANGUAGE: a claim whose adapter-stage resolution cites a compiled file is OUT OF DOMAIN 'compiled'; counted on its own row, not in stage A's 'compiled' (repository class) and not in NOT REACHED.
- all repositories: IN DOMAIN at queue time 36, after adapter-stage resolution 23 (13 resolved to compiled at adapter stage); stage B population (order non-null) at queue time 29, after resolution 18
  - Correction (2026-12-08): this count includes mberto79/XCALibre.jl #5, filled as order 4 from its name "RK4"; its true order is at most 2. Corrected count: 17 after resolution (28 at queue time, which counts it too). See benchmark/claims_r7/AUDIT_FILL_R7.md and docs/FAULTS.md.
- excluding pyGIMLi: IN DOMAIN at queue time 36, after adapter-stage resolution 23 (13 resolved to compiled at adapter stage); stage B population (order non-null) at queue time 29, after resolution 18
  - Correction (2026-12-08): this count includes mberto79/XCALibre.jl #5, filled as order 4 from its name "RK4"; its true order is at most 2. Corrected count: 17 after resolution (28 at queue time, which counts it too). See benchmark/claims_r7/AUDIT_FILL_R7.md and docs/FAULTS.md.
  - CliMA/ClimaTimeSteppers.jl: IN DOMAIN at queue time 10, after adapter-stage resolution 10 (0 reclassified)
  - GeoscienceAustralia/anuga_core: IN DOMAIN at queue time 6, after adapter-stage resolution 0 (6 reclassified)
  - idaholab/moose: IN DOMAIN at queue time 10, after adapter-stage resolution 3 (7 reclassified)
  - mberto79/XCALibre.jl: IN DOMAIN at queue time 7, after adapter-stage resolution 7 (0 reclassified)
  - trixi-framework/Trixi.jl: IN DOMAIN at queue time 3, after adapter-stage resolution 3 (0 reclassified)

## Coverage of documented time-stepping claims (IN DOMAIN after adapter-stage resolution / claims)

- all 26 repositories (headline): 23/188 = 0.122 (Wilson 95% [0.083, 0.177]) (queue-time basis: 36/188 = 0.191 (Wilson 95% [0.142, 0.254]))
- the 19 in-scope repositories (second): 23/170 = 0.135 (Wilson 95% [0.092, 0.195]) (queue-time basis: 36/170 = 0.212 (Wilson 95% [0.157, 0.279]))
- excluding pyGIMLi: all 23/180 = 0.128 (Wilson 95% [0.087, 0.184]) (queue-time basis: 36/180 = 0.200 (Wilson 95% [0.148, 0.264])); in-scope 23/162 = 0.142 (Wilson 95% [0.097, 0.204]) (queue-time basis: 36/162 = 0.222 (Wilson 95% [0.165, 0.292]))
- pooled over repositories as ANSWERS P1'/Q16 ask for the coverage of documented time-stepping claims; not a stage B rate. REPOS.md 'in-scope' means the repository has Python/Julia step-map candidates (e.g. code_saturne, anuga glue code); P1' is about docs claims; both hold at once.

## Per repository

### CliMA/ClimaTimeSteppers.jl (in-scope; both writers)

- agreement (raw values, before fill and R5-1): 10/84 = 0.119 (Wilson 95% [0.066, 0.205])
- claims: 84 (0 order via closed list); single-writer claims 74
- IN DOMAIN at queue time (before adapter-stage resolution): 10 (0 order via closed list); resolved to compiled at adapter stage: 0
- IN DOMAIN after adapter-stage resolution (the denominator of every rate below): 10 (0 order via closed list), share 10/84 = 0.119 (Wilson 95% [0.066, 0.205]) (queue-time basis: 10/84 = 0.119 (Wilson 95% [0.066, 0.205]))
  - reached: 7 (0 order via closed list); reach 7/10 = 0.700 (Wilson 95% [0.397, 0.892]) (queue-time basis: 7/10 = 0.700 (Wilson 95% [0.397, 0.892]))
  - NOT REACHED: 3 (0 order via closed list); causes {'NOT REACHED (resolution)': 3}
  - population candidates inside excluded directories: 5 of 60
- OUT OF DOMAIN: 74 (0 order via closed list)
  - implicit: 2 (0 order via closed list)
  - imex_implicit_part: 64 (0 order via closed list)
  - multistep: 0 (0 order via closed list)
  - compiled: 0 (0 order via closed list)
  - no_function_named: 0 (0 order via closed list)
  - other: 8 (0 order via closed list)
  - compiled, resolved to compiled at adapter stage (language from resolution, not docs): 0 (0 order via closed list)
- Q17 (non-null function in a probed language): 84/84 = 1.000 (Wilson 95% [0.956, 1.000])
- stage B population: 10 (0 order via closed list) (at queue time 10 (0 order via closed list))
- verdicts, docs-stated order: 7 scored: ACCEPTED 3, CANDIDATE 0, UNKNOWN 4, INCONCLUSIVE 0; map ACCEPTED 3 (table-exact 1, old-state-exact 2); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/7 = 0.000 (Wilson 95% [0.000, 0.354]); DEFAULT-CONFIG (counted apart) 2: agree 2, 'DEFAULT-CONFIG disagreement, unchecked' 0 (ORDER-BELOW 0, TABLEAU-MISMATCH 0), CANDIDATE after hand check (model-session review, founder-recorded) 0, other 0
- verdicts, order via closed list: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0
  - CliMA/ClimaTimeSteppers.jl#0 [docs-stated; both writers] LSRK54CarpenterKennedy: UNKNOWN (adapter construction failed: AdapterConstructionFailed: MethodError: no method matching LinearForm(::Int64)); compared side non-autonomous; R5-1: time dependence unstated, read as non-autonomous
      UNKNOWN: adapter construction failed: AdapterConstructionFailed: MethodError: no method matching LinearForm(::Int64)
  - CliMA/ClimaTimeSteppers.jl#1 [docs-stated; both writers] LSRK144NiegemannDiehlBusch: UNKNOWN (adapter construction failed: AdapterConstructionFailed: MethodError: no method matching LinearForm(::Int64)); compared side non-autonomous; R5-1: time dependence unstated, read as non-autonomous
      UNKNOWN: adapter construction failed: AdapterConstructionFailed: MethodError: no method matching LinearForm(::Int64)
  - CliMA/ClimaTimeSteppers.jl#45 [docs-stated; single-writer] LSRKEulerMethod: UNKNOWN (adapter construction failed: AdapterConstructionFailed: MethodError: no method matching LinearForm(::Int64)); compared side non-autonomous; R5-1: time dependence unstated, read as non-autonomous
      UNKNOWN: adapter construction failed: AdapterConstructionFailed: MethodError: no method matching LinearForm(::Int64)
  - CliMA/ClimaTimeSteppers.jl#79 [docs-stated; single-writer] SSP22Heuns: ACCEPTED; compared side non-autonomous; R5-1: time dependence unstated, read as non-autonomous
      non-autonomous certified order 2 (extended non-autonomous conditions: exactly up to 2, within the rounding bound up to 2) meets claim 2
  - CliMA/ClimaTimeSteppers.jl#80 [docs-stated; single-writer] SSP33ShuOsher: ACCEPTED; compared side non-autonomous; R5-1: time dependence unstated, read as non-autonomous, DEFAULT-CONFIG
      non-autonomous order 3 within the rounding bound, not certified (extended non-autonomous conditions: exactly up to 0, within the rounding bound up to 3) meets claim 3
  - CliMA/ClimaTimeSteppers.jl#81 [docs-stated; single-writer] RK4: ACCEPTED; compared side non-autonomous; R5-1: time dependence unstated, read as non-autonomous, DEFAULT-CONFIG
      non-autonomous order 4 within the rounding bound, not certified (extended non-autonomous conditions: exactly up to 0, within the rounding bound up to 4) meets claim 4
      tableau: the table read differs from the defining tableau of 'rk4' but is not table-exact; not compared (no class)
  - CliMA/ClimaTimeSteppers.jl#82 [docs-stated; single-writer] forward Euler: UNKNOWN (adapter construction failed: AdapterConstructionFailed: MethodError: no method matching LinearForm(::Int64)); compared side non-autonomous; R5-1: time dependence unstated, read as non-autonomous
      UNKNOWN: adapter construction failed: AdapterConstructionFailed: MethodError: no method matching LinearForm(::Int64)

### code-saturne/code_saturne (in-scope; both writers)

- agreement (raw values, before fill and R5-1): 2/5 = 0.400 (Wilson 95% [0.118, 0.769])
- claims: 5 (0 order via closed list); single-writer claims 3
- IN DOMAIN at queue time (before adapter-stage resolution): 0 (0 order via closed list); resolved to compiled at adapter stage: 0
- IN DOMAIN after adapter-stage resolution (the denominator of every rate below): 0 (0 order via closed list), share 0/5 = 0.000 (Wilson 95% [0.000, 0.434]) (queue-time basis: 0/5 = 0.000 (Wilson 95% [0.000, 0.434]))
  - reached: 0 (0 order via closed list); reach 0/0 (n/a) (queue-time basis: 0/0 (n/a))
  - NOT REACHED: 0 (0 order via closed list); causes {}
  - population candidates inside excluded directories: 0 of 134
- OUT OF DOMAIN: 5 (0 order via closed list)
  - implicit: 3 (0 order via closed list)
  - imex_implicit_part: 0 (0 order via closed list)
  - multistep: 1 (0 order via closed list)
  - compiled: 0 (0 order via closed list)
  - no_function_named: 1 (0 order via closed list)
  - other: 0 (0 order via closed list)
  - compiled, resolved to compiled at adapter stage (language from resolution, not docs): 0 (0 order via closed list)
- Q17 (non-null function in a probed language): 2/5 = 0.400 (Wilson 95% [0.118, 0.769])
- stage B population: 0 (0 order via closed list) (at queue time 0 (0 order via closed list))
- verdicts, docs-stated order: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0
- verdicts, order via closed list: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0

### conservation-laws/ryujin (compiled-only; both writers)

- agreement (raw values, before fill and R5-1): 0/0 (n/a)
- claims: 0 (0 order via closed list); single-writer claims 0
- IN DOMAIN at queue time (before adapter-stage resolution): 0 (0 order via closed list); resolved to compiled at adapter stage: 0
- IN DOMAIN after adapter-stage resolution (the denominator of every rate below): 0 (0 order via closed list), share 0/0 (n/a) (queue-time basis: 0/0 (n/a))
  - reached: 0 (0 order via closed list); reach 0/0 (n/a) (queue-time basis: 0/0 (n/a))
  - NOT REACHED: 0 (0 order via closed list); causes {}
  - population candidates inside excluded directories: n/a
- OUT OF DOMAIN: 0 (0 order via closed list)
  - implicit: 0 (0 order via closed list)
  - imex_implicit_part: 0 (0 order via closed list)
  - multistep: 0 (0 order via closed list)
  - compiled: 0 (0 order via closed list)
  - no_function_named: 0 (0 order via closed list)
  - other: 0 (0 order via closed list)
  - compiled, resolved to compiled at adapter stage (language from resolution, not docs): 0 (0 order via closed list)
- Q17 (non-null function in a probed language): 0/0 (n/a)
- stage B population: 0 (0 order via closed list) (at queue time 0 (0 order via closed list))
- verdicts, docs-stated order: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0
- verdicts, order via closed list: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0

### cselab/aphros (compiled-only; both writers)

- agreement (raw values, before fill and R5-1): 3/3 = 1.000 (Wilson 95% [0.439, 1.000])
- claims: 3 (0 order via closed list); single-writer claims 0
- IN DOMAIN at queue time (before adapter-stage resolution): 0 (0 order via closed list); resolved to compiled at adapter stage: 0
- IN DOMAIN after adapter-stage resolution (the denominator of every rate below): 0 (0 order via closed list), share 0/3 = 0.000 (Wilson 95% [0.000, 0.561]) (queue-time basis: 0/3 = 0.000 (Wilson 95% [0.000, 0.561]))
  - reached: 0 (0 order via closed list); reach 0/0 (n/a) (queue-time basis: 0/0 (n/a))
  - NOT REACHED: 0 (0 order via closed list); causes {}
  - population candidates inside excluded directories: n/a
- OUT OF DOMAIN: 3 (0 order via closed list)
  - implicit: 1 (0 order via closed list)
  - imex_implicit_part: 0 (0 order via closed list)
  - multistep: 0 (0 order via closed list)
  - compiled: 2 (0 order via closed list)
  - no_function_named: 0 (0 order via closed list)
  - other: 0 (0 order via closed list)
  - compiled, resolved to compiled at adapter stage (language from resolution, not docs): 0 (0 order via closed list)
- Q17 (non-null function in a probed language): 0/3 = 0.000 (Wilson 95% [0.000, 0.561])
- stage B population: 0 (0 order via closed list) (at queue time 0 (0 order via closed list))
- verdicts, docs-stated order: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0
- verdicts, order via closed list: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0

### devsim/devsim (compiled-only; both writers)

- agreement (raw values, before fill and R5-1): 0/0 (n/a)
- claims: 0 (0 order via closed list); single-writer claims 0
- IN DOMAIN at queue time (before adapter-stage resolution): 0 (0 order via closed list); resolved to compiled at adapter stage: 0
- IN DOMAIN after adapter-stage resolution (the denominator of every rate below): 0 (0 order via closed list), share 0/0 (n/a) (queue-time basis: 0/0 (n/a))
  - reached: 0 (0 order via closed list); reach 0/0 (n/a) (queue-time basis: 0/0 (n/a))
  - NOT REACHED: 0 (0 order via closed list); causes {}
  - population candidates inside excluded directories: n/a
- OUT OF DOMAIN: 0 (0 order via closed list)
  - implicit: 0 (0 order via closed list)
  - imex_implicit_part: 0 (0 order via closed list)
  - multistep: 0 (0 order via closed list)
  - compiled: 0 (0 order via closed list)
  - no_function_named: 0 (0 order via closed list)
  - other: 0 (0 order via closed list)
  - compiled, resolved to compiled at adapter stage (language from resolution, not docs): 0 (0 order via closed list)
- Q17 (non-null function in a probed language): 0/0 (n/a)
- stage B population: 0 (0 order via closed list) (at queue time 0 (0 order via closed list))
- verdicts, docs-stated order: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0
- verdicts, order via closed list: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0

### FiniteVolumeTransportPhenomena/JFVTool.jl (in-scope; both writers)

- agreement (raw values, before fill and R5-1): 1/1 = 1.000 (Wilson 95% [0.207, 1.000])
- claims: 1 (0 order via closed list); single-writer claims 0
- IN DOMAIN at queue time (before adapter-stage resolution): 0 (0 order via closed list); resolved to compiled at adapter stage: 0
- IN DOMAIN after adapter-stage resolution (the denominator of every rate below): 0 (0 order via closed list), share 0/1 = 0.000 (Wilson 95% [0.000, 0.793]) (queue-time basis: 0/1 = 0.000 (Wilson 95% [0.000, 0.793]))
  - reached: 0 (0 order via closed list); reach 0/0 (n/a) (queue-time basis: 0/0 (n/a))
  - NOT REACHED: 0 (0 order via closed list); causes {}
  - population candidates inside excluded directories: 1 of 33
- OUT OF DOMAIN: 1 (0 order via closed list)
  - implicit: 0 (0 order via closed list)
  - imex_implicit_part: 0 (0 order via closed list)
  - multistep: 0 (0 order via closed list)
  - compiled: 0 (0 order via closed list)
  - no_function_named: 0 (0 order via closed list)
  - other: 1 (0 order via closed list)
  - compiled, resolved to compiled at adapter stage (language from resolution, not docs): 0 (0 order via closed list)
- Q17 (non-null function in a probed language): 1/1 = 1.000 (Wilson 95% [0.207, 1.000])
- stage B population: 0 (0 order via closed list) (at queue time 0 (0 order via closed list))
- verdicts, docs-stated order: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0
- verdicts, order via closed list: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0

### flexi-framework/flexi (compiled-only; both writers)

- agreement (raw values, before fill and R5-1): 9/14 = 0.643 (Wilson 95% [0.388, 0.837])
- claims: 14 (0 order via closed list); single-writer claims 2
- IN DOMAIN at queue time (before adapter-stage resolution): 0 (0 order via closed list); resolved to compiled at adapter stage: 0
- IN DOMAIN after adapter-stage resolution (the denominator of every rate below): 0 (0 order via closed list), share 0/14 = 0.000 (Wilson 95% [0.000, 0.215]) (queue-time basis: 0/14 = 0.000 (Wilson 95% [0.000, 0.215]))
  - reached: 0 (0 order via closed list); reach 0/0 (n/a) (queue-time basis: 0/0 (n/a))
  - NOT REACHED: 0 (0 order via closed list); causes {}
  - population candidates inside excluded directories: n/a
- OUT OF DOMAIN: 14 (0 order via closed list)
  - implicit: 1 (0 order via closed list)
  - imex_implicit_part: 0 (0 order via closed list)
  - multistep: 0 (0 order via closed list)
  - compiled: 10 (0 order via closed list)
  - no_function_named: 0 (0 order via closed list)
  - other: 3 (0 order via closed list); of which 'other: writers disagree on method_class' 3
  - compiled, resolved to compiled at adapter stage (language from resolution, not docs): 0 (0 order via closed list)
- Q17 (non-null function in a probed language): 0/14 = 0.000 (Wilson 95% [0.000, 0.215])
- stage B population: 0 (0 order via closed list) (at queue time 0 (0 order via closed list))
- verdicts, docs-stated order: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0
- verdicts, order via closed list: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0

### fppimenta/rheoTool (compiled-only; both writers)

- agreement (raw values, before fill and R5-1): 0/0 (n/a)
- claims: 0 (0 order via closed list); single-writer claims 0
- IN DOMAIN at queue time (before adapter-stage resolution): 0 (0 order via closed list); resolved to compiled at adapter stage: 0
- IN DOMAIN after adapter-stage resolution (the denominator of every rate below): 0 (0 order via closed list), share 0/0 (n/a) (queue-time basis: 0/0 (n/a))
  - reached: 0 (0 order via closed list); reach 0/0 (n/a) (queue-time basis: 0/0 (n/a))
  - NOT REACHED: 0 (0 order via closed list); causes {}
  - population candidates inside excluded directories: n/a
- OUT OF DOMAIN: 0 (0 order via closed list)
  - implicit: 0 (0 order via closed list)
  - imex_implicit_part: 0 (0 order via closed list)
  - multistep: 0 (0 order via closed list)
  - compiled: 0 (0 order via closed list)
  - no_function_named: 0 (0 order via closed list)
  - other: 0 (0 order via closed list)
  - compiled, resolved to compiled at adapter stage (language from resolution, not docs): 0 (0 order via closed list)
- Q17 (non-null function in a probed language): 0/0 (n/a)
- stage B population: 0 (0 order via closed list) (at queue time 0 (0 order via closed list))
- verdicts, docs-stated order: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0
- verdicts, order via closed list: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0

### GeoscienceAustralia/anuga_core (in-scope; both writers)

- agreement (raw values, before fill and R5-1): 2/14 = 0.143 (Wilson 95% [0.040, 0.399])
- claims: 14 (1 order via closed list); single-writer claims 12
- IN DOMAIN at queue time (before adapter-stage resolution): 6 (0 order via closed list); resolved to compiled at adapter stage: 6
- IN DOMAIN after adapter-stage resolution (the denominator of every rate below): 0 (0 order via closed list), share 0/14 = 0.000 (Wilson 95% [0.000, 0.215]) (queue-time basis: 6/14 = 0.429 (Wilson 95% [0.214, 0.674]))
  - reached: 0 (0 order via closed list); reach 0/0 (n/a) (queue-time basis: 0/6 = 0.000 (Wilson 95% [0.000, 0.390]))
  - NOT REACHED: 0 (0 order via closed list); causes {}
  - population candidates inside excluded directories: 85 of 111
- OUT OF DOMAIN: 14 (1 order via closed list)
  - implicit: 1 (0 order via closed list)
  - imex_implicit_part: 0 (0 order via closed list)
  - multistep: 0 (0 order via closed list)
  - compiled: 0 (0 order via closed list)
  - no_function_named: 0 (0 order via closed list)
  - other: 7 (1 order via closed list)
  - compiled, resolved to compiled at adapter stage (language from resolution, not docs): 6 (0 order via closed list)
- Q17 (non-null function in a probed language): 14/14 = 1.000 (Wilson 95% [0.785, 1.000])
- stage B population: 0 (0 order via closed list) (at queue time 6 (0 order via closed list))
- verdicts, docs-stated order: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0
- verdicts, order via closed list: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0

### gimli-org/pyGIMLi (in-scope; both writers)

- agreement (raw values, before fill and R5-1): 8/8 = 1.000 (Wilson 95% [0.676, 1.000])
- claims: 8 (1 order via closed list); single-writer claims 0
- IN DOMAIN at queue time (before adapter-stage resolution): 0 (0 order via closed list); resolved to compiled at adapter stage: 0
- IN DOMAIN after adapter-stage resolution (the denominator of every rate below): 0 (0 order via closed list), share 0/8 = 0.000 (Wilson 95% [0.000, 0.324]) (queue-time basis: 0/8 = 0.000 (Wilson 95% [0.000, 0.324]))
  - reached: 0 (0 order via closed list); reach 0/0 (n/a) (queue-time basis: 0/0 (n/a))
  - NOT REACHED: 0 (0 order via closed list); causes {}
  - population candidates inside excluded directories: 6 of 116
- OUT OF DOMAIN: 8 (1 order via closed list)
  - implicit: 2 (0 order via closed list)
  - imex_implicit_part: 0 (0 order via closed list)
  - multistep: 0 (0 order via closed list)
  - compiled: 0 (0 order via closed list)
  - no_function_named: 0 (0 order via closed list)
  - other: 6 (1 order via closed list)
  - compiled, resolved to compiled at adapter stage (language from resolution, not docs): 0 (0 order via closed list)
- Q17 (non-null function in a probed language): 8/8 = 1.000 (Wilson 95% [0.676, 1.000])
- stage B population: 0 (0 order via closed list) (at queue time 0 (0 order via closed list))
- verdicts, docs-stated order: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0
- verdicts, order via closed list: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0

### idaholab/moose (in-scope; both writers)

- agreement (raw values, before fill and R5-1): 4/27 = 0.148 (Wilson 95% [0.059, 0.325])
- claims: 27 (1 order via closed list); single-writer claims 11
- IN DOMAIN at queue time (before adapter-stage resolution): 10 (1 order via closed list); resolved to compiled at adapter stage: 7
- IN DOMAIN after adapter-stage resolution (the denominator of every rate below): 3 (0 order via closed list), share 3/27 = 0.111 (Wilson 95% [0.039, 0.281]) (queue-time basis: 10/27 = 0.370 (Wilson 95% [0.215, 0.558]))
  - reached: 0 (0 order via closed list); reach 0/3 = 0.000 (Wilson 95% [0.000, 0.561]) (queue-time basis: 0/10 = 0.000 (Wilson 95% [0.000, 0.278]))
  - NOT REACHED: 3 (0 order via closed list); causes {'NOT REACHED (resolution)': 3}
  - population candidates inside excluded directories: 28 of 114
- OUT OF DOMAIN: 24 (1 order via closed list)
  - implicit: 6 (0 order via closed list)
  - imex_implicit_part: 0 (0 order via closed list)
  - multistep: 1 (0 order via closed list)
  - compiled: 0 (0 order via closed list)
  - no_function_named: 0 (0 order via closed list)
  - other: 10 (0 order via closed list)
  - compiled, resolved to compiled at adapter stage (language from resolution, not docs): 7 (1 order via closed list)
- Q17 (non-null function in a probed language): 26/27 = 0.963 (Wilson 95% [0.817, 0.993])
- stage B population: 3 (0 order via closed list) (at queue time 8 (1 order via closed list))
- verdicts, docs-stated order: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0
- verdicts, order via closed list: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0

### INSIGNEO/openBF (in-scope; both writers)

- agreement (raw values, before fill and R5-1): 0/2 = 0.000 (Wilson 95% [0.000, 0.658])
- claims: 2 (0 order via closed list); single-writer claims 2
- IN DOMAIN at queue time (before adapter-stage resolution): 0 (0 order via closed list); resolved to compiled at adapter stage: 0
- IN DOMAIN after adapter-stage resolution (the denominator of every rate below): 0 (0 order via closed list), share 0/2 = 0.000 (Wilson 95% [0.000, 0.658]) (queue-time basis: 0/2 = 0.000 (Wilson 95% [0.000, 0.658]))
  - reached: 0 (0 order via closed list); reach 0/0 (n/a) (queue-time basis: 0/0 (n/a))
  - NOT REACHED: 0 (0 order via closed list); causes {}
  - population candidates inside excluded directories: 0 of 2
- OUT OF DOMAIN: 2 (0 order via closed list)
  - implicit: 0 (0 order via closed list)
  - imex_implicit_part: 0 (0 order via closed list)
  - multistep: 0 (0 order via closed list)
  - compiled: 0 (0 order via closed list)
  - no_function_named: 2 (0 order via closed list)
  - other: 0 (0 order via closed list)
  - compiled, resolved to compiled at adapter stage (language from resolution, not docs): 0 (0 order via closed list)
- Q17 (non-null function in a probed language): 0/2 = 0.000 (Wilson 95% [0.000, 0.658])
- stage B population: 0 (0 order via closed list) (at queue time 0 (0 order via closed list))
- verdicts, docs-stated order: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0
- verdicts, order via closed list: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0

### ITHACA-FV/ITHACA-FV (compiled-only; both writers)

- agreement (raw values, before fill and R5-1): 0/0 (n/a)
- claims: 0 (0 order via closed list); single-writer claims 0
- IN DOMAIN at queue time (before adapter-stage resolution): 0 (0 order via closed list); resolved to compiled at adapter stage: 0
- IN DOMAIN after adapter-stage resolution (the denominator of every rate below): 0 (0 order via closed list), share 0/0 (n/a) (queue-time basis: 0/0 (n/a))
  - reached: 0 (0 order via closed list); reach 0/0 (n/a) (queue-time basis: 0/0 (n/a))
  - NOT REACHED: 0 (0 order via closed list); causes {}
  - population candidates inside excluded directories: n/a
- OUT OF DOMAIN: 0 (0 order via closed list)
  - implicit: 0 (0 order via closed list)
  - imex_implicit_part: 0 (0 order via closed list)
  - multistep: 0 (0 order via closed list)
  - compiled: 0 (0 order via closed list)
  - no_function_named: 0 (0 order via closed list)
  - other: 0 (0 order via closed list)
  - compiled, resolved to compiled at adapter stage (language from resolution, not docs): 0 (0 order via closed list)
- Q17 (non-null function in a probed language): 0/0 (n/a)
- stage B population: 0 (0 order via closed list) (at queue time 0 (0 order via closed list))
- verdicts, docs-stated order: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0
- verdicts, order via closed list: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0

### jacobwilliams/Fortran-Astrodynamics-Toolkit (compiled-only; both writers)

- agreement (raw values, before fill and R5-1): 1/1 = 1.000 (Wilson 95% [0.207, 1.000])
- claims: 1 (0 order via closed list); single-writer claims 0
- IN DOMAIN at queue time (before adapter-stage resolution): 0 (0 order via closed list); resolved to compiled at adapter stage: 0
- IN DOMAIN after adapter-stage resolution (the denominator of every rate below): 0 (0 order via closed list), share 0/1 = 0.000 (Wilson 95% [0.000, 0.793]) (queue-time basis: 0/1 = 0.000 (Wilson 95% [0.000, 0.793]))
  - reached: 0 (0 order via closed list); reach 0/0 (n/a) (queue-time basis: 0/0 (n/a))
  - NOT REACHED: 0 (0 order via closed list); causes {}
  - population candidates inside excluded directories: n/a
- OUT OF DOMAIN: 1 (0 order via closed list)
  - implicit: 0 (0 order via closed list)
  - imex_implicit_part: 0 (0 order via closed list)
  - multistep: 0 (0 order via closed list)
  - compiled: 1 (0 order via closed list)
  - no_function_named: 0 (0 order via closed list)
  - other: 0 (0 order via closed list)
  - compiled, resolved to compiled at adapter stage (language from resolution, not docs): 0 (0 order via closed list)
- Q17 (non-null function in a probed language): 0/1 = 0.000 (Wilson 95% [0.000, 0.793])
- stage B population: 0 (0 order via closed list) (at queue time 0 (0 order via closed list))
- verdicts, docs-stated order: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0
- verdicts, order via closed list: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0

### mberto79/XCALibre.jl (in-scope; both writers)

- agreement (raw values, before fill and R5-1): 4/10 = 0.400 (Wilson 95% [0.168, 0.687])
- claims: 10 (1 order via closed list); single-writer claims 6
- IN DOMAIN at queue time (before adapter-stage resolution): 7 (1 order via closed list); resolved to compiled at adapter stage: 0
- IN DOMAIN after adapter-stage resolution (the denominator of every rate below): 7 (1 order via closed list), share 7/10 = 0.700 (Wilson 95% [0.397, 0.892]) (queue-time basis: 7/10 = 0.700 (Wilson 95% [0.397, 0.892]))
  - reached: 0 (0 order via closed list); reach 0/7 = 0.000 (Wilson 95% [0.000, 0.354]) (queue-time basis: 0/7 = 0.000 (Wilson 95% [0.000, 0.354]))
  - NOT REACHED: 7 (1 order via closed list); causes {'NOT REACHED (resolution)': 7}
  - population candidates inside excluded directories: 11 of 76
- OUT OF DOMAIN: 3 (0 order via closed list)
  - implicit: 2 (0 order via closed list)
  - imex_implicit_part: 0 (0 order via closed list)
  - multistep: 0 (0 order via closed list)
  - compiled: 0 (0 order via closed list)
  - no_function_named: 0 (0 order via closed list)
  - other: 1 (0 order via closed list)
  - compiled, resolved to compiled at adapter stage (language from resolution, not docs): 0 (0 order via closed list)
- Q17 (non-null function in a probed language): 10/10 = 1.000 (Wilson 95% [0.722, 1.000])
- stage B population: 2 (1 order via closed list) (at queue time 2 (1 order via closed list))
  - Correction (2026-12-08): this count includes XCALibre.jl #5, filled as order 4 from its name "RK4"; its true order is at most 2. Corrected count: 1, 0 of them via the closed list (at queue time also 1). See benchmark/claims_r7/AUDIT_FILL_R7.md and docs/FAULTS.md.
- verdicts, docs-stated order: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0
- verdicts, order via closed list: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0

### mdolab/adflow (in-scope; both writers)

- agreement (raw values, before fill and R5-1): 3/7 = 0.429 (Wilson 95% [0.158, 0.750])
- claims: 7 (0 order via closed list); single-writer claims 4
- IN DOMAIN at queue time (before adapter-stage resolution): 0 (0 order via closed list); resolved to compiled at adapter stage: 0
- IN DOMAIN after adapter-stage resolution (the denominator of every rate below): 0 (0 order via closed list), share 0/7 = 0.000 (Wilson 95% [0.000, 0.354]) (queue-time basis: 0/7 = 0.000 (Wilson 95% [0.000, 0.354]))
  - reached: 0 (0 order via closed list); reach 0/0 (n/a) (queue-time basis: 0/0 (n/a))
  - NOT REACHED: 0 (0 order via closed list); causes {}
  - population candidates inside excluded directories: 4 of 16
- OUT OF DOMAIN: 7 (0 order via closed list)
  - implicit: 3 (0 order via closed list)
  - imex_implicit_part: 0 (0 order via closed list)
  - multistep: 2 (0 order via closed list)
  - compiled: 0 (0 order via closed list)
  - no_function_named: 2 (0 order via closed list)
  - other: 0 (0 order via closed list)
  - compiled, resolved to compiled at adapter stage (language from resolution, not docs): 0 (0 order via closed list)
- Q17 (non-null function in a probed language): 0/7 = 0.000 (Wilson 95% [0.000, 0.354])
- stage B population: 0 (0 order via closed list) (at queue time 0 (0 order via closed list))
- verdicts, docs-stated order: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0
- verdicts, order via closed list: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0

### SciML/FiniteVolumeMethod.jl (in-scope; both writers)

- agreement (raw values, before fill and R5-1): 0/0 (n/a)
- claims: 0 (0 order via closed list); single-writer claims 0
- IN DOMAIN at queue time (before adapter-stage resolution): 0 (0 order via closed list); resolved to compiled at adapter stage: 0
- IN DOMAIN after adapter-stage resolution (the denominator of every rate below): 0 (0 order via closed list), share 0/0 (n/a) (queue-time basis: 0/0 (n/a))
  - reached: 0 (0 order via closed list); reach 0/0 (n/a) (queue-time basis: 0/0 (n/a))
  - NOT REACHED: 0 (0 order via closed list); causes {}
  - population candidates inside excluded directories: 0 of 10
- OUT OF DOMAIN: 0 (0 order via closed list)
  - implicit: 0 (0 order via closed list)
  - imex_implicit_part: 0 (0 order via closed list)
  - multistep: 0 (0 order via closed list)
  - compiled: 0 (0 order via closed list)
  - no_function_named: 0 (0 order via closed list)
  - other: 0 (0 order via closed list)
  - compiled, resolved to compiled at adapter stage (language from resolution, not docs): 0 (0 order via closed list)
- Q17 (non-null function in a probed language): 0/0 (n/a)
- stage B population: 0 (0 order via closed list) (at queue time 0 (0 order via closed list))
- verdicts, docs-stated order: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0
- verdicts, order via closed list: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0

### SciML/RootedTrees.jl (in-scope; both writers)

- agreement (raw values, before fill and R5-1): 0/0 (n/a)
- claims: 0 (0 order via closed list); single-writer claims 0
- IN DOMAIN at queue time (before adapter-stage resolution): 0 (0 order via closed list); resolved to compiled at adapter stage: 0
- IN DOMAIN after adapter-stage resolution (the denominator of every rate below): 0 (0 order via closed list), share 0/0 (n/a) (queue-time basis: 0/0 (n/a))
  - reached: 0 (0 order via closed list); reach 0/0 (n/a) (queue-time basis: 0/0 (n/a))
  - NOT REACHED: 0 (0 order via closed list); causes {}
  - population candidates inside excluded directories: 0 of 9
- OUT OF DOMAIN: 0 (0 order via closed list)
  - implicit: 0 (0 order via closed list)
  - imex_implicit_part: 0 (0 order via closed list)
  - multistep: 0 (0 order via closed list)
  - compiled: 0 (0 order via closed list)
  - no_function_named: 0 (0 order via closed list)
  - other: 0 (0 order via closed list)
  - compiled, resolved to compiled at adapter stage (language from resolution, not docs): 0 (0 order via closed list)
- Q17 (non-null function in a probed language): 0/0 (n/a)
- stage B population: 0 (0 order via closed list) (at queue time 0 (0 order via closed list))
- verdicts, docs-stated order: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0
- verdicts, order via closed list: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0

### simpeg/discretize (in-scope; both writers)

- agreement (raw values, before fill and R5-1): 0/0 (n/a)
- claims: 0 (0 order via closed list); single-writer claims 0
- IN DOMAIN at queue time (before adapter-stage resolution): 0 (0 order via closed list); resolved to compiled at adapter stage: 0
- IN DOMAIN after adapter-stage resolution (the denominator of every rate below): 0 (0 order via closed list), share 0/0 (n/a) (queue-time basis: 0/0 (n/a))
  - reached: 0 (0 order via closed list); reach 0/0 (n/a) (queue-time basis: 0/0 (n/a))
  - NOT REACHED: 0 (0 order via closed list); causes {}
  - population candidates inside excluded directories: 3 of 3
- OUT OF DOMAIN: 0 (0 order via closed list)
  - implicit: 0 (0 order via closed list)
  - imex_implicit_part: 0 (0 order via closed list)
  - multistep: 0 (0 order via closed list)
  - compiled: 0 (0 order via closed list)
  - no_function_named: 0 (0 order via closed list)
  - other: 0 (0 order via closed list)
  - compiled, resolved to compiled at adapter stage (language from resolution, not docs): 0 (0 order via closed list)
- Q17 (non-null function in a probed language): 0/0 (n/a)
- stage B population: 0 (0 order via closed list) (at queue time 0 (0 order via closed list))
- verdicts, docs-stated order: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0
- verdicts, order via closed list: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0

### simpeg/simpeg (in-scope; both writers)

- agreement (raw values, before fill and R5-1): 0/0 (n/a)
- claims: 0 (0 order via closed list); single-writer claims 0
- IN DOMAIN at queue time (before adapter-stage resolution): 0 (0 order via closed list); resolved to compiled at adapter stage: 0
- IN DOMAIN after adapter-stage resolution (the denominator of every rate below): 0 (0 order via closed list), share 0/0 (n/a) (queue-time basis: 0/0 (n/a))
  - reached: 0 (0 order via closed list); reach 0/0 (n/a) (queue-time basis: 0/0 (n/a))
  - NOT REACHED: 0 (0 order via closed list); causes {}
  - population candidates inside excluded directories: 19 of 28
- OUT OF DOMAIN: 0 (0 order via closed list)
  - implicit: 0 (0 order via closed list)
  - imex_implicit_part: 0 (0 order via closed list)
  - multistep: 0 (0 order via closed list)
  - compiled: 0 (0 order via closed list)
  - no_function_named: 0 (0 order via closed list)
  - other: 0 (0 order via closed list)
  - compiled, resolved to compiled at adapter stage (language from resolution, not docs): 0 (0 order via closed list)
- Q17 (non-null function in a probed language): 0/0 (n/a)
- stage B population: 0 (0 order via closed list) (at queue time 0 (0 order via closed list))
- verdicts, docs-stated order: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0
- verdicts, order via closed list: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0

### sintefmath/Jutul.jl (in-scope; both writers)

- agreement (raw values, before fill and R5-1): 1/1 = 1.000 (Wilson 95% [0.207, 1.000])
- claims: 1 (0 order via closed list); single-writer claims 0
- IN DOMAIN at queue time (before adapter-stage resolution): 0 (0 order via closed list); resolved to compiled at adapter stage: 0
- IN DOMAIN after adapter-stage resolution (the denominator of every rate below): 0 (0 order via closed list), share 0/1 = 0.000 (Wilson 95% [0.000, 0.793]) (queue-time basis: 0/1 = 0.000 (Wilson 95% [0.000, 0.793]))
  - reached: 0 (0 order via closed list); reach 0/0 (n/a) (queue-time basis: 0/0 (n/a))
  - NOT REACHED: 0 (0 order via closed list); causes {}
  - population candidates inside excluded directories: 9 of 371
- OUT OF DOMAIN: 1 (0 order via closed list)
  - implicit: 1 (0 order via closed list)
  - imex_implicit_part: 0 (0 order via closed list)
  - multistep: 0 (0 order via closed list)
  - compiled: 0 (0 order via closed list)
  - no_function_named: 0 (0 order via closed list)
  - other: 0 (0 order via closed list)
  - compiled, resolved to compiled at adapter stage (language from resolution, not docs): 0 (0 order via closed list)
- Q17 (non-null function in a probed language): 1/1 = 1.000 (Wilson 95% [0.207, 1.000])
- stage B population: 0 (0 order via closed list) (at queue time 0 (0 order via closed list))
- verdicts, docs-stated order: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0
- verdicts, order via closed list: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0

### stfc/PSyclone (in-scope; both writers)

- agreement (raw values, before fill and R5-1): 0/0 (n/a)
- claims: 0 (0 order via closed list); single-writer claims 0
- IN DOMAIN at queue time (before adapter-stage resolution): 0 (0 order via closed list); resolved to compiled at adapter stage: 0
- IN DOMAIN after adapter-stage resolution (the denominator of every rate below): 0 (0 order via closed list), share 0/0 (n/a) (queue-time basis: 0/0 (n/a))
  - reached: 0 (0 order via closed list); reach 0/0 (n/a) (queue-time basis: 0/0 (n/a))
  - NOT REACHED: 0 (0 order via closed list); causes {}
  - population candidates inside excluded directories: 19 of 33
- OUT OF DOMAIN: 0 (0 order via closed list)
  - implicit: 0 (0 order via closed list)
  - imex_implicit_part: 0 (0 order via closed list)
  - multistep: 0 (0 order via closed list)
  - compiled: 0 (0 order via closed list)
  - no_function_named: 0 (0 order via closed list)
  - other: 0 (0 order via closed list)
  - compiled, resolved to compiled at adapter stage (language from resolution, not docs): 0 (0 order via closed list)
- Q17 (non-null function in a probed language): 0/0 (n/a)
- stage B population: 0 (0 order via closed list) (at queue time 0 (0 order via closed list))
- verdicts, docs-stated order: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0
- verdicts, order via closed list: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0

### trixi-framework/Trixi.jl (in-scope; both writers)

- agreement (raw values, before fill and R5-1): 3/7 = 0.429 (Wilson 95% [0.158, 0.750])
- claims: 7 (0 order via closed list); single-writer claims 0
- IN DOMAIN at queue time (before adapter-stage resolution): 3 (0 order via closed list); resolved to compiled at adapter stage: 0
- IN DOMAIN after adapter-stage resolution (the denominator of every rate below): 3 (0 order via closed list), share 3/7 = 0.429 (Wilson 95% [0.158, 0.750]) (queue-time basis: 3/7 = 0.429 (Wilson 95% [0.158, 0.750]))
  - reached: 0 (0 order via closed list); reach 0/3 = 0.000 (Wilson 95% [0.000, 0.561]) (queue-time basis: 0/3 = 0.000 (Wilson 95% [0.000, 0.561]))
  - NOT REACHED: 3 (0 order via closed list); causes {'NOT REACHED (resolution)': 3}
  - population candidates inside excluded directories: 46 of 205
- OUT OF DOMAIN: 4 (0 order via closed list)
  - implicit: 0 (0 order via closed list)
  - imex_implicit_part: 0 (0 order via closed list)
  - multistep: 0 (0 order via closed list)
  - compiled: 0 (0 order via closed list)
  - no_function_named: 0 (0 order via closed list)
  - other: 4 (0 order via closed list); of which 'other: writers disagree on method_class' 4
  - compiled, resolved to compiled at adapter stage (language from resolution, not docs): 0 (0 order via closed list)
- Q17 (non-null function in a probed language): 7/7 = 1.000 (Wilson 95% [0.646, 1.000])
- stage B population: 3 (0 order via closed list) (at queue time 3 (0 order via closed list))
- verdicts, docs-stated order: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0
- verdicts, order via closed list: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0

### usnistgov/fipy (in-scope; single-writer repository)

- agreement (raw values, before fill and R5-1): n/a (single-writer repository)
- claims: 1 (0 order via closed list); single-writer claims 0
- IN DOMAIN at queue time (before adapter-stage resolution): 0 (0 order via closed list); resolved to compiled at adapter stage: 0
- IN DOMAIN after adapter-stage resolution (the denominator of every rate below): 0 (0 order via closed list), share 0/1 = 0.000 (Wilson 95% [0.000, 0.793]) (queue-time basis: 0/1 = 0.000 (Wilson 95% [0.000, 0.793]))
  - reached: 0 (0 order via closed list); reach 0/0 (n/a) (queue-time basis: 0/0 (n/a))
  - NOT REACHED: 0 (0 order via closed list); causes {}
  - population candidates inside excluded directories: 1 of 9
- OUT OF DOMAIN: 1 (0 order via closed list)
  - implicit: 0 (0 order via closed list)
  - imex_implicit_part: 0 (0 order via closed list)
  - multistep: 0 (0 order via closed list)
  - compiled: 0 (0 order via closed list)
  - no_function_named: 0 (0 order via closed list)
  - other: 1 (0 order via closed list)
  - compiled, resolved to compiled at adapter stage (language from resolution, not docs): 0 (0 order via closed list)
- Q17 (non-null function in a probed language): 1/1 = 1.000 (Wilson 95% [0.207, 1.000])
- stage B population: 0 (0 order via closed list) (at queue time 0 (0 order via closed list))
- verdicts, docs-stated order: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0
- verdicts, order via closed list: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0

### vavrines/Kinetic.jl (in-scope; both writers)

- agreement (raw values, before fill and R5-1): 0/2 = 0.000 (Wilson 95% [0.000, 0.658])
- claims: 2 (0 order via closed list); single-writer claims 2
- IN DOMAIN at queue time (before adapter-stage resolution): 0 (0 order via closed list); resolved to compiled at adapter stage: 0
- IN DOMAIN after adapter-stage resolution (the denominator of every rate below): 0 (0 order via closed list), share 0/2 = 0.000 (Wilson 95% [0.000, 0.658]) (queue-time basis: 0/2 = 0.000 (Wilson 95% [0.000, 0.658]))
  - reached: 0 (0 order via closed list); reach 0/0 (n/a) (queue-time basis: 0/0 (n/a))
  - NOT REACHED: 0 (0 order via closed list); causes {}
  - population candidates inside excluded directories: 2 of 2
- OUT OF DOMAIN: 2 (0 order via closed list)
  - implicit: 0 (0 order via closed list)
  - imex_implicit_part: 2 (0 order via closed list)
  - multistep: 0 (0 order via closed list)
  - compiled: 0 (0 order via closed list)
  - no_function_named: 0 (0 order via closed list)
  - other: 0 (0 order via closed list)
  - compiled, resolved to compiled at adapter stage (language from resolution, not docs): 0 (0 order via closed list)
- Q17 (non-null function in a probed language): 2/2 = 1.000 (Wilson 95% [0.342, 1.000])
- stage B population: 0 (0 order via closed list) (at queue time 0 (0 order via closed list))
- verdicts, docs-stated order: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0
- verdicts, order via closed list: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0

### WIAS-PDELib/VoronoiFVM.jl (in-scope; both writers)

- agreement (raw values, before fill and R5-1): 0/1 = 0.000 (Wilson 95% [0.000, 0.793])
- claims: 1 (0 order via closed list); single-writer claims 0
- IN DOMAIN at queue time (before adapter-stage resolution): 0 (0 order via closed list); resolved to compiled at adapter stage: 0
- IN DOMAIN after adapter-stage resolution (the denominator of every rate below): 0 (0 order via closed list), share 0/1 = 0.000 (Wilson 95% [0.000, 0.793]) (queue-time basis: 0/1 = 0.000 (Wilson 95% [0.000, 0.793]))
  - reached: 0 (0 order via closed list); reach 0/0 (n/a) (queue-time basis: 0/0 (n/a))
  - NOT REACHED: 0 (0 order via closed list); causes {}
  - population candidates inside excluded directories: 1 of 33
- OUT OF DOMAIN: 1 (0 order via closed list)
  - implicit: 1 (0 order via closed list)
  - imex_implicit_part: 0 (0 order via closed list)
  - multistep: 0 (0 order via closed list)
  - compiled: 0 (0 order via closed list)
  - no_function_named: 0 (0 order via closed list)
  - other: 0 (0 order via closed list)
  - compiled, resolved to compiled at adapter stage (language from resolution, not docs): 0 (0 order via closed list)
- Q17 (non-null function in a probed language): 1/1 = 1.000 (Wilson 95% [0.207, 1.000])
- stage B population: 0 (0 order via closed list) (at queue time 0 (0 order via closed list))
- verdicts, docs-stated order: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0
- verdicts, order via closed list: 0 scored: ACCEPTED 0, CANDIDATE 0, UNKNOWN 0, INCONCLUSIVE 0; map ACCEPTED 0 (table-exact 0, old-state-exact 0); classes ORDER-BELOW 0, ORDER-ABOVE 0, TABLEAU-MISMATCH 0, CONTRACT-MISMATCH 0, FUNCTION-NOT-A-STEP 0; CANDIDATE rate 0/0 (n/a); DEFAULT-CONFIG 0

## Totals (counts only; not a headline)

- all: {'repos': 26, 'claims': 188, 'in_domain': 23, 'in_domain_queue_time': 36, 'reclassified_at_adapter_stage': 13, 'reached': 7, 'not_reached': 16, 'out_of_domain': {'implicit': 23, 'imex_implicit_part': 66, 'multistep': 4, 'compiled': 13, 'no_function_named': 5, 'other': 41, 'compiled, resolved to compiled at adapter stage (language from resolution, not docs)': 13}, 'via_list': 4}
- excluding pyGIMLi: {'repos': 25, 'claims': 180, 'in_domain': 23, 'in_domain_queue_time': 36, 'reclassified_at_adapter_stage': 13, 'reached': 7, 'not_reached': 16, 'out_of_domain': {'implicit': 21, 'imex_implicit_part': 66, 'multistep': 4, 'compiled': 13, 'no_function_named': 5, 'other': 35, 'compiled, resolved to compiled at adapter stage (language from resolution, not docs)': 13}, 'via_list': 3}

## Predictions

- P1': MET (REPOS.md 'in-scope' means the repository has Python/Julia step-map candidates (e.g. code_saturne, anuga glue code); P1' is about docs claims; both hold at once.)
  - code-saturne/code_saturne (in-scope): IN DOMAIN 0 -> MET
  - conservation-laws/ryujin (compiled-only): IN DOMAIN 0 -> MET
  - cselab/aphros (compiled-only): IN DOMAIN 0 -> MET
  - devsim/devsim (compiled-only): IN DOMAIN 0 -> MET
  - flexi-framework/flexi (compiled-only): IN DOMAIN 0 -> MET
  - fppimenta/rheoTool (compiled-only): IN DOMAIN 0 -> MET
  - ITHACA-FV/ITHACA-FV (compiled-only): IN DOMAIN 0 -> MET
  - jacobwilliams/Fortran-Astrodynamics-Toolkit (compiled-only): IN DOMAIN 0 -> MET
- P2: {'status': 'MET', 'implicit_out': {'k': 1, 'n': 1, 'share': 1.0, 'wilson95': [0.20654931437723745, 1.0]}}
- P3: {'status': "not evaluated (no predicate for 'names the order-3 SSP RK stepper' given)"}
- P4: {'status': 'MISSED', 'per_repo': {'CliMA/ClimaTimeSteppers.jl': {'without_list': 10, 'with_list': 10}, 'trixi-framework/Trixi.jl': {'without_list': 3, 'with_list': 3}}, 'with_list_fill': 'not met'}
- P5: MET (11/16 = 0.688 (Wilson 95% [0.444, 0.858]) of repositories with an agreement figure below 0.8)

## Controls

- positive (pyGIMLi order=3): NOT REACHED: no docs claim reaches the configuration (reach failure, reported)
  - control claim, not docs-derived: CANDIDATE ORDER-BELOW, as expected (outside every rate)
- negative CTS step_u!: no ORDER-BELOW, as expected
- negative Trixi 2N: not named
- negative Trixi SSP: not named
- negative Trixi 3Sstar: not named
- negative Trixi PERK2: no ORDER-BELOW, as expected
- negative moose: not named
- negative pyGIMLi order=1: not named
- negative pyGIMLi order=2: not named
- ClimaTimeSteppers SSP333 (expected ACCEPTED): not run
- ClimaTimeSteppers ARK2GKC (expected ACCEPTED): not run
