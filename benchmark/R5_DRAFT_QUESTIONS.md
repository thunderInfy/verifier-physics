# Round 5: open questions on the s15 prereg text

ARTIFACT_PREREG.md s15 merges two drafts (stage A: claim language, writers, agreement, domain, predictions; stage B:
numerics, adapters, verdicts, controls, rates) without changing any rule. This file lists the places where the two
drafts disagree, or where a rule as written allows more than one reading. None is resolved here; each needs a
dated line in s15 before the stage it affects starts.

## Disagreements between the two drafts

1. **Positive control not reached.** 15.A6 CONTROL: "Not reached = reach failure, reported." 15.B5 POSITIVE adds:
   then the control is run once with a founder-written claim labelled 'control claim, not docs-derived', outside every
   rate. Is the extra run part of the stage A rule too, and does its outcome (reached and not CANDIDATE) fire the
   soundness STOP?
2. **What the control's STOP depends on.** Both drafts expect CANDIDATE from the non-autonomous order 1 < 3. Under
   R5-1 / 15.B1 the claim is compared with the order its time_dependence selects. If the resolved pyGIMLi o3 claim
   says 'autonomous' (with doc evidence), the comparison uses autonomous order 3, no CANDIDATE is due, and the
   STOP as written ("reached and not flagged") would fire on a correct checker. Does the STOP apply only when the
   resolved claim's time_dependence is non-autonomous or unstated?

## Ambiguous rules

3. **Order fill vs agreement resolution (R5-2, 15.A4, 15.B3 ORDER FILL).** Is the closed-list fill applied to each
   writer's file before matching and the agreement figure, or to the resolved claim after 15.A4? The two orders
   give different agreement figures and, when one writer states an order and the other leaves it null, possibly a
   different resolved order.
4. **Closed-list matching rule.** R4-(i) DATA matches a name as a whole token (case-insensitive; '-', '_' and space
   equivalent) on the code that runs. In round 5 the name comes from the claim's scheme field. Does the same
   token rule apply to the scheme string, and is a list name inside a longer scheme string a match?
5. **Conservative value for non-order fields (15.A4).** "The more conservative value wins" is defined for a value
   vs unstated and for two orders. For two different stated values (contract STATE vs INCREMENT; time_dependence
   autonomous vs non-autonomous; two method_class values) is the result unstated? method_class has no unstated
   value; what does an explicit_rk vs implicit disagreement resolve to, given that it decides the domain (15.A5)?
6. **Matching claims with function null (15.A4).** Claims are matched by (function, scheme). Are two claims with
   function null and the same scheme a match? (They are OUT OF DOMAIN, no_function_named, but they still enter the
   agreement figure's union.)
7. **Agreement-figure inputs.** Is "identical order" compared before or after the closed-list fill (see 3), and on
   the raw writer values or after R5-1 (unstated read as non-autonomous)?
8. **Strata (15.B6).** The strata are IN DOMAIN / OUT / NOT REACHED, but NOT REACHED (resolution, 15.B3) is a subset
   of in-domain claims. Is IN DOMAIN reported as reached-in-domain only, or are NOT REACHED claims counted in both?
9. **"Scorable" in P4.** Does an in-domain claim whose order comes only from the closed list count toward ">= 5
   in-domain scorable claims"? (R5-2 makes it scorable; it is counted separately.)
10. **P3 wording.** "names the order-3 SSP RK stepper with order 3": does an order filled from the closed list
    ('SSPRK33') satisfy it, or only an order the docs state?
11. **TABLEAU-MISMATCH source (15.B4, 15.B7 (1)).** The closed R4-(i) DATA list gives names and orders, not
    tableaux; no defining tableau is committed for any name, and some names ('midpoint method', 'rk4', 'SSPRK104')
    need one fixed. Which tableaux, committed where and when? And is the name taken from the claim's scheme field
    or from the tableau_source string?
12. **Two layers (15.B4).** CANDIDATE may come from "two layers contradicting each other". Does round 5 run layer 2
    (13.4), and on which claims?
13. **13.5 gate outcome (15.B5 GATE).** The gate is listed under "STOP rules" but its text gives only the expected
    outcome (same as the round-4 Step 0). Is any difference a STOP, as in AMENDMENT C's gate?
14. **Negative control without a docs claim (15.B5 NEGATIVE).** If no resolved docs claim names one of the round-4
    ACCEPTED maps, is that map dropped from the negative control, run with a team-written claim as in the positive
    control, or reported as not reached?
15. **Writer void, second time (15.A3).** A writer whose audit shows a path outside its folder is rerun once. If the
    rerun is also void, is that repo single-writer, or excluded?
16. **The repository list.** 15.A7 costs 2 x 19 clean-room sessions, so 19 repositories; neither draft lists them
    (round 4 had 8 with kept maps). Which 19, fixed by what rule and committed when?
17. **Where reach (15.0 (i)) is measured.** 15.0 says stage A measures (i), "name a function our checker can reach",
    but reach is decided by the stage B adapter's resolution (15.B3). Is stage A's figure the share of claims with
    a non-null function in a probed language, and reach proper a stage B number?
18. **Compiled spike (15.A5, P1).** "Compiled only if the compiled-language spike has certified something by then":
    by when (before writers start, or before adapters are frozen), and does certifying one map bring every
    compiled claim of that language into the domain or only that map's repo?
