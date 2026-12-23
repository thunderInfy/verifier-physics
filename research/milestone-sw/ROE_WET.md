# One-step depth positivity for Roe with wet exact interface solutions

**Under the wet exact-interface assumption, state CFL ≤ 1/2 guarantees strict depth
positivity for one Roe step, while wave CFL ≤ 1/2 does not.** Both conventions suffice
at 1/5. We prove these results by hand in real arithmetic. The two failures in the table
use the same input data at different time steps.

| CFL convention | Strict positivity guaranteed through | Wet example with negative depth at |
|---|---:|---:|
| Wave, λS | 0.426 | 0.427 |
| State, λM | 0.885 | 0.886 |

The [sharp uniform limits](#sharp-limits) are the reciprocals of the maxima in the proof,
1/A for wave CFL and 1/B for state CFL. The strict wet inequality ensures strict depth
positivity at both sharp endpoints. The guaranteed decimals 0.426 and 0.885 are
rational lower bounds strictly below the respective sharp limits.

**The state half is now also proved in Lean**, for one step in real arithmetic: the limit 1/B, the safe 0.885 and the
failing 0.886. See [roe-limit-lean](../next-paper/roe-limit-lean/RESULTS.md). The wave half is proved by hand only.

Use the pinned Python order-1 step with [Roe](../../physverify/solvers/vendor/clawpack/riemann/shallow_1D_py.py)
(lines 69–95), `efix = False`, periodic cells, no sources or capacity scaling, and λ = dt/dx ≥ 0.
Let g > 0, h > 0, m = hu and c = √(gh) in each cell. Set S to the largest absolute Roe wave
speed over all interfaces and M to the largest |u| + c over all cells. Require at **every**
oriented interface L → R, including the periodic closure,

    u_R − u_L < 2(c_L + c_R).                                         (wet)

This is the wet exact-solution criterion of
[SCOPE §c](SCOPE.md#c-roe-witnesses-h--0-at-a-courant-number-pyclaw-accepts).
The two rarefaction curves reach zero depth at speeds u_L + 2c_L and u_R − 2c_R, respectively.
Equality would allow them to meet at zero. Large compressions are allowed.
The two-cell construction below shows that expansions can approach the wet boundary
arbitrarily closely.
The [unrestricted construction](ROE_CFL.md) has positive input depths but violates
(wet) at an interface with a dry exact middle.
We impose no sign condition on the **Roe** middle depth. After one step, (wet)
[can fail at arbitrarily small positive CFL](ROE_STEPS.md) even when all cell
depths stay positive.
For a whole run from wet data [no positive CFL limit suffices](ROE_RUN.md), which is
[proved in Lean](../next-paper/roe-run-lean/RESULTS.md) too, for state CFL.

## Audit of the 1/5 bound

Fix a target cell of depth H and sound speed C. At either face define

    r = √(h_neighbour/H) > 0,     b = √((1+r²)/2),     d = (u_R − u_L)/C.

Keep L,R in grid order even at the left face. The actual speeds are s₁,₂ = ū ∓ Cb,
where ū = (c_L u_L + c_R u_R)/(c_L + c_R). With Δ denoting right minus left,

    Δm − ū Δh = √(h_L h_R) (u_R − u_L)
    a₁ = (s₂ Δh − Δm)/(2Cb),      a₂ = (Δm − s₁ Δh)/(2Cb)
    z = (h_L + a₁)/H = (h_R − a₂)/H = b² − rd/(2b).

The first identity follows by expanding the weighted average, and the next two lines use
the depth components of the pinned waves. Since d < 2(1+r) and 1+r ≤ 2b,

    z > b² − r(1+r)/b ≥ b² − 2r = (r−2)²/2 − 3/2.

Write s⁻ = min(s,0), s⁺ = max(s,0). By the [step](../../physverify/solvers/vendor/clawpack/pyclaw/classic/solver.py)
(lines 338–351), H′/H = 1 − λ(L_left + L_right). The two losses are speeds, with the local
r, z and s on their own faces.

    L_right = amdq_h/H = (s₁⁻ − s₂⁻)z − s₁⁻ + s₂⁻ r²
    L_left  = apdq_h/H = (s₁⁺ − s₂⁺)z + s₂⁺ − s₁⁺ r².

On the right put (P,Q) = (−s₁⁻,−s₂⁻), on the left (P,Q) = (s₂⁺,s₁⁺).
Then 0 ≤ Q ≤ P ≤ S and each loss is

    L = (P−Q)(1−z) + Q(1−r²) ≤ (5/2)P ≤ (5/2)S.

If P > 0 the first inequality is strict since both factors multiplying the weights are
strictly below 5/2. If P = 0 then L = 0 < (5/2)S since Cb > 0 forces S > 0.
This includes two same-sign speeds and either speed zero. Hence the sum is strictly
below 5S, giving H′ > 0 at λS ≤ 1/5. At λ = 0 the update is the identity.

For the state convention, [SCOPE §b](SCOPE.md#b-hll-positivity) uses the same weights as ū.
The weighted average of c_L,c_R is (c_L²+c_R²)/(c_L+c_R) ≥ Cb by (c_L−c_R)² ≥ 0. Thus
|ū| + Cb ≤ max(|u_L|+c_L, |u_R|+c_R), so S ≤ M and λM ≤ 1/5 suffices too.

The argument counts faces, without assuming distinct neighbours. For N = 1 all jumps
vanish. For N = 2 the same neighbour occurs on both sides with opposite oriented jumps.
Repeated interfaces do not change the speed maximum.

## Sharp limits

Define, for r > 0 and b as above,

    W(r) = (1−r²)/2 + r(1+r)/b,      A = max W(r)
    T(r) = 2b W(r)/(1+b+2r),         B = max T(r).

The maxima exist. Both functions are continuous, have limits below one at zero and
tend to −∞ at infinity. At r = 79/47 we have b = 65/47, W = 336798/143585 > 2
and T = 12474/11045 > 1. We prove the uniform limits are **1/A for wave CFL**
and **1/B for state CFL**, with strict depth positivity even at those limits.

### Use the velocity shared by the two faces

For this part only, divide all velocities and speeds at a face by C and point the
axis from the target to its neighbour. At the left face this reflects the velocities,
swaps the states and leaves the oriented d unchanged. Before scaling, the speeds
(s₁,s₂) become (−s₂,−s₁) and the signed depth wave coefficients (a₁,a₂) become
(−a₂,−a₁). Since (−s)⁻(−a) = s⁺a, the original `apdq_h` equals the reflected `amdq_h`.
Let u be the outward target velocity in these units, so the neighbour has
velocity u+d. The two faces use u = y and u = −y with y = |u|. Put

    x = rd/(1+r) < 2r,     w = u+x,      k = (1+r)/(2b) ≤ 1,
    z = b² − kx,           F = b(2−r),   D = L/C.

Here w is the outward Roe velocity and the local maximum absolute speed is b+|w| ≤ S/C.
The two formulas for L give the same function in these coordinates.

    w ≥ b           D = 0
    −b ≤ w ≤ b      D = (b−w)(1−z) = k(b−w)[F−u−(b−w)]
    w ≤ −b          D = r²(u+d) − u = (1+r)(rw−u).

Indeed 1−b² = kb(1−r). The pieces agree at the endpoints. The last line is increasing
in w at fixed u and r. For w < −b, clipping w to −b increases D and reduces the
local maximum absolute Roe speed from b+|w| to 2b, with 2b < b+|w| ≤ S/C.
Thus for positive D the clipped ratio D(−b)/(2b) bounds D(w)/(b+|w|) from above.
This comparison uses the original grid's S and need not preserve (wet).
By the quadratic on the middle interval,

    D ≤ k max(F−u,0)²/4,             F ≤ √2,

where F decreases from √2 since 2b F′ = 2r−2r²−1 < 0.

### When y ≤ √2

Summing the quadratic estimates for u = y and u = −y gives

    D_left + D_right ≤ [(√2−y)² + (√2+y)²]/4 = 1+y²/2 ≤ 1+y ≤ M/C.

For the wave estimate we show the sum is at most 2S/C. It suffices to bound
positive D, and we may clip w below −b as above. Then −b ≤ w < b and F > u ≥ −√2,
so r < 3 since F(3) = −√5. Write J = (1−r²)/2 − ku. For w ≤ 0,

    D/(b+|w|) = J + kw ≤ J.

For w ≥ 0 the same ratio is a weighted average,

    D/(b+w) = [(b−w)/(b+w)] J + [2w/(b+w)] k(b−w)/2.

The second entry is at most kb/2 = (1+r)/4 < 1. Thus at u = −y the ratio is at
most max(1, 1/2+y), and at u = y at most 1. At u = y it is also at most √2−y
by the middle formula, using (b−w)/(b+|w|) ≤ 1 and k ≤ 1. Therefore the sum
in units of S/C is at most

    max(1, 1/2+y) + min(1, √2−y) ≤ 2

by splitting at y = 1/2. Since A > 2 and B > 1, both estimates have strict slack.

### When y > √2

The u = y face gives D ≤ 0. On the u = −y face the audit formula with P,Q gives
L < AS, since 1−z < W(r) ≤ A and 1−r² < 1. It remains to prove D < B(1+y).

If x ≤ 0, then on the middle interval positive D requires b < 1 and
D ≤ 2b(1−b²) ≤ 1 (b² ≥ 1/2). For w ≤ −b we have
D = (1−r²)y + r(1+r)x ≤ y. Both suffice.

Suppose x > 0. Hold x fixed, so 1+y = 1+x−w. At w = −b the ratio is

    R(x) = 2b(1−b²+kx)/(1+x+b) < R(2r) = T(r).

It increases strictly since k(1+b) − (1−b²) = k(1+br) > 0. For w < −b, put
t = −b−w. The numerator D changes from its value at −b by (1−r²)t and
the denominator increases by t. Thus D/(1+y) is a weighted average of R(x)
and 1−r², strictly below B.

On −b ≤ w < b, positive D requires x > b(r−1). We have 1+x ≥ b, immediately
for r ≤ 1 and for r ≥ 1 because b(2−r) ≤ F(1) = 1. Hence

    (b−w)/(1+x−w) ≤ 2b/(1+x+b)

by cross multiplication, since (b+w)(1+x−b) ≥ 0. Multiplication by 1−z > 0
gives D/(1+y) ≤ R(x) < B. This completes the state bound since C(1+y) ≤ M.

Together these cases give L_left + L_right < AS and < BM for every target.
Substitution into the update proves both endpoint claims.

### Why neither limit can be raised

Use two periodic cells with g = 1, depths (1,r²) and velocities

    (−b−2ra, −b+2a),       0 < a < 1.

The two jumps are ±2a(1+r), both strictly below 2(1+r). Both Roe velocities
are −b and both speed pairs (−2b,0). The left contribution to cell 0 vanishes.
The right one is 2b(1−b²+2rak). As a tends to 1 from below, the total loss
per unit S = 2b therefore tends to W(r). Also M tends to 1+b+2r, since
|2−b|+r < 1+b+2r (use 2b+r > 1). The loss per unit M tends to T(r).

For a proposed bound above the sharp limit, choose a dimensionless CFL c strictly
between that limit and min(1, proposed bound). Write M(a) for the state speed maximum
of the two cells at parameter a.

- For wave CFL, maximize W over r and take λ = c/S. As a → 1 from below, λ times
  the loss tends to cA > 1.
- For state CFL, maximize T over r and take λ = c/M(a). As a → 1 from below, λ times
  the loss tends to cB > 1.

In each case cell 0 has negative updated depth for a sufficiently close to 1 from below.
The wave CFL is at most c < 1 since S ≤ M(a). Both interfaces still satisfy (wet).

## Rational certificates and examples

For a sufficient CFL p/q, it is enough to prove pW < q or pT < q, respectively.
Use b ≥ (47+79r)/130, since (130b)² − (47+79r)² = (79−47r)². Clearing positive
denominators and substituting this lower bound for b gives the following sufficient
polynomials P > 0 (the coefficients of b before substitution are positive).

    Wave   (p,q) = (213,500)
    P = (2q−p+pr²)(47+79r) − 260pr(1+r)

    State  (p,q) = (177,200)
    P = (q−p+pr²)(47+79r) + 130[q(1+2r) − 2pr(1+r)]

With t = 10r−17 the two expansions are

    Wave   1000P = (168270r + 118428)t² − 157151t + 91741
    State  1000P = (139830r +  98412)t² +  84621t + 78489.

Dropping the nonnegative multiple of rt² leaves a positive quadratic in each
case (positive leading coefficient and negative discriminant). This proves the
two lower bounds in the table.

For the upper examples scale the two-cell family to sound speeds (47,79), g = 1,
velocities (−65−158a, −65+94a), a = 9999/10000. The jumps are 252a and −252a,
each < 252. Here S = 130 and M = 112+158a. The exact cell-0 depths are

| Step | Updated depth |
|---|---:|
| λ = 0.427/S | −1038846587/325000000 |
| λ = 0.886/M | −410071633/337480250 |

For comparison, R2 in [SCOPE §c](SCOPE.md#c-roe-witnesses-h--0-at-a-courant-number-pyclaw-accepts)
has S = 6529/80, M = 169. Its step at wave CFL 1/2 has state CFL 6760/6529 > 1
and gives h′₀ = −76552271/535378.
At state CFL 1/2 it gives h′₀ = 474352511/1108640. The state CFL
532701520/591050529 is its **zero-depth threshold**. R3 fails at state CFL 1.

## Evidence and scope

Run offline from the repository root with project dependencies available.

    uv run python research/milestone-sw/roe_wet.py

[The script](roe_wet.py) checks the cubic identities at four points each (sufficient
by degree), the discriminants, and finite rational cases with g = dx = 1. It uses
[the corpus bridge](../../tests/sw_corpus.py) and its exact square-root adapter.
It compares both depth fluctuations, both depth wave components and speeds with the
pinned Riemann routine, then all updated depths and the reported wave CFL with the
vendored step. The coverage checks include Roe speed pairs with opposite signs,
two positive speeds, two negative speeds and either speed zero. Cases include N = 1,2,
zero and negative Roe middles, and a jump within 10⁻⁹ of the wet boundary.
The checks include both 1/5 endpoints, the rational sufficient endpoints, state
CFL 1/2, R2, R3 and the two-cell failures above.

These are finite implementation checks. The proof concerns the real formulas.
Numerical exploration helped choose the rational bounds and supplies no proof.
No floating-point guarantee or multi-step invariance result is claimed here. The wave half
is not formally verified; the state half is, in [Lean](../next-paper/roe-limit-lean/RESULTS.md),
about the formulas of a problem file and not about the vendored code.
