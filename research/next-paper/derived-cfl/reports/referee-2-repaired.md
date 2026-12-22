1. **Yes for both time-step claims at exit 0, and for lower at 4 and conditionally at 6. No for upper at 5 or 6** under the stated requirement that all formulas be defined.  
2. **Yes for the supplied files.** I verified both bounds, including a separate exact replay of all 3,905 inner leaves.

## Scope and reading

I count both numerical flux entries on both faces and the physical flux entries in each cell among “the formulas”, as in the admissibility definition in argument.md lines 15–16.
Lines 36–38 suggest a narrower reading. If only the kept flux, speed and hypotheses need be defined, I find the upper proof sound at 5 and 6 too.
I interpret formulas by the program's real arithmetic conventions. Integer power zero is the constant 1, including at zero, and roots are principal.
When both hold, the stated inequalities bracket a **supremum**. A largest safe number need not exist. For example with speed 1 and flux hL·min(1,abs(vL)), h positive and v free, D ≤ h2 with equality attainable at v1=0, v2=1. Exactly the thresholds below 1 are safe.

## Audit of the general argument

Line numbers below refer to check_bound.py. These are mathematical and code-review conclusions assuming ordinary correct Python integer, Fraction, string, collection, JSON and regex operations.

**0. Reading and regularity (45–183, 207–249, 3087–3230). Correct lemma, incomplete description of validation.**
The object hook rejects repeated keys. check_form restricts the problem keys, state count, declarations, domain and array lengths.
Problem checks positivity of the kept state, distinct names via the L/R set, disjoint parameter names, the active expressions' names and strict hypotheses.
Substitution gives distinct (state,cell) keys, with 2,3 on R and 1,2 on L. The tokenizer converts literals directly to fractions.
Products and divisions associate left, powers right, unary minus binds outside a power, and half-integral exponents become integer powers of a root.
The JSON type restriction covers the problem and non-null proof sections except the required boolean x0. Null sections and unchecked top-level certificate metadata are allowed.
Unused flux entries get parsing and name checks via irregular, but even a top-level comparison can occur there. This is not full scalar schema validation.

On the parsed trees guarded visits divisions, negative powers and roots, including inside unused entries. positive is a sufficient structural induction on positive constants and declared variables under sum, product, quotient, integer power and root.
Thus a clean test gives continuity and definedness on the declared open domain. Strict comparisons of continuous functions preserve openness.
There is a literal header caveat about divisors inside constant exponents, demonstrated below. Such divisions are evaluated exactly and cannot have zero denominators.
The claim that unused formulas can only weaken a verdict overlooks admissibility of the upper witness.

**1. Strictness (1424–1430, 1501–1529). Correct.**
Write D=F23−F12, S=max of the three speeds and C1=proved_for. Inequality (1) is K2·max(S,0)/C1 − D ≥ 0. The lower proof establishes this via K2·T/C1 − D ≥ 0.
check_lower requires cells, nonnegative finite lower strictly below finite C1, or infinite C1, with infinite lower allowed only in the latter case. c1_pair returns the reciprocal as integers, using 0/1 for infinity.
For D ≤ 0 the update is at least K2 > 0. Otherwise (1) forces finite C1 and S > 0 and gives K2' ≥ K2(1−lower/C1) > 0. This includes lower zero. For infinite C1 only D ≤ 0 is possible.

**2. Auxiliary speed (186–204, 746–757). Correct.**
By induction maxlist represents ±e as a maximum. Addition takes all pairs, negation flips sign, positive abs and max and negated min take unions, and nonzero constant factors transfer their signs. Unexpanded terms remain signed singletons.
Each face gets both relevant speeds and the negated differences for its hypotheses. Positive T above all speed terms is exactly T > max(S,0) jointly. Continuity in T gives (1) even for nonpositive S.

**3. Splitting (1289–1315, 1433–1447). Correct.**
T is the last outer coordinate and cannot be a pivot. Slin reads that component of each current generator, including after splits. One integer form l and positive denominator d serve all trees of this outer leaf.
Write N/KD = F/K2 with KD positive on the applicable branch. With 1/C1 = a/b the polynomials before content removal are KD·l − dN and KD·(adT − bl) + bdN. Dividing by d·KD and bd·KD respectively leaves a sum T/C1 − D/K2. Gcd removal preserves signs. No continuity of l/d is needed.

**4. Chart (671–731, 1365–1383). Correct.**
The state map is (a^e, σa^k u) in kept-first order with e in {1,2} and integer k from 0 to 8. Parameters are c times a first or second power with c > 0, signed first powers for free parameters. Taking positive roots and dividing out positive factors gives a continuous inverse at fixed nonzero signs.
build_all enumerates the Cartesian products for shared signs, each face and its neighbour signs. Parameter keys, cell keys and the internal speed symbol cannot collide. Free zeros are deferred.

**5. Scaling (687–703, 801–818). Correct algebra, with a qualification to the argument.**
Pivots are distinct positive shared symbols. The rational weights restrict to the identity there and copy the central state weights to the neighbour.
wdeg and check_scaling test each root's polynomial first, assign half its degree, then test all constraints, N and KD and the degree difference when N is nonzero.
Multiplication of each coordinate i by ∏ p_j^(−w_ji) normalises both faces together. Each radicand scales by a positive factor, so its principal root scales with the assigned degree. Constraints retain their signs, KD stays positive, and both N/KD ratios scale like T.
Use these **case polynomials** at the new point. The original formulas need not still be defined there, e.g. a cancelled divisor hL−1 could vanish after normalisation. No re-evaluation is needed. Add before undoing the common factor. Scaling the individual split bounds back would be unjustified.

**6. Rational functions and cases (372–574, 621–660, 738–798). Correct, with details missing in the argument.**
On a path consistent with a defined point, denominators stay nonzero. add takes maximum factor multiplicities and supplies the missing factors, rmul adds multiplicities, inv splits signed content, unit symbol factors and a primitive factor. Powers iterate products and use inversion for negative exponents.
Coefficients here start as fractions and remain rational. pdiv cancels leading terms in lexicographic order, returning a quotient only at zero remainder. Its size cutoff cannot certify a false division.
There is also division modulo a root relation in cancel. A singleton denominator factor containing a root can only be a unit-coefficient single q, by inv and inheritance of factors. Thus index(1) finds its slot.
For N=A+qB with R dividing A, the quotient is q(A/R)+B since q²=R. Ordinary exact division cannot increase degree in any root, and A/R contains no q. This maintains degree at most one per root.
Coefficient signs give weak signs on nonnegative roots. For mixed signs choose according to the primitive part after content and monomial removal. Need reruns a deterministic prefix with both choices, so previously used root indices still mean the same things along that path.
At zero of the removed monomial the original test may tie even when only **one** primitive inequality holds. The assertion that both branches hold then is too strong. Following the primitive sign still gives a valid tie choice.
Odd denominator factors supply their signs, giving KD > 0 on the chosen path. A strict necessary numerator cannot have a vanishing monomial factor at that point. Decision keys are already reduced and primitive, so strip removes no further variable from a weak choice.
A zero polynomial divisor cannot occur on the consistent path of a defined point. The ZeroDenominator handler discards just such zero-divisor branches. Coverage of admissible points suffices.

**7. Roots (467–491, 575–619, 1017–1151). Correct.**
Multiplying the numerator by odd denominator factors makes the new radicand equal to the old one times the square of the product of ceiling half-powers. The sign adjustment implements the absolute value in the denominator.
The content sign stays inside the radicand, square integers and even monomial powers come out with positive factors. Residual radical dependence in a new radicand is refused, though syntactically nested roots can simplify away.
red repeatedly replaces pairs of the same root by radical-free R, decreasing total root degree. rad_bounds constructs nonnegative coefficients, uses integer square roots for constants, and checks both squared comparisons coefficientwise with the dyadic scale. Resetting a failed lower estimate to zero is valid where R ≥ 0.
corner_polys multiplies by the selected bound numerator for present bits and shifts for absent bits, giving a common positive scale. Successive affine interpolation proves the corner test even for dependent roots or coincident endpoints.

**8. Cones (827–1008, 1154–1195, 1403–1421). Correct.**
densify merges terms after setting pivots to one, rounds radicand degrees up to even, and pads with x0 as needed or rejects without it. Root masks are valid by step 6. Radicands stay integral and unscaled, constraints get positive denominator clearing, and N,KD share one LCM with total degrees D,D−1.
monos enumerates exponent compositions, with linear terms in generator order. Dense products add exponents. For replacement of j, substitute y_i=z_i+r z_j/g, y_j=s z_j/g where g is the ray gcd.
For target exponents u,v the source u+k,v−k contributes binomial(u+k,k) r^k s^(v−k)/g^v, exactly split_table and transform. tr_scaled may clear a common power of g and remove common content across all masks of P.
Positive split weights preserve independence and the two children cover by comparing y_i/r and y_j/s. Outer indices are restricted to shared rays. Inner changes transform the already chosen P along with the constraints and radicands.

**9. Leaves (1198–1286, 1318–1358, 1390–1400, 1433–1529). Correct.**
Both preorder walks check stack exhaustion in both directions. Orthant and tree counts are checked. Every queued proof runs and any failed job defeats acceptance. Dropping a known nonnegative constraint from use is safe.
For p all corners pass. For an integer, status requires nonpositive coefficients with a negative one at **every** corner, including the single root-free case. This gives strict negativity in positive local coordinates.
For m, verify_mult checks positive integer denominator, constraint and mask indices, available degrees and coefficient positions. Repeated constraint or mask entries fail, repeated positions within a mask add consistently.
qmul replaces intersecting bits by local radicands and keeps the XOR. The assigned multiplier degree makes each product have total degree D, hence equal array lengths per mask in the subtractions. Multiplier and residual corner tests prove den·P ≥ 0 on the constraints.
For an outer drop, outer_only restricts to necessary root-free constraints involving no neighbour coordinates. excluded_by requires negativity inside. walk_outer demands the indicated reason in the first case and some such reason in every remaining case.

**10. Limits (argument lines 268–312). Correct.**
On each nonzero sign orthant the chart followed by retaining pivots and normalising the rest is a homeomorphism. The inverse restores each coordinate by the opposite powers of the retained pivots.
Forgetting pivots and unused neighbour coordinates is open, also on the open set of interior data with strict T slack. Each facet is in a proper linear hyperplane by independence. Restriction to x0=1 cannot make its equation identically zero because that slice spans the space.
Continuous open maps pull these closed sets of empty interior back to relatively closed sets of empty interior. Avoid free zeros first, then finitely many such sets for both faces simultaneously within each orthant.
Coverage gives a common outer interior and the required inner interiors there. An outer drop is impossible for a consistent case. Add and undo scaling before taking limits in the original continuous expression.
This proves the bound on interior data. Under (R), approximation from the interior preserves fixed strict T slack eventually by relative continuity, including at zero radicands. Then take the T limit. No density of an individual sign case is required.

**Upper and verdicts (259–362, 3216–3265, 3376–3403). Interval arithmetic correct, admissibility inference wrong in general.**
isq floors the scaled root and increments an inexact upper endpoint. ieval uses endpoint extrema, includes zero for positive even powers crossing zero, excludes zero divisors and negative radicands, and rounds by floor and ceiling. Each precision attempt has fresh memoisation.
The signs of declared variables, positive λ, strict pair comparisons, all three upper speed endpoints and the lower F23 minus upper F12 endpoint are checked in the safe directions.
But check_upper never evaluates physical flux or the other numerical entry. A clean irregular test covers them at 0. At 5 the regularity findings can go unreported, and at 6 a warning does not ensure definedness at the witness. Evaluate those entries at the witness too, or restrict the claim explicitly.
The exit priority and finite lower < upper check match the verdict table. Code 5 with neither number proves nothing. Code 6 requires (R) only for lower.

## Supplied problem and independent checks

Running `python3 check_bound.py check problem.json certificate.json` returned 0 and printed
```
lower = 333/400   certified (3905 leaf cells)
upper = 442853/500000   certified by the failing case
upper - lower = 26603/500000
CHECK PASSED
```
Beyond the general reasoning above, I checked the following facts directly. No extra physical assumption, flux consistency, speed estimate from a different scheme or untested (R) is needed.

* The kept entry is h. For h,g > 0 all roots of h, gh and g(hL+hR)/2 are positive. Divisors are positive constants, depths, positive roots, sums of such roots or twice a root, also in both unused entries. The pair tests are strict continuous inequalities. Thus the full admissible set is open.
* Write b=√g, a_i=√h_i, v_i=m_i/h_i. The chart uses signed velocities via their magnitudes. Divide depths by h2, velocities and T by b·a2 and set g=1. The weighted mean velocity and wave speed both divide by b·a2, so the kept flux divides by h2·b·a2. The pair slack and speeds scale like T.
  These coordinates retain arbitrary positive neighbour depth roots, velocity magnitudes and T after normalisation. Restoring b,a2 reverses the map. Thus step 10 applies with two neighbour projections and shared coordinates (1,|v2 normalised|,T normalised), including by limits when momenta vanish.
* I wrote and ran a separate sparse integer replay using only the certificate and hand-derived formulas, without importing check_bound. In homogeneous coordinates let x=x0, a be the neighbour depth root, u,v the signed central and neighbour velocities, t the auxiliary speed, Q²=2(x²+a²), H=(x+a)Q, W=2(xu+av), ε=+1 on R and −1 on L.
  The constraints are t−x±u, t−a±v, 2(x+a)+ε(u−v), and the sign tests H±W. At x=1 the mean is W/[2(x+a)] and the wave speed Q/2.
  For W ≥ H the flux is left momentum, for W ≤ −H right momentum. In between, expanding the first min term gives F/K2 with denominator 2x²H and numerator
  H(x²u+a²v) + ε[(x+a)(x⁴−a⁴)+xaW(u−v)]. This uses mean·(a²−x²)−(a²v−x²u)=xa(u−v).
  Same velocity signs need two branches. For opposite signs the replay used all four sign combinations of H−W and H+W, including the impossible case where both are nonpositive. I replayed both shared signs, 12 trees per ordinary outer leaf, expanding source monomials by the binomial theorem, recomputing Q² from rays and checking squared bounds, multiplier residuals and exclusions.
  Counts were 12 ordinary outer leaves, 6 drops, 919 p, 2,070 integer and 916 m inner leaves. These counts come from the independent replay. C1=832563/1000000 gives lower/C1=92500/92507 < 1.
* I independently enclosed the upper witness with rational intervals. It has g=1, λ=46874986769/300000000000 and (h,m) equal to (68197/25000,−173149/100000), (1,116713/25000), (160661/5000000000,−30357/200000000).
  For √h1, √h2, √h3 and the two face wave speeds in order, the floors after multiplying by 10²⁰ are
  165162949840453019198, 100000000000000000000, 566852714556435726, 136526187964067904681, 70711814154354716286.
  Squaring brackets each root between that integer and its successor in these units. Substitution by interval operations gives pair slacks greater than 0.000000665 and 11 respectively. λs1 < 0.358, λs3 < 0.739 and upper−λs2 = 4703/7500000000000000.
  Both right-face waves are positive, F23=116713/25000, and −1.73148811841075 ≤ F12 ≤ −1.73148811841074. Hence h2' < −0.0000009862. All terminating decimals here are rational bounds.

## Reproduced counterexample for the unconditional upper verdicts

Problem and certificate, respectively
```json
{"state":["h","v"],"domain":{"h":"positive","v":"positive"},"keep_positive":"h",
 "flux":["h","0"],"numerical_flux":["hL","sqrt(hL-hR)"],"speed":"1"}
```
```json
{"lower":{"value":"1/2","proved_for":1,
 "chart":{"state_power":1,"shear":0,"param":{},"normalised":[],"weights":[],"x0":true},
 "outer":[[{"phi":[1,0,0,0],"den":1,"trees":[["p"],[["m",1,[[0,[[0,[[1,1]]]]]]]]]}]]},
 "upper":{"value":2,"lam":2,"states":[{"h":1,"v":1},{"h":2,"v":1},{"h":1,"v":1}]}}
```
Exit 6
```
lower = 1/2   proved only under the condition below (2 leaf cells)
upper = 2   certified by the failing case
upper - lower = 3/2
conditional: domain regularity not shown
  condition for the lower number: every admissible point is a limit of interior points of the
  admissible set, and at admissible data these are nonzero (divisor) or nonnegative (radicand):
  radicand in numerical_flux: (hL + (-hR))
```
Same problem, second certificate
```json
{"upper":{"value":2,"lam":2,"states":[{"h":1,"v":1},{"h":2,"v":1},{"h":1,"v":1}]}}
```
Exit 5
```
lower: null (None)
upper = 2   certified by the failing case
CHECK INCOMPLETE: no lower number; only the upper number is certified
```
The proposed witness gives 2−2(2−1)=0 but requires √(−1) on face 12. Every admissible triple has h1 ≥ h2 ≥ h3 > 0, hence D=h2−h1 ≤ 0 and h2' ≥ h2 > 0 for every λ > 0. This disproves the upper claim for every finite upper value. Even (R) holds by perturbing h1,h2 upwards by 2δ,δ with δ decreasing to zero.

**Header only.** With the exit-6 example’s certificate and this problem
```json
{"state":["h","v"],"domain":{"h":"positive","v":"positive"},"keep_positive":"h",
 "flux":["h","0"],"numerical_flux":["hL^((-1)/(-1))","0"],"speed":"1"}
```
I obtained exit 0
```
lower = 1/2   certified (2 leaf cells)
upper = 2   certified by the failing case
upper - lower = 3/2
CHECK PASSED
```
The source divisor −1 is negative. epow/constval fold the exponent to 1 before guarded sees it. The header's positivity statement holds for the resulting expression tree. Both time-step claims are true here.

## Limits of review

I read the stated checking path and argument. I did not audit speed_positive (unused here), search or self-tests (1532–3080 and 3268–3375). I did not audit Python internals, hardware or resource exhaustion, or formally verify the scripts. I found no false time-step certificate at exit 0 and no false certified lower result.
