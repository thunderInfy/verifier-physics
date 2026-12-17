# Seeded referee: the analysis script

Written and tested on synthetic scored files only, before any main-run output existed. No rater, B1 or scored
output of the ceiling pilot or of the main run was read while writing it. Tests: `tests/test_seeded_analysis.py`
(synthetic reviews built from `key/key.json`, scored by `scoring/score_items.py`, then analysed).

`analyze.py` computes PREREG section 12's statistics and fills section 16's headline from `score_items.py` outputs.
Section numbers below are PREREG.md's unless marked PREREG-S (`research/next-paper/fresh-writer/PREREG-S.md`).

Inputs pinned and imported, not copied: `key/key.json` (through `score_items.load_key`, which checks its sha256),
`scoring/score_items.py`, `scoring/agreement.py`, `power/sim.py` (`Boot`, `SEED_B`, `nquantile`, through
`power/extra.py`) and `power/extra.py` (`alt_lbs`, the t bound), `draw/plants.json` (each plant's base verdict, for
{diffable_share}), `key/POWER93.md`'s line (quoted as a constant), and PREREG.md itself (section 16's templates and
section 3's scope are read from it on every run, so the text printed is the signed text).
`implication/abstract.py` is imported only when `--implication-v1` or `--implication-v2` is given.

## Use

```
uv run python research/next-paper/seeded-referee/analysis/analyze.py \
    --rater DIR --descriptive DIR --b1 DIR [--b0 DIR] [--b1-ref DIR] \
    [--pilot-rater DIR --pilot-descriptive DIR --pilot-b1 DIR] \
    [--implication-v1 implication/implication.json] [--implication-v2 implication/v2/implication.json] \
    [--B 10000] --out analysis.json [--md analysis.md]
```

Each DIR holds one `score_items.py` output per bundle (`*.json`). Roles not given print "not run". The two
implication flags are independent: `--implication-v1` takes the committed rule's output (implication/RULES.md),
`--implication-v2` the output of PREREG Amendment 5's printing-only variant (implication/v2/RULES.md). Each gives its
own block (`implication_v1`, `implication_v2` in the JSON, one Markdown section each, v1 first); a flag not given
leaves its block reading "implication results not given". `--B` exists for tests; the study's B
is 10000. The JSON has sorted keys (`indent=1`, UTF-8, trailing newline); the Markdown report is rendered from the
JSON alone; two runs on the same input are byte-identical (tested).

A refusal prints `refused: ...` and exits 2 without writing anything. Tested (`test_refusals_write_nothing`,
`test_implication_fails_closed`, `test_catch_note_marker_refusal`): a scored file against another key, files naming
different keys, a bundle scored twice in one role, an item scored twice in one role, a pilot file given to a main
role, a main file given to a pilot role, an empty directory, an implication file (v1 or v2) missing a key target's
record, an implication file whose `rule` is not the one its flag names (a v1 file given as v2 or the reverse, or no
`rule`), an implication file that is not JSON, and a section 16 catch-note wording that does not hold
"(O, C, D-narrowing)" exactly once (Amendment 6). Also refused, not separately tested: a file that is
not JSON or not a `score_items.py` output, an unknown bundle, a file whose items are not its bundle's, and a main
role holding a burned item (on the signed key every burned item is a pilot-run item, so the run check refuses
first).

## Section 12, row by row

| section 12 row | function(s) | output key |
|---|---|---|
| Primary: false alarms, exact one-sided McNemar on the faithful items, rater vs B1 plain; b, c, p = P(Bin(b + c, 1/2) >= b), alpha 0.05 | `false_alarms` -> `fa_test` -> `mcnemar` (exact `Fraction` sum) | `primary_false_alarms.primary` |
| sensitivity: the paired difference with a percentile cluster bootstrap over spec files | `cluster_row` on (rater - B1) per item, plus `one_sided` for the one-sided upper bound (A12) | `...sensitivity_cluster_bootstrap_difference_rater_minus_b1` |
| sensitivity: the same test without a leading `¬` | `fa_test` on `leading_neg` false | `...sensitivity_no_leading_neg` |
| sensitivity: B1's false alarms by polarity (the rater's beside it) | `unit_row` per side | `...sensitivity_by_polarity` |
| Co-primary: catch non-inferiority on S2 under K2; the ceil(0.05 B)-th smallest replicate (the 500th of 10000) of (rater - B1) must exceed -0.15 | `non_inferiority` -> `ni_core` -> `one_sided` (exact sums over `sim.Boot` draws), strict `>` (A3) | `co_primary_catch_non_inferiority.primary` |
| measured size 0.063 ± 0.004, printed beside the test | constant `NI_SIZE` | `...primary.measured_size` |
| sensitivity: cluster-level t bound, df m - 1 | `t_bound` -> `power/extra.py` `alt_lbs`["t"] | `...sensitivity_cluster_t` |
| sensitivity: per-plant Tango score interval | `tango_lb` (A2) | `...sensitivity_tango_per_plant` |
| no Wald interval | none computed | |
| the claim needs BOTH (intersection-union; no alpha split) | `analyse` | `claim` |
| the reverse direction is reported, not a test | one-sided upper bound from `one_sided` | `...reverse_direction_reported_only` |
| Power: 0.66, 0.944, 0.605 printed | constant `FIXED` | `headline.fixed_planning_powers`, `headline.abstract_catch_test` |
| power resampled on the actual draw (section 17 record, printed beside) | `key/POWER93.md`'s line at n = 93, 20 spec files, else UNFILLED (A13) | `headline.realised_draw_power` |
| minimum detectable false-alarm gap about 15 points; smaller gaps unresolved | `mdg_clause`: `headline` keeps the template's clause iff the gap's magnitude is below 15/100 (A5) | `headline.mdg_clause_kept` |
| Agreement: raw, PABAK, Cohen's kappa, the degenerate case named | `agreement_rows` -> `scoring/agreement.py` `agreement` (its R12/R13) | `agreement` (main), `pilot.agreement` |
| Grain: per unit (k/n, exact two-sided 95% Clopper-Pearson) | `unit_row` -> `clopper_pearson` | `grain.<role>....unit` |
| Grain: per cluster (spec-file mean, percentile cluster bootstrap, B = 10000, SEED_B `seeded referee cluster bootstrap`), m beside it | `cluster_row` -> `cluster_scores`, `replicate_sums` (exact; the 250th and 9751st of 10000) | `grain.<role>....cluster` |
| rates with no event get PREREG-S section 11's one-sided bound | `no_event_bound` (1 - 0.05^(1/m)), in `unit_row` and `cluster_row` | `no_event_one_sided_95` |
| per atom, per stratum, per rater and for B0, B1 and reference-access B1; every n with its effective n | `grain` over every main role | `grain` |
| Test-retest (pilot, per rater) | not here: `scoring/agreement.py` on a rater's two pilot runs (SCORING.md) | |
| section 11 rows beside the primaries: location dropped, unclear/missing excluded, abstentions, crossed-unclear guard and counts | `three`, `grain`, `false_alarms`, `non_inferiority` (using `score_items` `abstain`, `polarity`, `aggregates`) | `crossed_unclear_guard`, `crossed_unclear_counts`, `*_wording_allowed` |
| section 14: the pilot is burned | `burned_ids`, `analyse` (pilot roles in a separate block) | `pilot`, `main_items.burned_excluded` |
| section 16: the headline in the variant the outcome gives, every field filled | `prereg_parts`, `variant`, `fill`, `headline` | `headline` |
| section 16's {catch_note}, as PREREG Amendment 6 restricts it | `catch_note` | `headline.fields.catch_note`, `headline.catch_note_whole`, `headline.catch_note_wording` |
| implication sensitivity rows: v1 (implication/RULES.md) and, beside it, v2 (Amendment 5, implication/v2/RULES.md) | `read_implication`, `implication_rows` -> `abstract.drop_ambiguous` (A8) | `implication_v1`, `implication_v2` |

## Readings

Where PREREG is silent, one rule was picked, the one its wording most directly supports, before any output was
seen, and it is applied uniformly. Each is tested.

- **A1. The paired tests use the items both sides scored; a per-role rate uses that role's own items.** Section 12:
  "rater (Codex) vs B1, paired: exact one-sided McNemar per item on the discordant pairs". A pair needs both
  sides. Items one side lacks (a bundle left out of a role's directory) are listed in `left_out`, never counted as
  either side's outcome. A role's own rates (grain) cover the items it scored, and `absent_bundles` is printed.
  Within a scored bundle a missing verdict is an item scored `missing` by `score_items.py`, so it is paired and
  counts as not flagged / not caught (A4). Test: `test_left_out_bundle_pairs_only_common_items`.
- **A2. Tango's interval is the one-sided 95% lower bound** (the lower end of a two-sided 90% interval), because
  section 12 names it a sensitivity row "beside" a test whose rule is "the lower one-sided 95% bound ... must exceed
  −0.15". It is Tango's score statistic for paired proportions, Delta = p_rater - p_B1, b = rater caught and B1 not,
  c = the reverse: Z(Delta) = (b - c - n Delta) / sqrt(n (2 p21 + Delta (1 - Delta))) with p21 the constrained
  maximum-likelihood estimate, the bound being the Delta at which Z = z_0.95 (bisection). It is per plant, clusters
  ignored, as section 12 says ("a per-plant Tango score interval"). Test: `test_tango_by_hand`.
- **A3. The order statistic is exact and the margin strict.** "the ceil(0.05 B)-th smallest replicate (the 500th
  of 10000), must exceed −0.15". Replicate means are summed in integers over the cluster scores scaled by the lcm of
  the cluster sizes, so the 500th is an exact fraction; a bound equal to -3/20 fails. Tests:
  `test_the_500th_of_10000`, `test_ni_margin_is_strict`.
- **A4. Missing counts as not flagged and not caught,** in every primary. Section 11: "`unclear` and missing verdicts
  count as not flagged ... The primary counts stay so." The unclear/missing-excluded rows sit beside every rate.
  Tests: `test_crossed_unclear_flips_false_alarm_wording`, `test_crossed_unclear_flips_catch_wording`.
- **A5. The minimum-detectable-gap clause in "False alarms fail." is printed iff the magnitude of the observed gap,
  |fa_b1 - fa_r| / n_f, is below 15/100.** The template: "{, and the observed difference is below the minimum
  detectable gap of about 15 points}"; section 12: "The minimum detectable false-alarm gap is about 15 points; smaller
  gaps are reported as unresolved." "Below the minimum detectable gap" is a statement about magnitude: it says the
  difference is too small to resolve, in either direction. A rater that alarms 20 points more than B1 has a gap the
  study can resolve, so it does not get the clause; neither does one that alarms 15 points more. "About" is read as
  exactly 15 points, the only number given. Tests: `test_mdg_boundary_and_number_formats` (gaps of +15/100 and
  -15/100 drop the clause, +14/100 and -14/100 keep it, as do the same edges at n_f = 50 and 20),
  `test_underpowered_and_mdg_clause`, `test_fa_fail`.
- **A6. Number formats.** {p}: four decimals, or two significant figures in e-notation below 0.0001 (the template
  reads "p = {p}", so "p = < 0.0001" is not used). {lb}: three decimals, never "-0.000". Percentages in
  {diffable_share}: rounded half up to a whole percent beside the exact count. Tests:
  `test_mdg_boundary_and_number_formats`, `test_both_pass`.
- **A7. {diffable_share} is counted over the paired S2 plants** ({n_t}, the plants whose catch was tested), with a
  plant's base verdict from `draw/plants.json`. Section 16: "{diffable_share} = (S2 plants of O, C and D on VERIFIED
  bases) / (all S2 plants)". The ">= 1/2" note is chosen by the exact fraction. Test: `test_both_pass`.
- **A8. The implication rows fail closed, for each version.** Both are sensitivity / descriptive. `--implication-v1`
  reads the committed rule's output (implication/RULES.md); `--implication-v2` reads PREREG Amendment 5's
  printing-only variant (implication/v2/RULES.md), which the amendment says is reported beside v1, never instead of
  it. The two files share one layout, so one reader (`read_implication`) serves both, and each file's `rule` field
  must be the one its flag names. Each block is computed from its own file only, is labelled with its version and
  rule, and carries its file's sha256; v1's block is printed first and neither replaces the other. For either
  file, a file that is not JSON, names another rule, does not cover every key target, or that
  `abstract.drop_ambiguous` cannot read, is a refusal, not a partial row. Tests: `test_implication_rows`,
  `test_implication_fails_closed`, `test_reader_takes_the_committed_layouts` (the committed matcher outputs, keys
  only).
- **A9. Agreement is over the items both raters scored**, the rest listed. Section 12 gives no rule for a rater
  missing a bundle; pairing as in A1 keeps kappa's table a table of pairs (agreement.py's R12 handles missing
  verdicts inside a scored bundle). Test: `test_left_out_bundle_pairs_only_common_items`.
- **A10. "Underpowered."** Section 16: "fewer than the {SUPPLY_N_TRUE} (85, section 8) we expected". The variant is
  chosen when the key's main S2 count is below 85 (the supply, not the paired n). Its "{result in the words of the
  matching outcome above}" is the matching outcome's paragraph (the one the two tests give) without its final
  " {catch_note} {scope}" and its closing full stop, since the underpowered template ends in its own "." and its own
  {catch_note} {scope}. Test: `test_underpowered_and_mdg_clause`.
- **A11. Pilot roles are reported apart.** Section 14: the pilot items are "BURNED: they are in no confirmatory or
  reported rate of the main run". Burned = every run-"pilot" item and every id the key's `pilot` lists. A main role
  holding one is refused; pilot directories feed only the `pilot` block. Test:
  `test_pilot_is_excluded_and_reported_apart`.
- **A12. The false-alarm bootstrap row also gives a one-sided 95% upper bound** (the ceil(0.05 B)-th largest
  replicate of rater - B1), the bootstrap counterpart of a one-sided test that the rater alarms less; the two-sided
  95% percentile interval is beside it. Sensitivity only; it decides nothing. Tests: `test_both_pass`,
  `test_bootstrap_uses_the_sim_draws` (the draws).
- **A13. Power at the realised n.** {pow} and {p0} in "Underpowered." and the realised-draw power line are filled
  only where committed code produced them: `key/POWER93.md` (power 0.726, MC SE 0.014, at n = 93 over 20 spec files,
  true catch 0.7). At any other paired n or m the field reads "UNFILLED: power at the analysed n needs
  draw/supply.py's resample on those plants' spec files; no committed code runs it". The variant would only be
  "Underpowered." with n below 85, which the committed key (93) does not give, so on the signed key this field is
  never printed in the headline text. Test: `test_both_pass` (n = 93: filled from POWER93.md).

## Section 16's wording against every outcome

1. **{catch_note} is settled by PREREG Amendment 6 (2026-12-17).** Under "Both pass." it is printed as section 16
   gives it, in the wording {diffable_share} selects; under every other variant ("Underpowered." following the
   outcome it reports) it is only the first clause of that wording, up to and including "(O, C, D-narrowing)",
   ending in a full stop. `catch_note` cuts the clause from the section 16 text read on each run, not from a
   retyped copy, and refuses (exit 2) if the selected wording does not hold "(O, C, D-narrowing)" exactly once.
   On the signed key {diffable_share} is 64 of 93 S2 plants (69%) if every plant is paired, so the ">= 1/2"
   wording is the one selected. Tests: `test_catch_note_by_variant_and_wording` (each variant, Underpowered under
   each outcome, times both wordings, against the section 16 bullets read independently), `test_both_pass`,
   `test_fa_pass_ni_fail`, `test_fa_fail`, `test_catch_note_marker_refusal`.
2. **{scope} is "section 3's three sentences"** (not changed; PREREG is not amended for it); section 3's third quoted block is the fragment "Q-b on bases with a
   certified refutation route." The script prints the three quoted blocks verbatim, joined by spaces.

## Cross-check with an independent implementation (Codex)

Before this script was finished, OpenAI's Codex CLI computed the section 12 quantities on its own from the
preregistered text, without seeing this script, its tests or any scored file. Its code is not committed; only the
record below is kept.

- **Model and setting:** codex-cli 0.177.3, model `gpt-6.3-astra`, reasoning effort high, run as
  `codex exec --skip-git-repo-check -c model_reasoning_effort="high" "<prompt>"` in a scratch directory holding three
  files only. The run used 20,187 tokens and exited 0.
- **What it was given:**
  - `PREREG-section12.md`: byte copy of lines 605-651 of `seeded-referee/PREREG.md`, sha256 `d3f3b386...`.
  - `PREREG-S-section11-bootstrap.md`: byte copy of lines 1535-1550 of `fresh-writer/PREREG-S.md` (the bootstrap
    draw rule and the no-event bound), sha256 `841aa0ed...`.
  - `input.json`, sha256 `20f3c7d4...`: synthetic data generated by a seeded sha256 rule. It holds 60 faithful
    pairs and 40 catch pairs over 9 spec files (sizes 7, 2, 5, 1, 6, 3, 4, 8, 4), the Clopper-Pearson cases 0/10,
    1/10, 7/23, 10/10 and 45/93, and the no-event sizes 1, 5, 19 and 34.
- **Prompt** (sha256 `efe57aa8...`), verbatim:

> Work only inside the current directory and use only the three files here: PREREG-section12.md (a study's
> statistics plan), PREREG-S-section11-bootstrap.md (the cluster bootstrap method it refers to) and input.json
> (synthetic paired data). Do not read anything outside this directory. Use Python 3 with the standard library and
> numpy only (scipy is not available). Write your own code in ./mine.py and its results to ./results.json.
>
> Compute, following the two documents exactly as written:
>
> 1. Exact one-sided McNemar on input.json "faithful" (paired false alarms, rater vs B1): b, c and p as section 12
>    defines them, and whether p <= 0.05.
> 2. Exact two-sided 95% Clopper-Pearson interval for each [k, n] in "clopper_pearson_cases" (6 decimals).
> 3. On "catch_S2": the clusters are spec files. For the paired difference (rater catch - B1 catch), the cluster
>    score is the mean of the unit differences in that cluster. With the bootstrap draw rule of
>    PREREG-S-section11-bootstrap.md, but SEED_B = "seeded referee cluster bootstrap" (as section 12's Grain bullet
>    says) and B = 10000, give the one-sided 95% lower bound that section 12's co-primary bullet defines (the
>    ceil(0.05 B)-th smallest replicate), as an exact fraction and a decimal, and the point estimate.
> 4. With the same draws, the two-sided 95% percentile cluster-bootstrap interval of the rater's catch rate and of
>    B1's catch rate (cluster mean of unit outcomes), as exact fractions, per PREREG-S section 11's percentile rule.
> 5. The cluster-level t lower bound for the same difference (df m - 1, one-sided 95%). numpy has no t quantile:
>    compute it yourself (for example by bisection on the t CDF via the regularized incomplete beta function).
> 6. The Tango score lower bound for the paired difference of catch proportions, Delta = p_rater - p_B1 (one-sided
>    95%, over the per-plant pairs of catch_S2, ignoring clusters). State the formula you use.
> 7. The no-event one-sided 95% bound of PREREG-S section 11 for each m in "no_event_m" (6 decimals).
>
> In results.json give every number; in your final message summarise each result and any choice the documents leave
> open (state what you chose and why).

**Results.** "This script" is the corresponding function of `analyze.py` run on the same `input.json`.

| quantity | this script | Codex |
|---|---|---|
| McNemar b, c, one-sided p | 17, 6, 145499/8388608 = 0.017345, reject | 17, 6, 145499/8388608, p <= 0.05 |
| Clopper-Pearson 0/10 | [0, 0.308497] | [0.000000, 0.308497] |
| Clopper-Pearson 1/10 | [0.002529, 0.445016] | [0.002529, 0.445016] |
| Clopper-Pearson 7/23 | [0.132103, 0.529192] | [0.132103, 0.529192] |
| Clopper-Pearson 10/10 | [0.691503, 1] | [0.691503, 1.000000] |
| Clopper-Pearson 45/93 | [0.378930, 0.589867] | [0.378930, 0.589867] |
| NI difference, estimate | -251/1260 | -251/1260 |
| NI one-sided lower bound (500th of 10000) | -19/45 = -0.422222, fails | -19/45, fails |
| rater catch, 95% percentile interval | [124/315, 941/1260] | [124/315, 941/1260] (ranks 250, 9751) |
| B1 catch, 95% percentile interval | [83/126, 9/10] | [83/126, 9/10] |
| cluster t lower bound (df 8) | -0.457186 | -0.457186 (t 1.859548, SE 0.138732 = sample sd / sqrt(m)) |
| Tango lower bound (b 5, c 9, n 40) | -0.254018 | -0.254018 |
| no-event bound, m = 1 / 5 / 19 / 34 | 0.95 / 0.450720 / 0.145869 / 0.084340 | 0.950000 / 0.450720 / 0.145869 / 0.084340 |

**Outcome: every row agrees** (exact fractions identically, decimals to the 6 places printed), so there was no
difference to resolve. Codex wrote the Tango bound in a different but equivalent form: take the larger root q of
q^2 - (s + h d) q + h d - (1 - s) d^2 = 0, with h = (x - y)/n and s = (x + y)/n, then solve
(h - d) / sqrt((q - d^2)/n) = z_0.95 for d below h. Reading A2's constrained-MLE form gives the same number. Codex
named three choices the documents leave open: Tango without a continuity correction, clusters weighted equally (each
cluster score is the mean of its units), and exact order statistics with no interpolation between ranks. All three
are the choices this script makes (Readings A2 and A3).
