EXPLORATORY: pilot 1 was used to design N1/N2/MINMAX_TAC; NOT PRIMARY, never pooled with the primary analysis.

# Pilot 1 through the revision 9 harness: what we expect, written before the run

Written from `runs/pilot/diagnostic/DIAGNOSTIC.md` as it stands on main (its summary table, "How to rerun" results
table, per-unit sections and "What the redesign would need") and from the diagnostic's committed
`harness_on_normalized.json` / `harness_on_normalized_2N.json`, which DIAGNOSTIC.md reports. No rescore run had been
made when this file was committed. The rescore is a regression check that the port reproduces the diagnostic, not
evidence that the redesign works: N1, N2 and MINMAX_TAC were fitted on these 10 units.

## What the diagnostic established

- Frozen harness (tree c1b16b51) on the raw texts: MATCH w02, w07, w09; MISMATCH w06; UNDECIDED w01, w03;
  STRUCTURE_DIFFERS w04, w05, w08, w10.
- The unchanged harness on the N1+N2-normalized texts (`harness_on_normalized*.json`, before MINMAX_TAC): MATCH 4
  (w02, w06, w07, w09), LAM-CONVENTION 4 (w04, w05, w08, w10), UNDECIDED 2 (w01, w03); 2N: the same labels and the
  same obligation results for every unit.
  - w04, w05: incA, eqA, lc_incA, lc_incB, lc_eq, lc_cover and **os_prove proved**; incB not; fresh-only witnesses
    at lam = 0 and -1/100.
  - w08, w10: incA, eqA, lc_* proved; incB not; **no os_prove or os_refute stated** (the record has neither).
  - w01, w03: incA, incB proved, eqA not (the battery: w01 unsolved goals, w03 a heartbeat timeout in `simp`).
- Lean (`lean/Normalize.lean`, OK): `conserves_lift`; `F ↔ N1(F)` for w04, w05, w08, w10; `F ↔ N2(F)` for w06
  (a = 3/2). The diagnostic did not check `F ↔ N2(F)` for the a = 1 units (w01, w02, w03, w09), though N2 rewrites
  them too (`normalized-record.json`: N2 = 1).
- Lean (`lean/TvdEqA.lean`, OK at 2N, and at N in a copy): MINMAX_TAC, in place of the leaf battery, proves the
  harness's `eqA` for w01 and w03 **on the raw writer texts**, and `eqA`, `lc_eq` for the normalized w05.
- `lean/TvdEqASplit.lean`, the lemma-free split tactic: deterministic timeout at 2N (a recorded negative; not used).
- The diagnostic's projection for the redesign: w01, w03, w06 MATCH; w04, w05, w08, w10 LAM-CONVENTION; MATCH 6,
  LAM-CONVENTION 4, routed 0 of 10 (LAM-CONVENTION then did not route).

## Expected under revision 9 (N and 2N alike)

| id | stratum | expected label | from |
|---|---|---|---|
| w01 | tvd_harten | MATCH | incA, incB proved (both runs); eqA by MINMAX_TAC (TvdEqA.lean). Caveat: revision 9 applies N2 (a = 1, nu := 1 * lam) before the plan, so its eqA is the normalized text's, which TvdEqA.lean did not check; if that eqA fails, UNDECIDED |
| w02 | refutation | MATCH | MATCH raw and normalized |
| w03 | tvd_harten | MATCH | as w01 (the same caveat) |
| w04 | consistency | LC-PROVED | LAM-CONVENTION under N1 with os_prove proved |
| w05 | consistency | LC-PROVED | LAM-CONVENTION under N1 with os_prove proved |
| w06 | positivity | MATCH | MATCH under N2 (n2_sound_w06 proved) |
| w07 | refutation | MATCH | MATCH raw; no normalizer applies (N1 and N2 leave it unchanged) |
| w08 | conservation | LC-UNDECIDED | LAM-CONVENTION under N1; os_prove / os_refute not stated (no harness proof for Conserves) |
| w09 | positivity | MATCH | MATCH raw and normalized |
| w10 | conservation | LC-UNDECIDED | as w08 |

Counts: MATCH 6, LC-PROVED 2, LC-UNDECIDED 2; LC-FALSE 0, MISMATCH 0, UNDECIDED 0, STRUCTURE_DIFFERS 0,
HARNESS_ERROR 0; the same at 2N.

- Normalizers: N1 on w04, w05, w08, w10; N2 on w01, w02, w03, w06, w09; none on w07. Certificates: all proved for
  N1 (Normalize.lean) and w06's N2; the a = 1 N2 certificates are expected proved (same lemma, a = 1) but the
  diagnostic did not check them. Uncertified 0, escapes 0.
- Routed to the reads (stop rule (d) count): 2 of 10 (w08, w10, LC-UNDECIDED), so (d) does not fire. This differs
  from the diagnostic's "routed 0 of 10" only because revision 9 routes LC-UNDECIDED, which the old LAM-CONVENTION
  did not.
- Scored n = 8 (6 MATCH + 2 LC-PROVED), errors k = 0; LC share 2/8 = 1/4, not over 1/3; the sensitivity without
  the LC rows has n = 6, k = 0.

## Revision 9 follow-up (2026-12-15), written before the rerun at the new harness tree

The harness now has one fixed os_prove route for a universal `Conserves` statement (`exact conserves_of_telescoping
Φ_ref (by intros; <EQ battery>)`, Φ_ref the reference's numerical flux; `harness/NOTES.md`, section "Revision 9
follow-up"). A development check at N (one Lean batch, not a rescore) proved that os_prove for the N1-normalized
texts of w08 and w10. The stager trim and the label text change nothing here (the rescore stages nothing; only
`score.md`'s printed rule text changes).

| id | expected label | change from the table above |
|---|---|---|
| w08 | LC-PROVED | was LC-UNDECIDED: os_prove now stated and expected proved |
| w10 | LC-PROVED | the same |
| every other id | as in the table above | none |

Counts: MATCH 6, LC-PROVED 4; LC-UNDECIDED 0, LC-FALSE 0, MISMATCH 0, UNDECIDED 0, STRUCTURE_DIFFERS 0,
HARNESS_ERROR 0; the same at 2N, with every obligation result the same at N and 2N.

- Scored n = 10 (6 MATCH + 4 LC-PROVED), errors k = 0; the zero-error rule fires (exploratory, reported only).
- Routed to the reads: 0 of 10, so stop rule (d) does not fire.
- LC share: LC-PROVED / scored = 4/10 = 2/5, over 1/3, so `lc_share_over_third` is expected TRUE. (The brief said
  4/8 = 1/2; score.py's denominator is the scored n, which becomes 10 once w08 and w10 are scored. TRUE either way.)
- Sensitivity without the LC rows: n = 6, k = 0.
- Normalizers and certificates as above: 9 rewrites, 9 certified, 0 escapes, 0 uncertified.
