# C2 verdicts, CTO, written blind (I had not read the CEO's file) — 2026-12-11 (original file mtime 16:43:36Z)

Source: out/REPORT_STEP5.md on the STEP 3-5 run branch. Protocol: STEP 0 entry 20261211T110633Z.
Each verdict is either **correct** (the cross-family reading states the sentence, so the primary missed it) or
**wrong** (a translation error by the cross-family reader). All verdicts: checked by the team, no specialist.

## (c): the cross-family reader typed the item in full, the primary typed nothing

| id | set / typing | verdict | reason |
|---|---|---|---|
| shu1997_icase_notes:02 | 1, both | correct | Lemma 4.1: class RK (4.8), ssp/tvd, cfl_bound plus coefficient_condition α,β ≥ 0. This matches the sentence. The primary refused it as a class theorem, and the policy now has that class (cf. mfa_oslo_notes:20). |
| shu1997_icase_notes:03 | 1, both | correct | Lemma 4.2: same as :02, with c = min α/\|β\|. The L~ substitution is carried by an `other:` hypothesis and the scheme field. Nothing is dropped. |
| gottlieb_shu_1998_tvdrk:02 | 1, both | correct | Lemma 1.1, same content as icase:02. |
| gottlieb_shu_1998_tvdrk:03 | 1, both | correct | Lemma 1.2, same content as icase:03. |
| gottlieb_shu_tadmor_2001_ssp:02 | 1, both | correct | Lemma 2.1: the forward-Euler premise becomes premise:ssp (rule 3.4; its own restriction gets no tag), β ≥ 0 becomes coefficient_condition, and (2.10) becomes cfl_bound. |
| gottlieb_shu_tadmor_2001_ssp:03 | 1, both | correct | Lemma 2.2: cfl_bound, `other:` for the L~ substitution, premise:ssp. The sentence prints no sign condition, so leaving out coefficient_condition is right. |
| cockburn_shu_2001_rkdg_review:03 | 2, secondary | correct | Harten's lemma: class incremental_form_scheme, tvd (TVDM = TV of the means), premise:representable_as plus coefficient_condition (C, D ≥ 0, C+D ≤ 1). Quibble: `unstated:cfl` is redundant because C+D ≤ 1 is the step restriction. It only weakens the claim and does not change the kind. |
| osher_chakravarthy_1983_entropy:05 | 3, secondary | correct | Lemma 2.2: maximum_principle, bounds global, on the semi-discrete incremental class. It is identical to both same-family re-reads (v3 r1, r2). C, D ≥ 0 sit only in the scheme field, and all three readings leave them out in the same way. |
| shu_am257_notes:08 | 3, both | correct | Godunov's barrier: linear_scheme, order at_most 1, premise:monotone, with "(TVD)" as an alternative premise. It matches v3 r2 exactly and v3 r1 in substance. |

(c) tally: 9 correct, 0 wrong.

## (c'): the cross-family reader typed the item in part, the other reading typed nothing. Kept separate and never added to (c)

| id | set / vs | verdict | reason |
|---|---|---|---|
| gottlieb_shu_1998_tvdrk:05 | 1 / A1 | correct | Rule 1.10: "optimal ... with c = 1" gives two ssp_coefficient claims (optimal_in_class, value), with coefficient_condition from "If we require α, β ≥ 0". "unnamed" is right under 4.2 because no name is printed, even though the method is SSPRK(3,3). |
| gottlieb_shu_tadmor_2001_ssp:06 | 1 / A2 | correct, **policy gap** | Order m (at_least, T1 per 5.3), ssp with cfl_bound, and ssp_coefficient value c = 1 on the class (3.1)-(3.2). "Linear Runge–Kutta method" means order m holds only for linear L. The reading cannot carry this, because the policy sets `problem: ode` for families 1-4 unless a PDE is named, and it has no linear-L parameter. The reader followed the policy, so this is not a reader error. But the typed order claim is stronger than the sentence for nonlinear L. That should be recorded as a policy limitation. |
| gottlieb_shu_tadmor_2001_ssp:09 | 1 / A1 | correct | Same structure as tvdrk:05 (rule 1.10, two claims, unnamed, order 3). Quibble: premise:ssp is not printed in this sentence ("SSP" here is the property itself, rule 3.4). It is an extra hypothesis that weakens the claim and leaves the kind unchanged. |
| zhang_shu_2010_euler_positivity:08 | 1 / A1 | **wrong** | It reads "a simple linear scaling limiter" as class polynomial_limiter, scheme universal. That family is every single-cell limiter (scaling, bound-preserving, TVD/TVB, row 5), and most of them do not keep high order or positivity. The sentence and scheme field fix one limiter by its equations ((2.4)-(2.5), (2.10)-(2.11)), which is an instance under 4.2. It also drops the cell-average-in-G^ε condition on positivity (data universal). The typed limiter_accuracy claim overclaims. |
| chen_shu_2017_esdg:10 | 2 / A1 | **wrong** | The only typed part (limiter_keeps_average, from a `conservation` claim) is a hypothesis of the lemma ("such that Σ α_j ũ_j = ū", "without changing the average"), and the reading asserts it as a conclusion. The lemma's actual content, the convex-entropy inequality, is left as stated_formula. The "in part" credit therefore comes from turning a stipulation into a theorem. |
| chandrashekar_2019_dg_notes:03 | 4 / r2 (pinned row) | correct | Same reading as the same-family primary r1: class stability with cfl_bound and premise:ssp, plus four ssp_coefficient values (ssprk22, ssprk33, two unnamed by formula). r2 typed the α values as stated_formula, and that is the miss, since α is defined in the sentence as the SSP/CFL coefficient (Δt ≤ αΔt_FE). Quibble: the α claims lack premise:ssp, which rule 1.9 would put on every claim. The kind is unchanged. sense any_norm matches r2. |

(c') tally: 4 correct (1 with a policy gap), 2 wrong.

## Things to record, whatever the comparison shows
- ssp:06 shows a policy gap: "linear RK" order claims cannot carry linear L. Record it as a known limitation, not a fix inside this run.
- The quibbles (redundant unstated:cfl, extra or missing premise:ssp) change no kind. I did not count them as errors.
- The only pinned-row candidate (chandrashekar:03, (c')) is correct. The headline rows have 0 (c) and 1 correct (c').
