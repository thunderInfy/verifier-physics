# Kinds whose statement excludes part of their class: the audit of amendment (a)

Amendment (a) of 2026-12-02 (section 11 of `benchmark/READING_POLICY_PREREG.md`): a kind whose statement excludes
part of the class it ranges over records the exclusion in the registry (`excludes` in `physverify/claimkinds.py`),
and `benchmark/run_later.py` (`exclusion_errors`, run by `--validate-specs`) refuses an entry of such a kind that
records `spec_cfl` `none` or the cfl relation `same`. Every other kind was audited; this is the audit.

What counts as an exclusion: the class the kind is about contains members for which the kind's VERIFIED does not
assert the property, so a sentence that does not carve them out says more than the kind (the first case: the order
barrier at integer nu, where the exact shift is a monotone linear scheme). What does not count: a hypothesis that
defines the class (a stated CFL range, c_j >= 0, positive data, smooth data), a case where the check answers
NOT_APPLICABLE, UNKNOWN or REFUSED instead of VERIFIED (it says less, never more), and a definedness condition
written into the kind's own quantifier. Searched in each kind's gloss and quantifier and in the docstring, statement
and detail strings of its deciding check(s): "except", "excluded", "not an integer", "degenerate", "nonzero",
"!= 0", strict bounds, "unless", "other than". Every nu, CFL or lam range we found is decided on the closed
interval [lo, hi], so no check drops an endpoint of a stated range.

Result: one kind with an exclusion, `godunov_order_barrier`. Line numbers are those of this commit.

| kind | exclusion | evidence file:line |
|---|---|---|
| `consistent` | none | physverify/claimkinds.py:47; physverify/schemes/checks.py:310 (`consistency`) |
| `conservative` | none | physverify/claimkinds.py:51; physverify/schemes/checks.py:244 (`conservation`) |
| `positive_under_cfl` | none (closed [lo, hi]) | physverify/claimkinds.py:55; physverify/schemes/checks.py:970 (`positivity`) |
| `entropy_stable_tadmor` | none | physverify/claimkinds.py:61; physverify/schemes/checks.py:504 (`entropy_stability`) |
| `selects_entropy_solution_semidiscrete` | none | physverify/claimkinds.py:68; physverify/schemes/claims.py:191; physverify/schemes/checks.py:1606 |
| `monotone_under_cfl` | none (lam > 0; lam = 0 is the identity step) | physverify/claimkinds.py:73; physverify/schemes/checks.py:1257 (`monotonicity`) |
| `selects_entropy_solution` | none (data in the CFL range is a hypothesis) | physverify/claimkinds.py:78; physverify/schemes/claims.py:62,198 |
| `consistent_order_p` | none | physverify/claimkinds.py:82; physverify/schemes/linear.py:94 (`truncation_order`); physverify/variational.py:545 |
| `exact_order_p` | none | physverify/claimkinds.py:89; physverify/variational.py:545 |
| `von_neumann_stable_under_cfl` | none (box [lo, hi] x [-1, 1]) | physverify/claimkinds.py:95; physverify/schemes/linear.py:250 |
| `stable_for_small_cfl` | none ((0, nu0] is the kind's statement) | physverify/claimkinds.py:100; physverify/schemes/linear.py:313 |
| `converges_order_p` | none (see the near misses) | physverify/claimkinds.py:104; physverify/schemes/claims.py:82-88,212 |
| `correct_shock_speed` | none (see the near misses) | physverify/claimkinds.py:112; physverify/schemes/claims.py:131,138-145,216 |
| `limit_is_weak_solution` | none | physverify/claimkinds.py:117; physverify/schemes/claims.py:126,224 |
| `tvd_under_cfl` | none | physverify/claimkinds.py:122; physverify/schemes/limiters.py:488 (`tvd_harten`); physverify/schemes/linear.py:512 |
| `local_max_principle_under_cfl` | none | physverify/claimkinds.py:127; physverify/schemes/linear.py:553; physverify/schemes/limiters.py:488 |
| `truncation_order_smooth_data` | none (extrema included) | physverify/claimkinds.py:133; physverify/schemes/limiters.py:873 |
| `converges_order_p_l1` | none (empirical, never VERIFIED) | physverify/claimkinds.py:139; physverify/schemes/convergence.py:293 |
| `converges_order_p_linf` | none (empirical, never VERIFIED) | physverify/claimkinds.py:145; physverify/schemes/convergence.py:293 |
| `hyperbolic` | none (the stated domain) | physverify/claimkinds.py:151; physverify/schemes/systems.py:118 |
| `positive_depth_under_cfl` | none: the class is positive data (quantifier); a domain with h = 0 allowed (wet/dry) gives NOT_APPLICABLE, never VERIFIED | physverify/claimkinds.py:157; physverify/schemes/claims.py:123; physverify/schemes/systems.py:826-837 |
| `positive_density_pressure_under_cfl` | none: the class is data with positive density and pressure (quantifier); one forward Euler step, not all time | physverify/claimkinds.py:161; physverify/schemes/euler_positivity.py:176 |
| `em_energy_nonincreasing_under_cfl` | none: all data, and the condition c*lam <= C does not depend on them. The kind fixes the energy H and the order [E, B] of the state | physverify/claimkinds.py:169; physverify/schemes/maxwell_energy.py:175 |
| `converges_to_riemann_solution` | none (empirical) | physverify/claimkinds.py:161; physverify/schemes/systems.py:486 |
| `stated_identity` | none: "with every denominator non-zero" is a definedness condition in the kind's own quantifier (no value exists there) | physverify/claimkinds.py:168; physverify/schemes/__init__.py:168; physverify/schemes/identity.py:310 |
| `ssp_preserves` | none (nu in [0, cfl]) | physverify/claimkinds.py:180; physverify/schemes/ssp.py:476,571,688 |
| `ssp_class_preserves` | none (c <= 0 gives UNKNOWN). Its single operator F is a different class from a downwinded one: amendment (c), not (a) | physverify/claimkinds.py:192; physverify/schemes/ssp_class.py:177 |
| `tvd_monotone_class` | none | physverify/claimkinds.py:201; physverify/schemes/harten_class.py:346 |
| `local_max_principle_monotone_class` | none | physverify/claimkinds.py:209; physverify/schemes/harten_class.py:351 |
| `tvd_limiter_class` | none (nu in [0, nu_max]) | physverify/claimkinds.py:217; physverify/schemes/harten_class.py:756 |
| `tvd_incremental_form` | none | physverify/claimkinds.py:228; physverify/schemes/incremental_form.py:458 |
| `max_principle_incremental_form` | none | physverify/claimkinds.py:239; physverify/schemes/incremental_form.py:463 |
| `positive_under_cfl_all_n` | none (REFUSED is no verdict) | physverify/claimkinds.py:257; physverify/all_n.py:207 |
| `local_max_principle_under_cfl_all_n` | none | physverify/claimkinds.py:265; physverify/all_n.py:207 |
| `tvd_under_cfl_all_n` | none | physverify/claimkinds.py:275; physverify/all_n.py:207 |
| `ssp_preserves_all_n` | none | physverify/claimkinds.py:284; physverify/all_n.py:207 |
| `tvd_monotone_class_exists` | none (a degenerate member is admitted, the opposite of an exclusion) | physverify/claimkinds.py:299; physverify/schemes/class_exists.py:27,282 |
| `local_max_principle_monotone_class_exists` | none (same) | physverify/claimkinds.py:307; physverify/schemes/class_exists.py:286 |
| `tvd_limiter_class_exists` | none | physverify/claimkinds.py:317; physverify/schemes/class_exists.py:290 |
| `ssp_class_preserves_exists` | none (the all-beta-0 member is admitted) | physverify/claimkinds.py:328; physverify/schemes/class_exists.py:221,294 |
| `godunov_order_barrier` | **every integer nu** (the exact shift is a monotone consistent linear scheme there): `excludes` | physverify/claimkinds.py:344-349,353; physverify/schemes/claims.py:351; physverify/schemes/class_theorems.py:10-11,143,167-171 |
| `conservation_class` | none | physverify/claimkinds.py:355; physverify/schemes/class_theorems.py:203 |
| `ssp_coefficient` | none (printed decimals: amendment (b)) | physverify/claimkinds.py:362; physverify/schemes/ssp_class.py:320 |
| `del_equations` | none | physverify/claimkinds.py:374; physverify/variational.py:887 |
| `discrete_momentum_conserved` | none | physverify/claimkinds.py:378; physverify/variational.py:887 |
| `update_conserves` | none | physverify/claimkinds.py:384; physverify/variational.py:887 |
| `update_conserves_order_p` | none | physverify/claimkinds.py:389; physverify/variational.py:545 |
| `reconstruction_order_p` | none (f' != 0 is the stated `regime` parameter) | physverify/claimkinds.py:399; physverify/reconstruction.py:20-21,537 |
| `cell_average_max_principle` | none (closed lam range) | physverify/claimkinds.py:407; physverify/cellaverage.py:12,224 |
| `eno_sign_property` | none | physverify/claimkinds.py:414; physverify/eno.py:15-16,297 |
| `eno_jump_ratio_at_most` | none (D != 0 is where the ratio is defined) | physverify/claimkinds.py:420; physverify/eno.py:17,297 |
| `limiter_keeps_average` | none | physverify/claimkinds.py:425; physverify/limiter.py:474 |
| `limiter_bounds` | none | physverify/claimkinds.py:431; physverify/limiter.py:474 |
| `limiter_accuracy` | none | physverify/claimkinds.py:438; physverify/limiter.py:474 |
| `conserved` | none | physverify/claimkinds.py:446; physverify/conserved.py:121 |
| `el_equations` | none | physverify/claimkinds.py:452; physverify/derivation.py:265 |
| `dim_mismatch` | none (non-degeneracy is a premise of a refutation) | physverify/claimkinds.py:458; physverify/obligations.py:66,72 |
| `law_vs_evidence` | none (out of regime is skipped, not narrowed) | physverify/claimkinds.py:463; physverify/obligations.py:78 |
| `orbit_excluded` | none (closed boxes) | physverify/claimkinds.py:468; physverify/obligations.py:95 |
| `trajectory_vs_evidence` | none | physverify/claimkinds.py:474; physverify/tools/enclosure.py:187 |

## Near misses, recorded and not exclusions

- `converges_order_p`: through Lax-Richtmyer, a VERIFIED covers the l2 / L1 order; "the L-infinity order is not
  covered" (physverify/schemes/claims.py:85). The gloss names no norm, so a max-norm sentence says more than that
  row proves. This is a question of the norm, not of members of the class; we flag it for the next review of the
  kind's statement.
- `correct_shock_speed`: the TVD row is "subsequence only" and "linear advection only today"
  (physverify/schemes/claims.py:141-145); both sufficient rows need the study's dt/dx in the certified CFL range.
  That weakens the claim; it carves no members out.
- Every scheme kind: a VERIFIED keeps the assumption "every denominator the spec writes is non-zero" when a
  denominator involves only lam or params (physverify/schemes/__init__.py:14-22,339; physverify/variational.py:523).
  For a range that starts at nu = 0 this drops lam = 0 from what VERIFIED covers. It is printed as an assumption,
  not silent; a denominator that vanishes at some states gives UNKNOWN or MALFORMED, not a narrowed VERIFIED.

The audit was done by reading, not by a test: `tests/test_soundness_amendments.py` checks that this table lists
every kind of the registry once, in its order, and that exactly the kinds whose row is not "none" carry `excludes`.
