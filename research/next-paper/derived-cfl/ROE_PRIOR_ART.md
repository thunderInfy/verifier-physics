# Does an earlier paper already give our Roe depth bound? Twelve sources checked

**Update, 2026-12-28.** One more paper by Murillo et al. is read (section 13: 2006, volume 50, on steps above CFL 1). It states none
of our limits, and we found nothing in it on positive depth.

**Update, 2026-12-25.** Four more papers by Murillo et al. are read (sections 9–12: one of 2007, two of 2009, one of 2006). None
states our limit. The 2006 paper (section 12) has a whole-cell time step for positive depth, (73). It is the earliest source we found
for that rule. Equation (49) of the 2009 paper on solute transport (section 11) is the same rule. At a single draining supercritical
face it equals (214) of 2016. The wording of one passage
of the 2007 paper, (97)–(98), allows two readings; the literal one lists a second condition, and we claim no conflict (section 9).

**Update, 2026-12-24.** A sixth source, Murillo and Navas-Montilla 2016 (section 7), does not state our limit but comes closest:
its time-step restriction (214), minimised over wet data, gives our constant 0.885433. The minimisation is ours. A seventh,
Murillo and García-Navarro 2010 (section 8), does not state it either; its restriction (76)–(77) is for subcritical faces. The next
paragraphs are about the first five sources.

**Answer: not found in the first five.** None states a CFL number for positive depth with the unmodified Roe scheme, and
none directly implies ours. The closest is a partial case at λS ≤ 1/2, which we derived from Bouchut's book (section 2).
None contradicts our result, but one sentence reads as if it did:

> "This implies that an approximate Riemann solver leads to a positively conservative scheme if and only if all the
> states generated are physically real." (Einfeldt, Munz, Roe and Sjögreen 1991, p. 274; repeated in Batten et al.
> 1997, p. 1564)

Read literally for one step at a fixed CFL number and carried over to depth in shallow water, the "only if" would clash with our bound:
wet pairs can have a negative Roe middle depth. Section 1 explains why we see no conflict, and Gallice 2003
(pp. 695, 700) says outright that positive intermediate states are not necessary.

Limits: this is a check of twelve sources, not a literature search. Einfeldt et al. and the papers of sections 8–13 were read in full. Gallice
was read except for the MHD algebra, which was skimmed. The others were read in part, as listed below. Formulas quoted here were
checked on the page images; for section 7 these are the pages of the author copy.

**Our result**, as defined in `ROE_BOUND.md`: 1D shallow water, Roe's scheme without entropy fix, first order, one
step, three cells, positive depths, both pairs wet (v_R − v_L < 2(√(g·h_L) + √(g·h_R))), real arithmetic. State CFL is λS with
S = max(|v| + √(g·h)) over the three cells. The new middle depth is positive for λS ≤ 0.8325, and an exact state
fails at λS = 0.885706. Both are proved in Lean (`../roe-lean/RESULTS.md`; 0.8325 = 333/400). The number 0.8325 is not
sharp. The exact state limit, about 0.885433, is a limit we proved by hand on 18 Dec, now in Lean
(`../roe-limit-lean/RESULTS.md`): it is the one real root of 864c³ − 1161c² + 738c − 343, it is itself safe, and every
larger c has a failing case. The program did not find it: its number stays 0.8325. We claim no novelty for any of these.
Update, 2026-12-25: the Murillo papers of 2006 and 2007 and the two of 2009 are now read (sections 9–12). The prior-art question
stays open: the rest of the 2012 paper (section 4) and the works listed as not looked at at the ends of sections 8–13 are unread.
The source the paper of section 12 gives for the stability of its step (57), its [31], is read since 2026-12-28 (section 13). On the 2007 passage (97)–(98) we claim no
conflict (section 9), and on (70) of the 2006 paper no error (section 12).

## 1. Einfeldt, Munz, Roe, Sjögreen 1991, "On Godunov-type methods near low densities", J. Comput. Phys. 92, 273–295

Read: all pages.

- **Claim.** For the Euler equations, "no Godunov-type scheme based on a linearized Riemann solution is positively
  conservative" (p. 274). Positive means density and internal energy (2.4, p. 276).
- **Data, not a CFL number.** Prop. 3.1 (p. 276) takes w_l = (ρ, −m, 0, e), w_r = (ρ, m, 0, e), m > 0. The exact solution
  has positive density and internal energy, but the problem is "not linearizable", when 4γρe/(3γ−1) − m² > 0 and
  (γ−1)ρe − m² ≤ 0. So failure does not need a vacuum in the exact solution.
- **The proof is about intermediate states.** It uses the linearised density ρ1 = ρ2 = ρ − m/ĉ (3.7) and the two
  conditions ĉ ≥ m/ρ (3.8) and ĉ ≤ (γ−1)e/m (3.11), pp. 277–278. It never computes a cell average after a step. The general
  argument is that new values are convex averages of Riemann states (p. 274). That gives "if"; no proof
  of "only if" at a given CFL number is written out.
- **CFL.** Only the tests have one: (τ/Δx)·max{|u_i| + c_i} ≤ 1/2 (6.1, p. 286). This is our convention, λS ≤ 1/2.
  With it, "Roe's scheme explodes after a few time-steps" (p. 286, reference number omitted) on data ρ = 1, m = ∓2, e = 3. The
  paper does not say which quantity fails first. (Page 286 prints m_l = 2; form (1.6) and the text require −2.)
- **Shallow water** is not treated.

**How it fits with 0.8325.** The wet condition alone does not explain it, since the 1991 failing data include
non-vacuum cases. Two differences do. (`roe_prior_art_check.py` prints the numbers below; it is floating point, not a
proof.)

1. *Intermediate state against cell average.* Take equal depths h and velocities ∓u in shallow water, with c = √(g·h).
   The Roe middle depth is h(1 − u/c), negative for u > c, while the pair is wet for u < 2c. So for c < u < 2c the middle
   depth is negative on wet data. But the interface mass flux is 0 by symmetry, so the cell on the right gets
   h' = h(1 − λu), which is positive for λ(u + c) ≤ 1. Example u = 1.5c: middle depth −0.5h, new depth 0.70h at λS = 0.5
   and 0.50h at 0.8325. The negative state is averaged with positive ones.
2. *Internal energy.* For the 1991 test data with γ = 1.4 (our assumption; we found no γ given for that test) and
   λS = 0.5, our Roe step has a negative middle density (−0.72), but the first new cell average that fails is internal
   energy (−0.19) with density still positive (0.64). Shallow water has no internal energy to keep positive.

Our result also covers one step only. It does not say that Roe's scheme stays positive over many steps, because a step can
turn wet pairs into non-wet ones. The 1991 claim is about the whole computation.

## 2. Bouchut 2004, *Nonlinear Stability of Finite Volume Methods for Hyperbolic Conservation Laws*, Birkhäuser

Read (printed pages): 13–32, 47–52, 86–89, 121–125. The rest was only searched by keyword in the text layer.

- **Roe is set aside.** "we shall not consider this method because it is not possible to analyze its positivity, which is
  a big problem when vacuum is involved" (§2.3.2, p. 24). For the related VFRoe method: "In practice the scheme can
  produce negative densities" (§2.6, pp. 48–49), and with a source term negative densities are rare but do occur (p. 87).
- **Framework.** A scheme preserves a convex set if "under some CFL condition" new cell values stay in it (Def. 2.3,
  p. 15). Prop. 2.5 (p. 16) links this to a condition at each interface; going from interface to scheme costs a half
  CFL, |σ_l|Δt ≤ Δx/2 and σ_rΔt ≤ Δx/2. Prop. 2.11 (p. 22): if all states of the approximate Riemann solution lie in the set,
  the scheme preserves it. This is one direction only.
- **CFL.** Δt·a(U_i, U_{i+1}) ≤ ½ min(Δx_i, Δx_{i+1}) (2.64, p. 24), where a is the largest wave speed of the solver
  (2.63). The text says CFL 1 is "almost always possible" in practice (p. 25), without a theorem.
- **Conversion.** For Roe in shallow water, a = |ũ| + c, and always |ũ| + c ≤ S. Proof: with a_i = √(g·h_i) and
  |v_i| ≤ S − a_i, the Roe average gives |ũ| ≤ S − (a_L² + a_R²)/(a_L + a_R), and (a_L² + a_R²)/(a_L + a_R) ≥
  √((a_L² + a_R²)/2) = c. So λS ≤ 1/2 implies (2.64); the converse fails. For Rusanov's flux with
  c = max(|u| + √p'(ρ)) (2.105, p. 32), (2.64) at all interfaces is λS ≤ 1/2 up to which cells enter S, but that is another scheme.
- **Vacuum.** The exact solution has vacuum iff u_l − u_r + φ_l + φ_r ≤ 0 (2.206, p. 49). In shallow water φ = 2√(g·h), so
  this is exactly the complement of our wet condition. "Resolving the vacuum" (pp. 25–26) concerns data with one
  empty side, which we exclude.

**What does follow.** Prop. 2.11 with the set h > 0 gives positive depth for Roe at λS ≤ 1/2 *when both Roe middle
depths are positive*. This is a partial result we derived from the book; the book does not state it. It misses the wet data in
section 1, item 1, so it does not give a bound for all wet pairs at any CFL number.

## 3. Gallice 2003, "Positive and entropy stable Godunov-type schemes for gas dynamics and MHD equations in Lagrangian or Eulerian coordinates", Numer. Math. 94, 673–713

Read: all pages; the MHD algebra on pp. 684–695 only skimmed.

- **On original Roe:** counted among the schemes that can give negative density or internal energy (pp. 673–674).
- **On necessity:** "all the intermediate states are not always positive, but this is not a necessary condition"
  (p. 695); in Eulerian form, "this is not necessary to ensure that the solutions of the Godunov-type scheme are
  positive" (p. 700). Under 2|Λ_f^±|Δt ≤ Δx it is enough that two averaged states U^± are positive (p. 700).
  This is our reading in section 1. Both remarks are made for modified MHD solvers, but the averaging argument is general.
  For unmodified Roe one would still have to prove that U^± are positive; the paper does not.
- **Results.** Modified Roe-type solvers are positive when a relaxed sound speed C̄ is large enough (Prop. 6, p. 682;
  Prop. 14, pp. 700–701; Cor. 2, p. 703; Prop. 18, p. 705). Prop. 6 also has an explicit threshold for C̄; its sign
  convention was unclear to us, so we do not quote it.
- **Conversion:** not possible. The CFL condition uses the modified solver's speeds, which grow with C̄, and C̄ depends on the data.
  No CFL number is given for unmodified Roe. The systems are Euler and MHD, not shallow water.

## 4. Murillo, García-Navarro 2012, "Augmented versions of the HLL and HLLC Riemann solvers including source terms in one and two dimensions for shallow flow applications", J. Comput. Phys. 231, 6861–6906

Read: pp. 6861–6878, 6885–6889, 6904–6906. The rest was only searched by keyword.

- **On Roe:** it "may fail in some situations, requiring an entropy fix to ensure positively conservative solutions"
  (§6, p. 6874). No theorem or CFL number is attached. Our failing case agrees with this, and our bound does not
  conflict with it, since "some situations" has no stated CFL number.
- **Time step for their HLLS and HLLCS solvers:** if the inner depths satisfy h_L^− ≥ 0 and h_R^+ ≥ 0 (91), the average stays
  positive (p. 6874), with Δt ≤ CFL·Δx/max(|λ_L|, |λ_R|) and "CFL < 1" (96, p. 6874). In 2D, CFL = 1/2 (114, p. 6877).
- **Conversion:** without source terms, λ_L is the least and λ_R the largest of the cell and Roe speeds (88, p. 6873). Roe
  speeds never exceed S (section 2), so max(|λ_L|, |λ_R|) is the larger |u| + √(g·h) of the two cells, and (96) at both
  interfaces is λS ≤ CFL < 1 in our convention. It is stated, without proof, for other solvers, not for Roe.
- **Experiment:** in a test with a bed step, first-order HLLC needed CFL "up to 0.45" to avoid negative depth, while an
  upwind scheme kept 0.9 (p. 6888). This is an observation with source terms; our result has none.

## 5. Batten, Clarke, Lambert, Causon 1997, "On the choice of wavespeeds for the HLLC Riemann solver", SIAM J. Sci. Comput. 18, 1553–1570

Read: pp. 1561–1566. The rest was only searched by keyword.

- Repeats the 1991 claims, including "iff all the states generated are physically real" (§5.3, p. 1564). Section 1 applies.
- Roe averages appear in the HLLC speeds: S_L = min[q_l − c_l, q̃ − c̃], S_R = max[q_r + c_r, q̃ + c̃] (p. 1562). The proof
  shows that HLLC star states are positive if S_L < q_l − βc_l with β = √((γ−1)/(2γ)) (65, p. 1565) and likewise on the right.
- No CFL number enters that argument, so there is nothing to convert. Euler only; nothing on positivity of Roe's own scheme beyond the 1991 claim.

## 6. Wording we can defend

> Positivity arguments for approximate Riemann solvers often ask that every state of the approximate Riemann solution be
> positive. Roe's linearisation can violate this [Einfeldt et al. 1991], and Bouchut [2004, p. 24] sets Roe's scheme
> aside because “it is not possible to analyze its positivity”. Positive intermediate states are sufficient but not
> necessary for positive cell averages [Gallice 2003, pp. 695, 700]. We bound the new cell average directly, for
> one step on wet shallow water data.
>
> Four papers come closest. Murillo et al. [2006, (73)] define a local time step for a whole cell: its depth divided by the
> total rate at which its faces drain it. Equation (49) of Murillo, García-Navarro and Burguete [2009, J. Comput. Phys.] is the
> same rule; we read an extra Δt in its denominator as a misprint. Both papers use the rule to redistribute the fluxes at a larger
> step, not to limit the step. Used as a limit for Roe's scheme without an entropy fix, it keeps the depth of the cell nonnegative
> for one step (one line, ours), and minimised over wet data (also ours) it gives c_*. Murillo and García-Navarro [2010, (76),
> (77), (83)] in 2010 and Murillo and Navas-Montilla [2016, (214), (224)] in 2016 restrict the time step by the data at one face
> when the Roe middle depth is negative, the first at subcritical and the second at supercritical faces. (For the second we cite
> the author copy.) Minimised over wet data, again by us, (214) gives c_* too. For a negative middle depth at a subcritical face
> the 2016 paper asks for a smaller step but gives no formula. None of the four states one CFL number for all wet data. We add
> such a number, a proof, and that it is sharp.
>
> The Courant condition in Roe speeds, (101) in a 2007 paper of the group, does not by itself keep the depth positive on wet
> data: for depths 1, 1, 1, velocities −1, 5/2, −1 and g = 1 it allows Δt/Δx = 4/7, and the middle depth becomes −1/2. We found
> no earlier statement of c_* as a CFL number in the sources we read.

Note, 2026-12-23: the wording now quotes Bouchut. It used to say "in that framework", a qualifier the book does not give.
Note, 2026-12-24: the sentences on the 2016 paper are added. (214) and (224) were checked on the pages of the author copy
(section 7). The numbers are the author copy's; we have not seen the journal version. Whether the two face conditions together
are enough is open: do not write that they are not.
Later note, 2026-12-24: the second paragraph now follows `papers/exact-step-limits/roe.tex`. It adds the 2010 paper (section 8).
Note, 2026-12-25: the last two paragraphs follow `roe.tex` again, now that the three papers of sections 9–11 are read. The sentence
"we saw no argument that the two face conditions together are enough" is gone: (49) in section 11 sums over all draining faces of
the cell, and that sum is enough for one step.
Later note, 2026-12-25: the last two paragraphs follow `roe.tex` once more, now that the 2006 paper is read (section 12). The sentence on
the friction limits of the other 2009 paper (section 10) is dropped on purpose.

Do not write: "first" or "new"; that we refute the 1991 paper; that Roe's scheme is positivity preserving at CFL 0.8325
(one step and wet pairs only); that 0.8325 is sharp, or that the program found the exact limit.

Sources to read before a stronger statement, all cited in the papers above and not checked by us unless marked as read:
- B. Dubroca, "Positively conservative schemes for Gas Dynamics", C. R. Acad. Sci. Paris 329 (1999), 827–832. Gallice (p. 674)
  cites it for positive Roe schemes; it appears to use a different Roe matrix.
- Murillo, García-Navarro, Burguete, "Time step restrictions for well-balanced shallow water solutions in non-zero velocity
  steady states", Int. J. Numer. Meth. Fluids 60(12) (2009) 1351–1377, doi 10.1002/fld.1939 (online December 2008). Its abstract
  is about friction terms. *Update 2026-12-25: read, see section 10.*
- Murillo, García-Navarro, Burguete, "Conservative numerical simulation of multicomponent transport in two-dimensional unsteady
  shallow water flow", J. Comput. Phys. 228 (2009) 5539–5573. *Update 2026-12-25: read, see section 11.*
- Murillo, García-Navarro, J. Comput. Phys. 229 (2010) 4327–4368, added 2026-12-24 (section 7): read, see section 8. Of the unread
  works we saw cited, the two before this one and the 2007 paper ([11] at the end of section 8) are the likeliest to hold a
  time-step condition for Roe's scheme in shallow water. *Update 2026-12-25: all three are read. Of the works still unread, the
  likeliest was then Murillo, García-Navarro, Burguete, Brufau (2006), Int. J. Numer. Meth. Fluids 52, 1059–1092. It is read too, see
  section 12.*

Correction, 2026-12-24: this list gave the first of these as volume 56 (2008), 661–686, as the reference lists of the 2012 and 2016
papers do. Those data belong to a paper on solute transport by the same authors (doi 10.1002/fld.1546). Checked on Crossref.

No change to `ROE_BOUND.md` is needed. It could cite this file and add the example in section 1, item 1.

## 7. Added 2026-12-24: Murillo, Navas-Montilla 2016, "A comprehensive explanation and exercise of the source terms in hyperbolic systems using Roe type solutions. Application to the 1D-2D shallow water equations", Adv. Water Resour. 98, 70–96

**What was read.** The extracted text of the author copy (zaguan.unizar.es, record 70660). Checked afterwards on the pages of
that copy's PDF, 2026-12-24: (114) p. 23, (142) p. 28, (145) p. 29, (161) p. 32, (214) p. 42, (224) p. 43, (250) p. 48, and the
quotes on pp. 20, 23, 42, 43 and 45. All match. Equation and page numbers are those of the author copy; the journal version is unseen.
Read: abstract, §§1, 3, 4, 7, 8, the start of 9.1, conclusions, references. Only searched by keyword: §2 (scalar case), §§5–6
(source integration, friction), the rest of §9.

**Result.** It states none of our four limits and contradicts none. It does give a time-step condition for positive depth
with Roe's solver, (214) and its mirror (224), and our one-step constant 0.885433 is the infimum of the CFL numbers that
condition allows on wet data. The minimisation is ours; we did not find it in the paper.

| Our statement | In the paper |
|---|---|
| 1. one step from wet data, exact limit 0.885433 | not stated; (214)/(224) give the constant after a minimisation (below) |
| 2. no CFL limit protects every whole run | not stated, not contradicted |
| 3. two Harten-Hyman fixes, whole-run limits 2/3 and about 0.88856 | not stated; a related fix, no CFL number |
| 4. HLL with Einfeldt speeds, positive up to 1 | not treated in what we read; HLL solvers are only cited |

**The time-step passages.**

- The basic step is Δt ≤ min Δx/max_m|λ̃^m| (114), pp. 22–23. It uses Roe wave speeds, which never exceed S (section 2), so
  our CFL number λS can be above 1 under (114).
- p. 23: "this choice of the time step may not be sufficient. If we are demanding, for instance, positivity over a particular
  conserved variable, only if positivity of all inner states is ensured, integral of the conserved variable in the cell in
  (113) will remain positive." Read literally this is the 1991 "only if" again. But §7 allows a negative middle depth h⋆
  and asks only for a positive average, so we see no conflict (section 1).
- §7.2, p. 42, supercritical face with all waves going right: the average depth behind the waves is "independent of the source
  term, as in the homogeneous case", and a positive average over the cell "can be enforced, leading to the following time step
  restriction": Δt ≤ h_{i+1}Δx/|δ(hu)|_{i+1/2}, h_{i+1} > 0 (214). The mirror case is (224), p. 43.
- p. 43: "In case that h⋆ becomes negative, condition over the time step in (214), derived from the cell averaging procedure,
  has to be considered additionally to the time step Courant condition in (114), to ensure positivity of the solution."
- §7.1 (subcritical, pp. 40–41) limits the source term when h⋆ > 0 and gives no step rule for h⋆ < 0.
- §7.4 (p. 45), a rarefaction in which a cell speed changes sign, with the entropy fix: outside its source limits "it is
  necessary to enforce a time step restriction to ensure a positive cell average value of water depth", with no formula. The
  alternative it proposes is "to avoid the entropy correction" and treat the face as subcritical or supercritical. §7.5
  (p. 46) says the same for the mirror case.
- In 2D, CFL = 1/2 (250), p. 48. The 1D test in §9.1 uses 0.8 (p. 49). No positivity proof is attached to either.

**Our derivation from (214)** (`roe_murillo2016_check.py`). Take g = 1 and a flat bottom. (214) does not contain the source term,
so nothing drops out. In our CFL number it reads λS ≤ S·h_R/|δ(hu)|, with S over the two cells of the face.
- *Lower bound.* Give the right cell a right neighbour in the same state. Then the new depth is h_R − λδ(hu), and our one-step
  theorem says it is positive at λS = 0.885433…, the root itself. So S·h_R/δ(hu) is above the root for all wet data that lose
  water at the face.
- *It is approached.* Put h_R = 1, a = √h_L, r = √((a² + 1)/2). At the edge of the supercritical wet data (λ̃¹ → 0 and
  v_R − v_L → 2(a + 1)) one has v_L = r − 2, v_R = 2a + r, and for v_L < 0 the ratio is (1 + 2a + r)/(2a + r + a²(2 − r)).
  It is stationary at a ≈ 1.6872, v_L ≈ −0.6132, v_R ≈ 4.7612, where its value is the real root of
  864c³ − 1161c² + 738c − 343 (elimination in exact arithmetic). There h⋆ ≈ −1.35, so (214) is active.
- *Which branch of the paper.* At these data v_L − √h_L < 0 < v_R − √h_R, so the paper would first apply its entropy fix
  (§7.4). (214) applies if the fix is dropped, as §7.4 proposes, and that is the unmodified scheme we study.

**What our result has that we did not find in the paper:** a CFL number independent of the data, the wet condition, and a proof for
a cell with two faces. (214) looks at one face; we saw no argument that the conditions of the two faces together are enough.
**What the paper has:** the mechanism behind the failure side. Minimising (214) over wet data shows that no larger CFL number works.

**A gap in the step rule, our calculation.** With h⋆ < 0 at a subcritical face the paper asks for a smaller step but gives no
formula (the 2010 paper does, (76)–(77), section 8), and (114) alone is not enough. Unmodified Roe, depths 1, 1, 1, velocities −1, 5/2, −1, g = 1: both faces are wet and
subcritical, (114) allows Δt/Δx = 4/7 (our λS = 2), and the middle depth becomes −1/2 (exact fractions).

**On statement 3.** The fix is that of Harten and Hyman, used only when a cell speed changes sign, λ_i < 0 < λ_{i+1}
((142) p. 28, (145) p. 29, (161) p. 32). It splits the wave with speeds λ_i(λ_{i+1} − λ̃)/(λ_{i+1} − λ_i) and
λ_{i+1}(λ̃ − λ_i)/(λ_{i+1} − λ_i). This is neither of the two variants in `../../milestone-sw/ROE_EFIX_BOUND.md`: at λ̃ = 0 it
gives the viscosity 2|λ_i|λ_{i+1}/(λ_{i+1} − λ_i), where ours give max(|λ_i|, λ_{i+1}) and half of that. So our 2/3 and 0.88856
do not carry over to it. p. 20 says that in the homogeneous case "positively conservative methods can be ensured by the
generation of entropy fix algorithms, as the Harten-Hyman entropy fix [53, 48]", with no CFL number or proof; pp. 45–46 then
allow for h⋆ < 0 with the fix and ask for a smaller step.

**Works it cites on time steps or positive depth** (its numbers):
- [2] LeVeque, *Finite Volume Methods for Hyperbolic Problems*, Cambridge 2002: the step (114); h⋆ < 0 in strong expansions.
- [14] Murillo, García-Navarro, J. Comput. Phys. 231 (2012) 6861–6906 (section 4), and [32] Murillo, García-Navarro, "Weak solutions
  for partial differential equations with source terms: application to the shallow water equations", J. Comput. Phys. 229 (2010)
  4327–4368: negative depth "explained and remedied" (p. 3). **[32] is the Roe solver with source terms itself; read in section 8.**
- [36] Murillo, García-Navarro, Burguete, "Time step restrictions…" (full, corrected data in section 6), and [34] Burguete,
  García-Navarro, Murillo, "Friction term discretization and limitation to preserve stability and conservation in the 1D
  shallow-water model…", Int. J. Numer. Meth. Fluids 54 (2008) 403–425: step size with explicit friction (p. 3).
- [15] Xing, Shu, "A survey of high order schemes for the shallow water equations", J. Math. Study 47 (2014) 221–249; [24] Xing, Zhang,
  Shu, "Positivity-preserving high order well-balanced discontinuous Galerkin methods for the shallow water equations", Adv. Water
  Resour. 33 (2010) 1476–1493; [25] Xing, Zhang, "Positivity-preserving well-balanced discontinuous Galerkin methods for the shallow
  water equations on unstructured triangular meshes", J. Sci. Comput. 57 (2013) 19–41: eigenvalues do not fix the step once the
  computed depth can go negative (p. 2).
- [48] Toro, *Riemann Solvers and Numerical Methods for Fluid Dynamics*, 3rd ed., Springer 2009, and [53] Harten, Hyman, "Self adjusting
  grid methods for one-dimensional hyperbolic conservation laws", J. Comput. Phys. 50 (1983) 235–269: the entropy fix; [48] also
  for CFL 1/2 in 2D.

## 8. Added 2026-12-24: Murillo and García-Navarro (2010), "Weak solutions for partial differential equations with source terms: application to the shallow water equations", J. Comput. Phys. 229, 4327–4368, doi 10.1016/j.jcp.2010.02.016

**What was read.** The published PDF, its whole text (all sections, appendices A–D, references). Every formula and quote below was
also checked on the page image. This is [32] of section 7.

**Result.** It states none of our four limits. Its step rule for a negative middle depth is not the 2016 paper's (214): it covers
subcritical faces only and uses half a cell. For supercritical faces it says that no extra restriction is needed, which our
calculation below contradicts. That does not touch our own statements.

| Our statement | In the paper |
|---|---|
| 1. one step from wet data, exact limit 0.885433 | not stated; minimising (76) over wet data gives half of it (below) |
| 2. no CFL limit protects every whole run | not stated, not contradicted |
| 3. two Harten-Hyman fixes, whole-run limits 2/3 and about 0.88856 | not stated; the fix is the one of section 7, no CFL number |
| 4. HLL with Einfeldt speeds, positive up to 1 | not treated |

**The time-step passages.** U_i* and U**_{i+1} are the states left and right of the face between the two waves; without source terms
both depths equal our h⋆.
- Scalar equation, pp. 4331–4332: Δt ≤ Δx/|λ̃| (20) if the inner states are positive, otherwise half-cell limits (25)–(27), minimum (33).
- p. 4338, both inner depths ≥ 0: Δt ≤ Δx/max_m|λ̃^m| (74), taken from LeVeque's book.
- pp. 4338–4339, subcritical face, h**_{i+1} < 0: Δt** = ½(Δx/λ̃²) h_{i+1}/(h_{i+1} − h**_{i+1}) (76), so that the average over
  the half cell next to the face stays positive (75). Mirror, h_i* < 0: Δt* = ½(Δx/λ̃¹) h_i/(h_i − h_i*) (77), printed without the
  absolute value on λ̃¹ < 0. At a wet/dry face the step would be zero, so the fluxes are redistributed instead (78)–(82).
- p. 4339, together: Δt ≤ min(Δt**, Δt*, Δt^λ̃) if λ̃¹λ̃² < 0, and Δt^λ̃, that is (74), otherwise (83). Reason given for the second
  line: in supercritical conditions "the cell averaging in the Godunov method avoids negative values of h, as the source term does
  not participate in the updating of the water depth". Repeated on p. 4341, and for 2D on pp. 4358–4359.
- pp. 4341–4342: to avoid very small steps the source term is limited, (100)–(103), at subcritical wet/wet faces. Cases where both
  inner depths are negative "are omitted". Without source terms a negative h⋆ is always that case, so only (76)–(77) remain.
- 2D, pp. 4356–4358: the same with (144)–(147), (152); CFL 1/2 on rectangles, near 1 on unstructured triangles "according to
  computational experience". The dam-break tests use CFL = 1 (pp. 4342, 4346), the 2D test 1.0 (p. 4360).
- p. 4327: positive intermediate states "are the only way to control the global stability of the method". As in section 7 this is not
  used literally: (76)–(77) allow a negative middle depth.

**Our calculations** (`roe_murillo2010_check.py`; g = 1, flat bottom, no entropy fix).
- *(76) against (214).* With h⋆ = h_R − α₂, (76) reads Δt ≤ ½h_RΔx/(λ̃²α₂), while (214) has δ(hu) = λ̃¹α₁ + λ̃²α₂ in the
  denominator and no ½. When λ̃¹ < 0 and h⋆ < 0, α₁ = h⋆ − h_L < 0, so λ̃²α₂ < δ(hu); the two agree, up to the ½, as λ̃¹ → 0.
- *Least CFL number of (76).* By that inequality and the lower bound of section 7, (76) always allows more than ½ · 0.885433 in our
  λS, and it comes arbitrarily close to 0.442717 at the edge data of section 7. There the paper would first apply its entropy fix.
- *Supercritical faces.* Depths 961/2401, 1, 1, 1 with velocities 31049/49000, 191/49, 51/49, 51/49: every cell and every face is
  supercritical to the right, every pair is wet, and no cell speed changes sign. (83) then leaves only (74), which allows
  Δt/Δx = 3920000/13601519, and the second depth becomes about −0.0503 (exact fractions). Our λS is about 1.41 here, above our
  limit. So (74) is not enough at supercritical faces, and (214) of 2016 is the kind of restriction that is missing.
- *The row of section 7* (velocities −1, 5/2, −1): (76) applies, gives Δt/Δx = 8/49, and the middle depth is 4/7.
- *Two faces.* If both half-cell averages are nonnegative, so is the cell. But (83) lets a face with h⋆ ≥ 0 use the full-cell step,
  and we saw no argument for that mix. A random search over wet data with both faces subcritical found no negative depth under
  (83). That is a numerical search, not a proof.

**On sufficiency.** The paper presents (83) as the "stability region". The argument is the average over the half cell at one face. We
saw no theorem and no proof for a cell with two faces.

**On statement 3.** The fix ((84)–(88), pp. 4339–4340, cited to Toro's book) splits the wave as in section 7, so it is neither of our
variants and our numbers do not carry over to it.

**Works it cites on time steps or positive depth, not looked at by us** (its numbers): [4] Brufau, Vázquez-Cendón, García-Navarro, Int. J.
Numer. Meth. Fluids 39 (2002) 247–275 (wetting and drying); [9] LeVeque 2002, p. 311; [11] Murillo, García-Navarro, Burguete, Brufau, "The
influence of source terms on stability, accuracy and conservation in two-dimensional shallow flow simulation using triangular finite
volumes", same journal 54(5) (2007) 543–590, doi 10.1002/fld.1417 (publisher's author order; the 2010 paper's list prints
García-Navarro last); [18] Toro 1997, p. 526; [19] Toro, *Shock-Capturing Methods for Free-Surface Shallow Flows*,
Wiley 2001, p. 109. [12] and [13] are the two 2009 papers of section 6 ([12] went online in
December 2008); [12] is again given as "56 (2008) 661–686". *Update 2026-12-25: [11], [12] and [13] are read, sections 9, 10 and 11.*

## 9. Added 2026-12-25: Murillo, García-Navarro, Burguete, Brufau (2007), "The influence of source terms on stability, accuracy and conservation in two-dimensional shallow flow simulation using triangular finite volumes", Int. J. Numer. Meth. Fluids 54, 543–590, doi 10.1002/fld.1417

**What was read.** The published PDF, its whole text. Every formula and quote below was also checked on the page image. This is [11] of
section 8. First-order Roe on triangles with bed slope and friction, then second order.

**Result.** It states none of our four limits, and no CFL number for positive depth as such. The wording of one passage (p. 562)
allows two readings. The literal one lists a second condition, and we claim no conflict with our results.

| Our statement | In the paper |
|---|---|
| 1. one step from wet data, exact limit 0.885433 | not stated; on (97)–(98) see below |
| 2. no CFL limit protects every whole run | not stated |
| 3. two Harten-Hyman fixes, whole-run limits 2/3 and about 0.88856 | not stated; no entropy fix found |
| 4. HLL with Einfeldt speeds, positive up to 1 | not treated |

**The passage.** p. 562: "In absence of source terms, the numerical scheme (94) or (95) is stable provided that" −1 ≤ ν^m ≤ 0 (97), with
ν^m = λ̃^m Δt l_k/A_i, "and the following condition over the conserved variables applies": U_s^min ≤ U_s^{n+1} ≤ U_s^max (98), the bounds
being the two cell values at the edge. Then Δt = CFL·Δt_max, CFL ≤ 1, Δt_k = A_min,k/(max_m|λ^{m,*}_k| l_k) (101), which with θ = 1 "expresses
the stability condition without source terms (CFL condition)".
- *Reading A:* (97) brings (98) with it. Then depth stays positive up to Courant number 1 in Roe speeds. For unmodified Roe on wet data
  this is false: on section 7's row (depths 1, velocities −1, 5/2, −1) (101) allows Δt/Δx = 4/7 and the depth becomes −1/2.
- *Reading B:* (98) is a second requirement. Then nothing contradicts us, and no CFL number for positive depth is claimed.
- For B: depth can leave the range (98) at an arbitrarily small step. Depths 1, 1, 1 with velocities −1/10, 1/10, 1/10 give
  1 − Δt/(10Δx) for small steps. For A: the paper then treats extra step limits only for source terms, and says (p. 587) that its restrictions "are
  reduced to the CFL condition in the homogeneous case". No proof is given for systems; the scalar argument is carried over.
- *Decision, 2026-12-25:* taken literally, "and the following condition … applies" lists (98) as a second condition (reading B). We
  do not say or hint that the paper is wrong. We state only a fact about the condition itself: the Courant condition in Roe speeds
  does not by itself keep the depth positive on wet data.

**The time-step rules** (θ = 1 − source/flux ratio; θ = 1 without source terms). Calculations: `roe_murillo2009_check.py`.
- *Scalar equation, not depth:* −1 ≤ ν ≤ 0 (17) with monotonicity (18), p. 547; CFL ≤ 1 with (23), p. 548; for θ < 0 the step is multiplied by
  γ = min{|u_i|, |u_j|, |δu|}/|δu| (26), p. 549. Second order: CFL ≤ 1/3 (51), which "guarantees strict positivity", p. 553.
- *Systems:* (101) above. For θ^m < 0, to keep the sign of component s: Δt_k = γA_min,k/(max_m|λ^{*,m}_k| l_k), γ = min{|U_s,i|, |U_s,j|, |δU_s|}/|δU_s|
  (105), p. 563. Second order CFL ≤ 1/3 (126), p. 565.
- *Depth:* (105) with γ = min{h_i, h_j, |δh|}/|δh| for θ^m < 0 (161), p. 570; γ = 0 closes the edge. For 0 < γ < 1 the smaller step "can be avoided"
  by redistributing fluxes with a local time step Δt_h,i, taken from its [8] (p. 571). Friction limits (166)–(167), pp. 571–572.

**Against the later rules.** With no source terms only (101) is left, which in 1D is (74) of 2010. We found none of (76), (77), (83), (214), (224)
here. Even if (105) were used at θ = 1, it would not help on section 7's row: there δh = 0, so γ = 1.

**Negative Roe middle depth, sufficiency.** We found no mention of a negative middle depth. The conditions are per edge; no argument covers a cell
with several draining edges for systems.

**Works it cites on time steps or positive depth, not looked at by us** (its numbers): [8] Murillo, García-Navarro, Burguete, Brufau, "A
conservative 2D model of inundation flow with solute transport over dry bed", same journal 52 (2006) 1059–1092 (*update 2026-12-25: read, see
section 12; its (73) is (49) of section 11*); [9] Murillo, García-Navarro, Brufau, Burguete, "Extension of an explicit finite volume method to large time
steps (CFL>1): application to shallow water flows", same journal 50(1) (2006) 63–102, doi 10.1002/fld.1036 (online 2005; checked on Crossref; *update 2026-12-28:
read, see section 13*); [6] Audusse,
Bristeau, J. Comput. Phys. 206 (2005) 311–333; [17] Batten, Lambert, Causon, Int. J. Numer. Meth. Eng. 39 (1996) 1821–1838.

## 10. Added 2026-12-25: Murillo, García-Navarro, Burguete (2009), "Time step restrictions for well-balanced shallow water solutions in non-zero velocity steady states", Int. J. Numer. Meth. Fluids 60, 1351–1377, doi 10.1002/fld.1939

**What was read.** The published PDF, its whole text; the formulas and quotes below also on the page images (pp. 1358–1360).

**Result.** It states none of our four limits and contradicts none. Its time-step restrictions are about friction. We found no condition for
positive depth, no CFL number for it, no negative middle depth and no entropy fix.

| Our statement | In the paper |
|---|---|
| 1. one step from wet data, exact limit 0.885433 | not stated |
| 2. no CFL limit protects every whole run | not stated |
| 3. two Harten-Hyman fixes, whole-run limits 2/3 and about 0.88856 | not stated |
| 4. HLL with Einfeldt speeds, positive up to 1 | not treated |

**The time-step rules** (triangles, first and second order, p. 1358). Both are attributed to the 2007 paper (section 9).
- Δt = min{Δt_r, Δt_CFL} (30), with Δt_r = min_i (g n²|u_i|/h_i^{χ+1})^{−1} for pointwise friction and Δt_CFL = min_k A_min,k/(max_m|λ̃^m_k| l_k).
- (32): the same with the friction limit taken per edge.
- (33)–(39), pp. 1359–1360, limit the size of the friction term and switch to an implicit form above it. This is not a step rule.

**Against the later rules.** With zero friction (30) and (32) both leave Δt_CFL, in 1D (74) of 2010. None of (76), (77), (83), (214), (224) is there. For the
CFL condition of the shallow water equations on triangles it refers to the 2007 paper. So there is nothing to minimise over wet data.

**On sufficiency.** For friction only: with the switch, "all instabilities likely to appear both in the advance front in flooding events and in
steady-state conditions are avoided" (p. 1360). No proof is given.

**Works it cites on time steps, not looked at by us** (its number): [9] Burguete, García-Navarro, Murillo, "Friction term discretization and
limitation…" (listed in section 7). Its [11] and [12] are the 2006 and 2007 papers (sections 12 and 9).

## 11. Added 2026-12-25: Murillo, García-Navarro, Burguete (2009), "Conservative numerical simulation of multi-component transport in two-dimensional unsteady shallow water flow", J. Comput. Phys. 228, 5539–5573, doi 10.1016/j.jcp.2009.04.039

**What was read.** The published PDF, its whole text; the formulas and quotes below also on the page images.

**Result.** It states none of our four limits and contradicts none. But its reference step (49) is a whole-cell condition for positive depth
with Roe's solver, earlier than (214) of 2016, and minimised over wet data (our calculation) it gives 0.885433. The same rule is already (73) of the 2006
paper (section 12).

| Our statement | In the paper |
|---|---|
| 1. one step from wet data, exact limit 0.885433 | not stated; (49) gives the constant after a minimisation (below) |
| 2. no CFL limit protects every whole run | not stated |
| 3. two Harten-Hyman fixes, whole-run limits 2/3 and about 0.88856 | not stated; no entropy fix found |
| 4. HLL with Einfeldt speeds, positive up to 1 | not treated |

**The time-step passages** (triangles, first order, source terms included). U_i* = U_i + ΔtΣ_k Ψ_{i,k} (29), p. 5544; Ψ^h_{i,k} is the depth part of edge k.
- p. 5548: Δt_max = min_k A_min,k/(max_m|λ̃^m_k| l_k) (48), "as discussed in" the 2007 paper. In 1D this is (74) of 2010.
- p. 5549: for a wet cell, "the contributions from neighbour cells that extract mass are used to build a reference time step size":
  Δt_{h_i} = −h_i/Σ_k Ψ^h_{i,k}, sum over Ψ^h_{i,k} < 0 (49). The page prints an extra Δt in the denominator. We drop it, because (51) compares the
  result with Δt_max. (50) is the same for each *solute mass* hφ_s, a different claim.
- p. 5550: r = min(Δt_max, Δt_{h_i}, Δt_{hφ})/Δt_max (51). If r < 1 the step is **not** reduced. The draining fluxes are multiplied by r and the rest is
  charged to the neighbour (52)–(53). So the scheme that is run is no longer plain Roe.
- pp. 5551–5552: γ_k of the 2007 paper (54)–(55); "when γ_k < 1 the time step in (48) must be reduced", which the redistribution avoids. Second order: factor 2/3 (56).

**Our calculations** (`roe_murillo2009_check.py`; 1D, g = 1, flat bottom, no source terms, no entropy fix, (49) used as a bound on Δt).
- *Sufficient for the whole cell.* The new depth is at least h_i − Δt·(sum of the draining parts), so Δt ≤ Δt_{h_i} keeps it nonnegative
  whatever the number of faces. This is one line, but the paper does not state it for plain Roe.
- *Against (214).* At a supercritical face that drains the cell, with the other face not draining, (49) is (214). Checked on section 8's row.
- *Against (76)–(77).* At a subcritical face with h⋆ < 0, one face draining, (49) is (76) or (77) without the ½. On section 7's row it allows 16/49, (76)
  allows 8/49, and at 16/49 the depth is 1/7. (49) has no case split like (83), and it also acts when h⋆ ≥ 0.
- *Least CFL number.* It is 0.885433, approached and not reached. Below: replace a neighbour that does not drain the cell by a copy of the cell; S does not grow, (49) does
  not change, the depth at that step is exactly 0, and our one-step theorem puts such a step above the limit. Approached: the edge data of section 7.

**Negative Roe middle depth, sufficiency.** We found no mention of a negative middle depth; (49) does not need one. The paper gives no proof that the redistributed scheme
keeps depth nonnegative. In particular we saw no argument for the neighbour that is charged the rest.

**Works it cites on time steps or positive depth, not looked at by us** (its numbers; [16], the 2006 inundation paper, is read, see section 12): [15] Murillo, Burguete, Brufau,
García-Navarro, "Coupling between shallow water and solute flow equations…", Int. J. Numer. Meth. Fluids 49 (2005) 267–299, cited for the redistribution with one
solute; [18] same journal 56 (2008) 661–686.

## 12. Added 2026-12-25: Murillo, García-Navarro, Burguete, Brufau (2006), "A conservative 2D model of inundation flow with solute transport over dry bed", Int. J. Numer. Meth. Fluids 52, 1059–1092, doi 10.1002/fld.1216

**What was read.** The published PDF, its whole text; the formulas and quotes below also on the page images. This is [8] of section 9 and [16] of section 11.

**Result.** It states none of our four limits and no CFL number for positive depth. Its (73) is the rule (49) of section 11, three years earlier. Its other
rule, (70)–(71), does not by itself keep the depth positive on wet data (our calculation below). We claim no error in the paper.

| Our statement | In the paper |
|---|---|
| 1. one step from wet data, exact limit 0.885433 | not stated; (73) gives the constant after the minimisation of section 11 |
| 2. no CFL limit protects every whole run | not stated; "always monotone" (p. 1091, conserved variables, no proof) is about its own scheme |
| 3. two Harten-Hyman fixes, whole-run limits 2/3 and about 0.88856 | not stated; its fix is the one of section 7, no CFL number |
| 4. HLL with Einfeldt speeds, positive up to 1 | not treated |

**The time-step passages** (2D, triangles; a factor 2 on rectangles). h_i^{n+1} = h_i^n + ΔtΣ_k Ψ^h_{i,k} (24), p. 1066, bed slope included, friction and diffusion left out.
- *Scalar equation, not depth:* −1 ≤ ν ≤ 0 (51), Δt_k = min{A_i, A_j}/(|λn| l)_k (55), p. 1070; times γ = min{u_i, u_j, δu}/δu (61)–(62), p. 1071.
- *Systems:* Δt_max = min_k min_m min{A_i, A_j}/(|λ̃^m| l)_k (57), p. 1071. It "may not be sufficient" for finite jumps or zero values. Times γ: (68), p. 1072.
- *Shallow water, wet or dry:* (70), p. 1073, is (68) with the source terms in the speeds, and γ = min{h_i, h_j, |δh|}/|δh|, or the same for hφ if smaller (71), "as their
  positivity property must be guaranteed in all cases". For γ = 0 (wetting front) λ* ≤ 0 (72). (70) is called "sufficient to control numerical stability" but too costly.
- *Depth, wet cell:* Δt_{h,i} = −h_i^n/Σ_k Ψ^h_{i,k}, over Ψ^h_{i,k} ≤ 0 (73), p. 1073. (74) is the same for *solute mass* hφ, a different claim.
- p. 1074: r = min{Δt_max, Δt_{h,i}, Δt_{hφ,i}}/Δt_max (75), Δt_max from (57). If r < 1 the draining fluxes are multiplied by r and the rest is charged to the neighbour
  (76)–(77). The step stays at (57), "the largest possible time step compatible with stability".
- Step 8, p. 1075: if a new depth or solute mass is negative, halve Δt_max and return to step 6.

**Against the later rules, no source terms.** (73) is (49) of 2009: ≤ 0 or < 0 makes no difference, and (73) has no extra Δt in the denominator, which supports
reading the one in (49) as a misprint. So the comparisons of section 11 with (76), (77) and (214), and the least CFL number 0.885433, hold for (73) (`roe_murillo2009_check.py`, no entropy
fix). In 1D (57) is (74) of 2010. (70) is none of the later rules. We found nothing like the case split (83).

**What is claimed for (73).** It is "defined to force nonnegative values of water depth at a new time level" at every cell. We found no argument. That a step up to (73) is enough for
the whole cell is one line from (24), ours. The redistributed scheme is not guaranteed at the full step: p. 1075 says that it "does not ensure positive values" when drying from
almost no water, hence step 8. That step 8 "always" ends in a solution is asserted there.

**Our calculation on (70)–(71)** (`roe_murillo2006_check.py`, exact; g = 1, flat bed, four equal equilateral triangles, velocities along x). The middle cell has depth 1, velocity 21/5;
upstream (71/97)², 3/4; the two downstream cells 1, 21/10. Every pair is wet, no cell speed changes sign (so the paper's fix does not act), γ = 1 at each edge, and (70) allows
Δt·l/A ≈ 0.2764. The middle depth becomes about −0.0497. (73) allows 0.2633.
- *Decision, 2026-12-25:* the paper calls (70) sufficient for stability and gives positivity as the reason for γ. It does not state that (70) keeps the depth
  positive. So we do not say or hint that the paper is wrong. We state only a fact about the rule: (70) by itself does not keep the depth positive on wet data.

**Negative Roe middle depth, entropy fix.** We found no mention of a negative middle depth. The fix (25), p. 1066, cited to Harten and Hyman, acts only if λ_i < 0 < λ_j and uses the
speed λ_i(λ_j − λ̃)/(λ_j − λ_i): the split of section 7, neither of our two variants. It acts at the edge data of section 7, so there (73) in the paper's own scheme has another value.

**Works it cites on time steps or positive depth, not looked at by us** (its numbers): [19] Brufau, García-Navarro, Vázquez-Cendón, Int. J. Numer. Meth. Fluids 45 (2004) 1047–1082 (wetting/drying);
[20] Vázquez-Cendón, J. Comput. Phys. 148 (1999) 497–526 (stability with source terms); [18], [23] and [31], listed in sections 8, 11 and 9. [31] is its source for (51), (55) and the stability of (57).
*Update 2026-12-28: [31] is read, section 13.*

## 13. Added 2026-12-28: Murillo, García-Navarro, Brufau, Burguete (2006), "Extension of an explicit finite volume method to large time steps (CFL>1): application to shallow water flows", Int. J. Numer. Meth. Fluids 50, 63–102, doi 10.1002/fld.1036

**What was read.** The published PDF, all pages, on the page images. This is [9] of section 9 and [31] of section 12. It extends the first-order
upwind scheme with Roe's linearisation to steps above CFL 1, following an idea of LeVeque (its [7], [8]): each wave of an interface is spread over
up to |μ| + 1 cells, μ = int(ν) (p. 66).

**Result.** It states none of our four limits, and no CFL number for positive depth. We found no statement on positive depth, on a maximum principle
or on the sharpness of a limit. We claim no error in the paper.

| Our statement | In the paper |
|---|---|
| 1. one step from wet data, exact limit 0.885433 | not stated |
| 2. no CFL limit protects every whole run | not stated |
| 3. two Harten-Hyman fixes, whole-run limits 2/3 and about 0.88856 | not stated; an entropy fix is mentioned, with no CFL number |
| 4. HLL with Einfeldt speeds, positive up to 1 | not treated |

**The time-step passages.**
- *Scalar equation, 1D:* Δt = CFL·Δt_max, Δt_max = min Δx/|λ̃_{i+1/2}| (7), p. 65, called a stability condition. p. 66: at CFL ≤ 1 "the basic scheme is
  recovered", and the coefficients in (8) and (9) "are all smaller or equal to 1 hence ensuring that the solution will not be amplified". This is said
  wave by wave; no theorem and no proof follows.
- *Irregular 1D meshes:* (17), p. 68, uses the cell sizes next to the interface and "does not ensure the stability required" at larger steps. (18)–(19),
  p. 69, replace it with the least value over the cells the wave reaches.
- *2D, scalar:* Δt_max = min_k A_min,k/(|λn|_k l_k), A_min,k = min{A_i, A_k}, CFL ≤ 1 (43), p. 78, the "classical CFL condition". For larger steps A_min,k is the
  least area over all cells of the stencil (59), p. 82.
- *Triangles, scalar:* the distribution coefficients are bounded by (60), and by the stricter (61) where (60) is not enough against oscillations, p. 82. If
  (61) is violated for a target CFL, the CFL is reduced.
- *2D systems:* (71), p. 84, is the same step with all eigenvalues. (72) and (73), pp. 84–85, are the bounds for each wave; the step is reduced
  if one is violated. No proof is given. p. 89: at CFL > 3, (72) "is not strong enough to guarantee stability".

**Entropy fix, positive depth.** p. 72: the scheme "requires some kind of correction called entropy fix" near sonic points, applied once per interface before
the signals are distributed. No formula and no step limit goes with it. We found no discussion of wetting and drying; the flooding and drying paper [2] is
only cited. The dam breaks have water downstream.

**Tests.** 1D dam break, 5 m to 1 m, p. 73: differences are negligible for CFL < 5 and the computation fails when the CFL number goes over 8. This is about that
test only: a steady flow is shown at CFL 9 (p. 77). The 2D tests go up to a CFL number of about 4.

**Our remark, not theirs.** With Roe speeds of all waves, (7) is the same kind of condition as (101) of section 9. On section 7's row (depths 1, 1, 1,
velocities −1, 5/2, −1, g = 1) that condition allows Δt/Δx = 4/7, and the middle depth of unmodified Roe becomes −1/2 (`roe_murillo2009_check.py`). A wave speed
passes through zero at a face of that row, where the paper asks for an entropy fix, so this is not a statement about the paper's own scheme.

**Works it cites on time steps or positive depth, not looked at by us** (its numbers): [7] LeVeque, report NA-81-13, 1981; [8] LeVeque, SIAM J. Numer. Anal. 33,
1051–1073 (the list prints 1985), both on large time steps; [2] Brufau et al. 2002, already listed in section 8.
