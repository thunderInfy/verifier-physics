# SSPRK(5,4): our copy against the source (development report, not a result)

DEVELOPMENT, NOT A RESULT. This is a one-off check written 2026-12-02. It changes no kernel and does not touch
`physverify/schemes/ssp.py`. Every run below is produced by `uv run python tools/ssp54_source_check.py`, which
prints the two tables in sections 2 and 3. `--json` gives the same rows plus the derived inputs.

**Question.** The box kernel (`physverify/rk_box.py`) returns UNKNOWN for order 4 on `ssp.METHODS["ssprk54"]`.
Is that caused by how we transcribed the table (OURS), by the table as published (SOURCE), by both, or can we not
tell (UNDETERMINED)?

**Answer: SOURCE.** As printed, the 15-digit table gets UNKNOWN at the printed precision: the kernel cannot
certify order 4 on the printed box (its linearized conditions need a shift of ~1.35 half-widths). Whether an exact
order-4 tableau lies in that box is left open. Our 1e-15 edit changes nothing here. Our stored copy and the printed digits give the same verdict, and the same shift to
three decimals (1.351). Rounding the optimal method correctly to the same 15 places gives VERIFIED at order 4
(rk_box, with a re-checked Krawczyk certificate). So the printed digits are not a correct 15-place rounding of
the method. Some entries are off by up to 20 half-units of the last place.

## 1. Sources

We could not reach the primary source, Spiteri & Ruuth 2002 (SIAM J. Numer. Anal. 40(2) 469-491). We found no
open copy: Semantic Scholar lists it as closed access, and the authors' old SFU paper page returns 404. A PETSc
mailing-list post says that paper gives the methods in Butcher form; we have not checked this. All the digits
below come from secondary printings.

| # | Source | Where | What we saw | Digits of the 15-place Shu-Osher table |
|---|---|---|---|---|
| S1 | S. Gottlieb, "On high order strong stability preserving Runge-Kutta and multi step time discretizations", J. Sci. Comput. 25 (2005) 105-128; author PDF (cfm.brown.edu/people/sg/SSPreviewJSC.pdf) | journal p. 111, section "SSPRK(5,4)", which cites "[27] Table 4.3, [17, 31]". [27] is Ruuth, "Global optimization of strong-stability preserving Runge-Kutta methods", Math. Comput. (then to appear); [31] is the 2002 SIAM paper | the author's PDF in journal layout, read as a page image | identical to `ssp.py` except the last alpha: **0.386708617503269** (ours ...268). States c = 1.508 and c_eff = 0.377 (sic; 1.508/5 = 0.302) |
| S2 | Gottlieb, Ketcheson, Shu, "High order strong stability preserving time discretizations", J. Sci. Comput. 38 (2009); author post-print (davidketcheson.info/assets/papers/sspreview.pdf) | p. 23, section 3.1, display "SSPRK (5,4):" | post-print, read as a page image | same digits as S1, including alpha54 = **0.386708617503269**. c = 1.508, c_eff = 0.302 |
| S3 | Isherwood, Grant, Gottlieb, arXiv:1708.02595 | p. 10, "eSSPRK(5,4): Found by Spiteri and Ruuth [72]" | arXiv PDF, read as a page image | same as S1 except alpha54 = **0.386708617503268**, the same as our stored value |
| S4 | NodePy, `nodepy/runge_kutta_method.py`, `loadRKM`, `RK['SSP54']` (github.com/ketch/nodepy, master, read 2026-12-02) | the block just before `RK['SSP54'] = ...` | raw file text, quoted verbatim by two separate fetches that agree; we did not get a local copy | not the 15-digit table. It gives a canonical Shu-Osher form (beta = alpha/r) with 30 significant digits: r = 1.50818004918983792280394238804, a10 = 0.590832892341420170957903537198, a21 = 0.555629506348767435446866746921, a32 = 0.379898148511596956060493398669, a43 = 0.821920045606868811779872375082, a51 = 0.287389178564962746518285272323, a53 = 0.133743627067130938349876555961, a54 = 0.340859977185510849934857861978. Its comment says they were "computed to 700 digits" and that "the 2002 coefficients satisfy the order conditions only to about 1e-10" |
| S5 | OrdinaryDiffEq.jl, `lib/OrdinaryDiffEqSSPRK/src/ssprk_caches.jl`, `SSPRK54ConstantCache` | the constants | only a fetch tool's line-by-line quote; we did not read the file ourselves (**digits unconfirmed**) | as quoted, same as S1, with alpha54 = 0.386708617503269 and trailing zeros dropped |
| S6 | Micalizzi et al., arXiv:2501.12994, Appendix A, eqs. (33)-(34) | 30-digit Butcher tableau credited to D. Ketcheson | the arXiv HTML as quoted by a fetch tool (**digits unconfirmed**) | not used in the runs; see the note below |

We checked S4's digits independently, so we do not depend on the fetch alone. (i) At its 30-digit values the
order-4 conditions hold to about 4e-30. (ii) We computed the SSP coefficient of S4's exact rationals
(`ssp.coefficient`, exact root isolation) and got [1.50818004918983792279, 1.50818004918983792282]. That agrees
with S4's printed r to all 20 places. Garbled digits would not pass either test.

Note on S6 (a scratch run, not part of the script). As quoted, its 30-digit Butcher tableau has order 4 to about
1e-30: the second method gives REFUTED only at the 30th place, on condition [[[t]]] (required 1/24). But its SSP
coefficient is 1.50649487679910524969... (`ssp.coefficient`), not 1.508180..., and its c2 = 0.391752226869... is
3e-10 away from beta10 in S1 and S4. So, as quoted, it is a different order-4 method, not the optimal SSPRK(5,4).
This may be its own number or a transcription problem with the fetch; we did not settle which. It does not bear on
the classification. The "1e-10" remarks in S4 and S6 probably refer to the 2002 printing in Butcher form (not
seen). The 15-digit Shu-Osher table of S1 and S2 satisfies the order-4 conditions to 4.8e-16 (max |g| at the
printed values, table in section 3), not 1e-10.

The attribution in `ssp.py` ("Spiteri and Ruuth (2002) as printed, to 15 digits, in Shu-Osher form") is unverified.
The Shu-Osher table we can actually see is S1/S2, which cite Ruuth's Math. Comput. paper, Table 4.3, as well as the
2002 paper.

## 2. Digit diff: ssp.py against the printings

Against S1/S2 (printed), `ssp.py` differs in exactly one digit: alpha[5][4], stored 0.386708617503268 against
printed 0.386708617503269. This is the deliberate 1e-15 edit that `ssp.py`'s comment records; it makes the last
alpha row sum to exactly 1. The two one-entry boxes, [..2675, ..2685] and [..2685, ..2695] (times 1e-16), only
touch at an endpoint. The printed row sums to 1 + 1e-15, and inside the printed box that row can still sum to
exactly 1. Every other entry, and every exact 0 and 1, is identical. S3 prints ...268, the same as our copy.

Against the optimal method (S4 rewritten exactly into the same Shu-Osher layout; derivation in the docstring of
`nodepy_exact`; the script asserts that both forms give the same Butcher tableau), in half-units of the 15th place:

The script's column headers say "2002 printed" and "NodePy"; here they are S1/S2 and S4 (section 1). The
certificate column in section 3 shortens the script's text.

| entry | ssp.py stored | S1/S2 printed | S4-derived (22 places) | correct 15-place rounding | stored - S4 (half-ulps) | printed - S4 (half-ulps) |
|---|---|---|---|---|---|---|
| alpha[2][0] | 0.444370493651235 | 0.444370493651235 | 0.4443704936512325645531 | 0.444370493651233 | +4.87 | +4.87 |
| alpha[2][1] | 0.555629506348765 | 0.555629506348765 | 0.5556295063487674354469 | 0.555629506348767 | -4.87 | -4.87 |
| alpha[3][0] | 0.620101851488403 | 0.620101851488403 | 0.6201018514884030439395 | 0.620101851488403 | -0.09 | -0.09 |
| alpha[3][2] | 0.379898148511597 | 0.379898148511597 | 0.3798981485115969560605 | 0.379898148511597 | +0.09 | +0.09 |
| alpha[4][0] | 0.178079954393132 | 0.178079954393132 | 0.1780799543931311882201 | 0.178079954393131 | +1.62 | +1.62 |
| alpha[4][3] | 0.821920045606868 | 0.821920045606868 | 0.8219200456068688117799 | 0.821920045606869 | -1.62 | -1.62 |
| alpha[5][2] | 0.517231671970585 | 0.517231671970585 | 0.5172316719705831870513 | 0.517231671970583 | +3.63 | +3.63 |
| alpha[5][3] | 0.096059710526147 | 0.096059710526147 | 0.0960597105261389547318 | 0.096059710526139 | +16.09 | +16.09 |
| alpha[5][4] | 0.386708617503268 | 0.386708617503269 | 0.3867086175032778582169 | 0.386708617503278 | -19.72 | -17.72 |
| beta[1][0] | 0.391752226571890 | 0.391752226571890 | 0.3917522265718890583280 | 0.391752226571889 | +1.88 | +1.88 |
| beta[2][1] | 0.368410593050371 | 0.368410593050371 | 0.3684105930503720207502 | 0.368410593050372 | -2.04 | -2.04 |
| beta[3][2] | 0.251891774271694 | 0.251891774271694 | 0.2518917742716926398364 | 0.251891774271693 | +2.72 | +2.72 |
| beta[4][3] | 0.544974750228521 | 0.544974750228521 | 0.5449747502285199220374 | 0.544974750228520 | +2.16 | +2.16 |
| beta[5][3] | 0.063692468666290 | 0.063692468666290 | 0.0636924686662843587198 | 0.063692468666284 | +11.28 | +11.28 |
| beta[5][4] | 0.226007483236906 | 0.226007483236906 | 0.2260074832369076503935 | 0.226007483236908 | -3.30 | -3.30 |

Only alpha[3][*] in the printed table is within half a unit of the 15th place of the optimal method. The printed
table could still be within its box of SOME other order-4 method, since the order-4 five-stage methods form a
family. rk_box cannot certify order 4 on the printed box: its linearization needs a shift of 1.35 half-widths
(section 3), and that settles neither way whether such a method is in the box. The SSP
coefficient of our stored rationals is 1.50818004918982995..., which differs from S4's r at the 14th digit.

## 3. Verdicts (rk_box and the second method, orders 3 and 4)

Inputs:
* (a) `ssp.py` as stored; (b) S1/S2 as printed (the same layout with alpha54 = ...269; the row-sum conditions
  are part of rk_box's system).
* (c) S4 rewritten into the same layout and rounded to 25 places. This is our rounding: S4 gives about 30
  significant digits, and 25 places keep the true values well inside the box.
* (d) S4 rewritten and correctly rounded to 15 places: what a correct 15-digit printing would have been.

The second method (`secondmethod/secondmethod_rk.py`) reads only Butcher tableaux, so it cannot take (a)-(d) as
they are. It and rk_box are both also run on derived Butcher inputs: (a-exact) the exact Butcher tableau of (a),
a point; (a-15) that tableau rounded to 15 places, a box of the same precision but a different box from (a)'s;
(c-25) and (d-15) S4's Butcher tableau rounded to 25 and 15 places. (b) has no Butcher form, because its last row
is not consistent, so the second method cannot be run on (b) at all.

"Shift" is the optimum of rk_box's starting LP, min max |u| subject to the conditions linearized at the printed
values, in half-widths. "max |g|" is the largest residual at the printed values. Every VERIFIED and REFUTED
certificate from rk_box passed `rk_box_recheck` (inside `rk_box.order`).

| input | checker | p | verdict | shift | max \|g\| | certificate / reason |
|---|---|---|---|---|---|---|
| (a) stored | rk_box | 3 | VERIFIED | 0.346 | 4.84e-16 | Krawczyk, free set alpha[2][0], alpha[2][1], alpha[3][0], alpha[4][0], alpha[5][2], beta[3][2], beta[5][3], beta[5][4] (set 1 of 9) |
| (b) printed | rk_box | 3 | VERIFIED | 0.667 | 1.00e-15 | Krawczyk, same free set (set 1 of 9) |
| (c) S4, 25 places | rk_box | 3 | VERIFIED | 0.362 | 1.61e-26 | Krawczyk, same free set (set 1 of 9) |
| (d) S4, 15 places | rk_box | 3 | VERIFIED | 0.545 | 5.29e-16 | Krawczyk, same free set (set 1 of 9) |
| **(a) stored** | rk_box | 4 | **UNKNOWN** | **1.351** | 4.84e-16 | no condition excluded over the box; linearized conditions need max \|u\| = 1.351 > 1 (a linearization, not a proof of absence) |
| **(b) printed** | rk_box | 4 | **UNKNOWN** | **1.351** | 1.00e-15 | the same reason, max \|u\| = 1.351 |
| (c) S4, 25 places | rk_box | 4 | VERIFIED | 0.877 | 1.61e-26 | Krawczyk, 12 free entries: alpha[2][0], alpha[3][0], alpha[3][2], alpha[4][0], alpha[5][2], alpha[5][4], beta[1][0], beta[2][1], beta[3][2], beta[4][3], beta[5][3], beta[5][4] (set 1 of 13) |
| **(d) S4, 15 places** | rk_box | 4 | **VERIFIED** | 0.693 | 5.69e-16 | Krawczyk, the same 12 free entries (set 1 of 13) |
| (a-exact) | rk_box | 3 | REFUTED | - | 4.84e-16 | exact point: condition t, sum b = 0.99999999999999951615... != 1 |
| (a-exact) | second | 3 | REFUTED | - | - | condition sum_i b_i Phi_i(t) = 1: value 0.99999999999999951615... |
| (a-15) | rk_box | 3 | VERIFIED | 0.329 | 1.72e-16 | Krawczyk, free set b[1], b[2], b[4], b[5] |
| (a-15) | second | 3 | VERIFIED | - | - | Poincare-Miranda, all 4 conditions |
| (c-25) | rk_box | 3 | VERIFIED | 0.465 | 1.00e-25 | Krawczyk, free set b[1], b[2], b[4], b[5] |
| (c-25) | second | 3 | VERIFIED | - | - | Poincare-Miranda, all 4 conditions |
| (d-15) | rk_box | 3 | VERIFIED | 0.581 | 1.00e-15 | Krawczyk, free set b[1], b[2], b[4], b[5] |
| (d-15) | second | 3 | VERIFIED | - | - | Poincare-Miranda, all 4 conditions |
| (a-exact) | rk_box | 4 | REFUTED | - | 4.84e-16 | exact point: condition t, as at order 3 |
| (a-exact) | second | 4 | REFUTED | - | - | condition sum_i b_i Phi_i(t) = 1, as at order 3 |
| (a-15) | rk_box | 4 | VERIFIED | 0.736 | 4.02e-16 | Krawczyk, free set A[3][1], A[4][1], A[5][1], A[5][3], b[1], b[2], b[3], b[5] |
| (a-15) | second | 4 | VERIFIED | - | - | Poincare-Miranda, all 8 conditions |
| (c-25) | rk_box | 4 | VERIFIED | 0.643 | 1.00e-25 | Krawczyk, same free set |
| (c-25) | second | 4 | VERIFIED | - | - | Poincare-Miranda, all 8 conditions |
| (d-15) | rk_box | 4 | VERIFIED | 0.678 | 1.00e-15 | Krawczyk, same free set |
| (d-15) | second | 4 | VERIFIED | - | - | Poincare-Miranda, all 8 conditions |

Readings:
* (a) and (b) agree at both orders: VERIFIED at 3, UNKNOWN at 4 with the same shift. Our 1e-15 edit is not what
  decides the order-4 verdict.
* On every input both checkers see, they agree.
* (a-exact) is REFUTED by both checkers at order 1, so at 3 and 4 too. Read as exact rationals, the 15-digit
  numbers are not even consistent (sum b = 1 - 4.8e-16). That is why box semantics are needed here at all.
* (a-15) is VERIFIED at order 4 by both checkers. The same stored method, printed in Butcher form to 15 places,
  has a box that holds an exact order-4 tableau. The UNKNOWN is about the 15-place Shu-Osher box, not about the
  method being far from order 4. The Shu-Osher box and the Butcher box are different sets of methods.
* (d) is VERIFIED at order 4. A correct 15-place rounding of the optimal method in the same layout decides fine.

## 4. Classification

**SOURCE.** UNKNOWN at the printed precision: the kernel cannot certify order 4 on the printed box (linearized
shift ~1.35 half-widths). The question of an exact order-4 tableau in that box is open.

* Not OURS. Our only difference from S1/S2 is the 1e-15 edit to alpha54, and it does not change the verdict. The
  printed digits (b) are UNKNOWN for the same reason and with the same shift as our copy (a). S3 prints our value.
* Not BOTH. Only the source's digits matter to the verdict. Our edit changes the box but not the answer.
* No checker gives REFUTED for (a) or (b) at order 4. The interval enclosures exclude no condition over the box,
  and no certificate is found either: the kernel cannot certify order 4 on the printed box, in either direction.
* Limit of this classification: the primary 2002 SIAM text was not seen. "SOURCE" here means the 15-digit
  Shu-Osher table as printed in S1 and S2 (author PDFs). If the 2002 paper prints only a Butcher tableau, as one
  secondary remark says, our table is not from it, and the `ssp.py` attribution should say S1/S2 (or Ruuth's Math.
  Comput. Table 4.3, which was not seen either).

## 5. What a fix would touch (no fix made)

The finding is SOURCE, so `ssp.py` has no transcription error to correct. If the team wants a SSPRK(5,4) entry
that the kernel decides, the options and what each would touch are:
* Keep the printed table as the "as printed" entry and record its UNKNOWN as the expected verdict. That touches
  only `tests/test_rk_box.py`, `test_the_printed_ssp54_shu_osher_form_gets_a_supported_verdict`, which today
  accepts UNKNOWN with any reason. The test could pin the reason (shift 1.351).
* Add a second entry, e.g. `ssprk54_nodepy`, holding S4's digits (the canonical form, or the rewritten layout
  rounded to 25 places). That touches `physverify/schemes/ssp.py` METHODS, which sits under `schemes/`, a Lean key
  path, so the Lean key and `numbers.tex` would move. It also touches `tests/test_ssp.py`, whose C value would
  become 1.508180049189837922...
* Correct the attribution comment in `ssp.py` (S1/S2, the 15-digit table, the ...269 versus ...268 printings).
  This is the same file, with the same Lean-key cost.
