# Reading policy: evidence and layer-B table

**Layer-A readers: do not open this file.** It quotes earlier readings and names claim kinds.

This is the appendix of `benchmark/READING_POLICY.md`. Part 1 tabulates how the existing readings of the two
development sets handled the seven decisions the policy now fixes. Part 2 is the layer-B table.

## 1. How the v1 and v2 readings handled each decision

Data: reader A1 read all 271 items (v1 dev 99, v1 heldout 77, v2 95); reader A2 read 46 of them again (24 of v1
heldout, 22 of v2). Files: `outside/dev_readings.json`, `outside/heldout_readings.json`,
`outside/heldout_readings_a2.json`, `outside_v2/readings.json`, `outside_v2/readings_a2.json`. A reading was a spec
plus named claims with a relation (`same`, `necessary`, `sufficient`), or a list of reasons. Counts are ours, made
by script and by reading the entries; "inconsistent" means the same wording or the same item was handled in two
ways.

| # | decision | what the readings did | inconsistencies | count |
|---|---|---|---|---|
| 1 | quantifier, polarity | No field for either. All 45 items with a reading were narrowed and none recorded the quantifier over the narrowed parameter (`narrowed` field: 0 of 45). Negation appears as `negated` on 5 components; every "no scheme ..." / "cannot" sentence was `scheme-class`. | "Conditionally stable" read three ways: stable on the range and not beyond (`mfa_oslo_notes:04`; A2 on `barsukow_uzh_notes:01`), stable on the range only (A1 on `barsukow_uzh_notes:01`), stable for small CFL only (`barsukow_uzh_notes:12`). Existential wording: `chandrashekar_2013_kep_es:14` is `not-checkable` for A2 and `claim-kind-missing` for A1. | 3 |
| 2 | class or instance | 105 of 271 items have `scheme-class` as primary reason (111 anywhere). The 45 readings are all instances; at least 9 of them narrow a sentence that covers a class, every degree or any system, and the note names the member chosen (`kurganov_tadmor_2000_central:07`, `chen_shu_2017_esdg:09`, `barsukow_uzh_notes:13`, `guermond_popov_2016_invariant_domains:01`, `:02`, `:05`, `harten_1982_highres:01`, `:05`, `zhang_shu_2010_maxprinciple:06`). | On the 46 double-read items, A1 and A2 differ on class against instance or other reason in 6: `gottlieb_shu_1998_tvdrk:08`, `gottlieb_shu_tadmor_2001_ssp:06`, `zhang_shu_2010_euler_positivity:04`, `:09`, `barsukow_uzh_notes:13`, `cockburn_shu_2001_rkdg_review:01`. In `barsukow_uzh_notes:13` the instance reading was scored WRONG. | 6 |
| 3 | hypotheses | Two expected fields (`alone`, `with_hypotheses`) instead of a rule. v1: the bare sentence assumes nothing (4 dev readings take "no restriction" as the range [0, 2]). v2: the bare sentence includes the standing conditions of the field. | The two sets use opposite conventions. In v2 the audit (`outside_v2/STANDING.md`) found 38 items whose bare value used an unstated condition, 20 of them a condition printed at no allowed place; 13 expected values changed. A1 on `barsukow_uzh_notes:13` supplied "for small enough CFL". | 1 convention, 20 items |
| 4 | direction, iff | No field. 13 sentences say "if and only if" or "only if"; none has a reading. `relation` records how a kind bears on the sentence, not the sentence's own direction. | The same component got different relations from A1 and A2: `barsukow_uzh_notes:06` (`same` / `necessary`), `barsukow_uzh_notes:01`, order part (`same` / `necessary`). | 2 |
| 5 | orders and rates | Bare "p-th order" went to an at-least kind. "Only third order" was read as order 3 and not higher (`henrick_aslam_powers_2005_mapped:03`, `:08`). "Convergence" wording was read as truncation order in 6 items of that source. | At-least with relation `same` (A1, 4 items) against `necessary` (A2 on `barsukow_uzh_notes:01`; `harten_1982_highres:01`). `borges_costa_don_2006_wenoz:04`: "the same deficiency" is "not fifth order" for A1 and `not-checkable` for A2. | 3 |
| 6 | ties | No tie-break. 6 readings name an "other reading, not taken" in free text (`henrick_aslam_powers_2005_mapped:09`, `borges_costa_don_2006_wenoz:04`, `kurganov_tadmor_2000_central:07`, `chen_shu_2017_esdg:09`, `barsukow_uzh_notes:12`, `:13`); in 3 of them the reading not taken is the class. | Each choice was made case by case; no other reading was recorded in a form a script can use. | 6 |
| 7 | reason codes | One ordered list mixing reasons about the sentence (`not-checkable`, `illegible`) with reasons about the checker (`system`, `multi-d`, `time-stepping`, `reconstruction`). `not-checkable` is primary for 43 items and covers observations, comparisons and existential wording alike. | The primary reason differs between A1 and A2 in 15 of the 46 double-read items (8 of 24 in v1, 7 of 22 in v2). Five turn on `scheme-class` against a checker reason, seven on `not-checkable` against something else. | 15 of 46 |

What the table supports: decisions 2 and 7 are where readers disagreed most, and they are linked, because a class
sentence had three competing labels (`scheme-class`, a checker reason, or a narrowed instance). The policy removes
the competition: the class is recorded in layer A whatever the checker can do, the checker reasons are no longer
reasons, and the instance is at most a sub-check.

## 2. Layer-B table

The table in force is `ROWS` in `benchmark/reading_layer_b.py`, checked against `physverify/claimkinds.py` at sha256
`7ddf17b7a7abba3b438d3d339ede804d5445587b121c6a8c5defd9377692113a`. This copy is for reading;
`tests/test_reading_layer_b.py` checks that it lists the same rows. First match wins. Since amendment (c) of
2026-12-02 (section 11 of `benchmark/READING_POLICY_PREREG.md`), B01 does not route a claim whose item's source
sentence matches the pattern of that line (a second, backward or downwind, operator for negative coefficients:
`states_second_operator`); such a claim gets no kind. Before the rows: a claim with
`direction` `necessary` or `equivalent` gets no kind. A claim no row matches gets `class_kind_missing` (scope class)
or `claim-kind-missing` (scope instance). `polarity: negative` returns the kind with `negated: true`; for B34 (a
statement that the barrier fails) the negation is flipped. Since 2026-12-01 a claim with `quantifier.scheme:
existential` gets a kind only through a row with an existential form (B01, B02, B03, B32: the `_exists` kind when
positive, the universal kind negated when negative; B34: the barrier negated when positive); otherwise it is missing
with why `existential_scheme`, as before.

| row | scope | family | property | further conditions | kind | parameters copied |
|---|---|---|---|---|---|---|
| B01 | class | runge_kutta | `ssp` | - | `ssp_class_preserves` | stages from `class_params.stages` |
| B02 | class | conservative_scheme | `tvd` | `class_params.points` in {3} | `tvd_monotone_class` | - |
| B03 | class | limited_scheme | `tvd` | `class_params.limiter` in {flux}; `class_params.problem` in {linear_advection} | `tvd_limiter_class` | - |
| B32 | class | conservative_scheme | `maximum_principle` | `class_params.points` in {3}; `property_params.bounds` in {stencil} | `local_max_principle_monotone_class` | - |
| B33 | class | linear_scheme | `order_of_accuracy` | `class_params.problem` in {linear_advection}; `hypotheses` has premise:monotone; `property_params.order` in {1}; `property_params.bound` in {at_most} | `godunov_order_barrier` | - |
| B34 | class | linear_scheme | `order_of_accuracy` | `class_params.problem` in {linear_advection}; `hypotheses` has premise:monotone; `property_params.order` an integer >= 2, high or arbitrary; `property_params.bound` in {at_least} | `godunov_order_barrier` | - (negation flipped) |
| B35 | class | incremental_form_scheme, viscosity_form_scheme | `tvd` | - | `tvd_incremental_form` | - |
| B36 | class | incremental_form_scheme, viscosity_form_scheme | `maximum_principle` | `property_params.bounds` in {stencil, global} | `max_principle_incremental_form` | - |
| B04 | any | cell_average_scheme | `maximum_principle` | - | `cell_average_max_principle` | - |
| B05 | any | polynomial_limiter | `order_of_accuracy` | `property_params.bound` in {at_least} | `limiter_accuracy` | - |
| B06 | any | polynomial_limiter | `maximum_principle` | - | `limiter_bounds` | - |
| B07 | any | polynomial_limiter | `conservation` | - | `limiter_keeps_average` | - |
| B08 | any | eno | `sign_property` | - | `eno_sign_property` | - |
| B09 | instance | weno, eno | `order_of_accuracy` | `property_params.bound` in {at_least} | `reconstruction_order_p` | p from `property_params.order`; regime from `property_params.region` |
| B10 | instance | runge_kutta | `ssp` | - | `ssp_preserves` | method from `instance_name` |
| B11 | instance | runge_kutta | `ssp_coefficient` | `property_params.claim` in {value} | `ssp_coefficient` | method from `instance_name` |
| B12 | instance | any | `conservation` | - | `conservative` | - |
| B13 | instance | any | `consistency` | - | `consistent` | - |
| B14 | instance | any | `order_of_accuracy` | `property_params.bound` in {at_least}; `property_params.region` in {everywhere} | `truncation_order_smooth_data` | p from `property_params.order` |
| B15 | instance | any | `order_of_accuracy` | `property_params.bound` in {at_least} | `consistent_order_p` | p from `property_params.order` |
| B16 | instance | any | `convergence_rate` | `property_params.bound` in {at_least}; `property_params.norm` in {l1} | `converges_order_p_l1` | p from `property_params.order` |
| B17 | instance | any | `convergence_rate` | `property_params.bound` in {at_least}; `property_params.norm` in {linf} | `converges_order_p_linf` | p from `property_params.order` |
| B18 | instance | any | `convergence_rate` | `property_params.bound` in {at_least} | `converges_order_p` | p from `property_params.order` |
| B19 | instance | linear_scheme | `stability` | `property_params.sense` in {l2, unspecified}; `quantifier.cfl` in {universal_range} | `von_neumann_stable_under_cfl` | - |
| B20 | instance | linear_scheme | `stability` | `property_params.sense` in {l2, unspecified}; `quantifier.cfl` in {existential_bound} | `stable_for_small_cfl` | - |
| B21 | instance | any | `tvd` | `class_params.time` in {explicit}; `quantifier.cfl` in {universal_range} | `tvd_under_cfl` | - |
| B22 | instance | any | `maximum_principle` | `property_params.bounds` in {stencil}; `quantifier.cfl` in {universal_range} | `local_max_principle_under_cfl` | - |
| B23 | instance | any | `positivity` | `class_params.problem` in {shallow_water}; `quantifier.cfl` in {universal_range} | `positive_depth_under_cfl` | - |
| B24 | instance | linear_scheme | `positivity` | `quantifier.cfl` in {universal_range} | `positive_under_cfl` | - |
| B25 | instance | any | `monotone` | `quantifier.cfl` in {universal_range} | `monotone_under_cfl` | - |
| B26 | instance | any | `entropy_stability` | `class_params.time` in {semi_discrete} | `entropy_stable_tadmor` | - |
| B27 | instance | any | `limit_entropy_solution` | `class_params.time` in {semi_discrete} | `selects_entropy_solution_semidiscrete` | - |
| B28 | instance | any | `limit_entropy_solution` | - | `selects_entropy_solution` | - |
| B29 | instance | any | `limit_weak_solution` | - | `limit_is_weak_solution` | - |
| B30 | instance | any | `shock_speed` | - | `correct_shock_speed` | - |
| B31 | instance | any | `stated_formula` | `property_params.relation` in {equality}; `class_params.problem` in {scalar_conservation_law, linear_advection} | `stated_identity` | - |

Six rows are for class statements proper (B01 to B03; B32 to B34, added on 2026-12-01 for the class kinds of v4;
`conservation_class` has no row, as no tag says the data are periodic)
and five more take a class or an instance (B04 to B08).
Everything else in the registry is a kind about one scheme. So most class forms of layer A will come out as
`class_kind_missing`; that is the gap table, and it is the expected result, not a defect of the lookup.

Conventions of the table (not readings): bare "stable" on a `linear_scheme` is looked up as l2 stability (B19,
B20); `convergence_rate` on a WENO scheme is not sent to the reconstruction kind, which is about truncation order.
Kinds no row reaches are listed in the script's docstring.
