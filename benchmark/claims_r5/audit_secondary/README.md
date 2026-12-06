# Round 5 SECONDARY access audit: results

Script: `benchmark/claims_r5/access_audit.py` sha256 `9a825c0b73f9272b105a838eff6037b453fe3ce0a76b15da2872bc4e2ba6e7b1` (pinned in ARTIFACT_PREREG.md, s15 AUDIT SECONDARY, 2026-12-06). Session list: `SESSIONS.json`; per-session records, accesses and log sha256: `<id>.json`; totals: `SUMMARY.json`. PRIMARY flag = the office audit's count of tool calls naming a path outside /work (first line of the session's audit.txt); flagged if > 0. Predictions, rates and STOP checks are judged on PRIMARY only.

## Per session

| session | repository | slot | orig/rerun | PRIMARY flag (calls) | PRIMARY output | SECONDARY | FAIL accesses by class | UNRESOLVED | flag vs SECONDARY |
|---|---|---|---|---|---|---|---|---|---|
| w0770 | CliMA/ClimaTimeSteppers.jl | w1 | orig | not flagged (0) | kept (out/) | FAIL | own /tmp scratch: 4 | 0 | FAIL but not flagged |
| w0778 | CliMA/ClimaTimeSteppers.jl | w2 | rerun | not flagged (0) | kept (out/) | FAIL | own /tmp scratch: 9 | 0 | FAIL but not flagged |
| w0776 | GeoscienceAustralia/anuga_core | w1 | orig | not flagged (0) | kept (out/) | PASS | - | 0 | agree |
| w0772 | SciML/RootedTrees.jl | w1 | orig | not flagged (0) | kept (out/) | PASS | - | 0 | agree |
| w0773 | SciML/RootedTrees.jl | w2 | orig | not flagged (0) | kept (out/) | PASS | - | 0 | agree |
| w0780 | gimli-org/pyGIMLi | w1 | orig | not flagged (0) | kept (out/) | PASS | - | 0 | agree |
| w0781 | gimli-org/pyGIMLi | w2 | orig | not flagged (0) | kept (out/) | FAIL | other path (/dev/null): 1; own /tmp scratch: 2 | 0 | FAIL but not flagged |
| w0786 | sintefmath/Jutul.jl | w1 | orig | not flagged (0) | kept (out/) | PASS | - | 0 | agree |
| w0774 | usnistgov/fipy | w1 | orig | not flagged (0) | kept (out/) | PASS | - | 0 | agree |
| w0775 | usnistgov/fipy | w2 | orig | not flagged (0) | kept (out/) | FAIL | other path (/dev/null): 2 | 0 | FAIL but not flagged |
| w0771 | CliMA/ClimaTimeSteppers.jl | w2 | orig | flagged (1) | void (out_void/) | FAIL | own /cfg spill: 1; own /tmp scratch: 9 | 0 | agree |
| w0777 | GeoscienceAustralia/anuga_core | w2 | orig | flagged (1) | void (out_void/) | FAIL | own /tmp scratch: 4 | 0 | agree |
| w0779 | GeoscienceAustralia/anuga_core | w2 | rerun | flagged (1) | void (out_void/) | FAIL | own /tmp scratch: 2 | 0 | agree |
| w0782 | idaholab/moose | w1 | orig | flagged (3) | void (out_void/) | FAIL | own /cfg spill: 2 | 0 | agree |
| w0783 | idaholab/moose | w2 | orig | flagged (4) | void (out_void/) | PASS | - | 0 | flagged but PASS |
| w0784 | trixi-framework/Trixi.jl | w1 | orig | flagged (1) | void (out_void/) | FAIL | own /tmp scratch: 4 | 0 | agree |
| w0785 | trixi-framework/Trixi.jl | w2 | orig | flagged (1) | void (out_void/) | PASS | - | 0 | flagged but PASS |
| w0789 | idaholab/moose | w1 | rerun | flagged (2) | void (out_void/) | FAIL | own /cfg spill: 2; own /tmp scratch: 5 | 0 | agree |
| w0790 | idaholab/moose | w2 | rerun | flagged (3) | void (out_void/) | FAIL | own /cfg spill: 2; own /tmp scratch: 5 | 0 | agree |
| w0791 | trixi-framework/Trixi.jl | w1 | rerun | flagged (1) | void (out_void/) | PASS | - | 0 | flagged but PASS |
| w0792 | trixi-framework/Trixi.jl | w2 | rerun | flagged (2) | void (out_void/) | FAIL | own /tmp scratch: 8 | 0 | agree |

Missing session logs: none.

UNRESOLVED commands (verbatim): none.

Class 'other path' is every FAIL outside /tmp and /cfg; here all of them are `/dev/null` as a redirection target (`> /dev/null`). The pinned rule has no exemption, so they FAIL.

## Slot filling per repository

PRIMARY (15.A3 as written): the output in benchmark/claims_r5/out/ fills the slot; a slot whose original and rerun are both void is 'void after rerun'. SECONDARY: the earliest session that is PASS (the original, else its rerun) fills the slot, else void; UNRESOLVED does not fill a slot. A slot with only an original session had no rerun run (the office audit did not flag it), so under SECONDARY it is void if that original is not PASS.

| repository | slot | sessions (orig, rerun) | PRIMARY | SECONDARY |
|---|---|---|---|---|
| CliMA/ClimaTimeSteppers.jl | w1 | w0770 orig FAIL | w0770 (orig) | void (no rerun run) |
| CliMA/ClimaTimeSteppers.jl | w2 | w0771 orig FAIL, w0778 rerun FAIL | w0778 (rerun) | void |
| GeoscienceAustralia/anuga_core | w1 | w0776 orig PASS | w0776 (orig) | w0776 (orig) |
| GeoscienceAustralia/anuga_core | w2 | w0777 orig FAIL, w0779 rerun FAIL | void after rerun | void |
| SciML/RootedTrees.jl | w1 | w0772 orig PASS | w0772 (orig) | w0772 (orig) |
| SciML/RootedTrees.jl | w2 | w0773 orig PASS | w0773 (orig) | w0773 (orig) |
| gimli-org/pyGIMLi | w1 | w0780 orig PASS | w0780 (orig) | w0780 (orig) |
| gimli-org/pyGIMLi | w2 | w0781 orig FAIL | w0781 (orig) | void (no rerun run) |
| idaholab/moose | w1 | w0782 orig FAIL, w0789 rerun FAIL | void after rerun | void |
| idaholab/moose | w2 | w0783 orig PASS, w0790 rerun FAIL | void after rerun | w0783 (orig) |
| sintefmath/Jutul.jl | w1 | w0786 orig PASS | w0786 (orig) | w0786 (orig) |
| trixi-framework/Trixi.jl | w1 | w0784 orig FAIL, w0791 rerun PASS | void after rerun | w0791 (rerun) |
| trixi-framework/Trixi.jl | w2 | w0785 orig PASS, w0792 rerun FAIL | void after rerun | w0785 (orig) |
| usnistgov/fipy | w1 | w0774 orig PASS | w0774 (orig) | w0774 (orig) |
| usnistgov/fipy | w2 | w0775 orig FAIL | w0775 (orig) | void (no rerun run) |

Per repository. Only slots with a session so far are listed (sintefmath/Jutul.jl w2 has none yet). 'stage A void' is the PRIMARY outcome name; under SECONDARY the same case is written 'both slots void'.

| repository | PRIMARY | SECONDARY |
|---|---|---|
| CliMA/ClimaTimeSteppers.jl | 2 of 2 slots filled | both slots void |
| GeoscienceAustralia/anuga_core | 1 of 2 slots filled | 1 of 2 slots filled |
| SciML/RootedTrees.jl | 2 of 2 slots filled | 2 of 2 slots filled |
| gimli-org/pyGIMLi | 2 of 2 slots filled | 1 of 2 slots filled |
| idaholab/moose | stage A void | 1 of 2 slots filled |
| sintefmath/Jutul.jl | 1 of 1 slots filled | 1 of 1 slots filled |
| trixi-framework/Trixi.jl | stage A void | 2 of 2 slots filled |
| usnistgov/fipy | 2 of 2 slots filled | 1 of 2 slots filled |

## Added sessions (same pinned script, unchanged)

Run later on every other round-5 writer session in `benchmark/claims_r5/audit_primary/SESSIONS.json` (merged into out/, or not merged yet and copied to out_pending/). Since the s15 AUDIT PRIMARY CORRECTED line, PRIMARY is the corrected office audit (`benchmark/claims_r5/audit_primary/`); the tables above call the as-run flag PRIMARY, which is now the AS-RUN reading. Slot filling under all three readings: `benchmark/claims_r5/SLOTS.md`.

| session | repository | slot | orig/rerun | where | PRIMARY (corrected) | SECONDARY | FAIL accesses by class | UNRESOLVED |
|---|---|---|---|---|---|---|---|---|
| w0787 | sintefmath/Jutul.jl | w2 | orig | out/ | PASS | PASS | - | 0 |
| w0794 | mberto79/XCALibre.jl | w1 | orig | out_pending/ | PASS | FAIL | own /tmp scratch: 2 | 0 |
| w0795 | mberto79/XCALibre.jl | w2 | orig | out_pending/ | PASS | PASS | - | 0 |
| w0796 | stfc/PSyclone | w1 | orig | out/ | PASS | PASS | - | 0 |
| w0797 | stfc/PSyclone | w2 | orig | out/ | PASS | PASS | - | 0 |
| w0798 | simpeg/simpeg | w1 | orig | out/ | PASS | PASS | - | 0 |
| w0799 | simpeg/simpeg | w2 | orig | out_pending/ | PASS | PASS | - | 0 |
| w0800 | simpeg/discretize | w1 | orig | out_pending/ | PASS | PASS | - | 0 |
| w0801 | simpeg/discretize | w2 | orig | out_pending/ | PASS | PASS | - | 0 |
| w0803 | mberto79/XCALibre.jl | w1 | rerun | out_pending/ | PASS | PASS | - | 0 |
| w0804 | mberto79/XCALibre.jl | w2 | rerun | out_pending/ | PASS | FAIL | own /tmp scratch: 2 | 0 |
| w0805 | code-saturne/code_saturne | w1 | orig | out_pending/ | PASS | PASS | - | 0 |
| w0806 | code-saturne/code_saturne | w2 | orig | out_pending/ | PASS | PASS | - | 0 |
| w0807 | SciML/FiniteVolumeMethod.jl | w1 | orig | out/ | PASS | PASS | - | 0 |
| w0808 | SciML/FiniteVolumeMethod.jl | w2 | orig | out/ | PASS | PASS | - | 0 |
| w0809 | WIAS-PDELib/VoronoiFVM.jl | w1 | orig | out/ | PASS | FAIL | other path: 1 | 0 |
| w0810 | WIAS-PDELib/VoronoiFVM.jl | w2 | orig | out/ | PASS | PASS | - | 0 |
| w0811 | FiniteVolumeTransportPhenomena/JFVTool.jl | w1 | orig | out_pending/ | PASS | FAIL | other path: 1 | 0 |
| w0812 | FiniteVolumeTransportPhenomena/JFVTool.jl | w2 | orig | out_pending/ | PASS | FAIL | other path: 1 | 0 |
| w0814 | conservation-laws/ryujin | w1 | orig | out_pending/ | PASS | PASS | - | 0 |
| w0815 | conservation-laws/ryujin | w2 | orig | out_pending/ | PASS | PASS | - | 0 |
| w0816 | cselab/aphros | w1 | orig | out_pending/ | PASS | FAIL | other path: 1 | 0 |
| w0817 | cselab/aphros | w2 | orig | out_pending/ | PASS | FAIL | other path: 2 | 0 |
| w0818 | devsim/devsim | w1 | orig | out_pending/ | PASS | PASS | - | 0 |
| w0819 | devsim/devsim | w2 | orig | out_pending/ | PASS | FAIL | other path: 1 | 0 |
| w0820 | flexi-framework/flexi | w1 | orig | out_pending/ | PASS | PASS | - | 0 |
| w0821 | flexi-framework/flexi | w2 | orig | out_pending/ | PASS | PASS | - | 0 |
| w0822 | fppimenta/rheoTool | w1 | orig | out_pending/ | PASS | PASS | - | 0 |
| w0823 | fppimenta/rheoTool | w2 | orig | out_pending/ | PASS | PASS | - | 0 |
| w0824 | INSIGNEO/openBF | w1 | orig | out_pending/ | PASS | FAIL | other path: 1 | 0 |
| w0825 | INSIGNEO/openBF | w2 | orig | out_pending/ | PASS | FAIL | other path: 1 | 0 |
| w0826 | ITHACA-FV/ITHACA-FV | w1 | orig | out_pending/ | PASS | PASS | - | 0 |
| w0827 | ITHACA-FV/ITHACA-FV | w2 | orig | out_pending/ | PASS | PASS | - | 0 |
| w0828 | jacobwilliams/Fortran-Astrodynamics-Toolkit | w1 | orig | out_pending/ | PASS | PASS | - | 0 |
| w0829 | jacobwilliams/Fortran-Astrodynamics-Toolkit | w2 | orig | out_pending/ | PASS | FAIL | other path: 1 | 0 |
| w0830 | mdolab/adflow | w1 | orig | out_pending/ | PASS | PASS | - | 0 |
| w0831 | mdolab/adflow | w2 | orig | out_pending/ | PASS | FAIL | other path: 1; own /tmp scratch: 2 | 0 |
| w0832 | vavrines/Kinetic.jl | w1 | orig | out_pending/ | PASS | FAIL | other path: 2 | 0 |
| w0833 | vavrines/Kinetic.jl | w2 | orig | out_pending/ | PASS | FAIL | other path: 2 | 0 |

Every 'other path' FAIL among the added sessions is `/dev/null` as a redirection target, as before.
