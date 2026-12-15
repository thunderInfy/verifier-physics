# Review: SCLIT 2027 paper sources (PR revision `27667a02`, parent `bbf70288`)

Review only. Nothing under `papers/sclit-2027/` was edited. The paper's artifact revision is `d95dd932`
(settings.tex `\artifactid`), which is on our main history. We checked against a full checkout of it
(`git worktree add --detach /tmp/pr1-art d95dd932`) and read the PR sources from a checkout of the PR revision
(`/tmp/pr1-src`). Labels: **CHECKED** means we ran or read something and it agrees. **MISMATCH** means we ran
something and it disagrees; both values are given. **UNCHECKED** means we could not verify it, and the reason is given.

## Summary

Totals, counting the first status label in each row:

- Numbers and Claims tables: **CHECKED 76, MISMATCH 9, UNCHECKED 4.**
- Build table: CHECKED 5, MISMATCH 1, UNCHECKED 1.
- References: all 29 cited keys resolve; 24 entries checked online or against the source PDF; 5 entries and the
  `gks2011` page locators are unchecked.

Every count in the abstract, the introduction, Sections 4–5, Tables 1–3 and the seven supplement tables matches
the archived results at `d95dd932`. `refresh_tables.py` passes all of its assertions and regenerates `tables/*.tex`
byte for byte. The Rusanov 1/3 result is backed by a hand proof, two Lean theorems accepted with the standard
axioms (records only; we did not rerun Lean) and an exact checker run that we repeated. The mismatches are
presentation and precision problems. None changes a headline number.

The five most important problems:

0. **The PR as it stands fails the merge gate in two tests, both caused by the PR.** (Details in "Test suite".)
   - `tests/test_docs.py::test_the_front_page_stays_short`: the 3 added README lines make it 271 lines, over the
     limit of 268.
   - `tests/test_partial_domain_lists.py::test_the_partial_domain_lists_are_the_scripts`:
     `benchmark/differential/fix1/partial_domain.py` scans every tracked JSON scheme spec, and the new
     `burgers.json` and `local.json` raise its count from 189 to 191. Regenerating `PARTIAL_DOMAIN.md` and
     `partial_domain.json` with the script changes only that count.
1. **The page count is unverified, and our build gives 7 pages, not 6.** `build.sh` needs `xelatex` and `bibtex`,
   and this VM has neither. With tectonic (XeTeX, bundled acmart v1.83 of 2022, where the README assumes
   TeX Live 2025 and acmart v2.22), `paper.pdf` has 7 pages. Page 7 holds only references [25]–[29], about a fifth
   of a column. The log also has `Overfull \vbox (1.166pt too high)` at paper.tex:320. `build.sh` greps for
   `Overfull .vbox` and also fails on more than 6 pages, so it would reject this build twice. The README's 6-page
   claim needs a run with the stated toolchain, or more slack. Separately, the team's paper viewer builds only
   `papers/<name>/main.tex`, and this directory has `paper.tex` and `supplement.tex`, so the viewer won't list it.
2. **Figures 1 and 2 and the introduction credit NumSpec with the hand-made counterexample.** Figure 1's caption
   says "NumSpec finds two admissible inputs", and Section 1 says "the checker returns a counterexample at 1/2
   (Figure 1)". Both show the pair (−0.4, 0.4, −0.4) → (−0.4, 0.5, −0.4). The checker at `d95dd932` returns a
   different witness on `burgers.json` at c = 1/2: (−47/100, 49/100, 1/50), with u0 raised by 1/100 and H going
   from 7791/40000 to 1541/8000. The pair shown is exact and correct, because `refresh_tables.py` checks it, but the
   checker does not output it.
3. **The supplement overstates the clean-room isolation (supp-proof.tex:66).** "With no network access" is wrong:
   the source record (`research/next-paper/independent-target/`, clean-room section) says the network was shared.
   The audit found no network use, so "no network use" would be accurate.
4. **Some prose in Section 5.1 is imprecise.**
   - "Nine entropy inequalities required division by a sum": the source cause (RERUN.md) is division by the jump
     [v], a difference.
   - "In seven cases a solver reported satisfiability without a rational assignment we could check": 16 agreed
     cases had at least one such answer (22 solver answers in all). Seven is the number of cases where no solver
     gave a checkable rational witness. The supplement (supp-solver) says this correctly.
5. **Reproduction and precision slips in the supplement.**
   - supp-reproduce.tex:48 gives `tools/sign_cover.py table --store …` without `--check`, so it overwrites the
     committed `ASSURANCE_PIN.md` and its .tex. With `--check` it prints "up to date".
   - supp-reproduce.tex:72 says "149-line replay module", but `physverify/schemes/replay.py` has 253 lines; 149
     is its code-line count.
   - supp-domain.tex:39 says "18 vacuous successes". That is the later-tree count; at the sweep's pin the count is
     19 (`numbers.tex` `emptyset.wrong.pin`).
   - supp-domain.tex:50 says "46 entries". That is the main table of `docs/FAULTS.md`; there are 47 dated rows in
     all.

Also known, and handled separately: two lines name blocked people (one sentence in discussion.tex and one bib
author field). The commit hook will reject the PR as it stands. We don't quote them here.

(Item 0 is in addition to the five; we list it first because it blocks the merge.)

Note added at the end of the review: while it ran, the PR reached main together with two follow-ups, `4dd3467d`
(publishes the compiled supplement) and `c5b59c05` (link changes in paper.tex). On main the root README is shorter
and `PARTIAL_DOMAIN.md` / `partial_domain.json` are regenerated, which addresses item 0. We did not review those
follow-ups. The 21 changed lines of paper.tex may move the page count discussed in item 1.

## Build

| item | result | status |
|---|---|---|
| Toolchain | `xelatex`/`bibtex` not installed, so `build.sh` cannot run. Built with `tectonic --keep-logs --keep-intermediates paper.tex` / `supplement.tex` (tectonic runs BibTeX itself) | UNCHECKED (stated toolchain) |
| paper.pdf | Compiles. 0 undefined references, 0 undefined citations, 0 missing characters. One acmart warning ("ACM reference format is mandatory", expected per the README). One `Overfull \vbox (1.166pt too high)` at paper.tex:320 in the output routine; no clipped text on the rendered pages. Underfull boxes only otherwise | CHECKED |
| paper.pdf pages | **7** (`Output written on paper.xdv (7 pages)`). Page 7 = references [25]–[29]. README says 6; the limit the README states is six pages | MISMATCH (toolchain-dependent) |
| supplement.pdf | Compiles, **16 pages** (README: 16). No undefined references, no overfull boxes | CHECKED |
| Figures | Both TikZ figures render. Page images inspected; no clipping or overlap seen | CHECKED |
| `refresh_tables.py` | `uv run python -I papers/sclit-2027/refresh_tables.py /tmp/pr1-art` (in the PR checkout). All asserts pass. All 7 `tables/*.tex` rewritten byte-identical (`git status` clean afterwards). It also cross-checks the printed rows of Tables 2 and 3 and eleven counts in Section 5.3 | CHECKED |
| `\artifactlink` paths | The main paper has none (only the repository URL in the footer, paper.tex:20). Supplement: 51 links, 47 distinct paths, all present at `d95dd932` (`git cat-file -t d95dd932:<path>`), including force-added `research/` files | CHECKED |
| Root README hunk | 3 added lines linking `papers/sclit-2027/`; targets exist in the PR | CHECKED |

## Numbers

Main paper. Scripts: `/tmp/w1429_arith.py` (exact arithmetic), `/tmp/w1429_diff.py` and `/tmp/w1429_diff2.py`
(differential results). Checker runs: `uv run --project /tmp/pr1-art python -m physverify.schemes <spec>` on
`burgers.json` with `monotone_cfl` set to 1/3, 1/2, 1 and 334/1000.

| location | value in paper | source (at d95dd932) | value in source | status |
|---|---|---|---|---|
| Abstract, §1, §4, §8 | sharp Courant bound 1/3 | Prop. 1 (re-derived); `parametric/burgers-rusanov-monotone-sharp.record.json`; `benchmark/sign_cover/lean_gluing_results.json` | proof correct; s0 and u7 accepted | CHECKED |
| Abstract; Table 2 | 428 of 486 agree, 1 weaker, 57 inconclusive | `benchmark/differential/results_full.json` summary.compared.parts | 428 / 1 / 57 of 486 | CHECKED |
| Abstract; Table 3 | 63 claims: 56 agree, 4 undecided, 3 discrepancies | `benchmark/published/run/results.json` claims | 56 / 4 / 3, +1 "no intended reading" (GKS-10) | CHECKED |
| §1 | (−0.4,0.4,−0.4) → 0.08; (−0.4,0.5,−0.4) → 0.05 at λ=1 | exact evaluation | 2/25, 1/20 | CHECKED |
| §1 | both triples satisfy CFL 1/2 | max\|u\| | 1/2 | CHECKED |
| §1 | speed held at 0.4: 0.08 → 0.14 | exact evaluation | 2/25 → 7/50 | CHECKED |
| §1 / Fig. 1 | "the checker returns a counterexample at 1/2 (Figure 1)" with the ±0.4 pair | checker on `burgers.json`, c = 1/2 | REFUTED with witness (−47/100, 49/100, 1/50), u0 + 1/100, H 7791/40000 → 1541/8000 | MISMATCH (different witness) |
| §1 | 47 claim templates for schemes, reconstructions, iterated updates | `physverify/claimkinds.py` KINDS layers | schemes 36 + reconstruction 7 + all_n 4 = 47 | CHECKED |
| §1, §5.3 | 278 verdicts | `papers/workshop-exact-checker-supplement/assurance_by_kind.tex` totals (refresh_tables) | 278 | CHECKED |
| §4 | subtracted term 0.32 → 0.45; +0.13; update falls 0.03 | exact evaluation | 8/25 → 9/20; 2/25 − 1/20 = 3/100 | CHECKED |
| §4.1 | counterexamples at c = 1, 1/2, 0.334; VERIFIED at 1/3 | checker runs | REFUTED at 1, 1/2, 334/1000; VERIFIED at 1/3 | CHECKED |
| §4.1, Fig. 2 | 32 cells, 96 inequalities, each with a Farkas certificate | checker report at c = 1/3 | 32 `cell` entries, 96 `farkas` certificates | CHECKED |
| §4.1 | 1−2y+(x+z)/2 = 1/3 + x/2 + z/2 + 2(1/3−y) on 0≤x,z≤y≤1/3 | hand algebra; partial of G on that cell | identity holds; partial is 1 + (x+z)/2 − 2y | CHECKED |
| §4.2 | family a=(3c+1)/6, drop −(c−1/3)² | hand algebra; exact at c = 1, 1/2, 167/500 | 4/9, 1/36, 1/2250000 equal (c−1/3)² | CHECKED |
| §4.2 | derivative bounds ≥ −3c / ≤ 3c, ∂yG ≥ 1−3c | re-derived per branch | correct | CHECKED |
| §4.3 | `u7_monotone3`, every λ>0, cover + cell agreement in Lean | `papers/workshop-exact-checker/proofs/README.md` l.42–50; `lean_gluing_results.json` | accepted, 2291.7 s, standard axioms | CHECKED (record; Lean not rerun) |
| §4.3 | `s0_monotonicity_sharp`: every real c>1/3 fails at λ=1 | parametric record | statement ∀c>1/3, ¬∀λ>0 MonotoneOn3; accepted; axioms propext, Classical.choice, Quot.sound | CHECKED (record) |
| Fig. 2 | change −0.03 | exact | −3/100 | CHECKED |
| §5.1 | seed 20261201 | results_full.json `seed` | 20261201 | CHECKED |
| §5.1 | 8 of 27 scheme templates; 30 controls | summary kinds_run / scheme_kinds; purpose counts | 8 / 27; 30 | CHECKED |
| §5.1 | viscosity 204, Lax–Wendroff 136, upwind 95 | axes.family counts | 204 / 136 / 95 | CHECKED |
| §5.1 | 60 s per initial query | `limits.seconds` | 60 | CHECKED |
| Table 2 | 430/410/0/20; 40/8/0/32; 16/10/1/5; total 486/428/1/57 | refresh_tables `check_main_table` | equal | CHECKED |
| §5.1 | both solvers decided 414 of the agreements | recount | 414 | CHECKED |
| §5.1 | "In seven cases a solver reported satisfiability without a rational assignment" | recount of `witness_check == "not rational"` | 16 cases (22 answers) had ≥1 such answer; 7 had no checkable rational witness from any solver | MISMATCH (wording; 7 is right for the stricter reading) |
| §5.1 | 32 failed sufficient TVD: 5 VERIFIED, 27 REFUTED | not_compared_groups | 5 / 27 | CHECKED |
| §5.1 | 5 both timed out on fixed grids | not_compared_groups (`tvd_under_cfl, grid`) | 5 | CHECKED |
| §5.1 | 20 UNKNOWN = 9 entropy + 2 positivity + 9 encoding error | `rerun_20261212T170849Z/RERUN.md` changed-verdict causes | 9 (Tadmor check divided by [v]) + 2 (g067, g094) + 9 invalid entropy pairs | CHECKED (counts) |
| §5.1 | "required division by a sum" | RERUN.md l.70–85 | division by the jump [v] | MISMATCH (wording) |
| §5.2 | 24 empty domains, both solvers valid on all | controls solver outcomes | 24 (holds, holds) | CHECKED |
| §5.2 | original checker on them: 12 VERIFIED, 8 UNKNOWN, 4 exceptions | controls (outcome, checker) | 12 / 8 / 4 | CHECKED |
| §5.2 | 6 undefined-expression controls, checker UNKNOWN in all six | same | 6 not_defined, all UNKNOWN | CHECKED |
| §5.2 | rerun of 516 changed 50; 30 controls + 9 entropy MALFORMED; 11 decided, no disagreement | RERUN.md full section | 50 = 30 + 9 + 2 + 9; "disagreements: none" | CHECKED |
| §5.3 | 107 inputs; 161 / 78 / 27 / 12 | refresh_tables asserts vs `lean_measured_b2cafbe.json` and `assurance_by_kind.tex` | equal | CHECKED |
| §5.3 | 51 Python only; 2 per cell; 8 monotonicity; 4 conditional; 2 + 3 the claim itself | assurance_by_kind.tex rows | 51; 2; 8; 4; local max principle 2 + positive depth 3 | CHECKED |
| §5.3 | 91 = 37 direct + 43 under λ>0 + 11 narrower | same | 37 / 43 / 11 | CHECKED |
| §5.3 | narrower: 8 exclude only ν=0; 3 LF positivity on [−1,1] | workshop supplement main.tex l.321–353 | 8 (5 positivity + 3 TVD) and 3 LF | CHECKED |
| §5.3 | 78 refutations = 47 + 7 + 24 | assurance totals | 47 / 7 / 24 | CHECKED |
| §5.4 | 14 sources screened | `benchmark/published/score.py` `pubAllSourcesSeen` | 14 | CHECKED |
| §5.4 | 64 claims in nine sources | results.json | 64 claims; 9 distinct sources | CHECKED |
| §5.4 | 102 eligible textbook entries excluded under a cap | `ADDENDUM_1B_FV.md` l.140 | "the 102 IN sentences outside the run set" | CHECKED |
| §5.4 | 125 readings: 111 agree, 8 differ, 6 open | results.json readings | 111 / 8 / 6 | CHECKED |
| Table 3 | 48/22/19/1/2; 27/20/20/0/0; 50/21/17/2/2; 125/63/56/3/4 | refresh_tables `check_main_table` | equal | CHECKED |
| §5.4 | one SSP claim without a tolerance | results.json GKS-10 | "no intended reading" | CHECKED |
| §5.4 | SSPRK(5,4): 0.377 (Table 6.1), 0.302 (p. 23); last coefficient −1e−15; C≈1.5082; /5 = 0.302, /4 = 0.377 | results.json GKS-16; `build_1b_ssp.py` l.55–56 | C in [~1.50818]; C/5 ≈ 0.3016, C/4 ≈ 0.3770; alpha 0.386708617503269 → …268 | CHECKED (book pages UNCHECKED, below) |
| §5.4 | Example 3.2: unreduced C = 0, forward Euler C = 1 | results.json GKS-13.R1/R2; build_1b_ssp.py l.66 | 0 and 1; (3.5) has u^{n+1} = 2u^n − u^(1) | CHECKED |
| §5.4 | Godunov residual ½√(u⁴/4) − u²/4 | results.json MFA-05.godunov evidence | same | CHECKED |
| §5.4 | open: GS TVD nonlinear flux; two SSP existence claims | results.json GS-01, GKS-14, GKS-15 | undecided | CHECKED |
| §7 | 3 verdicts assume strict convexity, all f = u²/2 | workshop supplement main.tex l.444–446 | 3 pinned VERIFIED, flux u²/2 | CHECKED |

Supplement. A helper session checked these against the same checkout and reran the cheap commands; we spot-checked
two against our own runs (the 7 non-rational cases and the MFA-10 witnesses).

| location | value in supplement | source | value in source | status |
|---|---|---|---|---|
| supp-proof:59–63 | 32 cells; negative tests rejected; `SignCover.*` lemmas; no `sorry` | `benchmark/sign_cover/lean_results.json`; `tools/sign_cover.py` generated preamble | 32 leaves; n0/n1 rejected; lemmas exist; no `sorry`/`axiom` | CHECKED |
| supp-proof:73 | median 22 s, max 709 s, 8 vCPUs | lean_results.json | 21.55 s, 709.3 s, 8 CPUs | CHECKED |
| supp-proof:63,73 | u7 2,291.7 s on 4 vCPUs | ASSURANCE_PIN.md | equal | CHECKED |
| supp-proof:69–71 | s0 statement; 11 polynomial facts; 11 test values | parametric record; `tests/test_monotone_sharp.py` | equal | CHECKED |
| supp-proof:71 | 2,976 checks; min partials 0,0,−3; ±a gives 6 each | `uv run --with sympy python …/rusanov_check.py` | "all 2976 checks passed"; −3; 6 and 6 | CHECKED |
| supp-proof:48–49 | MFA-10 witnesses 7791/40000→1541/8000, 2433/3200→60481/80000 | results.json; our checker runs at 1/2 and 1 | equal | CHECKED |
| supp-proof:66 | independent statement, `clean/Equiv.lean`, standard axioms | `research/next-paper/independent-target/` | equal, no `sorry` | CHECKED |
| supp-proof:66 | "with no network access" | same, clean-room section | network shared; none used | MISMATCH (overstated) |
| supp-audit | 107 / 278; Lean v4.30.0-rc1, Mathlib f369f66e; 20/60 min; 596/598 accepted; 598 at the later store; 600 files / 115 inputs | `lean_measured_b2cafbe.json`, `lean_measured_fee9d14.json` | equal | CHECKED |
| supp-audit | 17 = 8+4+5; 91 = 37+43+11; 53 = 2+51; 78 = 47+7+24; 37 / 43 = 30+13; narrower 4/2/2/2/1 | ASSURANCE_PIN.md; domain census; `tools/sign_cover.py table --check` ("up to date") | equal | CHECKED |
| supp-audit:27,30,32 | 50 superbee cells; axiom allowlist; rejudge 278, 144 + 17 | tests/test_limiters.py; lean_backend.py:22; p1-rejudge README | equal | CHECKED |
| supp-domain:3–37 | controls table; 227 specs / 471 rows unchanged; five boundary cases | RESULTS_FULL.md; nu_range_recount.json; tests/test_empty_domain.py | equal (the recount also has 3 "specs with an error" that the text omits) | CHECKED |
| supp-domain:39 | 18 vacuous successes before repair | `papers/scheme-claims/numbers.tex` | pin 19, later tree 18 | MISMATCH (tree not stated) |
| supp-domain:44 | ν−1>0 ∧ −ν>0 case | tests/test_identity_domain.py | case not found | UNCHECKED |
| supp-domain:50 | fault log has 46 entries | docs/FAULTS.md | 46 main-table rows + 1 pipeline row | MISMATCH (minor) |
| supp-domain:59 | replay "caught the bad refutation before output" | FAULTS.md:28 | wrong REFUTED was output, found when replay was added | MISMATCH (wording) |
| supp-domain:68 | J0b kept 963 of 963 | j0b_r2.json | 963 / 963 | CHECKED |
| supp-solver | 410 = 161 + 249; 414; 7 sat without rational model; 57 = 32+20+5; 21 timeouts, 11 retried; rerun 50 = 30+9+2+9; versions, CPU, times | full_rows.jsonl, RESULTS_FULL.md, RERUN.md | equal | CHECKED |
| supp-literature | 14 sources; 102 capped; 22/20/22 claims; 48/27/50 readings; 91/28/6; 2 prediction misses; SSP numbers | candidate files, build*.py, results.json, ADDENDUM_1B_SSP.md | equal | CHECKED |
| supp-index | 27 readings / 20 claims; SSP 17/2/2 + GKS-10 | results.json counts | equal | CHECKED |
| supp-reproduce:11–29 | `physverify.schemes` on `schemes/burgers-rusanov.json` (8 properties, 1/3); `local.json` at 1/2 exits 1 | ran | exit 0, 8 claims; REFUTED exit 1; VERIFIED at 1/3 | CHECKED |
| supp-reproduce:46 | `score.py --check` | ran | "ok", exit 0 | CHECKED |
| supp-reproduce:48 | `sign_cover.py table --store …` | tools/sign_cover.py | without `--check` it rewrites committed files | MISMATCH (should say `--check`) |
| supp-reproduce:70 | 27 → 36 → 47 kinds; 56 rows | docs/claim-kind-counts.md; numbers.tex | equal | CHECKED |
| supp-reproduce:72 | 18,744 / 25,111; judge 86 lines in 11 functions | numbers.tex | equal | CHECKED |
| supp-reproduce:72 | "149-line replay module" | `wc -l physverify/schemes/replay.py` | 253 lines (149 code lines) | MISMATCH (wording) |

## Claims

| claim (location) | evidence at d95dd932 | assessment |
|---|---|---|
| "we prove that the largest Courant bound … is 1/3" (abstract, §1, §4, §8) | Prop. 1 hand proof (we re-derived every step); Lean `u7_monotone3` (c = 1/3, every λ>0, cover and cell agreement in Lean) and `s0_monotonicity_sharp` (every c>1/3, λ=1). By hand only: c<1/3 by inclusion (trivial) and the scaling to every λ for the counterexample, which the text says | CHECKED. Proved, under the stated reading (local speeds, both triples in the same box at the same λ). Lean results are taken from records; we did not rerun Lean |
| "Lean checks that the 32 closed cells cover the box" (§4.3) | proofs/README.md l.42–50: whole-domain theorem that every point of the box lies on a cell | CHECKED |
| "Lean also checked … an independently written statement" (§4.3) | `research/next-paper/independent-target/` (`clean_iff_first`, `flagship_independent`, standard axioms) | CHECKED (records); isolation wording in supp-proof overstated (above) |
| Table 1 relation → verdict | `physverify/schemes/claims.py` l.365–367 `_POLARITY` | CHECKED |
| "Solver results supported 428 verdicts and contradicted none" (§5.1) | DISAGREEMENT 0 | CHECKED |
| "Before the experiment we fixed the generator and comparison rules" (§5.1) | results_full.json `prereg_order`; checked by `tests/test_differential.py` | CHECKED (as recorded) |
| Solver comparison scope | the 486 cases are generated perturbations of 8 templates, not a sample of real claims; the text says this | fair |
| §5.3 evidence levels | eight "Lean proved monotonicity on the full domain" are the u0–u7 units; the four conditional and the eleven narrower statements are flagged as such | CHECKED; no overclaim |
| 125-reading totals (111/8/6) | 27 of the 125 readings (19 stage 1, 8 FV) are "trivial" identities in results.json; the paper pools them without saying so | mixes populations (minor); claim-level 56/3/4 is the cleaner figure and is the headline |
| "56 agreed / 3 discrepancies / 4 open of 63" | 64 claims minus GKS-10 (no selected reading), disclosed | CHECKED |
| SSP discrepancy: "0.377 in Table 6.1 and 0.302 on p. 23" | rests on page images of a paywalled book; we could not open it | UNCHECKED (book not accessible) |
| MFA-10 discrepancy "unstated CFL bound" | notes p. 39 Eq. (4.10), p. 50 Sec. 4.4.4, p. 51 "a CFL condition like (4.10)", Def. 4.6 p. 49 | CHECKED (PDF fetched) |
| §2.2 "requires at least one step at which the original flux is defined"; [0,0] fails for LF but is admissible for upwind | design statement; not run | UNCHECKED (not run) |
| §7 "divisors are generally limited to monomials" | not checked | UNCHECKED |
| §7 batch-runner defect, filters "reject the forms we tested" | `papers/scheme-claims/main.tex` Fault 4 (l.3394–3406) | CHECKED; honest (deny-list, no proof of isolation) |
| §7 three verdicts assume strict convexity | workshop supplement l.444–446 | CHECKED |
| README "Compiling requires no network access" | true for a full TeX Live; tectonic fetched packages | n/a for the stated toolchain |

## References

All citation keys resolve. The main paper's 28 cite commands use 29 distinct keys, all in `references.bib`;
`paper.aux` has 29 `\bibcite` lines; `paper.blg` has no warnings; the log has no undefined citation. No date falls
after 2026-12-15. Every entry has a year and a venue, and every article has pages.

| key | finding | status |
|---|---|---|
| laxwendroff1960, laxrichtmyer1956, crandallmajda1980, harten1983, sweby1984, tadmor1987, farkas1902, mcconnell2011, lean4, mathlib2020, z3, cvc5, beer2001, laurel2025phocus, nodepy2020, hueckelheim2017, wirth1980, ganzha1999, tekriwal2021 | volume, pages, year and DOI match Crossref, OSTI or arXiv | CHECKED |
| rusanov1961 | entry is the 1962 English translation (DOI matches); key says 1961 | CHECKED (cosmetic) |
| martin2012 | DOI matches; Crossref issue date 2011 (print 2012) | CHECKED (minor) |
| gks2011 | book data matches Crossref 10.1142/7498; locators Table 6.1, p. 23, Example 3.2 (p. 26), p. 84 not checked | entry CHECKED; locators UNCHECKED |
| mishranotes2023 | Sec. 4.4.4 (p. 50), p. 39 Eq. (4.10), Def. 4.6 (p. 49), p. 51 all as cited | CHECKED |
| shockconfidence2025 | arXiv metadata matches; author field names blocked people (known) | CHECKED; blocked-word issue known |
| leveque2002 | well known; not looked up | UNCHECKED (not looked up) |
| hongliskasteinberg1997, boldo2010, harrison2007, solovyev2013 | look right; not looked up | UNCHECKED (not looked up) |
| bernstein-farouki2012, dreal2013 | never cited (not printed) | harmless |
| supplement | no `\bibliography`; cites by a source-key table in supp-index.tex. Six of its keys (GS, T84, LV92, TORO, HES, GST) are not in references.bib; LV92 has no publisher | note |
| style | journal abbreviations inconsistent; some entries use initials only | nit |

## Test suite

We ran the merge-gate command `uv run pytest -q tests/ --ignore=tests/test_lean.py` on a clean checkout of the PR
revision at `/tmp/pr1-test` (office detach; 1 h 09 min). Result: **6 failed, 9499 passed, 18 skipped,
2 xfailed.** To separate the causes, we reran the failing files on a checkout of the parent `bbf70288` at
`/tmp/pr1-base`, and on our worktree (main).

| test | PR revision | parent, same /tmp layout | main worktree | cause |
|---|---|---|---|---|
| `test_docs.py::test_the_front_page_stays_short` | fail (271 > 268) | n/a | pass | **the PR** (3 README lines) |
| `test_partial_domain_lists.py::test_the_partial_domain_lists_are_the_scripts` | fail ("differs") | pass | pass | **the PR**: scheme spec count 189 → 191 (we confirmed by running the script and diffing) |
| `test_exec_r2_manifest.py::…[gimli-org__pyGIMLi]`, `…[idaholab__moose]` | fail | fail | pass | checkout location under /tmp, not the PR |
| `test_anuga_ct_r7.py::test_helpers_fresh_build_matches`, `test_anuga_ct_r7_phase_a.py::test_phase_a_fresh_run_against_shipped_wheel` | fail | n/a | fail | known environment failures on main |

Also run on main: `tests/test_commits_on_history.py` passes (this file writes no hex id after the word "commit").
This branch adds only this file, under `research/`, so the gate result for this branch is that of main.
