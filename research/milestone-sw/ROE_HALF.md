# Two Roe steps from wet interfaces at state CFL up to 1/2

**Both steps keep every cell depth strictly positive.** This answers the
question originally posed in [ROE_STEPS](ROE_STEPS.md) about two steps
at state CFL 1/2, ruling out both zero and negative depth.

We work in real arithmetic with the
[pinned Roe waves](../../physverify/solvers/vendor/clawpack/riemann/shallow_1D_py.py)
(lines 69–95) and [order-1 update](../../physverify/solvers/vendor/clawpack/pyclaw/classic/solver.py)
(lines 338–351), with `efix = False`, g = dx = 1, no sources or capacity
scaling. On any finite periodic grid write h for depth, m for momentum,
u = m/h and c = √h. Assume initially that every cell has h > 0 and that
the exact fan at every oriented face L → R, including the last-to-first
face, satisfies the [wet condition](SCOPE.md#c-roe-witnesses-h--0-at-a-courant-number-pyclaw-accepts)

    u_R − u_L < 2(c_L + c_R).

The result holds for every pair of nonnegative steps λ₁, λ₂ (λ = dt/dx)
chosen independently subject to λ₁M ≤ 1/2 and λ₂M′ ≤ 1/2. Here M and M′
are the maxima of |u| + c over the input cells of steps one and two
respectively. Both bounds may hold with equality at once.

The hand proof has two parts. First we bound the initial depth loss and
derive a necessary condition for a nonpositive depth on step two, without
assuming wetness then. At one face the target cell must move away faster
than 3.5 times the sum of the two sound speeds, and its neighbour must
also move away. We then bound the velocities and depths produced by step
one to rule out such a pair, even if an exact fan becomes dry.
All finite decimals below denote rationals.

## Face formulas and two loss estimates

As in [ROE_WET](ROE_WET.md#sharp-limits), point the axis from a target
cell to its neighbour and measure speeds in units of target sound speed C.
Depth and momentum units are C² and C³. The time coefficient in these
units is τ = λC, with τ(1+|u|) ≤ 1/2. Let u,v be target and neighbour velocities in this
axis and these units. Put

    r = c_neighbour/C,   P = 1+r,   b = √((1+r²)/2),   k = P/(2b) ≤ 1,
    x = r(v−u)/P,        w = u+x,   F = b(2−r) ≤ √2.

Indeed 2b F′ = 2r−2r²−1 < 0. The speeds are w ∓ b. Their absolute
values are ≤ M/C since b ≤ (1+r²)/P and w = (u+rv)/P.
The depth wave coefficients are a₁ = b²−kx−1 and a₂ = r²−b²+kx,
by substitution in the pinned formulas. Each momentum coefficient is
its speed times its depth coefficient. Reflection swaps states and
negates velocities, changing speeds and depth coefficients to their
negatives in reverse order. Thus the left-face `apdq` becomes `amdq`
with depth unchanged and momentum negated. We may also reflect a whole
grid or cyclically relabel it, preserving the wet and state conditions.

The update subtracts the two fluctuations times the time coefficient.
Write D for the depth fluctuation in units C³, so the fractional loss
is τD. With p = b−w on the split interval,

    w ≥ b           D = 0
    −b ≤ w ≤ b      D = kp(F−u−p) = p(1−b²+kx)
    w ≤ −b          D = r²v−u = P(rw−u).

The momentum fluctuation in units C⁴ is respectively zero, −pD, or
r²(v²+r²/2)−(u²+1/2), by summing speed squared times depth coefficient.
Formulas agree at zero speeds. For fixed u,r, clipping w below −b to
−b increases D. Thus with positive part denoted by a subscript +,

    D ≤ k (F−u)₊²/4.

For y = |u| ≤ √2 the two faces together have positive parts summing
to at most 1+y²/2 ≤ 1+y. For y > √2 the face with u = y has D ≤ 0.
At u = −y and x ≤ 0 we have D ≤ y below the split interval and
D ≤ 2b(1−b²)₊ ≤ 1 on it.

At u = −y, x > 0 and D > 0 use the ratio from
[ROE_STEPS](ROE_STEPS.md#a-sufficient-bound-for-arbitrary-initially-wet-grids)

    D/(1+y) ≤ max(1−r², R(x)),   R(x) = 2b(1−b²+kx)/(1+x+b).

Indeed fixing x and writing w = −b−t for t ≥ 0 adds (1−r²)t and t
to the numerator and denominator at −b. On the split interval
x > b(r−1) by D > 0, so 1+x ≥ b (for r ≥ 1 use F ≤ 1).
Now (b−w)/(1+x−w) ≤ 2b/(1+x+b) since (b+w)(1+x−b) ≥ 0.

**Initially wet faces.** Here x < 2r. R is increasing on x > 0 since
k(1+b)−(1−b²) = k(1+br) > 0. We recall the
[rational bound](ROE_WET.md#rational-certificates-and-examples)
R(2r) < 200/177. In fact clearing denominators requires

    (23+177r²)b + 200(1+2r) − 354r(1+r) > 0.

Use b ≥ (47+79r)/130 by Cauchy–Schwarz. After substitution, multiplying
by 130000 gives, with t = 10r−17,

    (139830r + 98412)t² + 84621t + 78489 > 0

by the negative discriminant after dropping the rt² term. Thus the sum
of the positive fractional losses is < 100/177 by τ(1+y) ≤ 1/2.
In particular the depth ratio after either contribution alone or both is

    > 1−100/177 > .435.                                            (1)

**Arbitrary positive input.** Suppose a step gives depth ≤ 0.
Then y > √2, and D ≥ 2(1+y) on the u = −y face. Thus x > 0 and
R(x) ≥ 2, equivalently

    (r−1)x ≥ 2+2b³.

In particular r > 1. If v ≤ 0 then below the split interval D ≤ y,
and on it x = r(v−w) ≤ rb, impossible since r(r−1) < 2b².
So v > 0.

Clip w up to −b if necessary. For some 0 ≤ p ≤ 2b we need
kp(F+y−p) ≥ 2(1+y). Since kp(F−p) ≤ 1/2 this requires kp > 2 and

    y ≥ [2+kp(p−F)]/(kp−2).

The right side decreases up to p = 2b. Its derivative has sign
(kp−2)²−4−2k(1−F), negative since (kp−2)² ≤ (r−1)² and
4+2k(1−F) = r²−r+2+2k. Consequently

    y ≥ (2+Prb)/(r−1) > 3.5P.                                      (2)

For the strict inequality use b ≥ .25+.66r by Cauchy–Schwarz.
Then 100[2+Prb−3.5(r²−1)] is at least
25−32.5t+(236+66t)t² with t = r−2.5 > −1.5, positive by replacing
the last coefficient by 137.

## What the first step would have to produce

Reflect if needed to put the suspected target on the left of the face.
Use primes for the first output. Applied to step two, (2) uses C = c′_L
and the ratio c′_R/c′_L. Multiplying through by c′_L gives
−u′_L > 3.5(c′_L+c′_R) in the original units.

To analyse step one, now measure **all** speeds, including updated ones,
in units of the initial c_L. This preserves the last inequality and gives
c_L = 1, c_R = r, where r now denotes the **initial** ratio c_R/c_L.
Write τ = λ₁ times the original c_L and set

    A = −u_L,   B = u_R,   T = (A+B)/P < 2,   w = −A+rT = B−T,
    A′ = −u′_L,   B′ = u′_R,   K₀ = 2.3P,   K = 2.3+3.2r.

By (1)–(2) second-step failure requires

    B′ > 0,    A′ > 3.5(c′_L+c′_R) > K₀.                           (3)

We will also use a more precise budget. If U ≥ 0 bounds the fractional
depth loss on R, then 1−c′_R/r ≤ U/(1+√.435) by (1). Hence

    3.5(c′_L+c′_R) > 2.3 + 3.5r − 2.12r U.                        (4)

### Exterior faces

In local target units as in the face formulas, let a be the cell velocity
towards its exterior neighbour (A at L, B/r at R), and σ the local time
coefficient (τ or τr). Write l = σD for exterior depth loss and n for
the change in momentum pointing towards that exterior, in local momentum
units. On a split face n = p l. With both speeds nonpositive,

    n = σ[a²+1/2−s²(v²+s²/2)],

where s is the exterior sound-speed ratio. If a ≥ 0 here, sv ≤ −a−(1+s)b
with b local, so n,l ≤ 0. With both speeds nonnegative n = l = 0.

* For a ≥ √2, n,l ≤ 0 in every case. For 0 ≤ a ≤ √2,

      n + a l ≤ σ(√2−a)/2.

  Indeed a positive split contribution is at most
  σ p(a+p)(√2−a−p), with p ≤ √2−a and (a+p)(√2−a−p) ≤ 1/2.
* For a = −v₀ < 0 we have a+n ≤ 1/2. Moreover if a+n > 0 then
  v₀ < .45, improved to v₀ < .25 if σ ≤ 1/3.6.
  For both speeds nonpositive use n ≤ (v₀²+1/2)/(2+2v₀), giving
  a+n ≤ 1/4 and requiring v₀²+2v₀ < 1/2 for positivity.
  For split speeds with n > 0, (1) and σp ≤ 1/2 give

      n ≤ .565(√2+v₀),     n ≤ (√2+v₀)²/8.

  The first bound excludes positivity for v₀ ≥ 2. On [0,2] the second
  minus v₀ is decreasing, starts at 1/4 and is negative at .45.
  For the improvement maximize σp²(√2+v₀−p) to get
  n ≤ (4σ/27)(√2+v₀)³. Starting at v₀ < .45 gives v₀ < .28 and
  then v₀ < .25 when n > v₀.

### Bound for the left velocity with split shared speeds

Write p = b−w and q = b+w for the two speed magnitudes on
|w| ≤ b. The comparison below uses the limiting expansion T = 2
at w = −b. The amount by which A falls short of its value there
will help bound the effect of the right cell's depth loss. Put

    e = A−p = rT−b,     L = τpk(e+F),     d = q+r(2−T) = A⋆−A,
    A⋆ = 2r+b,          e⋆ = 2r−b,        L⋆ = [A⋆+r²(2−b)]/[2(1+A⋆)].

Here L in formulas denotes the shared fractional loss in the left
cell. Stars refer to p = 2b, T = 2 and τ = 1/[2(1+A⋆)].
The shared wave of speed −p removes leftward momentum pL.
The depth and leftward momentum of the left cell after the update are

    H = 1−l−L,     N = A+n−pL,

with exterior terms as above. For the split estimates assume H > .435,
1−l > .435, 0 ≤ τ(1+|A|) ≤ 1/2 and the exterior bounds. In the case
A > √2 and e > 0 the comparison with e⋆ also requires T ≤ 2.
Actual initial faces have T < 2 by wetness.

If A ≤ √2 then N/H ≤ K₀ for any T. To see this, a shared gain mixes velocity
p ≤ 2b ≤ 2P with (A+n)/(1−l), so we may omit the gain. For A < 0
the numerator after any loss is ≤ 1/2. For 0 ≤ A ≤ √2 a shared loss
contributes at most τ A²(√2+A)/4 to N−AH, using p(A−p) ≤ A²/4
when A ≥ p. Including the exterior,

    N−AH ≤ τ[(√2−A)/2 + A²(√2+A)/4] ≤ √2/4.

The bracket is convex and ≤ (1+A)√2/2 at both endpoints.
Thus without a shared gain N/H ≤ √2 + √2/(4·.435) < 2.3.
Applying this with L = 0 before any shared gain proves the stated
bound K₀ in that case too.

For A > √2 we have n,l ≤ 0. If e ≤ 0 then N−pH = e+n+pl ≤ 0.
For e > 0 assume also T ≤ 2, so e⋆−e = r(2−T) ≥ 0. First bound

    L₊ ≤ pk(e+F)₊/[2(1+p+e)] ≤ (L⋆)₊ < .565.

Indeed p/(1+p+e) increases with p up to 2b. At p = 2b we can
then increase e to e⋆ since (e+F)₊/(1+2b+e) is nondecreasing
by 1+2b > F. This gives (L⋆)₊ by the full flux formula at w = −b,
where L⋆ = R(2r)/2 < .565. Thus H ≥ 1−L₊ > .435. Using
N−AH = eL+n+Al ≤ eL₊ and A = A⋆−d gives

    N/H ≤ A + e L₊/(1−L₊) ≤ V−d,
    V = A⋆ + e⋆ (L⋆)₊/[1−(L⋆)₊].

We record the bounds for e⋆ > 0

    V ≤ K₀ for r ≤ 1,      V ≤ K for all r,      V = A⋆ for r ≥ 4.   (5)

For r ≤ 1, V ≤ 2b+2.3(2r−b) ≤ 4.6r ≤ K₀. For r ≥ 4,
r²(b−2) ≥ 3.2r ≥ A⋆ using .7r ≤ b ≤ r, so L⋆ ≤ 0.
For r ≥ 1, A⋆ ≤ 3r < K. When L⋆ > 0 it remains to check
K−A⋆−(K−2b)L⋆ ≥ 0. Multiply by 20(1+A⋆) and use 2b² = 1+r² to get

    46+70r−72r²−64r³−10r⁴ + b(3−8r+63r²+32r³).

The coefficient of b is positive. Substitute b ≥ 79(1+2r)/250
by Cauchy–Schwarz and multiply by 250. With t = r−2 the result is

    2025−230t+(25949+16930t+2556t²)t² > 0,

since t ≥ −1 makes the parenthesis at least 9019.

If w > b the left cell gets no shared contribution. In that case
A < 2r−b. For A ≤ √2 apply the L = 0 estimate above, and for
A > √2 use n,l ≤ 0 to get A′ ≤ A. Both exclude (3).

### Right-cell depth loss when |w| ≤ b

Under (3) the split estimate forces A > √2, e > 0, r > 1 and

    A′ ≤ V−d,     0 ≤ d < K−K₀ = .9r.

Write δ = 2−T, so d = q+rδ and B = 2−δ+q−b. At the shared
face the right fractional loss is τq[(r²−1)/2+krT]/r².
For the exterior use the quadratic bound with a = B/r, giving
fractional loss ≤ τ(√2 r−B)₊²/(4r). Using kT ≤ 2 and q ≥ 0
gives a nonnegative upper bound U on the total fractional loss with

    2.12r U = 2.12τ[qJ+(Z+δ)²/4] ≤ 1.06[qJ+(Z+δ)²/4]/(1+A⋆−d),
    J = .5r+2−.5/r,      Z = √2 r+b−2 > 0.

We claim this last ratio is at most C₀+d, where C₀ = .3r for
1 < r < 4 and C₀ = .5r for r ≥ 4. First,

    1.06 Z²/4 ≤ C₀(1+A⋆).

Indeed b ≤ .75r+.25 by squaring, so Z ≤ 2.2r−1.75, at most
1.7625r for r ≤ 4. Use 1+A⋆ ≥ 1+2.7r ≥ 2.95r for r ≤ 4,
and 1+A⋆ ≥ 2.7r for r ≥ 4. Next
[(Z+δ)²−Z²]/4 ≤ 1.1rδ since δ < .9, and J ≥ 2. Thus the
increase of the numerator is at most 1.06 Jd. For the denominator use

    C₀+1.06J ≤ 1+1.8r ≤ 1+A⋆−d,

where the first inequality follows from .77r+.53/r ≥ 1.12.
This proves the claim by cross multiplication.

For r < 4 we have V ≤ 2.3+3.5r−C₀ by (5), and for r ≥ 4 the
same follows from V = A⋆ ≤ 3r. Therefore A′ ≤ V−d contradicts (3)
by (4).

### Both shared speeds negative

Now w < −b. The right cell changes only through its exterior.
By B′ > 0 the exterior bounds give B > −.45r. In particular

    A = rB−Pw > Pb−.45r² > b.

Compare the left update with one at the same A,r,τ but B raised to
B₀ = (A−Pb)/r, giving w = −b and T = (A−b)/r.
Keep the exterior terms fixed and write N(B), H(B) for the resulting
leftward momentum and depth. For fixed Y ≥ K₀ the only term in
N(B)−YH(B) that depends on B is

    τr²(B²+YB),

since the shared contributions to depth and leftward momentum are

    −τ(A+r²B),     τ[r²(B²+r²/2)−(A²+1/2)].

Since B > −.45r, we have 2B+Y > 0 throughout the interval from the
actual B to B₀. Thus N(B)−YH(B) is nondecreasing up to B₀, and an
upper bound Y on the velocity at B₀ transfers to the actual update
whenever both depths are positive.

If A ≤ √2, the compared depth is at least 1−τ(1+A²/2) ≥ 1/2
by the two quadratic bounds, even if the compared T exceeds 2.
The split estimate for A ≤ √2 also uses no bound on T, so it gives Y = K₀,
contradicting (3). Hence A > √2.

Now take A ≤ A⋆. At B₀ we have T = (A−b)/r ≤ 2, with equality
allowed at A = A⋆. The exterior has l ≤ 0 and the compared shared
loss is at most (L⋆)₊. Indeed at p = 2b we may increase e to e⋆
in (e+F)₊/(1+2b+e) even when e ≤ 0, since 1+2b > F and
2b+e = A > 0. Thus H(B₀) > .435.

By (3) and monotonicity at Y = K₀,

    N(B₀)−K₀H(B₀) ≥ N(B)−K₀H(B) > 0.

Hence N(B₀)/H(B₀) > K₀. At B₀ the case e ≤ 0 would give a velocity
at most 2b ≤ K₀. Thus e > 0, and the split estimate gives
N(B₀)/H(B₀) ≤ V−d. Since d ≥ 0, (5) forces r > 1 and gives V ≤ K.
In particular Y = V−d exceeds K₀, so monotonicity applies again.
Now N(B)−YH(B) ≤ N(B₀)−YH(B₀) ≤ 0, giving the actual bound

    A′ ≤ V−d ≤ K−d,     d = A⋆−A < .9r.

These comparisons use only the left update. They require no CFL
or wetness condition on a modified grid.

For this range, and also for A > A⋆ with d set to zero, we have
τr ≤ r/[2(1+A⋆−d)] ≤ 1/3.6. The improved exterior bound gives
B > −.25r. The right cell has only the exterior loss, so taking
U = τr(√2+.25)²/4 gives

    2.12r U ≤ 1.06(√2+.25)² r²/[4(1+A⋆−d)] ≤ .3r+d.

For the last inequality use (.3r+d)(2.7r−d) ≥ .81r² on
0 ≤ d ≤ .9r. Hence (3) and (4) together give A′ > K−d.

It remains to prove A′ ≤ K when A > A⋆. We already proved A > √2,
so the exterior at L has n,l ≤ 0. We have

    A⋆ < A < A₁ = 2P+.25r < K.

Raise B to 2P−A using the same monotonicity for Y = K.
Ignoring the exterior it suffices to check τ at zero and
1/[2(1+A)] since the momentum minus K times depth is affine in τ.
At zero use A < K. At the other endpoint the required inequality
after multiplication by 2(1+A) is

    (K−A)(2+A)+1/2 − r²[B²+KB+r²/2] ≥ 0,    B = 2P−A.

This is concave in A, so check the two endpoints. At A⋆ we have
w = −b, T = 2. The split estimate with no exterior gives the bound K
by (5) for r ≥ 1. For r < 1 the split estimate gives at most K₀ ≤ K,
including the cases A⋆ ≤ √2 or e⋆ ≤ 0.
The depth there is 1−L⋆ > .435. At A₁, B = −.25r and the bracket
is .5625r²−.25rK < 0. This proves the last bound and completes the
contradiction.

## Scope

The argument counts oriented faces and never needs independent
neighbours. With two periodic cells the exterior faces use the same
two states in reverse order. With one cell every jump vanishes.
A zero time step is the identity, and the loss estimates include
both half-CFL endpoints. No wetness of the second input was used.

The proof concerns two real-arithmetic updates only. It gives no
floating-point or implementation guarantee or wave-CFL analogue.
The two-step guarantee is sharp under these hypotheses, as the
[interval certificate in ROE_LATER](ROE_LATER.md) gives strictly negative
depth in cell 1 after step three at state CFL < 1/2 on every input.
