# MUSCL-Hancock with the Rusanov flux on Burgers: the step limit is 2/θ − 1

**Theorem.** Take the scheme of section 1 with θ in [1, 2] and λ = dt/dx > 0. The new value w_i' lies between the smallest and the
largest value of its five-cell stencil for all data with |w| ≤ 1 if and only if λ ≤ 2/θ − 1. For θ = 2 no positive λ works.

The companion note `GODUNOV_LIMIT.md` treats the same scheme and data with the Godunov flux: the limit there is min(β(θ), 4 − 2θ), with
β(θ) defined in that note; here it is 2/θ − 1.

**Status.** PROVED BY HAND, all of it: necessity in section 2, sufficiency in sections 3 to 5. Computer checks support the two
inequalities (B) and (C), which are the longest part; section 6 lists them. We wrote the proof and the checks ourselves. Since
then two further AI sessions on our team have each read every step of the hand proof and found no fault. Nobody outside the team has
checked the proof or the checks. The hand proof of sections 3 to 5 is not machine-checked; the limit itself is, by another proof, see the
next paragraph.

**Lean.** `lean/RusanovLimit.lean` proves the theorem above in Lean 4 with Mathlib (`exact_limit`, no `sorry`, standard axioms only): for
1 ≤ θ ≤ 2 and every λ > 0, the new value stays in the range of its stencil for all data with |w| ≤ 1 if and only if λ ≤ 2/θ − 1. The safe
direction follows the proof of the independent derivation below, not sections 3 to 5. The failing data are those of section 2 with
e = δ/(2λ), including the exact overshoot θ²δ⁴/(256λ). The inequalities (B) and (C), other limiters and the checks of section 6 are
not in Lean, and the three-cell range of section 3 is not stated there as a theorem. The run is recorded in `lean/RusanovLimit.check.txt`; `lean/check_rusanov_limit.py` repeats it and compares
the Lean scheme with `blind/scheme.py` on 300 rational stencils.

Labels: **PROVED BY HAND**; **EXACT CHECK** (rational or symbolic arithmetic by a program, for all values unless we say "at points");
**SAMPLED** (tried on finitely many points, support only).

**Independent derivation.** A clean-room AI session that had not seen this note was given only the scheme and the question, and
reached the same limit with its own proof. The question hinted at the answer for θ = 2. It was one run of gpt-6.3-astra at high effort,
6 minutes. One of us (an AI session on our team) read its Rusanov proof in full and found no gap; the Lean proof
follows its steps 2 to 13, with steps 4 and 13 argued a little differently, and does not use its step 14. Details: `blind/README.md`.

Script: `uv run python -B research/muscl-hancock/rusanov_limit.py [section ...]`. Test: `tests/test_rusanov_limit.py`.

## 1. Scheme

u_t + (u²/2)_x = 0, data |w_i| ≤ 1. With D₋ = w_i − w_{i−1} and D₊ = w_{i+1} − w_i, h_i is half the limited slope: h_i = 0 if D₋D₊ ≤ 0;
otherwise h_i has their common sign and |h_i| = ½ min(θ|D₋|, θ|D₊|, |D₋ + D₊|/2).

    R_i = w_i + h_i(1 − λw_i),   L_i = w_i − h_i(1 + λw_i)          (predicted faces)
    F(a, b) = (a² + b²)/4 − max(|a|, |b|)(b − a)/2                  (Rusanov flux)
    w_i' = w_i − λ[F(R_i, L_{i+1}) − F(R_{i−1}, L_i)]

## 2. Necessity (PROVED BY HAND)

Let λ > 2/θ − 1 and take the data (1, 1, 1, 1 − e, 1 − 2θe) with 0 < e ≤ 1/θ, so that |w| ≤ 1. The middle cell and its left neighbour
have h = 0, so R_{i−1} = L_i = R_i = 1. In cell i+1 the differences are −e and −(2θ − 1)e. The three terms of the limiter are θe,
θ(2θ − 1)e ≥ θe and θe, so h_{i+1} = −θe/2. Hence

    L_{i+1} − 1 = (θe/2)[λ(1 − e) − (2/θ − 1)],

which is positive once e is small. For b ≥ 1, F(1, b) = ½ − (b − 1)²/4, and F(1, 1) = ½. So

    w_i' − 1 = λ(L_{i+1} − 1)²/4 > 0,

although all five data are ≤ 1. ∎

**The overshoot is tiny.** Write δ = λ − (2/θ − 1). The best e of this family is δ/(2λ), which is ≤ ½ ≤ 1/θ, and it gives exactly
w_i' − 1 = θ²δ⁴/(256λ). For θ = 3/2 and δ = 0.1 that is 2.0e-6; for δ = 0.01 it is 2.6e-10. We did not look for the data with the largest overshoot.

## 3. Sufficiency: reduction to two inequalities (PROVED BY HAND)

Let 0 < λ ≤ 2/θ − 1. As θ ≥ 1, λ ≤ 1. The proof uses only two facts about the limiter:

    (i) h_i = 0 if D₋D₊ ≤ 0, otherwise h_i has the common sign;     (ii) |h_i| ≤ (θ/2) min(|D₋|, |D₊|).

From (ii), (1 + λ)|h_i| ≤ min(|D₋|, |D₊|). The third term |D₋ + D₊|/2 of the limiter is not used.

1. **Faces stay in range.** |R_i − w_i| = |h_i|(1 − λw_i) ≤ |D₊| with the sign of D₊, so R_i lies between w_i and w_{i+1}. In the same way
   L_i lies between w_{i−1} and w_i. All faces are in [−1, 1].
2. **F is nondecreasing in a and nonincreasing in b.** ∂F/∂a is (a + |b|)/2 ≥ 0 where |a| < |b|. Where |a| > |b| it is a + (a − b)/2 > 0
   for a > 0, and (b − a)/2 > 0 for a < 0. On a line b = const F is continuous and has at most two kinks, |a| = |b|, so it is monotone across
   them. For b use F(−b, −a) = F(a, b).
3. **Mirror symmetry.** Replace w_j by −w_{−j}. Then h is unchanged up to the order of the cells, R becomes −L and L becomes −R, and by
   F(−b, −a) = F(a, b) the new value becomes −w'. Facts (i) and (ii) are symmetric too. So it is enough to prove w_i' ≤ M.
   Let M = max(w_{i−1}, w_i, w_{i+1}); this is at most the maximum of the five. Write w = w_i.
4. **h_i = 0.** R_i = L_i = w, R_{i−1} ≤ M, L_{i+1} ≤ M, so w' ≤ w + λ[F(M, w) − F(w, M)] = w + λ max(|M|, |w|)(M − w) ≤ M.
5. **h_i = h > 0.** The data increase, so R_{i−1} ≤ w and L_{i+1} ≤ M. It is enough that

       (B)  λ[F(w, L) − F(R, M)] ≤ M − w,   R = w + h(1 − λw),  L = w − h(1 + λw).

6. **h_i = −k < 0.** The data decrease, so R_{i−1} ≤ M and L_{i+1} ≤ w. It is enough that

       (C)  λ[F(M, L) − F(R, w)] ≤ M − w,   R = w − k(1 − λw),  L = w + k(1 + λw).

In 5 and 6, (1 + λ)|h_i| ≤ min(M − w, w + 1): one neighbour is ≤ M, the other is ≥ −1. We prove (B) and (C) on the whole set

    −1 ≤ w ≤ M ≤ 1,   0 ≤ λ ≤ 1,   h, k ≥ 0,   (1 + λ)h ≤ min(M − w, w + 1), same for k.                          (S)

*The proof gives a little more:* w_i' stays between the smallest and largest of w_{i−1}, w_i, w_{i+1}. It holds for every limiter
with (i) and (ii). Necessity needs a limiter that reaches the bound (ii) on the data of section 2.

## 4. Proof of (B) (PROVED BY HAND)

Put d = M − w, x = λw, a = R − w = h(1 − x), c = w − L = h(1 + x), and E = F(w, L) − F(R, M). To show: λE ≤ d. If d = 0 then
h = 0 and E = 0, so let d > 0. By (S), a and c lie between 0 and (1 + λ)h, and λ/(1 + λ) ≤ ½, so

    0 ≤ a, c ≤ d,    a, c ≤ 1 + w,    λh ≤ d/2,    λh ≤ (1 + w)/2,    d ≤ 1 − w.                                      (1)

The larger of |w|, |L| is w or −L, since L ≤ w; it is −L if w < 0. The larger of |R|, |M| is M or −R, since R ≤ M; it is M if w ≥ 0.
That leaves four cases. For w < 0 put v = −w.

**B1:** w ≥ 0, maxima w and M. E = h²x + d²/4 − aw − ad/2. As h ≤ d ≤ 1 and x ≤ 1, λE ≤ (λh)h x + d²/4 ≤ d/2 + d/4.

**B2:** w ≥ 0, maxima −L and M. E = 3c²/4 − a²/4 + d²/4 − ad/2 − 2hw ≤ 3c²/4 + d²/4 ≤ d² ≤ d.

**B3:** w < 0, maxima −L and M. E = 3c²/4 − a²/4 + d²/4 − ad/2 + 2hv. Now c = h(1 − λv) ≤ a, so 3c²/4 − a²/4 ≤ c²/2, and by (1)
λc²/2 ≤ (λh)c/2 ≤ (1 − v)d/4. Also d ≤ 1 + v gives λd²/4 ≤ (1 + v)d/4. These two add up to d/2. The rest, 2λhv − λad/2, is at most d/2:
- if v ≤ ½, 2λhv ≤ vd ≤ d/2;
- if v > ½, M ≥ −R says 2v ≤ d + a ≤ 2d, so 2λhv ≤ λh·2d ≤ (1 − v)d ≤ d/2.

**B4:** w < 0, maxima −L and −R. E = 3c²/4 + cv + (a² − d²)/4 + dv − ad/2 ≤ 3c²/4 + cv + dv. Put y = λv, so 0 ≤ y ≤ λ and c = h(1 − y). Then

    λE ≤ yd + y(1 − y)h + ¾(λh)h(1 − y)² ≤ d[y + (1 − y)/2 + 3(1 − y)/8] ≤ d,

where yh ≤ λh ≤ d/2, and in the last term λh ≤ ½, h ≤ d. ∎

## 5. Proof of (C) (PROVED BY HAND)

Now a = w − R = k(1 − x), c = L − w = k(1 + x), E = F(M, L) − F(R, w). (1) holds with k for h. The larger of |M|, |L| is M or −L, since
L ≤ M; it is M if w ≥ 0. The larger of |R|, |w| is w or −R, since R ≤ w; it is −R if w < 0.

**C1:** w ≥ 0, maxima M and w. E = wd + 3d²/4 + kw(1 − x) + k²x − cd/2. This is the tight case. Put k = sd, 0 ≤ s ≤ 1/(1 + λ), and

    g = λE/d = λ[w + 3d/4] + λs[w(1 − x) + d(λsw − (1 + x)/2)].

For fixed w, λ, s this is affine in d, and 0 ≤ d ≤ 1 − w, so it is enough to show g ≤ 1 at the two ends.
- d = 0: g = x + s x(1 − x) ≤ x + (1 − x) = 1.
- d = e := 1 − w: as λs ≤ ½ and 1 − x = (1 − λ) + λe, the second bracket is at most
  w(1 − x) + e(w − 1 − x)/2 = w(1 − x) − e²/2 − ex/2 ≤ w(1 − λ) + λew/2 ≤ (1 − λ) + λe/2. The last quantity is ≥ 0, so

      g ≤ λ(1 − e/4) + (1 − λ)/2 + λe/4 = (1 + λ)/2 ≤ 1.

**C2:** w ≥ 0, maxima M and −R. E = wd + 3d²/4 + k²x + a²/2 − cd/2. Here k²x + a²/2 = k²(1 + x²)/2 ≤ kd(1 + x)/2 = cd/2, and
d ≤ 1 − w, so E ≤ wd + 3d²/4 ≤ d.

**C3:** w < 0, maxima M and −R. E = 3d²/4 − dv − λk²v + a²/2 − cd/2. By a² ≤ ad and a − c = 2λkv,
E ≤ d[3d/4 − v + λkv] ≤ d[3(1 + v)/4 − v + v/2] = d(3 + v)/4 ≤ d.

**C4:** w < 0, maxima −L and −R. E = d²/4 − kv(1 − λv) − λk²v + (a² + c²)/2 − cd/2. Drop the two negative terms and use c² ≤ cd, a² ≤ ad
and a ≤ 1 + w = 1 − v: E ≤ d²/4 + a²/2 ≤ d[(1 + v)/4 + (1 − v)/2] = d(3 − v)/4 ≤ d. ∎

If E < 0 there is nothing to show, and otherwise λE ≤ E, so the bounds on E in B2, C2, C3 and C4 are enough.

**Where it is tight.** In C1 take w = 1 − e, M − w = te with 0 < t ≤ 1, and k = te/(1 + λ). As e → 0 the ratio [(M − w) − λE]/(M − w) tends
to (1 − λ)/(1 + λ). At λ = 2/θ − 1 this is θ − 1, which agrees with the smallest ratio in our earlier samples at the limit (SAMPLED). We did not
prove that nothing smaller occurs.

## 6. Computer checks of (B) and (C)

- **EXACT CHECK.** The formula for E in each of the eight cases is an identity between polynomials in w, d, k, λ.
- **EXACT CHECK, by the solver z3** (nonlinear real arithmetic; it rests on z3 being right). For each case we ask for a point of (S) with λE > d,
  or, in some cases, with E > d, where "no such point" says more because λ ≤ 1. The solver gets the faces and the flux, not our formulas. The answer is "unsat", no such point, in
  seven cases: all but C1. It also finds no point of (S) outside the cases. B3 took 27 s; other ways to write B3 and C1 ran out of time.
- **C1 is not settled reliably by z3.** We ran it three times: "unsat" after 52 s, "unknown" after 91.5 s (the script stops z3 at 90 s),
  and "unknown" after 601 s with the limit raised to 600 s. So z3 settled C1 in one run of three. "Unknown" means that z3 gave no answer in the
  time limit; it does not mean that it found a point. C1 rests on the hand proof in section 5, and the hand proof does not use z3 anywhere.
- **SAMPLED, exact at points.** We tried to break (B) and (C) at 14,641 grid points of (S), which include the edges (λ = 0 and 1, w = ±1, M = 1)
  and values next to them, and at 8,420 points where the two arguments of a max tie or a face is 0. No failure. The main inequalities
  of sections 4 and 5 (function `steps`) also hold at all of these points with d > 0.
- **SAMPLED, binary64.** 3,962,553 random points of (S), with a third of each variable's values pushed towards an edge and M − w > 1e-7: the smallest ratio is 3.6e-6 for (B) and
  5.1e-7 for (C), so no failure.
- **SAMPLED, exact at points.** The full scheme, 30,000 random rational stencils, θ in {1, 5/4, 3/2, 7/4}, λ at 1, 0.99 and ½ times the limit: always within the
  three-cell range. The overshoot formula of section 2 agrees exactly for θ in {1, 5/4, 3/2, 7/4, 2}.
- **SAMPLED, binary64.** A separate hill-climbing search on five-cell data, with its own code for the scheme, at seven values of θ with
  100,000 starts each. At the limit it found no overshoot above rounding (3e-16); at 1.1 times the limit it found overshoots at every
  one of the seven θ. That script is not in this repository.

## 7. What this does not cover

- Only scalar Burgers in one dimension, with exact arithmetic. For |u| ≤ A scale: the condition is A dt/dx ≤ 2/θ − 1.
- If the data stay away from ±1, a larger step may be fine. The theorem is about all data with |w| ≤ 1.
- Only this flux, with max(|a|, |b|) from the two faces, and this predictor. Sufficiency covers limiters with (i) and (ii); no others.
- Just above the limit the overshoot is tiny (section 2). We make no claim that anyone would notice it in a run.
- We have not linked this scheme to any code that people run.
- It says nothing about total variation, entropy, accuracy or convergence.

**Prior art.** Tong, Yan and Chen, "On a class of robust bound-preserving MUSCL-Hancock schemes", J. Comput. Phys. 474 (2023) 111805,
publish sufficient conditions, at the CFL number (√3 − 1)/2. That is the point θ = 2(√3 − 1) of the curve 2/θ − 1. We have read only
the preview of the paper, so part of the curve may follow from their proof.
