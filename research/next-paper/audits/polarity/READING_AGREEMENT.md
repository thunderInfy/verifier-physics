# Reading-agreement scores and polarity (OPEN 36, the gap left by REPORT.md)

**Verdict: no cited agreement number is understated by a polarity form.** Every reader-pair disagreement behind
every agreement number that `papers/scheme-claims` cites was checked record by record. Three disagreements have a
polarity difference (i); all three are genuine disagreements (iii), where one reader states a negative claim the
other does not state at all. None is two equivalent forms of one claim (ii = 0 everywhere), so no number is
recomputed. `papers/sclit-2027/supp-domain.tex` cites no reading-agreement number.

- Commit audited: main `eaefdf49b1477077188e8d3e91c92b521e044eeb` (this branch's base). No paper, table, macro,
  score or readings file was changed.
- Script: `reading_scan.py` in this folder (stdlib; it imports the scorers' own modules, so run it with
  `uv run python research/next-paper/audits/polarity/reading_scan.py` from the repository root; ~10 s; two runs
  gave byte-identical output). It asserts, before it counts anything, that it reproduces each cited number from the
  committed records with the scorer's own code: 133/219 and both round-1 kappas, 167/208 and both round-2 kappas,
  each scorer's polarity-slot count, the three outside agreements, the four cross-family rows and the 36 bin
  disagreements.

## What is counted

Only disagreements: a polarity form can only make two readings that say the same thing count as different, so it
can move a number up, never down. For each cited number, over the pairs it counts as disagreements:

- **(i)** both readers give claims, and their polarities differ: a different number of negative claims, or, claim
  by claim in the scorer's own pairing, a different polarity. Layer-A readings: the `polarity` field. The
  named-claims format of outside sets 1-3: a component's `negated` flag.
- **(ii)** (i), and the two readings are the same claims up to the polarity change and what it compensates.
  Rule (`RULE_E`, in the script's docstring): same number of claims, and a one-to-one pairing in which each pair
  is equal, or differs only in `polarity` plus an order bound shifted to match, on an order property with
  integer orders (or one symbol with an integer offset): negative `at_least p` = positive `at_most p-1`, negative
  `at_most p` = positive `at_least p+1`. Two claims that differ in polarity and nothing else are B and ¬B, never
  equivalent. The schema has no other slot a polarity change can compensate: a strict or non-strict bound appears
  only inside free text (`other:` values, hypothesis tags, spec overrides), which polarity does not reach, and the
  quantifier slots carry no negation (`READING_POLICY.md` rule 1.2). The script's self-test checks the rule on
  four made-up pairs (both order pairs equivalent; B against ¬B, and negative `at_least 3` against positive
  `at_most 3`, not).
- **(iii)** (i) and not (ii).
- Disagreements where one reader gives claims and the other a reason code or nothing have no pair of polarities to
  compare; they are counted in the "no claim pair" column and are not (i).

A note on the scorers' per-slot counts. `compare.field_agrees` marks every slot, polarity included, as differing
when the readers have a different number of claims or one gives a reason code. So the polarity slot's count is
mostly not about polarity: round 1, 17 items in the polarity slot = 8 reason code against a form + 8 different claim
counts with no polarity difference + 1 (i); round 2, 7 = 1 + 6 + 0.

## Map: cited number -> script -> records, and the counts

| cited number (numbers.tex key) | value | producer (`paper_numbers.py`) -> scorer | records | disagreements | no claim pair | (i) | (ii) | (iii) |
|---|---|---|---|---|---|---|---|---|
| `policy.agree`, `policy.rate` (round 1, identical readings) | 133 of 219, 60.7% | `reading_policy` <- `benchmark/policy_dev/agreement.json` <- `compare.py` | `policy_dev/readings_a1.json`, `readings_a2.json`; bar = `S_minus_18` | 86 | 8 | 1 | 0 | 1 |
| `policy.kappa.property` | 0.914 | same | same | 18 | 8 | 1 | 0 | 1 |
| `policy.kappa.family` | 0.847 | same | same | 32 | 8 | 1 | 0 | 1 |
| `policy2.agreement`, `.smallest`, `.fewer` | 167 of 208 (80.3%) | `reading_policy_round2` <- `policy_dev/round2.json` <- `score_round2.py` (calls `compare.py`) | `readings_b1.json`, `readings_b2.json`; bar = `subsets.bar.ids` | 41 | 1 | 0 | 0 | 0 |
| `policy2.kappa.property` | 0.950 | same | same | 10 | 1 | 0 | 0 | 0 |
| `policy2.kappa.family` | 0.945 | same | same | 11 | 1 | 0 | 0 | 0 |
| `policy2.disagree`, `policy2.dis.*` (per slot; polarity is one of the "7 to 11") | 41; polarity slot 7 | same | same | 7 (polarity slot) | 1 | 0 | 0 | 0 |
| `policy2.secondary`, `.secondary.miss` | 258 of 280 claims; 229 | same (`secondary`: same layer-B entry, which carries `negated`) | same | 22 claims in 13 items | 0 | 0 | 0 | 0 |
| `heldout.agree.statable`, `.reason` | 22/24; 31/40 | `outside_heldout` <- `outside/heldout_verdicts.json` <- `outside/run_heldout.py::agreement` | `outside/heldout_readings.json`, `heldout_readings_a2.json`, `heldout_subset_a2.txt` | 2 items; 13 fields | all | 0 | 0 | 0 |
| `heldout.agree.kinds` | 4/4 | same | same | 0 | 0 | 0 | 0 | 0 |
| `v2.agree.statable`, `.reason` | 18/22; 27/33 | `outside_v2` <- `outside_v2/run_v2.py::agreement` | `outside_v2/readings.json`, `readings_a2.json`, `subset_a2.txt` | 4 items; 13 fields | all | 0 | 0 | 0 |
| `v2.agree.kinds.same` of `.both` | 0 of 4 | same | same | 4 | 0 | 2 | 0 | 2 |
| `v3.agree.statable`, `.reason`, `.disagreements`, `.policy` | 11/12; 21/22; 3; 2 | `outside_v3` <- `outside_v3/run_v3.py::agreement` | `outside_v3/readings.json`, `readings_a2.json`, `subset_a2.txt` | 1 item; 3 fields | all | 0 | 0 | 0 |
| `v3.agree.both` | 0 | same | same | 0 | 0 | 0 | 0 | 0 |
| `xfam.s3r1.same` of `.n` | 68 of 69 | `crossfamily_p2` <- `crossfamily/out/REPORT_STEP5.md` <- `report_step5.py` / `measures.py` (outcome in full / in part / none) | `crossfamily/out/set3/readings.json` vs `later_readings/readings_v3_r1.json`, both typed by the frozen layer B | 1 | 0 | 0 | 0 | 0 |
| `xfam.s3r2.same` | 69 of 69 | same | set 3 vs `readings_v3_r2.json` | 0 | 0 | 0 | 0 | 0 |
| `xfam.s4r1.same` | 82 of 82 | same | `out/set4/readings.json` vs `later_readings/readings_v4_r1.json` | 0 | 0 | 0 | 0 | 0 |
| `xfam.s4r2.same` | 81 of 82 | same | set 4 vs `readings_v4_r2.json` | 1 | 0 | 0 | 0 | 0 |
| `xfam.c2.agree`, `.cp.agree`, `.c.agree` | 11 of 15; 2 of 6; 9 of 9 | `crossfamily_p2` <- `crossfamily/c2/*.md` | two leads' CORRECT/WRONG verdicts on candidate misses: labels, no readings | 4 | 4 | 0 | 0 | 0 |
| `v4.bins.raw`, `.kappa`, `.raw5`, `.kappa5`, `.disagree*` | 0.859, 0.759; 36 | `outside_v4_result` <- `later_readings/COVERAGE_V4.md` | `later_readings/bins_v4_b1.json`, `bins_v4_b2.json`: two binners, the same 255 claims | 36 | 36 | 0 | 0 | 0 |
| `p2base.stated` of `.of` | 8 of 31 | `p2_baseline` <- `p2_baseline/eval/report.txt` (rate A, an outcome count) | not a comparison of two readings | 0 | 0 | 0 | 0 | 0 |

Notes on the rows.

- **xfam (a)** compares outcomes, not readings; a polarity form could move it only by changing how layer B types a
  claim (an existential negative claim can be left untyped). The two disagreements of the cited rows are
  `shu_am257_notes:08` (set 3 vs r1: one positive claim against two positive) and `chandrashekar_2019_dg_notes:03`
  (set 4 vs r2: five positive claims each side). No negative claim on either side, so not (i). Measure (b) is cited
  only by its n; its four pinned rows have no disagreement. The within-family pairs that the "lower" rule compares
  with (`xfam.sets.nd`; not printed) were scanned too: 9 disagreements over 6 pairs, (i) = 0.
- **xfam.c2** compares two verdict files of the team on candidate misses, not two readings; no polarity field.
- **v4.bins**: both binners bin the same claim (keyed by reader, id, claim index), so the two sides of a pair
  share one polarity.
- **p2base**: rate A counts sentences the baseline states at least in part; it compares no fields.
  `freeze_run.claim_diff` (which does diff `polarity`) feeds only `freeze/probe_adjudication.md`, which no paper
  cites. As REPORT.md said, the probe key has no negative claim (0 in `probe/probe.json`, 0 in
  `freeze/probe_readings.json`); the baseline's dev readings have one negative claim, and rate A does not read it.
- **sclit-2027**: `supp-domain.tex` cites `later_readings/empty_set_sweep.json` (a parameter sweep) and no reading
  agreement; `git grep` for agree/kappa/identical/reader under `papers/sclit-2027/` finds no other.
- `devrerun_six_table.tex` lists six fields of the development rerun (pipeline verdict against the expected value);
  it has no agreement number.

## Every (i) record

All three are (iii). No (ii) record exists, so nothing is recomputed.

1. **Round 1, `henrick_aslam_powers_2005_mapped:08`** (counts in `policy.agree` and both round-1 kappas).
   - a1: one claim, positive `convergence_rate`, `at_least r-1`, family `weno`, hypotheses `smooth_solution`. Its
     note: `Dropped: "do not satisfy this incomplete set of criteria" (the criteria are not given).`
   - a2: the same claim, plus a second: negative `coefficient_condition`, family `weno`, hypotheses
     `data_condition`.
   - Reading: a2 states the part a1 dropped (a denied condition on the weights). One reader has a claim the other
     has not; no polarity form makes two claims into one. Genuine.
2. **Outside set 2, `barsukow_uzh_notes:01`, fields `alone` and `with_hypotheses`** (the two count in
   `v2.agree.kinds.same` = 0 of 4).
   - Sentence: upwind is "a conditionally von-Neumann-stable first-order discretization ... with the stability
     condition Δt ≤ Δx/|c|".
   - A1: `von_neumann_stable_under_cfl` (same), `consistent_order_p` (same). Its narrowing: "read as von Neumann
     stability on nu in [0, 1] (not as the claim that it is unstable beyond)".
   - A2: the same two (consistency with relation `necessary`), plus `von_neumann_stable_under_cfl` on [0, 2],
     **negated**, relation `sufficient` ("not von Neumann stable on all of [0, 2] (only conditionally stable)").
   - Reading: the negated component is a third claim, that the scheme is unstable somewhere beyond the range, which
     A1 explicitly declined to read. Not the same claims; the readers disagree on whether "conditionally" asserts
     instability. The paper's own gloss ("they differ in the relation of a component ... and in extra
     components", `main.tex:2592-2593`) describes this pair. The other two v2 fields differ without a negation.

Outside the cited numbers, for completeness: the unpinned cross-family row set 3 vs set3_A2 (not in any paper) has
one (i), `shu_am257_notes:04`, cross-family reader one positive claim (untyped) against A2's two components, one
negated: different claims, (iii).

## Not covered

- Disagreements where one reader refuses (reason code, or no reading) and the other states a negative claim: no
  pair of polarities, so not (i) by the brief's definition; they are in the "no claim pair" column. A refusal
  could in principle be caused by a negative sentence, but that is a decision to read or not, not a polarity form.
- Agreements: an agreement that rests on a polarity form cannot understate a number, so agreeing pairs were not
  read (round 1 and 2 bars: every item with a negative claim on either side is listed by the script; round 2: all 4
  identical).
- Numbers not printed in the papers (the per-field agreements in `agreement_report.md`, the unpinned cross-family
  rows) beyond the completeness notes above.
