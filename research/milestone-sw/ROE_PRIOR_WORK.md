# Roe depth positivity: what published work already says

## Verdict

**No prior statement found in the sources listed** for our sharp one-step
limits, or for our multi-step and controller results on wet data.
**The verdict is provisional.** When it was first written, two sources had
not been read: Einfeldt, Munz, Roe and Sjögreen (1991), then the likeliest to
overlap, and Bouchut's 2004 book.

**Note, 2026-12-23.** Both have been read since: the 1991 paper in full, the
book in part. So has Gallice (2003), except for some algebra that was only
skimmed. Notes: [ROE_PRIOR_ART](../next-paper/derived-cfl/ROE_PRIOR_ART.md).
The verdict has not changed: no earlier statement of a CFL number for positive
depth with the unmodified Roe scheme was found. It is still provisional,
because three papers by Murillo et al. (two of 2009, one of 2010) were unread
on that date; the next note updates this.
Details are [below](#not-read-and-what-to-look-up).

**Note, 2026-12-24.** Murillo and Navas-Montilla (2016) is now read in part, from
extracted text. It has a time-step restriction for positive depth with Roe's
solver that depends on the data. It gives no CFL number for it, but minimised
over wet data (our calculation) it gives our one-step constant 0.885433. See
section 7 of [ROE_PRIOR_ART](../next-paper/derived-cfl/ROE_PRIOR_ART.md).
Murillo and García-Navarro (2010) is read too (section 8 there). None of our
limits is in it. It restricts the step by the data at one subcritical face when
the Roe middle depth is negative, and states no one CFL number for all wet data.
The verdict stays provisional: three papers by Murillo et al., two of 2009 and
one of 2007, are unread.

**Note, 2026-12-25.** Those three are read too (sections 9–11 of
[ROE_PRIOR_ART](../next-paper/derived-cfl/ROE_PRIOR_ART.md)). None states one of our
limits. One of 2009 (J. Comput. Phys. 228) has a whole-cell reference step for
positive depth, (49), that depends on the data; minimised over wet data (our
calculation) it gives 0.885433. The wording of (97)–(98) in the 2007 paper, p. 562,
allows two readings. The literal one lists (98), new values between neighbouring
ones, as a second condition next to the Courant condition in Roe speeds, and we
claim no conflict. That Courant condition does not by itself keep the depth
positive on wet data (our exact example, section 9 there).

**Later note, 2026-12-25.** The group's 2006 paper (Int. J. Numer. Meth. Fluids 52,
1059–1092) is read too (section 12 there). None of our limits is stated in it. Its
(73) is the same rule as (49), and it is the earliest source we found for this
whole-cell step. The verdict stays provisional: it holds for the sources we read,
and some works they cite are unread.

Part of what we have is already known, or follows in a few lines:

| Our statement | Status |
|---|---|
| Middle depth of the Roe solver, and when it is negative | **Known**: Pelanti et al. (2011), eq. (48) |
| Roe is not depth-positive in general | **Known**: 1991 paper (read; Euler, not shallow water; proof through intermediate states), and many later ones |
| No CFL number suffices without the wet condition ([ROE_CFL](ROE_CFL.md)) | **Known in kind**: Gressier et al. define exactly this failure; we saw no explicit Roe example with a CFL number |
| Wave CFL ≤ 1/2 is safe when all Roe middle depths are nonnegative | **Known**: Pelanti et al., Lemma 4.2 |
| Some positive CFL number suffices on wet data | **Implied**: 1/5 follows from eq. (48) in a few routine lines (below) |
| Sharp limits on wet data ([ROE_WET](ROE_WET.md)): wave CFL 1/A ≈ 0.4261, state CFL 1/B ≈ 0.8853 | No prior statement found in the sources listed |
| Two safe steps, unlimited steps on one or two cells, failure at step three ([ROE_HALF](ROE_HALF.md), [ROE_TWO_CELLS](ROE_TWO_CELLS.md), [ROE_LATER](ROE_LATER.md)) | No prior statement found on wet data. On vacuum-forming data, Pelanti et al. report later-step failure numerically |
| Adaptive control accepts the failing steps ([ROE_CONTROLLER](ROE_CONTROLLER.md)) | No prior statement found in the sources listed |

The mathematics behind the sharp limits is elementary calculus on known
formulas. What the sources lack is the wet restriction, the constants and
the sharpness, not a method.

## Terms

Two CFL numbers appear. **Wave CFL** uses the largest Roe wave speed S.
**State CFL** uses M = max(|u| + c) over cells, c = √(gh). Always S ≤ M.
**Wet** means u_R − u_L < 2(c_L + c_R) at every oriented interface, so that
the exact Riemann solution has no dry region.

## Sources read

"Image" means we viewed page images. "Text" means we read extracted text
only, because the page images could not be fetched. For Pelanti et al. the
one formula we rely on, (48), was rederived and checked exactly.

| Source | Read as | Closest statement | Page |
|---|---|---|---|
| Pelanti, Bouchut, Mangeney, JCP 230 (2011) 515–550, [author preprint](https://www.ipgp.fr/~mangeney/Pelantietal2010.pdf) | Text, whole paper with Appendix A | Lemma 4.2, eq. (48), and the test of §8.1.2; quoted below | preprint 8, 22, 30–33 |
| Gressier, Villedieu, Moschetta, JCP 155 (1999), [open copy](https://openscience.isae-supaero.fr/digitalCollection/DigitalCollectionAttachmentDownloadHandler.ashx?parentDocumentId=5574&documentId=11534&skipWatermark=true&skipCopyright=true) | Image, 199–213 | Sharp positivity CFL constants for flux vector splitting, not Roe | 200–213 |
| Calgaro, Creusé, Goudon, Penel (2013), [author copy](http://www-sop.inria.fr/members/Thierry.Goudon/article_Calgaro_et_al.pdf) | Image, 7–9 and 26–27; rest text | "The most famous … scheme that does not work is the Roe scheme" | copy 26 |
| Perthame, Shu (1996), [ICASE 93-67](https://ntrs.nasa.gov/citations/19940014844) | Image, 1–5 | Assumes a positive first-order flux under a state CFL ≤ α₀. Names Godunov, Lax–Friedrichs, Boltzmann-type and HLL; Roe is not listed | report 4 |
| Audusse et al. (2004), [preprint 2003-044](https://www.math.ntnu.no/conservation/2003/044.html) | Text, 1–18 | Prop. 2.2 *assumes* the flux "preserves the nonnegativity of h by interface". Roe is named as a possible starting solver, with no CFL number | preprint 7 |
| Clawpack, [Riemann book](http://www.clawpack.org/riemann_book/html/Shallow_water_approximate.html) | Web page, "Positivity" | For h = 1, u = ∓1.5: "the Roe solver does not always guarantee this". No CFL number | – |
| George, [dissertation](https://faculty.washington.edu/rjl/students/dgeorge/DLGeorgeDissertationSS.pdf) | Text | "Unfortunately the Roe solver fails to maintain positivity of the depth h". Courant 1/2 "is sufficient" for depth-positive solvers | 27, 30 |
| Pelanti, Quartapelle, Vigevano, [entropy-fix review](https://perso.ensta.fr/~pelanti/ef_PQV.pdf) | Text, §6 | "If the two computed intermediate states are physical, the positivity of the solution is naturally preserved" | 37–42 |
| Cordier, Degond, Kumbaro, [arXiv 1110.0597](https://arxiv.org/pdf/1110.0597) | Text | On the 1991 paper: "no linearized Riemann solver, including the Roe scheme, is positively conservative" | intro, §4.1 |
| Roe wetting and drying paper, [open copy](https://www.researchgate.net/publication/317933037_Wetting_and_drying_numerical_treatments_for_the_Roe_Riemann_scheme) | Text | "an a priori analytically deducted CFL condition cannot be defined" | not visible in text |
| Morales de Luna, Castro, Parés, [arXiv 1210.6265](https://arxiv.org/abs/1210.6265); [arXiv 1711.09272](https://arxiv.org/abs/1711.09272) | Text, searched | No CFL number for classical Roe | – |
| LeVeque (2002) | Quotations in [SCOPE](SCOPE.md) only | Negative Roe middle depth; no CFL number | 327–328 |

Preprint page p of Pelanti et al. should be journal page p + 514. That is
our inference from the page range. The two Pelanti
links (ipgp.fr and ensta.fr) timed out from our machine; we read their text
through a web extraction service. Shorter searches of the Zhang–Shu and Xing
positivity papers found only state-CFL conditions for fluxes already
assumed or shown positive, never for Roe.

## The questions

**Is there a CFL condition under which one Roe step stays positive?**
Only conditionally. Pelanti et al., Lemma 4.2 (p. 8), covers a Godunov-type
scheme: it "is positivity preserving if the Riemann solution states
generated by the associated Riemann solver belong to X for any choice of the
initial Riemann data in X, and under the condition CFL ≤ 1/2". The CFL there
uses the solver's own wave speeds. It is sufficient only, and nothing is said
about sharpness. Classical Roe fails the hypothesis, as the same page explains
through eq. (48): with a negative middle depth "the numerical scheme will
likely produce negative discrete values of h". Appendix A builds a
*modified*, positive Roe matrix and gives no CFL number for the classical one.

**Is any CFL number shown sharp?** Yes, but for other schemes. Gressier et
al. call a scheme positively conservative "if and only if there exists a
constant χ" that works for all data (p. 203), with state CFL, and find the
greatest constant: 1 for van Leer (p. 210) and 1 for Steger–Warming (p. 213).
So the *question* we ask is established. They do not ask it of Roe, because
schemes needing arbitrarily small steps "will not be considered" (p. 200).

**Is the data restricted to wet exact solutions?** Not in anything we read.
The nearest is qualitative. Calgaro et al. (p. 26) write that positivity of
the numerical state is not required "if the numerical state is far enough
from the critical region (ρ=0,p=0) and if gradients are not too steep. That
is why Roe scheme provides admissible results in many cases".

**Is it shown that no CFL number suffices without a restriction?** Gressier
et al. define a non-positive scheme by this property (p. 203, eq. 14): for
every constant some data fail. They attribute Roe's failure to the 1991 paper
(p. 200). That paper proves, for the Euler equations, that for some data every
linearised solver has an intermediate state whose density or internal energy is
not positive (Prop. 3.1, pp. 276–278). It attaches no CFL number to this.

**Is anything said about several steps?** Two statements come close.

- Pelanti et al., §8.1.2 (p. 22), h = 0.1, u = ∓3, negative middle depth:
  "This does not lead immediately to unphysical cell values of h.
  Nonetheless, Roe solver crashes after few time steps by computing negative
  h at the two cells adjacent to the initial interface, even when the
  computation is performed with CFL number very small (e.g. CFL = 0.1)".
  So safe first steps followed by failure at small CFL is **already
  reported**. The evidence is numerical, and the data form a vacuum
  (6 > 2(c_L + c_R) ≈ 3.96). It is outside our wet class, and so does not
  contain [ROE_LATER](ROE_LATER.md), where every initial interface is wet.
  The same start with an entropy fix: [ROE_EFIX_BOUND.md](ROE_EFIX_BOUND.md), section 9.
- Gressier et al. (p. 203): a non-positive scheme may need "an extremely
  small time step" and "may not be able to produce a physically admissible
  solution after a finite period of time". This is a remark, not a theorem.

**Is anything said about adaptive time-step control?** Nothing found beyond
reducing the CFL number by hand for a hard test.

## Can our constants be obtained in a few lines?

Take a cell of depth H and sound speed C, and a neighbour of depth r²H. Let
b = √((1+r²)/2), and let d be the velocity jump (right minus left) over C.
The outer waves have Roe speeds û ∓ bC.

1. **Middle depth.** Eq. (48) reads
   h* = (h_L + h_R)/2 − √(h_L h_R) Δu/(2ĉ). Dividing by H gives
   z = b² − rd/(2b). This is our formula exactly.
2. **Wet bound.** Wet means d < 2(1+r), so z > b² − r(1+r)/b. Since
   1 + r ≤ 2b, z > b² − 2r = ((r−2)² − 3)/2 ≥ −3/2.
3. **Loss at one face.** In units of H, the depth loss is
   L = (P−Q)(1−z) + Q(1−r²) with 0 ≤ Q ≤ P ≤ S, where P and Q are the sizes
   of the wave speeds pointing into the cell. Hence L ≤ S max(1−z, 1−r², 0).
4. **A crude constant.** By step 2, 1 − z < 5/2. The two faces together lose
   less than 5S, so **wave CFL ≤ 1/5 is safe**, and so is state CFL ≤ 1/5
   because S ≤ M.
5. **A better constant, still short.** Keep r in step 2:
   1 − z < W(r) = (1−r²)/2 + r(1+r)/b. With A = max W, two faces give wave
   CFL ≤ 1/(2A) ≈ 0.2131. This is the usual split of a cell into two halves,
   as in Lemma 4.2.
6. **Recovering the known case.** If all middle depths are nonnegative, then
   L ≤ S and wave CFL ≤ 1/2 keeps depths nonnegative: Lemma 4.2 for Roe.
   Our limit 0.4261 is smaller because wet data allow z < 0. The two agree.

**Where the short route stops.** The limits 1/A and 1/B are larger than 1/(2A)
by a factor of 2 and about 4.2. Removing that loss needs the coupling of the
two faces through the shared cell velocity: both cannot lose at the full
rate at once. [ROE_WET](ROE_WET.md) does this in about a page of elementary
calculus. We found no shorter route and no source that does it. The converse
is short: the two-cell family in ROE_WET shows directly that neither limit can
be raised. A specialist who asked this question could plausibly derive both
constants from known formulas.

## Checks against known special cases

No source contradicts us. Computed in Python with exact rationals or
outward-rounded intervals:

| Check | Result |
|---|---|
| Eq. (48) against our middle depth | Equal exactly in three rational cases |
| LeVeque (2002), Fig. 15.3(b) data | middle depth −0.8 |
| Clawpack example, h = 1, u = ∓1.5 | −0.5 |
| Pelanti §8.1.2 | −0.20289; the paper prints −0.2029 |
| Interval cover of the ratio r (W < 0 for r > 4) | 1/A ≥ 0.426146, 1/B ≥ 0.885275 |
| Exact values of W and T (ROE_WET) at r = 79/47 | 1/A ≤ 0.42633, 1/B ≤ 0.88545 |
| Pelanti §8.1.2 rerun, first negative depth | step 26 at wave CFL 0.1, step 4 at 0.5, step 2 at 0.9, in the two cells next to the interface |

The last row confirms the published crash. "Few time steps" is 26 at CFL 0.1.
The wetting and drying paper's remark that no CFL condition can be defined is
right for unrestricted data. Ours holds for wet data only.

## Not read, and what to look up

**Note, 2026-12-23.** The list below is kept as written. Since then we read
five sources for the one-step bound; notes and page numbers are in
[ROE_PRIOR_ART](../next-paper/derived-cfl/ROE_PRIOR_ART.md).

| Item | Read since |
|---|---|
| 1, Einfeldt et al. | all pages |
| 2, Bouchut | pp. 13–32, 47–52, 86–89, 121–125; the rest searched by keyword |
| 3, Batten et al. | pp. 1561–1566; the rest searched by keyword |
| 5, Gallice | all pages; the MHD algebra on pp. 684–695 only skimmed |
| 6, Murillo and García-Navarro (2012) | pp. 6861–6878, 6885–6889, 6904–6906; the rest searched by keyword |

*Verdict unchanged.* None of the five states a CFL number for positive depth
with the unmodified Roe scheme, and none directly implies our one-step bound.
On the questions in item 1: the 1991 paper proves failure through the
intermediate states of the linearised solver, for the Euler equations, with no
CFL number attached. In its tests, at CFL 1/2, Roe's scheme "explodes after a
few time-steps". The notes check the one-step bound only, not our multi-step
and controller results.

*Still unread:* Linde and Roe (item 4), Dubroca (item 5) and Parent (item 6,
abstract only). Also three papers not listed below: Murillo et al., Int. J.
Numer. Meth. Fluids 60(12) (2009) 1351–1377, doi 10.1002/fld.1939 (corrected
2026-12-24; we had volume 56, 661–686, which is another paper); Murillo et al.,
J. Comput. Phys. 228 (2009) 5539–5573; and Murillo, García-Navarro, Burguete and
Brufau, Int. J. Numer. Meth. Fluids 54(5) (2007) 543–590, doi 10.1002/fld.1417.
Of the unread works we saw cited, these three are the likeliest to hold a
time-step condition for Roe's scheme in shallow water, so they, not item 1, are
now the ones to check before any claim of priority.

*Update, 2026-12-24:* the third paper here used to be Murillo and García-Navarro,
J. Comput. Phys. 229 (2010) 4327–4368. It is now read, and none of our limits is in
it: [ROE_PRIOR_ART](../next-paper/derived-cfl/ROE_PRIOR_ART.md), section 8. The
2007 paper is added.

*Update, 2026-12-25:* all three are read, and none of our limits is stated in them
(same file, sections 9–11). The 2006 paper named in the notes at the top is read as
well, with the same result (section 12).

1. **Einfeldt, Munz, Roe, Sjögreen**, JCP 92 (1991) 273–295,
   doi 10.1016/0021-9991(91)90211-3. **This one can change the verdict.** Read
   the section on linearised solvers and p. 285. Look for (a) any condition
   on the data under which Roe stays positive, especially one comparing Δu
   with the sound speeds, (b) any CFL number attached to it, and whether it
   is sharp, and (c) whether failure is proved for every time step or only
   through a negative middle state. The entropy-fix review says the failure
   is shown "at least for a certain class of symmetrical Riemann problems".
   Cordier et al. (§4.1) say the negative result "only applies to Roe's
   matrices based on Jacobian matrices", which includes the classical one.
2. **Bouchut**, *Nonlinear Stability of Finite Volume Methods for Hyperbolic
   Conservation Laws* (2004): the sections on approximate Riemann solvers, the
   Roe solver, and CFL conditions by interface.
3. **Batten, Clarke, Lambert, Causon** (1997): abstract only. It says
   positivity "cannot be guaranteed by any linearized approximate Riemann
   solver". Check for a CFL number.
4. **Linde and Roe**, AIAA 97-2098: source of a positivity definition with a
   CFL-like condition, according to Gressier et al. (p. 200).
5. **Dubroca** (1999) and **Gallice** (2003,
   doi 10.1007/s00211-002-0430-0): positive Roe-type schemes. Check for a
   remark on the classical Roe matrix.
6. **Murillo, García-Navarro** (2012, doi 10.1016/j.jcp.2012.06.031) and
   **Parent** (2013, abstract only): time-step limits for depth positivity in
   Roe-type schemes. Check for a restriction to wet data.

The absence of a statement in a search is weak evidence. Item 1 has been read.
So has the 2010 paper by Murillo and García-Navarro (update, 2026-12-24). Three
papers by Murillo et al. (two of 2009, one of 2007) are still unread and should be
checked before any claim of priority. *Update, 2026-12-25:* these three and the
2006 paper named in the notes at the top are read. Works they cite are still unread;
they are listed at the ends of sections 8–12 of
[ROE_PRIOR_ART](../next-paper/derived-cfl/ROE_PRIOR_ART.md).
