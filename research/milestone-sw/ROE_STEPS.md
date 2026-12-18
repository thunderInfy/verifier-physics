# Can the wet-interface Roe theorem be iterated?

**No positive uniform CFL preserves the wet-interface hypothesis.** The cells can
stay positive even as an exact interface solution develops a dry interval.
[ROE_HALF](ROE_HALF.md) proves that on any finite periodic grid with positive
initial depths and every initial exact fan wet, including the closure, both Roe
steps keep all depths strictly positive in real arithmetic. The steps may be
chosen independently with λ ≥ 0 and **state CFL ≤ 1/2** on each input.
Below we give the earlier proof for state CFLs up to **1/50 then 1/2**.

Use the [pinned Roe waves](../../physverify/solvers/vendor/clawpack/riemann/shallow_1D_py.py)
and [order-1 update](../../physverify/solvers/vendor/clawpack/pyclaw/classic/solver.py)
in real arithmetic, periodic, `efix = False`, g = dx = 1, no sources or capacity scaling.
For positive cell depths set u = m/h, c = √h. At **the beginning of each step** use
that step's λ = dt/dx ≥ 0 and that input's maxima over all cells and oriented faces,
including the last-to-first face.

    state CFL = λM,    M = max (|u| + c)
    wave CFL  = λS,    S = max (|w| + β) ≤ M
    w = (c_L u_L + c_R u_R)/(c_L + c_R),    β = √((h_L + h_R)/2).

By [SCOPE §§a–c](SCOPE.md), q = (h,m) loses λ times the sum of left apdq and right
amdq. These sum the waves weighted by positive and negative speed parts respectively.
The **exact** shallow-water fan is wet precisely when u_R − u_L < 2(c_L + c_R).
This condition concerns neither the linearized Roe middle nor a cell average.
We count oriented faces without assuming independence. With one periodic cell all
jumps vanish. With two, the same neighbour appears on both sides in opposite orders.

## Loss of wetness at arbitrarily small CFL

For every real C > 0 choose any rational 0 < t ≤ min(1/6,C/3). Take λ = t,
v = 2−t, four unit depths and u = (−v,−v,v,v). The jumps (0,2v,0,−2v)
are all below 4. The equal-state faces have zero waves but attain S = M = 1+v.
Both CFLs are t(3−t) < 3t ≤ min(C,1/2).

Number cells from zero. At 1 → 2 the speeds are (−1,1), the depth coefficients (−v,v), and each momentum
coefficient is speed times depth coefficient. Thus amdq = (v,−v), apdq = (v,v).
At 3 → 0 both fluctuations reverse sign. Writing a = 1−t, b = √(1+tv), p = av gives

    h′ = (b²,a²,a²,b²),     m′ = (−p,−p,p,p),     a² = 1−tv > 0.

Since b > a, the two side jumps and the closing jump are strictly negative.
At 1 → 2 the jump 2p/a² exceeds 4a since p−2a³ = t(1−t)(3−2t) > 0.
For t = 1/6 both CFLs are 17/36, h′ = (47,25,25,47)/36, p = 55/36
and the jump is 22/5 > 10/3.

This blocks induction via [the wet theorem](ROE_WET.md). In fact **every member**
still has positive depths after any second step with λ₂M′ ≤ 1/2. The side faces
have |w| = v/b > 1 = β (v² > b²), pointing outwards. Their depth fluctuations
vanish since both speeds have the same sign and Δm = 0. The central and closing
speeds are ±a and ±b respectively, giving central depths a²−λ₂p ≥ a²/2
and exterior depths b²+λ₂p, since M′ ≥ p/a².

## A sufficient bound for arbitrary initially wet grids

For every finite periodic grid with positive depths and all exact faces wet, both
updates have strictly positive depths if λ₁M ≤ 1/50 and λ₂M′ ≤ 1/2. These state
bounds imply the same wave CFL bounds by S ≤ M at each step. We claim no converse
or sharpness.

**Second-step criterion.** For any grid of positive depths at state CFL ≤ 1/2 it suffices that

    u_R − u_L ≤ 4(c_L + c_R)   whenever u_L < 0 < u_R.                 (*)

Use the [sharp-limit calculation](ROE_WET.md#sharp-limits) in units of target
sound speed, with outward target velocity u = ±y (y ≥ 0), neighbour sound speed r,
jump d, x = rd/(1+r) and outward Roe velocity w = u+x. Set

    D = face depth fluctuation / (target depth × target sound speed),
    b = √((1+r²)/2),    k = (1+r)/(2b),    F = b(2−r) ≤ √2.

Hold u and r fixed. For w ≤ −b the loss D = (1+r)(rw−u) increases up to
w = −b, where it agrees with the split formula on −b ≤ w ≤ b,

    D = (b−w)(1−b²+kx) = k(b−w)[F−u−(b−w)].

Since D = 0 for w ≥ b, the quadratic bound D ≤ k max(F−u,0)²/4 holds without
wetness. For y ≤ √2, summing gives at most 1+y²/2 ≤ 1+y since k ≤ 1. Otherwise
the +y face contributes ≤ 0. On the −y face (w = x−y) we need D < 2(1+y).
Below the split interval D = (1−r²)y + r(1+r)x. Thus for x ≤ 0 we have
D ≤ y there and D ≤ 2b max(1−b²,0) ≤ 1 on the split interval.

For x > 0 and D > 0, now fix x and r and vary y. At w = −b the ratio is

    R(x) = D/(1+y) = 2b(1−b²+kx)/(1+x+b).

Below this boundary, t = −b−w ≥ 0 adds (1−r²)t to the numerator and t to the
denominator since y = x+b+t. The ratio is a weighted average of R(x) and 1−r².
On the split interval D > 0 gives x > b(r−1). Thus 1+x ≥ b, immediately for
r ≤ 1 and for r ≥ 1 because F = b(2−r) ≤ F(1) = 1. Cross-multiplying gives

    (b−w)/(1+x−w) ≤ 2b/(1+x+b)    since (b+w)(1+x−b) ≥ 0.

Multiplying by 1−b²+kx > 0 gives D/(1+y) ≤ R(x) in the split case. Hence
in both cases D/(1+y) ≤ max(1−r², R(x)). Without wetness we cannot replace
x by 2r in R(x).

Now R(x) < 2 iff (r−1)x < 2+2b³. Only r > 1 needs checking.
If the outward neighbour velocity d−y ≤ 0 and w ≤ −b then D = r²(d−y)+y ≤ y
directly. If d−y ≤ 0 and w ≥ −b then x ≤ ry/(1+r), hence x ≤ rb, which suffices
since r(r−1) < 2b². For d−y > 0, (*) gives x ≤ 4r, including under reflection.
By Cauchy–Schwarz b ≥ 2(1+3r)/9, so

    2+2b³−4r(r−1) ≥ (2/9)[(3r+1)(r−3)² + 1] > 0.

Thus the total loss rate per unit depth is strictly below twice the state speed
maximum, since 1+y times the target sound speed is at most that maximum.

**First step.** Write λ = λ₁. By the [one-face audit](ROE_WET.md#audit-of-the-15-bound)
each depth fluctuation into a cell of depth h is ≤ (5/2)Mh, so h′ ≥ 9h/10.
Fix a face and put ℓ = c_L, r = c_R, P = ℓ+r, A = −u_L, B = u_R.
We need only consider A′,B′ > 0, defined likewise from the updated velocities.
It suffices to show A′+B′ < 4√(9/10) P.

Write E for apdq at L's left face and G for amdq at R's right face.
Before adding the shared face fluctuations the outward momenta are
Aℓ² + λ E_m and Br² − λ G_m. We have

    λ E_m ≤ (|A|+2ℓ)ℓ²/20.

If both speeds are nonpositive E vanishes. If both are nonnegative, E_m is a
physical flux difference, so by λ(|A|+ℓ) ≤ 1/50,

    λ E_m ≤ λℓ²(A²+ℓ²/2) ≤ ℓ²(|A|+ℓ)/50.

For split speeds s₁ < 0 < s₂, E_m = s₂ E_h ≤ 0 if E_h ≤ 0. If E_h > 0,
reflect the left face to point outwards. The speeds become (−s₂,−s₁), so
u = A/ℓ and b−w = s₂/ℓ in the split formula. Thus F−u−s₂/ℓ > 0, giving
s₂ ≤ √2 ℓ−A. Apply λ E_h ≤ ℓ²/20. Reflection negates both speed and depth
coefficient of each wave, preserving their product but negating the momentum
fluctuation (one more speed factor).
Thus G reflects to apdq with momentum −G_m, giving λ(−G_m) ≤ (|B|+2r)r²/20.
Consequently, before adding the shared face contribution, the left numerator
is at most ℓ²(21 A⁺/20 + ℓ/10), where A⁺ = max(A,0), and similarly for m′_R.

* **|w| ≤ β.** The shared face changes −m′_L by β−w times its change in h′_L.
  A depth loss cannot increase that numerator. A gain mixes in velocity β−w
  with positive weights, since the depth before this contribution is ≥ 9ℓ²/10.
  Hence

      A′ ≤ max(β−w, 7 A⁺/6 + ℓ/9) ≤ (7/6)(max(2r,β)−w) + ℓ/9.

  The last step uses A = r(A+B)/P−w < 2r−w by initial wetness.
  For B′ swap ℓ,r and negate w. Since max(2r,β)+max(2ℓ,β) ≤ 3P
  (β ≤ P), the sum is ≤ (7/2+1/9)P.

* **w < −β.** R receives nothing at this face. Thus B′ > 0 forces
  B+(|B|+2r)/20 > 0, so B > −r/8. Also B = ℓ(A+B)/P+w < 2ℓ−P/2
  since β ≥ P/2. Hence r < 4ℓ, |B| ≤ 2P, and A⁺+B⁺ ≤ 17P/8
  by A+B < 2P and B < 2ℓ. The shared face adds at most the right momentum
  flux times λ to −m′_L. Using λ(|B|+r) ≤ 1/50 and r² < 16ℓ² gives

      λr²(B²+r²/2) ≤ r² max(|B|,r/2)/50 ≤ 32Pℓ²/50.

  Dividing by the depth lower bounds gives

      A′+B′ ≤ (7/6 · 17/8 + 1/9 + 32/45)P.

  The case w > β follows by reflection.

Both bounds are below 4√(9/10) P, proving (*) for the second input.

## Evidence and limits

    UV_OFFLINE=1 uv run python research/milestone-sw/roe_steps.py

[The script](roe_steps.py) checks five first steps against the [unedited vendored
step via the exact bridge](../../tests/sw_corpus.py) and `replay.step` on the
[parsed spec](../../specs/shallow-water/broken-shallow-water-roe-order1.json),
both rows in every cell. It checks all jump signs without approximating roots.
For t = 14/85 and 402/80401 all second-input roots are rational too, so it checks
both implementations again at state CFL 1/2. At 14/85 the second wave CFL is
1526855/3550394 and h″₁ = 58833511/132224725.

These finite checks are separate from the proofs about the formulas. A short
floating-point search over unequal depths and velocities found no
counterexample at 1/2 then 1/2 and gives no guarantee there.

The [two-step proof](ROE_HALF.md) settles the **1/2 then 1/2** question
even when the first step destroys exact wetness. It gives no guarantee
for floating-point updates. The [interval certificate in ROE_LATER](ROE_LATER.md)
shows that a third step can give cell 1 negative depth even with state
CFL < 1/2 on each of the three inputs.
