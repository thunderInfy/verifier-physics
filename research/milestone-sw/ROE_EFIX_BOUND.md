# Roe with a Harten-Hyman fix keeps every depth positive: the exact CFL limits

`ROE_EFIX.md` measured that Roe's scheme with either fix of Harten and Hyman never empties a cell at CFL ≤ 1/2. Here we
prove it for a whole run, on any number of cells, and find the largest limit for which it is true.

**Setting.** 1D shallow water, flat bottom, order 1, real arithmetic (no rounding), g = 1 (scale h by g for other g),
all depths > 0 at the start. For a face with left state (hL, uL) and right state (hR, uR):
- û = (√hL uL + √hR uR)/(√hL + √hR), ĉ = √((hL + hR)/2), speeds l₁ = û − ĉ and l₂ = û + ĉ;
- a₁, a₂ = (Δh ∓ √(hL hR) Δu/ĉ)/2, with Δ = right − left;
- δₖ = max(0, lₖ − lₖ(L), lₖ(R) − lₖ), where lₖ(L), lₖ(R) are the same speed in the left and right cell;
- where |lₖ| < δₖ: qₖ = δₖ for hh1 and qₖ = (lₖ²/δₖ + δₖ)/2 for hh2. Otherwise qₖ = |lₖ|;
- depth flux F = (hL uL + hR uR)/2 − (q₁a₁ + q₂a₂)/2.

These fixes use the two cell states only. LeVeque's form of the fix uses the middle state of the Roe solver instead. Its
depth can be negative, and then the root in its wave speed fails. The fix in Clawpack's Fortran solver is of that kind
(`ROE_EFIX.md`, section 1). Nothing here applies to it.

S is any number ≥ |u| + √h in every cell concerned. The CFL number of a step is C = S dt/dx.

## 1. Results

Let κ₁ = 3/2, and κ₂ = max over 0 ≤ t ≤ 1 of K(t)/8, where

    K(t) = 9 + 5t² − 2t³ − t²(1 + t)(3 − t)/√((1 + t²)/2).

κ₂ = 1.125415529…, reached only at t* = 0.119023333…, the one root in (0, 1) of
2(1 + t²)³(5 − 3t)² = (6 + 6t − t² + 4t³ − 3t⁴)².

**One face.** For all depths > 0 and all velocities, with κ = κ₁ for hh1 and κ₂ for hh2,

    F < hL (κS + (2 − κ)uL)/2,        −F < hR (κS − (2 − κ)uR)/2.

**Bound A.** F < S hL and −F < S hR, for both fixes. (From the line above: κ < 2 and |uL|, |uR| < S.)

**Bound B.** A cell b between a and c has F(b,c) − F(a,b) < κ S h_b. The constant κ is the exact supremum for each fix.
It is never reached.

**Whole run.** If every step has C ≤ 1/κ, every depth stays positive, for any number of cells and steps, any dt/dx that
varies from step to step, on a periodic row or with ghost cells whose states satisfy the same speed bound S.

| fix | κ | largest CFL that keeps every depth positive | also at the limit itself? |
|---|---|---|---|
| hh1 | 3/2 | 2/3 | yes |
| hh2 | 1.125415529… | 0.888560690… | yes |

**Positive depths do not mean that the run finishes.** With hh2 the time steps can shrink to nothing, and the run then never
reaches its final time. In `ROE_EFIX.md`, of 1000 random wet pairs at CFL 1/2, 36 hh2 runs do that by time 40, and none
empties a cell. With hh1 we have seen no such run in many digits, but the theorem does not exclude it (section 6).
For two cells [ROE_HH1_TIME.md](ROE_HH1_TIME.md) excludes it as long as the depths stay bounded.

Above the limit there is data for which one step gives a negative depth. In particular the limit for hh2 is a little
below 8/9: at CFL 8/9 a step can fail (section 5). At CFL 1/2 both fixes keep the depths positive, with room to
spare; Bound A alone gives C ≤ 1/2, because its inequality is strict.

*Proof of the consequences.* The reflection x → −x swaps the two cells of a face, changes the sign of both velocities,
swaps the waves, and keeps S and each qₖ. It turns −F(a,b) into a flux whose left state is (h_b, −u_b). This gives the
second one-face inequality from the first. Adding the two for the faces of b, the terms in u_b cancel:
F(b,c) − F(a,b) < κ S h_b. So h_b⁺ = h_b − (dt/dx)(F(b,c) − F(a,b)) > h_b(1 − κC) ≥ 0. Repeat for each step. ∎

## 2. What has to be proved

Scale so that hL = 1, and write t = √hR > 0, u = uL, v = uR, c = ĉ = √((1 + t²)/2), d = v − u. Also

    e = d/(1 + t),   a = −û,   N = e + a,   z = td/c,   k = c − t,   n = 2c − t,   j = 1 − 2t + t²/c,   W = S − u.

Then u = −a − te and v = e − a. Facts used throughout:
- (W) S ≥ 1 + |u| and S ≥ t + |v| give W ≥ 1, W ≥ 1 − 2u = 1 + 2a + 2te, W ≥ t + v − u = t + (1 + t)e and
  W ≥ t − v − u.
- (c) 1 + t ≤ 2c and 2t ≤ 2√2 c. For t ≤ 1: t ≤ c ≤ 1, c ≤ (3 + t²)/4, c ≤ (2 + t²)/(2√2), and j ≥ (1 − t)² ≥ 0.
  For t ≥ 1: 1 ≤ c ≤ t.

Put mₖ = (qₖ − lₖ)/2 ≥ 0 and pₖ = (qₖ + lₖ)/2 = mₖ + lₖ ≥ 0. Because uR hR − uL hL = l₁a₁ + l₂a₂,

    F = u + M/2 = t²v − p₁a₁ − p₂a₂,     M = m₁(1 − t² + z) + m₂(1 − t² − z),     2a₂ = t² − 1 + z.        (1)

The one-face inequality is the same as **M < κW**. We prove it case by case. In terms of l and δ:

    hh1:  m = −l if l ≤ −δ,  0 if l ≥ δ,  (δ − l)/2 between;
    hh2:  m = −l if l ≤ −δ,  0 if l ≥ δ,  (δ − l)²/(4δ) between.

So m(hh2) ≤ m(hh1), and p likewise. For hh1, m = max(0, −l, (δ − l)/2). For hh2, m ≥ −l and p ≥ l. "Wave k goes left"
means lₖ ≤ −δₖ, "goes right" lₖ ≥ δₖ, and otherwise it is "fixed".

**Which cell gives δ, when d > 0.** From the definitions, l₁ − l₁(L) = te + 1 − c, l₁(R) − l₁ = e + k,
l₂ − l₂(L) = te + c − 1, l₂(R) − l₂ = e − k.
- t ≤ 1: δ₁ = e + k and δ₂ = max(0, e − k). For wave 1, the difference is e(1 − t) + 2c − 1 − t ≥ 0. For wave 2, if
  te > 1 − c then e(1 − t) ≥ (1 − c)(1 − t)/t ≥ 2c − 1 − t, the last step because it says 2c² ≥ c(1 + t).
- t ≥ 1: δ₁ = max(0, te + 1 − c) and δ₂ = te + c − 1. For wave 2 the difference is (t − 1)e + 2c − 1 − t ≥ 0. For
  wave 1, if e > t − c then (te + 1 − c) − (e + k) ≥ (t − 1)(t − c) + 1 + t − 2c = c(2c − 1 − t) ≥ 0.

## 3. Every case except the last

### Case 1: d ≤ 0. Then M ≤ W for both fixes.
*First m₁ ≥ m₂.* If t < 1, then δ₂ = 0, so m₂ = max(0, −l₂) ≤ max(0, −l₁) ≤ m₁. If t ≥ 1, then δ₁ = 0 and
m₁ = max(0, c − û), and for hh1 (so for hh2 too) m₂ is at most the largest of 0, −l₂, −(u + 1)/2, (v + t)/2 − û − c. The
third is positive only for u < −1, and then c − û ≥ 1 − u since û ≤ u. For the fourth: if v ≤ 0 it is at most c − û since
v + t ≤ 4c; if v > 0 then û ≥ v and it is at most (t − v)/2 − c < 0.

As z ≤ 0, M ≤ (m₁ + m₂)(1 − t²). For t ≥ 1 this is ≤ 0. Let t < 1, D = 1 − t², p = −u, r = −v = p + s with s ≥ 0. Then
aD = (1 − t)(p + tr) = Dp + t(1 − t)s, and W ≥ 1, 1 + 2p, t + 2p + s.

(i) *2aD ≤ W when a ≥ 0.* If p ≥ 0, the left side is ≤ 2p + s/2. If p = −P < 0, then a ≥ 0 gives s ≥ P(1 + t)/t, and
(t + 2p + s) − 2aD = t − 2t²P + s(1 − 2t + 2t²) ≥ t + P(1 − t + 2t³)/t − 2t²P = t + P(1 − t)/t > 0.

(ii) *(a + c)D ≤ W.* Note cD ≤ (1 − t²)(3 + t²)/4 ≤ 3/4. Let θ = t(1 − t) ≤ 1/4, so θ(1 − t) ≤ 4/27 < 1/4. If p ≥ 0, W is at
least (1 − θ)(1 + 2p) + θ(t + 2p + s) = 2p + θs + 1 − θ(1 − t). If p < 0, W is at least
(1 − θ) + θ(t + 2p + s) = 2θp + θs + 1 − θ(1 − t), and D ≥ 2θ. Both are at least Dp + θs + cD.

It is enough to bound (m₁ + m₂)D for hh1, where m₁ is the largest of 0, a + c, (1 + p)/2, (a + e + n)/2.
- m₂ = 0: for m₁ = a + c use (ii); for (1 + p)/2 note W ≥ 1 + p. The last is ≤ a + c if a ≥ 0 (as e ≤ 0), and if a < 0
  it is ≤ c, and cD ≤ 3/4.
- m₂ = a − c > 0: for m₁ = a + c use (i). The last option is ≤ a + c. If m₁ = (1 + p)/2 ≥ a + c, then
  m₁ + m₂ ≤ 1 + p − 2c ≤ W.

### Case 2: d > 0, t ≥ 1. Then M ≤ W, except that hh1 has M ≤ √2 W in 2b.
Write E = te > 0. The coefficient of m₂ in M is ≤ 0, and 2a₂ = Z with Z = (1 + t)(t − 1 + E/c) ≥ 0.

**2a, wave 1 goes left.** p₁ = 0, so 2F = 2t²v − p₂Z. We show 2F ≤ S + u, which is M ≤ W. The case means û ≤ c and
û ≤ 2c − 1 − E. Recall S + u ≥ 1 and S + u ≥ t + v + u.

*û = w ≥ 0.* With p₂ ≥ l₂ = w + c and 1 + t² = 2c²,

    2F ≤ G(w) = 2c²w + (t − 1)E − (t² − 1)c − w(1 + t)E/c.

E ≤ 2c − 1, so G(0) = (t − 1)(E − (t + 1)c) ≤ 0. G is linear in w.
- E ≤ c − 1: G(c) = 2c − 2E, so G(w) ≤ 2w(1 − E/c). And S + u ≥ t + 2w + e − E, which is larger, since
  t − E ≥ t − c + 1 > 0.
- E ≥ c − 1: w ≤ b = 2c − 1 − E. As a function of E on [c − 1, 2c − 1], G(b) is convex, with values 2 and ≤ 0 at the ends,
  so G(b) ≤ 2b/c and G(w) ≤ 2w/c. If w ≤ c/2 this is ≤ 1. If w > c/2, S + u ≥ t + 2w − E ≥ t + 3w − 2c + 1, and
  t − 2c + 1 + w(3 − 2/c) ≥ t − c/2 > 0.

*û = −a < 0.* If v ≤ 0, F ≤ 0. If wave 2 goes left, a ≥ E + 2c − 1 > e, so v < 0. Otherwise use p₂ of hh2 (the smaller
one): it is π(l₂) with l₂ = c − a, where π(l) = (δ₂ + l)²/(4δ₂) up to l = δ₂ and π(l) = l after, so π′ = min(1, (δ₂ + l)/(2δ₂)).
Let Ψ(a) = 2t(E − ta) − π(c − a)Z ≥ 2F; Ψ′ = −2t² + π′Z, and Z ≤ 2(c(t − 1) + E) by 1 + t ≤ 2c.
- E ≤ 2c − 1: Z ≤ 2c(t + 1) − 2 ≤ 4c² − 2 = 2t², so Ψ′ ≤ 0 and Ψ(a) ≤ Ψ(0) ≤ G(0) ≤ 0.
- E > 2c − 1: the case requires a ≥ a₀ = E − 2c + 1 > 0. There l₂ < δ₂ and π′ ≤ (2c − 1)/(E + c − 1). The ratio
  (c(t − 1) + E)/(E + c − 1) is between 1 and its value at E = 2c − 1, which is (c(t + 1) − 1)/(3c − 2) ≤ t²/(3c − 2). As
  2c − 1 ≤ c² ≤ t² and 2c − 1 ≤ 3c − 2, π′Z ≤ 2t². So Ψ(a) ≤ Ψ(a₀), and

      Ψ(a₀) ≤ (2c − 1)[2t − (2c − 1)(1 + t)(t + 1 − 1/c + a₀/c)/(3c − 2 + a₀)].

  The last fraction is between its values at a₀ = 0 and a₀ → ∞. For ∞ the subtracted term is (2 − 1/c)(1 + t) ≥ 2t, because
  (1 + t)/c ≤ 2. For 0 it is that same number times (c(t + 1) − 1)/(3c − 2), and this factor is ≥ 1 because

      c(2 − t) ≤ 1.                                                                                        (2)

  (2) is clear for t ≥ 2. For t = 1 + s, 0 ≤ s ≤ 1, 2c²(2 − t)² = (1 − s²)² + (1 − s)² ≤ 2. So Ψ(a₀) ≤ 0.

**2b, wave 1 does not go left.** If it goes right, m₁ = 0 and M ≤ 0. Let it be fixed; then δ₁ = E + 1 − c, δ₁ − l₁ = 1 − u
and δ₂ − l₂ = −1 − u.
- hh1: m₁ = (1 − u)/2 and m₂ ≥ (−1 − u)/2, so M = (m₁ + m₂)(1 − t²) + (m₁ − m₂)z ≤ z ≤ √2 d < √2 W.
- hh2: let P = −u; P > −1 since l₁ < δ₁. m₁ = (1 + P)²/(4δ₁). For P ≥ 1, m₂ = (P − 1)²/(4δ₂) (l₂ > −δ₂ follows from
  l₁ > −δ₁); for P < 1, m₂ ≥ 0. By (2), t − 1 ≥ 1 − 1/c, so E/c − (t − 1) ≤ δ₁/c and E/c + (t − 1) ≥ δ₂/c. So for P ≥ 1,
  M ≤ (1 + t)((1 + P)² − (P − 1)²)/(4c) = (1 + t)P/c ≤ 2P < W. For P < 1, M ≤ (1 + P)²/2, which is ≤ 1 for P ≤ 0 and
  ≤ 1 + 2P for 0 ≤ P ≤ 1.

### Case 3: d > 0, t < 1
Now δ₁ = e + k, δ₂ = max(0, e − k), δ₁ − l₁ = N + n, and e − k − l₂ = N − n. As δ₁ ≥ δ₂, wave 1 goes right only if
wave 2 does. The case conditions in these letters: wave 1 goes left ⇔ a ≥ e − t; wave 2 goes left ⇒ a ≥ e + t.
If wave 2 goes right, a ≤ c and N ≤ n. If wave 2 is fixed, N > n and e > k. We use

    1 − t² + z = (1 + t)((t/c)(e + k) + j),        1 − t² − z = (1 + t)(j − (t/c)(e − k)).                      (3)

**3a, both go left: M ≤ W.** p₁ = p₂ = 0 and F = t²v with v = e − a ≤ −t < 0. So M = 2F − 2u < −2u ≤ W − 1.

**3b, wave 2 goes right, wave 1 left: M ≤ W.** M = (a + c)(1 + t)(1 − t + te/c), with e ≤ a + t and e ≤ n − a.
- a ≤ 0: M ≤ c(1 − t²) + t(1 + t)e ≤ tW + c(1 − t²) − t², and c(1 − t²) − t² ≤ 3/4 − 3t²/2. If that is negative,
  M ≤ tW. If not, M ≤ (3/4 + t − 3t²/2)W ≤ (11/12)W.
- a > 0: (1 + 2a + 2te) − M = 1 − c(1 − t²) + a(1 + t²) + te(1 − t) − te(1 + t)a/c. The last term is at most
  2t(n − a)a ≤ (4ct − 2t²)a ≤ 2c²a = (1 + t²)a. So the difference is ≥ 1/4.

**3c, wave 2 goes right, wave 1 does not go left.** If wave 1 goes right, M = 0. Let it be fixed, so a < e − t,
N < 2e − t, N > −n.

*hh1: M < 3W/2.* m₁ = (N + n)/2 ≤ n. With y = (1 + t)e ≤ W − t, M ≤ (1 − t²)n + (tn/c)y. For any P, Q ≥ 0,

    P + Qy ≤ max(Q, P + Q(1 − t)) · W,                                                                        (4)

since W ≥ 1. Here Q = 2t − t²/c ≤ 2t − t² ≤ 1, and P + Q(1 − t) = (1 − t)(2c(1 + t) + t − t² − t²/c), which with
c ≤ (2 + t²)/(2√2) and c ≤ 1 is at most (2 − t² − t⁴)/√2 + t − 3t² + 2t³ < 1.4143 + f, f = t − 3.7t² + 2t³. For
t ≤ 0.3, f ≤ t − 3.1t² ≤ 1/12.4 < 0.081. For t ≥ 0.3, 1 − 3.7t + 2t² is convex and ≤ 0.07 at both ends, and it is negative
for t ≥ 0.34, so f < 0.03. The sum is below 1.4953.

*hh2: M ≤ 9W/8.* M = (N + n)²(1 − t² + z)/(4(e + k)), convex and increasing in N for N > −n. We use W only through (W).
- *e ≥ c.* By (3) M decreases in e. At e = c it is (1 + t)(N + n)²/(4n). For N ≤ 0 that is ≤ (1 + t)n/4 < 1. For N ≥ 0, add
  (1 + t) times W ≥ 1 + 2N − 2(1 − t)e and 2(1 − t) times W ≥ t + (1 + t)e: (3 − t)W ≥ (1 + t)(1 + 2N). M is convex
  in N, so compare at N = 0 and N = n. At 0 we need n(3 − t) ≤ 9/2, true as n ≤ √2. At n we need
  n(3 − t) ≤ (9/8)(1 + 2n), that is n(3/4 − t) ≤ 9/8, true for the same reason.
- *e < c.* At N = 2e − t, m₁ = e + k = a + c: the formula of 3b, whose conditions hold there (N ≤ n, a = e − t < c). If
  e ≤ t, all our a are ≤ 0 and M is at most its value there, which 3b bounds by max(1, t + (1 + t)e) ≤ W. If e > t, look
  at a = 0, that is N = e. With g = e + k ≥ c, (g + c)²/(4g) = (g + 2c + c²/g)/4 ≤ (g + 3c)/4 ≤ (5c − t)/4, so
  M ≤ P + Qy with P = (1 − t²)(5c − t)/4, Q = t(5c − t)/(4c) ≤ (5t − t²)/4 ≤ 1, and

      P + Q(1 − t) ≤ (5c(1 − t²) + (1 − t)(4t − 2t²))/4 ≤ (3.536 + 4t − 5.76t²)/4 < 1.06.

  As in (4), M ≤ (9/8)max(1, t + (1 + t)e) at a = 0, hence for a ≤ 0 too. That maximum is ≤ 1 + 2te because e ≤ 1. For
  0 ≤ a ≤ e − t, M is convex in a, and M ≤ (9/8)(1 + 2a + 2te) at both ends (3b at the upper one), so everywhere.

**3d, wave 2 fixed, wave 1 goes left: M ≤ W − 3/4.** Here −t < v ≤ t and p₁ = 0, so 2F = 2t²v − p₂(1 + t)((t/c)(e − k) − j).
Now δ₂ + l₂ = v + t, so p₂ = (v + t)/2 for hh1 and (v + t)²/(4(e − k)) for hh2, and N ≥ n says e − k ≥ (v + t)/2. For both
fixes the term subtracted increases with e (j ≥ 0), and at e − k = (v + t)/2 it is the same for both. So

    2F ≤ Φ(v) = 2t²v − (1 + t)(v + t)(t(v + t)/(2c) − j)/2.

Φ is concave, and Φ′(t) = 2t² − (1 + t)(t²/c + 2t − 1)/2 ≥ 2t² − (2t² + 2t² + t − 1)/2 ≥ 0. So Φ(v) ≤ Φ(t) = t − t² ≤ 1/4 for
v ≤ t. So M = 2F − 2u ≤ 1/4 + (W − 1).

## 4. The last case: both waves fixed, 0 < t < 1 (3e)

Here n < N < 2e − t. This is where both constants come from.

**hh1.** M = N(1 − t²) + nz. By (W), N ≤ (W − 1)/2 + (1 − t)e. With y = (1 + t)e ≤ W − t and tn/c = 2t − t²/c,

    M ≤ (1 − t²)(W − 1)/2 + ((1 − t)² + tn/c) y < κ₁(t) W,      κ₁(t) = 3/2 − t²(1/c − 1/2) < 3/2.

**hh2.** Putting (3) into M,

    M = (1 + t){ tnN/c + (j/4)[ (N + n)²/(e + k) + (N − n)²/(e − k) ] }.                                          (5)

As j ≥ 0, M is convex in (N, e) for e > k (each square over a positive linear term is convex).

*Fix W.* The allowed (N, e) lie in the polygon n ≤ N ≤ 2e − t, e ≤ (W − t)/(1 + t), N ≤ (W − 1)/2 + (1 − t)e. A convex
function on a polygon is largest at a corner. A corner on N = n is the edge of 3c (there e ≥ c), so M ≤ 9W/8. A corner
on N = 2e − t is the edge of 3d, so M ≤ W. (Both proofs used W only through (W), so they hold at the corners.) The one
other possible corner is

    e = (W − t)/(1 + t),   N = (W − 1)/2 + (1 − t)e.                                                             (6)

*Now let W vary.* Along the line (6), M is a convex function f(W). At W = 1, N = (1 − t)²/(1 + t) < 1 ≤ n, so the line is
outside the region n ≤ N ≤ 2e − t there. The region is convex, so the line enters it at some W₀ > 1, on one of the two edges,
where f(W₀) ≤ 9W₀/8. A convex function rises no faster than its slope at infinity, and by (5) with
N′ = (3 − t)/(2(1 + t)), e′ = 1/(1 + t), that slope is

    tn(3 − t)/(2c) + j(3 − t)²/8 = K(t)/8.

So M ≤ 9W₀/8 + (K(t)/8)(W − W₀). As K(t)/8 ≤ κ₂ and 9/8 < κ₂, M < κ₂W. ∎

**The constant κ₂.** K(0) = K without the terms in t = 9. For t > 0, K′(t) = 0 is
2c³(10 − 6t) = 6 + 6t − t² + 4t³ − 3t⁴; both sides are positive on (0, 1), so squaring loses nothing and gives the equation of
section 1. It has exactly one root in (0, 1) (Sturm's theorem, exact arithmetic, in the script). K′ > 0 just above 0 and
K′(1) < 0, so the root is the maximum. That κ₂ > 9/8 can be seen by hand: at t = 1/7, c = 5/7 and
K = 9 + 5/49 − 2/343 − 32/343 = 9 + 1/343.

## 5. The limits cannot be raised

Take cells a = b = (1, −V) and c = (t², V + 1 − t), so S = V + 1. The flux F(a,b) is −V. For 0 < t < 1 and V large the
right face is in case 3e on the line (6), with W = 2V + 1, so its flux divided by V tends to −1 + κ(t), where
κ(t) = κ₁(t) for hh1 and K(t)/8 for hh2. So the loss of cell b divided by S h_b tends to κ(t) as V → ∞.
- hh1: κ₁(t) → 3/2 as t → 0. The loss is 1.49980810 at t = 0.01, V = 10⁴ and 1.49999809 at t = 0.001, V = 10⁶.
- hh2: t = t*. The loss is 1.12531944 at V = 10⁴ and 1.12541457 at V = 10⁶.

So for any C > 1/κ some start of this family has h_b⁺ < 0 after one step. An exact example for hh2, with rational numbers
only: t = 1/7, V = 10⁴, C = 8/9. The new depth is negative, about −2.381e-4.

These starts are far from wet: the two sides separate at speed 2V. For wet pairs alone the limits could be larger. We did
not look for them.

## 6. What this does not give: the run may still not reach its final time

Positive depths do not stop the time steps from shrinking. With dt = C dx/S, the total time is finite if S grows fast
enough. That is what hh2 does in `ROE_EFIX.md` (equal depths, velocities −V, V with √h < V: total time < 2/d₀,
d₀ = V − √h). The theorem holds there at every step, and the run still never passes a finite time. Both are in Lean:
[hh2-run-lean](../next-paper/hh2-run-lean/RESULTS.md).

For hh1 the question is still open in general. For two cells with ghost copies and C ≤ 2/3 a stop needs unbounded depth
([ROE_HH1_TIME.md](ROE_HH1_TIME.md), a proof by hand with computer help). What else is known:
- If S stays bounded, time does not stop. So a stop needs speeds that grow without bound.
- Equal depths and opposite velocities do not do it: the speed is constant (`ROE_EFIX.md`).
- Measured: 48 random rows of 2 to 4 cells with ghost copies, 200 digits, CFL 1/2, 120 steps. With hh1 S never exceeds
  1.198 times its start value. With hh2, on the same starts, it grows more than tenfold in 13.

In binary64 the speeds of some hh1 pairs do seem to blow up once the depths are tiny. We ran two of those starts again in 400
digits for 400 steps: (h, u) = (0.00048, −9.8749), (0.00041, 12.3132) and (0.00128, −1.3124), (0.00392, 1.2483), with ghost
copies, at CFL 1/2. S never passed 1.003 times its start value, and both velocities settled at a constant, so there the blow-up
was rounding. (The script repeats both with `--long`, under 10 s more.) The wave strengths have size S√h and the flux only
S h, so rounding eats the result as h → 0. The theorem is about real arithmetic; in floating point a nearly dry cell can get a
negative depth below the limit.

## 7. How it would go in Lean

Done for hh1: the one-face inequality, the whole run at CFL 2/3 and a failing step for every CFL number above 2/3 are in
[hh1-run-lean](../next-paper/hh1-run-lean/RESULTS.md), which also says where that proof leaves this page. Done for hh2, with
1/κ₂ in place of 2/3: [hh2-run-lean](../next-paper/hh2-run-lean/RESULTS.md). There the flux of the scheme is defined by cases.
The one-line formula in the problem file has the same value at every face where it is defined, but it divides 0 by 0 where a
wave has l = d = 0, so the run is a theorem about the scheme and about the file only with that qualification.
The plan below was written before both proofs.

State the one-face inequality for x = √hL, y = √hR > 0 and c > 0 with 2c² = x² + y², so that no square root is left
except c, and S with S ≥ x + |u|, S ≥ y + |v|. Scale to x = 1 or keep it homogeneous.
1. *Flux to M:* identity (1), by `field_simp` and `ring`, with 2c² = 1 + t².
2. *Which cell gives δ:* four inequalities, each from 1 + t ≤ 2c. Then `max` and `|·|` are gone, by `split_ifs` or `max_cases`.
3. *Cases 1, 3a, 3b, 3d, 2b and hh1 in 3e:* polynomial inequalities. Each comes with its multipliers above, so `nlinarith` with
   the products named should do. (1/c is removed by multiplying by c.)
4. *2a:* linear in w, then convex in E, then monotone in a. Use chords and difference quotients, not derivatives.
5. *3c:* chord inequalities in N, then one-variable polynomial bounds on [0, 1].
6. *hh2 in 3e:* the hardest. Convexity enters twice. For squares over linear terms use (X + Y)²/(p + q) ≤ X²/p + Y²/q. This is
   also how to avoid "slope at infinity": on (6), M(W) ≤ M(W₀) + (W − W₀)·K(t)/8 is this inequality applied to both squares.
7. *κ₂:* define it as the supremum of K/8 on [0, 1]. The theorem needs only K(t)/8 ≤ κ₂ and κ₂ > 9/8 (t = 1/7). The decimals
   need a separate enclosure.
8. *Whole run:* reflection, sum over two faces, induction on steps, as for HLL.
hh1 alone needs neither 6 nor 7 and gives CFL 2/3, so it is the natural part to start with.

## 8. What stands on what

- *Proved in Lean, for hh1:* the one-face inequality, the whole-run statement (at CFL 2/3 too), and that 2/3 cannot be raised
  ([hh1-run-lean](../next-paper/hh1-run-lean/RESULTS.md)).
- *Proved in Lean, for hh2:* the one-face inequality, the whole run of the scheme (at CFL 1/κ₂ too), that 1/κ₂ cannot be
  raised, that κ₂ is attained, and 0.88856 < 1/κ₂ < 0.88857 ([hh2-run-lean](../next-paper/hh2-run-lean/RESULTS.md)).
- *Proved by hand, not stated in Lean:* Bounds A and B, for both fixes; for hh1 the bounds M ≤ W of single cases, where Lean
  has only M < 3W/2; in 3d the stronger M ≤ W − 3/4. The densest steps are 3c for hh2 and 2a for û < 0. Another AI
  session on our team checked every case by hand. A further one, from a different model family, derived the bounds by
  another route without sight of this proof and got the same two constants. No one outside the team has checked it.
- *Exact arithmetic on a computer:* that K′ has one root in (0, 1), the decimals of κ₂ and t*, the example at CFL 8/9.
- *Measured, as support only:* `uv run python -B research/milestone-sw/roe_efix_bound.py` (about 40 s) tests the bound of
  every case on 6 million random pairs and repeats the tightest in 60 digits. No bound fails. It also prints the numbers of
  sections 5, 6 and 9.
- *Open:* whether time can stop with hh1 (for two cells only if the depth is unbounded, [ROE_HH1_TIME.md](ROE_HH1_TIME.md));
  the best limits for wet pairs only.
- *Not covered:* order 2, dry cells, a bottom that is not flat, other fixes, floating-point arithmetic.

## 9. Two more tests

**Shifted double rarefaction.** Two cells with ghost copies, velocities W − V and W + V. With W = 0 and equal depths the flux
at the middle face is 0 for every q, so the first step would test nothing. Start A: depths 1 and 10⁻⁴, W = 0.495, V = 10⁴,
close to the family of section 5. Start B: depths 1 and 1/4, W = 1, V = 3. Smallest depth after 1 step / within 20 steps, in
60 digits; a negative value ends the run, at step 1 or at the step in brackets. Binary64 ends every run at the same step.

| start | fix | 0.66 | 0.67 | 0.888 | 0.889 | 1 |
|---|---|---|---|---|---|---|
| A | none | 1.0e-04 / −2.0e-06 (10) | 1.0e-04 / −4.6e-07 (10) | 1.0e-04 / −1.7e-05 (5) | 1.0e-04 / −1.7e-05 (5) | −4.9e-09 |
| A | hh1 | 1.0e-02 / 1.0e-02 | −4.9e-03 | −3.3e-01 | −3.3e-01 | −5.0e-01 |
| A | hh2 | 8.3e-02 / 8.3e-02 | 8.4e-02 / 8.4e-02 | 1.1e-03 / 1.1e-03 | −4.9e-05 | −1.2e-01 |
| B | none | 7.3e-02 / −7.3e-02 (2) | 7.1e-02 / −7.2e-02 (2) | 1.3e-02 / −2.2e-02 (2) | 1.2e-02 / −2.2e-02 (2) | −1.7e-02 |
| B | hh1 | 3.3e-01 / 9.7e-09 | 3.3e-01 / 6.2e-09 | 3.0e-01 / 1.4e-01 | 3.0e-01 / 1.4e-01 | 2.1e-01 / 1.3e-01 |
| B | hh2 | 1.8e-01 / 7.4e-09 | 1.8e-01 / 5.0e-09 | 1.6e-01 / 5.5e-11 | 1.6e-01 / 6.9e-11 | 1.5e-01 / −1.6e-09 (19) |

No depth is negative below the limit of its fix. Start A fails just above both limits. Start B does not (hh1 even at CFL 1):
the limits are for the worst data.

**Many cells.** 100 cells on [−5, 5], depth 0.1, velocities −3 | 3, g = 9.81 (depth 0.981 for g = 1), to time 1. Not a wet
pair. "Stall": a speed passed 10⁴ with all depths positive, and we stop. Steps and smallest depth, 60 digits:

| fix | 0.5 | 2/3 | 0.8 | 0.88 | 1 |
|---|---|---|---|---|---|
| none | stall 13, 2.0e-04 | stall 9, 1.0e-04 | stall 6, 1.8e-04 | stall 5, 1.1e-04 | stall 3, 8.4e-06 |
| hh1 | end 80, 4.6e-17 | end 60, 8.4e-19 | end 50, 1.2e-20 | end 46, 5.1e-22 | end 40, 7.8e-25 |
| hh2 | stall 22, 4.2e-07 | stall 13, 1.4e-06 | stall 9, 1.7e-06 | stall 7, 1.9e-06 | stall 3, 3.5e-05 |

In 60 digits no run empties a cell before we stop it. All hh1 runs reach time 1, also above 2/3; all hh2 runs stall before time 0.054, also
below the limit. With no fix the later sign of the depth is rounding: at CFL 0.5 it turns negative at step 19 in 60 digits and
at step 39 in 300 (`--long`), and binary64 has a negative depth at step 8 at CFL 2/3, which 60 digits do not confirm.

## 10. Earlier work (provisional)

- That a fix can help is a known remark. Pelanti, Bouchut and Mangeney (2011), section 8.1.2, on the start of our second test:
  Roe's scheme fails after a few steps even at CFL 0.1, LeVeque's form of the fix has the root problem above, and other forms
  may cure it, sometimes only for small enough CFL. This is a paraphrase of machine-read text. They give no proof and no constant.
- [Pelanti, Quartapelle and Vigevano (2001)](https://perso.ensta.fr/~pelanti/pelanti_oxford.pdf) (machine-read), for Euler,
  switch to HLLE speeds where a Roe middle state is not physical, and take positivity from there. That is a different fix.
- Einfeldt, Munz, Roe and Sjögreen (1991) do not contradict us: their proof is about the intermediate states of a linearised
  solver, for Euler, and computes no cell average.
- Monthe, Benkhaldoun and Elmahi (1999), CMAME 178, 215–232, split a transonic wave at the intermediate Roe state, a different
  fix from hh1 and hh2. They report positive depths in dam-break tests at CFL 0.95 and state CFL ≤ 1 as sufficient for
  L-infinity stability, without proof. We found no proved limit for positivity in it. (Read in full by a language-model reader;
  the statements used were checked on the page images.)
- We found no proof of a CFL limit for hh1 or hh2 elsewhere, but we have not read everything.
