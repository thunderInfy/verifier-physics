# controls-v4: the v4 harness control suite (2026-12-15/16)

This is the full control suite of this tree's harness: C1-C5 and D1, the same controls arm S ran for v3c, each at
N = 4000000 and 2N = 8000000 heartbeats. Inputs and expectations were committed before any run (`EXPECTED.md`). All
19 input files are byte-identical to `fresh-writer/harness/controls-v3c/`. The runs used `controls.py run <C>
[--heartbeats 8000000]`, one at a time on the worker VM, from 2026-12-15 23:04 to 2026-12-16 00:33 UTC (83 min in
all). `controls.py compare` wrote `COMPARE.md` (against v3c). `crosscheck.py` wrote `CROSSCHECK.md`, which compares
against v3c and against `fresh-writer/signing-rev9/controls/` (revision 9's harness on the same inputs) and sorts
every change into a category. `SHA256SUMS` covers every file of this folder. It does not cover the subfolder
`c3-polarity-check/`, which has its own README.

## Result

| control | expected | got, N and 2N | vs v3c | vs signing-rev9 | HARNESS_ERROR | perm_σ proved |
|---|---|---|---|---|---|---|
| C1 | 108 | 108 agree: MATCH 82, MISMATCH 13, OS-PROVED 10, POLE-ONLY 3 | 0 | 0 | 0 | 15/15 |
| C2 | 108 | 108 agree: MATCH 108 | 0 | 0 | 0 | 15/15 |
| C3 | 34 | 34 agree (see below) | 1: L1 | 0 | 0 | 17/17 |
| C4 | 7 | 7 agree: MATCH 6, OS-PROVED 1 | 0 | 0 | 0 | 0/0 |
| C5 | 4 | 4 agree: MATCH 2, MISMATCH 2 | 0 | 0 | 0 | 0/0 |
| D1 | 123 | 123 agree: MATCH 96, MISMATCH 13, OS-PROVED 11, POLE-ONLY 3 | 0 | 0 | 0 | 16/16 |

The numbers are the same at N and 2N, and no unit changes between N and 2N. Every run read the committed statements
and references, skipped nothing, and proved fnf, fbt and rnf on every unit. No unit newly became MATCH against
either comparator, and no change falls outside a documented rule.

## Every change, with its cause

Against v3c (`COMPARE.md`, `CROSSCHECK.md`), there is one change, the same at N and 2N:

- **C3 L1 no lam range (conservation): LAM-CONVENTION -> LC-PROVED.** This is revision 9's split of LAM-CONVENTION
  into LC-PROVED / LC-FALSE / LC-UNDECIDED (PREREG-S revision 9, section 7). The frozen tree this one copies already
  has the split, and v3c predates it. Revision 9's own signing run gives the same label (its `COMPARE.md` counts it
  as a "rename"). `controls.py compare` matches label strings, so it reports C3 as "Agree: 33 of 34" with L1 marked
  **NO**. v3c's expected list says LAM-CONVENTION, and LC-PROVED meets that, as the signing run reads it.
  `crosscheck.py` counts it as agreeing, as a rename.

Against signing-rev9: **0 changes**, at N and 2N, in every control.

v4's own rule (`../CHANGES.md` 5.1, OPEN 36) moves no label. Its only polarity-labelled units are C3's N1 and N3.
Both stay MISMATCH polarity, now with the certificate proved in Lean at N and 2N:

- N1 polarity flipped (conservation): `pol_dom` and `pol_eq` proved at lam = 1/100;
- N3 leading ¬ dropped (refutation): `pol_dom` and `pol_eq` proved at lam = 0.

The only other effect of v4 is 4 more obligations in C3 (364 against signing-rev9's 360): `pol_dom` and `pol_eq` for
N1 and N3. Every other control has signing-rev9's obligation count. v3c's lower counts (C3 344, C1 1086, ...) come
from revision 9's added obligations, which signing-rev9 already has. `c3_equiv.json` and `c3_equiv_2N.json` are
byte-identical to `c3-polarity-check/`'s runs of the same statements.

Unexplained changes: **none**. HARNESS_ERROR: **none**. Units that moved from MISMATCH polarity to UNDECIDED or
STRUCTURE_DIFFERS: none, because both polarity units have aligned bodies and a proved certificate. The demo pairs that
do move are not part of this suite (`c3-polarity-check/README.md`).

## Inputs

Copied byte for byte from v3c: `population_map.json`, `c3_expected.json`, `c4_paraphrases.json`. In this tree, `c3.py`
and `c4.py` regenerate the last two byte for byte. All other inputs come from `controls.py expect` and `build`, and
each one is byte-identical to v3c's. The population map is the one deviation from "generated here". `controls.py map`
in this tree writes `a7d9b6ca...`, not v3c's `c40cd830...`. The single difference is its `population_sha256` header:
today's `population.txt` against that file before commit 9f4918d2 added its cluster column, which the map does not
read. All 108 unit entries are identical, so v3c's bytes were kept, the way v3c kept v3b's (`EXPECTED.md`).
