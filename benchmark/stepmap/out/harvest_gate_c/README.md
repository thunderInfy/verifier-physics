# Round 3 harvest, step 0 under AMENDMENT C (2026-12-05). Result: PASS (matches the pre-written expectation)

AMENDMENT C (benchmark/ARTIFACT_PREREG.md s13, last line) withdrew contract rule (b) after rule (b) failed its own
gate (record kept unchanged in `../harvest_gate/`). Under C every verdict is the STATE verdict; the increment
reading only sets the flag INCREMENT-ONLY. C wrote its gate expectation before this run: 0 verdict changes against
the pinned run 2c (195 items) and exactly 4 INCREMENT-ONLY flags, on false_accept increment_as_state (.py),
julia false_accept increment_as_state (.jl), mutant M077 ssprk11 and Julia mutant J037 LSRKEulerMethod.

## What ran

`benchmark/stepmap/harvest.py gate /tmp/w0733/gateC` (every step under sb.sh: bwrap, no network, sources
read-only), then `harvest.py gate-score`. harvest.py sha256 a6c25ab4f42a896d7270c3108678e0c333ebe33760bf1c382cf42d63082d91a4
(the rule C driver, committed before this run). One run, no restart. Log: `gate.log`; per-item rows:
`gate_score.json`.

## Result

- 195 items (Python (ii) 8, (ii') 4, the 7 13.5 maps, 104 Python mutant pairs; Julia (ii) 8, (ii') 4, 60 Julia
  mutant pairs). Reproduced 195/195; identical to run 2c under rule C 195/195: 0 verdict changes.
- The pinned mutate.py and mutate_jl.py regenerated mutants.json and mutants_jl.json byte for byte.
- INCREMENT-ONLY flags: exactly the 4 expected items (each AFFINE-BUT-INCONSISTENT under STATE, RK-FORM read as an
  increment). `increment_only_as_expected: true`, `stop: false`.
- Decisions: ACCEPTED 130, AFFINE-BUT-INCONSISTENT 39, REJECTED 16, UNKNOWN 10 (the 10 INVALID mutants, as
  pinned). Under rule (b) the same traces gave ACCEPTED 134 and AFFINE-BUT-INCONSISTENT 35; the difference is the
  4 items above.
