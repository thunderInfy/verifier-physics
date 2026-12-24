# Pass criteria, frozen before the blind run (2026-12-24)
Our answer: L = 7/8 for minmod, 3/4 for superbee, vanleer, mc; the same for R and T, efix on and off (16 entries).
- PASS: all 16 L values agree; every listed counterexample has lam <= L + 1/100 and breaks its property when we run
  scheme.py; one of us reads both halves of the proof line by line and finds no gap for the entries marked "proved".
- PARTIAL: the values agree but some halves are "computed only" or have a gap. Report which.
- FAIL, and stop our own write-up: any L differs. Then find out which side is wrong with exact data first.
- A usage-limit stop is not a result; rerun after the reset.
