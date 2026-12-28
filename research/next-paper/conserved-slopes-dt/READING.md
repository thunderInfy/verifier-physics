**PARTLY KNOWN**: the ingredients are in print (the face velocity is unbounded when momentum is reconstructed in a shallow cell; positivity theorems use face speeds), but in what we read nobody states, proves or shows by example that a time step from cell averages gives no positivity guarantee at any fixed CFL number.

# Reading: slopes on conserved variables and a time step from cell averages

Statement checked: shallow water, MUSCL with limited slopes on (h, hu), HLL flux, one forward Euler step,
`dt = nu dx / max(|u_i| + c_i)` over **cell averages**. Then no nu > 0 keeps h >= 0 for all wet data, even
with minmod. Example (g = 1): h = (M, M, 1, M, M), u = (-r, -r, 0, r, r), M = r^2. The middle cell has face
states h = 1, hu = ±Mr/2, and its new depth is 1 - nu M/2. With dt from the reconstructed face speeds,
nu <= 1/2 is enough. The Euler analogue has slopes on (rho, rho u, E).

This is about what we read, not about everything in print. Several sources were read in part or not at all (last
section). The three closest are:

1. **Skevington, arXiv 2106.11273, Sec. 3 and Fig. 3.1 (pp. 3-4).** Same geometry as our example: a very shallow cell
   between deep ones, velocity changing sign, momentum reconstructed. It says the face velocities are unbounded. It
   does not mention the time step there, or positivity as a consequence.
2. **Kurganov and Petrova 2007, p. 140.** If the speeds use a velocity that is not (hu)/h at the face, the
   positivity proof fails and negative h was seen numerically. The cause there is desingularisation, not cell averages.
3. **Bollermann, Chen, Kurganov and Noelle 2013, Lemma 4.1 (p. 11).** "Condition (4.1) cannot be guaranteed by any
   finite positive CFL condition". This has the form of our statement but a different cause: a partly flooded cell on a
   sloping bed, with face speeds in the CFL.

Putting 1 beside the face-speed theorems makes our statement a short step. A paper should cite all three
and present the statement as an explicit counterexample to a common shortcut, not as a surprise.

## 1. Is the statement itself in print?

**Not found.** The near misses:

- **Bollermann et al. 2013, p. 11.** "The following lemma shows that for explicit Euler time stepping, positivity cannot be
  guaranteed directly under a CFL condition such as (2.15)." Lemma 4.1: (i) h stays >= 0 if
  `dt <= min_j dx*_j / (2 a_j)` (4.1), where dx*_j is the wet part of cell j; (ii) "Condition (4.1) cannot be guaranteed by
  any finite positive CFL condition (2.15)."
  Differences from ours: (2.15) (p. 5) uses the **face** speeds a±_{j+1/2}; the reconstruction is of (w, u), not hu (p. 4); and the
  cause is that dx*_j can be "arbitrarily small" (p. 12).
  *What is proved:* (i), and that the sufficient condition (4.1) does not follow from (2.15). No data with negative depth
  is given in the proof, so the sentence before the lemma says more than the proof shows. The remedy is a "draining time step" (4.7).
- **Kurganov and Petrova 2007, p. 140**, after (2.21) `(hu) := h·u`: "Notice that if (hu) is not replaced by h·u, then the
  proof of Theorem 2.1 fails and, moreover, the scheme may produce negative values of h (this was confirmed by our
  numerical results). To the best of our knowledge, this fact has never been mentioned in the literature before."
  *A remark with a numerical observation*: no data, no proof, no statement about every CFL number. The mechanism is related: the
  speeds do not see the momentum that the flux carries.
- **Calgaro et al. 2013, preprint p. 29** (Euler, slopes on (rho, u, v, p)): for the 123 problem the plain second-order
  scheme "fails to preserve the positivity of p which becomes negative at iteration 13 on both kinds of grid no matter
  what the time step". A numerical report, about pressure, with *physical* variables.
- Two "no time step" sentences concern other things. Linde and Roe 1997 ("No matter how small a time step is
  chosen, the scheme will fail"): the first-order Roe flux. Audusse et al. 2004, p. 6: a fully discrete *entropy* inequality.

## 2. Weaker versions

**The velocity blows up at the faces of shallow cells.** Said clearly, several times:

- **Skevington, arXiv 2106.11273, p. 4:** "it is possible for the reconstructed velocities to become unbounded. We plot
  a worst case scenario in fig. 3.1, where the depth in cell Cj is vastly smaller than its neighbours and the sign of
  velocity changes sign across the cell. Then even if the reconstruction in depth is constant, as hj → 0 we will have an
  unbounded divergence of" the two face velocities. Remedy: shrink the slope of hu there, (3.3). *Argued from the figure.*
  No link to dt. Appendix A says that without sinks "the CFL condition with Courant number at most 1/2 is sufficient",
  "as it gives" a bound on the face velocities u^-_{j+1/2}, u^+_{j-1/2}. So it relies on face speeds, without
  saying what happens otherwise.
- **Hou, Liang, Simons and Hinkelmann 2013** (Comput. Fluids 82; extract only): face velocities from the reconstructed
  momentum and depth "may become spurious with high local extreme values ... even though the conservative variables are
  monotonic", which "can cause erroneous fluxes and in turn lead to numerical instability". No link to dt.
- **Wu et al. 2014** (Math. Probl. Eng. 257915, after (14)): small reconstructed depths "lead to local extremely high
  values of velocity, which might produce negative water depths". Remedy: desingularisation. No link to dt in the part we read.

**Linked to dt, but as a cost (dt becomes tiny), not as a loss of positivity:**

- **Xing, Zhang and Shu 2010, Sec. 4 (p. 5, article-in-press numbering):** near dry regions u = (hu)/h "can achieve very large
  values even with a small numerical error in hu. This in turn leads to very small time steps with the CFL condition."
  Remedy: u = 0 if h <= 1e-6.
- **Kurganov and Petrova 2007, p. 140:** a poor desingularisation "may lead to huge values of u and thus to dramatic
  slowdown of the computation."
- **Vater, Beisiegel and Behrens 2019 (arXiv 1811.09505), p. 2:** "spurious errors in the velocity values and result in severe
  time step restrictions induced by the CFL stability condition". Their limiter for hu therefore uses the velocity; "The idea is
  borrowed from FV methods, where interface values are often reconstructed from other variables than the primary
  prognostic variables". P. 13: limiting hu directly gave "an unreasonably small time step".
- **Mungkasi and Roberts 2010, p. C60:** the variant that reconstructs stage and momentum "requires artificially small
  time steps relative to the other methods".

**Reasons given for reconstructing other variables:**

- **Kurganov 2018 (Acta Numer. 27), Remark 5.2, pp. 313-314:** compute u_j from averages, reconstruct u, set q = h·u, as an
  alternative to desingularising face values. No positivity reason is attached.
- **Calgaro et al. 2013, p. 18:** limiting the physical variables "seems more relevant ... insofar as we are designing a method
  to ensure that two physical variables (ρ, p) remain positive".
- **Linde and Roe 1997, p. 85:** the opposite advice, "we suggest to reconstruct the conservative variables".

**A remark that dt must use face speeds and that cell averages are not enough:** not found as a sentence. It is implicit
in the hypotheses listed next.

## 3. Which speeds enter the CFL of the positivity theorems

Where the speeds are defined, they are those of the **reconstructed face states** (sometimes with a star state). Two groups leave it open:

- **Perthame and Shu 1996, Theorem 1 (p. 4):** `λ ‖(|u|+c)‖∞ <= α α0` (2.9), the same symbol as the first-order condition (2.7). The
  text does not say over which states the norm is taken. The proof applies (2.8) to the nodal values, so it needs their speeds. In 2D, Theorem 4,
  (4.4) uses edge values explicitly.
- **Zhang and Shu 2010, Theorem 2.1, (2.1) (p. 6); Xing, Zhang and Shu 2010, Prop. 3.2; Xing and Shu 2014, (3.28):** the same silence.
  Zhang and Shu, Remark 2.7 (p. 12), does call the estimate of `‖(|u|+c)‖∞` over the Runge-Kutta stages "highly nontrivial
  mathematically" and suggests "a factor, for example 2 to 3". That is about later stages, not averages against point values.

*Our inference, not theirs:* read with cell averages, the depth version of these theorems would contradict the example above. So
the silence matters to a reader who implements the formula.

**Do the authors say what happens with the other choice?** No, in every source we read. The nearest are Kurganov and Petrova's
remark (Sec. 1 above) and Berthon 2005, p. 22, on condition (4.2) with 0.5 as CFL number: "its use should be done with caution".
That caution concerns the constant, not which speeds are used.

The positive half of our statement (nu <= 1/2 with face speeds) is **known**: Kurganov and Petrova 2007, Theorem 2.1, for the
central-upwind flux with one-sided speeds (2.22)-(2.23), which is the HLL form.

## 4. Calgaro, Creusé, Goudon and Penel 2013

Both phrases are in the **introduction** (preprint pp. 4-5). Neither is in the abstract, which says only that "a suitable CFL
condition guarantees that density and pressure remain positive". The passage:

> "Moreover, while it is well known that CFL conditions ensure stability from a numerical point of view, they proved that
> CFL-like estimates for the time steps also seem to be necessary to preserve positivity. However, the latter conditions for
> the time steps are more restrictive than usual ones. As they result from sufficient conditions, the issue to know
> whether they are practically necessary remains open."

"They" are the earlier authors cited just before (among them Perthame and Shu, Linde and Roe, Berthon).

- *Settled:* sufficiency. Their CFL (H4.CFL), (13a)-(13b), p. 10, uses reconstructed states W_ij and star states W*_i.
- *Open in their words:* whether the **more restrictive constants** are needed in practice. P. 32 repeats it: the conditions are "about 10 times
  more constraining than standard ones ... our results come from sufficient conditions".
- *Variables:* the theory allows a general reconstruction. The algorithm and tests limit (rho, u, v, p) (p. 18).
- *Not addressed:* conserved slopes with cell-average speeds. The p. 29 comparison writes the "standard CFL condition" of the
  first-order scheme with cell values, `Δt max(|u_i|+c_i) <= α0 min h_i`, where the two choices agree.

So our example does not settle their question. It shows that, for conserved slopes, *some* control of the face speeds is necessary.
It says nothing on whether their constant is.

## 5. A published scheme that may combine both choices

J. Zhao, I. Özgen, D. Liang and R. Hinkelmann, *Improved multislope MUSCL reconstruction on unstructured grids for shallow
water equations* (2018), and a follow-up by Zhao, Özgen-Xian, Liang, Wang and Hinkelmann (2019). Both are 2D schemes on
triangles. **Nobody has run either on our example, as far as we know, and we do not say that either fails.**
Pages are those of the accepted manuscript (2018) and of the repository PDF (2019).

**The 2018 paper**

- **Variables.** Bold **q** = (h, q_x, q_y) in (2), p. 3. The reconstruction (10)-(11), pp. 4-5, is for a scalar q, described only as
  "reconstructing the cell-averaged values linearly"; at those equations it is *not said* that q is a component of **q**. Later
  text points to depth and discharge: "the slope for the water depth (left)" and "the slope for the discharge (right)" (p. 11), the edge
  values h_M^L and q_M^L (Sec. 4.5), and "Velocities are calculated by using the discharge divided by the water depth" (p. 15).
  We saw no slope of velocity or of water level.
- **Time step.** (9), p. 4: `dt = CFL min_n R_n / (sqrt(u_n^2 + v_n^2) + sqrt(g h_n))`, where "R_n is the minimum distance from the cell
  center to the edge" and "CFL = 0.5 is adopted". The index n runs over cells, so u_n, v_n, h_n read as cell values, but the paper
  *does not say so in words*. One sentence leaves room for doubt: the VEM variant costs about 10% less than HOU "because no high
  velocities are reconstructed", just after "the velocity influences the time step size" (p. 17). It does not say whether
  this acts through cell values or through face values.
- **In our nu** (*our arithmetic*): on a uniform 1D grid R = dx/2, so (9) with cell values is dt = 0.25 dx / max(|u| + c), that is **nu = 0.25**.
- **Time integrator.** Two-stage explicit Runge-Kutta, (7)-(8), p. 4: the average of q^n and two Euler updates. Friction is point-implicit.
- **Guard 1: hydrostatic reconstruction.** HLLC flux, and "the positivity preserving hydrostatic reconstruction by [25] is used to maintain
  non-negative water depth" (pp. 4-5).
- **Guard 2: a limit on the face velocity** (Sec. 4.5, pp. 14-16). "The instability of MUSCL reconstructions is mainly caused by overestimated
  velocities [32], which will yield an overestimated flux across the cell edges." The face velocity should satisfy
  max(u_C, u_D) >= u_M^L >= min(u_C, u_D) (53), with C and D the two cells at the edge. Where it does not, (56)-(57) reset q_M^L to h_M^L
  times the limiting cell velocity, or h_M^L to q_M^L divided by it.
- **Where guard 2 acts is not spelled out.** The paper proposes "a threshold value ε+ for limiting very high velocities at the wet and dry
  interface", ε+ = 100 ε, with ε = 1e-6 m the wet/dry depth (p. 16), and says the limitation is added "at wet and dry fronts" (p. 18). It
  does not say what is compared with ε+, or whether a cell that is only much shallower than its neighbours, as in our example, is covered.
- **Positivity.** Non-negative depth is credited to the hydrostatic reconstruction by citation, and the velocity limit is there "to prevent the
  occurrence of negative water depths" (p. 18). We found no theorem, no proof, and no CFL condition for positivity. Without the
  velocity treatment two variants gave "oscillating solutions" (Fig. 36, p. 20); negative depth is not mentioned there.

*Our hand arithmetic, not run and not from the paper.* Take our 1D example with one forward Euler step, HLL and nu = 0.25. Without a
velocity limit the middle depth is 1 - M/8, negative for M > 8. If (56) is applied at the middle cell's faces, |hu| there drops from
Mr/2 to r and the depth is 1 - nu = 0.75. So guard 2, where it acts, removes the mechanism. This says nothing about the
published scheme, which differs in flux, time integrator and dimension.

**The 2019 follow-up**

- Same **q**, two-stage Runge-Kutta, dt formula (9), CFL = 0.5, HLLC and hydrostatic-reconstruction sentence (PDF pp. 4-6, 11). The slope formula
  (10) is again for an unspecified scalar q, though here "cell averaged values of the left and right cells are represented by" q_C and q_D1 (p. 6).
- We found **no velocity limit**. A maximum principle is imposed on the edge value of q, (33), p. 10. Near dry cells the scheme "locally
  switches the second order MUSCL scheme to first order", (42), p. 12, if h_M^L <= min(|z_bM^L - z_c|, 0.25 h_c) or h_c <= 1e-6. In our example the
  bed is flat and the middle cell has zero depth slope and h = 1, so as we read it (42) would not act there.
- Positivity is reported from tests, not proved: "there is no negative water depth predicted, nor are non-physical velocities created" (p. 29).

**What this changes.** The verdict stays. The 2018 paper states that reconstructed velocities can be too large and do harm, as Hou et al. 2013 do,
and adds a remedy. In what we read, neither paper links this to a time step from cell averages or says what CFL number would be safe.
The pair of choices in our statement is plausibly in use, behind guards, but the papers do not say so outright. Asking what the
guards do on our example needs a run, or the authors' code.

## Table

"Face" = speeds of reconstructed face states. Constants bound `dt/dx · max speed` unless stated.

| Source | How read | Reconstructed variables | Flux | Speeds in the CFL | Constant | Says anything about the other choice? |
|---|---|---|---|---|---|---|
| Kurganov, Petrova 2007, Thm 2.1, p. 140 | part | (w, hu), then hu := h·u | central-upwind | face, (2.22)-(2.23) | 1/2; 2D 1/4 | Remark: inconsistent u and hu can give h < 0 |
| Bollermann et al. 2013, Lemma 4.1, p. 11 | part | (w, u) | central-upwind | face, (2.15) | 1/2 of the *wet* width | No; shows (2.15) does not imply (4.1) |
| Kurganov 2018, (5.19), p. 314 | part | (w, q) or (w, u) | central-upwind | face | 1/2 | No |
| Skevington, arXiv 2106.11273 | part | (h or surface, q), q slope suppressed | not tied to one flux | face, implied in App. A | 1/2 | No; says face velocity is unbounded |
| Audusse et al. 2004, Prop. 2.2, Thm 3.1 | part | velocity, depth, surface | any positive solver | (2.32), first order: the two face states | "half CFL" at second order, called "well known" | No |
| MUSCL-Hancock shallow water, arXiv 2612.16830 | part | velocity, not hu | HLL | basic dt (3.43): **cell averages**; extra limits (3.44)-(3.46): face velocities | see paper | No; corrector positivity comes from a flux limiter |
| Xing, Zhang, Shu 2010, Prop. 3.2 | part | conserved polynomials | Lax-Friedrichs | not said over which values | quadrature weight | Large u gives small dt |
| Xing, Shu 2014, (3.28) | part | conserved | Lax-Friedrichs | not said | quadrature weight; 1/12 for WENO5 | Suggests imposing it only after h < 0 appears |
| Perthame, Shu 1996, Thm 1, p. 4 | part | conserved nodal values | any positive flux | not said; proof needs face; 2D (4.4) edge values | α α0, α near 1/2 | No |
| Zhang, Shu 2010, Thm 2.1, p. 6 | part | conserved polynomials | any positive flux | not said; proof needs nodal | quadrature weight × α0 | Remark 2.7, on stages only |
| Berthon 2005, Thm 2.1 (2.3); Thm 2.3 (2.9), p. 8 | part | general; conservative slope | any positive scheme | face, plus star state in (2.3) | (2.9): 1/4 | No; caution about the constant |
| Berthon 2006, 2D, Thm 1 (11)-(12), p. 7 | part | general | any positive flux | face and star states | 1 on the sub-cells | No |
| Berthon, MUSCL-Hancock, Thm 1, p. 11 | part | conserved | any positive scheme | face and evolved face states | see paper | No; notes that the condition is implicit |
| Berthon, Coudière, Desveaux 2014, Thm 2.6 (2.20) | part | general, with (2.19) | any positive flux | face | 1 on the sub-triangles | No |
| Calgaro et al. 2013, (13a)-(13b), p. 10 | part | general; (rho, u, v, p) in tests | any positive flux | face and star states | α0, geometry | Practical necessity "remains open" |
| Linde, Roe 1997, (26)-(29) | part | conserved, limited through primitive | positive fluxes | face: "now face centroid states are used" | see paper | No |
| Thomann, Zenk, Klingenberg, arXiv 1804.09965, Thm 11 | part | primitive | relaxation | λ_i, not said to be face speeds | (1/3)(1/(2d)) | No |
| Zhao, Özgen, Liang, Hinkelmann 2018, (9)-(11), Sec. 4.5 | part | scalar q in (10)-(11), not named; later text: h and q_x, q_y | HLLC, hydrostatic reconstruction | **cell values** by the index in (9), not said in words | 0.5 with R = distance to edge; nu = 0.25 in 1D | No; says overestimated face velocities cause instability, and limits them at wet/dry fronts |
| Zhao et al. 2019, (9)-(10), (42) | part | scalar q, not named | HLLC, hydrostatic reconstruction | as in 2018 | as in 2018 | No; first order near dry cells |

## What we could not get, or read only in part

- **Not read:** Audusse and Bristeau 2005 (journal paywalled; the open report RR-5260 did not download, tried twice); Batten, Clarke, Lambert and
  Causon 1997 (abstract only); Bouchut's 2004 book for this question, and his 2005 ESAIM Proc. 15 article (download failed; not found in two later searches); Khobalatte and
  Perthame 1994 and Perthame and Qiu 1994, which Berthon cites for conservative reconstruction; the textbooks of Toro and LeVeque.
  **The textbooks are the most likely place for a one-line remark that we would have missed.**
- **Extract only:** Hou et al. 2013, Wu et al. 2014.
- **Zhao et al. 2018:** read from the text layer of the accepted manuscript only. We could not open its page images, so (9)-(11) and
  (53)-(57) should be checked against the published pages before a paper quotes them.
- **Preprint or report versions**, so page numbers may differ from the journal: Calgaro et al., Perthame and Shu, Zhang and Shu, Audusse et al.,
  Berthon 2006, Berthon MUSCL-Hancock, Bollermann et al., Xing, Zhang and Shu (article in press), Zhao et al. 2018 and 2019.
- **Page images checked** for Kurganov and Petrova p. 140, Bollermann et al. p. 11, Berthon 2005 p. 8, Perthame and Shu p. 4, and all of Zhao et al. 2019. Everything else
  comes from the text layer.
- The example's update was re-derived by hand while writing this note (with M = r^2, cell speed 2r and r large, the HLL
  mass flux at each middle face is exactly Mr/2). The claim itself is not proved here.

Searches run (about 26, paraphrased): MUSCL with conserved variables, positivity and reconstructed face speeds; counterexample with cell averages;
unphysical face velocity in shallow cells; arbitrarily small time step; no CFL condition guarantees positivity; reconstructed momentum over depth and
desingularisation; local speeds; spurious velocity; draining time step; half CFL at second order; primitive against conserved reconstruction; the
Euler analogue (low density cell, momentum over density); CFL from cell averages against point values in high-order schemes; textbook remarks; and
one or more searches by title for each listed source. Skevington's paper was followed forward by one search, with no further hit.

## References

Authors, title, year and venue were checked against the publisher's record (Crossref) or the arXiv page, except Calgaro et al. and Mungkasi and
Roberts, which were checked through library and journal listings found by search.

- E. Audusse, F. Bouchut, M.-O. Bristeau, R. Klein, B. Perthame, SIAM J. Sci. Comput. 25(6) (2004) 2050-2065.
- C. Berthon, Stability of the MUSCL schemes for the Euler equations, Commun. Math. Sci. 3(2) (2005) 133-157.
- C. Berthon, Robustness of MUSCL schemes for 2D unstructured meshes, J. Comput. Phys. 218(2) (2006) 495-509.
- C. Berthon, Why the MUSCL-Hancock scheme is L1-stable, Numer. Math. 104(1) (2006) 27-46.
- C. Berthon, Y. Coudière, V. Desveaux, ESAIM: M2AN 48(2) (2014) 583-602.
- A. Bollermann, G. Chen, A. Kurganov, S. Noelle, A well-balanced reconstruction of wet/dry fronts for the shallow water equations,
  J. Sci. Comput. 56(2) (2013) 267-290, arXiv 1412.3580.
- C. Calgaro, E. Creusé, T. Goudon, Y. Penel, Positivity-preserving schemes for Euler equations: sharp and practical CFL conditions,
  J. Comput. Phys. 234 (2013) 417-438.
- J. Hou, Q. Liang, F. Simons, R. Hinkelmann, Comput. Fluids 82 (2013) 132-147.
- A. Kurganov, Acta Numerica 27 (2018) 289-351.
- A. Kurganov, G. Petrova, Commun. Math. Sci. 5(1) (2007) 133-160.
- T. Linde, P. Roe, Robust Euler codes, AIAA-97-2098, 13th Computational Fluid Dynamics Conference (1997).
- S. Mungkasi, S. G. Roberts, ANZIAM J. 51 (EMAC2009) (2010) C48-C65.
- B. Perthame, C.-W. Shu, Numer. Math. 73(1) (1996) 119-130.
- E. W. G. Skevington, arXiv 2106.11273 (2021).
- Suryaraj B., K. Sudarshan Kumar, A well balanced MUSCL-Hancock scheme for shallow water equations, arXiv 2612.16830 (2026).
- A. Thomann, M. Zenk, C. Klingenberg, arXiv 1804.09965 (2018), doi 10.1002/fld.4703.
- S. Vater, N. Beisiegel, J. Behrens, Int. J. Numer. Meth. Fluids (2019), doi 10.1002/fld.4762, arXiv 1811.09505.
- G. Wu, Z. He, G. Liu, Math. Probl. Eng. 2014, article 257915, doi 10.1155/2014/257915.
- Y. Xing, C.-W. Shu, A survey of high order schemes for the shallow water equations, J. Math. Study 47(3) (2014) 221-249.
- Y. Xing, X. Zhang, C.-W. Shu, Adv. Water Resour. 33(12) (2010) 1476-1493, doi 10.1016/j.advwatres.2010.08.005.
- X. Zhang, C.-W. Shu, J. Comput. Phys. 229(23) (2010) 8918-8934.
- J. Zhao, I. Özgen, D. Liang, R. Hinkelmann, Improved multislope MUSCL reconstruction on unstructured grids for shallow water equations,
  Int. J. Numer. Meth. Fluids 87(8) (2018) 401-436, doi 10.1002/fld.4499.
- J. Zhao, I. Özgen-Xian, D. Liang, T. Wang, R. Hinkelmann, An improved multislope MUSCL scheme for solving shallow water equations on
  unstructured grids, Comput. Math. Appl. 77(2) (2019) 576-596, doi 10.1016/j.camwa.2018.09.059.
