# Review round 2: text changes after a blind PC review

- **Reviewer:** OpenAI Codex, model gpt-6.3-astra, effort high, in a clean room (sources only, no repository).
- **Brief:** blind hostile programme-committee review of the workshop paper and its supplement.
- **Input:** 14 source files of `papers/workshop-exact-checker/` and `papers/workshop-exact-checker-supplement/` at
  main `cda60e70`.
- **Score:** 2/5 (weak reject), confidence 4/5.
- **The review:** `REVIEW_R2_codex.json` (fields `review`, `weaknesses` W0-W24, `overclaims` O0-O12, `top5`). The
  copy was transcribed with the Read tool, because the session could not copy files from outside the worktree.
  Its sha256 is `6f2725577debbd0c2bd96e106a07ba35c5f3de0f0176e374d5034488698edddd`; check it against the original
  in the office's `state/clean/w1360/review.json`.

Line numbers below are those of the files after this round. "Paper" means `main.tex` or `published_slot.tex` in this
directory. "Supp" means `papers/workshop-exact-checker-supplement/main.tex`.

## Scope and constraints

- Text only. No code, store, generated table or number value was changed. The FROZEN pin (`9118095f`) is unchanged.
- Not ours: the assurance subsection, Table `tab:assure` and the level counts of Supplement D (another worker is
  changing them), and the Table 1 denominators.
- **Page count.** Before: 6 pages, with 0.08 pages free before the end of page 6 (`build.sh`). After: 6 pages, with
  0.01 pages free. The fonts and margins are unchanged; the room came from cuts. The supplement builds at 15 pages.
- **Cuts made for room.** None of them loses a caveat; each item is still in the supplement.
  - The Julia-source-reader paragraph of Section 5 (J0b, 963 cases) is gone; the brief allowed this cut. The
    paper keeps one line saying faults (8)-(12) are in a prototype reader outside this paper. Supplement F keeps
    the full J0b caveat.
  - Table 2 (the per-kind rerun table) is gone. Section 4.2 keeps the totals, and Supplement C holds the full
    per-kind table, which was already there.
  - The printed "Simplest counterexample at CFL 1" (`\RusanovExample`) is gone. Section 3 keeps the checker's c = 1
    counterexample, and Supplement B prints the example.
  - The parametric Python check of the sharp bound (`sharp.facts`) is gone; it is in Supplement B.
  - The planner-failure detail of Section 4.4 moved to Supplement G.
  - Two Result sentences of Section 4.1 were shortened; they are in full in Supplement G.
  - The list of lambda restrictions in Section 5 was shortened; it is in full in Supplement F.
  - The vacuous-truth explanation was repeated three times (abstract, intro (b), Section 5). The copy in Section 5
    is gone.
- **Paper numbers.tex.** Because of the cuts the paper no longer prints six keys: `ecj0b.rtwos.{refused,ec,yes,kept}`,
  `sharp.facts`, `lean.pin.{tactic,heartbeat}`. Their lines were dropped from `papers/workshop-exact-checker/numbers.tex`.
  The file was written as `sync_numbers.Paper().render()` gives it at the frozen pin (write mode refuses on a frozen
  paper). No value changed and no line was added. `sync_numbers.py --check` passes.
- **Table renumbering.** With Table 2 gone, the assurance table is now the paper's Table 2. Supplement A, C and D
  named it "the paper's Table 3", and three cross-references were updated: Supp lines 115, 242 and 312 (the
  caption). Two of these lines are in Supplement D, which another worker is editing, so a trivial merge conflict
  is possible there.
- **Frozen copies left as they are.** `rusanov_prop.tex` (the supplement's copy of `proofs/rusanov_prop.tex`) and
  `p1_eval_table.tex` are checked against the pinned commit. The text of O8 and of W20 inside them therefore cannot
  change while FROZEN exists. Both fixes were made in non-frozen text instead (see O8 and W20 below).
  `proofs/rusanov_prop.tex` line 3 still says the paper prints `\RusanovExample`. It is a comment in a file that
  is copied, so the same constraint applies.
- **Test change.** `tests/test_workshop_exact_checker_numbers.py::test_the_caveats_that_must_stay_in_the_paper`
  guarded the J0b sentence in the paper. It now guards the remaining one-line pointer. The J0b caveat itself is
  still asserted in the supplement by `test_cut_caveats_survive_in_the_supplement`.
- **Not reverted on purpose.** Round 1 (N1) put the prior-tool list (Phocus, the DSL pipeline, CAD, NodePy) in the
  introduction, and it stays there.

## Disposition

| Item | Disposition | What changed, or why not (evidence) |
|---|---|---|
| W0 contract (zero step, extension) | adopted | New paragraph "What a kind quantifies over", Paper l.183-190. A CFL kind quantifies over states and every lambda > 0. A nu-range kind is decided on the polynomial extension. A VERIFIED also needs an admissible step (the lambda restrictions share a point; at a one-point range the denominators are non-zero). Example: Lax-Friedrichs positivity is VERIFIED on [-1,1], with nu = 0 meaning the extension (u_{i-1}+u_{i+1})/2, and ill-posed on [0,0]. The paragraph also names the solver convention (drops lambda poles, `benchmark/differential/ENCODING.md` item 1), the Lean convention (lambda > 0) and the pin (before the common-point check, `742a2b37` of 2026-12-13). Verified by running the checker on `schemes/advection-lax-friedrichs.json` (positivity VERIFIED on [-1,1]) and on a copy with `positive_cfl` [0,0] in /tmp (MALFORMED: "they leave only lam = 0, where 2 * lam is 0"). |
| W1 audit of the 91 writer statements | not ours | evidence. |
| W2 the 54 replayed refutations | not ours | evidence. |
| W3 rejudge the pin | not ours | evidence. |
| W4 the 32 sufficient-test cases | not ours | evidence (Table 1; another worker). |
| W5 rerun denominators | not ours | evidence (Table 1; another worker). |
| W6 SSPRK(5,4) enclosure input | adopted | Supp l.577-586. The enclosure comes from claim `GKS-16`, readings `.lo` and `.hi` (specs `benchmark/published/specs/1b_ssp/gks11-ssprk54-ge-1_8825.json` and `-lt-1_8875.json`). Those specs use the book's Shu-Osher coefficients with the last alpha of the last row lowered by 1e-15 (0.386708617503269 -> ...268), the same adjustment as the named method `ssprk54` (`claims_1b_SSP.json`, `choices`). They read 0.377 as rounded, giving the conjuncts C >= 1.8825 (REFUTED) and C < 1.8875 (VERIFIED). The UNKNOWN is a different reading, `GKS-09.printed` (spec `gks11-ssprk54-printed-ge-1_5075.json`), whose last row sums to 1 + 1e-15. Source: `benchmark/published/run/results.json`. The paper's item (2) says "with the last one lowered by 10^-15". |
| W7 aggregation rule; frozen vs coded later | adopted-modified | The Table 3 caption gives the rule ("A claim agrees if all of its intended readings do (coded after the run)"). The slot text separates frozen from coded later (`published_slot.tex` l.11-14). Supp l.532-537 gives the rule for conjuncts, alternatives and instances, says an agreeing instance shows only compatibility, and notes that one claim has no intended reading. The descriptive counts were already in the table per block; no pooled 56/3/4/1 row was added, because `RESULTS.md` pools nothing on purpose (Supp, "Counts"). |
| W8 purposive selection | adopted | Slot l.6-14: "A purposive demonstration on our own readings, not a sample". The first section was chosen for the Rusanov sentence, and the cap left 102 in-scope textbook rows out (`\pubFVCandNotRun`, `published_numbers.tex`). New Supp paragraph "Selection" (l.~507) reserves blind selection and specialist adjudication for future work. Source: `benchmark/published/PREREG.md` l.40-45. |
| W9 isolation check of the flagship theorem | not ours | evidence. The Lean paragraph now states the harness caveat; see O7. |
| W10 distinct updates in the generated set | not ours | evidence. |
| W11 per-cell level mapping | not ours | evidence (assurance; another worker). |
| W12 "audited runs" | adopted-modified | Paper l.426-430. "Audited runs" is replaced by the actual basis: the fault log's "Seen by a user" column (`docs/FAULTS.md`) records what the tool said while each fault was there. Beyond the empty-domain family it records no wrong final VERIFIED/REFUTED. Fault (3) was caught by the replay before output. "We have not re-run every earlier run after each fix." Supp F l.395-398 says the same. The per-run counts of rejected candidates the reviewer asks for are evidence work and were not made. The Julia-reader paragraph was cut (see Cuts). |
| W13 define H, lambda, the two-state quantifier, None | adopted | Paper l.144-148: H, lambda = dt/dx and "for every lambda > 0 and all states u <= v whose components all satisfy lambda abs(f'(u_j)) <= c, H(u) <= H(v)", before the listing. l.159: `None` means the registry links no generic Lean theorem (Section 3 proves one instance). To save a line, the `params` line of the listing is dropped and the text says so ("verbatim but for the layers and params fields"). |
| W14 spec scope | adopted-modified | Paper l.137-141: flux form "as here"; otherwise the update or Runge-Kutta coefficients; "the checks support less than parses"; SSP expanded. Not done for lack of room: the M = max(...) display next to the sqrt code. The 47/36/56 counts are covered by the population key (W23) and Supp E. |
| W15 TVD definition; failed sufficient test | adopted-modified | TVD is defined in the intro (Paper l.105). Paper l.196-197: a failed Harten test (SUFFICIENT) leaves TVD open, and a grid on which the variation grows (NECESSARY) refutes it. A full worked judge trace with prerequisites did not fit. |
| W16 the two c = 1 theorems | adopted | Paper l.244-246 names their conclusions: H is not monotone on B_{lambda,1} for some lambda > 0 (proved at a rational witness), and the square roots' arguments are non-negative. Record: `papers/scheme-claims/lean_measured_b2cafbe.json`, unit `schemes/broken-burgers-rusanov-wide-cfl.json`, theorems `s0_monotonicity_ref` and `s0_monotonicity_ref_sqrt` (statement form in `physverify/schemes/lean_cert.py::refutation_obligations`, monotonicity branch). l.254: the c = 334/1000 and 1/2 refutations are "not replayed in Lean". No Lean store holds those bounds, and the published run used no `--lean` (`run/RUN.md`). |
| W17 Lax-Wendroff as conditional | adopted | Paper l.105-108: if a conservative, consistent scheme converges boundedly a.e., the limit is a weak solution; under their hypotheses monotone schemes converge to the entropy solution; "The checker tests such premises, not these theorems." |
| W18 exactness = arithmetic on an encoding | adopted | Paper l.123-127, contribution (2): "incomplete exact checker"; "Exactness is of the arithmetic on our encoding of a claim; that prose, registry entry, checks and Lean statements say the same thing is trusted, not checked." |
| W19 Burgers c = 0 with u/u regression | not ours | evidence (a test proposal, not a reported fault). |
| W20 Lean times in the eval table | adopted-modified | The generated `p1_eval_table.tex` is a frozen copy and its template was not touched. Paper l.386-389 calls the times "the 8 cell-and-cover files of the whole-domain level ... after the pin (one per unit, a benchmark copy of Rusanov's spec included)" and says the gluing files are timed apart and the differential test and the published run used no Lean. Supp C l.245-251 says the same: the column is not a replay of these cases; times from `benchmark/sign_cover/lean_results.json`; gluing timed in `lean_gluing_results.json` (per-file `seconds`), not in the column. The times were not moved into the assurance paragraph, which another worker owns. `benchmark/differential/p1.py` shows Lean never runs in the rerun (`_lean_statements` stubs `check_batch`). |
| W21 class kinds outside the evaluation | adopted | Paper l.173-175: "(trusted Python; untested by the differential test)". Supp E item 3 already records that no class kind was tested. |
| W22 plain-language sign cells | adopted | Paper l.111-116: the viscosity is the local wave speed, which changes with the state, so the checker splits state space (not the mesh) into sign cells where signs and the larger speed are fixed. The bound 1/3 is "we supply", and sharpness is "our proof, with a witness Lean checks". |
| W23 population key | adopted-modified | Paper l.340-342: the differential numbers count cases, Section 4.3 counts verdicts of the pinned run (all layers, copies counted apart), Section 4.4 counts theorem files, Section 4.5 counts readings and claims. How the pin was selected belongs to the assurance subsection (another worker). |
| W24 Lean proof of signed-nu Lax-Friedrichs | not ours | evidence. |
| O0 assurance table labels | not ours | assurance table (another worker). |
| O1 "proven (Lean)" label | adopted | Paper l.224-228: "the tool's name for an exact scheme verdict where one deciding check and all its requirements have accepted theorems (else exact): Lean replayed those generated obligations. Still trusted: that cells cover the domain, that the statement's range is the claim's, and unformalised theorems a row cites." |
| O2 abstract counts | adopted | Abstract: of 486, 428 agreed, 1 only on a weaker sentence, 57 not compared, none disagreed. Apart from these, VERIFIED on 12 of 24 deliberately empty controls with both solvers agreeing, plus 6 undefined-term controls; all 30 ill-posed now. Every number is an existing key (`diff.agree`, `diff.weaker`, `diff.notcompared`, `diff.empty.domain.agree`, `diff.empty.domain`, `diff.undefined`, `diff.empty`). Cross-checked against `benchmark/differential/results_full.json` (`summary.compared.parts`: agreement 428, weaker 1, not compared 57; `summary.emptying`: 30 cases, 12 agreements with a wrong VERIFIED). |
| O3 the published "three" | adopted | Abstract: "We froze 125 readings of 64 published claims with predicted verdicts before the run; on the intended readings, coded after it, 3 claims disagree with their source: a counterexample to our reading of an unquantified sentence, a table entry and a convention." The slot names the three kinds at l.39-51. Sources: `results.json` (`MFA-10`, `GKS-16`, `GKS-13` disagree; `GKS-10` has no intended reading). |
| O4 Rusanov source sentence | adopted | Slot l.39-46 calls it "a counterexample to one plausible reading", adds that the local wave speed varies with the data, that "the sentence lacks that qualification" and that "the smaller constant 1/3 holds". Supp l.595-601 replaces "we classify ... as errors of the source" with three kinds: a counterexample to one plausible reading plus a missing qualification (not called an error), a table discrepancy on our reading of the column, and a convention. |
| O5 "known gaps are closed" | adopted-modified | Paper l.180-182: "the inputs that exposed its known gaps no longer give VERIFIED; a domain it can show neither empty nor non-empty gives UNKNOWN". Supp G l.466-469 adds the three outcomes (MALFORMED / kept with a point or an exact decision / UNKNOWN). Section 5 already lists the two lambda reproducers apart from the identity-domain and SSP-at-0 gaps. |
| O6 numeric JSON rounding | adopted | Paper l.140-141: "Exact constants are strings ("1/3"): the JSON parser may round a number". The Fig. 1 caption reads "On exact paths, up to the certificate, ... exact Python arithmetic after parsing". Verified in `physverify/schemes/__init__.py::exact_numbers` (floats re-read through their decimal text after the JSON parser) and Supp F fault (7). |
| O7 "Acceptance guarantees" | adopted | Paper l.389-393: acceptance "is what we observed under our batch harness" (elaboration without error, `#print axioms` lists only the three standard axioms). "We trust the statement writer, the naming of the declaration checked and the harness's report; its deny-list refuses the proof forms we tried (fault (4)), with no general isolation proof." |
| O8 `rusanov_prop.tex` l.70 attainment | adopted-modified (reviewer correct; frozen file unchanged) | See the sympy check below. At (-c, c, -c) the slope from inside the box in y is 1 - c; 1 - 3c is the outward slope, outside the box. At (-c+e, c, -c+e) the inside slope is 1 - 3c + e. Part (i) uses only the lower bound and part (ii) the finite pair, so the proposition is unaffected. The sentence at `rusanov_prop.tex` l.70 is in a file the supplement copies, and the copy is checked against the frozen pin, so it cannot change while FROZEN exists. Fixed instead in the paper's proof sketch (Paper l.270-273) and in a note after the proof in Supp B (l.153-163). |
| O9 QE / delta-complete related work | adopted | Paper l.456-460: restricted to a claim encoded as a first-order sentence over the reals with domain guards; SMT solvers decide when they return sat or unsat rather than unknown; dReal answers unsat for the sentence or delta-sat, which holds only for a weakened sentence. Table 4 footnote i matches. |
| O10 witness column | adopted | Table 4 caption: "Ex.: exact arithmetic (ours: on exact paths). Wit.: a counterexample with each refutation returned." Footnote m reads "Lean checks selected obligations (Section 4.4); many verdicts have none". |
| O11 published-run tree and commit | adopted | Supp H "What was frozen, and when" (l.495-505): the claims files were frozen 2026-12-12 at 16:04:15Z, 18:59:39Z and 19:08:11Z (`frozen_utc` and `base_commit` in `claims*.json`), and the run happened 2026-12-12 23:54:26Z-23:54:59Z from main `43ce83c7` with checker tree `7d0ca010` (`run/RUN.md`). `score.py` was first committed 2026-12-13 00:01Z (`git log`), and the later fixes `742a2b37`, `2387d424`, `ee4debb8` are all dated 2026-12-13. Paper l.135-137 puts the runs in order: Lean pin b2cafbe (2026-11-28), differential run (1 Dec, Supp E), rerun and published run (both on tree 7d0ca010, 12 Dec), then the domain fixes (13 Dec). |
| O12 abstract "incomplete exact checker" | adopted | Abstract: "an incomplete exact checker: on supported, well-formed input it answers ... in exact rational arithmetic, with exact evidence for each refutation; ill-posed input is reported apart. Lean checks selected generated obligations." The Rusanov theorem at 1/3 is named as the full instance ("Lean proves the update monotone at 1/3"). |

## O8: the sympy check

`uv run --with sympy python /tmp/w1363_o8.py`. G is the scaled update of `rusanov_prop.tex`. G is piecewise
quadratic in y, so the exact one-sided derivative is 2q(h) - q(2h) for the difference quotient q at h = 1e-6
(exact rationals). The script:

```python
import sympy as sp
x, y, z = sp.symbols("x y z", real=True)
M = lambda p, q: sp.Max(sp.Abs(p), sp.Abs(q))
G = y + sp.Rational(1, 4)*(x**2 - z**2) + sp.Rational(1, 2)*M(y, z)*(z - y) - sp.Rational(1, 2)*M(x, y)*(y - x)
def one_sided(g, y0, side, h=sp.Rational(1, 10**6)):
    q = lambda t: (g.subs(y, y0 + side*t) - g.subs(y, y0)) / (side*t)
    return sp.nsimplify(2*q(h) - q(2*h))
```

Output:

```
c=1/3: at (-c,c,-c) inward d/dy = 2/3 [1-c = 2/3]; outward (outside the box) = 0 [1-3c = 0]
   eps=1/12: at (-c+eps, c, -c+eps) inward d/dy = 1/12 [1-3c+eps = 1/12]
   eps=1/6: at (-c+eps, c, -c+eps) inward d/dy = 1/6 [1-3c+eps = 1/6]
c=1/2: at (-c,c,-c) inward d/dy = 1/2 [1-c = 1/2]; outward (outside the box) = -1/2 [1-3c = -1/2]
   eps=1/8: at (-c+eps, c, -c+eps) inward d/dy = -3/8 [1-3c+eps = -3/8]
   eps=1/4: at (-c+eps, c, -c+eps) inward d/dy = -1/4 [1-3c+eps = -1/4]
c=1/5: at (-c,c,-c) inward d/dy = 4/5 [1-c = 4/5]; outward (outside the box) = 2/5 [1-3c = 2/5]
   eps=1/20: at (-c+eps, c, -c+eps) inward d/dy = 9/20 [1-3c+eps = 9/20]
   eps=1/10: at (-c+eps, c, -c+eps) inward d/dy = 1/2 [1-3c+eps = 1/2]
```

`papers/scheme-claims/paper_numbers.py::rusanov_sharp_family` computes "dH/du_i at c" at (-c, c, -c) with a forward
difference in u_i, which is the outward slope. That is consistent with the above, and it is not a printed claim of
this paper.

## Where the printed numbers come from

Numbers through `\rn`, `\rv` and `\pub...` come from `numbers.tex` and `published_numbers.tex`, as before. Every
other value added in this round, with its committed source:

- Commits and the tree, 2026-12-12 times, 43ce83c7 and 7d0ca010: `benchmark/published/run/RUN.md` and the comment
  in `published_numbers.tex`.
- Freeze times and base commits: `frozen_utc` and `base_commit` in `benchmark/published/claims.json`,
  `claims_1b_FV.json` and `claims_1b_SSP.json`.
- The score.py date: `git log benchmark/published/score.py` (d84e55e5).
- The fix dates: `git log -1` of 742a2b37, 2387d424 and ee4debb8.
- "1 Dec" for the differential run: Supp E (`docs/claim-kind-counts.md`).
- 1e-15, 0.386708617503269 and 1.8825 / 1.8875 / 1.5075 / 1.5085: the spec files and `claims_1b_SSP.json`
  named above.
- 1 - c, 1 - 3c and 1 - 3c + e: the derivation above.
