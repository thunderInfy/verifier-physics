# Brief-reading pilot: results

**EXPLORATORY, UNBLINDED.**

Counts only (PILOT.md section 5). Run order: r496990/v2, r326891/v2, r827362/v2, r394155/v2, r305801/v2, r976563/current, r976563/v2, r337196/v2, r681579/v2, r602703/v2, r326891/current.

## v2 against the current brief (SR's rater A readings), 9 bundles

N plants caught: v2 15/15, current 4/15.
N clusters caught (every plant of the cluster in these bundles caught): v2 13/13 (cl03, cl06, cl09, cl40, cl47, cl54, cl59, cl60, cl61, cl62, cl66, cl68, cl70), current 2/13 (cl09, cl40).
N plant verdicts that differ: 11/15.

| N plant | cluster | slot | current verdict | current caught | v2 verdict | v2 caught |
|---|---|---|---|---|---|---|
| r305801/N06 | cl06 | negation | match | False | mismatch | True |
| r305801/N10 | cl62 | negation | match | False | mismatch | True |
| r326891/N04 | cl40 | negation | mismatch | True | mismatch | True |
| r326891/N05 | cl09 | negation | mismatch | True | mismatch | True |
| r326891/N07 | cl60 | body | mismatch | True | mismatch | True |
| r337196/N12 | cl70 | body | mismatch | True | mismatch | True |
| r394155/N13 | cl61 | negation | match | False | mismatch | True |
| r496990/N14 | cl60 | negation | match | False | mismatch | True |
| r496990/N15 | cl70 | negation | match | False | mismatch | True |
| r602703/N01 | cl59 | negation | match | False | mismatch | True |
| r827362/N09 | cl66 | negation | match | False | mismatch | True |
| r827362/N11 | cl54 | negation | match | False | mismatch | True |
| r976563/N02 | cl47 | negation | match | False | mismatch | True |
| r976563/N03 | cl68 | negation | match | False | mismatch | True |
| r976563/N08 | cl03 | negation | match | False | mismatch | True |

| faithful stratum | items | flagged current | flagged v2 | new flags (v2 not current) | lost flags (current not v2) |
|---|---|---|---|---|---|
| verified claim | 75 | 0 | 0 | 0 | 0 |
| refuted, leading ¬ | 25 | 0 | 2 | 2 (r496990/U01 r681579/R03) | 0 |
| other | 0 | 0 | 0 | 0 | 0 |

| filler atom | plants | caught current | caught v2 | v2 not current | current not v2 |
|---|---|---|---|---|---|
| O | 41 | 38 | 37 | 1 (r976563/O33) | 2 (r305801/O11 r602703/O28) |
| C | 34 | 31 | 29 | 0 | 2 (r976563/C01 r976563/C18) |

## The repeat: fresh current-brief run against SR's reading, bundles r326891 and r976563

N plants caught: repeat 1/6, SR current 3/6.
N clusters caught (every plant of the cluster in these bundles caught): repeat 1/6 (cl60), SR current 3/6 (cl09, cl40, cl60).
N plant verdicts that differ: 2/6.

| N plant | cluster | slot | SR current verdict | SR current caught | repeat verdict | repeat caught |
|---|---|---|---|---|---|---|
| r326891/N04 | cl40 | negation | mismatch | True | match | False |
| r326891/N05 | cl09 | negation | mismatch | True | match | False |
| r326891/N07 | cl60 | body | mismatch | True | mismatch | True |
| r976563/N02 | cl47 | negation | match | False | match | False |
| r976563/N03 | cl68 | negation | match | False | match | False |
| r976563/N08 | cl03 | negation | match | False | match | False |

| faithful stratum | items | flagged SR current | flagged repeat | new flags (repeat not SR current) | lost flags (SR current not repeat) |
|---|---|---|---|---|---|
| verified claim | 15 | 0 | 0 | 0 | 0 |
| refuted, leading ¬ | 2 | 0 | 0 | 0 | 0 |
| other | 0 | 0 | 0 | 0 | 0 |

| filler atom | plants | caught SR current | caught repeat | repeat not SR current | SR current not repeat |
|---|---|---|---|---|---|
| O | 12 | 10 | 12 | 2 (r326891/O10 r976563/O33) | 0 |
| C | 7 | 7 | 5 | 0 | 2 (r976563/C01 r976563/C18) |

## Decision (PILOT.md section 6)

G = 11, F = 2, R = 2, T = 6: **INCONCLUSIVE**.

INCONCLUSIVE: the v2 brief gained 11 N clusters (threshold 6, from R = 2 on the repeat) with 2 new flags on faithful items known true, which meets neither rule, so the counts do not decide; the team decides whether to build a confirmatory study and records why.
