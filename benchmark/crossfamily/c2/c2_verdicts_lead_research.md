# C2 verdicts (CEO): P2 cross-family candidates

- Date: 2026-12-11
- Checked by the team, no specialist.
- Written blind to the CTO's verdicts. I did not open the other checker's file or any message that carries his verdicts.
- Source: REPORT_STEP5 on the STEP 3-5 run branch (committed to main with the STEP 5 entry), "The candidates side by side". Policy: READING_POLICY.md on main.
- Verdict meanings:
  - CORRECT: the cross-family reader's reading (in full for (c), in part for (c')) states the sentence faithfully under the policy. Kind, direction and hypotheses are right, nothing is added and nothing material is dropped. For (c) this counts as a reader miss by the primary.
  - WRONG: a translation error by the cross-family reader. The reason names the element.

## Is the primary's "none" a policy-correct refusal?

- **Sets 1-3 (A1/A2):** every primary "none" here is an `unformalized` entry written in the old named-claims format. The reasons are `scheme-class`, `time-stepping`, `claim-kind-missing`, `not-checkable` and `system`.
  - Each was a correct refusal under the format the primary was given. Under the current policy none of these reasons stands. A class sentence is read as a class (rule 2.2, with `scheme-class` now `scope: class`), and the reader does not ask whether a claim can be checked.
  - So a CORRECT on these ids is a "miss" in the C2 bookkeeping, but its cause is the format and taxonomy the primary had, not a misreading of the sentence. The primaries' own notes state the class theorem correctly every time.
  - For osher:05 and am257:08, the current-policy re-reads r1 and r2 (Claude) give the same reading as the cross-family reader. That supports the view that the primary's "none" there comes from the format.
- **Set 4 (chandrashekar:03, primary r2):** this "none" is not a refusal. r2 reads the α values as `stated_formula` because the words "CFL coefficient" are not printed, and no kind exists for `stated_formula`.
  - I think that is the weaker choice. α is by definition the CFL (SSP) coefficient of the method, and the `ssp_coefficient` row is defined by what the statement is about. r1 also uses `ssp_coefficient`.
  - So the primary's "none" there is arguably a property-choice miss. The cross-family reading has its own error, though (below).

## (c): cross-family in full, primary none

| set | id | verdict | reason |
|---|---|---|---|
| 1 | shu1997_icase_notes:02 | CORRECT | "The Runge-Kutta method (4.8) is TVD under the CFL coefficient (4.7) … provided that α_ik ≥ 0, β_ik ≥ 0" gives a universal runge_kutta class (coefficients free), property `ssp` (family-2 subject + "TVD"), `cfl_bound` (numbered condition (4.7) is a time-step bound per the hypotheses field, rule 3.6) and `coefficient_condition`, direction sufficient. No `premise:ssp` is right: the forward-Euler premise is only in the hypotheses field (rule 3.2). Caveat: no separate `ssp_coefficient` claim for "c = min α/β". I read `value` as needing a number ("c stands in a stated relation to a number"), so it is not dropped content. |
| 1 | shu1997_icase_notes:03 | CORRECT | As :02, with c = min α/\|β\|. The hypotheses are `cfl_bound`, `coefficient_condition` ("α_ik ≥ 0") and `other:L is replaced by L~ for negative β_ik`, as printed. The same caveat on the formula c applies. |
| 1 | gottlieb_shu_1998_tvdrk:02 | CORRECT | The same Lemma (1.1) with the same reading as shu1997:02: TVD under numbered CFL coefficient (1.7), "provided α_ik ≥ 0, β_ik ≥ 0", sufficient. The FE premise is only in the fields, so it is rightly absent. |
| 1 | gottlieb_shu_1998_tvdrk:03 | CORRECT | The same as shu1997:03 (Lemma 1.2): `cfl_bound`, `coefficient_condition`, `other:` for the L̃ substitution, sufficient. |
| 1 | gottlieb_shu_tadmor_2001_ssp:02 | CORRECT | "If the forward Euler method … is strongly stable under the CFL restriction (2.4)" is `premise:ssp` (rule 3.4; (2.4) is inside the premise and gets no tag). "with β_ik ≥ 0" is `coefficient_condition`. "provided … Δt ≤ cΔt_FE" is `cfl_bound`. The property is `ssp` ("is SSP"), the class is universal and the direction sufficient. |
| 1 | gottlieb_shu_tadmor_2001_ssp:03 | CORRECT | Both Euler clauses are one `premise:ssp`. "under the CFL restriction (2.6), Δt ≤ cΔt_FE" is `cfl_bound`. "provided β_ik L is replaced by β_ik L̃" is `other:` as printed. No `coefficient_condition` is right because α_ik ≥ 0 appears only in the scheme field. |
| 2 | cockburn_shu_2001_rkdg_review:03 | CORRECT | Harten's lemma. The subject satisfies family 15 (incremental form, the first family that fits), with C and D "arbitrary non-linear functions" (free element, class universal). `premise:representable_as` ("can be written into the form"), `coefficient_condition` (C, D ≥ 0, C + D ≤ 1), property `tvd` ("TVDM"), sufficient. `unstated:cfl` is the mechanical rule 1.4/3.3 outcome since no time-step bound is printed; `time: explicit` follows from the printed forward-Euler update in the scheme field. |
| 3 | osher_chakravarthy_1983_entropy:05 | CORRECT | "Let max u_j(0) = M, min u_j(0) = m. Then … m ≤ u_j(t) ≤ M." "Let" defines symbols and states no condition. "Then" is not an opening marker, so there is no `context_hypotheses`. The reading is `maximum_principle` with bounds `global`, class of semi-discrete incremental schemes (C, D free in the scheme field), cfl not_applicable, direction none. C, D ≥ 0 is only in the fields (rule 3.2). Identical to re-reads r1 and r2. |
| 3 | shu_am257_notes:08 | CORRECT | "A linear monotone (TVD) scheme is at most first-order accurate": generic, so universal `linear_scheme`. `premise:monotone`, order_of_accuracy at_most 1, `unstated:smoothness`. Problem and dimension come from the scheme field's u_t + u_x = 0 (rule 2.4). The `unlisted` alternative with `premise:tvd` for the parenthetical is extra, but the policy allows it. It weakens nothing and is equivalent for linear schemes. r2 reads the same; r1 splits the claim into two. |

**Tally (c): 9 ids, CORRECT 9, WRONG 0, UNSURE 0.** All nine are reader misses only in the C2 bookkeeping sense. The cause is the primary's old format (`scheme-class` refusals), not a misreading.

## (c'): cross-family in part, primary none (own table, never added to (c))

| set | id | verdict | reason |
|---|---|---|---|
| 1 | gottlieb_shu_1998_tvdrk:05 | CORRECT | "the optimal third order TVD Runge-Kutta method … with a CFL coefficient c = 1": rule 1.10 gives two `ssp_coefficient` claims (`optimal_in_class`, `value`) with the same subject and hypotheses, which is what the reader wrote. "If we require α_ik ≥ 0 and β_ik ≥ 0" is `coefficient_condition`, the attribute "TVD" on a family-2 subject is `premise:ssp` (rule 1.2/4.3), and the direction is sufficient. The printed update makes it an instance. `unnamed` follows the letter of 4.2 because no name is printed, though the method is SSPRK(3,3). |
| 1 | gottlieb_shu_tadmor_2001_ssp:06 | WRONG | Dropped hypothesis: the sentence restricts the class to "an mth-order **linear** Runge–Kutta method" and prints the stages with a linear operator ("ΔtLu^(i−1)"). None of the three claims records it (an `other:` condition would; rule 3.1 says every stated condition is recorded). The omission is material: without linearity the mth-order claim and the "SSP with c = 1" claim are false in general (e.g. for m = 4 with nonlinear L). Scope class (m free), the T1/`unstated:smoothness` order claim, `cfl_bound` and the `value` claim are otherwise right. |
| 1 | gottlieb_shu_tadmor_2001_ssp:09 | CORRECT | "An optimal third-order SSP Runge–Kutta method (2.9) is given by … with a CFL coefficient c = 1": two claims under rule 1.10, the attribute "SSP" as `premise:ssp`, direction sufficient. The reader rightly leaves out β ≥ 0 because it belongs to the previous sentence (hypotheses field only, and the sentence has no opening marker). The same `unnamed`/ssprk33 remark as tvdrk:05 applies. |
| 1 | zhang_shu_2010_euler_positivity:08 | CORRECT | "a simple linear scaling limiter, which can be proven to maintain high order accuracy and positivity of density and pressure": generic subject, so universal `polynomial_limiter`. Two predicates: order_of_accuracy "high" with `unstated:smoothness`, and positivity. cfl is not_applicable for family 5, and no conditions are stated, so direction none. The descriptive words ("efficient and easy") are rightly dropped. Minor: `problem: unspecified` where "density and pressure" points at `euler`. The sentence never names the PDE (rule 2.4), so I do not count this as material. |
| 2 | chen_shu_2017_esdg:10 | CORRECT | Lemma 3.1: the main claim is a `stated_formula` inequality Σα_j U(ũ_j) ≤ Σα_j U(u_j). Its hypotheses: "α_j > 0 … Σα_j = 1, 0 ≤ θ_j ≤ 1" is `coefficient_condition`, "u_j ∈ Ω" is `data_condition`, "for any convex entropy function U" is `other:`, and the kept average is `premise:conservation`. Direction sufficient and data restricted are right. The extra `conservation` claim follows the 4.3 wording row "without changing the (cell) average" ("We modify these values without changing the average"). It is near-tautological because the same item imposes Σα_j ũ_j = ū, but the policy selects it, so I do not call it extra. |
| 4 | chandrashekar_2019_dg_notes:03 | WRONG | Wrong hypotheses and direction on claims 2-5: the item opens "If the forward Euler scheme is stable in some norm …", a condition placed before the first predicate. Under rule 1.9 it applies to every predicate that follows in the item, including "For the second and third order schemes, α = 1", "… has α = 2" and "… has α = 1.508". The reader records `premise:ssp` only on claim 1, giving the four α claims `hypotheses: []` and `direction: none` instead of `premise:ssp` and sufficient (r1 and r2 both apply it). Claim 1 (class, stability, `cfl_bound` + `premise:ssp`, sufficient) and the ssp_coefficient/value choice with ssprk22/ssprk33/unnamed for claims 2-5 are right. |

**Tally (c'): 6 ids, CORRECT 4, WRONG 2 (ssp:06 dropped "linear"; chandrashekar:03 rule 1.9 premise not carried), UNSURE 0.**

## Caveats that could flip a verdict (none rises to UNSURE)

1. **The four set-1 Lemma ids** (shu1997:02/03, tvdrk:02/03) flip to WRONG ("material content dropped") only if a printed formula for c ("c = min α/β") counts as an `ssp_coefficient` `value` claim. The 4.3 row says `value` = "c stands in a stated relation to a number", so I read it as not counting. The same reader did write `value` for "c = 1" in ssp:06/09, which is consistent with this reading.
2. **chen_shu_2017_esdg:10** flips to WRONG (extra claim) if a "such that Σα_j ũ_j = ū" constraint in the item should be read only as a condition and never also as a `conservation` claim. The 4.3 wording row points the other way.
3. **zhang_shu_2010_euler_positivity:08**: `problem: euler` versus `unspecified` depends on whether "density and pressure" names the PDE under rule 2.4. I count it as a field difference, not material.

## CEO review note (2026-12-11, after the draft, still blind to the CTO)
I checked the two WRONG verdicts against the report and READING_POLICY 1.9 myself.
- chandrashekar_2019_dg_notes:03 stays WRONG *under the policy*: "If [FE stable] then ..." is placed before the first predicate, so 1.9 puts it on every following predicate. The cross-family reader put it on claim 1 only. The alpha values themselves (1, 2, 1.508) are properties of the tableaux and true unconditionally, so this is a policy-attachment error and not a false statement of fact. Record it that way, so nobody reads it as "the reader got the numbers wrong".
- gottlieb_shu_tadmor_2001_ssp:06 stays WRONG: "linear" is load-bearing (mth order and c = 1 hold for linear L, not in general).
- Hinge 1 (c = min alpha/beta as a value claim) is the one I'd most like the CTO's independent reading on; the four set-1 Lemma ids turn on it.
