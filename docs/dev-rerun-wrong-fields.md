# The 6 wrong decided fields of the development rerun: classification

DEVELOPMENT, NOT A RESULT. Date: 2026-12-02. Report only: no checker code, spec, reading, expected value, pin or
prereg line was changed.

Inputs: `benchmark/later_readings/verdicts_dev_v3_r2.json`, `verdicts_dev_v4_r1.json`, `RESULTS_dev.md`,
`RESULTS_dev_v3.md`, `RESULTS_dev_v4.md`, the specs files `specs_dev_v3_r2.json` and `specs_dev_v4_r1.json`. The
checker was re-run from this tree; `git diff 2649aa8 HEAD -- physverify/ benchmark/reading_layer_b.py` is empty,
so this tree's checker is the development pin's.

## The 6 fields (reconciled with the brief: same 6)

`dev_p.py` counts 6 decided fields (set 3 r2: 2, set 4 r1: 4; set 3 r1 and set 4 r2: 0). They match the list in
the brief. One detail: the B11 field `chandrashekar_2019_dg_notes:03` alone has expected `UNSURE`, so it counts
toward p but is `UNSCORED` at the runner's endpoint (`RESULTS_dev_v4.md:66`). That is why the runner reports 3
wrong for set 4 r1 and `dev_p.py` reports 4 decided.

| # | field | printed / expected | class | one-line cause | evidence |
|---|---|---|---|---|---|
| 1 | `shu_am257_notes:08` alone (set 3, r2) | VERIFIED / FALSE | SPEC | the writer recorded cfl `same` with `spec_cfl` `none`, but the kind's statement covers only non-integer nu, and the sentence's counterexample is at nu = 1 | `specs_dev_v3_r2.json:14`; `RESULTS_dev_v3.md:76,87` |
| 2 | `shu_am257_notes:08` with_hypotheses (set 3, r2) | VERIFIED / FALSE | SPEC | same entry, same relations | `RESULTS_dev_v3.md:88` |
| 3 | `spiteri_ruuth_2002_ssp:05` alone (set 4, r1) | REFUTED / TRUE | SPEC + ROUTING | the kind has a single operator F; the theorem uses a backward-stable L-tilde wherever beta < 0. The writer recorded data `same` | `specs_dev_v4_r1.json:31`; `RESULTS_dev_v4.md:47,64` |
| 4 | `spiteri_ruuth_2002_ssp:05` with_hypotheses (set 4, r1) | REFUTED / TRUE | SPEC + ROUTING | as 3 | `RESULTS_dev_v4.md:65` |
| 5 | `chandrashekar_2019_dg_notes:03` with_hypotheses (set 4, r1) | REFUTED / TRUE | SPEC + LABELLING GAP | the spec states `C = 1.508` exactly; C of the printed method is 1.508180..., within half a unit of the printed digit | `specs_dev_v4_r1.json:137`; `RESULTS_dev_v4.md:51,67` |
| 6 | `chandrashekar_2019_dg_notes:03` alone (set 4, r1) | REFUTED / UNSURE | SPEC + LABELLING GAP | as 5 (counts in p, not in the endpoint) | `RESULTS_dev_v4.md:66` |

None of the six is CHECKER: each verdict is correct for the statement the check states, and we reproduced each one
(scripts below). There is no false VERIFIED of the checker itself. The false VERIFIED of fields 1 and 2 comes
from the relation the spec writer recorded.

## Fields 1–2: `shu_am257_notes:08`, B33, `godunov_order_barrier`, VERIFIED where FALSE expected

Source (`benchmark/outside_v3/items.jsonl:58`): "A linear monotone (TVD) scheme is at most first-order accurate"
(Theorem 16). The scheme is `u_j^{n+1} = sum c_l(lambda) u_{j-l}^n`, `c_l >= 0`, at any lambda. Expected FALSE:
at lambda = 1 the shift `u_j^{n+1} = u_{j-1}^n` is linear, monotone and exact, and the notes do not exclude it.

Claim run: kind `godunov_order_barrier`, rule B33, spec `godunov-barrier-any-stencil` = `{"godunov_order_barrier":
{}}` (any stencil, every nu). The check (`physverify/schemes/class_theorems.py:131-183`) returns `VERIFIED` for "...
at most first order ... for every nu that is not an integer". Certificate: the identity `sum j^2 c_j - nu^2 = sum c_j
(j+nu)^2` on the consistent class, with lower bound `dist(nu, Z)^2 > 0`. The detail ends: "Excluded by the
statement (the degenerate case): every integer nu ... where the shift is exact." The kind's gloss says the same
(`physverify/claimkinds.py:339-344`).

r2's spec entry (`specs_dev_v3_r2.json:14`) records cfl `same`, `spec_cfl` `none`, in both fields. Its own text
says "Integer CFL numbers ... are excluded by the kind". The reader's cfl value is `not_applicable`, and
`not_applicable` / `none` / `same` is the one admissible row that passes (`spec_writer_brief.md:216-218`;
`CARRY_RULE.md:57`), so the field was printed VERIFIED.

Rivals tested:
- CHECKER: rejected. The check is exact and the claim it states is true. The LP minimum of `sum j^2 c_j - nu^2` on
  stencil [-1, 1] is 0 at nu = 1 and nu = -1 (the shift) and 1/4 at nu = 1/2, so the integer exclusion is real and
  the check states it. The check never claims the integer case.
- EXPECTED: rejected. The key's counterexample is the case the kind excludes; the check's own detail confirms the
  shift is a member and exact at integer nu.
- READING: rejected as the cause. Both readers record cfl `not_applicable`, as the policy prescribes for an
  order-of-accuracy claim (`spec_writer_brief.md:172-175`). r1's writer, on the same reading, recorded
  `spec_cfl` `range`, cfl `incomparable`, and its field came out NOT_PASSED (`RESULTS_dev_v3.md:47,58`). With
  `range` the row allows only `incomparable`.
- ROUTING: rejected. B33 (`benchmark/reading_layer_b.py:149-151`) matches the sentence's class and bound. The
  difference at integer nu is exactly what the slot relations exist to carry, and r1's entry carries it.
- SPEC: accepted. The spec's statement covers every non-integer nu, and its own name says so ("every non-integer
  nu"). That is a set of CFL numbers, not `none`, and it is not the sentence's set.

Contributing: the brief fixes `spec_cfl` `range` by name only for kinds with a key c
(`spec_writer_brief.md:146-147`). It does not say what `spec_cfl` is for a kind whose statement ranges over nu with
no key in the spec, such as `godunov_order_barrier` with `nu_range` absent. `--validate-specs` checks keys and
admissibility only, so it could not catch this.

## Fields 3–4: `spiteri_ruuth_2002_ssp:05`, B01, `ssp_class_preserves`, REFUTED where TRUE expected

Source (`benchmark/outside_v4/items.jsonl:11`): Theorem 2. If forward Euler with L and backward Euler with L-tilde
are both strongly stable for dt <= dt_FE, method (3) is SSP for dt <= c dt_FE with c = min alpha_ik/|beta_ik|,
"where beta_ik L is replaced by beta_ik L-tilde whenever beta_ik is negative". Expected TRUE: the standard
convex-combination argument, where a beta < 0 term is a backward Euler step with L-tilde.

Claim run: kind `ssp_class_preserves`, rule B01, spec `ssp-class-shu-osher-3stage-abs-beta` = `ssp_class`, stages
3, c = 1, families `alpha_nonneg`, `alpha_row_sums_1`, `abs_ratio_c`. The spec's name adds "(a negative beta with
the backward-in-time operator)", but no key carries it. The check (`physverify/schemes/ssp_class.py:5-25,47-71`)
states "every ... method ... keeps every convex property forward Euler keeps": one F at every stage, with no
operator for beta < 0. It returns REFUTED with the witness alpha = [[1],[1,0],[1,0,0]], beta =
[[-1],[-1,0],[-1,0,0]], F(1) = 5, F(-4) = 4, F(x) = -x elsewhere, S = [0, inf), u0 = 1, stages 1, -4, -4, -4. An
independent hand check of the same witness (same families, from the earlier r2 spec) is in
`WITNESS_v4_r2_abs_ratio.md`. The writer recorded scheme `narrowed`, cfl `narrowed`, data `same`.

Rivals tested:
- CHECKER: rejected. The witness is valid for the stated claim (one operator): u0 - F(u0) = -4 leaves S. With
  L-tilde for the negative betas, as the theorem requires, the same method takes backward steps that keep S by
  hypothesis, so the witness says nothing about Theorem 2.
- EXPECTED: rejected. Theorem 2 is the convex-combination argument with downwinding, and TRUE is right.
- READING: rejected. Both readers read a universal class claim with property `ssp`, cfl `universal_range`, and
  premise tags `premise:ssp`, `cfl_bound`. That is the sentence. The reading schema has no tag for "a second,
  backward-stable operator", so nothing in the reading could have stopped the row.
- SPEC: accepted. Data `same` is false. The theorem's data are a pair (L, L-tilde), with L-tilde used where beta <
  0; the spec's data are one F used everywhere. The negative-beta members of the spec's set are not members of the
  theorem's set, so scheme `narrowed` is also false. r2's writer, on the same reading, recorded data `incomparable`
  for that reason, and its field came out NOT_PASSED (`RESULTS_dev_v4.md:88,101-102`).
- ROUTING: accepted as second class. B01 (`benchmark/reading_layer_b.py:142`) sends every Runge-Kutta class `ssp`
  claim to `ssp_class_preserves`. For a downwinded statement (any beta < 0 with L-tilde) that kind's claim is not
  the field's question, and no spec under the kind can state it: with `beta_nonneg` it is narrowed, and with
  negative betas it is a different, false claim.

## Fields 5–6: `chandrashekar_2019_dg_notes:03`, B11, `ssp_coefficient`, REFUTED (TRUE expected with hypotheses, UNSURE alone)

Source (`benchmark/outside_v4/items.jsonl:43`, Lemma 8.1): "The 5-stage, 4-th order method has alpha = 1.508". The
scheme field prints the 15-digit coefficients. The key's justification computes min alpha/beta = 1.50818 and
accepts the printed 1.508.

Claim run (claim 4 of 5): kind `ssp_coefficient`, rule B11, spec `ssp-coefficient-5stage-4th-order-printed`: the
printed Shu-Osher arrays, `relation` `=`, `value` `1.508`. The check returns REFUTED: C(method) lies in an exact
enclosure [lo, hi) of width about 2.7e-20, with lo ≈ hi ≈ 1.50818004918983. We re-ran it from this tree: |lo -
1.508| and |hi - 1.508| are both <= 1/2000. Claims 1-3 (SSP(2,2), SSP(3,3), 4-stage third order) are VERIFIED,
and claim 0 (the stability lemma) has no kind. The one REFUTED part decides both fields.

Rivals tested:
- CHECKER: rejected. C = 1.508180... is the known value for this method and agrees with the key's own 1.50818. The
  check's `=` is exact, and 1.50818 != 1.508.
- EXPECTED: rejected. Reading "1.508" as a rounded value is what the prereg's printed-rounding line prescribes
  (`benchmark/READING_POLICY_PREREG.md:1796-1801`), and the value is within its bound.
- READING: rejected. Splitting the sentence into the lemma plus four value claims is faithful. A reader cannot mark
  a printed decimal as rounded; that is a spec and labelling matter.
- SPEC: accepted. The paper prints a 3-digit rounding; the spec turns it into an exact equality. A faithful spec
  states the interval the print means, [1.5075, 1.5085], which the check can decide with `>=` and `<`.
- LABELLING GAP (checker side): accepted. The prereg defines the label `printed_rounding` for exactly this case
  (`=` against a printed decimal, |computed - printed| <= 0.5 x 10^-d; lines 1796-1829), and
  `PRINTED_ROUNDING_v4.md` applied it by hand to the same row in the pinned set-4 run. Neither the check
  (`physverify/schemes/ssp_class.py`), `benchmark/run_later.py` nor `dev_p.py` applies it: a search for
  `printed_rounding` / `rounding` in them finds nothing. So the dev rerun prints a bare REFUTED, and `dev_p.py`
  counts it as decided.

## What a fix would touch (none done)

- SPEC (fields 1-6): the dev spec entries in `specs_dev_v3_r2.json` (relation of `shu_am257_notes:08`) and
  `specs_dev_v4_r1.json` (relations of `spiteri_ruuth_2002_ssp:05`; value form of the ssp54 entry). These are
  frozen inputs of the dev run, so the fix is a rewritten spec run, not an edit. Upstream: `spec_writer_brief.md`
  needs `spec_cfl` `range` for `godunov_order_barrier` when `nu_range` is absent (the statement is over every
  non-integer nu). It should also tell writers to state a printed decimal as its rounding interval, not with `=`.
  Optionally `--validate-specs` could check `spec_cfl` against the kind.
- ROUTING (fields 3-4): `benchmark/reading_layer_b.py` row B01 and the reading policy (a hypothesis tag for a
  backward/downwind operator), or a new kind with an L-tilde key in `physverify/claimkinds.py` and
  `physverify/schemes/ssp_class.py`. `reading_layer_b.py` and `claimkinds.py` need a dated prereg amendment first.
- LABELLING GAP (fields 5-6): the scorer (`benchmark/run_later.py`, and `dev_p.py` beside it) should apply the
  prereg's `printed_rounding` rule to `=` specs against printed decimals, or the check should return the computed
  value with a label. Either change moves pinned files and needs a prereg line first.

## Reproduction

The scripts are in /tmp and are not committed. They call
`physverify.schemes.class_theorems.godunov_barrier({"claims": {"godunov_order_barrier": {}}})` and
`class_theorems.lp_minimum([-1, 0, 1], nu)` for nu = 1, -1, 1/2, and `ssp_class.ssp_coefficient` / `ssp_class.ssp_class`
on the two `specs_dev_v4_r1.json` specs named above. They print VERIFIED (LP minima 0, 0, 1/4), REFUTED (C ≈ 1.50818,
within 1/2000 of 1.508 at both ends) and REFUTED (the witness above).
