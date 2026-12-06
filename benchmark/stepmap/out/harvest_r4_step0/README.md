# Round 4 Step 0 (the 13.5 gate under AMENDMENT C, through harvest_r4.py). Result: PASS

Rerun of Step 0 for the round-4 scored run redone after the comment and wording fixes (the first scored run was
voided; ../harvest_r4_void_run.md, written after this run's report, says why and compares the two).
One run on 2026-12-06 (00:25Z), started with office detach (`detach.log`), no restart, with the code of the
commits that add harvest_r4.py and the round-4 report_r4.py plus the comment-only and wording-only fixes (its
sha256 values are in `step0.json`): `harvest_r4.py check-pins` (82 files, all match: `pins_before.json`),
`harvest_r4.py gate RUN` (harvest.py's gate, every step under sb.sh), `harvest_r4.py step0 RUN step0.json`.
No harvested map was called.

1. 195 items, 0 verdict changes, `stop: false`; INCREMENT-ONLY exactly on increment_as_state (Python and Julia),
   M077 ssprk11 and J037 LSRKEulerMethod; increment_as_state refused (AFFINE-BUT-INCONSISTENT, INCREMENT-ONLY) in
   both languages. `gate_score.json` summary and rows equal to both `../harvest_gate_r4_ii/` and
   `../harvest_gate_r4_iib/` (and the file is byte-identical to the voided run's Step-0 gate_score.json).
2. R4-(i) rules (report_r4.py as committed for the scored run) replayed on the round-3 run state: C1 INCONCLUSIVE
   (checker refusal); C2 not a CANDIDATE; C3/C4 not claim CANDIDATEs (layers agree at order 1, non-autonomous);
   the pyGIMLi order=3 stage-time finding comes out under (e) with the round-4 claim, NO STATED CLAIM, stated 3 and
   stated 1, and is labelled 'already known'; the synthetic below-claim map and the synthetic two-layer
   contradiction are CANDIDATE; step-map bounds on the round-3 state 30 DIRECT / 16 DELEGATE.
3. Every one of the 195 gate decisions recomputed with every claim replaced by NO STATED CLAIM: identical
   (verdicts come from the trace alone; claims only make report lines).
