# Can the total time of a run with the first Harten-Hyman fix stay finite?

**Answer: not settled. For two cells it cannot, as long as the depths stay bounded.** We have no start whose steps have a
finite sum (a "stall"), and no complete proof that there is none.

- **Theorem (two cells).** For every C in (0, 2/3] and every start with positive depths there is no stall if the largest
  depth H_k stays bounded along the run. In fact S_k ≤ √H_k + 24 S_0 + A(√H_0 + … + √H_{k−1}) with an absolute constant A.
  So a stall needs unbounded depth; √H_k = O(log k) is already too slow.
- **Corollary, no assumption on the depth.** The largest depth does not grow in a step with u_L < u_R. So there is no stall
  if u_L ≥ u_R happens at only finitely many steps.
- **Missing for two cells:** a bound on the depth over the steps with u_L ≥ u_R (section 5). **Three or more cells:** nothing
  proved. One cell is trivial: ghost copies leave it unchanged.

**Status.** The proof is by hand *with computer help*: six inequalities in two variables and two depth bounds (marked [c]) are
proved by interval arithmetic on rational numbers, without rounding. Two further AI sessions on our team refereed it. The first
rederived sections 2 to 4 and the statements of section 3, found four gaps in section 4, which are now fixed, and tested every bound
of section 4 on 1.5 million random pairs with speeds up to 1e7 and r down to 1e-7. The second rederived by hand only the repaired
parts of section 4, without the two [c] bounds of zone Z. No one outside the team has checked the proof. The repair also corrects
the lower bound of h_b⁺ in zone F. The hand part is not machine-checked. Its weakest place is section 4, zones T1, T2 and Z. No step
rests on sampling. The script is `uv run python -B research/milestone-sw/roe_hh1_time.py` (about 70 s); it prints every measured or
computed number below.

Setting: that of [ROE_EFIX_BOUND.md](ROE_EFIX_BOUND.md) with hh1, g = 1, dt/dx = λ = C/S, S = max(|u| + √h) at the start of
the step. That page proves that all depths stay positive for C ≤ 2/3.

## 1. Notation and the plan

By reflection the deeper cell b is on the left: x = √h_b ≥ y = √h_c, r = y/x, R = r². Put u = u_b, v = u_c, D = v − u,
outward speeds p = −u and q = v (so D = p + q), M = max(|u|, |v|), c = √((x² + y²)/2), w = x/c, l₁,₂ = û ∓ c, δₖ and qₖ as in
ROE_EFIX_BOUND.md, mₖ = (qₖ − lₖ)/2 ≥ 0, nₖ = mₖ + lₖ ≥ 0, m̄ and n̄ the means over k = 1, 2. A⁺ marks a value after the
step. A, K are absolute constants that may change from line to line. The outer faces of the pair have equal states on both
sides, so they pass the exact flux of the cell. With g₀ = 1/7 let

    V = max{ u, −v, (x²p + y²q)/(x² + y²), x²p/(x² + g₀y²), y²q/(y² + g₀x²) }.

Then 0 ≤ V ≤ M, and V = M if D ≤ 0. We prove, for C ≤ 2/3:

    (a) V⁺ ≤ V + A√H,      (b) M⁺ ≤ max(M, 23V) + A√H,      (c) D > 0 implies H⁺ ≤ H.

*The theorem follows.* By (a), V_k ≤ V_0 + AΣ√H_j. By (b), M_k ≤ M_0 + 23 max_{j<k} V_j + AΣ√H_j. With S ≤ √H + M and
V_0 ≤ M_0 ≤ S_0 this is the bound above. If H is bounded, S_k ≤ a + bk and ΣC/S_k = ∞. If √H_k = O(log k), S_k = O(k log k),
and the sum is infinite too. The corollary is (c).

*Update of a cell*, from F and Roe's identities, exact:

    h_b⁺ = x²(1 − λm̄) + λm̄y² + (λ/2)(m₂ − m₁)xyD/c,
    h_b⁺(u⁺ − u) = (λ/2){ (m₁ + m₂)y²D + (m₂ − m₁)[xy²D²/((x + y)c) − c(x² − y²)] },                          (1)
    h_c⁺ = y² + λn̄(x² − y²) − (λ/2)(n₂ − n₁)xyD/c.

## 2. D ≤ 0: M⁺ ≤ M + 2√H

This gives (a) and (b), as V = M and V⁺ ≤ M⁺. We treat the left cell for x ≥ y and for x < y; reflection does the rest. We
show m₁ ≥ m₂ and λm̄ ≤ 2/3. Then in (1) u⁺ is a mean of u, v and û with weights ≥ 0, plus a pressure term
P = (λ/2)(m₁ − m₂)c(x² − y²)/h_b⁺.
- *x ≥ y.* δ₂ = 0, m₂ = max(0, −l₂), δ₁ ≤ max(x − c, c − y) ≤ c, so 0 ≤ m₁ − m₂ ≤ 2c. If both waves go left m̄ = |û| ≤ S;
  otherwise |û| ≤ c when û < 0, and m̄ = m₁/2 ≤ c ≤ S. So h_b⁺ ≥ x²/3 and P ≤ 2c²/S ≤ 2x.
- *x < y.* δ₁ = 0, m₁ = max(0, −l₁), δ₂ ≤ c. If wave 2 is fixed, û < 0 and m₂ = (δ₂ − l₂)/2 ≤ −û/2 ≤ m₁. For û < 0, D ≤ 0
  gives |v| ≥ |û|, so S ≥ y + |v| ≥ c + |û|, and m̄ ≤ max(|û|, (c + 3|û|/2)/2) ≤ S. For û ≥ 0, m̄ ≤ c/2. As
  h_b⁺ ≥ λm̄y², |P| ≤ c(m₁ − m₂)/(m₁ + m₂) ≤ c ≤ y.

## 3. D > 0: the inequalities without pressure

Put α = xD/(x + y). Then δ₁ = max(0, α + c − y), δ₂ = max(0, α − c + y). The zones are
- **L**: v ≤ −y, α > c − y. Both waves go left; F and G are those of cell c.
- **R**: û ≥ α + 2c − y. Both go right; F and G are those of cell b, and u ≥ x.
- **F** (both fixed): α > c − y, v > y, û < α − 2c + y. Exactly F = ½[(x² + y²)v − xy²D/c], and for x = 1
  G = ½(Rq² − pq − ûRwD) + (y⁴ + yc(1 − y²))/2, where the last term, the pressure, is between 0 and ½.
- **T1**: −y < v ≤ y and wave 2 fixed. **T2**: wave 1 fixed, α − 2c + y ≤ û < α + 2c − y.
- **Z**: the rest. There α ≤ c − y, or v ≤ y and û ≥ α − 2c + y; in both, D ≤ Kx.

Drop pressure and all terms of size √H. What remains is homogeneous in the speeds, with x = 1. Use the formula of F for
q ≥ 0 and û ≤ α (that is, −2p ≤ (1 − r)q), L for q ≤ 0, R for û ≥ α. Let E_b⁺ and E_c⁺ be the
new outward momenta of b and c. V⁺ ≤ V means

    J1: E_b⁺ + E_c⁺ ≤ V(h_b⁺ + h_c⁺)    J2: E_b⁺ ≤ V(h_b⁺ + g₀h_c⁺)    J3: E_c⁺ ≤ V(h_c⁺ + g₀h_b⁺)
    J4: −E_b⁺ ≤ V h_b⁺                   J5: −E_c⁺ ≤ V h_c⁺

For fixed V each is affine in λ and true at λ = 0, so take λ = 2/(3 max(|p|, |q|)), the largest value. Scale the larger of
|p|, |q| to 1. It is enough to use one term of V each time.

**L** (p = 1, q = −t). h_b⁺ = 1 − λ + λRt, h_c⁺ = R, E_b⁺ = 1 − λ + λRt², E_c⁺ = −Rt. J2 with V ≥ 1/(1 + g₀R) reduces to
t²(1 + g₀R) ≤ t + g₀, true. J1 follows as E_c⁺ ≤ 0. J5: V ≥ t. J3, J4: left side ≤ 0.

**R** (q = 1, p = −t). h_b⁺ = 1, E_b⁺ = −t, h_c⁺ = R(1 − λ) + λt, E_c⁺ = R(1 − λ) + λt². J3 for t ≤ r: V ≥ R/(R + g₀) leaves
R(t − t²) + g₀(R − t²) ≥ 0. For t > r use V ≥ t: R(1 − t)/3 ≤ t²(1 − t)/3 ≤ t/12 ≤ g₀t. J1 follows, J4: V ≥ t, the others are trivial.

**F, p < 0 < q** (q = 1, p = −t, t ≤ (1 − r)/2, L = 1 − t).
- J2: E_b⁺ ≤ R/3, V ≥ R/(R + g₀), h_b⁺ + g₀h_c⁺ ≥ 3/7 + R/21, and 2R/7 ≤ 8/21. J1: E_b⁺ + E_c⁺ ≤ R − t/3 and R + g₀ ≤ 1 + R/3.
- J3 [c]. J4: with V ≥ t the slack is a positive multiple of RL[1 − wrL/(1 + r)] ≥ 0. J5: 3E_c⁺ = 2R + t − ûRwL ≥ 0.

**F, p, q ≥ 0.** J2 and J3 [c], both for q ≤ p and p ≤ q. J1 for q ≤ p/2 [c].
- J1 for q ≥ p/2: with V = (p + Rq)/(1 + R) it says (1 + R)D(p + ûRw) ≥ (p + Rq)². On p = 1 + Ra, q = 1 − a this is
  [2 − a(1 − R)][1 − Rwη + Ra(1 − rw)] ≥ 1 + R, η = (1 − r)/(1 + r), concave in a. So check the ends. At p = 0:
  w(1 − rη)/r ≥ 1, as (1 − rη)/r = (1 + R)/(r + R). At q = p/2: (1 + R)/2 − R²/4 ≥ ¾(1 + R)Rw(2 − r)/(1 + r), and with
  w(1 + R) = √(2(1 + R)) ≤ (3 + R)/2 this follows from (1 − r)(4 + 8r − 6r² + 7r³ − r⁴) ≥ 0.
- J4: E_b⁺ ≥ 0. For p = 1, q = s: 3E_b⁺ = 1 − s + R(s² − ûwL) with −û = (1 − rs)/(1 + r) ≥ 0. For q = 1, p = t it is
  R(1 + w(1 + t)(t − r)/(1 + r)) + 2t(1 − t) ≥ R(1 − rw) ≥ 0.
- J5: for p = 1, q = s, V ≥ 1/(1 + g₀R) leaves R times at least 5/2 + 6s/7 − 3s²/2 > 0, by wr/(1 + r) ≤ ½. For q = 1, p = t,
  V ≥ (t + R)/(1 + R) ≥ t leaves R[2L − wrL²/(1 + r)] ≥ 0 (L = 1 + t).

**Speeds, for (b).** If p < 0 or in L, R, the new speeds are ≤ 1. If p = 1 ≥ q ≥ 0: V ≥ 7/8, p⁺ ≤ 4, q⁺ ≤ 10. If q = 1 ≥ p = t:
for t, r ≤ ½ both are ≤ 1; otherwise V ≥ 7/16, p⁺ ≤ 8, q⁺ ≤ 10. So always ≤ max(M, 23V).

**The certificates [c].** The square is bisected until an interval enclosure shows that one of the terms of V works on each box.
For J3 with p < 0 a fourth quantity is used: if it is positive, one of two slacks is, because for 0 ≤ t ≤ 1

    (R + g₀)/R·(slack with V = R/(R + g₀)) + ½(slack with V = t)/R − r·(fourth quantity)
        = { wR(1 − t)[14Rt + r(7 − 6t) + 3t] + 3r³t + 3Rt + 2rt² + 2t² } / (14R(1 + r)) ≥ 0.

The script proves this and that the certified expressions are the slacks of J1–J3 (up to positive factors), as identities between
rational functions of r, t, w. It bounds the degree of the numerator in each variable by running the formula on degrees, then finds
the value 0 exactly on a product grid with more points in each variable than that degree. "Identity [i]" below means the same.

| certificate | boxes | bisections at most |
|---|---|---|
| J1, 0 <= q <= p/2 | 99 | 16 |
| J2, 0 <= q <= p | 747 | 13 |
| J3, 0 <= q <= p | 553 | 14 |
| J2, 0 <= p <= q | 10021 | 15 |
| J3, 0 <= p <= q | 219 | 12 |
| J3, p < 0 < q | 229 | 13 |
| loss, deep cell | 63 | 7 |
| loss, shallow cell | 25 | 7 |

## 4. D > 0: the real flux

The task is to show that what was dropped changes each speed by at most Ax. In J1–J3 this is easy: the total depth keeps at least
a third, so the denominators are ≥ x²/21, and errors λ·O(x⁴ + x³S) in the momenta cost O(x). J4, J5 and (b) divide by one
depth, which can be small, so they need the depth bounds below.

**F.** The formulas are exact.
- Deep cell: the one-face inequality of ROE_EFIX_BOUND.md, F/x² < (3S − p)/4, gives h_b⁺ ≥ x²(S − p)/(2S) ≥ x³/(2S). The pressure
  pushes inward. The speed it adds is at most λ(x⁴/2)/h_b⁺ ≤ Cx ≤ 2x/3. (x/3 is not enough: r → 0, u = 0, v = 1.418x gives 0.3526x.)
- Shallow cell: h_c⁺ ≥ (y² + λx²v)/10. The pressure λyc(x² − y²)/2 pushes outward, the good sign for J5, and adds at most 5x to q⁺.

**L.** c is unchanged, h_b⁺ ≥ x²/3, pressure ≤ x. **R.** b is unchanged; c gets a mean of u and v plus at most x/2 (u ≥ x).

**Small speeds: 0 < D ≤ Kx.** Then V ≥ M − Kx, so M⁺ ≤ M + Ax gives (a) and (b). By (1) that follows from
h_b⁺ ≥ κx² and h_c⁺ ≥ κ(y² + λn̄x²) with some absolute κ > 0:
- α ≤ c − y: h_b⁺ ≥ x²/5, since the loss is λm̄ times at most (1 + r)(1 − R) ≤ 1.185; and h_c⁺ ≥ y² + λn̄x²(1 − R)(1 − r).
  Here m̄ ≤ S: δ₂ = 0, so either both waves go left and m̄ = −û ≤ S, or m₂ = 0 and m₁ ≤ max(c + |û|, 2c) ≤ 2S.
- Z, wave 1 left and wave 2 right: loss of b ≤ 1.3 Sλx² [c]. For c: if r ≤ 2/5 the bracket of n̄ is ≥ (1 − 2r)(1 + r) ≥ 0.28; if
  r ≥ 2/5 the loss is ≤ 1.2 Sλy² [c]. Where the two [c] come from (x = 1, S ≥ 1, identity [i]): wave 2 goes right for
  α ≤ α* = (v − r)/2 + c. The loss of b is λ(c − v + α)(1 − R + r(1 + r)α/c)/2, which increases in α, and 1.3 minus its value/λ at α* is
  certified. With k = r(1 + r)/c the loss of c is λ(c + v − α)(kα − (1 − R))/2 = λ{ke²/8 − k(α − α_m)²/2}, where e = c + v − (1 − R)/k and
  α_m = (c + v + (1 − R)/k)/2, and 1.2R − ke²/8 is certified.
- T1, T2: the bounds of the next two paragraphs.

From here x = 1. By Roe's identities a₁ + a₂ = R − 1 and a₁l₁ + a₂l₂ = Rv − u for the wave strengths a₁,₂ = (R − 1 ∓ rD/c)/2.

**T1, any speed.** The real flux is the formula of F plus δF = (r − v)(1 − R + rD/c)/4 ≥ 0, moving at speed l₁. Here
m̄ = −û + (v + r)/4 and m₁ − m₂ = 2c − (v + r)/2, so h_b⁺ ≥ 1 − λ(p + r) ≥ 1/3.
- *J1–J4*, for p ≥ K. The real flux (depth, momentum) lies between those of F and L up to O(x³) in depth and O(x³S) in momentum: with
  the weight W = (r − v)/(2r) of L, [i]

      real flux = (1 − W)·F + W·L − (r² − v²)/(4r)·(−(1 − R), Rv − u).

  The rest is at most r/4 in depth and rS/4 in momentum. J1–J4 are linear in the flux and divide by the total depth or by h_b⁺, both
  bounded below, so it costs O(λS) = O(1), that is O(x). Shifting v to 0 in the formulas of F and L, with W kept, costs O(x) too, and
  at v = 0 both are allowed.
- *J5, v ≥ 0.* This needs the F-part of the depth of c to be ≥ 0. It is: R − λ(RD/c − v(1 − R))/2 ≥ R(1 − 1/(3c)) ≥ R/2 [i], as D ≤ S.
  So the F-part is as in section 3, and δF moves at −l₁ ≤ p/(1 + r) + r + c ≤ V + O(x).
- *J5, v < 0.* The F-part of the depth can be negative, so we do not split. As l₁ + δ₁ = v − r ≤ 0, wave 1 is not fixed and l₁ ≤ 0. Only
  wave 2 reaches c, with n₂ = (v + r)/2: h_c⁺ = R − λn₂a₂ and h_c⁺(v⁺ − v) = −λn₂a₂(l₂ − v), v − l₂ = α − c [i].
  If a₂ ≤ 0, v⁺ is a mean of v and l₂, and −v ≤ V, −l₂ ≤ p/(1 + r) + r|v|/(1 + r) − c ≤ V + R/(1 + r) − c ≤ V.
  If a₂ > 0: S ≥ 1 + p, n₂ < r/2 and a₂ ≤ r(1 + r)α/(2c) with (1 + r)α = D ≤ p give λn₂a₂ ≤ R/(6c) ≤ R/4. So h_c⁺ ≥ 3R/4 and
  v⁺ − v = λn₂a₂(α − c)/h_c⁺ ≥ −c/3. In both cases −v⁺ ≤ V + x/3.
- *(b).* If v ≥ 0, h_c⁺ ≥ κ(R + λv) + λδF. If v < 0 the last item gives |v⁺| ≤ p + O(x).

**T2.** Put τ = α − û = 2α − v and n = 2c − r, so −n < τ ≤ n; m₁ = (n + τ)/2 ≤ n, n₁ = (v − r)/2, n₂ = v − α + c, m₂ = 0.
- *Loss of b* ≤ 1.21 Sλ. It is λm₁(1 + r)(1 − r + rα/c)/2. From v ≥ 2α − n and S ≥ r + v, α ≤ S/2 + c − r. With n(1 + r) ≤ 2 + R − r ≤ 2 it is
  at most λ(1 − R/c + rS/(2c)) ≤ λS(1 + r(1 − 2r)/(2c)) ≤ 1.09 Sλ.
- *h_c⁺ ≥ R/15 + λ(1 − R)n̄/20 + λv/5.* We have h_c⁺ = R + λ{(1 − R)n̄ − r(1 + r)α(n₂ − n₁)/(2c)} [i]. Keep back R/15 and 1/20 of the n̄ term, and use
  R ≥ 1.5λR(r + v). It is left to show that E = 1.4R(r + v) + 0.475(1 − R)(n₁ + n₂) − r(1 + r)α(n₂ − n₁)/(2c) ≥ v/5.
  Put α = v/2 + σ. At fixed σ, n₂ − n₁ = c + r/2 − σ ≤ 2c does not depend on v, and E is affine in v with slope
  ≥ 1.4R + 0.475(1 − R) − r(1 + r)/2 ≥ 0.32 (with nothing kept back: ≥ (1 + R − r)/2). At v = r: n₁ = 0, n₂ ≥ r and αn₂ ≤ (c + r)²/4, as
  α + n₂ = c + r. So E ≥ r[2.8R + 0.475(1 − R) − (1 + r)(c + r)²/(8c)] ≥ r(0.225 + 1.575R), by 1 + r ≤ 2c and (c + r)² ≤ 1 + 3R.
- *Large v.* The real flux lies between those of F and R up to O(x³) in depth and O(x³S) in momentum: with W = (n − τ)/(2n), the weight of R, [i]

      real flux = (1 − W)·F + W·R − (n² − τ²)/(4n)·(−(1 − R), Rv − u).

  Now shift u by at most 1 so that û = α (τ = 0), in the formulas of F and R only, with W kept; there both are allowed. (Shifting u in the real
  flux would change W, and F and R differ by O(v).) This costs O(1) in depth and O(S) in momentum. For J1–J4 the divisors are bounded below,
  as h_b⁺ ≥ 1 − 1.09C. For J5 and (b) the divisor is h_c⁺ ≥ κ(R + λv), and the cost is λ·O(S)/(κλv). As u = v(1 − r)/2 − (1 + r)τ/2, |u| ≤ v/2 + 1
  and S ≤ v + 2 = O(v), so the cost is O(x) again.

**(c).** *Deep cell.* In T1, T2 and Z m₂ ≤ m₁, so h_b⁺ ≤ x² by (1). In L |v| ≤ p; in R h_b⁺ = x²; in F the outflow p + F/x² is ≥ 0.
*Shallow cell.* n₂ ≥ n₁ and λn̄ ≤ 1 give h_c⁺ ≤ x² in T1, T2, Z. In L it is unchanged, in R u ≤ v, in F 3h_c⁺ ≤ 3x² at the largest λ. ∎

## 5. Where the general proof stops

**Two cells: the depth when D ≤ 0.** One such step can multiply the largest depth by up to 2.3206 (sampled), and a step with D > 0
can bring u_L > u_R back. So (c) alone allows growth without end. A weight that pays for the depth with the velocity jump would
close the gap. Roe's flux keeps the stationary shocks (û = −c, D = −c(1 − R)/r for x = 1) exactly, and this leaves one candidate:

    W = √H φ(δ),  δ = max(u_L − u_R, 0)/√H,  φ(0) = 1,  φ/φ′ = δ + 2c(2 − ρ)  at  δ = c(1 − ρ²)/ρ,  c = √((1 + ρ²)/2).

**The missing step is W⁺ ≤ W.** With it √H_k ≤ W_k ≤ W_0, and the theorem has no assumption left: no stall for two cells, any
C ≤ 2/3, any positive start. We could not prove it. It is an equality on the stationary shocks, so bisection cannot settle it as it stands. We
looked for violations: 700,000 random pairs, then a local search from the worst 1500 of each sign of D. Largest ln W⁺ − ln W:

| | pairs | sampled | after local search | worst points in 40 digits |
|---|---|---|---|---|
| D > 0 | 223862 | 5.3e-15 | 1.8e-14 | 4.4e-40 |
| D <= 0 | 476138 | -7.4e-13 | 4.1e-11 | -1.3e-11 |

That is no growth beyond rounding. On 20 stationary shocks the change is at most 1.1e-40.

**Three or more cells.** V works because the other face of each cell sees a copy of the cell. An inner cell has two real faces, and
its V with one neighbour can be raised by the flux from the other. We have no replacement.

## 6. Measured, as support only

*The lemmas,* 1,000,000 random pairs in binary64 with x = 1: V grows by at most 0.4832; max|u| by at most 0.7071 when D ≤ 0; for D > 0
max|u|⁺ − max(max|u|, 23V) ≤ 0.7066 and the largest depth after is 1.0000. The formula of zone F agrees with the real flux to 3.3e-59
on 300 pairs in 60 digits.

*Whole runs,* 290 of them, 100 steps, ghost copies. Depths exp(U(−9, 0)); velocities U(−1, 1) times one factor exp(U(−1, 4)) per
row, U uniform. 60 digits, all repeated in 120; the largest relative difference is 1.7e-25. None stalls. This is not evidence for a
theorem: a stall may need special data.

| cells | C | runs | largest S_k/S_0 | same, k >= 50 | largest depth ratio |
|---|---|---|---|---|---|
| 2 | 2/3 | 60 | 1.2307 | 1.1726 | 1.8887 |
| 2 | 1/2 | 60 | 1.2222 | 1.1679 | 1.8069 |
| 3 | 2/3 | 40 | 1.3036 | 1.1880 | 2.3683 |
| 3 | 1/2 | 40 | 1.2842 | 1.1855 | 2.3560 |
| 4 | 2/3 | 30 | 1.1728 | 1.0000 | 5.4453 |
| 4 | 1/2 | 30 | 1.1106 | 1.0000 | 5.5060 |
| 8 | 2/3 | 15 | 1.2736 | 1.1880 | 6.0139 |
| 8 | 1/2 | 15 | 1.2639 | 1.2063 | 5.6114 |

## 7. What stands on what

- *Proved by hand, given the certificates:* the theorem and the corollary for two cells. By hand alone: section 2 (D ≤ 0), and (c).
- *Computed exactly:* the eight certificates; the identities [i] behind them
  and behind section 4, on grids that prove them (9833 points in all).
- *Only measured:* W⁺ ≤ W; no stall in 290 runs; all numbers of section 6.
- *Open:* whether the depth stays bounded for two cells (W⁺ ≤ W would do); everything for three or more cells; whether a stall
  exists at all.
- *Not covered:* order 2, dry cells, other boundaries, a bottom that is not flat, floating-point arithmetic.
