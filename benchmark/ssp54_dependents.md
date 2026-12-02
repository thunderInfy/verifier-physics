# SSPRK(5,4): what depends on the stored table, and would the 1e-15 edit move it? (development report)

DEVELOPMENT, NOT A RESULT. A one-off check written 2026-12-02. It changes no kernel and does not touch
`physverify/schemes/ssp.py`. Every number below comes from `uv run python tools/ssp54_dependents.py` (about 30 s;
`--json` gives the same rows).

**Answer: the 1e-15 edit moves 0 recorded outputs.** No verdict word, printed number or test changes. The SSP
coefficient C is the same number for both tables, not just the same enclosure. The edit changes row 5 of the
Butcher matrix K, and C is fixed by entries of rows 3 and 4.

## The two tables

* STORED: `ssp.METHODS["ssprk54"]` (`physverify/schemes/ssp.py:83`), with alpha[5][4] = 0.386708617503268.
* PRINTED: the same table with the printed alpha[5][4] = 0.386708617503269 (S1/S2 in `benchmark/ssp54_source_check.md`,
  on branch `work/w0468-ssprk-5-4-our-copy-vs-source-report`).

The code refuses PRINTED as it stands. `ssp.shu_osher_K` raises `Unsupported: row 5 of alpha sums to
1000000000000001/1000000000000000, not 1`. Had the stored copy been the printed digits, every consumer below would
have got UNKNOWN (checks) or an exception (tests). That is the literal answer, and it would have moved
everything. The edit was made to avoid exactly that. The useful question is the one the team asked: what do the
numbers do? To answer it, the script uses the **K reading** of PRINTED: the same recursion K_ik = beta_ik +
sum_{k<l<i} alpha_il K_lk, without the row-sum check. alpha_i0 never enters K, so this drops the stray
(1 + 1e-15) u_0 term of the last stage. Every PRINTED number below is the unmodified `ssp.py` code run on that K.
The script does this by swapping in an unchecked copy of `shu_osher_K` inside its own process.

## Consumers found

Searched: `ssprk54`, `ssp54`, `SSPRK(5,4)`, the digits `0.3867086175032`, every user of `ssp.METHODS`,
`method_K` and `coefficient`, `lean/` (for the method and its digits), `papers/*/numbers.tex`, and every file naming
`schemes/ssp/advection-muscl-minmod-ssprk54.json`.

Consumers of the stored method (by the name `"ssprk54"` or by iterating `ssp.METHODS`):

1. `schemes/ssp/advection-muscl-minmod-ssprk54.json`, the only spec that names the method (`claims.ssp.method`).
   Its verdicts are recorded in `tests/test_ssp.py:155`, `papers/scheme-claims/quantifier_rule_measured.json:2547`
   and `:7488`, and the `lean_measured_*.json` stores (claim `ssp_preserves` VERIFIED, guarantee "exact").
2. Tests: `tests/test_ssp.py:29` (enclosure), `:42` (order conditions to 1e-14), `:66` (certificate), `:80` (entries
   nonneg up to C), `:101` (class witness), `:190` (the `rk_stages` helper; no value asserted),
   `tests/test_ssp_class.py:116-117`.
3. Docs: `docs/class-theorems.md:130` (C "around 1.50818004918983") and `:150` (TVD up to nu = 3/4).
   `docs/spec-format.md:138` only lists the name. `tests/test_spec_format_doc.py:109` only parses it.

Not consumers (checked):

* **Lean.** No theorem names or uses SSPRK(5,4). `lean/PhysVerify/SSP.lean` has `ssprk33` only. The Lean store rows of
  the MUSCL/SSPRK(5,4) unit are the `consistency` and `conservation` theorems of the MUSCL flux, which do not involve
  the time stepper. `ssp_preserves` is labelled "exact" (Python), not "proven (Lean)".
* **Set-4 spec `ssp54-printed-coefficient`** (`benchmark/later_readings/specs_v4_r1.json:309`) and **dev spec
  `ssp-coefficient-5stage-4th-order-printed`** (`specs_dev_v4_r1.json:340`). Both supply their own arrays and do not
  reference the stored method. Their digits give the same rationals as STORED, including ...268. The dev spec writes
  `0.39175222657189` and `0.06369246866629`, the same values without the trailing zero. The clean-room readers
  had no copy of `ssp.py`, and the source view they were given does not contain the digits, so ...268 came from the
  readers themselves. S3 (arXiv:1708.02595) prints ...268. The recorded verdict, REFUTED for `C = 1.508`,
  and the paper numbers built on it (`papers/scheme-claims/numbers.tex:631` `v4.round.C` = 1.508180, `:636`) are
  therefore not affected by `ssp.py` at all. As a side check: with ...269 in those specs, the literal code path gives
  UNKNOWN (the row-sum refusal), and the K reading gives REFUTED again.
* **`benchmark/READING_POLICY_PREREG.md:1268`** pins the sha256 of the scheme JSON, not of `ssp.py`.
* **Text mentions only:** `benchmark/outside_v2/*.jsonl` and `policy_dev/stripped_all.jsonl` (a gamma* table entry
  "SSPRK(5,4) 1.312" from another paper); `docs/FAULTS.md:40` and `docs/dev-rerun-wrong-fields.md` (about the set-4 and
  dev specs above).
* **`secondmethod/`, `tools/mutate.py`:** no use of the method.
* **The box kernel (`rk_box.py`) is not on main.** Its order-4 verdict on both tables is in the source-check report:
  UNKNOWN for both, with the same shift of 1.351.

## Table

PRINTED = the K reading. Enclosures: lo rounded down and hi rounded up at 20 places.

| consumer | file:line | stored value | printed-entry value | difference | recorded output | moves? |
|---|---|---|---|---|---|---|
| C of SSPRK(5,4), exact enclosure (width < 2^-64) | `physverify/schemes/ssp.py:281` | [1.50818004918982995335, 1.50818004918982995339] | [1.50818004918982995335, 1.50818004918982995339] | 0 (same number; see below) | not recorded as a number | - |
| ratio of the stated Shu-Osher form, min alpha/beta | `physverify/schemes/ssp.py:155` | 379898148511597/251891774271694 = 1.50818004918982995338 | the same (alpha32/beta32; alpha54/beta54 is not the min) | 0 | not recorded | - |
| `test_ssprk54_enclosure` | `tests/test_ssp.py:29` | passes | passes | - | pass | no |
| `test_ssprk54_is_fourth_order_to_rounding`, max \|got - want\| of the 8 conditions | `tests/test_ssp.py:42` | 4.8385e-16 (sum b = 0.99999999999999951615...) | 4.5116e-16 (sum b = 1.00000000000000045116...) | -3.27e-17 | pass (< 1e-14) | no |
| certificate: admissible form of the same method, none above C | `tests/test_ssp.py:66` | ratio r = 1.50818004918854012743, same method | the same | 0 | pass | no |
| entries nonneg on [0, lo], one negative at hi | `tests/test_ssp.py:80` | holds (row-5 entries also >= 0 on [0, hi]) | holds | - | pass | no |
| class witness above C, new step negative | `tests/test_ssp.py:101` | negative new step | negative new step | - | pass | no |
| `ssp_coefficient` C >= 3/2, C <= 3/2 | `tests/test_ssp_class.py:116` | VERIFIED / REFUTED | VERIFIED / REFUTED | - | VERIFIED / REFUTED | no |
| MUSCL-minmod + SSPRK(5,4): forward-Euler range cfl / r | `schemes/ssp/advection-muscl-minmod-ssprk54.json` | 1191741/2396480 = 0.49728810588863666711 | the same | 0 | forward Euler certified on it (MUSCL minmod is TVD to 1/2) | no |
| same scheme: claim `ssp_preserves`; checks `ssp` / `ssp_linear` / `ssp_violation` | same; recorded in `tests/test_ssp.py:155`, `papers/scheme-claims/quantifier_rule_measured.json:2547, :7488`, `lean_measured_*.json` | VERIFIED; VERIFIED / NOT_APPLICABLE / UNKNOWN | VERIFIED; VERIFIED / NOT_APPLICABLE / UNKNOWN | - | VERIFIED; VERIFIED / NOT_APPLICABLE / UNKNOWN | no |
| C printed in the `ssp` detail (`%.15g`) | `physverify/schemes/ssp.py:515` | 1.50818004918983 | 1.50818004918983 | - | detail text only | no |
| docs: C "around 1.50818004918983"; "TVD up to nu = 3/4" | `docs/class-theorems.md:130`, `:150` | 1.50818004918983; 3/4 | 1.50818004918983; 3/4 | - | as printed | no |

**Why C is exactly the same.** The script checks each step exactly:

* (i) K rows 0 to 4 are identical, because alpha[5][4] enters only row 5.
* (ii) The binding entries are P_30, P_31, P_40 and P_41 for both tables. They are polynomials from rows 3 and 4, so they
  are the same polynomials.
* (iii) For each table, every row-5 entry (v_5, P_5k) is >= 0 on [0, hi], decided exactly by `univariate.nonneg_on`.

C is the first sign change of these entries, so it is the first root of the same polynomials in both. It also
appears to equal the stated form's ratio alpha32/beta32 = 379898148511597/251891774271694, which lies in the
enclosure. We have not proved that equality. `ssp.coefficient` reports an enclosure because its search for a
simplest rational does not reach a denominator of 2.5e14.

**What the edit does move (not recorded anywhere).** Row 5 of K, the weights b, changes by about 1e-15 x K[4][k]:
for example b_4 moves by exactly 0.544974750228521e-15. With it move sum b (gamma_1 of the stability polynomial,
0.99999999999999951615 -> 1.00000000000000045116), gamma_2 to gamma_4 (by below 1e-15), and the order-condition
residuals: with the printed entry the largest is 4.5e-16 instead of 4.8e-16, and both are below the test's 1e-14.
gamma_5 is unchanged. No consumer records any of these. The one check that would read the stability polynomial,
`ssp_linear`, is NOT_APPLICABLE on the MUSCL scheme because the scheme is nonlinear.

## Limits

* This covers main as of the branch point (`2c5aaa6`) and the box-kernel branch only through the w0468 report.
* The K reading is our interpretation of an inconsistent printed form. With the printed digits the code would refuse
  the table rather than give these numbers.
