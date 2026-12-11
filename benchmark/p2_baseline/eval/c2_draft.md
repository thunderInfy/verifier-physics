# Paper 2 baseline, STEP 4: reading (b) candidates, DRAFT verdicts

**Drafted by a worker, to be checked by the team, no specialist.** This file is not the C2 team check (plan entry
`20261211T032608Z-paper2-nonmodel-baseline-plan.md`, C2, STEP 5). It decides nothing: the count of reader misses is
left to the team. Each verdict is one of correct / translation error / unclear, with one line of reason against
`benchmark/READING_POLICY.md` and the claim-kind registry `physverify/claimkinds.py`.

Candidates (from `eval/report.txt`, exposed ids excluded): every eval sentence the frozen baseline states in full or
in part that the primary reader stated none of. 6: set 1 two, set 2 none, set 3 two, set 4 two. All 6 are "in full"
for the baseline; none is "in part".

| set | id | baseline claim (layer-B kind; layer A) | primary reader | draft verdict | reason |
|---|---|---|---|---|---|
| 1 | gottlieb_shu_tadmor_2001_ssp:02 | `ssp_preserves`; scope instance, `runge_kutta`, instance_name `unnamed`, hypotheses cfl_bound, premise:ssp | none (scheme-class, time-stepping) | translation error | The subject "the Runge–Kutta method (2.9)" has free elements: the stage count m and the coefficients α, β, given by conditions, not values (policy 2.7 (b), (c)). So it is a class, and the class kind is `ssp_class_preserves`. The baseline read an instance with no coefficients, and `ssp_preserves` needs one fixed method. |
| 1 | gottlieb_shu_tadmor_2001_ssp:03 | `ssp_preserves`; as above | none (scheme-class, time-stepping) | translation error | Same scope error as :02. The claim also drops a premise and a proviso: the backward-in-time Euler step with L̃ must be strongly stable, and β L is replaced by β L̃ wherever β < 0. Both decide what the sentence states. |
| 3 | ranocha_etal_2020_rrk_entropy:03 | `conservative`; scope instance, `conservative_scheme`, `unnamed` | none (scheme-class, time-stepping, claim-kind-missing) | translation error | "Conservative" here is the paper's own term (scheme field, Sec. 1.2): η(u^{n+1}) = η(u^n) whenever ⟨η′(u), f⟩ = 0. The registry's `conservative` means flux form with the sum of u conserved (`conserves_of_telescoping`), a different property. The subject (relaxation applied to the RK method (1.5a)) also has free coefficients a_ij, b_i, so it is a class (2.7 (c)). |
| 3 | osher_chakravarthy_1983_entropy:06 | `stated_identity`; property stated_formula, relation equality | none (scheme-class, claim-kind-missing) | translation error | The sentence bounds the order of accuracy at nonsonic critical points ("at most first accurate"). It prints no identity. `stated_identity` checks that a printed formula satisfies its defining identity, so the kind does not fit the sentence. The scheme (2.8) has free C, D (2.7 (c)), so the subject is a class. |
| 4 | chandrashekar_2019_dg_notes:04 | `tvd_incremental_form`; scope class, `incremental_form_scheme`, hypotheses boundary_condition, unstated:cfl | none under `layer_b_v4_r1.json`. r1 wrote the same claim (class, incremental_form_scheme, tvd, sufficient), which that older typing left `class_kind_missing` | correct (kind); not a reader miss in substance | The kind is Harten's lemma with C, D ≥ 0 and C + D ≤ 1 built in, which is what the sentence says. Layer A leaves out the `coefficient_condition` tag for that condition, a field omission that does not change the kind. r1 stated the same claim, and the layer B that typed the baseline types r1's claim `tvd_incremental_form` (rule B35; TYPING-VERSION CHECK in report.txt). The "none" comes from the typing version, not from the reading. |
| 4 | tadmor_1983_numerical_viscosity:03 | `tvd_incremental_form`; scope class, `viscosity_form_scheme`, hypotheses coefficient_condition, unstated:cfl | none under `layer_b_v4_r1.json`. r1 wrote the same claim, which that older typing left `class_kind_missing` | correct (kind); not a reader miss in substance | The kind covers the viscosity form (C = (Q − ν)/2, D = (Q + ν)/2). The condition λ\|Δf/Δv\| ≤ Q ≤ 1 is exactly C, D ≥ 0 and C + D ≤ 1, so the claim states the sentence. The layer-A fields match r1's. As with the item above, the frozen layer B types r1's claim `tvd_incremental_form`. |

Draft tally, for the team to replace: translation error 4 (sets 1 and 3), correct 2 (set 4). Both correct items
are claims r1 also made. They count as reader misses only if the team keeps R4a's typed file
(`layer_b_v4_r1.json`) as the measure of what r1 stated. If r1 is typed by the same layer B as the baseline, the
set 4 count is 0. Under these drafts, sets 1-3 have no correct candidate, so `blind.unstated` would not be tightened.

Other in-full statements, listed for completeness: R6 is not met, so reading (a) cannot hold, and these need no
(a) check. barsukow_uzh_notes:06 (set 2): baseline in full `conservative`, primary in part `conservative`.
spiteri_ruuth_2002_ssp:04 and :05 (set 4): baseline in full `ssp_preserves` (instance), r1 in full
`ssp_class_preserves` (class). The outcomes agree but the kinds differ.
