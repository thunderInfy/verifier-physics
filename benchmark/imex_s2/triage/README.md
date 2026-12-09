# IMEX stage 2 triage inputs (not a sandbox input)

This folder holds the inputs of the blind triage, step (c) of the IMEX stage 2 entry
(benchmark/prereg/20261209T105719Z-imex-stage2.md). They are built by benchmark/imex_s2/make_triage_inputs.py
(`--check` verifies them byte for byte). No triage has been run.

- TRIAGE_BRIEF.md: the brief the writers read. It carries no provenance on purpose: it does not say which study it
  belongs to, that there are two writers, or that some items are controls.
- TRIAGE_ITEMS_w1.json, TRIAGE_ITEMS_w2.json: the same 77 items (74 frozen keys in stage 2, 3 controls), each in its
  writer's own order.
- SANDBOX_FILES.txt: the exact files each writer sees (the brief, that writer's items file, six docs bundles);
  INPUT_HASHES.json hashes them.
- Not sandbox inputs: this README, ID_MAP.json (opaque id -> frozen key or control) and
  ../triage_controls_key.json (each control's source, expected classes and hit rule).

Disclosure: two blind writers, same model, so blind but not independent; the agreement count is a consistency
measure, not inter-rater reliability.

Controls: all three are round 5 claims whose keys are not among the 89 frozen keys, with real repository, file and
lines. Two of them (the multistep and the L-stable control, both idaholab/moose) are from a repository whose docs
bundle is not in the sandbox, so the writers see their quotes only. Every one of the 74 real items has its docs bundle
in the sandbox, so a writer who checks can tell those two items apart (the only items of a package without a
folder): they test reading of the quoted text, not blindness. The L-stable control's
evidence includes two lines of its docs file that the round 5 writer did not cite (added verbatim, quote-checked, and
listed under `added_evidence` in the controls key).
