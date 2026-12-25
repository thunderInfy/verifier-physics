# Reading: which wave speeds give the HLL / HLLC middle state the minimum entropy bound

Question: is `s(U*) >= min(s(UL), s(UR))` proved for the HLL state with
DAVIS speeds, `sL = min(uL-aL, uR-aR)`, `sR = max(uL+aL, uR+aR)`?

**STOP RULE 1 did not fire.** We found no proof for DAVIS or for a condition that implies it, and no
sharp condition. One paper states it without proof (Bouchut 2005). One recent paper says the
analogous Lax-Friedrichs choice is not covered by its theory (arXiv 2611.41072, Remark 3.3).
This is a statement about what we read, not about everything in print. Four sources
could only be seen through secondary notes; they are marked.

How read: **full** = the relevant sections read completely; **part** = theorem statements and their
hypotheses only; **secondary** = the original was not freely available, so we rely on notes or an abstract.

| Source | Read | Statement, with speed hypothesis | Settles it? |
|---|---|---|---|
| Bouchut 2005, ESAIM Proc. 15, doi 10.1051/proc:2005020 | part (Sec. 3) | Sec. 3.7: "One can prove entropy inequalities and invariant domains properties if c1 ≤ λj(U) ≤ c2"; the best choice is then given as (3.25), the inf and sup over U = Ul, Ur. **That is DAVIS.** No proof there; the range of U is not specified. It refers to the 2004 book (next row) | Asserts it, does not prove it |
| Bouchut 2004, book (reference below) | part (pp. 30-38 and 41-45 in the text layer; the rest only by keyword; page images not checked) | HLL, p. 33: (2.113), the inf and sup of the eigenvalues over Ul, Ur, is a "local optimization" of the subcharacteristic condition (2.112). **That is DAVIS.** Invariant domains and entropy are "analyzed similarly as for the Lax–Friedrichs flux", with no theorem; for that flux, p. 31 leaves the details to other papers (the book's refs. 17, 35, 36) under extra convexity assumptions, and p. 32 calls the same kind of choice for Rusanov "of course not fully justified". HLLC, Prop. 2.21, p. 44: the Suliciu/HLLC solver with the explicit relaxation speeds (2.145)-(2.146) satisfies "the maximum principle on the specific entropy", in our terms the minimum principle on s, if (2.160) holds and (2.142)-(2.144) hold at fixed entropy; gamma law `α = (γ+1)/2` | No proof for DAVIS found in the parts we read; one may exist elsewhere, for example in the works cited there. Prop. 2.21 is the known positive result for HLLC, but its speeds are not the DAVIS speeds |
| Bouchut, Klingenberg, Waagan, relaxation solver for ideal MHD, part II | part (Secs. 2-3) | Prop. 2.1 and 3.2: the 3-wave (HLLC-type) solver is positive and satisfies the entropy inequalities for **all** data with the explicit speeds (3.13): `cl = ρl a0l + α ρl((ul-ur)+ + (πr-πl)+/(ρl aql+ρr aqr))`, mirror for `cr`, `a0l >= aql` as fixed by the proposition; ideal gas `α = (γ+1)/2` | Closest proved cheap choice. The HLL state with the same outer speeds is a convex combination of the two star states, so it gets the bound too. DAVIS speeds can be smaller, so it does not imply DAVIS |
| Tadmor 1986, Appl. Numer. Math. 2 | full (Sec. 4) | (4.4) for Godunov, by averaging exact Riemann solutions; (4.5)-(4.8) for Lax-Friedrichs with Δt/Δx "sufficiently small" | No: no explicit speed |
| Harten, Lax, van Leer 1983, SIAM Rev. 25 | secondary | Thm 3.1: Jensen on the average of the exact solution; the speeds must bound the signal speeds | No |
| Einfeldt 1988, SINUM 25 | secondary | (4.11)-(4.12): own-side speeds combined with the Roe speeds; the entropy part is described as an argument, not a proof | No |
| Einfeldt, Munz, Roe, Sjögreen 1991, JCP 92 | secondary | Positivity with the same speeds (eq. 4.5); sharp positivity condition `(sR-uR)² >= (γ-1)/(2γ) aR²` (eq. 4.9) | Positivity only |
| Batten, Clarke, Lambert, Causon 1997, SISC 18 | secondary (abstract) | HLLC wave speeds, positivity | No entropy theorem known to us |
| Perthame, Shu 1996, Numer. Math. 73 | part (report version) | Thm 1: reconstruction keeps positivity given a positive flux; the entropy maximum principle is named only as a harder related bound (introduction, appendix) | Positivity only |
| Zhang, Shu 2012, minimum entropy principle | part | Scheme (2.1) keeps the set with entropy under (2.2), `λ ‖|u|+c‖∞ <= α0`, by averaging Riemann solutions | No |
| Berthon 2005, Commun. Math. Sci. 3 | part | Thms 2.1-2.5 **assume** a first-order scheme with the entropy bound and lift it to MUSCL | No |
| Berthon, Dubroca, Sangam, hal-01280691 | part | Thm 3.1: HLLC-type solver, relaxation parameter "large enough" | No |
| Jiang, Liu, arXiv 1804.08829 | part | Lemma 3.1(ii), HLL: σl, σr are the leftmost and rightmost speeds of the Riemann solution. Lemma 3.2, HLLC: built from averages of the exact solution. Remark 3.1 treats the two-state eigenvalue maximum as a special case, which needs a bound that fails in general | No |
| Wu, Shu, geometric quasilinearization, arXiv 2111.04722 | part | Ex. 2.1, region (2.3); Thm 4.7, eq. (4.11): the entropy region as an intersection of half spaces. We use this linearisation | A representation; no speed theorem |
| Wu, Zhang, Shu, review, arXiv 2512.09116 | part | Splitting with α = abs(v)+a "cannot be used for enforcing the minimum entropy principle"; p. 15: "A naive estimate based on the largest eigenvalues is not always adequate" | No; it names the gap |
| BP central-upwind, arXiv 2403.13420 | part | Lemma 2.14: `σ+ >= v+ + c+`, `σ- <= v- - c-` (OWN) put the HLL state in the positivity region (2.19) | Positivity only |
| Relativistic minimum entropy, arXiv 2102.03801 | part | Thm 3.3: Lax-Friedrichs splitting for any α >= 1, the speed of light | No |
| Cui, Wu, Xu, arXiv 2503.12465 | part | Thm 4.6: relativistic, Lax-Friedrichs, α the speed of light, `α Δt <= Δx` | No |
| Central DG with many entropies, arXiv 2611.41072 | part | Lemma 3.2: α bounds the exact Riemann speeds. Remark 3.3: "the usual choice α = max{abs(uL)+cL, abs(uR)+cR} may underestimate the maximum wave speed ... one can check these conditions directly and increase α if necessary" | No; it leaves the question open |
| MHD with many entropies, arXiv 2609.26791 | part | HLL fluxes: explicit base speeds give positivity (Prop. 2.4); for entropy they are enlarged adaptively | No |
| arXiv 2608.09327; 2604.00301; 2609.10476; 2405.02447 | part | Speed of light; α bounds the local Riemann speeds; the entropy minimum principle is outside the result; a passing mention | No |
| Guermond, Popov 2016, SINUM 54, arXiv 1509.07461 | part | Lemma 2.1, Thms 4.1-4.2: the viscosity uses an upper bound on the exact Riemann speed, (4.6) | No |
| Guermond, Popov, arXiv 1511.02756 | part | Thm 4.1: an explicit upper bound on the exact speed, 1 < γ <= 5/3; says max(abs(uL)+aL, abs(uR)+aR) is not a bound | No |
| Clayton, Tovar, arXiv 2503.10612 | part | Lemmas 3.1, 5.5, Thm 5.6: the entropy minimum for general equations of state, from an upper bound on the speed of an extended Riemann problem | No |
| Greedy viscosity, arXiv 2310.01713 | part | Thm 3.6: scalar equations and the p-system. We did not find an Euler sequel | No |
| Toro et al., arXiv 2412.03522 | part | Common estimates, DAVIS among them, can fail to bound the exact speeds | No entropy theorem |
| Toro, Müller, Siviglia 2020, arXiv 2005.04898 | part | Thms 1-3: explicit bounds on the exact Euler speeds, by wave pattern | No entropy theorem |

Citations of Einfeldt 1988, Einfeldt et al. 1991, Batten et al. 1997 and of arXiv 2111.04722,
2403.13420, 2102.03801 were followed forward once (OpenAlex, filtered on entropy terms). The
relevant hits are in the table.

Reference for the book: F. Bouchut, *Nonlinear Stability of Finite Volume Methods for Hyperbolic Conservation Laws and
Well-Balanced Schemes for Sources*, Birkhäuser, 2004. Its s has the same sign as ours (`T ds = de + p d(1/ρ)`, (1.12)), and
(2.165)-(2.166) bound it from below, so "maximum principle" there means the minimum principle here.

Two facts used later: (i) enlarging either speed keeps the bound, because the resulting HLL state is a
convex combination of the old one with UL or UR; (ii) the HLL state is a convex combination of the
two HLLC star states with the same outer speeds, so an HLLC proof gives an HLL proof, not conversely.

The brief describes EINFELDT as "Davis combined with the Roe-average speeds", but its formula
combines each side's own speed with the Roe speed, which is what the notes on the 1988 paper give.
We use the formula.
