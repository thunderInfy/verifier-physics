# Design: implicit / IMEX time-stepping layer

Status: design only. No checker code exists yet. Build after stage B reports, and only after the known-answer ladder
(see "Soundness plan") is committed as a preregistration entry in benchmark/prereg/.

Status update (2026-12-10): stage 1 is built. The checker is physverify/irk.py (with irk_imex.py and irk_recheck.py);
the known-answer ladder was preregistered in benchmark/prereg/20261209T084957Z-prereg-imex-s1-ladder.md (erratum:
benchmark/prereg/20261209T102918Z-erratum-imex-s1-ladder.md). Results: benchmark/imex_s1/RESULTS.md (run 1: 1 miss in
129 claims, ARS443 IMEX order 4) and benchmark/imex_s1/RESULTS_run2.md (run 2: 0 misses in 129 claims, after the
checker was capped at IMEX order 3). Run 2 is a second run after a fix, not a fresh blind test; run 1's miss stands.
Stages 2 and 3 have their own entries in benchmark/prereg/ (files named *imex-s2* and *imex-s3*); the stage-2 decision
is benchmark/prereg/20261209T105719Z-imex-stage2.md. Their reports are benchmark/imex_s2/REPORT_run1.md (with
benchmark/imex_s2/ERRATUM_run1_20261209.md) and benchmark/imex_s3/REPORT_s3.md; we do not summarise them here. The
text below is the design as written before stage 1 and is kept as history.

History: first sketch 2026-12-07 (team draft); numerics agreed 2026-12-07 15:29-15:30; stage 1 decisions 2026-12-09
(section "Decisions of 2026-12-09" below; where they narrow the sketch, they win).

## Why

89 of the 152 out-of-domain stage A claims (imex_implicit_part 66, implicit 23) are of this type. This is the next
layer: it turns the largest refusal bucket into checkable claims.

## Claim kinds (what the layer can certify), smallest first

1. ORDER of an implicit (DIRK / SDIRK / fully implicit) Butcher tableau. Same rooted-tree conditions as
   physverify/rk_box.py; the only change is lifting the "on/above diagonal must be zero" restriction. Box semantics,
   witness search and Krawczyk carry over unchanged. Cheapest win; reuses verified code.
2. A-STABILITY. R(z) = P(z)/Q(z) = det(I - zA + z 1 b^T) / det(I - zA), exact polynomials from an exact tableau.
   A-stable iff (i) Q has no zeros in Re z <= 0 (Routh-Hurwitz on Q(-z), exact), and (ii)
   E(y) = |Q(iy)|^2 - |P(iy)|^2 >= 0 for all real y (an even polynomial in y; certified by an exact Sturm count in
   t = y^2, or by root isolation). Both decisions are exact over Q (or over Q[x]/(m), decision 1): no floats.
   Box input (printed decimals): REFUTED needs an enclosure showing failure over the whole box; VERIFIED needs a
   witness in the box (as rk_box). A-stability is NOT robust at the boundary (E with a high-order zero at 0, or
   E identically 0 as for Gauss methods, is the generic case for Gauss / Radau), so decide on the witness tableau
   and say so.
3. L-STABILITY. A-stable and R(infinity) = 0, i.e. deg P < deg Q. Stiffly accurate methods (last row of A = b) with
   invertible A have R(infinity) = 0; stiff accuracy alone is not enough (the trapezoid rule is stiffly accurate,
   A is singular, and R(infinity) = -1). Exact.
4. IMEX (additive RK) ORDER. A pair (A_E, b_E) explicit + (A_I, b_I) implicit. Conditions = bicoloured rooted trees
   (the N-tree / P-series form for partitioned and additive methods): order 1: 2 trees, order 2: 4, order 3: 14
   (coupling conditions included). Start at p <= 3, which covers the ARS / ARK2 / ARK3 families in the claim
   population. If b_E != b_I, conditions per colouring. Also check c_E = c_I when a claim says "same abscissae".
5. PARAMETRISED FAMILIES (PERK-type; team note 2026-12-07). Coefficients come from a per-problem optimisation
   against a spectrum, so a claim "order p" is about the parametrisation, not one sample. Certify that every order
   condition reduces to 0 IDENTICALLY as a polynomial in the free parameters (exact symbolic expansion, possibly
   modulo the family's stated constraints). One sampled set passing is evidence only, never the verdict. If a
   condition holds only on a constraint variety, state the constraint in the certificate.
   Deferred to stage 3 (decision 6): out of stages 1 and 2.

## Not in this layer (stay out of domain, say so)

- Multistep / BDF (4 claims): different theory (root condition, Dahlquist); a later layer.
- Rosenbrock / W-methods: order conditions involve the Jacobian approximation; later.
- Solver-tolerance claims ("converges in Newton"): not a property of the tableau. Never certify.
- Compiled / parametrised families: as now, a separate adapter problem.

Each is refused with a reason code (decision 6).

## Soundness plan (before any run on the 89)

- Known-answer set from textbook exact tableaux: backward Euler, implicit midpoint, Crank-Nicolson (A- not L-stable),
  Gauss 2/3-stage (A-stable, not L), Radau IIA (L-stable), SDIRK2 with gamma = 1 - 1/sqrt 2 (L-stable; irrational, so
  the algebraic-number handling is a real test), the 3-stage L-stable SDIRK (gamma a root of a cubic), ARS(2,2,2),
  ARS(4,4,3).
- Mutants: perturb one entry; the verdict must flip, and for the right reason (decision 4). Crank-Nicolson claimed
  L-stable -> REFUTED with certificate R(infinity) = -1.
- False-accept set first, as for s13 (decision 5).
- A preregistration line before the run on the stage A claims, same discipline as rounds 1-5.

## Numerics (agreed 2026-12-07 15:29-15:30)

- Exact constants: real algebraic numbers (minimal polynomial in Z[x] + rational isolating interval), arithmetic in
  Q[x]/(m), sign by Sturm refinement. The sketch had a tower / primitive element with degree cap ~8; stage 1
  narrows this (decision 1). Q(sqrt d) alone is too small: the 3-stage L-stable SDIRK gamma is a root of
  6g^3 - 18g^2 + 9g - 1.
- Float literals -> guess m (PSLQ/LLL, small height), check the literal is within 1 ulp of the isolated root; the
  certificate states "literal read as root of m in I" as an ASSUMPTION. No small polynomial -> "consistent to
  tolerance", labelled as such.
- Parametrised families: Groebner normal form zero modulo the stated constraints = certificate; degree cap ->
  UNKNOWN (stage 3).
- Narrowing on Krawczyk (agreed 2026-12-07 15:29): Krawczyk cannot show an expression IS 0; but under our box
  semantics (rk_box, 2026-12-02) it certifies EXISTENCE of an exact tableau inside the printed box satisfying the
  conditions, which is a proven verdict with no identification assumption. So there are two certified readings,
  reported separately:
  (a) box-existence (Krawczyk / witness, no assumption),
  (b) identified-constant (algebraic, with the stated assumption).
- LIMITS (agreed 2026-12-07):
  (i) Krawczyk needs square regular system: underdetermined -> pin extra coefficients at printed values (exact
      rationals), solve the rest; overdetermined or singular Jacobian -> box-existence UNKNOWN, never pass.
  (ii) All equalities claimed for one tableau (order conds + R(inf)=0 + stiff-accuracy rows) in ONE system;
      separate boxes may prove them for different tableaux.
  (iii) A-stability under (a): E(y) vanishes to order ~2p+2 at y=0, enclosure straddles 0 -> expect (a) UNKNOWN,
      (b) certifies. Report the asymmetry, don't fight it.

## Decisions of 2026-12-09 (stage 1)

1. MODULE AND ARITHMETIC. The checker is physverify/irk.py. physverify/rk_box.py, physverify/rk_round2.py and
   physverify/stepmap/ stay unchanged; irk.py imports from them and never copies them. No new dependency (no
   sympy): exact arithmetic in Q[x]/(m(x)) with m irreducible over Q and a rational isolating interval for the real
   root. Stage 1 accepts deg m <= 4, with irreducibility checked (no rational root; for deg 4 also no factorisation
   into two rational quadratics). Higher degree -> UNKNOWN with the reason, never a pass. The sketch's tower up to
   degree ~8 is deferred.
2. CERTIFICATES IN THE OUTPUT. A stability verdict carries its certificate: the Routh-Hurwitz array for the poles,
   the Sturm count and the E(y) polynomial for the imaginary axis, deg P against deg Q (and the value R(infinity)
   when the degrees are equal) for L-stability. A pole on the imaginary axis is a failure: the poles must lie
   strictly in Re z > 0. For an IMEX pair, a stability claim is about the implicit table only, unless the claim says
   otherwise.
3. IMEX CHECKS. c_E = c_I is checked when a claim asserts the same abscissae. The bicoloured-tree enumerator is
   checked two ways: against the literature count table (rooted trees with vertices of 2 colours, by order
   2, 4, 14, 52: OEIS A038055 = 2 x OEIS A000151; the same count as the bicoloured trees of partitioned and
   additive Runge-Kutta theory, Hairer, Norsett and Wanner, Solving ODEs I, Section II.15), and by
   self-consistency: with A_E = A_I and
   b_E = b_I the conditions must collapse to exactly those of rk_box.trees.
4. LADDER PREREGISTRATION. Each seeded-wrong table carries its expected verdict AND the condition that must fail
   (an order-k tree, pole, axis, R(infinity)). A mutant REFUTED for the wrong reason counts as a miss.
5. RUN ORDER. Negatives and mutants first, positives after (false accepts are looked for first).
6. OUT OF SCOPE, refused with a reason code: BDF / multistep, Rosenbrock / W-methods, solver-tolerance claims,
   parametrised families (claim kind 5 is stage 3, Groebner; out of stages 1 and 2).
7. STAGE 2 (decimal / computed inputs). The two readings, (a) box-existence and (b) identified-constant, are reported
   separately; the LIMITS (i)-(iii) above apply verbatim.

## Open questions

- Irrational entries (sqrt 2 in SDIRK2): exact algebraic numbers vs box only. The 2026-12-07 lean was that witness
  search over a box fails here (no rational witness satisfies the order conditions exactly), so Q(sqrt d)
  arithmetic or Krawczyk is needed. ANSWERED by decision 1: exact arithmetic in Q[x]/(m), deg m <= 4, in stage 1;
  Krawczyk stays the box-existence reading of stage 2.
- Lean: A-stability as a Lean statement is feasible (a polynomial inequality); worth it only after the Python layer
  is sound.

## Stage 2: E low-coefficient lemma (tests)

2026-12-09. Status: tested on the stage-1 positives and one generic 2-stage case; proved for every s in the section
"Stage 2: E low-coefficient lemma (proof)" below (these tests stay as regression).

- STATEMENT. Let (A, b) be an exact table of order p, P = det(I - zA + z 1 b^T), Q = det(I - zA) and
  E(y) = |Q(iy)|^2 - |P(iy)|^2. Then the coefficients of y^j in E are 0 for every j <= p. Our derivation:
  P = Q e^z + O(z^(p+1)) and |e^(iy)| = 1, so E = O(y^(p+1)).
- USE IN STAGE 2. Krawczyk certifies a unique exact table x* in a box that satisfies the order conditions up to p.
  At x* the coefficients of y^0..y^p are dropped and the remainder E'(y) is enclosed over the whole box. The claim
  is about x*, the unique order-p table in the box. It is never about the printed decimal table, which in general
  does not have order p, so its own low coefficients are not 0.
- TESTS (tests/test_irk_e_vanishing.py; P, Q, E and the order residuals all come from physverify/irk.py):
  (a) every exact single-table order claim among the ladder's positives (tables parsed by
  benchmark/imex_s1/run_ladder.py from the entry; both tables of each IMEX pair, each with its own order): the
  coefficients of y^0..y^p are 0 for the unreduced and the reduced P, Q, and the first nonzero coefficient is
  recorded (y^(p+1) or y^(p+2), or E = 0 identically for IM, TR, G2, G3). No table failed.
  (b) backward Euler claimed order 2 (order REFUTED at [t]): E = y^2, so the y^2 coefficient is 1. Dropping the
  low coefficients on a table that does not have the order would be wrong.
  (c) the generic 2-stage fully implicit table, six symbols: the y^0, y^1 and y^3 coefficients are identically 0,
  and the y^2 coefficient 2 b.c - (b1 + b2)^2 equals -(b1 + b2 + 1) tau1 + 2 tau2 exactly (tau1 = b1 + b2 - 1,
  tau2 = b.c - 1/2), multipliers of degree 1, found by a linear solve over Q. So for p = 2 and p = 3 the lemma
  holds on the whole 2-stage order-p variety.
- NOT COVERED. s >= 3 symbolically; the y^4 coefficient of the 2-stage order-4 case; any proof for general s. The
  derivation above is the argument we rely on, and these tests check it on the cases listed and nowhere else.

## Stage 2: E low-coefficient lemma (proof)

2026-12-09. Status: proved (elementary), any number of stages s. A textbook statement is expected in Hairer-Wanner,
Solving ODEs II, ch. IV.3; that locator is unconfirmed (not checked against the book).

- CLAIM. (A, b) exact, real, of order p (every tree condition up to order p holds); P = det(I - zA + z 1 b^T),
  Q = det(I - zA), E(y) = |Q(iy)|^2 - |P(iy)|^2. Then the coefficients of y^0..y^p in E are 0.
- PROOF. (1) P and Q have real coefficients, so for real y the conjugate of Q(iy) is Q(-iy), and likewise for P:
  E(y) = Q(iy) Q(-iy) - P(iy) P(-iy). (2) Q(0) = 1, so Q is a unit in the formal power series ring Q[[z]] (and
  R = P/Q is analytic at 0): R(z) = P(z)/Q(z) is a legitimate formal series, and E = Q(iy) Q(-iy) (1 - R(iy) R(-iy))
  holds as an identity of formal series in y. (3) R(z) = 1 + z b^T (I - zA)^-1 1 = 1 + sum_{k>=0} (b^T A^k 1) z^(k+1),
  and b^T A^k 1 is the left side of the condition of the tall tree with k + 1 vertices (b^T 1 for k = 0, the tree t;
  b^T A^(k-1) c with c = A1 for k >= 1), whose gamma is (k + 1)!. Order p includes these conditions for k + 1 <= p, so R(z) = e^z + O(z^(p+1)). Only the tall trees are
  used, so this holds even when the stage order is lower than p. (4) R has real coefficients, so
  R(z) R(-z) = (e^z + O(z^(p+1))) (e^(-z) + O(z^(p+1))) = 1 + O(z^(p+1)); at z = iy, 1 - R(iy) R(-iy) = O(y^(p+1)).
  (5) Q(iy) Q(-iy) is a polynomial, so E = O(y^(p+1)) as a formal series; E is a polynomial, so its coefficients of
  y^0..y^p are 0. (E is even in y, so in t = y^2 every t^i with 2i <= p has coefficient 0.)
- SCOPE. The lemma is about x* only (order p exactly there); at other points of X the dropped coefficients are not 0,
  and we never enclose E over X: E'(x*) lies in the enclosure of E' over X x {fixed}.
- CONSEQUENCE FOR p >= 2s. deg_t E <= s <= p/2, so every coefficient is dropped and E == 0 at x*: a proved pass of
  the axis condition there (decision Q2 of the implicit-Krawczyk prereg entry,
  benchmark/prereg/20261209T112416Z-prereg-ikraw-ladder.md); the pole test is still required.
- TESTS. tests/test_irk_e_vanishing.py (section above) stays as regression; it checks instances of this statement
  with physverify/irk.py and is not the proof.
