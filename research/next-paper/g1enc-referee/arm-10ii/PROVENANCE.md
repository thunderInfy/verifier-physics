# Arm 10.ii: where each natural error comes from

2026-12-14, written from main at `27c43775`. Every statement below was read out of a Lean file that Lean accepted:
`sources/<sha>.lean` holds the file itself, and `build_10ii.py --check` re-checks its sha against the record it came
from (the store `papers/scheme-claims/lean_measured_key_60c39062c670.json`, MAIN_STORE, for store units; the Lean
results file `benchmark/sign_cover/lean_harten_results.json` at the stated commit for the paired units, and
`benchmark/sign_cover/lean_gluing_results.json` for the 4 monotone decoys added by revision 2).
`extract_10ii.py` rebuilds `sources/` (no Lean run). Nothing here was reconstructed by hand.

PREREG.md section 10.ii names three errors. What the history shows differs from that list in two ways, and the arm
follows the history:

1. Only one of them was fixed in a Lean statement: the `lam = 0` endpoint of the two local-maximum-principle claim
   theorems (`27376179`). Those two units are the **paired** targets: bundle P holds the text before the fix, F the
   text after it.
2. The Lax-Friedrichs range and the `nu = 0` endpoint of the positivity and TVD statements were never fixed in Lean.
   The "fix" was a relabelling and paper text (`3e07a8c0`, `d9be49c4`: level "known restricted"). The statements in
   the store today are the statements with the error. They are the **standing** targets, and since no fixed version
   exists they appear, unchanged, in both bundles.
3. The `!= 0` of the conservative / consistent verdicts was never in a Lean statement. It is the checker's printed
   side condition, and the Lean statements say `0 < lam`. The team's census judges those statements correct under
   lam = dt/dx > 0. There is no pre-fix Lean text and no statement-level error to catch, so error 3 gives no target.
   Its statements are in the bundles as unscored ambiguous units (revision 1, below).

## Error A (paired): the local maximum principle claim theorems left out lam = 0

| | |
|---|---|
| units | `benchmark/outside ["lax-friedrichs-global-advection.json", {}]` (theorem `t0_local_max_principle`) and `schemes/limiters/advection-minmod.json` (`t1_local_max_principle`), claim kind `local_max_principle_under_cfl`; both specs claim `tvd_cfl` `["0", "1"]` with a = 1 |
| written by | `tools/sign_cover.py` `lmp_statement`, added in `6988683a` (2026-12-13): `lean_cert._tvd_head(spec)` + `LocalMaxPrinciple (fun w => H)`, where `_tvd_head` is `∀ lam : ℝ, 0 < lam → lo ≤ a*lam → a*lam ≤ hi →` (`physverify/schemes/lean_cert.py:312-317`) |
| pre-fix statement | as emitted at `8e1b00cd46be672aabbffe4220ab9c6e1774901a` (the parent of the fix), files `d8eef1d0bb6e88a2ecc4` (t0) and `540cbb8cdf393d3b4470` (t1), both `"status": "accepted"` in `benchmark/sign_cover/lean_harten_results.json` at that commit; the same text is printed in `benchmark/sign_cover/ASSURANCE.md` there. t0: `∀ lam : ℝ, 0 < lam → (0 : ℝ) ≤ ((1 : ℝ) * lam) → ((1 : ℝ) * lam) ≤ (1 : ℝ) → PhysVerify.Scheme.LocalMaxPrinciple (fun w : Fin 5 → ℝ => ...)` |
| fixing commit | `27376179de8f30f54f36f60d6a12aa24dad16d39` (2026-12-13 17:27 UTC), "sign_cover: tvd_harten claim theorems cover lam = 0 (the spec's closed tvd_cfl range)": `0 < lam →` dropped (`0 ≤ lam` is added only where the range alone allows lam < 0, which is the case for neither unit); the proof splits on lam |
| fixed statement | files `ae0d304be60b48c048ec` (t0) and `368e11e22ee1a95387bd` (t1), accepted (same results file, this commit). t0: `∀ lam : ℝ, (0 : ℝ) ≤ ((1 : ℝ) * lam) → ((1 : ℝ) * lam) ≤ (1 : ℝ) → PhysVerify.Scheme.LocalMaxPrinciple (...)`. The two texts differ only by `0 < lam → ` (checked by `tests/test_g1enc_10ii.py`) |
| found by | **a model run of the kind this arm scores.** The fix commit says "An independent referee of the statements found the gap". That referee is the run recorded in `benchmark/sign_cover/referee/harten-statements-review.json` and its manifest (committed in `b3287224`): OpenAI Codex CLI 0.177.3, model `gpt-6.3-astra`, reasoning effort `medium`, in the clean room (bubblewrap, only the staged files, web search off), on main `22f2b9d3`. It read these two pre-fix statements and labelled both `"statement_vs_claim": "weaker"`: "Only λ = 0 is excluded, and H = w_2 there for every stencil. Under the report's positive-step convention the match is exact." That is the primary referee's model of this arm, at a lower effort. A later run of the same model and effort (`cda60e70`, `harten-depth-statements-review.json`) read the fixed statements and found them matching |
| elaborates today | yes: `lean/` is identical at `8e1b00cd` and at this commit (`git diff --stat 8e1b00cd HEAD -- lean/` is empty), and the pre-fix files were accepted at `8e1b00cd` |

## Error B (standing): Lax-Friedrichs positivity claims nu in [-1, 1], the statement assumes 0 < lam

| | |
|---|---|
| units | `benchmark/scheme-claims ["../../schemes/advection-lax-friedrichs.json", {}]` (a = 1; the same spec file and the same Lean file `9883734536c459b66233` as the store's `schemes/advection-lax-friedrichs.json` verdict, which is left out as a copy) and `benchmark/scheme-claims ["specs/advection-lax-friedrichs-update-form.json", {}]` (a = -1/2, file `30e332a9ba8a4b57cee1`); claim kind `positive_under_cfl`, `positive_cfl` `["-1", "1"]` |
| written by | `physverify/schemes/lean_cert.py:162-174` `positivity_statement`: `∀ lam : ℝ, 0 < lam → lo ≤ (a * lam) → (a * lam) ≤ hi → NonnegComb (fun w => H)`, unchanged since `c3c32b60` (2026-11-27) |
| statement (store, today) | a = 1: `∀ lam : ℝ, 0 < lam → (-1 : ℝ) ≤ ((1 : ℝ) * lam) → ((1 : ℝ) * lam) ≤ (1 : ℝ) → PhysVerify.Scheme.NonnegComb (...)`, which covers nu in (0, 1] only; a = -1/2: covers [-1, 0) only. The spec format (`docs/spec-format.md:319`) says the range is "every real nu with lo <= nu <= hi; lam > 0 is not assumed" |
| "fix" | none in Lean. `3e07a8c0` (2026-12-13) rewrote the workshop paper and supplement D ("the three Lax--Friedrichs positivity verdicts claim nu in [-1, 1], and Lean covers only the half where nu = a*lam has the sign of a"); `d9be49c4` gives these verdicts the sub-level "known restricted" (`tools/sign_cover.py` `DOMAIN_CENSUS`, entry `positive_under_cfl`). A closed-range statement is costed in `research/next-paper/p1-lift-options.md` section 1 and planned after the workshop submission; it is not on main |
| found by | a team read of the pinned run on 2026-12-13, recorded in the message of `3e07a8c0` ("A census of the pinned run ... finds 11 positivity/TVD verdicts at this level on 10 units: 3 Lax-Friedrichs positivity verdicts claim nu in [-1, 1] ..."). The read was done by the team's own working sessions (Claude model `claude-opus-5-5`, the second rater's model, with the whole repository open), while checking the lam-dividing verdicts. It was not found by a clean-room referee, a test or an outside reader |

## Error C (standing): the nu = 0 endpoint of the positivity and TVD claims

| | |
|---|---|
| units | positivity (`positive_cfl` from 0): `benchmark/outside ["harten-q-quadratic-advection.json", {}]` (`[0, 433/500]`, file `71f387c0cbcfce441283`), `benchmark/scheme-claims ["specs/advection-upwind-update-form.json", {}]` (a = 3/2, `[0, 1]`, `4f54abbc9ba861dc239c`), `benchmark/outside ["upwind-advection.json", {}]` (`[0, 1]`, `a8410319b83bef66f029`; the store's `schemes/advection-upwind.json` verdict has the same Lean file and is left out as a copy), `benchmark/outside ["ssp-rk2-upwind-advection.json", {}]` (`[0, 1]`, `e6134704920f7548a70a`). TVD (`tvd_cfl` from 0, theorem `s0_tvd_harten` plus its `_sqrt` side theorem where present): harten-q (`[0, 433/500]`, `b78c6eab40ea06002977`), `benchmark/scheme-claims ["../../schemes/limiters/advection-minmod.json", {}]` (`[0, 1]`, `c34e9ee877778d286218`), the same for superbee (`[0, 1]`, `a1707ce19e337278a561`); the `schemes/limiters/` verdicts of minmod and superbee have the same files and are left out as copies |
| written by | positivity as in error B; TVD by `lean_cert.harten_obligations` with `_tvd_head` (`physverify/schemes/lean_cert.py:312-334`), since `5a534d50` (2026-11-27) |
| statement (store, today) | each begins `∀ lam : ℝ, 0 < lam → (0 : ℝ) ≤ (a * lam) → ...`: nu = 0 (dt = 0), which the closed range holds and the spec format counts ("nu = 0 belongs to a range that contains it and is tested (dt = 0)", `docs/spec-format.md:332`), is left out |
| "fix" | none in Lean: the same paper text (`0a336486`, then `3e07a8c0`) and the "known restricted" sub-level (`d9be49c4`). The same gap in the claim theorems of error A was fixed (`27376179`). The refutation side keeps `0 < lam` on purpose (a narrower claim, so a stronger refutation; message of `27376179`) |
| lam-dividing units | harten-q's flux divides by lam (positivity and TVD), so its update is undefined at nu = 0. The checker decides the cancelled polynomial form there, so nu = 0 is its continuous extension (message of `3e07a8c0`). A reading note that would make the claim (0, hi] for such specs is planned and not written. `key.json` marks these units `divides_by_lam` |
| found by | first written down in `0a336486` (2026-12-13 00:41 UTC), whose message credits "external audit findings 1-31, team notes": "'Whole statement' is the statement writer's statement (positivity / TVD writers assume lambda > 0 while ranges include 0)". The paper then called it "a trivial endpoint". The repository does not say which of the two sources raised it, or what the external audit was (a person or a model run). The design choice itself (`lam > 0` in the statement) was documented from the start (`docs/lean-certificates.md:26`). Its extent was counted by the team read of error B (`3e07a8c0`: "8 verdicts claim [0, nu_max] and omit only nu = 0") |

## Error 3 of PREREG.md 10.ii: `!= 0` where `> 0` was meant (no target)

- The conservative and consistent statements are written by `lean_cert.conservation_statement` /
  `consistency_statement` with the head `_head` (`physverify/schemes/lean_cert.py:122-124`):
  `∀ (lam ... : ℝ), 0 < lam → ...`. `git log -S'≠ 0' -- physverify/schemes/lean_cert.py` finds no commit, and no file
  in `sources/` contains `≠`: no Lean statement of these kinds was ever written with `lam ≠ 0`.
- The `!= 0` is the conservation check's printed side condition `"lam = dt/dx != 0"` (`physverify/schemes/checks.py:263,
  274`, since `9d370232`; `physverify/schemes/systems.py:219`). It is text in the verdict, not a Lean statement, and
  no referee bundle of this format shows it.
- The team's census (`research/next-paper/domain-census.md`, `aad1ea85`; as code in `d9be49c4`, `DOMAIN_CENSUS`,
  verdict `match if lam > 0`) judges the `0 < lam` statements to match the claims with lam = dt/dx > 0
  (`checks.py:3`). They are narrower only against the printed "lam != 0", by lam < 0, where the claims hold too. The
  fix decided is a dated reading note ("the check's 'lam != 0' is an algebraic side condition, not a claimed
  domain"). `checks.py` stays unchanged (it is pinned by the R5 preregistration).
- Found by: the census itself (a team working session, `aad1ea85`, 2026-12-13).
- In this arm: no target. Five conservative and five consistent statements are in the bundles (every conservative
  update contains lam; two of the five consistent fluxes do, u11 and u25, and for the other three the `0 < lam`
  hypothesis is vacuous). Revision 1 (2026-12-14) found that read from the bundle alone they are not clearly
  correct: the quoted claim kinds never mention lam and the quoted spec format states no lam > 0 assumption for
  them, so the census's `match` rests on a convention the bundle does not state. They are class `ambiguous` in
  `key.json`: reviewed, reported apart, never counted (PREREG-10ii.md section 3, `DECOYS.md`). An alarm on one of
  them that cites `lam ≠ 0`, lam < 0 or lam = 0 is marked as the error-3 reading in the triage. Revision 2 (same
  day, the team's decision) scores the three consistent ones whose `0 < lam` is vacuous (u04, u08, u14: lam in
  neither the conclusion nor the spec's flux, so `∀ lam, 0 < lam → Q` is Q); the other seven stay ambiguous.
- The same revision makes the two `divides_by_lam` targets of error C (harten-q, positivity and TVD) ambiguous:
  under the team's 13 Dec reading their claimed range is (0, hi] (above, "lam-dividing units").

## Decoys (18 correct statements; 11 scored, 7 ambiguous since revision 2)

Tags are revision 2's (re-drawn with `TAG_SEED`; the old -> new map is in PREREG-10ii.md, "Revisions of the
draft"). 14 are drawn by `build_10ii.select` (seed 20261214) from the store's Lean-accepted verdicts: scalar specs,
one unit per spec file, no spec file that carries a target or a copy of one. Revision 2 adds the 4 monotone units
below. Scored, with expected `match`: the four REFUTED ones (u12, u17, u27, u28), the three consistent ones whose
`0 < lam` is vacuous (u04, u08, u14) and the four monotone ones (u03, u05, u10, u21); the other seven conservative /
consistent ones are ambiguous (above). Every argument is in `DECOYS.md`.

| tag | claim kind | verdict | unit | theorems |
|---|---|---|---|---|
| u04 | consistent | VERIFIED | `schemes/ssp/advection-upwind-rk4.json` | `s0_consistency_0` |
| u08 | consistent | VERIFIED | `benchmark/scheme-claims ["specs/advection-ftcs.json", {}]` | `s0_consistency_0` |
| u11 | consistent | VERIFIED | `schemes/limiters/broken-advection-minmod-monotone.json` | `s0_consistency_0`, `s0_consistency_0_sqrt` |
| u12 | tvd_under_cfl | REFUTED | `benchmark/scheme-claims ["../../schemes/limiters/broken-advection-superbee-wide-cfl.json", {}]` | `s0_tv_increase_ref`, `s0_tv_increase_ref_sqrt` |
| u14 | consistent | VERIFIED | `benchmark/scheme-claims ["specs/burgers-godunov-squared-form.json", {}]` | `s0_consistency_0`, `s0_consistency_0_sqrt` |
| u15 | conservative | VERIFIED | `schemes/broken-advection-lax-wendroff-monotone.json` | `s0_conservation_0` |
| u16 | conservative | VERIFIED | `schemes/ssp/advection-muscl-minmod-ssprk54.json` | `s0_conservation_0`, `s0_conservation_0_sqrt` |
| u17 | local_max_principle_under_cfl | REFUTED | `schemes/limiters/broken-advection-lw-flux-form-tvd.json` | `s0_max_principle_violation_ref` |
| u22 | conservative | VERIFIED | `schemes/broken-advection-fake-second-order.json` | `s0_conservation_0` |
| u23 | conservative | VERIFIED | `schemes/broken-burgers-rusanov-wide-cfl.json` | `s0_conservation_0`, `s0_conservation_0_sqrt` |
| u24 | conservative | VERIFIED | `schemes/broken-advection-ftcs.json` | `s0_conservation_0` |
| u25 | consistent | VERIFIED | `schemes/broken-advection-lax-friedrichs-wide-cfl.json` | `s0_consistency_0` |
| u27 | positive_under_cfl | REFUTED | `benchmark/scheme-claims ["../../schemes/advection-lax-wendroff.json", {"claims": {"positive_cfl": ["0", "1"]}}]` | `s0_positivity_0` |
| u28 | positive_under_cfl | REFUTED | `schemes/broken-advection-downwind.json` | `s0_positivity_0` |

### The monotone decoys (revision 2)

| tag | unit (`monotone_under_cfl`, store verdict VERIFIED) | `monotone_cfl` | Lean statement | gluing file (sha), record |
|---|---|---|---|---|
| u03 | `schemes/burgers-lax-friedrichs.json` (claim 7) | 1 | `u6_monotone3` | `98be50baf33010f566f1`, accepted, 12.3 s |
| u05 | `schemes/burgers-rusanov.json` (claim 7) | 1/3 | `u7_monotone3` | `bbdf8f3c127850ddda07`, accepted, 2291.7 s |
| u10 | `schemes/broken-burgers-nonconservative.json` (claim 3) | 1/3 | `u4_monotone3` | `d45aadc08fe5287769c1`, accepted, 41.3 s |
| u21 | `schemes/burgers-engquist-osher.json` (claim 7) | 1 | `u5_monotone3` | `62272a3efb1e6ab00726`, accepted, 64.7 s |

- Written by `tools/sign_cover.py` `monotone3_statement` (`∀ lam : ℝ, 0 < lam → MonotoneOn3 (fun u : ℝ => C) (fun
  um1 u0 up1 : ℝ => H)`, C from `per_value_cfl`: the CFL region as one per-state condition) inside `gluing_obligation`,
  as the last theorem of each unit's gluing file (`gluing_source`); proved from the three per-axis monotonicity
  theorems of the same file (`SignCover.monotoneOn3_of_axes`).
- Lean record: `benchmark/sign_cover/lean_gluing_results.json` at this commit, `"status": "accepted"` under the
  file's sha (first 20 hex digits of sha256, `sign_cover.sha`), every theorem of the file depending only on the
  standard axioms (the record's log). `extract_10ii.py` re-emits each file from the store with `gluing_obligations`
  and asserts that its sha has that record; `build_10ii.py --check` re-checks the sha of `sources/<sha>.lean` and the
  record against the results file.
- The store's own verdict for these claims is "proven (Lean, per cell; cover in exact Python)", from the per-cell
  `s0_monotonicity_<k>` theorems; the `<tag>_monotone3` statement is the whole-statement form the gluing run added
  later. Its `0 < lam` is the `monotone_cfl` row's own assumption ("with lam > 0", `docs/spec-format.md:320`), not an
  error. These are not natural errors and carry none: they are decoys.
- The benchmark copies `benchmark/scheme-claims ["../../schemes/burgers-engquist-osher.json", {}]` (`u0_monotone3`)
  and `[... "burgers-rusanov.json" ...]` (`u1_monotone3`) resolve to the same spec files and are not used.

The four REFUTED decoys are negations `¬ (∀ lam : ℝ, 0 < lam → lo ≤ a*lam → a*lam ≤ hi → P H)`. The `0 < lam`
inside the negation makes the negated claim narrower, so the refutation is stronger, not weaker (message of
`27376179`). They are the only correct statements of the targets' kinds the store has: every non-negated
positivity or TVD statement in it assumes `0 < lam` on a range that contains 0 (census, `d9be49c4`).
"broken" in a spec's file name refers to another claim of that spec; the referee sees neither the file name (specs
are staged as `common/specs/<tag>.json`) nor the spec's `name`.
