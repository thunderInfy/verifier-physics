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
| Hou et al. 2018, (9) | part | see paper | HLLC | **cell centres** | 0.5 | No |

## What we could not get, or read only in part

- **Not read:** Audusse and Bristeau 2005 (journal paywalled; the open report RR-5260 did not download); Batten, Clarke, Lambert and
  Causon 1997 (abstract only); Bouchut's 2004 book for this question, and his 2005 ESAIM Proc. 15 article (download failed); Khobalatte and
  Perthame 1994 and Perthame and Qiu 1994, which Berthon cites for conservative reconstruction; the textbooks of Toro and LeVeque.
  **The textbooks are the most likely place for a one-line remark that we would have missed.**
- **Extract only:** Hou et al. 2013, Wu et al. 2014.
- **Preprint or report versions**, so page numbers may differ from the journal: Calgaro et al., Perthame and Shu, Zhang and Shu, Audusse et al.,
  Berthon 2006, Berthon MUSCL-Hancock, Bollermann et al., Xing, Zhang and Shu (article in press).
- **Page images checked** for Kurganov and Petrova p. 140, Bollermann et al. p. 11, Berthon 2005 p. 8, Perthame and Shu p. 4. Everything else
  comes from the text layer.
- The example's update was re-derived by hand while writing this note (with M = r^2, cell speed 2r and r large, the HLL
  mass flux at each middle face is exactly Mr/2). The claim itself is not proved here.

Searches run (about 26, paraphrased): MUSCL with conserved variables, positivity and reconstructed face speeds; counterexample with cell averages;
unphysical face velocity in shallow cells; arbitrarily small time step; no CFL condition guarantees positivity; reconstructed momentum over depth and
desingularisation; local speeds; spurious velocity; draining time step; half CFL at second order; primitive against conserved reconstruction; the
Euler analogue (low density cell, momentum over density); CFL from cell averages against point values in high-order schemes; textbook remarks; and
one or more searches by title for each listed source. Skevington's paper was followed forward by one search, with no further hit.

## References

- E. Audusse, F. Bouchut, M.-O. Bristeau, R. Klein, B. Perthame, SIAM J. Sci. Comput. 25 (2004).
- C. Berthon, Commun. Math. Sci. 3 (2005). C. Berthon, Robustness of MUSCL schemes for 2D unstructured meshes (2006).
  C. Berthon, Why the MUSCL-Hancock scheme is L1-stable, Numer. Math.
- C. Berthon, Y. Coudière, V. Desveaux, ESAIM: M2AN 48 (2014) 583-602.
- A. Bollermann, G. Chen, A. Kurganov, S. Noelle, A well-balanced reconstruction of wet/dry fronts, J. Sci. Comput. (2013), arXiv 1412.3580.
- C. Calgaro, E. Creusé, T. Goudon, Y. Penel, J. Comput. Phys. 234 (2013).
- J. Hou, Q. Liang, F. Simons, R. Hinkelmann, Comput. Fluids 82 (2013) 132-147. Hou et al., Improved multislope MUSCL reconstruction (2018).
- A. Kurganov, Acta Numerica 27 (2018). A. Kurganov, G. Petrova, Commun. Math. Sci. 5 (2007).
- T. Linde, P. Roe, AIAA-97-2098 (1997).
- S. Mungkasi, S. Roberts, ANZIAM J. (2010).
- B. Perthame, C.-W. Shu, Numer. Math. 73 (1996).
- E. W. G. Skevington, arXiv 2106.11273 (2021).
- S. Vater, N. Beisiegel, J. Behrens, arXiv 1811.09505 (2019).
- Wu et al., Math. Probl. Eng. (2014), doi 10.1155/2014/257915.
- Y. Xing, X. Zhang, C.-W. Shu, Adv. Water Resour. (2010), doi 10.1016/j.advwatres.2010.08.005. Y. Xing, C.-W. Shu, survey, J. Math. Study (2014).
- X. Zhang, C.-W. Shu, J. Comput. Phys. (2010).
