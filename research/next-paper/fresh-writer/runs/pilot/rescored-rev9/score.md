# Score report: rescored-rev9 (pilot)

score.py sha256 `3aea920972261ff16e37da41776e78a81256264baf29a61768b0555318aa5d6d`. Inputs: see score.json `inputs`.

## Writer runs

| run | units | failed | engine | model | effort | codex | prompt sha256 | audit |
|---|---:|---|---|---|---|---|---|---|
| s1 | 10 | no | codex | gpt-6.3-astra | high | codex-cli 0.177.3 | a1f033f9944deebb | - |

## Writer side (section 11)

Coverage: n = 10 scored of 10 staged; ELAB_FAIL 0, MISSING 0, writer run FAILED 0. n = 10; HARNESS_ERROR = 0 (outside n, not in n_skip).

Label counts: LC-PROVED 4, MATCH 6

| set | n | m | MATCH | BINDER-ORDER | OS-PROVED | LC-PROVED | MISMATCH | OS-FALSE | LC-FALSE | n_skip | MISMATCH by direction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| all | 10 | 10 | 6 | 0 | 0 | 4 | 0 | 0 | 0 | 0 | - |
| positivity | 2 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - |
| conservation | 2 | 2 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | - |
| consistency | 2 | 2 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | - |
| tvd_harten | 2 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - |
| refutation | 2 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - |
| lmp_claim | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - |

Rates (k = MISMATCH + OS-FALSE + LC-FALSE; then MISMATCH alone; then, as a sensitivity, the errors with LC-PROVED and LC-FALSE taken out of n). The per-cluster interval is the headline.

- all: errors 0/10 = 0.0000 (exact 95% [0.0000, 0.3085], per unit); per cluster 0.0000 over m = 10 (95% [0.0000, 0.2589], all cluster scores 0); worst case (k+n_skip)/(n+n_skip) = 0.0000 (n_skip = 0); no event: one-sided 0.2589 per unit (rule of three 0.3000), 0.2589 per cluster
  - MISMATCH alone: 0/10 = 0.0000 (exact 95% [0.0000, 0.3085], per unit); per cluster 0.0000 over m = 10 (95% [0.0000, 0.2589], all cluster scores 0); worst case (k+n_skip)/(n+n_skip) = 0.0000 (n_skip = 0); no event: one-sided 0.2589 per unit (rule of three 0.3000), 0.2589 per cluster
  - without the LC rows (sensitivity): 0/6 = 0.0000 (exact 95% [0.0000, 0.4593], per unit); per cluster 0.0000 over m = 6 (95% [0.0000, 0.3930], all cluster scores 0); worst case (k+n_skip)/(n+n_skip) = 0.0000 (n_skip = 0); no event: one-sided 0.3930 per unit (rule of three 0.5000), 0.3930 per cluster (4 LC unit(s) removed from n)
- positivity: errors 0/2 = 0.0000 (exact 95% [0.0000, 0.8419], per unit); per cluster 0.0000 over m = 2 (95% [0.0000, 0.7764], all cluster scores 0); worst case (k+n_skip)/(n+n_skip) = 0.0000 (n_skip = 0); no event: one-sided 0.7764 per unit (rule of three 1.5000), 0.7764 per cluster
  - MISMATCH alone: 0/2 = 0.0000 (exact 95% [0.0000, 0.8419], per unit); per cluster 0.0000 over m = 2 (95% [0.0000, 0.7764], all cluster scores 0); worst case (k+n_skip)/(n+n_skip) = 0.0000 (n_skip = 0); no event: one-sided 0.7764 per unit (rule of three 1.5000), 0.7764 per cluster
  - without the LC rows (sensitivity): 0/2 = 0.0000 (exact 95% [0.0000, 0.8419], per unit); per cluster 0.0000 over m = 2 (95% [0.0000, 0.7764], all cluster scores 0); worst case (k+n_skip)/(n+n_skip) = 0.0000 (n_skip = 0); no event: one-sided 0.7764 per unit (rule of three 1.5000), 0.7764 per cluster (0 LC unit(s) removed from n)
- conservation: errors 0/2 = 0.0000 (exact 95% [0.0000, 0.8419], per unit); per cluster 0.0000 over m = 2 (95% [0.0000, 0.7764], all cluster scores 0); worst case (k+n_skip)/(n+n_skip) = 0.0000 (n_skip = 0); no event: one-sided 0.7764 per unit (rule of three 1.5000), 0.7764 per cluster
  - MISMATCH alone: 0/2 = 0.0000 (exact 95% [0.0000, 0.8419], per unit); per cluster 0.0000 over m = 2 (95% [0.0000, 0.7764], all cluster scores 0); worst case (k+n_skip)/(n+n_skip) = 0.0000 (n_skip = 0); no event: one-sided 0.7764 per unit (rule of three 1.5000), 0.7764 per cluster
  - without the LC rows (sensitivity): n = 0 (2 LC unit(s) removed from n)
- consistency: errors 0/2 = 0.0000 (exact 95% [0.0000, 0.8419], per unit); per cluster 0.0000 over m = 2 (95% [0.0000, 0.7764], all cluster scores 0); worst case (k+n_skip)/(n+n_skip) = 0.0000 (n_skip = 0); no event: one-sided 0.7764 per unit (rule of three 1.5000), 0.7764 per cluster
  - MISMATCH alone: 0/2 = 0.0000 (exact 95% [0.0000, 0.8419], per unit); per cluster 0.0000 over m = 2 (95% [0.0000, 0.7764], all cluster scores 0); worst case (k+n_skip)/(n+n_skip) = 0.0000 (n_skip = 0); no event: one-sided 0.7764 per unit (rule of three 1.5000), 0.7764 per cluster
  - without the LC rows (sensitivity): n = 0 (2 LC unit(s) removed from n)
- tvd_harten: errors 0/2 = 0.0000 (exact 95% [0.0000, 0.8419], per unit); per cluster 0.0000 over m = 2 (95% [0.0000, 0.7764], all cluster scores 0); worst case (k+n_skip)/(n+n_skip) = 0.0000 (n_skip = 0); no event: one-sided 0.7764 per unit (rule of three 1.5000), 0.7764 per cluster
  - MISMATCH alone: 0/2 = 0.0000 (exact 95% [0.0000, 0.8419], per unit); per cluster 0.0000 over m = 2 (95% [0.0000, 0.7764], all cluster scores 0); worst case (k+n_skip)/(n+n_skip) = 0.0000 (n_skip = 0); no event: one-sided 0.7764 per unit (rule of three 1.5000), 0.7764 per cluster
  - without the LC rows (sensitivity): 0/2 = 0.0000 (exact 95% [0.0000, 0.8419], per unit); per cluster 0.0000 over m = 2 (95% [0.0000, 0.7764], all cluster scores 0); worst case (k+n_skip)/(n+n_skip) = 0.0000 (n_skip = 0); no event: one-sided 0.7764 per unit (rule of three 1.5000), 0.7764 per cluster (0 LC unit(s) removed from n)
- refutation: errors 0/2 = 0.0000 (exact 95% [0.0000, 0.8419], per unit); per cluster 0.0000 over m = 2 (95% [0.0000, 0.7764], all cluster scores 0); worst case (k+n_skip)/(n+n_skip) = 0.0000 (n_skip = 0); no event: one-sided 0.7764 per unit (rule of three 1.5000), 0.7764 per cluster
  - MISMATCH alone: 0/2 = 0.0000 (exact 95% [0.0000, 0.8419], per unit); per cluster 0.0000 over m = 2 (95% [0.0000, 0.7764], all cluster scores 0); worst case (k+n_skip)/(n+n_skip) = 0.0000 (n_skip = 0); no event: one-sided 0.7764 per unit (rule of three 1.5000), 0.7764 per cluster
  - without the LC rows (sensitivity): 0/2 = 0.0000 (exact 95% [0.0000, 0.8419], per unit); per cluster 0.0000 over m = 2 (95% [0.0000, 0.7764], all cluster scores 0); worst case (k+n_skip)/(n+n_skip) = 0.0000 (n_skip = 0); no event: one-sided 0.7764 per unit (rule of three 1.5000), 0.7764 per cluster (0 LC unit(s) removed from n)
- lmp_claim: errors n = 0
  - MISMATCH alone: n = 0
  - without the LC rows (sensitivity): n = 0 (0 LC unit(s) removed from n)

LC share: LC-PROVED / scored = 4/10 = 0.4000; lc_share_over_third: **True**
LAM-CONVENTION split: LC-PROVED 4, LC-FALSE 0, LC-UNDECIDED route 0, LAM-CONVENTION (old record) 0
LC-FALSE witnesses: none; every LC-FALSE witness has lam <= 0: **None**

Normalizer misses (revision 9): escapes 0 (no normalizer rewrote the statement, outcome STRUCTURE_DIFFERS) | uncertified 0 (rewritten, F ↔ N(F) not proved, decided raw); rewritten 9 (N1 4, N2 5), certified 9


OVERSTRONG: OS-PROVED 0, OS-FALSE 0, OS-UNDECIDED route 0, OS-PROVED (read) 0, OS-FALSE (read) 0
Routes to the reads: STRUCTURE_DIFFERS 0, UNDECIDED 0, OS-UNDECIDED 0, LC-UNDECIDED 0

## Families (section 9)

Families: none (replicated [], new []); errors outside a family: 0; atom pending: 0; atom disputed: 0.


Errors by position in the writer run (descriptive): 1-5: 0/5, 6-10: 0/5


## Stop rules (section 12)

- FIRED: pilot with 0 errors (MISMATCH + OS-FALSE + LC-FALSE) among its scored units: report the bounds and stop the arm ({'n': 10, 'k': 0, 'one_sided_unit': 0.2588655508930523, 'rule_of_three': 0.3, 'm': 10, 'one_sided_cluster': 0.2588655508930523})
- not fired: more than half of the pilot's units get their label from (d) (incl. AMBIGUOUS): design failed (0 of 10 routed to or labelled by the reads)
- not fired: more than half of the pilot's units ELAB_FAIL or MISSING: redesign (0 of 10)
- not decided: pilot units count in the full run only if no text of PREREG-S changes after the pilot (not checked by this script)
- not fired: engine or model mismatch in a writer or referee manifest: that run FAILED ([])

## Units (section 14)

| run/id | key | stratum | cluster | label | source | route | direction | atoms | witness |
|---|---|---|---|---|---|---|---|---|---|
| s1/w01 | schemes/limiters/advection-minmod.json #2 | tvd_harten | cl56 | MATCH | (a) | - | - | -/- | - |
| s1/w02 | benchmark/outside ["lax-friedrichs-global-advection.json", {"claims": {"tvd_cfl": ["0", "2"]}}] #0 | refutation | cl59 | MATCH | (a) | - | - | -/- | - |
| s1/w03 | benchmark/scheme-claims ["../../schemes/limiters/advection-superbee.json", {}] #0 | tvd_harten | cl57 | MATCH | (a) | - | - | -/- | - |
| s1/w04 | schemes/broken-advection-lax-wendroff-monotone.json #0 | consistency | cl34 | LC-PROVED | (a) | - | - | -/- | {'lam': '0'}; {'lam': '-1/100'} |
| s1/w05 | schemes/limiters/burgers-muscl-minmod-rusanov.json #0 | consistency | cl35 | LC-PROVED | (a) | - | - | -/- | {'lam': '0'}; {'lam': '-1/100'} |
| s1/w06 | benchmark/scheme-claims ["specs/advection-upwind-update-form.json", {}] #2 | positivity | cl04 | MATCH | (a) | - | - | -/- | - |
| s1/w07 | benchmark/scheme-claims ["../../schemes/burgers-lax-friedrichs.json", {"claims": {"entropy_stability": {}}}] #0 | refutation | cl60 | MATCH | (a) | - | - | -/- | - |
| s1/w08 | schemes/broken-burgers-scaled-flux.json #1 | conservation | cl12 | LC-PROVED | (a) | - | - | -/- | {'lam': '0'}; {'lam': '-1/100'} |
| s1/w09 | benchmark/outside ["upwind-advection.json", {}] #1 | positivity | cl05 | MATCH | (a) | - | - | -/- | - |
| s1/w10 | schemes/broken-advection-lax-friedrichs-wide-cfl.json #1 | conservation | cl13 | LC-PROVED | (a) | - | - | -/- | {'lam': '0'}; {'lam': '-1/100'} |

Fresh and reference texts, witnesses, OVERSTRONG proofs and permutations: score.json `units`.
