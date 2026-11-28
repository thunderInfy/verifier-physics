# w0180: Lean replay of tvd_monotone_class instances; MALFORMED verdict fix; judge transcripts

Branch `work/w0180-lean-replay-of-tvd-monotone-class-instan`, rebased onto current main `557dc0e` (main gained
the bench v4 files while I worked; nothing of mine overlaps them). Not pushed.

Hashes: the rebase renamed my commits. The measured store and the transcript sidecars were made before it and
name the old hashes; they are tied to the code by git object ids, which the rebase kept. Old -> new:
`c42b5bb` -> `3fa9c2c` (example theory), `abb0f91` -> `392c3ff` (the MALFORMED fix), `991f974` -> `0830584`
(the Lean emitter, the measured commit).

## 1. Lean replay of `tvd_monotone_class`

### What Lean checks now, and what stays in Python

For every spec whose `tvd_monotone_class` check is VERIFIED, the scheme layer now emits one Lean theorem through
the existing path (`lean_cert.certify` -> `lean_backend.check_batch`, measured by `measure_lean.py`):

- Statement (trusted, `lean_cert.class_statement`): the class claim itself under the spec's own conditions.
  For all real parameters (the spec's extra ones such as L1, L2, then lam and the four bounds) that meet every
  condition, every grid size N, every flux `F : R -> R -> R` with `Harten.FluxBounds F a_lo a_hi b_lo b_hi`
  and all periodic data u: `TV (consStep F lam u) <= TV u`. The four inequalities of the class theorem are
  not in the statement, so the proof has to derive them.
- Proof (untrusted, `lean_planner.class_proof`): `exact Harten.tvd_monotone_class_meaning` with K := the
  conjunction of the spec's conditions, and its hypothesis `hK` proved by four `linear_combination` lines, one
  per target. The coefficients are the Python certificate's multipliers, written out; a product row is
  `mul_nonneg h_i h_k`, an equality row enters with coefficient `-y * factor`. No `linarith`, `nlinarith`,
  `positivity`, `norm_num` or `simp` is called by the proof text. (`linear_combination` itself closes its goal by
  ring normalisation and a sign check on the coefficients and the constant remainder; that is a check of the
  given combination, not a search for one.)
- A VERIFIED whose theorem is accepted gets the guarantee `proven (Lean)` on the check and on the claim, with
  `lean_check: monotone_class` and `lean: "1 theorems accepted"`, as the other kinds. Lean never changes a status.

Still Python: finding the certificate (the exact LP in `exactlp.py`), deciding VERIFIED / REFUTED / UNKNOWN,
parsing the spec's condition strings into polynomials (the Lean hypotheses are written from those parsed
polynomials in normal form, e.g. `0 <= -1 * v_L1 * v_lam + -1 * v_L2 * v_lam + 1` for `lam*(L1 + L2) <= 1`),
and the REFUTED and UNKNOWN paths (unchanged). The reading "difference quotients of F within the bounds" is
`Harten.FluxBounds`, as before.

### Strict inequalities and equalities

A strict condition (`<`, `>`) is a strict hypothesis of the Lean statement (`0 < p`), so the statement is the
spec's class and not a larger one. The certificate only ever uses the relaxed form (the LP relaxes strict rows),
so the proof takes `le_of_lt` of each strict hypothesis and uses that. This is sound: the strict class is inside
the relaxed one. An equality condition is an equality hypothesis (`p = 0`); its rows (the equality, the equality
times an affine condition, the equality times a variable) may carry multipliers of either sign, which
`linear_combination` accepts for equalities. Tested in Lean with a spec that has three strict conditions and two
equalities (`tests/test_lean.py::test_monotone_class_replays_in_lean`).

### Per spec

| spec | check | Lean theorem (store sha) | status | axioms |
|---|---|---|---|---|
| `benchmark/classes/monotone-flux-class.json` | VERIFIED | `s0_monotone_class` (`82ec1d4ba7536f4bf8e1`) | accepted, 3.46 s | propext, Classical.choice, Quot.sound |
| `benchmark/outside/posthoc_tvd/monotone-flux-class.json` | VERIFIED | same text, same sha | accepted | same |
| `benchmark/outside_v2/posthoc_tvd/monotone-flux-class.json` | VERIFIED | same text, same sha | accepted | same |
| `benchmark/outside_v3/specs/three-point-monotone-flux-class.json` (behind am257:09) | VERIFIED | `s0_monotone_class` (`4602174c4f60edd6834d`) | accepted, 4.6 s | propext, Classical.choice, Quot.sound |
| `benchmark/classes/broken-monotone-flux-class-wide-cfl.json` | REFUTED | none (no theorem is stated) | exact, as before | n/a |

The first three specs have the same conditions, so they give the same file and one measured theorem; the store
keys theorems by the sha of the compiled file, and every theorem of a one-spec run is tagged `s0`. Lean's own
lines, from the store: `'s0_monotone_class' depends on axioms: [propext, Classical.choice, Quot.sound]` for both.
The registry run again reports `PhysVerify.Harten.tvd_monotone_class_meaning` on the same three axioms.

The v3 spec's theorem, as compiled:

```lean
theorem s0_monotone_class : ∀ (v_lam v_a_lo v_a_hi v_b_lo v_b_hi : ℝ), 0 ≤ (v_a_lo) → 0 ≤ ((-1 : ℝ) * v_b_hi) → 0 ≤ (v_lam) → 0 ≤ ((-1 : ℝ) * v_a_hi * v_lam + v_b_lo * v_lam + (1 : ℝ)) → ∀ (N : ℕ) [NeZero N] (F : ℝ → ℝ → ℝ), PhysVerify.Harten.FluxBounds F v_a_lo v_a_hi v_b_lo v_b_hi → ∀ u : ZMod N → ℝ, PhysVerify.Harten.TV (PhysVerify.Harten.consStep F v_lam u) ≤ PhysVerify.Harten.TV u := by
  intro v_lam v_a_lo v_a_hi v_b_lo v_b_hi h0 h1 h2 h3 N _ F hF u
  exact PhysVerify.Harten.tvd_monotone_class_meaning (α := ℝ) (N := N)
    (K := fun (v_lam v_a_lo v_a_hi v_b_lo v_b_hi : ℝ) => 0 ≤ (v_a_lo) ∧ 0 ≤ ((-1 : ℝ) * v_b_hi) ∧ 0 ≤ (v_lam) ∧ 0 ≤ ((-1 : ℝ) * v_a_hi * v_lam + v_b_lo * v_lam + (1 : ℝ)))
    (by
      intro v_lam v_a_lo v_a_hi v_b_lo v_b_hi hk
      obtain ⟨h0, h1, h2, h3⟩ := hk
      refine ⟨?_, ?_, ?_, ?_⟩
      · linear_combination (1 : ℝ) * h2
      · linear_combination (1 : ℝ) * (mul_nonneg h0 h2)
      · linear_combination (1 : ℝ) * (mul_nonneg h1 h2)
      · linear_combination (1 : ℝ) * h3
    )
    ⟨h0, h1, h2, h3⟩ hF u
```

### Tests

Fast suite (`tests/test_harten_class.py`, no Lean):
- every dev spec with a VERIFIED class claim gets exactly one theorem with the expected statement shape;
- strict and equal conditions are kept as such in the statement;
- **multipliers are exactly the Python ones**: each target's line is one `linear_combination` with one term per
  certificate multiplier, in the certificate's order, each term equal to `rat(y) * <the row's proof>`; the row
  proofs are checked against `harten_class.products` (a `mul_nonneg h_i h_k` row is the product of conditions i
  and k); the proof text contains no search tactic;
- **negative**: with the CFL condition dropped (REFUTED), with twice the CFL bound (REFUTED) and for a class
  with no certificate (UNKNOWN), `certify` states no theorem even against a fake Lean that accepts everything,
  and status and guarantee are unchanged;
- with a fake Lean that accepts or rejects, the label is `proven (Lean)` or stays exact Python.

Lean suite (`tests/test_lean.py -k monotone_class`), run against lean-build: the four dev specs and the
strict/equality spec are accepted on the standard axioms; a wrong multiplier, a dropped row and a swapped
product row are each rejected by Lean and the verdict keeps VERIFIED with its exact-Python label. All passed
(see "Test results").

### Measured run

`papers/scheme-claims/lean_measured_991f974.json`, full set re-run on lean-build (GCP e2-standard-8), one Lean
process per theorem, 6 in parallel, 2026-11-28 (jobs 21:56 to 22:11 UTC; no timeout, no retry needed).

| | previous store on main (`fdcdddd`) | new store (`991f974`) |
|---|---|---|
| specs | 123 | 131 (+8 class specs, kind `classes`) |
| distinct theorems | 684 | 686 |
| accepted | 684 | 686 |
| rejected / error / timeout | 0 / 0 / 0 | 0 / 0 / 0 |
| registry meaning theorems | 16/16 | 16/16 |

All 684 theorem files of `fdcdddd` are in the new store (same shas) and accepted again; the two new ones are the
class theorems above. Every claim's (verdict, guarantee) of the 123 shared specs is unchanged. Measured commit
`991f974153f03c976e1b28dce5820381df20c4b6` (now `0830584` on the rebased branch, same trees); Lean `leanprover/lean4:v4.30.0-rc1`, Mathlib
`f369f66ea08e49c46a2fffaceb6699e6bef11555`; key trees:

```
lean                                    45be5a936fbb04faf2df5ae1d0d35d6917e39185
physverify/lean_backend.py              24d3d53dd4939d0c90e2581b54c3d9e20ce0c3b1
physverify/schemes                      7421adebbbede548f6a59d1f4e71a2e809e12ba8
physverify/tools                        5c01b8b88325d2f3cd17c59216e8715ddf72e5ad
physverify/variational.py               0ce2c276d9480ac6ed23162775bfbbb5e7caaa4b
physverify/kernel.py                    9dfa2c8756ba702a872633079d53483f74f2a8cb
physverify/expr.py                      fea19c916ad076967d9b06d0ac6cd1d9a8e6b922
physverify/derivation.py                adc3374cf5ec564c3e448d22b00c62420d970f91
physverify/reconstruction.py            bf8e912b3f207239c840e9a3982453cfc6c84297
physverify/reconstruction_lean.py       7e6566fcda02b7f50cd8f3e4f7ce6817288652fc
physverify/reconstruction_planner.py    96d37afb3877200279cad27739b9c2b2435b820d
```

`lean/` is unchanged (no new Lean library code was needed). Later commits on the branch do not touch a key path.
lean-build was released after every session. After the last one, `gcloud compute instances describe` returned
`TERMINATED` (23:08 UTC) and the lease directory was empty.

### Paper (papers/scheme-claims)

One passage of Section sec:v3 changed (the trust sentences after "That theorem is proven in Lean"), the test it
cites was renamed, and the generated key changed:
- `v3.lean.kernel` now reads "kernel-checked verdicts on main": the named verdicts behind the stated readings
  whose claim is `proven (Lean)` in the main store. Value 1 (of `v3.compared` = 1).
- new key `v3.lean.kernel.pin` keeps the old meaning (kernel-checked at the pin, from the verdict file): 0.
- `MAIN_STORE` is `lean_measured_991f974.json`; `numbers.tex` regenerated with `--write-table`. The only
  numbers that moved: `v3.lean.kernel` 0 -> 1, `v3.lean.kernel.pin` (new) 0, `lean.main.commit`,
  `lean.main.measured`, `lean.main.specs` 123 -> 131, `lean.main.theorems` and `lean.main.accepted` 684 -> 686,
  `data.commit`. No v3 score moved; no file under `benchmark/outside_v3/` changed (`git diff main -- benchmark/`
  is empty), so the blob-id test is untouched.

New text: "The step for this spec, that its conditions K do imply the four inequalities, is a Farkas certificate
found in exact Python. In the scored run it was replayed in Python only and had no Lean statement. Named verdicts
behind the stated readings: [1]; kernel-checked among them at the pin: [0]. Since then the checker also states
the class claim for this spec in Lean, with the spec's conditions as hypotheses, and proves it through the class
theorem with the certificate's multipliers written out: for each inequality Lean checks one identity in those
multipliers. Python still finds the certificate and reads the conditions from the spec. In the measured run on
main (lean_measured_991f974.json) Lean accepts that theorem on the standard axioms; kernel-checked there: [1] of
[1]. The scores above and the verdict files of the scored run are unchanged."

`prose_invariants.py compare` (parent's main.tex -> new main.tex): 20 sections compared, 196 of 200 lists
identical, 4 sentences reworded, 14 differences, all in `sec:v3`, all from this passage and all intended (this is
a change of claim, not a prose-only pass, so the tool marks them UNJUSTIFIED without a notes file):
- rn: `-\repro{...test_v3_class_instance_is_exact_python_under_a_lean_class_theorem}`,
  `+\repro{...test_v3_class_instance_is_replayed_in_lean_on_main_not_at_the_pin}` (test renamed);
  `+\rn{v3.lean.kernel.pin}`, `+\rn{v3.compared}` (second use, "1 of 1"), `+\rn{lean.main.commit}`;
- code: `+\code{lean\_measured\_\rn{lean.main.commit}.json}`;
- labels: `+lean` x2, `+measured`, `+certificate` x2, `+kernel-checked`, `+proves` (the new sentences);
- bounds: `-not` ("has not been replayed in Lean" is no longer true), `+only` ("in Python only"), `+each`
  ("for each inequality").
No number, hash, citation or formula elsewhere moved. Humanizer pass over the changed sentences only: one
"checks it and does not search for it" contrast was rewritten as a plain statement of what Lean checks; no
claim, number or label changed by that pass.

## 2. MALFORMED wins the theory verdict (own commit, now `392c3ff`, was `abb0f91`)

- Reproduced first: `theories/ill-dimensioned-example.json` (one law, `x = v*t + t`: a length plus a time) gave
  a `[MALFORMED] (contract)` finding under the headline `NOT_REFUTED`, exit code 0. Two tests failed on that.
- Fix (`physverify/judge.py`): if any finding is MALFORMED the report's verdict is MALFORMED, ahead of REFUTED
  and EXCLUDED. `physverify/__main__.py` now exits 3 on it, the code it already used for a theory file that
  does not load.
- Consumers of `judge.Report.verdict`: `judge.render` (prints whatever the verdict is), `__main__` (exit code,
  updated), `tests/test_lean.py` (true / false / excluded theories). `physverify/claims.py` and the benchmark
  runners use other judges (`derivation`, `conserved`, `variational`, the scheme layer), not this one. No theory
  in `theories/` other than the new example has an ill-dimensioned law (checked all 16), so no existing verdict
  changes; `kepler-wrong-dimension` is a dimension *mismatch* between the two sides, which is a refutation, not
  a contract violation, and stays REFUTED (transcript below).
- README: the sentence on verdicts now says an ill-dimensioned law makes the whole report MALFORMED (exit 3).

## 3. Judge transcripts (real runs on lean-build, `tools/judge_receipt.py`; nothing typed or edited by hand)

Each is a `.txt` (stdout and stderr through one pipe, verbatim) plus a `.json` sidecar (command, exit code,
sha256 of the transcript, commit, git object ids of `lean`, `physverify`, the theory and the data file, Lean
toolchain and version, Mathlib rev, Python and package versions, host, date).

| file | commit it ran at (as the sidecar records it) | exit | verdict line (verbatim) |
|---|---|---|---|
| `theories/receipts/kepler-wrong-dimension.txt` | `abb0f910c62faf50da39d8e14c98db10b99f0b5b` | 1 | `## Kepler's third law with a² instead of a³: REFUTED` |
| `theories/receipts/ill-dimensioned-example-before-malformed-fix.txt` | `c42b5bbafa632d0d011395ab90722b755d6f5f41` (parent of the fix) | 0 | `## Position as v t + t (adds a length to a time): NOT_REFUTED` |
| `theories/receipts/ill-dimensioned-example-after-malformed-fix.txt` | `abb0f910c62faf50da39d8e14c98db10b99f0b5b` (the fix) | 3 | `## Position as v t + t (adds a length to a time): MALFORMED` |

Command in all three: `python3 -m physverify theories/<name>.json data/kepler-earth.json`, in a `git archive`
checkout of the commit on lean-build with `lean/` built (Lean 4.30.0-rc1, Mathlib `f369f66`), 2026-11-28. The
"before" sidecar's note says it documents the old headline. The kepler transcript has two REFUTED findings, both
"Lean kernel accepted; axioms: Classical.choice, Quot.sound, propext" (dimension mismatch `T^2` vs `L^-1 T^2`,
and the law against the Earth box).

Tests:
- fast: the "after" transcript is byte for byte what the CLI prints now, with the same exit code; the "before"
  one differs from it in the verdict word only; the two sidecars differ in the `physverify` tree only;
- fast: the sidecars' git object ids are those of one commit on HEAD's history (the one that changed the
  judge, now `392c3ff`) for the "after" and kepler runs, and of its parent for the "before" run. This is the
  rebase-safe link; the old hashes in the sidecars are no longer on the branch;
- fast: the kepler transcript's findings carry the tool, guarantee, claim and assumptions of the obligations
  the judge builds now (Lean stubbed out, so statuses are not compared there);
- `tests/test_lean.py::test_kepler_wrong_dimension_transcript_is_what_the_cli_prints_now`: the whole kepler
  transcript, verdict line included, equals the CLI's output now. The verdict needs Lean, so it is there and not
  in the fast suite. Passed against lean-build.

lean-build has no Python environment: mpmath 1.4.1 and numpy 2.5.5 (the versions of `uv.lock`) were copied from
this worktree's venv and put on `PYTHONPATH`; the sidecars record the versions the interpreter saw. A first
attempt without them produced import-error transcripts, which were discarded and are not in the repository.

## 4. `tvd_limiter_class`: what a Lean replay would need (out of scope, not done)

The class theorem `tvd_limiter_class_meaning` needs, for the spec's pieces K: `nu_max <= 1`; `phi = 0` on
`r <= 0`; and on `r > 0`, `0 <= phi <= 2` and `nu_max * phi(r) <= 2 r`. Python decides "K implies these" with
Sturm sequences (root counts on each piece). A Sturm sequence is not something Lean can check as an identity, and
Mathlib has no Sturm theorem to appeal to, so a replay needs a different certificate, not a transcription:
1. a per-spec statement quantifying over `phi : R -> R` with the pieces as hypotheses
   (`forall r in piece_i, lo_i(r) <= phi r <= hi_i(r)`), concluding TVD of `limStep`;
2. the cover: every `r > 0` lies in a piece. A finite case split at the rational endpoints (`le_total`,
   `linarith`); easy;
3. per piece and target, a univariate polynomial inequality on an interval, after clearing a denominator that
   must itself be shown positive there. A checkable certificate: Bernstein coefficients on a bounded piece
   (the lemma `nonneg_of_bernstein` in `Scheme.lean` already exists, with subdivision when the first expansion
   has a negative coefficient), and for an unbounded piece `[a, inf)` the shift `r = a + t` with non-negative
   coefficients in `t`, or the inversion `r = 1/s`. Polynomials that touch zero inside a piece (a double root)
   need the square factored out exactly first, or the subdivision never ends;
4. a Python producer of those certificates next to the Sturm decision (Sturm stays the decider; the certificate
   is searched only for a VERIFIED), and a planner that writes them out.
The non-emptiness check of K is not needed for the Lean statement (an empty class makes it vacuously true); it
stays a Python guard on the verdict. Rough size: comparable to the per-cell TVD certificates, with the
tangency case as the main risk.

## 5. v3 hygiene

Files under `benchmark/outside_v3/` that I opened: `specs/three-point-monotone-flux-class.json` (the class spec,
an input) and `run_v3.py` (source code only: `lean_table` and the lines that set the `lean` fields). I did not
open `items.jsonl`, `stripped.jsonl`, `readings*.json`, the verdict files or `V3_RESULTS.md`; a `git grep -l`
listed some of their names, nothing of their contents. The existing tests and `paper_numbers.py` read the
verdict and readings files when they run; I looked only at the generated keys they print (the counts quoted
above). No file under `benchmark/outside_v3/` or any other benchmark directory changed.
`benchmark/outside_v4/` arrived with the rebase onto main; I did not open, read or change anything in it (a
`git diff --stat` listed its file names, and its schema test runs in the suite).

## Commits (oldest first)

- `3fa9c2c` theories/ill-dimensioned-example.json
- `392c3ff` judge: MALFORMED wins the verdict; CLI exits 3; tests; README sentence
- `0830584` tvd_monotone_class in Lean per spec (statement, planner proof, tests, measure_lean class units)
- `5accd29` judge transcripts as receipts, `tools/judge_receipt.py`, tests, README paragraph
- `e20d48a` measured store `lean_measured_991f974.json`; main store bumped; v3 sentence and keys; test renamed
- `a20b4b7` numbers.tex regenerated
- `c66c5e9` README: the monotone_class row in the table of Lean statements
- `86141aa` this report (first version)
- `d2a6c37` receipts: the test that ties the transcripts to history by object ids
- `4cb98de` numbers.tex: data commit after the rebase (only `data.commit` moved, to `e20d48a`)
- (this report, final)

Files changed: `physverify/judge.py`, `physverify/__main__.py`, `physverify/schemes/{lean_cert,lean_planner,
harten_class}.py`, `papers/scheme-claims/{measure_lean.py,paper_numbers.py,main.tex,numbers.tex,
lean_measured_991f974.json}`, `tests/{test_fast,test_harten_class,test_lean,test_paper_numbers}.py`,
`theories/ill-dimensioned-example.json`, `theories/receipts/*` (6 files), `tools/judge_receipt.py`, `README.md`.

## Test results

- Merge gate, `uv run pytest -q tests/ --ignore=tests/test_lean.py`, on the final tree rebased onto main
  `557dc0e` (at `4cb98de`; only this report changed after it): **1240 passed, 1 skipped** (18 min). Before
  the rebase the same suite gave 1235 passed, 1 skipped; the difference is main's bench v4 schema tests and
  the receipt-history test.
- Lean, against lean-build (`PHYSVERIFY_LEAN=vm`), `tests/test_lean.py -k "monotone_class or
  kepler_wrong_dimension or false_theories_refuted or harten_builds"`: **10 passed, 1 failed**. Passed:
  `test_monotone_class_replays_in_lean`, the three `test_monotone_class_wrong_certificate_is_rejected` cases,
  `test_kepler_wrong_dimension_transcript_is_what_the_cli_prints_now`, the five `test_false_theories_refuted`
  cases. Failed: `test_harten_builds_and_instances_use_standard_axioms`, by its own 1800 s timeout on a local
  `lake build` that should not have been selected on this machine (item 4 below). The full `test_lean.py` was
  not run.
- Measured store: 686 of 686 theorems accepted, registry 16 of 16 (section 1).
- A trial compile of the emitted file for the two distinct dev theorems and the strict/equality variant, before
  any measuring: accepted first time, standard axioms.

## Unfinished or doubtful

1. **A paper sentence I did not touch is now out of date.** The paragraph "The order of the next work (planned,
   not done)" in the discussion still lists "Third, a Lean replay of the class instances ..." as planned. That
   is now done for `tvd_monotone_class` (not for `tvd_limiter_class`). The brief allowed one sentence to change,
   so I left it; it needs a decision.
2. **Exit code.** A MALFORMED report now exits 3 (it exited 0). That follows the existing code for a theory file
   that does not load, but it is a behaviour change beyond the headline; say if 0 should be kept.
3. **Receipt commits and the rebase.** The sidecars name commits `c42b5bb` and `abb0f91`, which the rebase
   replaced (`3fa9c2c`, `392c3ff`). I did not re-run the transcripts to refresh a hash that another rebase
   would stale again; the git object ids in `trees` are what ties them to history, and
   `tests/test_fast.py::test_transcripts_are_tied_to_history_by_their_trees` checks it. The store's name and
   `commit` (`991f974`) are in the same position, as its convention allows (`commit_with_key`). If you want
   the blog post to quote a reachable hash, quote `392c3ff` (after) and `3fa9c2c` (before), valid as long as
   main does not move again before the merge.
4. **My mistakes on the way, none affecting a result.**
   - Two VM sessions overlapped once: the first one's exit released the lease and stopped lean-build under the
     second, which then waited and completed after a restart. The receipts in the repository are from a later
     single clean session (21:53 UTC). I then put a lock in the session script.
   - The Lean test selection `-k "... or harten_builds"` included
     `test_harten_builds_and_instances_use_standard_axioms`, which runs `lake build` locally even in VM mode.
     With no local Mathlib it started fetching and compiling Mathlib in this worktree and failed on its own
     30-minute timeout. That one failure is this, not a Lean rejection; I removed the partial `lean/.lake` it
     created (a real directory in this worktree, not the shared symlink). `tests/test_lean.py` was otherwise not
     run in full; only the tests named under "Test results".
5. The store's `runs` entry is named `w0180-results-r1` (the results directory's name), where earlier stores
   say `results`. Only the pinned store's run names are read by the paper, so nothing depends on it.
6. `linear_combination` on an inequality goal does its own final arithmetic (ring normalisation and a sign
   check). I describe that as "checks one identity"; it is not a bare `ring` call.

## What I would do next

- Decide item 1 and, if wanted, reword that paragraph in a prose commit of its own.
- The limiter class (section 4): start with the Bernstein certificate producer for bounded pieces, since the
  Lean lemma already exists, and measure how many of the dev limiter specs it covers before touching the
  unbounded pieces.
- Run the full `tests/test_lean.py` on lean-build once before the next measured store, with the local-build test
  deselected or the VM mode taught to skip it.
