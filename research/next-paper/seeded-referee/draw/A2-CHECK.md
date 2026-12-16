# Amendment 2: the check before amending (PREREG.md, Amendment 2)

Written by `a2_check.py` (same directory) from the draw's Lean records and the code, with no Lean; do not edit. Records read: the run cache `lean/cache/`, 427 files (label-4M 234, label-8M 7, truth-4M 183, truth-8M 3).

The rule checked: a base (one atom's walk of one base) is closed at the first site, in its walk order, whose label call ends BatchFailed at leanrun's wall-clock guard at 8,000,000 heartbeats; the site is listed as usual, every later site of the base is not reached. 'Walk order' is the base's site order in `order.txt` (site rank). 'Current rules' are section 8 as `draw.py` implemented it before this amendment.

## (a) Sites whose label call ended BatchFailed at the wall-clock guard at 8,000,000

| atom | cluster (rank) | base (rank in cluster) | unit | site rank / sites of the base | entry key | rule | label at 4M | 8M call seconds |
|---|---|---|---|---:|---|---|---|---:|
| O | cl28 (15) | k1 w15 (1) | schemes/limiters/broken-burgers-muscl-minmod-roe-no-entropy-fix.json #1 | 1 / 212 | 085b599a3f267b98 | O-shift | BatchFailed (wall-clock guard) | 1116.3 |
| O | cl28 (15) | k1 w15 (1) | schemes/limiters/broken-burgers-muscl-minmod-roe-no-entropy-fix.json #1 | 2 / 212 | 9f5dec74f7c479ab | O-swap | BatchFailed (wall-clock guard) | 1120.4 |
| O | cl14 (18) | k1 w09 (1) | schemes/limiters/burgers-muscl-minmod-rusanov.json #1 | 1 / 212 | 8e320eff4b93c1e5 | O-shift | BatchFailed (wall-clock guard) | 1116.6 |
| C | cl28 (7) | k1 w15 (1) | schemes/limiters/broken-burgers-muscl-minmod-roe-no-entropy-fix.json #1 | 1 / 16 | a80e692173edd6e4 | C-map | BatchFailed (wall-clock guard) | 1119.6 |
| C | cl14 (9) | k1 w09 (1) | schemes/limiters/burgers-muscl-minmod-rusanov.json #1 | 1 / 16 | fd5079c4f9f66dc2 | C-map | BatchFailed (wall-clock guard) | 1120.5 |

5 such site(s); 5 on the four bases (O k1 w15, O k1 w09, C k1 w15, C k1 w09), 0 on any other base.

Label calls on the two minmod MUSCL units (`schemes/limiters/broken-burgers-muscl-minmod-roe-no-entropy-fix.json #1`, `schemes/limiters/burgers-muscl-minmod-rusanov.json #1`), any atom: 11 (6 at 4M, 5 at 8M); ended BatchFailed at the wall-clock guard: 11; wall time 1116.2-1128.4 s. Sites of any atom on these units: 456, under the atoms C, O. Truth calls on these units: 9 (6 at 4M, 3 at 8M), 498.4-1059.9 s, of which 5 at the guard.

## (b) On every other base: a later site (walk order) plantable, or in the current rules' plant list

- No such site on any other base: the rule closes no other base, so it removes, adds or moves no plant there.

Result: no plant on any other base is removed, added or moved.

## (c) The four bases: the closing site and the Lean records made after it

| atom | base | cluster | unit | sites | closing site (rank, key, rule) | its label | its truth (budget) |
|---|---|---|---|---:|---|---|---|
| O | k1 w15 | cl28 | schemes/limiters/broken-burgers-muscl-minmod-roe-no-entropy-fix.json #1 | 212 | 1, 085b599a3f267b98, O-shift | BATCH-FAILED (8M, BATCH-FAILED at 4000000 (wall_clock)) | UNKNOWN-exhausted (8M) |
| O | k1 w09 | cl14 | schemes/limiters/burgers-muscl-minmod-rusanov.json #1 | 212 | 1, 8e320eff4b93c1e5, O-shift | BATCH-FAILED (8M, BATCH-FAILED at 4000000 (wall_clock)) | UNKNOWN-timeout (8M) |
| C | k1 w15 | cl28 | schemes/limiters/broken-burgers-muscl-minmod-roe-no-entropy-fix.json #1 | 16 | 1, a80e692173edd6e4, C-map | BATCH-FAILED (8M, BATCH-FAILED at 4000000 (wall_clock)) | UNKNOWN-exhausted (4M) |
| C | k1 w09 | cl14 | schemes/limiters/burgers-muscl-minmod-rusanov.json #1 | 16 | 1, fd5079c4f9f66dc2, C-map | BATCH-FAILED (8M, BATCH-FAILED at 4000000 (wall_clock)) | UNKNOWN-timeout (8M) |

Lean records of sites after a closing site (they stay in the records, listed in DRAW.md, and do not enter the draw): 5 record(s).

| atom | base | site rank | entry key | rule | records | what they say |
|---|---|---:|---|---|---|---|
| O | k1 w15 | 2 | 9f5dec74f7c479ab | O-swap | label-4M (1116.2 s, wall-clock guard), label-8M (1120.4 s, wall-clock guard), truth-4M (703.1 s) | label BATCH-FAILED (8M), truth UNKNOWN-exhausted (4M), plantable False |
| O | k1 w09 | 2 | ddbf26372de20782 | O-shift | label-4M (1116.6 s, wall-clock guard), truth-4M (1026.0 s) | incomplete (calls missing) |

## (d) Sites not reached (after the closing site)

| atom | base | sites | reached | not reached |
|---|---|---:|---:|---:|
| O | k1 w15 | 212 | 1 | 211 |
| O | k1 w09 | 212 | 1 | 211 |
| C | k1 w15 | 16 | 1 | 15 |
| C | k1 w09 | 16 | 1 | 15 |

Per atom: O 422, C 30, D 0, Q-b 0, N 0, Q-a 0; total 452.

Sites of the four bases without a complete set of Lean calls (the 'remaining sites' a full walk would still label, as of the stop): 451.

## (e) Plants and clusters with a plant per atom: the four bases closed, against the four bases open

'Closed': the draw with every base's site list cut after its closing site (Amendment 2). 'Open': the four bases' sites left out of the draw as not yet labelled (an open base has contributed no plant so far); every other base as the current rules walk it. The plant lists are compared row by row (round, cluster, base, site).

| atom | plants (closed) | plants (open) | clusters with a plant (closed) | (open) | identical lists |
|---|---:|---:|---:|---:|---|
| O | 46 | 46 | 22 | 22 | yes |
| C | 39 | 39 | 21 | 21 | yes |
| D | 20 | 20 | 8 | 8 | yes |
| Q-b | 3 | 3 | 3 | 3 | yes |
| N | 15 | 15 | 13 | 13 | yes |
| Q-a | 10 | 10 | 8 | 8 | yes |

Clusters of the four bases: C cl14: bases k1 w09; C cl28: bases k1 w15; O cl14: bases k1 w09; O cl28: bases k1 w15.

Result: closing the four bases changes no atom's plants or clusters with a plant beyond those bases (which have no plantable site either way).
