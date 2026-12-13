# P1 lift options: the facts that decide each lift's cost and effect

2026-12-13, read-only, from main `cda60e70`. P1 = `papers/workshop-exact-checker` (frozen at `9118095f`, `FROZEN`).
Table 3 = `p1.assure.*` in `papers/workshop-exact-checker/numbers.tex:238-248`, computed by
`papers/scheme-claims/paper_numbers.py:5283` as `tools/sign_cover.py` `level_rows(PAPER_STORE)` (store
`papers/scheme-claims/lean_measured_b2cafbe.json`). Line numbers below are at `cda60e70`; `sign_cover.level` is at
`tools/sign_cover.py:2189`, `lifted` at `:2245`, `level_rows` at `:2267` (the brief's 1848-1909 is now the
tvd_harten section).

Labels: **computed** = printed by a script run on this commit (scripts in "Method"); **read** = read from a file;
**judged** = my reading, not checked by running anything.

Table 3 today (computed, matches numbers.tex): whole domain 12, whole statement 91, per cell 7, exact Python 51,
refutation replayed 54, refutation not replayed 24, coefficients 0, empirical 27, UNKNOWN 12; total 278, 107 units.

## Summary

| lift | verdicts moved (from -> to) | files touched | re-pin needed | evidence for effort |
|---|---|---|---|---|
| 1. LF positivity closed range; nu = 0 elsewhere | 0 (all 11 already "whole statement") [computed]. Only prose changes. | Option B (recommended): `tools/sign_cover.py` (new standalone closed-range theorems + results file), P1 main.tex:358-361, supplement D:263-289, `tests/test_workshop_exact_checker_numbers.py:240,258-268`. Option A: `physverify/schemes/lean_cert.py:162-174` + `lean_planner.py:97-117` | B: P1 text re-freeze only, no number key moves. A: moves the Lean key (`physverify/schemes` is in KEY_PATHS) and the 11+6 statement texts, so a measured Lean run and a new store; P1's pin store no longer has those labels | positivity theorems in the pin: 11, median 4.1 s, max 7.7 s (8-CPU lean-build) [computed]. The proof already works over nu (below) |
| 2. per cell -> whole domain (7) | 7: per cell 7 -> 0, whole domain 12 -> 19 [computed: every one of the 7 has an accepted whole-domain Lean record for the pinned store's own text] | `tools/sign_cover.py` `lifted`/`level_rows` (read HARTEN_RESULTS, DEPTH_RESULTS), level definition text `:2304-2311`; regenerate ASSURANCE.md, ASSURANCE_PIN.md, assurance_by_kind.tex, scheme-claims numbers.tex `p1.assure.*`; P1 + supplement prose (supp. D:249-257, 295-298) | P1 re-freeze (two number keys move: `p1.assure.wholedomain`, `p1.assure.percell`). No Lean key move (`tools/` is not in KEY_PATHS), no store change, no new Lean run | 0 Lean runs. Records: minmod 2309 s, superbee 1759 s, LF global 7.3 s, depth d0 33.2 s, d1 33.0 s, d2 3172 s (4-CPU worker VM) [read]. Caveat: superbee `tvd_under_cfl` (2) would need Harten's lemma (see below) |
| 3. "not replayed" -> "Lean replays it" (24) | up to 24: cexpython 24 -> 0, cexlean 54 -> 78 | new refutation writers in `physverify/schemes/lean_cert.py` (`refutation_obligations` :433, `REF_SCOPE` :424), `lean_planner.refutation_proof` :645, `physverify/variational.py` order replay | Yes: KEY_PATHS move, new statement texts, a measured Lean run, new PAPER_STORE (all `p1.lean.*` keys recomputed) | 0 of the 24 have a writer today [computed: none of their deciding checks is in REF_SCOPE]. 8 deciding checks, each a new statement shape = new misformalization surface. Existing replays: 31, median 4.1 s, max 48 s [computed] |
| 4. "not checked the domains of the other kinds" | 0 | supplement main.tex:291-294; test `tests/test_workshop_exact_checker_numbers.py:263` | P1 re-freeze for text only; no number key | the census exists and matches the pin's counts (30, 26, 2, 5) [read + computed] |
| 5. depth by induction over n (w1355) | 0 alone. With lift 2, removes the depth verdicts' "induction over n not in Lean" caveat | one sentence in supplement (and the level text) if only cited; wiring = w1355's 6-step plan | not if cited as a standalone file on a branch/main; yes for sign_cover wiring (new texts, Rusanov ~3000 s rerun) | proven, axioms propext/Classical.choice/Quot.sound only; closed files d0 48.9 s, d1 43.1 s, d2 2559 s [read] |

## 1. Lax-Friedrichs positivity on the closed range nu in [-1, 1]; nu = 0 for the others

**Verdicts (computed, and pinned by `tests/test_workshop_exact_checker_numbers.py:216-268`).** 11 positivity/TVD
verdicts at "Lean, whole statement" on 10 units: 8 `positive_under_cfl` + 3 `tvd_under_cfl`. 3 claim
nu in [-1, 1] (Lax-Friedrichs positivity: `schemes/advection-lax-friedrichs.json` a = 1, its scheme-claims copy,
and `benchmark/scheme-claims/specs/advection-lax-friedrichs-update-form.json` a = -1/2); 8 claim [0, nu_max] and omit
only nu = 0; 4 (on 3 units) divide by lam. **No lift here moves a Table-3 count**: they are all already at "Lean,
whole statement". What moves is the domain sentence in P1 (main.tex:358-361) and supplement D (:278-289).

**Writer (read).** `physverify/schemes/lean_cert.py:162-174` `positivity_statement`:
`∀ lam : ℝ, 0 < lam → lo ≤ (a * lam) → (a * lam) ≤ hi → NonnegComb (fun w => H)`, H the update as printed (lam
inside, LF's flux has `/(2*lam)`). TVD head: `lean_cert._tvd_head` :312-317, same shape.

**What the proof needs (read, `physverify/schemes/lean_planner.py:91-117`).** The proof already writes each
coefficient as a polynomial in nu (`checks.linear_coefficients`), proves each `0 ≤ c_k(nu)` from `hlo`, `hhi` alone
(the hint `mul_nonneg (sub_nonneg.2 hlo) (sub_nonneg.2 hhi)`), and uses `hlam` only once: `have := hlam.ne'` before
`ring`, for the identity `H(lam) w = Σ c_k(a*lam) w_k` (needed where H divides by lam). So the sign of lam is never
used for the signs; only `lam ≠ 0` is used, for the identity.

Consequences (judged):
- Replacing `0 < lam` by `lam ≠ 0` would make the existing proof go through and cover [-1, 1] minus {0}, but the
  other half is then reached only with lam < 0 (a negative time step), and nu = 0 is still out. At lam = 0, Lean's
  `x / 0 = 0` makes LF's printed H equal `w 2` (the identity), which is not the continuous extension
  ((u_{j-1} + u_{j+1})/2) the exact check decides at nu = 0. So "split on the sign of a*lam" is not enough, and
  lam <= 0 is not an honest reading for a = 1.
- The honest closed-range statement is over nu directly, in two theorems: (i)
  `∀ nu, lo ≤ nu → nu ≤ hi → NonnegComb (fun w => Σ_k c_k(nu) * w k)` (the coefficient polynomials the exact check
  decides: exactly the claim "for every nu in [lo, hi]", nu = 0 included as the continuous extension); (ii)
  `∀ lam, lam ≠ 0 → ∀ w, H(lam) w = Σ_k c_k(a*lam) * w k` (ties the printed update to (i)). Both proofs exist in
  today's tactic text, split in two: the sign goals with nu for `a*lam`, and the `ring` identity. This is a new
  statement shape (the coefficients become part of the statement, printed by the writer): a new misformalization
  surface, small, and checkable against the update by (ii).
- Precedent for the other endpoint: the closed-range tvd_harten claims (`tools/sign_cover.py:877-904`
  `lmp_statement`/`lmp_proof`) drop `0 < lam`, put `0 ≤ lam` where the range alone allows lam < 0 ("dt/dx is not
  negative"), and split `rcases eq_or_lt_of_le ... with hz | hlam` (lam = 0: H is `w 2`). The same split covers
  nu = 0 for the 6 [0, nu_max] verdicts whose update does not divide by lam (H is the identity there, as supplement
  D:276-277 says). For the 2 Harten-scheme verdicts and the LF ones, lam = 0 in the printed H is not the continuous
  extension, so only form (i) covers nu = 0 honestly. Under the `0 ≤ lam` convention the LF a = 1 claim covers
  [0, 1] and the a = -1/2 one [-1, 0], i.e. the team's own convention says the other half is not a time step.

**Where to put it, and re-pin (read/judged).**
- Option A, change `positivity_statement` (and `_tvd_head`) in place: `physverify/schemes` is in KEY_PATHS
  (`papers/scheme-claims/measure_lean.py:94`), so the Lean key moves, the statement texts of all 8 VERIFIED + 6
  REFUTED `positive_under_cfl` (the refutations negate the same statement, `lean_planner.py:92-96`) change, `carry`
  refuses, and a measured Lean run plus a new store is needed. P1's Table 3 is from the pinned store, so P1 would
  have to re-point PAPER_STORE (every `p1.lean.*` key recomputed). Also the test at
  `tests/test_workshop_exact_checker_numbers.py:240` asserts the `0 < lam` head.
- Option B (recommended): standalone closed-range theorems in `tools/sign_cover.py` with their own results file,
  as the whole-domain theorems are ("made after the pin and applied to its verdicts", supplement D:252). No key
  move, no store change, no Table-3 number moves; P1 and supplement prose change, and the test at :258-268 changes
  its expected sentences. Lean cost: 3 (LF) or 11 (all) small files; the pin's positivity theorems take median 4.1 s,
  max 7.7 s each [computed], plus the import.

## 2. Per cell -> whole domain for the 7 pinned per-cell verdicts

**The 7 (computed, `level_rows(PAPER_STORE)`):**

| unit | kind | check | whole-domain record (`benchmark/sign_cover/`) | Lean | wall s |
|---|---|---|---|---|---:|
| `schemes/limiters/advection-minmod.json` | local_max_principle_under_cfl | tvd_harten | `lean_harten_results.json` `t1_local_max_principle` | accepted | 2309.4 |
| `benchmark/outside ["lax-friedrichs-global-advection.json", {}]` | local_max_principle_under_cfl | tvd_harten | `t0_local_max_principle` | accepted | 7.3 |
| `schemes/limiters/advection-superbee.json` | tvd_under_cfl | tvd_harten | `t2_local_max_principle` (dense route, f34ede69) | accepted | 1758.7 |
| `benchmark/scheme-claims [".../advection-superbee.json", {}]` | tvd_under_cfl | tvd_harten | same text and record as above (`sign_cover.py:1846-1848`) | accepted | 1758.7 |
| `schemes/systems/broken-shallow-water-nonconservative.json` | positive_depth_under_cfl | depth_positivity_exact | `lean_depth_results.json` `d0_positive_depth` | accepted | 33.2 |
| `schemes/systems/shallow-water-lax-friedrichs.json` | positive_depth_under_cfl | depth_positivity_exact | `d1_positive_depth` | accepted | 33.0 |
| `schemes/systems/shallow-water-rusanov.json` | positive_depth_under_cfl | depth_positivity_exact | `d2_positive_depth` | accepted | 3171.9 |

"accepted" is computed: `harten_status` / `depth_status` run on PAPER_STORE regenerate each text and find its sha in
the record (wall times read from the records, office worker VM, 4 CPUs). Negative controls on record: superbee
without leaf 1 rejected, LF global without half 0 rejected, LF depth at CFL 3/2 rejected [read].

**Why they are still per cell (read).** `level` (`sign_cover.py:2194-2195`) gives "whole domain" only when
`whole_ok`; `level_rows` (:2276) sets `whole_ok = lifted(...) and whole_status(...)`, and `lifted` (:2249-2250)
requires `lean_check == "monotonicity"`, with `whole_status` read from `lean_results.json` (monotonicity records
only). The tvd_harten and depth sections say so explicitly: "The levels and counts above are not changed by this
section: the pinned run's counts are printed by a paper that is frozen" (:1938-1939) and "The levels and counts above
are not changed by this section" (:2076). So nothing is missing in Lean for the claims as the sections state them;
the gate is the level code plus the decision to count them.

**What each theorem covers (read).**
- local_max_principle_under_cfl (2): `<tag>_local_max_principle` is the claim itself, over the closed range
  lo <= a*lam <= hi, lam = 0 included (`sign_cover.py:1929-1934`); referee reviews found the statements match
  (`benchmark/sign_cover/referee/harten-depth-statements-review.json`). Clean lift.
- tvd_under_cfl on superbee (2): the theorem is the local maximum principle / "H between u_i and its upwind
  neighbour"; "Harten's lemma (TV non-increasing) is not part of these theorems" (:1938). Lifting these to the claim
  needs either a caveat in the level (as monotonicity's "the step to H monotone is not in the level") or a bridge:
  `lean/PhysVerify/Harten.lean:85` `harten_tvd` (C, D arbitrary sequences) with D = 0 and
  C_i = (u_i - H_i)/(u_i - u_{i-1}) gives TVD from "H between u_i and u_{i-1}" (judged: a short generic lemma, with
  the `div_mul_of_zero` helpers at :229-245; composing it with superbee's theorem in one file means re-running that
  file, ~1760 s on the 4-CPU VM; a new file under `lean/` would move the Lean key, so put it in the generated file).
- positive_depth_under_cfl (3): `<tag>_positive_depth` is the one-step claim; "the induction over n is not part of
  the theorem" (:2070-2071). Lift 5 closes this (w1355's `_all_n` theorems). Without lift 5, a caveat like
  monotonicity's.

**Code change (judged):** `lifted` accepts `tvd_harten` / `depth_positivity_exact` when the unit's record in
HARTEN_RESULTS / DEPTH_RESULTS is accepted (`harten_status`, `depth_status`), `level_rows` passes that; the level
text (:2304-2311) and supplement D's level definitions (:249-257, :295-298) are rewritten. `_other_cell_checks` is
not an obstacle: these three claim rows rest on one check each (`physverify/schemes/claims.py:230-240, 256-258`).
**Re-pin:** no Lean key, store or statement text moves; number keys `p1.assure.wholedomain` (12 -> 19) and
`p1.assure.percell` (7 -> 0) move in `papers/scheme-claims/numbers.tex` and in P1's synced numbers, so P1 needs
unfreeze, sync, new artifact commit, refreeze. MAIN_STORE's ASSURANCE.md and `research/next-paper/grades.py` grades
also move (not counted here). The paper sentence "Per cell leaves the cover to exact Python" (main.tex:361) and the
Table-3 row become empty (0); consider dropping the row.

## 3. "exact refutation, not replayed" -> "Lean replays it" (24)

**The 24 (computed) and the check that decides each** (claim rows `physverify/schemes/claims.py:198-263`; the store
keeps only Lean-scope checks, so the deciding check is read from the claim row: judged where a row has two exact
NECESSARY checks):

| claim kind | n | deciding check (file:line) | units |
|---|---:|---|---|
| von_neumann_stable_under_cfl | 5 | `von_neumann`, `physverify/schemes/linear.py:250` | broken fake-second-order, FTCS, LF wide-cfl, upwind with range [0, 2] (scheme-claims and outside copies) |
| stated_identity | 6 | `stated_identity`, `physverify/schemes/identity.py:565` | 5 `schemes/identity/broken-*`, outside tecno entropy balance |
| truncation_order_smooth_data | 3 | `truncation_smooth_data`, `limiters.py:926` | broken minmod second order (x2), outside Harten second-order Q1 |
| consistent_order_p | 2 | `truncation_order`, `linear.py:94` (scheme); variational order check (`physverify/variational.py:495-507`) | broken fake-second-order; variational position-dependent-mass rectangle |
| stable_for_small_cfl | 2 | `von_neumann_small_cfl`, `linear.py:313` | FTCS (x2) |
| correct_shock_speed | 2 | `stationary_shock_rh_violation` or `shock_speed` (`fixedjump.py:135`) [judged] | broken Burgers nonconservative (x2) |
| selects_entropy_solution, limit_is_weak_solution | 1 + 1 | `stationary_rh_violation`, `fixedjump.py:130` [judged] | broken Burgers nonconservative (x2) |
| hyperbolic | 1 | `hyperbolicity`, `systems.py:118` | broken shallow-water elliptic |
| exact_order_p | 1 | variational order check | variational oscillator rectangle rule |

**What "Lean replays it" uses today (read).** Scheme layer: `lean_cert.certify` (:501-520) sends REFUTED checks in
`SCOPE` (:48, conservation/consistency/positivity: the negated whole statement) or `REF_SCOPE` (:424:
tv_increase, max_principle_violation, monotonicity, steady_nonentropy_step(_semidiscrete), entropy_stability) to
`refutation_obligations` (:433-496), proven by `lean_planner.refutation_proof` (:645) with norm_num at the witness.
Variational layer: `del_equations` and `discrete_momentum_conserved` refutations (`variational.py:281-290`), and
`update_conserves_order_p` via `replay_order` (:921, order remainder `order_remainder_lean` :819). **None of the 8
deciding checks above has a writer** [computed: none is in SCOPE/REF_SCOPE; the variational order kinds other than
`update_conserves_order_p` are not replayed]. Each needs a new statement writer, i.e. a new misformalization
surface (judged difficulty):
- `stated_identity` (6): `¬ (∀ state in domain, LHS = RHS)` at the rational witness; the claim is literally the
  identity, so faithful and small, unless the printed sides use sqrt/log (entropy pairs): then roots/`Real.log`
  terms as in `_with_roots`.
- fixed-jump / fixed-shock (4): closest template is `steady_nonentropy_step` (:476-492, facts + step identities).
- truncation orders (`consistent_order_p` scheme 1, `truncation_order_smooth_data` 3, variational 2): the statement
  must define the truncation error (Taylor coefficients) in Lean; the variational `replay_order` is the template for
  the 2 variational ones only.
- `von_neumann` (5): |g(theta)|^2 written as a polynomial in z = cos theta; tying it to the claim's g(theta) is the
  surface. `von_neumann_small_cfl` (2): not a point replay (∀ nu0 ∃ nu, bound in the docstring :313-322): a real
  proof. `hyperbolicity` (1): the check's discriminant <= 0 at a point; the claim is about eigenvalues of df/dq.
**Re-pin:** writers live in `physverify/schemes` / `physverify/variational.py` (KEY_PATHS), so the Lean key moves
and a measured run is needed; Table 3 comes from PAPER_STORE, so the pin store itself must be replaced. Timings: the
pin's 31 replayed refutations take median 4.1 s, max 48 s each (8-CPU lean-build) [computed]; the Lean time is
small, the writers and their review are the cost.

## 4. "We have not checked the domains of the other kinds at this level"

Sentence: supplement `main.tex:291-294`, asserted present by `tests/test_workshop_exact_checker_numbers.py:263`.
The census (`research/next-paper/domain-census.md`, aad1ea85) covers exactly those four kinds and more. Its PIN
VERIFIED counts match Table 3's whole-statement rows (conservative 27 + 3 = 30, consistent 13 + 13 = 26,
del_equations 2, discrete_momentum_conserved 5) [read; table counts computed above]. Its result: affected 0 under
lam = dt/dx > 0 (`physverify/schemes/checks.py:3` defines lam so); narrower by lam < 0 only against the printed
side condition "lam != 0", which would expose PIN 30 conservative + 13 consistent = 43 (the claims are true there
[computed in the census]); `del_equations`, `discrete_momentum_conserved` match exactly; lam = 0 is claimed nowhere.

So yes, the sentence can become, e.g.: "For the other kinds at this level (conservative, consistent, del_equations,
discrete_momentum_conserved) the statements cover the claim's domain with lam = dt/dx > 0, as the checker defines
lam; 43 conservative/consistent statements omit lam < 0, which no claim states and where the claims also hold."
**Number keys:** none move if the counts are typed as words (as the test's `WORDS[...]` does for the existing
census); a printed count would need a new `p1.*` key (new key -> long-paper `\rn` usage rule, see the key test).
The test at :263 changes, and the census claim should get a test the way :216-256 recomputes the positivity one
(the census was "recomputed from the pinned store" by 9118095f's test for supplement D: check whether that test
already covers these four kinds before adding one).

## 5. Depth positivity by induction over n (w1355)

w1355 (branch `work/w1355-lean-depth-positivity-induction-over-n-s`, not on main; note
`research/next-paper/depth-induction.md` on that branch) proved, for each of the three shallow-water units, that positive initial
depth stays positive at every step n whose earlier steps all satisfy the CFL condition on every cell (periodic grid
of any size N, any momentum sequence or the unit's own), by a generic induction lemma discharged with the accepted
one-step theorem `<tag>_positive_depth`. Axioms: propext, Classical.choice, Quot.sound only. Clean: standalone files
under `research/next-paper/depth-induction/`, nothing under `lean/`, `physverify/`, `tools/`, `papers/`; closed
files d0 48.9 s, d1 43.1 s, d2 2559 s (d2's closed file not committed, regenerated by `assemble.py`; one-step
record 3171.9 s). Not covered: non-periodic boundaries, a per-step dt. Alone it moves no verdict; it removes the
caveat on the 3 depth verdicts if lift 2 lifts them. Wiring into sign_cover is the note's section 5 (new texts,
Rusanov rerun ~3000 s, referee).

## Method

Scripts (in /tmp, not committed), all read-only imports of `tools/sign_cover.py` on PAPER_STORE:
- `level_rows(PAPER_STORE)` and `level`/`lifted` per verdict: the per-level counts and the lists of the 7 per-cell
  and 24 not-replayed verdicts (with `lean_check`, guarantee, and the unit's stored checks).
- `harten_status(store, HARTEN_RESULTS)`, `depth_status(store, DEPTH_RESULTS)`: the 7 records' status and seconds.
- Timings: `seconds` of the pin store's `theorems`, grouped by theorem-name suffix (`_ref` = refutation replays,
  `positivity`).
