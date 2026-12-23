# Does an earlier paper already give our Roe depth bound? Five sources checked

**Answer: not found in these five.** None states a CFL number for positive depth with the unmodified Roe scheme, and
none directly implies ours. The closest is a partial case at λS ≤ 1/2, which we derived from Bouchut's book (section 2).
None contradicts our result, but one sentence reads as if it did:

> "This implies that an approximate Riemann solver leads to a positively conservative scheme if and only if all the
> states generated are physically real." (Einfeldt, Munz, Roe and Sjögreen 1991, p. 274; repeated in Batten et al.
> 1997, p. 1564)

Read literally for one step at a fixed CFL number and carried over to depth in shallow water, the "only if" would clash with our bound:
wet pairs can have a negative Roe middle depth. Section 1 explains why we see no conflict, and Gallice 2003
(pp. 695, 700) says outright that positive intermediate states are not necessary.

Limits: this is a check of five sources, not a literature search. Einfeldt et al. was read in full. Gallice was read
except for the MHD algebra, which was skimmed. The other three were read in part, as listed below. Formulas quoted here were
checked on the page images.

**Our result**, as defined in `ROE_BOUND.md`: 1D shallow water, Roe's scheme without entropy fix, first order, one
step, three cells, positive depths, both pairs wet (v_R − v_L < 2(√(g·h_L) + √(g·h_R))), real arithmetic. State CFL is λS with
S = max(|v| + √(g·h)) over the three cells. The new middle depth is positive for λS ≤ 0.8325, and an exact state
fails at λS = 0.885706. Both are proved in Lean (`../roe-lean/RESULTS.md`; 0.8325 = 333/400). The number 0.8325 is not
sharp. The exact state limit, about 0.885433, is a limit we proved by hand on 18 Dec, now in Lean
(`../roe-limit-lean/RESULTS.md`): it is the one real root of 864c³ − 1161c² + 738c − 343, it is itself safe, and every
larger c has a failing case. The program did not find it: its number stays 0.8325. We claim no novelty for any of these.
The prior-art question stays open until the Murillo papers are read (section 4 in full, and the two at the end of section 6).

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
> one step on wet shallow water data. We found no earlier statement of such a bound in the sources listed.

Note, 2026-12-23: the wording now quotes Bouchut. It used to say "in that framework", a qualifier the book does not give.

Do not write: "first" or "new"; that we refute the 1991 paper; that Roe's scheme is positivity preserving at CFL 0.8325
(one step and wet pairs only); that 0.8325 is sharp, or that the program found the exact limit.

Sources to read before a stronger statement, all cited in the papers above and not checked by us:
- B. Dubroca, "Positively conservative schemes for Gas Dynamics", C. R. Acad. Sci. Paris 329 (1999), 827–832. Gallice (p. 674)
  cites it for positive Roe schemes; it appears to use a different Roe matrix.
- Murillo et al. 2008, "Time step restrictions…", Int. J. Numer. Meth. Fluids 56, 661–686, and Murillo et al. 2009,
  J. Comput. Phys. 228, 5539. Of the works we saw cited, these are the likeliest to hold a time-step condition for Roe's scheme in shallow water.

No change to `ROE_BOUND.md` is needed. It could cite this file and add the example in section 1, item 1.
