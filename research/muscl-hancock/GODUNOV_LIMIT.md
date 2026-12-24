# MUSCL-Hancock with the Godunov flux on Burgers: the exact step limit

**Result (PROVED BY HAND, with three polynomial identities and one root count by EXACT CHECK).** For the scheme below, limiter parameter 1 ≤ θ ≤ 2 and
λ = Δt/Δx > 0: every new value stays between the minimum and maximum of its five-cell stencil, for all data with |w| ≤ 1,
**if and only if λ ≤ min(β(θ), 4 − 2θ)**. β(θ) is defined in section 2; for θ = 2 no positive λ works.

| θ | 1 | 1.25 | 1.5 | 1.521368 (curves cross) | 1.6 | 1.75 | 1.9 | 2 |
|---|---|---|---|---|---|---|---|---|
| limit | 1 | 0.987822 | 0.960093 | 0.957265 | 0.8 | 0.5 | 0.2 | none |
| set by | β | β | β | both | 4 − 2θ | 4 − 2θ | 4 − 2θ | 4 − 2θ |

The companion note `RUSANOV_LIMIT.md` treats the same scheme and data with the Rusanov flux: the limit there is 2/θ − 1, here it is
min(β(θ), 4 − 2θ).

**Labels.** PROVED BY HAND: the argument is written out here in full. EXACT CHECK: computed in rational arithmetic by
`godunov_limit.py`. SAMPLED: tried on finitely many data, proves nothing. The three identities (the discriminant in d,
Q(1, θ) = 16(θ − 1)², and the short form of β put into Q) and the root count (Sturm, where the curves cross) are all in section 2.
The sufficiency proof (section 4) is entirely by hand and uses none of the four. The proof was written and checked by one AI session on our team. Since then two
further AI sessions on our team have each read every step of the hand proof and found no fault. No one outside the team has
checked it. This hand proof is not machine-checked; the limit in its short form is, see the next paragraph.

**Lean.** `lean/GodunovLimit.lean` proves the limit in Lean 4 with Mathlib (`exact_limit`, no `sorry`, standard axioms only): for
1 ≤ θ ≤ 2 the t₀ of section 2 exists and is unique, and for every λ > 0 the range is kept if and only if λ ≤ min(D(t₀), 4 − 2θ), where
D(t₀) is the short form of β. It follows the proof of the independent derivation below, not sections 3 and 4. The quartic, the
curve crossing and the equality of D(t₀) with the first definition of β are not in Lean. The run is recorded in
`lean/GodunovLimit.check.txt`; `lean/check_godunov_limit.py` repeats it and compares the Lean scheme with `blind/scheme.py` on 300 rational stencils.

**Independent derivation.** A clean-room AI session that had not seen this note was given only the scheme and the question, and
reached the same limit with its own proof. The question hinted at the answer for θ = 2. It was one run of gpt-6.3-astra at high effort,
6 minutes. One of us (an AI session on our team) read its Godunov proof in full and found no gap; the Lean proof
follows it, with steps 4, 20 and 21 argued a little differently and one reason added in step 12. Details: `blind/README.md`.

Run: `uv run python research/muscl-hancock/godunov_limit.py` (seconds, standard library only). Tests: `tests/test_godunov_limit.py`.

## 1. Scheme

u_t + (u²/2)_x = 0. For a cell i put D⁻ = w_i − w_{i−1}, D⁺ = w_{i+1} − w_i. If D⁻D⁺ ≤ 0 then h_i = 0. Otherwise h_i has their
common sign and

    |h_i| = ½ min(θ|D⁻|, θ|D⁺|, |D⁻ + D⁺|/2).

Faces: R_i = w_i + h_i(1 − λw_i) and L_i = w_i − h_i(1 + λw_i). With x⁺ = max(x, 0) and x⁻ = min(x, 0),

    F(a, b) = ½ max((a⁺)², (b⁻)²),      w_i' = w_i − λ(F(R_i, L_{i+1}) − F(R_{i−1}, L_i)).

For one update we write the stencil as (a, v, w, u, z), and k = h_{i−1}, h = h_i, P = R_{i−1}, R = R_i. So

    P = v + k(1 − λv),   R = w + h(1 − λw).

M and m are the maximum and minimum of the five values.

**Mirror.** Replace the data by (−z, −u, −w, −v, −a). Then slopes keep their value, each R becomes minus the matching L and the
other way round, F(−b, −a) = F(a, b), and w' becomes −w'. PROVED BY HAND.

**Scaling.** step(cu, λ/c) = c·step(u, λ) for c > 0. So if some data with |w| ≤ 1 overshoot at λ, they overshoot at every
larger λ/c after multiplication by c < 1. PROVED BY HAND.

## 2. β(θ)

For 0 < λ ≤ 1 and 0 ≤ d ≤ ½ let

    q = 1 + θ(1 − λ)/2 + λθd/2,   g(d) = q − dq²/2,   φ(λ, d) = λg(d).

β(θ) is the smallest λ in (0, 1] with max over 0 ≤ d ≤ ½ of φ(λ, d) ≥ 1. All of the following is PROVED BY HAND except where marked.

- *q ≤ 2 and dq ≤ 1*, since q = 1 + (θ/2)(1 − λ(1 − d)) and θ ≤ 2.
- *β exists.* φ(1, 0) = 1, φ is continuous, and φ → 0 as λ → 0. So the maximum is below 1 for λ < β and equals 1 at λ = β.
- *Once φ reaches 1 it stays above.* Fix d in (0, ½]. Where φ ≥ 1, also g ≥ 1, and
  ∂φ/∂λ = g − λθ(1 − d)(1 − dq)/2 ≥ 1 − (1 − d) > 0. So φ(λ₀, d) ≥ 1 implies φ(λ, d) > 1 for λ₀ < λ ≤ 1. (∗)
- *The maximum is inside the range.* If β < 1, then at λ = β: φ(β, 0) = 1 − (1 − β)(1 − θβ/2) < 1, and
  φ(β, ½) = βq(1 − q/4) ≤ β < 1. So the maximum 1 is reached at some d* with 0 < d* < ½, and d* is a double root of
  βg(d) − 1, a cubic in d.
- *The quartic.* The discriminant in d of λg(d) − 1 is λ⁶θ³Q(λ, θ)/256 (EXACT CHECK, polynomial identity) with

      Q = θ³λ⁴ + (12θ² − 4θ³)λ³ + (7θ³ − 20θ² + 4θ)λ² + (12θ² − 6θ³ + 48θ)λ + 2θ³ + 12θ² − 84θ + 16.

  So β < 1 implies Q(β, θ) = 0.
- *Which root.* Q has at most one root in λ on [0, 1], since it is increasing there:
  ∂Q/∂λ = θ[4θ²λ³ + 12θ(3 − θ)λ² + 2(7θ² − 20θ + 4)λ + 6θ(2 − θ) + 48], and 7θ² − 20θ + 4 > −10.3, so the bracket exceeds
  48 − 20.6 > 0. Also Q(1, θ) = 16(θ − 1)² (EXACT CHECK).
- *θ > 1:* at λ = 1, g(0) = 1 and g'(0) = (θ − 1)/2 > 0, so the maximum exceeds 1 and β < 1. **β(θ) is the only root of Q in (0, 1].**
- *θ = 1:* Q(1, 1) = 0, so Q(λ, 1) < 0 for λ < 1, and β < 1 is impossible. **β(1) = 1, again the only root in (0, 1].**

**Short form of β.** This form comes from the clean-room session's answer (`blind/README.md`), simplified here. For 1 ≤ θ ≤ 2,

    t₀ = the root in [0, ¼) of (1 + 2t − t²)(1 + t)² = θ(1 + t²),   β(θ) = 1 − 4t₀² / ((1 + 2t₀ − t₀²)(1 + t₀)).

PROVED BY HAND, without the quartic. For 0 ≤ t < 1 put

    J(t) = (1 + 2t − t²)(1 + t)²/(1 + t²),   f(t) = 2t(θ − (1 + t)²)/(θ(1 − t²)).

The session's answer has the limit as 1 − f(t₀) with J(t₀) = θ.

- *The root.* 1 + 2t − t² and (1 + t)²/(1 + t²) = 1 + 2t/(1 + t²) are positive and strictly increasing on [0, 1), so J is too.
  J(0) = 1 and J(¼) = 575/272 > 2. So for every θ in [1, 2], J(t) = θ has exactly one root t₀ in [0, ¼).
- *t₀ maximizes f.* f'(t) = 2(1 + t²)(θ − J(t))/(θ(1 − t²)²) is positive for t < t₀ and negative for t > t₀. Put D = 1 − f(t₀).
- *Link to φ.* For 0 < λ ≤ 1 and 0 ≤ d ≤ ½ put t = q − 1 = (θ/2)(1 − λ(1 − d)), so 0 ≤ t < 1 and λd = λ − 1 + 2t/θ. Then
  φ(λ, d) = λ(1 + t) − λd(1 + t)²/2 = λ(1 − t²)/2 + (1 − 2t/θ)(1 + t)²/2. Hence φ ≥ 1 iff λ ≥ 1 − f(t), with equality in both at once.
- *β ≥ D.* At λ = β some d has φ = 1, so β = 1 − f(t) for its t, and f(t) ≤ f(t₀).
- *A formula at t₀.* θ = J(t₀) gives θ − (1 + t₀)² = 2t₀(1 − t₀)(1 + t₀)²/(1 + t₀²). (∗∗)
- *β ≤ D.* The right side of (∗∗) is ≥ 0, and it is ≤ 1 − t₀² because t₀² + 2t₀ ≤ 1. So 0 ≤ f(t₀) ≤ 2t₀/θ < ½ and ½ < D ≤ 1. Take
  λ = D and the d that belongs to t₀, Dd = 2t₀/θ − f(t₀) ≥ 0. Also d ≤ ½, since that says 4t₀/θ − f(t₀) ≤ 1 and 4t₀/θ < 1. So
  φ(D, d) = 1 with d in range, and β ≤ D. Therefore β = D.
- *Simplify.* (∗∗) in f gives f(t₀) = 4t₀²(1 + t₀)/(θ(1 + t₀²)). By the equation for t₀, θ(1 + t₀²) = (1 + 2t₀ − t₀²)(1 + t₀)², so
  f(t₀) = 4t₀²/((1 + 2t₀ − t₀²)(1 + t₀)). ∎

*It matches the quartic* (EXACT CHECK, polynomial identity). Let D(t) = 1 − 4t²/((1 + 2t − t²)(1 + t)). Then Q(D(t), J(t)) = 0 for all t in
[0, 1). D(t) = (1 + 3t − 3t² − t³)/((1 + 2t − t²)(1 + t)) has degree 3 over degree 3, J has degree 4 over degree 2, and Q has degree 4 in λ
and 3 in θ. So over the common denominator ((1 + 2t − t²)(1 + t))⁴(1 + t²)³, which is positive on [0, 1), the numerator has degree at most
4·3 + 3·4 = 24. The script finds the value 0 at the 60 points t = i/61, i = 1..60, so the numerator is zero identically. D(t₀) is the
right root, because ½ < D(t₀) ≤ 1 and Q has at most one root in λ on [0, 1].

**Which bound is smaller.** If θ ≤ 3/2 then 4 − 2θ ≥ 1 ≥ β. If θ > 3/2 then 4 − 2θ < 1, and β ≤ 4 − 2θ iff Q(4 − 2θ, θ) ≥ 0. That
polynomial in θ is positive at 3/2, negative at 2 and has exactly one root in between, θ_× = 1.521368… (EXACT CHECK, Sturm
sequence). So the limit is β for θ ≤ θ_× and 4 − 2θ for θ ≥ θ_×.

## 3. Above the limit it fails (PROVED BY HAND)

**Family A, used for 1 ≤ θ ≤ θ_×.** Data (1, 1, 1 − d, y, y) with y = 1 − 2θd, 0 < d < 1/(2θ).

- Admissible: all values lie in (0, 1].
- Slopes: k = 0, so P = 1. D⁻ = −d and D⁺ = −(2θ − 1)d. The three arguments are θd, θ(2θ − 1)d ≥ θd and
  |D⁻ + D⁺|/2 = θd. So h = −θd/2, with θ|D⁻| active (tied with the average). h_{i+1} = 0, so L_{i+1} = y > 0.
- R = 1 − d − (θd/2)(1 − λ(1 − d)) = 1 − dq, and L_i > 0. If R ≥ 0 (true for λ ≤ 1, as dq ≤ 1), then
  w' = 1 − d + (λ/2)(1 − (1 − dq)²), that is **w' − 1 = d(λg(d) − 1)**.

*1 < θ ≤ θ_×.* Take d = d* from section 2. It is below 1/(2θ): by (∗), φ(1, d*) > 1. At λ = 1 the condition g(d) ≥ 1 reads
(1 + θd/2)² ≤ θ, that is d ≤ 2(√θ − 1)/θ, which is below 1/(2θ) for θ < 25/16 = 1.5625. By (∗) φ(λ, d*) > 1 for every λ in (β, 1], so
w' > 1 = M. Scaling covers λ > 1.

*θ = 1.* Here β = 1 and λ must exceed 1. For 1 < λ < 2, φ(λ, 0) = λ(3 − λ)/2 > 1, so φ(λ, d) > 1 for small d > 0, where also R > 0.
Scaling covers λ ≥ 2.

**Family B, valid for all 1 ≤ θ ≤ 2, used for θ ≥ θ_×.** Data (−1, −p, w, w, w) with 0 < p < 1/(2θ) and w = (1 − 2θp)/(2θ − 1). (This is
v = (1 − w)/(2θ − 1) − w of the original sketch, with the letters changed.)

- Admissible: 0 < w < 1.
- Slope of the left neighbour: w + 1 = 2θ(w + p), so θ|D⁺| = |D⁻ + D⁺|/2 = θ(w + p). The third argument θ(1 − p) is no smaller, since
  (1 − p) − (w + p) = 2(θ − 1)(1 − p)/(2θ − 1) ≥ 0. So k = θ(w + p)/2.
- P − w = (w + p)[(θ/2)(1 + λp) − 1], which is positive iff λp > 2/θ − 1.
- h = h_{i+1} = 0, so R = L_i = L_{i+1} = w, and w' = w + (λ/2)(P² − w²) > w = M.

For every λ > 4 − 2θ there is such a p, because (2/θ − 1)/λ < 1/(2θ). No scaling is needed. For θ = 2 this covers every λ > 0.

The script runs the scheme itself on these data for 13 values of θ from 1 to 2, at 1.001 × limit (λ = 0.001 for θ = 2), and finds the
overshoot each time (EXACT CHECK at those θ).

## 4. At or below the limit it holds (PROVED BY HAND)

Let λ ≤ min(β, 4 − 2θ), so λ ≤ 1. Then 1 ± λx ≥ 0 for every |x| ≤ 1. Two lemmas, then the mirror.

### Lemma U. If P > 0, then w + (λ/2)(P² − (R⁺)²) ≤ M.

**v ≥ w.** Then k ≤ 0 (its sign is that of w − v, or it is 0) and h ≤ 0. So 0 < P ≤ v, hence v > 0. If v = w then h = 0, R = v and the
claim is clear. Otherwise let d = v − w, δ = d/v, μ = λv ≤ λ. It is enough to show (λ/2)(v² − (R⁺)²) ≤ d, for then the left side is at
most w + d = v.

- **U2, δ ≥ ½:** (λ/2)v² = (μ/2)v ≤ v/2 ≤ δv = d.
- **U3, δ < ½:** |h| ≤ θd/2 gives R ≥ w − (θd/2)(1 − λw) = v(1 − δq) with q = 1 + θ(1 − μ + μδ)/2 ≤ 2. So δq < 1, and
  (λ/2)(v² − R²) ≤ (λ/2)v²(1 − (1 − δq)²) = d·μ(q − δq²/2) = d·φ(μ, δ) ≤ d, because μ ≤ β and δ ≤ ½. *Apart from
  λ ≤ 1, this is the only place β is used.*

**v < w.** Then k ≥ 0 and h ≥ 0, so R ≥ w. We show P ≤ w⁺; then (P)² ≤ (R⁺)² and the left side is at most w ≤ M.

- **U4, v ≥ 0:** k ≤ θ(w − v)/2 ≤ w − v and 0 ≤ 1 − λv ≤ 1, so P ≤ w.
- **U5, v = −p < 0:** k ≤ K(w) = min(θ(w + p)/2, (w + 1)/4); the second bound uses the averaged argument and w_{i−2} ≥ −1. So
  P ≤ −p + K(w)(1 + λp).
  - *w ≥ 0.* Let p₀ = (w + 1)/(2θ) − w, where the two arguments of K agree; p₀ ≤ 1/(2θ) as 2θ ≥ 1.
    For p ≤ p₀, λp ≤ (4 − 2θ)/(2θ) = 2/θ − 1, so (θ/2)(w + p)(1 + λp) ≤ w + p and P ≤ w. *This is the only
    place 4 − 2θ is used.*
    For p ≥ p₀, (w + 1)(1 + λp)/4 ≤ w + p is needed. Both sides are linear in p, with slopes λ(w + 1)/4 ≤ ½ on the left and 1 on
    the right, so it is enough to have it at one smaller p ≥ 0. If p₀ ≥ 0, it holds at p₀ by the case before. If p₀ < 0, then
    w + 1 < 2θw, and at p = 0 it reads (w + 1)/4 < θw/2 ≤ w. True.
  - *w < 0.* K is nondecreasing in w, so P is at most the bound for w = 0, which is ≤ 0. This contradicts P > 0, so the case is empty. ∎

### Lemma D. If R > 0, then w − (λ/2)(R² − (P⁺)²) ≥ m. (Needs only λ ≤ 1.)

- **D1, v ≥ w.** h ≤ 0, so R ≤ w, w > 0 and v > 0. k ≤ 0 with |k| ≤ θ(v − w)/2 ≤ v − w, so P ≥ v − (v − w) = w ≥ R. The left side is
  at least w ≥ m.

Now v < w, so h, k ≥ 0. Let d = w − v. It is enough to show (λ/2)(R² − (P⁺)²) ≤ d, for then the left side is at least v ≥ m. Recall
h ≤ θd/2 ≤ d, and with x = λw, R = w + h(1 − x).

- **D2, v ≥ 0.** Here 0 ≤ x ≤ 1 and P ≥ v. R − v ≤ d(1 + θ(1 − x)/2). And R + v = 2w − d + h(1 − x) ≤ 2w, so λ(R + v)/2 ≤ x. Hence
  (λ/2)(R² − v²) ≤ d·x(1 + θ(1 − x)/2) ≤ d, since 1 − x(1 + θ(1 − x)/2) = (1 − x)(1 − θx/2) ≥ 0.
- **D3, v < 0, w ≤ 0.** h ≤ (u − v)/4 ≤ ½, so R = h − |w|(1 − λh) ≤ h, and (λ/2)R² ≤ h²/2 ≤ d/4.
- **D4, v < 0 < w.** h ≤ θ(u − w)/2 ≤ 1 − w if u > w, and h = 0 otherwise, so R ≤ 1. Also R ≤ w + d ≤ 2d. So (λ/2)R² ≤ R/2 ≤ d. ∎

### The two bounds

*Upper bound w' ≤ M.* The inflow F(P, L_i) is one of three things.

1. ½P² with P > 0. The outflow F(R, L_{i+1}) is at least ½(R⁺)², so Lemma U gives w' ≤ M.
2. ½L_i² with L_i < 0. The outflow is at least ½(L_{i+1}⁻)². In the mirrored data −L_i is the right face of the middle cell and
   −L_{i+1} that of its left neighbour, so Lemma D for the mirrored data gives −w' ≥ −M.
3. Zero. Then w' ≤ w ≤ M.

*Lower bound w' ≥ m.* This is the upper bound for the mirrored data. ∎

## 5. One step of the sketch was wrong

The sketch we started from dropped L_{i+1} from the outflow in every case, and asked for
w + (λ/2)(max((P⁺)², (L_i⁻)²) − (R⁺)²) ≤ M. **That inequality is false.** For constant data −1 the left side is −1 + λ/2 while M = −1
(EXACT CHECK). Dropping L_{i+1} is fine when the inflow comes from P (case 1). When it comes from L_i, the term (L_{i+1}⁻)² must be kept
and (R⁺)² can go; Lemma D then does the work. The claim itself is not affected.

## 6. Tests of the proof (SAMPLED)

6000 random rational stencils and their mirror images, drawn near both families and at random, 12 values of θ from 1 to 1.98, λ at or
below the limit (its lower rational bracket, within 2⁻⁶⁰). In exact arithmetic every new value stayed in range, and every
intermediate inequality of Lemmas U and D held. All cases U2 to U5 and D1 to D4 occurred. This guards against slips in the algebra; the
proof does not rest on it.

## 7. What this does not cover

- Only scalar Burgers, only the Godunov flux, only this limiter with the half-step predictor above, and only exact arithmetic. Not
  systems, other fluxes, other limiters or rounding.
- The bound is for data with |w| ≤ 1. For |w| ≤ W replace λ by λW, by the scaling rule.
- The property is the range of the five-cell stencil in one step. It says nothing about total variation or entropy.
- A failure is not a blow-up. Close to the limit the overshoots are tiny. Earlier searches of ours saw less than 1% of the data range (SAMPLED,
  not rerun here), but that is not a bound for every λ ≤ 1: at θ = 2, λ = 1 the data (1, 1, 157/200, 7/50, 7/50) overshoot by 1.41% of
  their range (EXACT CHECK).
- We have not tied this scheme to a code that people run.
- **Prior work.** Berthon, Numer. Math. 104 (2006) 27–46, and Tong, Yan & Chen, J. Comput. Phys. 474 (2023) 111805, give sufficient
  conditions for MUSCL-Hancock under their own slope restrictions. We have read only a preview of the second. We have not compared
  their conditions with this limit, and we make no claim of priority.
