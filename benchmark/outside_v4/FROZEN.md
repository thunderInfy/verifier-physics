# Outside benchmark v4: freeze record

Status: **FINAL**.

**All of v4 is held-out for the next checker version.** There is no dev half.

Expected values are frozen as of this commit; any correction goes to ERRATA.md with before/after.

## Sources (all accessed and fully collected; see SOURCES.md)

| source_id | items | skipped |
|---|---|---|
| `nessyahu_tadmor_1990_central` | 6 | 6 |
| `spiteri_ruuth_2002_ssp` | 10 | 8 |
| `ranocha_2018_ec_fluxes` | 9 | 15 |
| `zhang_xia_shu_2012_triangles` | 15 | 8 |
| `chandrashekar_2019_dg_notes` | 7 | 1 |
| `shi_hu_shu_2002_negative_weights` | 2 | 8 |
| `tadmor_1983_numerical_viscosity` | 9 | 1 |
| `suresh_huynh_1997_mp` | 3 | 9 |
| `droniou_2008_fv_notes` | 12 | 0 |
| `guermond_etal_2018_convex_limiting` | 11 | 1 |
| **total** | **84** | **57** |

Known-false set (`known_false.jsonl`, separate, never mixed in): 1 item(s).

## Expected values, main set (`items.jsonl`)

- `expected_alone`: TRUE 55 / FALSE 13 / UNSURE 16
- `expected_with_hypotheses`: TRUE 66 / FALSE 3 / UNSURE 15
- `quantifier_kind`: universal 69 / existential 11 / none 4
- `counterexample_degenerate` among items with a FALSE: true 0 / false 13

Pairs (alone -> with hypotheses):

- FALSE -> FALSE: 3
- FALSE -> TRUE: 7
- FALSE -> UNSURE: 3
- TRUE -> TRUE: 55
- UNSURE -> TRUE: 4
- UNSURE -> UNSURE: 12

Property tags: consistency 1, convergence 7, entropy 10, monotone 4, order 6, other 1, positivity 30, stability 15, tvd 10

## Expected values, known-false set

- `expected_alone`: TRUE 0 / FALSE 1 / UNSURE 0
- `expected_with_hypotheses`: TRUE 0 / FALSE 1 / UNSURE 0
- `quantifier_kind`: universal 1 / existential 0 / none 0
