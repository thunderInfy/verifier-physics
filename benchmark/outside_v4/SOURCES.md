# Outside benchmark v4: sources and access check

Accessed 2026-11-28. "Accessed: yes" means we downloaded the PDF at the URL given, extracted its text layer and could
read it; every quote in `items.jsonl` and `known_false.jsonl` comes from that text. A source we could not open, or
whose text could not be quoted, is listed under "Dropped" with the reason, and nothing from it is used.

None of these sources, nor another version of the same work, appears in `benchmark/outside/SOURCES.md` (v1),
`benchmark/outside_v2/SOURCES.md` (v2) or `benchmark/outside_v3/SOURCES.md` (v3). The collector read those three
files only to exclude their sources. Some authors recur across versions (a different work by the same author is a
different source).

**Topic choice is not independent of v1, v2 and v3.** The list of topics to cover (time stepping, limiters, monotone
and TVD schemes, entropy, positivity, high-order reconstruction, DG, systems, multi-D) was written by the team after
seeing the v1, v2 and v3 results. The sentences within each source are then taken by the fixed sampling rule in
`README.md`, not chosen.

Where we read a preprint or report, the journal reference after "published in" is for identification only: we did not
open the journal version, and its volume and page numbers were not checked against it.

Type is `paper` (journal article, preprint or technical report) or `notes` (lecture notes). `status` tracks
collection (`pending` / `done`) so an interrupted run can continue from the next source.

## Sampled sources

| id | type | topic | citation | URL read | accessed | status | notes |
|---|---|---|---|---|---|---|---|
| `nessyahu_tadmor_1990_central` | paper | central schemes, TVD, entropy, systems | H. Nessyahu and E. Tadmor, *Non-oscillatory central differencing for hyperbolic conservation laws*, J. Comput. Phys. 87 (1990) 408–463. | https://www.math.umd.edu/~tadmor/centpack/publications/files/NT2.JCP90-centpack.pdf | yes | done | Retyped reprint on the author's site (header "Reprinted from Journal of Computational Physics"), born-digital text. |
| `spiteri_ruuth_2002_ssp` | paper | time stepping (SSP Runge–Kutta, low storage) | R. J. Spiteri and S. J. Ruuth, *A new class of optimal high-order strong-stability-preserving time discretization methods*, Technical Report CS-2001-01, Faculty of Computer Science, Dalhousie University (May 2001, revised October 8, 2001); published in SIAM J. Numer. Anal. 40 (2002). | https://cdn.dal.ca/content/dam/dalhousie/pdf/faculty/computerscience/technical-reports/CS-2001-01.pdf | yes | done | Born-digital report. |
| `ranocha_2018_ec_fluxes` | paper | entropy conservative fluxes, Euler, systems | H. Ranocha, *Comparison of some entropy conservative numerical fluxes for the Euler equations*, arXiv:1701.02264v2 (2017); published in J. Sci. Comput. (2018). | https://arxiv.org/pdf/1701.02264v2 | yes | done | We read the arXiv v2 preprint. |
| `zhang_xia_shu_2012_triangles` | paper | DG and finite volume, maximum principle, positivity, Euler, 2D triangular meshes | X. Zhang, Y. Xia and C.-W. Shu, *Maximum-principle-satisfying and positivity-preserving high order discontinuous Galerkin schemes for conservation laws on triangular meshes*, author preprint; published in J. Sci. Comput. 50 (2012). | https://www.math.purdue.edu/~zhan1966/research/paper/triangle.pdf | yes | done | Author preprint, born-digital. A different work from the three v1 papers by X. Zhang and C.-W. Shu. |
| `chandrashekar_2019_dg_notes` | notes | DG, cell entropy inequality, L2 stability, SSP time stepping, TVB limiter, systems | P. Chandrashekar, *Discontinuous Galerkin method*, lecture notes, TIFR Centre for Applicable Mathematics, Bangalore, dated February 10, 2019. | https://math.tifrbng.res.in/~praveen/pub/dg_book_drdl_cep_Oct2019.pdf | yes | done | Born-digital. A different work from the v2 paper by the same author. |
| `shi_hu_shu_2002_negative_weights` | paper | high-order reconstruction (WENO with negative linear weights), multi-D | J. Shi, C. Hu and C.-W. Shu, *A technique of treating negative weights in WENO schemes*, J. Comput. Phys. 175 (2002) 108–127. | https://lsec.cc.ac.cn/lcfd/DEWENO/paper/A%20Technique%20of%20Treating%20Negative%20Weights%20in%20WENO%20scheme.pdf | yes | done | Publisher PDF (course mirror), text layer readable. |
| `tadmor_1983_numerical_viscosity` | paper | entropy condition, numerical viscosity, monotone and E-schemes, convergence | E. Tadmor, *Numerical viscosity and the entropy condition for conservative difference schemes*, NASA CR-172141, ICASE, June 1983; published in Math. Comp. 43 (1984). | https://ntrs.nasa.gov/api/citations/19830020667/downloads/19830020667.pdf | yes | done | Scan with OCR; prose readable, but the text layer drops nearly all displayed formulas, so statements and formulas were read from the page images of the same PDF. The Math. Comp. copy on the author's site (https://math.umd.edu/~tadmor/pubs/files/Tadmor-II.MathComp1984.pdf) has no text layer. A different work from the v1 source `tadmor_1987_viscosity`. |
| `suresh_huynh_1997_mp` | paper | monotonicity-preserving limiters, high-order reconstruction, Runge–Kutta time stepping, Euler | A. Suresh and H. T. Huynh, *Accurate monotonicity-preserving schemes with Runge–Kutta time stepping*, NASA TM-107367, AIAA-97-2037 (1997); published in J. Comput. Phys. 136 (1997). | https://ntrs.nasa.gov/api/citations/19970010128/downloads/19970010128.pdf | yes | done | Scan with an OCR layer full of recognition errors ("sclmmes", "Tile" for "The") and scrambled column order. The page images of the same PDF are clean, so all quotes and formulas were read from the page images. |
| `droniou_2008_fv_notes` | notes | upwind and monotone schemes, BV estimates, discrete entropy inequalities, convergence | J. Droniou, *A beginner's course in finite volume approximation of scalar conservation laws*, lecture notes, Pamplona–Pau–Toulouse–Zaragoza summer school, Jaca, September 2008 (version of October 10, 2008). | https://math.univ-cotedazur.fr/u/nkonga/Cours/FDFV/poly_jaca_droniou.cr.pdf | yes | done | Born-digital (hosted on a course page of another university). |
| `guermond_etal_2018_convex_limiting` | paper | invariant domain / positivity, convex limiting, entropy, Euler, multi-D | J.-L. Guermond, M. Nazarov, B. Popov and I. Tomas, *Second-order invariant domain preserving approximation of the Euler equations using convex limiting*, arXiv:1710.00417v1 (2017); published in SIAM J. Sci. Comput. 40 (2018). | https://arxiv.org/pdf/1710.00417v1 | yes | done | We read the arXiv v1 preprint (statements checked against the page images, since the text layer garbles the displayed formulas). A different work from the v2 source `guermond_popov_2016_invariant_domains`. |

10 sampled sources: 8 `paper`, 2 `notes`.

## Dropped or not selected

| candidate | reason |
|---|---|
| B. Cockburn, S.-Y. Lin and C.-W. Shu, *TVB Runge–Kutta local projection DG finite element method for conservation laws III: one-dimensional systems*, J. Comput. Phys. 84 (1989), https://lsec.cc.ac.cn/lcfd/DEWENO/paper/cs3.pdf | Opened (scan with OCR; prose readable, formulas garbled). Not selected: DG is already covered by two sources; decided before any item was collected. |
| P. Chandrashekar, *Finite volume method for conservation laws III: monotone and TVD schemes*, lecture slides, TIFR, 2013, https://math.tifrbng.res.in/~praveen/notes/cm2013/fv_hyp3.pdf | Opened and readable. Not selected: same author as `chandrashekar_2019_dg_notes`, and monotone/TVD schemes are covered by three other sources. Decided before any item was collected. |
| Y. Zhang, X. Zhang and C.-W. Shu, *Maximum-principle-satisfying second order DG schemes for convection-diffusion equations on triangular meshes*, https://archive.ymsc.tsinghua.edu.cn/pacm_download/113/1183-paper-final.pdf | Opened; it is a different paper from the one the search result named (convection-diffusion, not conservation laws). Replaced by the Purdue copy of the intended paper (`zhang_xia_shu_2012_triangles`). |
| M. Cameron, *Hyperbolic equations*, lecture notes, AMSC661, University of Maryland, https://math.umd.edu/~mariakc/AMSC661/LectureNotes/Hyperbolic.pdf | Opened and readable, but it has no abstract, no theorem/proposition/lemma/corollary statements and no conclusions, so the sampling rule would take nothing from it. Off the list. |
| J. Rossmanith, *Conservation laws & applications, Lecture I*, slides, Iowa State, https://faculty.sites.iastate.edu/rossmani/files/inline-files/lecture1.pdf | Opened; slide text extraction interleaves formulas and labels, and it has one stated theorem (quoted from another paper). Off the list. |
| F. Bouchut, *An introduction to finite volume methods for hyperbolic conservation laws*, ESAIM Proc. 15 (2005), https://www.esaim-proc.org/articles/proc/pdf/2005/02/bouchut.pdf | Not opened: the URL returned an HTML page, not the PDF. Off the list. |
| F. Li, *A tutorial on discontinuous Galerkin methods*, BIRS 2011 slides, https://www.birs.ca/workshops/2011/11w5086/files/FengyanLi_TutorialOnDGM.pdf | Not opened: the URL returned an HTML page, not the PDF. Off the list. |
| S. J. Ruuth and R. J. Spiteri, *Two barriers on strong-stability-preserving time discretization methods*, J. Sci. Comput. 17 (2002) | No open copy tried beyond search results (Springer; ResearchGate link). Time stepping is covered by `spiteri_ruuth_2002_ssp`. Off the list. |
