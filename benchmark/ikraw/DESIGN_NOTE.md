# Implicit tableaux in the box checker (stage 2 of DESIGN_IMEX.md): design note

2026-12-09. Decisions of 2026-12-09 applied (Q1-Q10, listed in the prereg entry
benchmark/prereg/20261209T112416Z-prereg-ikraw-ladder.md, section (c)). No checker code exists yet; this note and the
entry come first. Scope: order p of a printed implicit table (DIRK, SDIRK, fully implicit) under the box semantics of
2026-12-02, then A-/L-stability of the certified table: (i) exact witness, irk.py at the witness; (ii) Krawczyk
root x*.

## 1. physverify/rk_box.py
- `Problem._butcher` (~345-353): drop the explicit check; every A[i][j], j >= i included, goes through `_poly`, in
  row-major order over all j (this order fixes the witness tie order and so `points_tried`; the ladder assumes it).
  A printed zero ON OR ABOVE the diagonal stays an exact structural zero (as today) and is listed as an assumption in
  the certificate. Below the diagonal and in b nothing changes: a printed "0.000" there is a box entry, as `_poly`
  reads it today (Q6; ladder row C4 pins today's verdicts and texts).
- `Problem._row` (~417-424): `for j in range(s)`, not `range(i)`; the given-c condition sums over all j. Trees,
  gammas and the polynomial form of each condition are unchanged; with c = A1 the leaf factor is still a row sum.
- Size: b^T A^k 1 has up to s^(k+1) monomials. MAX_STAGES_IMPLICIT = 4 (s^2 + s = 20 box entries); explicit stays at
  MAX_STAGES = 8 (Q7). A 5-stage implicit table is refused, the reason naming the limit 4.
- Witness: box entries per table go from s(s+1)/2 to s(s+1) (s = 2: 3 -> 6; s = 3: 6 -> 12). MAX_WITNESS_POINTS
  stays 512 (Q7): for n = 12 it reaches rank sum <= 3 (1 + 12 + 78 + 364 = 455 points).
- Shu-Osher input stays explicit: a row with a coefficient on its own stage is refused, reason "implicit
  Shu-Osher" (Q8).
- Overdetermined (n < m) with no witness: UNKNOWN with the reason (Q1; Gauss 2-stage order 4: n = 6, m = 8, the
  order-4 table unique and irrational). Simplifying-assumption reductions are a later stage.
- L-stability (Q5) adds det(A - 1 b^T) = 0, label "R(inf) = 0", to the SAME system as the order conditions (DESIGN_IMEX
  LIMITS (ii)), at the witness and as one more Krawczyk row; stiff accuracy is not used. Identity:
  det(A - 1 b^T) = det A (1 - b^T A^-1 1) = det A * R(inf). det A != 0 must be shown (the z^s coefficient of Q
  excludes 0 over X x {fixed}, or is exact at the witness); det A = 0 -> UNKNOWN / refused for L (deg Q < s), never
  a pass.
- New entry point (name open) `stable(method, p, kind)`: an A-/L-claim needs p (Q9; x* is defined by the order
  system); without p it is refused, except the two box-wide refutations below. Then `order` (with the extra row for
  L), then (i) witness: irk.a_stable / irk.l_stable on the rational witness (exact over Q, nothing new); (ii) the
  interval tests of section 3 over X x {fixed}; anything undecided -> UNKNOWN.
- Box-wide REFUTED (no method in the box has the property), only from enclosures over the WHOLE printed box, with no
  order certificate needed: R_INF when the z^s coefficients of P and of Q both exclude 0 (Q10); AXIS when the
  leading E coefficient (t^s, q_s^2 - p_s^2) is < 0 over the box, so E(t) < 0 for large t, every method (Q4).
- A failure seen only at x* or at the witness is about one method: UNKNOWN, never REFUTED (Q3; other order-p tables
  may lie in the box, x* is unique only in X).
- Text: "VERIFIED: a method in the box has order p and is A-stable (witness: ...)"; route (i)/(ii) in the cert.

## 2. physverify/rk_box_recheck.py
- `_entries` (~160-167): accept entries on/above the diagonal (today "not explicit" raises -> failed re-check, so
  the forward change without this one degrades every implicit verdict to UNKNOWN: safe, but must move together).
- `_conditions` (~189, ~226): A full; `phi` row sums over `range(s)`; the c condition over all j.
- The L row det(A - 1 b^T) gets its own label; the re-checker computes it by its own route (Laplace expansion with
  interval forward-mode derivatives), not the forward module's expanded polynomial.
- New re-check for stability certificates (own module, shares no code with the forward one): recompute P and Q over
  X x {fixed} by interval evaluation at s + 1 rational points and exact interpolation (forward: expansion), redo
  the Routh column, the E coefficients, every Bernstein piece and the tail bound listed in the certificate.

## 3. The (ii) stability path, all over X x {fixed} (X contains x*, so each sign holds at x*)
- Pole: q_s enclosure must exclude 0 (deg Q = s). Routh first column of Q(-z) (leading coefficient made positive)
  by the usual recurrence in rational interval arithmetic; a division needs a divisor enclosure excluding 0; every
  entry's lower bound > 0 -> every root of the unreduced Q in Re z > 0 (reduction only removes roots) -> PASS.
- Axis: E(t) = sum_i e_i t^i, i <= s (t = y^2). Drop e_i for 2i <= p: exactly 0 at x* by the lemma
  (DESIGN_IMEX.md, "Stage 2: E low-coefficient lemma (proof)"). k = floor(p/2) + 1, G(t) = sum_{i>=k} e_i t^(i-k),
  need G > 0 on (0, inf).
  Nothing kept (s < k, i.e. p >= 2s; Gauss with p = 2s): a PROVED pass (Q2); the certificate says why: x* has
  order p, the lemma zeroes every t^i with 2i <= p, deg_t E <= s <= p/2, so E == 0 at x*. At x* only. The pole
  test is still required (|R(iy)| = 1 alone is not A-stability).
  a) coefficient signs: every g_i lower bound >= 0 and one > 0 -> PASS.
  b) else: lead g_d lower bound > 0 (else UNKNOWN); g_0 lower bound > 0 (else UNKNOWN: G may vanish at 0+);
     tail T = 1 + max_i sup|g_i| / inf g_d (Cauchy, for every coefficient vector in the enclosures), rounded UP to a
     dyadic; on [0, T] Bernstein coefficients of G (linear in the g_i, so interval-valued, sound for the whole
     coefficient box); all lower bounds > 0 -> PASS; else bisect at exact dyadic midpoints (de Casteljau) up to
     MAX_BERNSTEIN_PIECES (proposal 256); else UNKNOWN. Certificate: k, T, the pieces and their minima.
  We never enclose E itself over X: E'(x*) lies in the enclosure of E' over X x {fixed}.
- r_inf (L only): p_s = 0 at x* is a row of the Krawczyk system (det(A - 1 b^T) = 0), so it is exact there;
  q_s enclosure excludes 0.

## 4. Where a float could enter, and how it is kept out
1. Input entries: a Python float is refused (`entry`, `_read`); decimals are parsed from text to Fraction.
2. Starting LP data (LP_BITS = 64) and the Newton point, Y, the free-set pivoting (MANTISSA_BITS = 200): dyadic
   Fractions from `_rnd`, never floats; nothing rests on them (any Y is valid in Krawczyk; the image is exact).
3. Interval endpoints (refutation, Krawczyk, Routh, E, Bernstein): Fractions. If endpoint size must be cut, round
   OUTWARD only (lo down, hi up) to dyadics; never to nearest.
4. Tail bound T and bisection points: rational, rounded up / exact midpoints.
5. Witness candidates: Stern-Brocot on Fractions; the written decimal is the exact Fraction of its text.
6. Stability at a witness: irk.py over Q (d = 1), exact.
7. Certificates: every number as str(Fraction); JSON never carries a float; the re-checker reads Fraction(str).
8. `time.monotonic` only gates UNKNOWN('limit'); `_dec` only formats reasons. No math.sqrt, numpy or mpmath
   anywhere on the decision path; the oracle prints decimals only from exact values.
