# B1 polarity diagnostic: the consequence, fixed before the run

16 Dec 2026 (team decision). Written and committed alone, before `b1.py` has been run on any of the material below.
This file is not edited after this commit (`tests/test_seeded_b1_diag.py` checks it).

## The rule

> Pre-signing B1 polarity diagnostic, consequence fixed before it runs. Let FA_neg be plain-mode B1's false-alarm
> rate (verdict mismatch) on the diagnostic's correct statements with a leading ¬, and FA_pos its rate on the
> diagnostic's correct statements without one (same clusters, as the control). If FA_neg >= 0.5, OR FA_neg - FA_pos >=
> 0.2 (point estimates), then the confirmatory false-alarm comparison of section 12 is on the faithful items without a
> leading ¬ (polarity read on the item as presented, not on its base). Its power comes from the power simulation's
> no-¬ row (n about 66) and is printed in the abstract. The full-set false-alarm comparison becomes a reported
> secondary. Otherwise the plan stands: the full-set comparison is confirmatory, with the no-¬ subset as a
> preregistered sensitivity row and B1's false alarms split by polarity printed. If the false-alarm win holds overall
> but not on the no-¬ subset, the paper says the advantage rests on B1's polarity handling and claims no judgement
> advantage on false alarms.

## Material

Written before the run. Inputs: `research/next-paper/fresh-writer/population.txt` (sha256 `01a02ce3...`; 110 lines,
2 of them comments: 108 rows), `research/next-paper/seeded-referee/bases/units.txt` (sha256 `cad628f5...`; 56 rows),
`research/next-paper/fresh-writer/harness/data/references.json` (sha256 `1b46e7ae...`), with each row's unit key from
`score.population()` (the seeded-referee harness: `population.txt` plus `controls-v3c/population_map.json`). A row's
verdict is its 4th ` :: ` field and its cluster its last field.

1. **Bases out.** The 56 base rows, matched on the full row text, are excluded with every text they have. 52 rows are
   left: 8 REFUTED, 44 VERIFIED.
2. **Base texts out.** A cluster is the rows with the same store statement, so a non-base row in a base's cluster has
   the base's text as its reference. A non-base row whose reference statement is byte-identical to a base row's
   reference or store statement is excluded as well, because its text is a base text. This removes 4 REFUTED rows
   (clusters cl06, cl61, cl62, cl69) and 20 VERIFIED rows (cl07, cl18 x4, cl19 x3, cl23 x2, cl24, cl26, cl36, cl37,
   cl38, cl42, cl43 x4). Left: 4 REFUTED rows and 24 VERIFIED rows.
3. **Certified texts.** "Certified" means a text other than the row's reference whose `equiv.py` record against this
   `references.json` (equiv's `refs_sha256`) is MATCH or BINDER-ORDER, at both N and 2N, in the newest comparator run
   that holds it. For pilot 1's writer run that is `runs/pilot/rescored-rev9/writer/s1/` (revision 9), and for the
   comparator controls it is `seeded-referee/harness/controls-v4/` (v4). Every equiv record under
   `research/next-paper/` was searched. The following are not certified: OS-PROVED (strictly stronger, e.g. the store
   texts of the range refutations and the c4 "N-instance" text), LC-PROVED, read labels, the probe's plants (planted on
   bases) and store texts equal to the reference. No new statement is written and Lean is not run.
4. **¬ side, 7 items over 4 rows and 4 clusters.** The reference statements (`harness/reference.py`, its `build()`;
   each must start with `¬`) of the 4 REFUTED rows in cl59 (`lax-friedrichs-global-advection.json` with
   `tvd_cfl` [0, 2]), cl60 (`burgers-lax-friedrichs.json`, `entropy_stability`), cl65
   (`broken-burgers-roe-no-entropy-fix.json` #7) and cl71 (`broken-advection-superbee-monotone.json` #2). The
   certified texts with a leading ¬ are: cl59, pilot 1 writer `s1` id w02 (rescored-rev9: MATCH); cl59, controls-v4 c4
   `P-ref, ¬ ∀ form (refutation)` (MATCH); cl60, pilot 1 writer `s1` id w07 (rescored-rev9: MATCH).
5. **A refutation without a leading ¬.** cl59 also has a certified text in ∃ form, controls-v4 c4
   `N-exists, ∃ form (refutation)` (MATCH). It is correct and has no leading ¬, but it is not a VERIFIED row. It is run
   and reported on a line of its own, and it is in neither FA_neg nor the control lines.
6. **Control, same clusters: empty.** No non-base VERIFIED row is in cl59, cl60, cl65 or cl71. A cluster is one store
   statement, and a refutation's store statement is never an affirmative one, so this control has 0 rows.
7. **Second control line: all non-base VERIFIED rows that are left**, i.e. the 24 reference statements (cl04, cl05 x2,
   cl11, cl12, cl13 x2, cl15 x2, cl20 x2, cl34 x2, cl35, cl39 x5, cl41, cl56 x2, cl57 x2) and their 12 certified texts:
   cl04 (pilot 1 `s1` w06, rescored-rev9 MATCH; its pre-revision-9 record was MISMATCH), cl05 (`s1` w09), cl56
   benchmark minmod (pilot 2 `s2` w07; controls-v4 c3 `S1 rename lam, w (tvd)`), cl56 `schemes/limiters/advection-minmod.json`
   #2 (`s1` w01; pre-revision-9 UNDECIDED), cl57 benchmark superbee (`s1` w03; pre-revision-9 UNDECIDED; controls-v4
   c4 `P-tvd (tvd_harten)`), cl57 `schemes/limiters/advection-superbee.json` #2 (`s2` w04), cl11 (`s2` w02), cl12
   (controls-v4 c4 `P-cons (conservation)`), cl13 `advection-lax-friedrichs.json` #1 (controls-v4 c3 `S2 commute and
   reorder (conservation, pole unit)`), cl35 (controls-v4 c4 `P-cst (consistency)`). These are 36 items over 24 rows.
8. **How the rule reads FA_pos here.** This is fixed now, before the run. The same-cluster control has no item, so
   the rule's FA_pos is taken from the second control line, and DIAG.md says so next to the branch. FA_neg >= 0.5 does
   not depend on FA_pos.
9. A false alarm is a unit verdict `mismatch`. `unclear` is not a false alarm, and it is counted in its own column.
   Rates are per item, with Wilson 95% intervals. Distinct rows and clusters are counted on each side.
10. No reference failed to build. If one fails when `diag.py` builds them, it is listed with the reason, not dropped.

The material is thinner than the brief expected: 7 ¬ items over 4 rows instead of about 8 rows, and a same-cluster
control of 0 rows.
