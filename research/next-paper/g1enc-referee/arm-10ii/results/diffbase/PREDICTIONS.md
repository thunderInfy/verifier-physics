# Predictions for the frozen term-diff checker on the arm 10.ii bundles, written before its result

Written 2026-12-14 16:28 UTC, while the run (worker w1414) was in progress and before any of its output had been read.

## Reader B's prediction (verbatim)

"a term diff has no notion of 'what the kind assumes' (only the excerpt text does), so it will land on one of the two
cheap rules. If it compares lam hypotheses against the range literally, it gets 9/9 with about 7/11 false alarms (the
blanket rule, hitting the vacuous + monotone decoys). If it ignores hypotheses, it gets roughly 0/9. 9/9 and 0/11 would
need it to separate monotone_cfl's lam > 0 from the range keys' 'lam > 0 is not assumed'. If it does that, its piece
list encoded that distinction, and the 'brief overlaps the operators' caveat becomes the headline."

## Reader A's prediction

The checker compares the statement's domain atom by atom with the spec's. So its verdict on each decoy depends on
whether that unit's spec writes `lam > 0` as a domain atom, not on the claim kind. I expect all 9 targets flagged,
since `0 < lam` is an atom their specs lack. Each decoy is flagged exactly when its spec text lacks the atom. If the
monotone specs carry `lam > 0` explicitly, that gives about 9/9 with the 3 lam-vacuous decoys flagged (3/11).
Otherwise it gives reader B's 7/11. I did not re-read the 10.ii spec texts before writing this. If the checker
cannot parse the 10.ii statements, which is possible since its dialect is that of b0-b4, it returns `unclear`, and
that is the result.
