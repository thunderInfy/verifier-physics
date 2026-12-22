1. **General verdict — no.** I reproduced false finite lower bounds even with everywhere-defined formulas and strictly positive speed.  
2. **Supplied pair — yes.** The replay and the extra checks below prove strict safety through `333/400` and failure by `442853/500000`.

I ran `python3 derive_bound.py check problem.json certificate.json`. It returned 0, printed both fractions, counted 3905 leaf cells and reported `CHECK PASSED`. Passing this test alone would be insufficient. Below, line numbers refer to `derive_bound.py`. Write \(D=F_{23}-F_{12}\), \(S=\max_i s_i\), and use \(T\) for the checker's auxiliary speed variable.

## Audit of the general argument

**Input (29–236) — correct for the parsed model, incomplete as validation.**
The recursive descent reads exact rational literals in expression strings, handles unary signs and right-associative powers, and converts half-integral powers via the principal square root. It checks names, requires the kept component positive and hypotheses of form \(a<b\), and substitutes the correct cells into each face and speed.
Only the kept numerical flux, speed and hypotheses enter the claim. The physical `flux` and other flux entries are ignored. Domain tags are interpreted for declared names, with `parameters` overriding `domain` on overlap. No guarantee extends to ignored restrictions or undefined formulas. I interpret certificate numbers as the values read by `Fr` (a JSON float has already passed through binary rounding). Use strings for exact fractions.

**1. Strictness (1408–15, 1474–92) — correct.**
For finite \(C_1\), \(K_2 S\ge C_1D\) and \(D>0\) give \(S>0\) and \(K'_2\ge K_2(1-\mathrm{lower}/C_1)>0\). For \(D\le0\) the update cannot decrease \(K_2\). The checks enforce \(0\le\mathrm{lower}<C_1\) in the finite cell proof. Zero works too. Reciprocal zero for infinite \(C_1\) targets \(D\le0\).

**2. Auxiliary speed (170–188, 736–741) — correct expansion, minor qualification.**
`maxlist` distributes signed sums by Cartesian products, unions the appropriate extrema, flips signs for negative constants and leaves unexpanded expressions intact. If the list for \(a-b\) is \((f_i)\), then \(a<b\) means every \(-f_i>0\). The checker uses their weak relaxations.
The cone restricts \(T\ge0\). Prove the result for \(T>\max(S,0)\) and decrease to that maximum. For nonpositive \(S\) this gives \(D\le0\), sufficient for safety even though step 1's inequality with negative \(S\) need not follow.

**3. Decoupling (1273–1300, 1417–31) — correct at proof leaves.**
The two halves sum to \(K_2 T/C_1-D\), step 1's expression divided by \(C_1\) in the finite case. The outer generator coordinates are common, the last outer axis is \(T\), and `Slin` pulls it back from the columns. One integer vector and positive denominator give the same \(\phi\) on both sides. `make_P` uses the right signs, reciprocal and positive clearing factors. No continuity of \(\phi\) across leaves is required.

**4. Chart (655–715, 1349–67) — correct with a scope qualification.**
The kept state is \(a^e\), the other \(\pm a^k u\), and parameters are positive multiples of signed first powers or positive first/second powers as appropriate. Invert with a positive root and division by a positive factor. `build_all` takes every free shared sign and both sides with every free neighbor sign. Only the first non-kept component is populated. The code does not explicitly require two components. Evaluating an extra component generally raises a missing-key error. Unused ones can be assigned independently.

**5. Scaling (671–687, 785–802) — valid principle, unsound implementation.**
The unit submatrix, positive shared indices and identical center/neighbor weights are checked. With exact homogeneity, use inverse pivot values as scale factors on the entire triple. Each constraint preserves sign, roots take half weights and on each face \(N/KD=F/K_2\) scales like \(T\). Here \(KD\) denotes the code's sign-adjusted product of \(K_2\) with the flux denominator. Apply the split after normalization and undo scaling on the sum. The paper's assertion for an unchanged arbitrary \(\phi\) needs this correction or a corresponding rescaling of \(\phi\).
For a constant radicand, both empty sums in `wdeg` give integer zero. Line 797 divides by 2 to get **float** `0.0`. Adding its contribution can round a rational degree, defeating the equality test (example C). Use `Fr(ds.pop(), 2)` and require integer chart exponents.

**6. Rational algebra and sign enumeration (356–644, 722–782) — correct on generic defined data, incomplete coverage argument.**
Sparse addition and multiplication, common factor denominators, signed content removal and exact lexicographic division preserve the rational function wherever its original divisors are nonzero. In `cancel`, a single radical factor permits \((N_0+qN_1)/q=q(N_0/R)+N_1\) when divisible and \(q^2=R\). Inversion factors out content and monomial, and odd denominator powers determine the sign. The same sign multiplies \(N\) and \(K_2\) times the denominator.
`Need` restarts with both signs of a primitive key, retaining the path inequalities. Choose signs of those keys themselves. A zero common factor can cause a tie in min/max/abs, where either selection works. One-sign coefficients give weak signs. `strip` can divide out vanishing factors, but a **strict** speed slack or hypothesis has nonzero cleared numerator, and a primitive sign key is already stripped. This does not justify arbitrary weak boundary constraints.
A zero polynomial divisor drops a path, valid for matching data with defined formulas. Limits on cases and unsupported operations reject. Trees per case are required only at ordinary proof leaves (see 9).

**7. Roots (451–475, 559–603, 1001–1111) — correct conditional on real residual roots.**
For denominator \(B=\prod f^e\), multiply the radicand numerator by the odd factors and divide the new square root by \(|\prod f^{\lceil e/2\rceil}|\). The sign logic implements that absolute value. Extract rational and monomial squares on positive coordinates. Some monomial roots remain. Stored radicands contain no radicals, and repeated reduction by \(q_i^2=R_i\) gives multi-affine forms.
`rad_bounds` uses integer square roots for constants. Otherwise nonnegative dyadic candidates are checked by squaring with exact convolution. Contrary to the text, a failed lower comparison resets the lower bound to zero, valid wherever \(R\ge0\) even for mixed coefficients. A failed upper comparison rejects. `corner_polys` uses all occurring masks and a common power of two. Multi-affine interpolation works even for coincident bounds or dependent roots.
Extraction at a zero coordinate can leave a negative residual radicand despite a real original root. Density needs separate justification (example D).

**8. Homogenization and cones (811–994, 1138–79, 1387–1405) — correct.**
`densify` sets pivots to one, collects terms, assigns half the padded even degree of each radicand to its root, and pads to common degree within each constraint and to degrees \(d,d-1\) for \(N,KD\) with a shared positive denominator clearing. Without \(x_0\), required padding rejects. The slice \(x_0=1\) suffices.
For new ray \((r v_i+s v_j)/g\), compare old coordinates \(y_i/r,y_j/s\) to pick a child with nonnegative coordinates. Both bases remain invertible. The binomial table substitutes \(y_i\gets y_i+r y_j/g,\ y_j\gets s y_j/g\), dividing exactly by \(g\) to the target \(j\)-power. `tr_scaled` may multiply all of \(P\) by a common positive factor. The dense product table adds exponents. Constraints discarded as automatic are valid by coefficients.

**9. Leaves and trees (1119–37, 1182–1270, 1302–1460) — inner rules correct, outer exclusion wrong.**
`p` certifies nonnegative corners. `status` for exclusion needs all coefficients nonpositive with a negative one at **each** corner, hence strict negativity with all coordinates positive. `verify_mult` checks the positive integer denominator, indices, masks and degrees, accumulates repeated coefficient entries, and checks each multiplier and the residual at all corners. `qmul` replaces intersecting bits by radicands and retains XOR. Thus \(dP=\text{residual}+\sum\mu_i Q_i\ge0\) on feasible points.
Both stack walks require distinct in-range indices and positive integer weights, consume both children and reject short or extra trees. `check_lower` checks all queued jobs and propagates failures. But `walk_outer` (1447–51) prunes **all** cases using only the first right case. `outer_only` checks variable support after simplification. This does not imply necessity across branches or neighbor signs (A). One needs a genuinely common necessary constraint or separate exclusions.

**10. Boundaries — incomplete, repairable on an open admissible set.**
Use simultaneous generic triples. Within each nonzero sign orthant the chart is invertible, and normalization with the pivots retained is invertible by the unit weights. Forgetting the pivots and projecting to either face are open maps. Each forbidden cone facet lies in a proper hyperplane, still nowhere dense on the unit slice (possibly empty). Avoid the finite union for both sides at once, also avoiding zero free variables. On an open admissible set this is dense. Sum first, then extend the continuous \(K_2 T/C_1-D\) and finally lower \(T\). Individual branch sets need not have dense interiors and piecewise \(\phi\) can jump.
Continuity relative to admissible data alone does not ensure openness. A strict hypothesis involving a partially defined square root can force equality.

**Zero shortcut (1483–88, 1509–25) — wrong.** Vacuity requires positive maximum speed. A surviving monomial independent of free chart variables can contain a radical that vanishes (B). This shortcut bypasses the cell proof.

**Upper (243–346) — correct for the parsed data.** `isq` floors the scaled root by integer square root and raises the upper endpoint if needed. Arithmetic takes endpoint extrema, includes zero for crossing even powers, excludes zero divisors, handles abs/min/max monotonically or by cases, and rounds outward. Domain and positive step are checked. Strict hypotheses compare upper left to lower right, all speed upper endpoints are tested, and the flux difference uses lower right-face minus upper left-face. Retrying with fresh precision is sound.

**Driver (3061–93) — incomplete for a mandatory two-sided claim.** A finite pass needs both checks and ordered bounds. Infinite lower can pass with null upper (E), a safety-only convention. The printed floating gap has no proof role.

## Why the supplied certificate does prove both claims

I checked the following facts beyond relying on acceptance.

* **Model and regularity.** The names are unambiguous, domains exactly \(h_i,g>0\) and \(m_i\) real. The selected first numerical flux is for \(h\). Every division is by a positive height, square root, sum of such roots or twice the positive gravity wave speed, up to positive constants. In particular \(g(h_L+h_R)/2>0\). All roots are real, the formulas continuous including ties, the strict pair conditions define an open subset, and every speed is positive. All stated bounds and witness data use exact strings. The lower kind is `cells`.
* **Normalization.** Let \(A=\sqrt{h_2}, B=\sqrt g\). The chart uses \(h_i=a_i^2, m_i=a_i^2 v_i\) with signed velocity \(v_i\). Divide the \(a_i\) by \(A\), \(B\) by itself, and velocities and \(T\) by \(AB\). Both Roe wave speeds, cell speeds and pair slacks divide by \(AB\), momenta and the kept flux by \(A^3B\). This follows directly from the two wave terms below. Thus the same scaling works for both neighbors. The only stored root before normalization has radicand \(2(a_2^2+a_j^2)\), with weighted degrees 0 and 2, computed from nonconstant monomials with rational weights. No constant-root rounding or zero extraction intervenes.
* **Coverage and density.** In normalized coordinates the shared variables are \((u,T)\) with \(u=|v_2|\), and each neighbor independently contributes \((a,v)=(\sqrt h,|m/h|)\). With \(A,B\) retained this parametrizes an open orthant for each nonzero sign choice. On either face the slice is \((z,u,T,a,v)=(1,u,T,a,v)\). No nonzero homogeneous linear form vanishes identically there. Hence the simultaneous density argument of 10 applies, including limits to zero momenta.
* **Outer skips.** I replayed the outer rays and checked all integer leaves. In both outer signs \(\sigma\), indices 0 and 1 are exactly \(T-z-\sigma u,T-z+\sigma u\) in **every** case. In traversal order the positive sign skips use indices \(0,0\), with coefficient triples \((0,-1,0),(-1,-1,0)\) on rays before gcd division. The negative sign uses \(1,1,1,0\), with \((0,-1,0),(-2,-1,0),(0,-2,0),(-1,0,0)\). Positive ray rescaling preserves these signs. All six exclusions are legitimate.
* **Case algebra.** I compared all 24 generated cases by separate sparse polynomial arithmetic. With signed normalized velocities \(U=\sigma u,V=\tau v\), the constraints on \(z=1\) are the two center and two neighbor speed slacks and \(2(1+a)+v_L-v_R\). Set \(q^2=2(1+a^2)\), \(b=2(1+a)\), \(w_\pm=2(U+aV)\pm(1+a)q\). The wave speeds are \(w_\pm/b\). Equal velocity signs leave only one wave sign undecided, opposite signs give all four combinations, including an impossible one. This gives 12 cases per outer sign over both sides. The path polynomials match the selected signs.
  With differences right minus left and \(I_\pm\) indicating the negative branches, I checked by cross multiplication modulo \(q^2-2(1+a^2)\) that
  \[
  \frac{N}{KD}=m_L+\frac{I_-w_-(-b\Delta m+w_+\Delta h)+I_+w_+(b\Delta m-w_-\Delta h)}{b^2q}.
  \]
  This is the input flux since normalized \(K_2=1\). On the slice \(KD\) is 1 or \(bq>0\).
* **Replay cross-check.** As an additional exact computation I tracked the two levels of generator changes, substituted into the original case polynomials, and checked each leaf's \(P\) up to positive proportionality, the constraints used, and the transformed radicand. I reused checker data and root candidates, independently checked both square comparisons and evaluated the corner and multiplier tests with sparse products. The 12 ordinary outer leaves gave 919 direct proofs, 2070 inner exclusions and 916 multiplier proofs. This is a computational cross-check. The argument rests on the audited identities and finite replay.
* **Strict margin.** \(C_1=832563/10^6\) exceeds \(333/400\) by \(63/10^6\). Steps 1–3 and 10 therefore give strict positivity even at the stated CFL endpoint.
* **Upper witness.** I also bounded the witness independently. With \(g=1\), the floors of \(10^{12}\) times \(\sqrt{h_1},\sqrt{h_2},\sqrt{h_3},\sqrt{(h_1+h_2)/2},\sqrt{(h_2+h_3)/2}\) are
  `1651629498404, 1000000000000, 5668527145, 1365261879640, 707118141543`.
  Using each floor and its successor divided by \(10^{12}\) (middle root exactly 1), rational interval substitution gives both velocity jumps below the respective lower bounds for \(2(\sqrt{h_L}+\sqrt{h_R})\). The two wave speeds have opposite signs on the first face and are both positive on the second. I get \(F_{12}<-1.731488\), \(F_{23}=4.66852\), \(S=5.66852\) at cell 2. With \(\lambda=46874986769/300000000000\), upper minus \(\lambda S\) is \(4703/7500000000000000\) and \(K'_2<1-6.400008\lambda=-12096728923/12500000000000000\). Decimals here are exact rationals.

## Reproductions

I found accepted counterexamples. In each block the first line is the entire problem file and the second the entire certificate file. I tested each pair via `check_data` after JSON parsing. All passed. A–D each refute the finite safety claim using their own upper witness, with exact arithmetic.

**A. Wrong outer exclusion, even for constant positive speed.**
```jsonl
{"state":["h","x"],"domain":{"h":"positive"},"flux":["h","0"],"numerical_flux":["hL","0"],"speed":"1","pair_hypotheses":["xR < 0"],"keep_positive":"h"}
{"lower":{"value":2,"proved_for":3,"chart":{"state_power":1,"shear":0,"param":{},"normalised":[],"weights":[],"x0":true},"outer":[[2],[2]]},"upper":{"value":3,"lam":2,"states":[{"h":1,"x":-1},{"h":2,"x":-1},{"h":1,"x":-1}]}}
```
The first right case has positive neighbor sign. Constraint 2 is \(-x_3\) stripped to \(-1\), so both outer orthants are dropped. Negative neighbors instead give \(+1\). Both actual hypotheses hold, \(D=2-1=1\), \(\lambda S=2\) and \(h'_2=2-2=0\).

**B. Zero shortcut.**
```jsonl
{"state":["h","x"],"domain":{"h":"positive"},"flux":["h","0"],"numerical_flux":["hL","0"],"speed":"sqrt((x+1)^2)","keep_positive":"h"}
{"lower":{"value":0,"kind":"zero","chart":{"state_power":1,"shear":0,"param":{},"normalised":[],"weights":[],"x0":true}},"upper":{"value":3,"lam":2,"states":[{"h":1,"x":-1},{"h":2,"x":-1},{"h":1,"x":-1}]}}
```
The radical monomial passes line 1524. All speeds are \(|-1+1|=0\), hence \(\lambda S=0\) while the same update gives zero.

**C. Rounded scaling degree with actual inner proofs.**
```jsonl
{"state":["h","x"],"domain":{"h":"positive","x":"positive"},"parameters":{"g":"positive"},"flux":["g*sqrt(2)*h*x","0"],"numerical_flux":["g*sqrt(2)*hL*xL","0"],"speed":"x","keep_positive":"h"}
{"lower":{"value":"1/4","proved_for":"1/2","chart":{"state_power":1,"shear":0,"param":{"g":[1,1]},"normalised":[0],"weights":[[1,0,36028797018963968,36028797018963968,0,36028797018963968]],"x0":false},"outer":[[{"phi":[0,0,2],"den":1,"trees":[[["m",1,[[0,[[0,[[0,2]]]]]]]],["p"]]}]]},"upper":{"value":1,"lam":"1/4","parameters":{"g":8},"states":[{"h":1,"x":1},{"h":2,"x":1},{"h":1,"x":1}]}}
```
Let \(W=2^{55}\). The numerator degree \(W+1\) plus floating zero rounds to \(W\) (spacing 8 above \(W\)), equal to the target. At \(g=1\), \(\phi=2T\) works since the right polynomial is \(2h_2(T-x_2)+(2-\sqrt2)h_2x_2\) and the left is the nonnegative incoming flux. At \(g=8\), \(D=8\sqrt2\), \(\lambda S=1/4\) and \(h'_2=2-2\sqrt2<0\).

**D. A thin domain if hypotheses are required to be real where satisfied.**
```jsonl
{"state":["h","x"],"domain":{"h":"positive"},"flux":["h","0"],"numerical_flux":["hL","0"],"speed":"1","pair_hypotheses":["0 < 1+abs(sqrt(-xL^2*hL)-abs(xL))"],"keep_positive":"h"}
{"lower":{"value":2,"proved_for":3,"chart":{"state_power":1,"shear":0,"param":{},"normalised":[],"weights":[],"x0":true},"outer":[[{"phi":[0,0,0,0],"den":1,"trees":[[3],[["m",1,[[3,[[1,[[0,-1]]]]]]]],[3],[["m",1,[[3,[[1,[[0,-1]]]]]]]],["p"],["p"],["p"],["p"]]}],[{"phi":[0,0,0,0],"den":1,"trees":[[3],[["m",1,[[3,[[1,[[0,-1]]]]]]]],[3],[["m",1,[[3,[[1,[[0,-1]]]]]]]],["p"],["p"],["p"],["p"]]}]]},"upper":{"value":3,"lam":2,"states":[{"h":1,"x":0},{"h":2,"x":0},{"h":1,"x":0}]}}
```
Each hypothesis requires \(x_L=0\), then reads \(0<1\). At the given data all expressions are defined, \(\lambda S=2\), \(h'_2=0\). On the right, extracting \(|x_2|\) leaves \(q^2=-zh_2\). Both computed endpoints are zero. One sign case excludes via \(q-z\), the other uses \(\mu=-q\) on \(z-q\), leaving \(-zh_2+q(z-q)=zq\) after reduction. No real residual root exists at the witness. Requiring hypotheses defined throughout the positive domain would exclude D. A–C need no such qualification.

**E. Null upper convention.**
```jsonl
{"state":["h","x"],"domain":{"h":"positive","x":"positive"},"flux":["0","0"],"numerical_flux":["0","0"],"speed":"1","keep_positive":"h"}
{"lower":{"value":"infinity","proved_for":"infinity","chart":{"state_power":1,"shear":0,"param":{},"normalised":[],"weights":[],"x0":true},"outer":[[{"phi":[0,0,0,0],"den":1,"trees":[["p"],["p"]]}]]},"upper":null}
```
Here \(D=0\) identically so no failing case exists at any step. Infinite safety itself is true.

## Scope

I read the stated checking path, including the zero shortcut, driver and command dispatch. I skipped the search, derivation and self-test implementations and did not exercise the optional multiprocessing path. I used the certificate programmatically, without hand-reading every token. I assume ordinary Python integer and rational semantics. I have no unresolved proof step for the supplied pair and make no claim of an exhaustive classification of malformed inputs or of sharpness.
