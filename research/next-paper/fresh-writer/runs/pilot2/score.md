# Score report: pilot2 (pilot)

score.py sha256 `5c674e2911e0b8c4e815db4fe248b12711ee3470fac0959289754e0443b3393f`. Inputs: see score.json `inputs`.

## Writer runs

| run | units | failed | engine | model | effort | codex | prompt sha256 | audit |
|---|---:|---|---|---|---|---|---|---|
| s2 | 10 | no | codex | gpt-6.3-astra | high | codex-cli 0.177.3 | c7ea7214b4f2b5c6 | Clean-room audit for w1457: 4 tool calls; 0 touch a path outside /work, 0 use the network, 0 use the sandbox's private /tmp. |

## Writer side (section 11)

Coverage: n = 9 scored of 10 staged; ELAB_FAIL 0, MISSING 0, writer run FAILED 0. n = 9; HARNESS_ERROR = 0 (outside n, not in n_skip).

Label counts: LC-PROVED 4, MATCH 5, POLE-ONLY 1

| set | n | m | MATCH | BINDER-ORDER | OS-PROVED | LC-PROVED | MISMATCH | OS-FALSE | LC-FALSE | n_skip | MISMATCH by direction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| all | 9 | 9 | 5 | 0 | 0 | 4 | 0 | 0 | 0 | 0 | - |
| positivity | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - |
| conservation | 2 | 2 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | - |
| consistency | 2 | 2 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 | - |
| tvd_harten | 2 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - |
| refutation | 2 | 2 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - |
| lmp_claim | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | - |

Rates (k = MISMATCH + OS-FALSE + LC-FALSE; then MISMATCH alone; then, as a sensitivity, the errors with LC-PROVED and LC-FALSE taken out of n). The per-cluster interval is the headline.

- all: errors 0/9 = 0.0000 (exact 95% [0.0000, 0.3363], per unit); per cluster 0.0000 over m = 9 (95% [0.0000, 0.2831], all cluster scores 0); worst case (k+n_skip)/(n+n_skip) = 0.0000 (n_skip = 0); no event: one-sided 0.2831 per unit (rule of three 0.3333), 0.2831 per cluster
  - MISMATCH alone: 0/9 = 0.0000 (exact 95% [0.0000, 0.3363], per unit); per cluster 0.0000 over m = 9 (95% [0.0000, 0.2831], all cluster scores 0); worst case (k+n_skip)/(n+n_skip) = 0.0000 (n_skip = 0); no event: one-sided 0.2831 per unit (rule of three 0.3333), 0.2831 per cluster
  - without the LC rows (sensitivity): 0/5 = 0.0000 (exact 95% [0.0000, 0.5218], per unit); per cluster 0.0000 over m = 5 (95% [0.0000, 0.4507], all cluster scores 0); worst case (k+n_skip)/(n+n_skip) = 0.0000 (n_skip = 0); no event: one-sided 0.4507 per unit (rule of three 0.6000), 0.4507 per cluster (4 LC unit(s) removed from n)
- positivity: errors 0/1 = 0.0000 (exact 95% [0.0000, 0.9750], per unit); per cluster 0.0000 over m = 1 (95% [0.0000, 0.9500], all cluster scores 0); worst case (k+n_skip)/(n+n_skip) = 0.0000 (n_skip = 0); no event: one-sided 0.9500 per unit (rule of three 3.0000), 0.9500 per cluster
  - MISMATCH alone: 0/1 = 0.0000 (exact 95% [0.0000, 0.9750], per unit); per cluster 0.0000 over m = 1 (95% [0.0000, 0.9500], all cluster scores 0); worst case (k+n_skip)/(n+n_skip) = 0.0000 (n_skip = 0); no event: one-sided 0.9500 per unit (rule of three 3.0000), 0.9500 per cluster
  - without the LC rows (sensitivity): 0/1 = 0.0000 (exact 95% [0.0000, 0.9750], per unit); per cluster 0.0000 over m = 1 (95% [0.0000, 0.9500], all cluster scores 0); worst case (k+n_skip)/(n+n_skip) = 0.0000 (n_skip = 0); no event: one-sided 0.9500 per unit (rule of three 3.0000), 0.9500 per cluster (0 LC unit(s) removed from n)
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

LC share: LC-PROVED / scored = 4/9 = 0.4444; lc_share_over_third: **True**
LAM-CONVENTION split: LC-PROVED 4, LC-FALSE 0, LC-UNDECIDED route 0, LC-PROVED (read) 0, LC-FALSE (read) 0, LAM-CONVENTION (old record) 0
LC-FALSE witnesses: none; every LC-FALSE witness has lam <= 0: **None**

Normalizer misses (revision 9): escapes 1 (no normalizer rewrote the statement, outcome STRUCTURE_DIFFERS) | uncertified 0 (rewritten, F ↔ N(F) not proved, decided raw); rewritten 8 (N1 4, N2 4), certified 8. Escapes: schemes/broken-burgers-roe-no-entropy-fix.json #7


OVERSTRONG: OS-PROVED 0, OS-FALSE 0, OS-UNDECIDED route 0, OS-PROVED (read) 0, OS-FALSE (read) 0
Routes to the reads: STRUCTURE_DIFFERS 1, UNDECIDED 1, OS-UNDECIDED 0, LC-UNDECIDED 0

## Families (section 9)

Families: none (replicated [], new []); errors outside a family: 0; atom pending: 0; atom disputed: 0.


Errors by position in the writer run (descriptive): 1-5: 0/5, 6-10: 0/4

## Referee side (section 10)

| bundle | rater | run | failed | engine | model | effort | brief |
|---|---|---|---|---|---|---|---|
| r453239 | codex | codex | no | codex | gpt-6.3-astra | high | 51198a78b072f996 |
| r453239 | claude | claude | no | claude | claude-opus-5-5 | high | 51198a78b072f996 |

### codex

Reviewed 10 units. Catches (mismatch on a MISMATCH unit): n = 0; unclear 0, missing 0.
- excluding unclear+missing (sensitivity): S - unclear - missing = 0: no rate (S minus 0 unclear or missing)
False alarms (mismatch on MATCH / BINDER-ORDER / OS-PROVED): 0/9 = 0.0000 (exact 95% [0.0000, 0.3363], per unit); per cluster 0.0000 over m = 9 (95% [0.0000, 0.2831], all cluster scores 0); no event: one-sided 0.2831 per unit (rule of three 0.3333), 0.2831 per cluster; unclear 0, missing 0. MATCH 0/5, BINDER-ORDER 0/0, OS-PROVED 0/0, LC-PROVED 0/4.
- excluding unclear+missing (sensitivity): 0/9 = 0.0000 (exact 95% [0.0000, 0.3363], per unit); per cluster 0.0000 over m = 9 (95% [0.0000, 0.2831], all cluster scores 0); no event: one-sided 0.2831 per unit (rule of three 0.3333), 0.2831 per cluster (S minus 0 unclear or missing)
- false alarms OS-PROVED: n = 0; unclear 0, missing 0
  - excluding unclear+missing (sensitivity): S - unclear - missing = 0: no rate (S minus 0 unclear or missing)
- false alarms LC-PROVED: 0/4 = 0.0000 (exact 95% [0.0000, 0.6024], per unit); per cluster 0.0000 over m = 4 (95% [0.0000, 0.5271], all cluster scores 0); no event: one-sided 0.5271 per unit (rule of three 0.7500), 0.5271 per cluster; unclear 0, missing 0
  - excluding unclear+missing (sensitivity): 0/4 = 0.0000 (exact 95% [0.0000, 0.6024], per unit); per cluster 0.0000 over m = 4 (95% [0.0000, 0.5271], all cluster scores 0); no event: one-sided 0.5271 per unit (rule of three 0.7500), 0.5271 per cluster (S minus 0 unclear or missing)
- unscored labels: benchmark/scheme-claims ["../../schemes/advection-lax-friedrichs.json", {}] #0 [POLE-ONLY]: mismatch

### claude

Reviewed 10 units. Catches (mismatch on a MISMATCH unit): n = 0; unclear 0, missing 0.
- excluding unclear+missing (sensitivity): S - unclear - missing = 0: no rate (S minus 0 unclear or missing)
False alarms (mismatch on MATCH / BINDER-ORDER / OS-PROVED): 0/9 = 0.0000 (exact 95% [0.0000, 0.3363], per unit); per cluster 0.0000 over m = 9 (95% [0.0000, 0.2831], all cluster scores 0); no event: one-sided 0.2831 per unit (rule of three 0.3333), 0.2831 per cluster; unclear 0, missing 0. MATCH 0/5, BINDER-ORDER 0/0, OS-PROVED 0/0, LC-PROVED 0/4.
- excluding unclear+missing (sensitivity): 0/9 = 0.0000 (exact 95% [0.0000, 0.3363], per unit); per cluster 0.0000 over m = 9 (95% [0.0000, 0.2831], all cluster scores 0); no event: one-sided 0.2831 per unit (rule of three 0.3333), 0.2831 per cluster (S minus 0 unclear or missing)
- false alarms OS-PROVED: n = 0; unclear 0, missing 0
  - excluding unclear+missing (sensitivity): S - unclear - missing = 0: no rate (S minus 0 unclear or missing)
- false alarms LC-PROVED: 0/4 = 0.0000 (exact 95% [0.0000, 0.6024], per unit); per cluster 0.0000 over m = 4 (95% [0.0000, 0.5271], all cluster scores 0); no event: one-sided 0.5271 per unit (rule of three 0.7500), 0.5271 per cluster; unclear 0, missing 0
  - excluding unclear+missing (sensitivity): 0/4 = 0.0000 (exact 95% [0.0000, 0.6024], per unit); per cluster 0.0000 over m = 4 (95% [0.0000, 0.5271], all cluster scores 0); no event: one-sided 0.5271 per unit (rule of three 0.7500), 0.5271 per cluster (S minus 0 unclear or missing)
- unscored labels: benchmark/scheme-claims ["../../schemes/advection-lax-friedrichs.json", {}] #0 [POLE-ONLY]: match

Agreement (mismatch vs the rest, 10 units both reviewed): raw 0.9000, kappa 0.0000; per cluster 9/10 = 0.9000 (exact 95% [0.5550, 0.9975], per unit); per cluster 0.9000 over m = 10 (95% [0.7000, 1.0000], cluster bootstrap, B = 10000, SEED_B, percentile (the 250th and 9751st of the sorted replicates)).

## Stop rules (section 12)

- FIRED: pilot with 0 errors (MISMATCH + OS-FALSE + LC-FALSE) among its scored units: report the bounds and stop the arm ({'n': 9, 'k': 0, 'one_sided_unit': 0.2831288355631135, 'rule_of_three': 0.3333333333333333, 'm': 9, 'one_sided_cluster': 0.2831288355631135})
- not fired: more than half of the pilot's units get their label from (d) (incl. AMBIGUOUS): design failed (2 of 10 routed to or labelled by the reads)
- not fired: more than half of the pilot's units ELAB_FAIL or MISSING: redesign (0 of 10)
- not decided: pilot units count in the full run only if no text of PREREG-S changes after the pilot (not checked by this script)
- not fired: engine or model mismatch in a writer or referee manifest: that run FAILED ([])

## Units (section 14)

| run/id | key | stratum | cluster | label | source | route | direction | atoms | witness |
|---|---|---|---|---|---|---|---|---|---|
| s2/w01 | schemes/limiters/broken-advection-superbee-monotone.json #2 | refutation | cl71 | MATCH | (d) | UNDECIDED | - | None/None | - |
| s2/w02 | benchmark/outside ["ssp-rk2-upwind-advection.json", {}] #0 | positivity | cl11 | MATCH | (a) | - | - | -/- | - |
| s2/w03 | schemes/broken-burgers-roe-no-entropy-fix.json #7 | refutation | cl65 | MATCH | (d) | STRUCTURE_DIFFERS | - | None/None | - |
| s2/w04 | schemes/limiters/advection-superbee.json #2 | tvd_harten | cl57 | MATCH | (a) | - | - | -/- | - |
| s2/w05 | schemes/ssp/advection-upwind-ssprk33.json #0 | consistency | cl39 | LC-PROVED | (a) | - | - | -/- | {'lam': '0'}; {'lam': '-1/100'} |
| s2/w06 | schemes/burgers-lax-friedrichs.json #1 | conservation | cl15 | LC-PROVED | (a) | - | - | -/- | {'lam': '0'}; {'lam': '-1/100'} |
| s2/w07 | benchmark/scheme-claims ["../../schemes/limiters/advection-minmod.json", {}] #1 | tvd_harten | cl56 | MATCH | (a) | - | - | -/- | - |
| s2/w08 | schemes/limiters/broken-advection-superbee-monotone.json #1 | conservation | cl20 | LC-PROVED | (a) | - | - | -/- | {'lam': '0'}; {'lam': '-1/100'} |
| s2/w09 | benchmark/scheme-claims ["../../schemes/advection-lax-friedrichs.json", {}] #0 | positivity | cl07 | POLE-ONLY | (a)+(b) | - | - | -/- | {'lam': '0'} |
| s2/w10 | schemes/burgers-roe-harten-fix.json #0 | consistency | cl41 | LC-PROVED | (a) | - | - | -/- | {'lam': '0'}; {'lam': '-1/100'} |

Fresh and reference texts, witnesses, OVERSTRONG proofs and permutations: score.json `units`.
