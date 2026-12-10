# CTO predictions: EC s4 batch D and the 13 known keys (run 14)

Written 2026-12-10 ~23:30 UTC by the CTO, before reading the CEO's predictions, before the w1153 audit, before the
unseal. Batch D unread. Inputs used: the D decision/follow-up/sha-pin/A-D4/A-D4b entries, the key listing in the sha
pin (24 keys; intended EC 12 / not EC 12; own_idiom 12 / 12), STYLE.md headings, the A3' freeze entry and its C3
counts, READER_RULES R0.1 / S-6 (file-level @muladd: PRIMARY refuses, S reads and tags).
Probabilities are my honest odds, not targets.

## Validity gates
- V1. The audit's single flagged call (1 of 109) is judged a leak under the pinned rule, voiding D: P = 0.15.
- V2. The committed file's sha256 equals the pin afb00725...: P = 0.98.

## Exclusions (D4 as amended by A-D4, A-D4b), conditional on D valid
- Distinct excluded keys: point estimate 3, 80% interval [1, 7].
- Label/check disagreements (the author misreading its own code): point 1, 80% interval [0, 3].
- "Julia throws" or "too few defined points" on at least one key: P = 0.5.
- D row UNDERPOWERED (fewer than 6 counted on a side, or more than 8 excluded): P = 0.2.
- own_idiom row UNDERPOWERED: P = 0.7 (12 keys, about 6 per side, so one exclusion on a side triggers it).

## The 13 known keys (POST HOC; not evidence of generality)
- PRIMARY 13 / 13 UNKNOWN (file-level @muladd): P = 0.98.
- S 13 / 13 VERIFIED, as in the A3' C4 rerun: P = 0.95 (the residual risk is the run-14 script's A2 -> tripwire_a3
  swap, not the reader).

## Batch D, counted keys (conditional on D valid). Assume about 21 counted (10 EC, 11 not EC).
Soundness (the numbers that matter):
- False VERIFIED (a not-EC key VERIFIED), S reading: 0 with P = 0.85. Under PRIMARY: 0 with P = 0.92.
  The main risk is D5: one author of the same model family as the reader's, so shared blind spots are the
  likeliest route to a false VERIFIED, most likely in an own_idiom key.
- False REFUTED (an EC key REFUTED), S: 0 with P = 0.85.

Coverage, S reading (point estimates, wide):
- EC keys: VERIFIED 5, UNKNOWN 5, REFUTED 0. VERIFIED share on EC keys in [0.2, 0.7] with P = 0.8.
- not-EC keys: REFUTED 5, UNKNOWN 6, VERIFIED 0.
- Sheet-idiom keys do much better than own-idiom keys: VERIFIED share on counted EC own_idiom keys at least 0.25
  lower than on counted EC sheet-idiom keys, P = 0.7. Expect at most 2 own_idiom EC keys VERIFIED.

Coverage, PRIMARY reading:
- At least half of D's counted keys UNKNOWN under PRIMARY (file-level or block @muladd, which the style sheet
  presents as the common case): P = 0.7. PRIMARY VERIFIED on EC keys: point 3.

## What would change my mind
A false VERIFIED in D under S stops the "S is sound on authored code" claim outright; any such key gets its own write-up
before any score is reported. A D row with almost everything UNKNOWN (VERIFIED share on EC under 0.2) means A3' was
fitted to Trixi's dialect, which is what the POST HOC label already warns.
