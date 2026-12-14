# Referee records: the Lean claim statements

Independent reviews of accepted Lean claim theorems printed in `../ASSURANCE.md` and `../ASSURANCE_PIN.md`: does
each statement say what its spec claims, no weaker and no narrower? Each `<name>-review.json` is a referee's output
and `<name>-review.manifest.json` is the record of the run that wrote it. In every run the referee was told to take
Lean's acceptance as given; it did not re-prove anything. Every run so far: OpenAI Codex CLI 0.177.3, model
gpt-6.3-astra, reasoning effort medium, in a bubblewrap sandbox that saw only the staged files (their sha256 are in
the manifest) and had web search off.

## The tvd_harten claim statements (lam > 0)

`harten-statements-review.json` is an independent review of the two accepted `t*_local_max_principle` theorems
printed in `../ASSURANCE.md` (section "Lean whole-domain theorems of tvd_harten"), and
`harten-statements-review.manifest.json` is the record of the run that wrote it.

- **What was reviewed.** The statements of `t0_local_max_principle` (from
  `benchmark/outside/specs/lax-friedrichs-global-advection.json`) and `t1_local_max_principle` (from
  `schemes/limiters/advection-minmod.json`), against those two spec JSONs and the definition of `LocalMaxPrinciple`
  in `lean/PhysVerify/Scheme.lean`. The referee was asked whether the update H in each statement is the spec's update
  and whether the hypotheses are the spec's claim and CFL range. It assumed Lean's acceptance; it did not re-prove
  anything.
- **By whom.** OpenAI Codex CLI 0.177.3, model gpt-6.3-astra, reasoning effort medium, in a bubblewrap sandbox
  that saw only the four staged files (their sha256 are in the manifest) and had web search off.
- **On which commit.** main at 22f2b9d3 (`repo_main` in the manifest).
- **Finding.** Both updates match their specs (checked by hand algebra and by exact rational evaluation on
  {-2, ..., 2}^5 x {0, 1/4, 1/2, 3/4, 1}). The one gap: the spec's `tvd_cfl` range is closed, [0, 1], but both
  statements assumed `0 < lam`, so lam = 0 was not covered (at lam = 0 the update is the centre value, so the claim
  is true there). The file's `verdict` field reads "mismatch found" for this coverage gap only.
- **Closed.** The claim theorems are now stated with only the range's hypotheses, lam = 0 included, and proven in
  Lean with a case split (lam = 0 directly, lam > 0 from the unchanged whole-domain theorem); see `../ASSURANCE.md`.
  The review itself is of the earlier statements and is kept as it was written.

## The closed-range tvd_harten and the positive-depth statements

`harten-depth-statements-review.json`, with `harten-depth-statements-review.manifest.json` (run w1347).

- **What was reviewed.** Five statements printed in `../ASSURANCE.md`: `t0_local_max_principle`
  (`benchmark/outside/specs/lax-friedrichs-global-advection.json`) and `t1_local_max_principle`
  (`schemes/limiters/advection-minmod.json`), now stated on the closed `tvd_cfl` range; and `d0_positive_depth`,
  `d1_positive_depth`, `d2_positive_depth` (`schemes/systems/broken-shallow-water-nonconservative.json`,
  `shallow-water-lax-friedrichs.json`, `shallow-water-rusanov.json`). Nine files were staged: ASSURANCE.md,
  `Scheme.lean`, `physverify/schemes/limiters.py`, `physverify/schemes/systems.py` and the five spec JSONs.
- **On which commit.** main at b3287224.
- **Finding.** Verdict "all match", no issue listed for any theorem. Checked by algebra and by exact rational
  evaluation of the quoted Lean expressions against the JSON expressions, separately (15,625 points per scalar
  scheme with lam in {0, 1/9, 1/2, 7/8, 1}; 20,250 per depth scheme with g in {1/4, 1, 9}, lam at the CFL bound and
  at half of it).
- **What the referee itself points out.** All five are one-step statements. `t1` covers minmod's
  `local_max_principle_under_cfl` only; its separate `tvd_under_cfl` claim would need a total-variation inequality,
  and ASSURANCE.md excludes Harten's TVD lemma. The depth theorems keep `0 < lam`, which the referee judged to match
  the checker (systems.py assumes dt/dx > 0); they are the induction step only, and iterating them needs the CFL
  condition at every step.

## The monotone3 statements and superbee's local maximum principle

`monotone3-superbee-statements-review.json`, with `monotone3-superbee-statements-review.manifest.json` (run w1350).

- **What was reviewed.** Nine statements: `u0_monotone3` ... `u7_monotone3` (ASSURANCE.md, section "Lean-proved
  monotonicity of H"; specs `schemes/burgers-engquist-osher.json`, `burgers-rusanov.json`,
  `advection-lax-friedrichs.json`, `advection-upwind.json`, `broken-burgers-nonconservative.json`,
  `burgers-lax-friedrichs.json`, with u0/u5 and u1/u7 on the same spec) and `t2_local_max_principle`
  (ASSURANCE_PIN.md, `schemes/limiters/advection-superbee.json`). Thirteen files were staged: ASSURANCE.md,
  ASSURANCE_PIN.md, `Scheme.lean`, `physverify/schemes/claims.py`, `physverify/claimkinds.py`,
  `physverify/schemes/limiters.py` and the seven spec JSONs.
- **On which commit.** main at f34ede69.
- **Finding.** Verdict "all match", no issue listed for any theorem. Checked by expanding the Lean expressions
  against the specs and by exact rational evaluation (1,715 H and 35 C comparisons per u row; 15,625 points for
  t2 on {-1, -1/2, 0, 1/2, 1}^5 with lam in {0, 1/4, 1/2, 2/3, 1}).
- **What the referee itself points out.** Each u theorem assumes `0 < lam`. The referee matches this by reading
  `monotone_cfl` as a bound on a positive time step (the convention ASSURANCE.md states and the wide-stencil check
  in limiters.py uses); the short claim text in claims.py and claimkinds.py gives only lam*|f'(u)| <= c, which does
  not by itself say lam > 0. So none of u0..u7 covers lam = 0. t2 is the non-strict local maximum principle
  (`local_max_principle_under_cfl`) on the closed `tvd_cfl` range, lam = 0 included, for one step. Superbee's spec
  names `tvd_under_cfl`, a distinct claim that t2 does not establish; ASSURANCE_PIN.md says so (it excludes Harten's
  TV lemma).
- **Audit note.** The manifest's `tool_calls_naming_outside_paths` is 1. The office's audit of that run attributes
  it to a `sed` address (`/^ f,g=/,$d`) that its path heuristic read as an absolute path; that call only edited and
  ran the referee's own script in /work.

## The depth claims over every step n

`depth-all-n-statements-review.json` reviews the three `<tag>_positive_depth_all_n` statements (the claim
`positive_depth_under_cfl` over every step n, proven in Lean by induction from the one-step `<tag>_positive_depth`)
against the registry entry (`physverify/claimkinds.py`), the checker's reading `_DEPTH_STEP`
(`physverify/schemes/claims.py`) and the three spec files; `depth-all-n-statements-review.manifest.json` records
the run.

- **By whom.** OpenAI Codex CLI 0.177.3, model gpt-6.3-astra, reasoning effort high, through plain `codex exec`
  (not the sandbox of the runs above) in a working directory holding only the prompt. The prompt carries every text
  it reviews inline (the manifest's `prompt`); the session ran no command. The review is not blind to the question.
- **Asked.** Per unit, whether the statement says what the claim says, no more and no less: the CFL condition at
  every cell of every earlier step of the actual orbit, positive initial depth with any momentum, the conclusion for
  every n and cell, the spec's depth and momentum updates at the stencil, the grid (cells with neighbour maps L, R)
  against "any boundary that copies grid states into ghost cells", and the other hypotheses.
- **Finding.** MATCH for all three (`OVERALL: MATCH`); the answer is in the review's `answer` field, verbatim. On the
  neighbour maps it notes they are more general than one-dimensional grids with copied ghost cells and argues this
  does not change the property (every triple of grid states also occurs on an ordinary grid).
- **This file is not the referee's own output.** Unlike the files above, the review JSON is written from the answer
  by the worker who ran it (the per-unit verdicts and `verdict` read off the answer, `answer` verbatim, its sha256
  `answer_sha256` in the manifest).

## How the files relate to the runs

Each `<name>-review.json` is byte-for-byte the referee's output (its sha256 is the manifest's `output_sha256`).
Each manifest is the run's record with these edits only, nothing removed: the `owner` value (a team member's name)
is replaced by `<redacted>`; machine-local paths are shortened, the office directory to `<office>`, the checkout of
this repository to `<repo>` and the remaining home-directory prefix to `<home>`. The `prompt` field is unchanged
(its sha256 is `prompt_sha256`). The staged files' sha256 in each manifest equal those of the files at its
`repo_main`.
