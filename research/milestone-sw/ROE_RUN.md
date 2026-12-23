# No CFL limit protects a whole Roe run

**There is one wet start from which Roe's scheme gives a negative depth at every
CFL limit, however small.** The start does not depend on the limit. Only the number
of steps does. We prove this by hand in real arithmetic, for the order-1 scheme
without entropy fix, on two cells with outflow boundaries and on longer grids that
hold the same Riemann problem.

For **one** step from wet data there is a sharp positive limit
([ROE_WET](ROE_WET.md)): state CFL about 0.885433, proved in Lean, and wave CFL about
0.426203, proved by hand. For a **run** there is none. The two statements agree
because only the initial data are wet. Later inputs need not be, and here the middle
face stops being wet after a few steps ([table](#certified-runs)).

The reason is a mismatch. The step is limited by the speed in the emptying cell.
That bounds what the cell loses through its own momentum, as a fraction of its
depth. The cell also loses water because its neighbour moves away, and the step
limit does not bound that loss as a fraction of the depth. The cell's own momentum
shrinks along with its depth, and in the end the neighbour's part takes more than is
left.

| Part | Status |
|---|---|
| Two cells, outflow boundaries: Theorems 1 and 2 | Proved by hand and [in Lean][run-lean] (g = 1, state CFL) |
| PyClaw's own step rule with `cfl_max` ≤ 1/2, two cells: Corollary | Proved by hand, real arithmetic |
| Same Riemann problem on any longer grid: Theorem 3 | Proved by hand and [in Lean][run-lean] (g = 1, state CFL) |
| Inequalities (i) and (ii) | Proved by hand, and checked by an exact Sturm count |
| First negative step at state CFL 1/2, 1/10, 1/50 | Certified by program (intervals) |
| Three periodic cells h = (1, 1, 3), m = (0, −4, 4), every CFL | Conjecture; four CFL values certified |
| Binary64 PyClaw runs | Observed only |

[run-lean]: ../next-paper/roe-run-lean/RESULTS.md

## Statement

Take the [pinned Roe solver](../../physverify/solvers/vendor/clawpack/riemann/shallow_1D_py.py#L69-L95)
with `efix = False` in the
[order-1 step](../../physverify/solvers/vendor/clawpack/pyclaw/classic/solver.py#L311-L354),
real arithmetic, g = dx = 1, and λ = dt/dx. State CFL is λM, where M is the largest
|u| + √h over the cells of the step's own input. Wave CFL is λS, where S is the
largest absolute Roe speed over the faces. Always S ≤ M.

Use two cells with extrapolation boundaries. PyClaw refills the ghost cells before
every step, and each copies its nearest interior cell. The start is

    U₁ = (h, m) = (1/4, −7/10),    U₂ = (1, 1/10).

It is wet at every face: u₂ − u₁ = 29/10 < 3 = 2(√h₁ + √h₂), and the outer faces have
no jump.

**Theorem 1.** For every C > 0 there are finitely many steps, each with state CFL
at most C on its own input (so wave CFL at most C too), after which cell 1 has
strictly negative depth. All depths are positive before the last step. The state CFL
can be the same constant at every step, except possibly the last.

**Theorem 2.** Let 0 < c ≤ 1/2. Take any sequence of steps whose state CFL is
positive and at most 1/2 at every step, and at least c from some step on. Then after
finitely many steps the depth of cell 1 is zero or negative.

**Corollary (PyClaw's step rule).** Let PyClaw choose the steps, with
0 < `cfl_desired` ≤ `cfl_max` ≤ 1/2, any positive `dt_initial`, and `max_steps` and
`dt_max` large enough not to interfere. Call `evolve_to_time` once for each of finitely
many output times 0 < T₁ < … < Tₙ, with Tₙ ≥ 3. Assume that PyClaw's rounding allowance
(step 9) does not lengthen a step at an intermediate output time T₁, …, Tₙ₋₁. In real
arithmetic the depth of cell 1 becomes zero or negative before time 2.7. Lowering
`cfl_max` or `cfl_desired` does not prevent it. With a single call (n = 1) the assumption
holds by itself. The defaults are `cfl_max` = 1.0 and `cfl_desired` = 0.9, which the
corollary does not cover, and `order` = 2, while everything here is order 1.

**General g and dx.** Keep the depths, multiply the momenta by √g and the time steps
by dx/√g. The CFL numbers and depths do not change.

## Proof for two cells

Write x for the depth of cell 1, **−p** for its momentum, s = √x, q = 1/10 and
f₂ = q² + 1/2, the momentum flux of cell 2. Primes on x and p mean values after the
step. Put

    b(x) = √((1 + x)/2),    P(x) = s (q + (1 + s) b(x)).

**1. One step.** The outer faces join equal states, so both wave strengths are zero
there and they change nothing. At the middle face the Roe speeds are w − b and w + b,
with w = (q − p/s)/(1 + s). Both are ≤ 0 exactly when p ≥ P(x). Then the whole flux
difference goes to cell 1 and cell 2 does not change. A zero speed contributes to
neither cell, so equality is allowed. From the solver's two rows,

    x' = x − λ(p + q),    p' = p − λ(p²/x + x²/2 − f₂).

**2. Start.** At x = 1/4, b² = 5/8 < (4/5)², so P(1/4) < (1/2)(1/10 + 6/5) = 13/20 < 7/10.

**3. Two inequalities.** For 0 < x ≤ 1/4:

- (i) P' > 0 and P'' < 0.
- (ii) (P + q) P' > P²/x + x²/2 − f₂.

*Proof of (i).* Write P = q√x + √y + x b with y = (x + x²)/2. Each term increases. For
the second derivative:

- (q√x)'' < 0.
- (√y)'' = (2y y'' − y'²)/(4y^{3/2}). Here y'' = 1 and 2y − y'² = −1/4, so this is
  −1/(16 y^{3/2}). As y ≤ 5/32 < (2/5)², it is below −(1/16)(125/8) = −125/128.
- (x b)'' = 1/(2b) − x/(16b³) < 1/(2b) < 5/7, since b² > 1/2 > (7/10)².

The sum is below 5/7 − 125/128 < 0.

*Proof of (ii).* Let R = P/s = q + (1 + s)b and let R_s be its derivative in s. Since
db/ds = s/(2b), R_s = b + s(1 + s)/(2b) > 0. Also P' = (R + sR_s)/(2s) and P²/x = R². So
twice the gap in (ii) is

    2D = (sR + q)(R + sR_s)/s − 2R² − s⁴ + 2f₂
       = R (q/s + sR_s − R) + qR_s + 2q² + 1 − s⁴.

Here sR_s − R = −q − b + s²(1 + s)/(2b), and q/s ≥ 2q because s ≤ 1/2. Hence the bracket
is at least q − b + s²(1 + s)/(2b). Two products follow:

    R(b − q) = (1 + s)b² − q² − q s b ≤ (1 + s)(1 + s²)/2,
    R s²(1 + s)/(2b) ≥ (1 + s)b · s²(1 + s)/(2b) = s²(1 + s)²/2.

Dropping qR_s and 2q², which are positive,

    2D > 1 − s⁴ − (1 + s)(1 + s²)/2 + s²(1 + s)²/2 = (1 − s)(1 + s³)/2 > 0.  ∎

**4. The region p ≥ P(x) is kept.** Let 0 < x ≤ 1/4, p ≥ P(x), a = λp/x ≤ 1/2 with
λ > 0, and x' > 0. Then p' ≥ P(x').

Fix x and λ and lower p to P(x). This raises x', which stays in (0, x), and lowers a.
Along the way the derivative of p' − P(x') in p is

    1 − 2λp/x + λP'(x') > 0,

so it is enough to treat p = P(x). There x − x' = λ(P + q) and
p' = P(x) − σ(x − x'), with σ = (P²/x + x²/2 − f₂)/(P + q). By (ii), σ < P'(x). As P is
concave,

    P(x') ≤ P(x) − P'(x)(x − x') < P(x) − σ(x − x') = p'.

**5. p decreases.** p²/x ≥ R² > (q + 1/√2)² > f₂, so p' < p. So p ≤ 7/10 throughout.

**6. Cell 1 is the fastest, and state CFL equals wave CFL.** Since R > q + b > 4/5 and
s ≤ 1/2, p/x ≥ R/s > 8/5, while cell 2 has speed 1 + q = 11/10. So M = p/x + s. The
outer left face joins two copies of cell 1, so its Roe speeds are −p/x ± s, and one
of them has size M. PyClaw includes this face in its CFL number, hence S = M.
Moreover, with state CFL κ = λM,

    a = κ/(1 + s³/p),    s³/p ≤ s²/R < 5/16,    so    (16/21) κ < a < κ.

**7. The run ends (Theorem 2).** By steps 1–6, while x > 0 the recurrence in step 1
holds and 0 < a < 1/2. Let the state CFL be at least c from step k on. Then
a ≥ c₀ = 16c/21 from step k on. Suppose x stays positive forever. From step k on,
x' = (1 − a)x − λq < (1 − c₀)x, so x tends to 0. From x' > 0, a(1 + q/p) < 1, so
p > a q/(1 − a) > c₀q at every step from step k on. But from step k on also

    p' ≤ (1 − a)p + λf₂ ≤ (1 − c₀)p + λf₂,    λ = a x/p ≤ x/(2c₀q) → 0,

so p tends to 0. This is a contradiction. ∎

**8. Strictly negative (Theorem 1).** A smaller C is a stronger claim, so let C ≤ 1/2.
Use λ = C/(2M) at every step. By Theorem 2 a first step gives x' ≤ 0. If x' = 0,
enlarge that last step a little. x' = x − λ(p + q) falls strictly in λ, and the state
CFL stays below C. ∎

**9. PyClaw's rule (Corollary).** PyClaw proposes dt = dt_prev · `cfl_desired`/(the
wave CFL just seen), and
[rejects a step](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L524-L533)
whose wave CFL is above `cfl_max`. By step 6 that number is the state CFL. So every
accepted step has CFL at most `cfl_max` ≤ 1/2, and steps 1–6 apply to it.

*M grows.* With u = p/x and N = f₂ − x²/2 + qu, the recurrence gives, while x' > 0,

    u' − u = λN/x',    s − s' = λ(p + q)/(s + s') < λ(p + q)s'/x',

the last because x' = s'² < s'(s + s'). Here N > 0.51 − 1/32 > 0.47, while
(p + q)s' ≤ (4/5)(1/2) = 0.4. So u' + s' > u + s. This holds for any step with CFL at
most 1/2.

*Time.* The steps before the last satisfy Σλ(p + q) < 1/4, so Σλ < 5/2. The last one
adds at most (1/2)/M < 1/6, because M ≥ 33/10. The total is below 2.7. This needs no
lower bound on the CFL.

*Output times.* PyClaw
[adjusts the proposed dt](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L547-L552)
in two ways, where `tend` is the output time of the current call.

- If t + dt > `tend`, it shortens the step to dt = `tend` − t. This only lowers the CFL,
  possibly below `cfl_desired`.
- If `tend` − t − dt < 10⁻¹⁴ t, it also sets dt = `tend` − t. This rounding allowance can
  lengthen a step slightly. A lengthened step above `cfl_max` is rejected, and the retry
  may be lengthened again. We do not treat this case: the corollary assumes that no step
  is lengthened at an intermediate output time. In the last call, where `tend` ≥ 3, it
  cannot happen while the depth is positive. At t = 0 the allowance is zero. Later
  t < 5/2 and the proposed dt is at most (1/2)/M_old < 1/6, with M_old as below.

*The CFL from some step on.* Let M_old and M_new be the values of M at the last accepted
step and now. After an accepted step, shortened or not, PyClaw proposes
dt = `cfl_desired`/M_old. The CFL is then `cfl_desired` · M_new/M_old > `cfl_desired`,
unless this step is shortened. If the step is rejected, the retry has CFL exactly
`cfl_desired`. It is smaller than the rejected step, so it is not shortened, and it is
accepted. Hence every accepted step after the first that is not shortened has CFL
between `cfl_desired` and `cfl_max`.

Suppose the depth of cell 1 stays positive forever. Then all accepted steps end before
2.7, so the last output time is never reached and there are infinitely many of them. An
accepted shortened step ends exactly at an output time, and there are finitely many of
those. So from some step on no accepted step is shortened, the CFL is at least
`cfl_desired`, and Theorem 2 gives a contradiction. The corollary says zero or negative
because here we may not adjust the last step. ∎

## Longer grids

The boundary is not the cause. Put N ≥ 1 more cells to the left, all equal to U₁ at
the start, and any number of cells equal to U₂ to the right, with extrapolation at
both ends. M is now the maximum over the whole grid.

**Theorem 3.** Theorems 1 and 2 hold on this grid too, for the cell that starts as
the rightmost copy of U₁.

*Proof.* Call that cell 1, and number the cells to its left 2, 3, …, N + 1 going left.
Write each as depth x, momentum −p, r = √x, v = p/x. Cells right of cell 1 are equal and
stay so while both speeds at the right face of cell 1 are ≤ 0. We show that both Roe
speeds at every face to the left of cell 1 are negative. Then those faces take
nothing from the cell on their right, so cell 1 runs exactly as before.

*The left cells stay fast.* Let κ = 9/5 and let K be the set of states with x > 0 and
v ≥ κ + 2r. The start U₁ is in K, with equality. Cell 1 stays in K, because v grows by
step 9 and r falls. At a face between two states of K with roots r₁, r₂, the averaged
velocity is at most

    −κ − 2(r₁² + r₂²)/(r₁ + r₂) ≤ −κ − 2√((r₁² + r₂²)/2),

and adding √((r₁² + r₂²)/2) leaves it negative. So both speeds are negative.

It remains to show that K is kept. Let U = (x, v) be a left cell and V = (y, z) its right
neighbour, both in K, with state CFL at most 1/2. Then

    x' = x(1 − λv) + λzy,    p' = p − λ(F_U − F_V),    F = p²/depth + depth²/2.

Clearly x' ≥ x/2 > 0. Let c = √x'. Let r_m be the larger of r = √x and √y. The CFL condition
and K give λ(κ + 3r_m) ≤ 1/2, so λr_m ≤ 1/6. Also x' ≤ x + y/2 ≤ (3/2)r_m², so c < (5/4)r_m.
We need p' ≥ (κ + 2c)c², which is the same as

    p' − (κ + 3c)x' + c³ ≥ 0.                                              (∗)

Let G = F − (κ + 3c)p for a state. The left side of (∗) is

    [p − (κ + 3c)x + c³] − λG_U + λG_V.

*The term G_V.* We claim G_V ≥ −T with T = c³(κ + 3c/2). Let y = ρ². Then
G_V = ρ²z(z − κ − 3c) + ρ⁴/2 is a convex quadratic in z with its minimum at (κ + 3c)/2.

- If κ + 2ρ ≥ (κ + 3c)/2, G_V is least at z = κ + 2ρ, where −G_V is
  γ(ρ) = 3cκρ² + (6c − 2κ)ρ³ − (9/2)ρ⁴. Its derivative is 6ρ(c − ρ)(κ + 3ρ), so
  γ(ρ) ≤ γ(c) = T.
- Otherwise ρ < ρ₀ = (3c − κ)/4 < c, and −G_V ≤ ρ²(κ + 3c)²/4 − ρ⁴/2. This increases in ρ
  up to ρ₀, where it equals γ(ρ₀) ≤ T.

*The rest.* So (∗) follows from

    H = x(v − κ − 3c)(1 − λv) + c³ − λx²/2 − λT ≥ 0.

With x, λ and c held fixed at their actual values, H is concave in v. (c depends on v
through x', but we do not vary it.) As κ + 2r ≤ v ≤ 1/λ, we check the two ends, where we
use only facts about the actual values: c < (5/4)r_m, c² = x' ≥ x/2 and λ(κ + 3r_m) ≤ 1/2.

- At v = κ + 2r, H = (c − r)² [(c + 2r) − λ(κ(c + 2r) + (3/2)(c² + 2cr + 3r²))]. Since
  c² + 2cr + 3r² ≤ (c + 2r)², this is at least
  (c − r)²(c + 2r)[1 − λ(κ + 3r) − (3/2)λc] ≥ (c − r)²(c + 2r)(1 − 1/2 − 5/16) ≥ 0.
- At v = 1/λ, H = c³(1 − λ(κ + 3c/2)) − λr⁴/2. Here λ(κ + 3c/2) ≤ λ(κ + 3r_m) ≤ 1/2, and
  λr⁴/2 ≤ r³/12. From x' ≥ x/2, c³ ≥ r³/2^{3/2} > r³/3. So H ≥ r³/6 − r³/12 > 0.

So K is kept, and all left cells keep positive depth.

*Cell 1's step does not become too small.* Cell 1 needs its own CFL λ(v₁ + r₁) bounded
below. For a left cell, v' is an average of v and z with weights x(1 − λv)/x' and λzy/x',
plus λ(y² − x²)/(2x'). The last term is at most (λzy/x') · y/(2z), and y ≤ z²/4 in K.
Hence v' ≤ max(v, 9z/8). As v₁ never decreases, induction over the steps gives
v ≤ (9/8)^{j−1} v₁ in cell j. Also r ≤ v/2, and the cells on the right are slower than
cell 1. So M ≤ (3/2)(9/8)^N v₁, and

    λ(v₁ + r₁) ≥ (2/3)(8/9)^N λM.

Thus grid CFL at most 1/2 at every step, and at least c from some step on, gives cell 1 a
CFL at most 1/2 at every step, and at least c₁ = (2/3)(8/9)^N c > 0 from that step on. So
steps 7 and 8 apply. ∎

This does not extend the corollary to longer grids. There the largest wave speed can
be smaller than M, and we did not treat that rule.

## Three periodic cells

**Conjecture.** From h = (1, 1, 3), m = (0, −4, 4) on three periodic cells, the start in
[ROE_LATER](ROE_LATER.md), a negative depth occurs at every state CFL C > 0.

Certified evidence, with constant state CFL: the first negative depth is in cell 1, at
step 4 for C = 2/5, step 31 for 1/10, step 76 for 1/20 and step 236 for 1/50. We have no
proof, because the neighbour of the emptying cell now changes during the run.

Not every periodic version fails. From h = (1, 1/4, 1), m = (0, −7/10, 1/10), 100 steps at
C = 1/2 and at C = 1/10 gave no negative depth, and the smallest depth at the end was
above 0.68.

There is no conflict with [ROE_TWO_CELLS](ROE_TWO_CELLS.md), which proves positivity for
every run on two **periodic** cells at state CFL ≤ 1/2: there the two cells also meet at
the closing face, which has the same speeds and opposite waves, whereas outflow
boundaries give nothing back.

## Certified runs

The [script](roe_run.py) evaluates the solver's formulas at all three faces, not the
recurrence, with outward-rounded intervals. Every λ is rational. The script proves that
the state CFL is at most C and within one part in 10¹² of it. It also checks at every
step that the middle speeds are negative, that cell 2 does not change, that the outer
left face has the largest speed, and that this speed grows.

| State CFL | First negative step | Depth of cell 1 | Time | First step whose input is not wet |
|---|---:|---:|---:|---:|
| 1/2 | 6 | −1.054e−4 | 0.4381 | 2 |
| 1/10 | 52 | −1.027e−11 | 0.5106 | 2 |
| 1/50 | 349 | −1.598e−41 | 0.5235 | 5 |

On a grid of five cells on each side, C = 1/2 and 1/10 give the same steps and depths.

The script checks (i) and (ii) by a second method. It writes P' and P'' and the gap in (ii),
each times a positive factor, as α(s) + β(s)R with R = √((1 + s²)/2) and rational polynomials
α, β. For P' and P'' a Sturm sequence shows that α² − β²R² has no root in [0, 1/2]. For (ii)
it shows that α and β have none. All three have the needed sign at s = 1/2.

    uv run --frozen python -B research/milestone-sw/roe_run.py

runs everything in about a minute. Add `algebra`, `runs`, `other` or `pyclaw` to run one
part.

## PyClaw in binary64

These are observations, not proofs. With the certified time steps, the pinned PyClaw step
behaves as follows.

| State CFL | Certified step | Binary64 step | Largest relative gap in cell 1 before it |
|---|---:|---:|---:|
| 1/2 | 6 | 6 | 7.5e−15 |
| 1/10 | 52 | 52 | 1.9e−8 |
| 1/50 | 349 | none by step 349 | above 1% from step 311 |

At 1/50 the depth is about 1e−15 when the gap passes 1%, and binary64 then says nothing
about the exact run. The certified run is the evidence there.

When PyClaw chooses the steps itself, starting from `dt_initial` = 0.1:

| `cfl_desired` | `cfl_max` | First step with depth ≤ 0 | Depth | Accepted wave CFL after step 1 |
|---:|---:|---:|---:|---|
| 0.45 | 0.5 | 7 | −4.507e−5 | 0.4500 to 0.4989 |
| 0.1 | 0.5 | 34 | −3.616e−6 | 0.1038 to 0.2530 |
| 0.1 | 0.12 | 50 | −1.736e−12 | 0.1000 to 0.1185 |
| 0.02 | 0.5 | 252 | −3.478e−12 | 0.0201 to 0.1065 |
| 0.9 | 1.0 | 2 | −7.784e−3 | 0.9978 |

The last row uses the default CFL settings, but still order 1. It is outside the proof.

## Limits

- Roe without entropy fix, order 1, one space dimension, flat bottom, real arithmetic.
  What an entropy fix does at this start is in [ROE_EFIX.md](ROE_EFIX.md).
  With two such fixes the depths stay positive up to an exact CFL limit: [ROE_EFIX_BOUND.md](ROE_EFIX_BOUND.md).
- The start is special. This does not say that typical runs fail.
- Theorems 1 to 3 concern outflow boundaries. The periodic case is a conjecture.
- Theorems 1 to 3 are [in Lean](../next-paper/roe-run-lean/RESULTS.md) for g = dx = 1 and state CFL. The other proofs
  are by hand only: wave CFL, general g and dx, and the corollary.
- HLL with Einfeldt's speeds keeps all depths positive from the same start at state CFL ≤ 1:
  [in Lean](../next-paper/hll-run-lean/RESULTS.md).
- Pelanti, Bouchut and Mangeney report a Roe crash at CFL 0.1 numerically, for data whose
  exact solution has a dry middle; see [ROE_PRIOR_WORK](ROE_PRIOR_WORK.md). Several
  related papers are still unread.
