# HLL and the minimum entropy principle: what is proved by hand

Labels: **PROVEN BY HAND**, **CHECKED NUMERICALLY** (`check_proof.py`, `search_hll.py`), **EXACT EXAMPLE**
(rational arithmetic), **CONJECTURE**. Nothing here is machine-proved.

## Setting

1-D Euler, ideal gas, `g` = gamma > 1, `s = p/rho^g`, `a^2 = g p/rho`. The two sides are called 1 and 2, with
`p1 <= p2`; which one is on the left does not matter (mirror symmetry). `x_i > 0` is the distance of the outer speed
of side i from its own velocity (`uL - sL` or `sR - uR`). `W = uL - uR` is the closing speed: `W > 0` collides,
`W <= 0` moves apart. Put

    M_i = rho_i x_i,   Pi = (W + p1/M1 + p2/M2) / (1/M1 + 1/M2),   d_i = (Pi - p_i)/M_i,   t_i = d_i/x_i.

Then `d1 + d2 = W`. DAVIS is `x1 = max(a1, a2 + W)`, `x2 = max(a2, a1 + W)`.

**Identity (1). PROVEN BY HAND.** Let `tau = 1/rho` and `e` be specific volume and internal energy of U*. Then

    tau = sum M_i tau*_i / sum M_i,   e = sum M_i e*_i / sum M_i,
    tau*_i = tau_i (1 - t_i),         e*_i = e_i + p_i d_i/M_i + d_i^2/2.

*Proof.* `(tau*_i, e*_i)` are the two HLLC star states for the same outer speeds; they share the contact velocity v
and the auxiliary pressure Pi (not the equation-of-state pressure of either star state). By conservation U* is their volume average. Their masses per unit time are `M_i`, and since the
velocity is common, `E/rho = e + v^2/2` averages like `e`. With the signed differences `d_L = uL - v`, `d_R = v - uR`
the energy jump condition gives `e*_i`. If a star volume is not positive, (1) still holds as an algebraic identity. []

Let `m = min(s1, s2)`. The claim `s(U*) >= m` is `e >= eps(tau)`, `eps(tau) = m tau^(1-g)/(g-1)`, which is convex.
So if both `tau*_i > 0`, it is enough that `sum M_i (e*_i - eps(tau*_i)) >= 0`. (2)

Using `M_i tau_i = x_i`, side i contributes to (2), with `k_i = (x_i/a_i)^2`,

    p_i x_i/(g-1) * [ E_i - (m/s_i)(1-t_i)^(1-g) ],   E_i = 1 + (g-1) t_i + k_i g(g-1)/2 t_i^2.     (3)

Also `Pi = p_i (1 + g k_i t_i)`. (4)

**Enlarging speeds. PROVEN BY HAND.** Let the outer speeds be ordered, `sL < sR`, that is `x1 + x2 > W`. DAVIS always
has this; OWN speeds may not. With larger `x_i`, U* becomes a convex combination of the old U*, UL and UR,
and `{rho > 0, p >= m rho^g}` is convex. So a bound for DAVIS holds for every estimate that contains the DAVIS
speeds, for example PVRS+MIN (PVRS speeds are never inside the own speeds). EINFELDT as given by the formula
`min(uL-aL, u_roe-a_roe)` does **not** contain the DAVIS speeds, so it does not inherit anything below.

## Lemmas

**Lemma 1 (expanding side). PROVEN BY HAND.** If `t_i <= 0` and `x_i >= a_i`, bracket (3) is `>= 0`.
*Proof.* `(1-t)^(1-g)` has Taylor polynomial `1 + (g-1)t + g(g-1)/2 t^2` and positive third derivative, so it is below
that polynomial for `t <= 0`. Use `k_i >= 1` and `m <= s_i`. []

**Lemma 2. PROVEN BY HAND.** For `K(z) = (1+gz)(1+z)^(1-g)` and `0 <= t <= 1/g`: `K(t) + K(-t) <= 2 - g(g-1)t^2`.
*Proof.* `K'' = -g(g-1) P`, `P(z) = (1+z)^(-g-1)(1+(2-g)z)`, and
`P'' = (g+1)(1+z)^(-g-3) [3g-2 + g(2-g)z]`. For `|z| <= 1/g` the bracket is at least `3g-2-|2-g| >= 0`. So P is convex
there and `P(t)+P(-t) >= 2P(0) = 2`. The difference of the two sides vanishes at 0 with its first derivative and has
second derivative `g(g-1)(P(t)+P(-t)-2) >= 0`. []

**Lemma 3 (moving apart, low-pressure side has the smaller sound speed). PROVEN BY HAND.**
DAVIS, `W <= 0`, `p1 < Pi <= p2`, `a1 <= a2` imply (2).
*Proof.* Here `x2 = a2` and `x1 <= a2`. Put `T = -t2 >= 0`, `D = a2 T = -d2`. By (4) `Pi = p2(1-gT) > 0`, so
`T < 1/g`. From `W <= 0`, `d1 <= D`; and `x1 >= a2 + d1 - D`, so
`D x1 - d1 a2 >= (D-d1)(a2-D) >= 0`, that is `0 < t1 <= T`.
Let `phi_k(t) = 1 + (g-1)t + k g(g-1)/2 t^2 - (1-t)^(1-g)`. Replacing m by `s_i` in (3) only lowers it, so we need
`p1 x1 phi_{k1}(t1) + p2 a2 phi_1(-T) >= 0`. The second term is `>= 0` (Lemma 1). If `phi_{k1}(t1) >= 0` we are done.
Otherwise use `x1 <= a2` and (4) and divide by `a2 Pi`: enough is
`phi_{k1}(t1)/(1+g k1 t1) + phi_1(-T)/(1-gT) >= 0`. The first term, being negative, increases with k1, so take `k1 = 1`.
`phi_1(-T)` and `1/(1-gT)` both increase in T, so replace T by `t = t1`. Multiplying out,
`(1-gt)phi_1(t) + (1+gt)phi_1(-t) = 2 - g(g-1)t^2 - K(t) - K(-t) >= 0` by Lemma 2. []

**Lemma 4 (low-pressure side has the larger sound speed). PROVEN BY HAND.**
DAVIS, any W, `p1 < Pi <= p2`, `a2 <= a1` imply (2), for every g > 1.
*Proof.* Put `c = a2/a1 <= 1`, `b = x1/a1 >= 1`, `D = -d2 >= 0`, `q = D/a2`, `t = t1`. From `s = p^(1-g)(a^2/g)^g`,
`s2/s1 = (p1/p2)^(g-1) c^(2g) <= 1`, so `m = s2`. Side 2 is fine by Lemma 1. By (4),
`p1/p2 = (1 - g q x2/a2)/(1 + g b^2 t)`; as `Pi > 0` and `x2 >= a2`, `g q < 1`. For side 1, since `E_1 >= 1`, enough is
`t < 1` and `(1-t)(1+g b^2 t) >= (1 - g q x2/a2) c^(2g/(g-1))`.
- `W <= 0`: `x1 = a1`, `b = 1`, `d1 <= D`, so `1-t >= 1 - cq >= 1 - gq x2/a2 > 0`. Done.
- `W > 0`: `x1 >= a2 + W` and `d1 = W + D` give `1-t >= (a2-D)/x1 = (c/b)(1-q) > 0`, and `1-q >= 1 - gq x2/a2`. As
  `c^(2g/(g-1)) <= c`, enough is `1 + g b^2 t >= b`. This is clear if `b = 1`. If `b > 1` then `x1 = a2+W` and
  `t >= W/x1 = 1 - c/b >= 1 - 1/b`, so `1 + g b^2 t >= 1 + g b(b-1) >= b`. []

**Lemma 5 (compressed side, enough speed). PROVEN BY HAND.** If `1 < g <= 3`, `t_i > 0` and `x_i >= a_i + d_i`, then
`t_i < 1` and bracket (3) is `>= 0`. The side needs no help from the other one.
*Proof.* `x_i(1-t_i) >= a_i`, so `k_i >= (1-t_i)^-2`. Put `1/(1-t_i) = 1+v`, `n = g-1` in (0,2]. The bracket is at least
`F = 1 + n v/(1+v) + n(n+1)/2 v^2 - (1+v)^n`.
For `1 <= n <= 2`, `(1+v)^n <= 1 + nv + n(n-1)/2 v^2`, so `F >= n v^3/(1+v)`.
For `n < 1` and `v <= 2`, adding the next Taylor term, `F >= n v^3 [1/(1+v) - (1-n)(2-n)/6] >= 0`.
For `n < 1` and `v >= 2`, `(1+v)^n <= 1+nv` gives `F >= n v^2 [(n+1)/2 - 1/(1+v)] >= 0`. []

## What follows

**Theorem 1. PROVEN BY HAND.** If the two states do not approach each other (`uR >= uL`), HLL with DAVIS speeds, or any
larger ones, has positive density and pressure and `s(U*) >= min(s(UL), s(UR))`, for every gamma > 1.
*Proof.* `W <= 0` makes Pi at most a weighted mean of p1 and p2, so `Pi <= p2`. If `Pi <= p1` both sides expand: Lemma 1
twice. Otherwise Lemma 3 or Lemma 4. In all cases both `tau*_i > 0`, so (2) applies. []

**Theorem 2. PROVEN BY HAND.** For colliding states (`W > 0`, so `Pi > p1`), DAVIS keeps the bound when
(a) `Pi <= p2` and `a2 <= a1`, any gamma > 1; or
(b) `gamma <= 3` and every compressed side has `x_i >= a_i + d_i`. For `Pi > p2` this holds if
`d2 >= a1 - a2` and `d1 >= a2 - a1`; for `Pi <= p2` it holds if `-d2 <= a2 - a1`.
**Corollary.** For gamma <= 3 and equal sound speeds, DAVIS keeps the bound for all data.

**The given half. PROVEN BY HAND, no gap found.** If the density of U* is at most both densities, `x_i >= a_i`
suffices. Re-derivation: let `P = m tau^(-g)`. As eps' = -P and tau is the average in (1), the claim is exactly
`sum M_i [e*_i - eps(tau) + P (tau*_i - tau)] >= 0`. Scale side i to `rho_i = p_i = 1` (so `a_i^2 = g`) and let r <= 1 be
the density of U* in these units. If `m = s_i`, side i contributes

    x h + x d^2/2 + d (1 - r^g),   h = r^g - g/(g-1) r^(g-1) + 1/(g-1).

Completing the square in d, this is `>= 0` for all d if `x^2 >= (1-r^g)^2/(2h)`, and `x^2 = g` is enough if
`G = 2gh - (1-r^g)^2 >= 0`. Now `h' = g r^(g-2)(r-1)` and `G' = -2g r^(g-2) phi` with `phi = r^(g+1) - (g+1) r + g`;
`phi(1) = 0` and `phi' = (g+1)(r^g-1) <= 0`, so `phi >= 0`, `G' <= 0` and `G >= G(1) = 0`. If `m < s_i`, the contribution
is linear in m for fixed d, so it is enough to add the end m = 0, which needs `x^2 >= (g-1)/2`; true for `x^2 >= g`. []
This half asks only for own speeds, so there it is stronger than Theorem 1. For DAVIS, Theorem 1 covers all of it (a
density of U* below both forces `uR >= uL`).

## Large gamma: the conjecture "for all gamma > 1" is false

Take the symmetric collision `rho = 1`, `a = 1`, `u = +d / -d`. Then `Pi` and t are common to both sides, U* equals each
star state, and with `t = d/x` the claim is exactly (3): `1 + (g-1)t + k g(g-1)/2 t^2 >= (1-t)^(1-g)`.
If `x/a = 1 + c t + O(t^2)`, the t^3 terms need `c >= (g+1)/6` (necessary; equality is decided by higher terms).
OWN has c = 0 and fails for every such collision with 0 < d < 1 (at d = 1 its two speeds meet, beyond that rho* < 0); EINFELDT has c = 1, so it fails for every `g > 5` (weak
collisions); DAVIS has c = 2, so it fails for every `g > 11`. **PROVEN BY HAND.**

**EXACT EXAMPLES** (`check_proof.py`, part 1), all symmetric with rho = 1, a = 1:

| estimate | gamma | u | rho* | p* | s*/min s |
|---|---|---|---|---|---|
| DAVIS | 11 | ±1/10 | 12/11 | 13/55 | 0.998388 |
| DAVIS | 12 | ±1/10 | 12/11 | 773/3300 | 0.989428 |
| EINFELDT | 7 | ±8/47 | 57/49 | 6297/15463 | 0.988978 |
| EINFELDT | 9 | ±3/8 | 13/10 | 329/288 | 0.969518 |

**CHECKED NUMERICALLY.** In this family DAVIS starts to fail at gamma = 10.6892 (at rho/rho* = 0.816, a finite
collision, before the weak limit 11). EINFELDT starts at 5.

## Where the open half stops

**CONJECTURE.** HLL + DAVIS keeps the bound for all data when gamma <= 10. Checked at 50 digits in the search (gamma 1.05 to
5 and 5.1 to 10) and by 4 million random colliding pairs per gamma. EINFELDT: the same for gamma <= 5.

Not proved for gamma <= 3, all with colliding states:
- **R1:** `p1 < Pi <= p2`, `a2 > a1` and `-d2 > a2 - a1`. Side 1 is compressed with `x1 < a1 + d1`.
- **R2:** `Pi > p2`, both sides compressed, and the side with the larger sound speed has `x_i < a_i + d_i`.

For 3 < gamma <= 10 every collision outside Theorem 2(a) is open, including the symmetric one (checked only).

Routes tried, one attempt each:
1. *Linearise at U\*, side by side.* Works for r below both densities. Above, `G < 0`: the side with the smaller density
   fails alone, and the tie between the two d values is lost. Stops there.
2. *Each star state alone (HLLC).* Cannot work in general: HLLC with DAVIS does violate the bound
   (`exact_examples.log`). It gives Lemma 5 and stops at R1 and R2.
3. *Pairing the sides through Pi (Lemma 3).* In R1, `W > 0` gives `d1 > -d2`, so the step `t1 <= T` is lost. What is
   left is an inequality in three variables plus gamma, for which we have no proof.

**Sharp condition.** For given data the exact condition on `(x1, x2)` is `e >= eps(tau)` with (1). It couples the sides,
so there is no separate sharp bound on each speed. "Min / max over both sides" is not sharp: it is more
than needed in much of the data, and not enough for gamma >= 11.

**Independent check.** Codex (gpt-6.3-astra, medium effort) was given this file only and asked to re-derive (1), (3),
(4), the lemmas, theorems, given half and weak-collision coefficients, and to look for false steps, missing cases and
overstatement. It found no failing step and no counterexample. It asked for the signed differences in (1), the ordering
condition when enlarging speeds, the definitions in the given half and the range of d for OWN; these are now in the text
(the added text was not sent back for a second check).

**Second reading.** A second reader on our side went through the hand proofs line by line and found no gap; they are not machine-checked.
