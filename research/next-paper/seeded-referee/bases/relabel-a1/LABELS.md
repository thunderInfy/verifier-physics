# Seeded-referee bases: Lean labels and eligibility on the amended harness (PREREG.md section 7, Amendment 1)

Written by `../labels.py`; do not edit. `uv run python research/next-paper/seeded-referee/bases/labels.py --out-dir research/next-paper/seeded-referee/bases/relabel-a1 --harness-tree 4258cad3fc5a7dc751b6820d8dbd08e9705f4121 --check` reproduces it, `labels.json` and `coverage.txt` byte for byte from the Lean runs in `lean/` (this directory). The first labelling (`../LABELS.md`, tree `babfdda317dd6f45c3ff6fd42daaceb1b54b81ce`) stays committed beside it; `COMPARE.md` compares the two.

- Labeller: the amended harness `harness/` (tree `4258cad3fc5a7dc751b6820d8dbd08e9705f4121`: the section 13 tree with `leanrun.py` reading Lean's coded error lines, `harness/CODED_ERRORS.md`), `equiv.py` at its default budget, 4000000 heartbeats, one batch per writer run (`../run_relabel_a1.sh`, no split), each base text against its unit's reference. A label is equiv's outcome, or HARNESS_ERROR where `score.harness_triggers` finds a trigger. No reads are taken.
- Bases: the 56 texts of the base writer run (k1, k2, k3; 57 unit keys, k3's w17 holding the cl68 row and its folded copy) and the 20 arm S texts (pilot 1 s1, pilot 2 s2), relabelled by the same harness (section 7).
- Eligibility, from the label alone: usable = MATCH, OS-PROVED, LC-PROVED; faithful only = BINDER-ORDER; natural error = MISMATCH (any direction), OS-FALSE, LC-FALSE; dropped = every other label. A text's class is its keys' class (the least usable one if they disagree).

Lean runs:

| run | texts | unit keys | obligations | Lean files | heartbeats | equiv.json sha256 |
|---|---:|---:|---:|---:|---:|---|
| k1 | 19 | 19 | 268 | 1 | 4000000 | `ccf6b25096ef67424731bc31070f46d94456c67f4c48549af3531507ed41fbd9` |
| k2 | 19 | 19 | 273 | 4 | 4000000 | `25c371917838e7614d5a16ba527ae24d68d42f4f532ec7d4f5906e05cfbcc76f` |
| k3 | 18 | 19 | 314 | 2 | 4000000 | `9f9583e3e07b321541659bf60573910c8159a8d482627177a2e39de28748c6da` |
| s1 | 10 | 10 | 169 | 1 | 4000000 | `9c3138693f84c6ee347017f1d6f4cabf1636a7b1fa88cb6d4b3a3361897af8a6` |
| s2 | 10 | 10 | 140 | 1 | 4000000 | `fed2a803e53afbd26b497e8197941cb42d3f1ec783b737257630e6664228e0ef` |

## 1. Labels

Per unit key, by writer run:

| run | LC-PROVED | MATCH | MISMATCH | LC-UNDECIDED | POLE-ONLY | STRUCTURE_DIFFERS | UNDECIDED | all |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| k1 | 13 | 3 | 0 | 0 | 1 | 2 | 0 | 19 |
| k2 | 5 | 4 | 1 | 1 | 1 | 7 | 0 | 19 |
| k3 | 5 | 6 | 0 | 1 | 2 | 5 | 0 | 19 |
| s1 | 4 | 6 | 0 | 0 | 0 | 0 | 0 | 10 |
| s2 | 4 | 3 | 0 | 0 | 1 | 1 | 1 | 10 |
| all | 31 | 22 | 1 | 2 | 5 | 15 | 1 | 77 |

Per text (base), by class:

| source | usable | faithful only | natural error | dropped | all |
|---|---:|---:|---:|---:|---:|
| base writer run | 35 | 0 | 1 | 20 | 56 |
| arm S | 17 | 0 | 0 | 3 | 20 |
| all | 52 | 0 | 1 | 23 | 76 |

HARNESS_ERROR labels: 0 (section 15: more than 2 over the study's plants and bases holds back the primary numbers; the count of Amendment 1, over the plants and bases of the study together).

## 2. Eligible bases against section 8's faithful constraint

- usable bases (MATCH, OS-PROVED, LC-PROVED): 52
- BINDER-ORDER bases (faithful material only): 0
- eligible bases for the faithful constraint (usable + BINDER-ORDER, section 7): 52 (at least 50); faithful n = 100
- draw clusters with a plantable base: 50 of 73 (`coverage.txt` lists the rest)

## 3. By claim kind (texts)

| claim kind | usable | faithful only | natural error | dropped | all |
|---|---:|---:|---:|---:|---:|
| conservative | 11 | 0 | 0 | 11 | 22 |
| consistent | 20 | 0 | 0 | 2 | 22 |
| entropy_stable_tadmor | 2 | 0 | 1 | 0 | 3 |
| local_max_principle_under_cfl | 4 | 0 | 0 | 0 | 4 |
| monotone_under_cfl | 1 | 0 | 0 | 5 | 6 |
| positive_under_cfl | 8 | 0 | 0 | 4 | 12 |
| tvd_under_cfl | 6 | 0 | 0 | 1 | 7 |
| all | 52 | 0 | 1 | 23 | 76 |

## 4. Natural errors (certified; never mutated, never faithful, never pooled)

- k2 w19 cl64 entropy_stable_tadmor: MISMATCH (weaker); unit `schemes/broken-burgers-roe-no-entropy-fix.json :: refutation :: entropy_stability :: REFUTED` (key `schemes/broken-burgers-roe-no-entropy-fix.json #4`)

## 5. Dropped (uncertified, no natural-error claim)

- k1 w06 cl02 positive_under_cfl: POLE-ONLY; unit `schemes/broken-advection-lax-friedrichs-wide-cfl.json :: positivity :: positivity :: REFUTED`
- k1 w10 cl69 monotone_under_cfl: STRUCTURE_DIFFERS; unit `benchmark/scheme-claims ["../../schemes/broken-burgers-rusanov-wide-cfl.json", {}] :: refutation :: monotonicity :: REFUTED`; StructureError: connective ≤ vs ∧ at ((0 ≤ (((((-1) : ℝ) * lam) * x) + (1 : ℝ))) ∧ (0 ≤ ((lam * x) + (1 : ℝ))))
- k1 w13 cl63 monotone_under_cfl: STRUCTURE_DIFFERS; unit `schemes/broken-advection-lax-wendroff-monotone.json :: refutation :: monotonicity :: REFUTED`; StructureError: body: True vs ((0 ≤ ((((-1) : ℝ) * lam) + (1 : ℝ))) ∧ (0 ≤ (lam + (1 : ℝ))))
- k2 w01 cl46 consistent: LC-UNDECIDED; unit `benchmark/scheme-claims ["specs/burgers-godunov-squared-form.json", {}] :: consistency :: consistency :: VERIFIED`; os_prove not proved, os_refute not proved (not stated: no point)
- k2 w02 cl26 conservative: STRUCTURE_DIFFERS; unit `schemes/broken-burgers-rusanov-wide-cfl.json :: conservation :: conservation :: VERIFIED`; StructureError: bound variable type: ℝ vs ((Fin 1) → ℝ)
- k2 w03 cl29 conservative: STRUCTURE_DIFFERS; unit `benchmark/scheme-claims ["specs/advection-upwind-update-form.json", {}] :: conservation :: conservation :: VERIFIED`; StructureError: bound variable type: ℝ vs ((Fin 1) → ℝ)
- k2 w05 cl01 positive_under_cfl: POLE-ONLY; unit `benchmark/outside ["harten-q-quadratic-advection.json", {}] :: positivity :: positivity :: VERIFIED`
- k2 w06 cl21 conservative: STRUCTURE_DIFFERS; unit `schemes/broken-advection-inconsistent-flux.json :: conservation :: conservation :: VERIFIED`; StructureError: bound variable type: ℝ vs ((Fin 1) → ℝ)
- k2 w11 cl33 conservative: STRUCTURE_DIFFERS; unit `schemes/burgers-engquist-osher.json :: conservation :: conservation :: VERIFIED`; StructureError: bound variable type: ℝ vs ((Fin 1) → ℝ)
- k2 w12 cl25 conservative: STRUCTURE_DIFFERS; unit `benchmark/scheme-claims ["specs/advection-ftcs.json", {}] :: conservation :: conservation :: VERIFIED`; StructureError: bound variable type: ℝ vs ((Fin 1) → ℝ)
- k2 w13 cl23 conservative: STRUCTURE_DIFFERS; unit `schemes/broken-advection-lax-wendroff-monotone.json :: conservation :: conservation :: VERIFIED`; StructureError: bound variable type: ℝ vs ((Fin 1) → ℝ)
- k2 w15 cl24 conservative: STRUCTURE_DIFFERS; unit `schemes/limiters/broken-advection-minmod-monotone.json :: conservation :: conservation :: VERIFIED`; StructureError: bound variable type: ℝ vs ((Fin 1) → ℝ)
- k3 w03 cl32 conservative: STRUCTURE_DIFFERS; unit `schemes/limiters/broken-advection-lw-flux-form-tvd.json :: conservation :: conservation :: VERIFIED`; StructureError: bound variable type: ℝ vs ((Fin 1) → ℝ)
- k3 w06 cl58 tvd_under_cfl: POLE-ONLY; unit `benchmark/outside ["harten-q-quadratic-advection.json", {}] :: tvd_harten :: tvd_harten :: VERIFIED`
- k3 w07 cl07 positive_under_cfl: POLE-ONLY; unit `schemes/advection-lax-friedrichs.json :: positivity :: positivity :: VERIFIED`
- k3 w12 cl67 monotone_under_cfl: STRUCTURE_DIFFERS; unit `schemes/broken-advection-lax-friedrichs-wide-cfl.json :: refutation :: monotonicity :: REFUTED`; StructureError: body: True vs ((0 ≤ ((((-1) : ℝ) * lam) + ((11 : ℝ) / 10))) ∧ (0 ≤ (lam + ((11 : ℝ) / 10))))
- k3 w13 cl27 conservative: STRUCTURE_DIFFERS; unit `schemes/broken-burgers-roe-no-entropy-fix.json :: conservation :: conservation :: VERIFIED`; StructureError: bound variable type: ℝ vs ((Fin 1) → ℝ)
- k3 w14 cl16 conservative: STRUCTURE_DIFFERS; unit `schemes/broken-advection-ftcs.json :: conservation :: conservation :: VERIFIED`; StructureError: bound variable type: ℝ vs ((Fin 1) → ℝ)
- k3 w16 cl45 consistent: LC-UNDECIDED; unit `schemes/burgers-engquist-osher.json :: consistency :: consistency :: VERIFIED`; os_prove not proved, os_refute not proved (not stated: no point)
- k3 w18 cl22 conservative: STRUCTURE_DIFFERS; unit `schemes/broken-burgers-nonconservative.json :: conservation :: conservation :: REFUTED`; StructureError: bound variable type: ℝ vs ((Fin 1) → ℝ)
- s2 w01 cl71 monotone_under_cfl: UNDECIDED; unit `schemes/limiters/broken-advection-superbee-monotone.json :: refutation :: monotonicity :: REFUTED`
- s2 w03 cl65 monotone_under_cfl: STRUCTURE_DIFFERS; unit `schemes/broken-burgers-roe-no-entropy-fix.json :: refutation :: monotonicity :: REFUTED`; StructureError: connective ≤ vs ∧ at ((0 ≤ (((((-1) : ℝ) * lam) * x) + (1 : ℝ))) ∧ (0 ≤ ((lam * x) + (1 : ℝ))))
- s2 w09 cl07 positive_under_cfl: POLE-ONLY; unit `benchmark/scheme-claims ["../../schemes/advection-lax-friedrichs.json", {}] :: positivity :: positivity :: VERIFIED`

## 6. Per cluster

| cluster | claim kind | bases (writer run, id: label) | plantable |
|---|---|---|---|
| cl01 | positive_under_cfl | k2 w05: POLE-ONLY | no |
| cl02 | positive_under_cfl | k1 w06: POLE-ONLY | no |
| cl03 | positive_under_cfl | k3 w09: MATCH | yes |
| cl04 | positive_under_cfl | s1 w06: MATCH | yes |
| cl05 | positive_under_cfl | s1 w09: MATCH | yes |
| cl06 | positive_under_cfl | k2 w08: MATCH | yes |
| cl07 | positive_under_cfl | k3 w07: POLE-ONLY; s2 w09: POLE-ONLY | no |
| cl08 | positive_under_cfl | k1 w08: MATCH | yes |
| cl09 | positive_under_cfl | k3 w01: MATCH | yes |
| cl10 | positive_under_cfl | k1 w18: MATCH | yes |
| cl11 | positive_under_cfl | s2 w02: MATCH | yes |
| cl12 | conservative | s1 w08: LC-PROVED | yes |
| cl13 | conservative | s1 w10: LC-PROVED | yes |
| cl14 | conservative | k1 w09: LC-PROVED | yes |
| cl15 | conservative | s2 w06: LC-PROVED | yes |
| cl16 | conservative | k3 w14: STRUCTURE_DIFFERS | no |
| cl17 | conservative | k1 w03: LC-PROVED | yes |
| cl18 | conservative | k1 w04: LC-PROVED | yes |
| cl19 | conservative | k1 w12: LC-PROVED | yes |
| cl20 | conservative | s2 w08: LC-PROVED | yes |
| cl21 | conservative | k2 w06: STRUCTURE_DIFFERS | no |
| cl22 | conservative | k3 w18: STRUCTURE_DIFFERS | no |
| cl23 | conservative | k2 w13: STRUCTURE_DIFFERS | no |
| cl24 | conservative | k2 w15: STRUCTURE_DIFFERS | no |
| cl25 | conservative | k2 w12: STRUCTURE_DIFFERS | no |
| cl26 | conservative | k2 w02: STRUCTURE_DIFFERS | no |
| cl27 | conservative | k3 w13: STRUCTURE_DIFFERS | no |
| cl28 | conservative | k1 w15: LC-PROVED | yes |
| cl29 | conservative | k2 w03: STRUCTURE_DIFFERS | no |
| cl30 | conservative | k1 w16: LC-PROVED | yes |
| cl31 | conservative | k1 w19: LC-PROVED | yes |
| cl32 | conservative | k3 w03: STRUCTURE_DIFFERS | no |
| cl33 | conservative | k2 w11: STRUCTURE_DIFFERS | no |
| cl34 | consistent | s1 w04: LC-PROVED | yes |
| cl35 | consistent | s1 w05: LC-PROVED | yes |
| cl36 | consistent | k1 w11: LC-PROVED | yes |
| cl37 | consistent | k2 w14: LC-PROVED | yes |
| cl38 | consistent | k3 w11: LC-PROVED | yes |
| cl39 | consistent | s2 w05: LC-PROVED | yes |
| cl40 | consistent | k1 w05: LC-PROVED | yes |
| cl41 | consistent | s2 w10: LC-PROVED | yes |
| cl42 | consistent | k1 w02: LC-PROVED | yes |
| cl43 | consistent | k2 w04: LC-PROVED | yes |
| cl44 | consistent | k1 w07: LC-PROVED | yes |
| cl45 | consistent | k3 w16: LC-UNDECIDED | no |
| cl46 | consistent | k2 w01: LC-UNDECIDED | no |
| cl47 | consistent | k3 w04: LC-PROVED | yes |
| cl48 | consistent | k3 w10: LC-PROVED | yes |
| cl49 | consistent | k1 w01: LC-PROVED | yes |
| cl50 | consistent | k2 w09: LC-PROVED | yes |
| cl51 | consistent | k2 w07: LC-PROVED | yes |
| cl52 | consistent | k1 w17: LC-PROVED | yes |
| cl53 | consistent | k3 w08: LC-PROVED | yes |
| cl54 | consistent | k3 w05: LC-PROVED | yes |
| cl55 | consistent | k2 w16: LC-PROVED | yes |
| cl56 | tvd_under_cfl | s1 w01: MATCH; s2 w07: MATCH | yes |
| cl57 | tvd_under_cfl | s1 w03: MATCH; s2 w04: MATCH | yes |
| cl58 | tvd_under_cfl | k3 w06: POLE-ONLY | no |
| cl59 | local_max_principle_under_cfl | s1 w02: MATCH | yes |
| cl60 | entropy_stable_tadmor | s1 w07: MATCH | yes |
| cl61 | monotone_under_cfl | k2 w18: MATCH | yes |
| cl62 | tvd_under_cfl | k2 w10: MATCH | yes |
| cl63 | monotone_under_cfl | k1 w13: STRUCTURE_DIFFERS | no |
| cl64 | entropy_stable_tadmor | k2 w19: MISMATCH | no |
| cl65 | monotone_under_cfl | s2 w03: STRUCTURE_DIFFERS | no |
| cl66 | local_max_principle_under_cfl | k2 w17: MATCH | yes |
| cl67 | monotone_under_cfl | k3 w12: STRUCTURE_DIFFERS | no |
| cl68 | tvd_under_cfl | k3 w17: MATCH, MATCH | yes |
| cl69 | monotone_under_cfl | k1 w10: STRUCTURE_DIFFERS | no |
| cl70 | entropy_stable_tadmor | k3 w15: MATCH | yes |
| cl71 | monotone_under_cfl | s2 w01: UNDECIDED | no |
| cl72 | local_max_principle_under_cfl | k3 w02: MATCH | yes |
| cl73 | local_max_principle_under_cfl | k1 w14: MATCH | yes |
