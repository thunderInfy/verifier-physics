# Referee record: the tvd_harten claim statements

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

`harten-statements-review.json` is byte-for-byte the referee's output (its sha256 is the manifest's
`output_sha256`). The manifest is the run's record with these edits only, nothing removed: the `owner` value (a team
member's name) is replaced by `<redacted>`; machine-local paths are shortened, the office directory to `<office>`,
the checkout of this repository to `<repo>` and the remaining home-directory prefix to `<home>`. The `prompt` field is
unchanged (its sha256 is `prompt_sha256`).
