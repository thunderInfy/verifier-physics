# Two periodic Roe cells stay positive from a wet start

**On one or two periodic cells, every depth stays strictly positive
for any finite number of steps.** We prove this by hand.

Use real arithmetic, the classic Python order-1 Roe update with
`efix = False`, g = dx = 1, no sources and no capacity scaling.
Start with hᵢ > 0, uᵢ = mᵢ/hᵢ and all exact fans wet. For two
cells the [wet condition](ROE_WET.md) on both oriented faces is

    |u₀ − u₁| < 2(√h₀ + √h₁).

At each step choose any dt ≥ 0 with dt M ≤ 1/2, where
M = maxᵢ (|uᵢ| + √hᵢ) on that step's input. We impose no later
fan condition.

Under these assumptions **three cells and three steps are separately
minimal** for a nonpositive depth. The result here rules out smaller
grids at any finite step. [ROE_HALF](ROE_HALF.md) rules out earlier
loss on any finite periodic grid. The [interval certificate in
ROE_LATER](ROE_LATER.md) attains both minima with a negative depth.

For one cell the [physical periodic update](PERIODIC_STEP.md#first-physical-update)
uses the self-face 0 → 0 on both sides. The jump is zero, so both
Roe waves vanish and the cell is unchanged at every step.

## A one-sided velocity bound

The [periodic fills](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L461-L504)
give faces 0 → 1 and 1 → 0. The [Roe routine](../../physverify/solvers/vendor/clawpack/riemann/shallow_1D_py.py#L69-L95)
gives identical speeds and opposite waves on them. Thus for each wave W
of speed s on 0 → 1, the [classic update](../../physverify/solvers/vendor/clawpack/pyclaw/classic/solver.py#L311-L351)
adds dt |s| W to cell 0 and subtracts it from cell 1, by combining
the negative and positive speed parts. Both totals are conserved.

Take C = √((h₀ + h₁)/2) as speed unit, dividing depths by C² and
momenta by C³ and multiplying dt by C. This preserves dt M and the
wave update, with the Roe sound speed now 1 throughout. Reflect once
if needed so the conserved mean velocity U = (m₀ + m₁)/2 is ≤ 0.
Negating velocities reverses and negates the speed pair, swapping the
depth wave coefficients and negating the corresponding momentum
components, so this preserves the two-cell evolution up to reflection.

Relabel by a cyclic shift at each input so h₀ ≤ h₁. We will maintain

    u₀ − u₁ ≤ 4.                                                   (1)

This holds initially since √h₀ + √h₁ ≤ 2 in these units. Either
ordering works at an initial tie. In the fixed orientation, the
shallower cell's velocity can exceed the deeper cell's by at most 4.
We need no lower bound on u₀ − u₁.

## The two contrasts

Write

    h₀ = 1 − x = a²,     h₁ = 1 + x = b²,     p = ab = √(1 − x²),
    y = (m₁ − m₀)/2,     d = p(u₀ − u₁)/2,     k = 2 dt ≤ 1/M.

Here 0 ≤ x < 1, and (1) says d ≤ 2p. Direct substitution gives

    u₀ = U + (1+x)d/p,     u₁ = U − (1−x)d/p,
    w = (a u₀ + b u₁)/(a+b) = U + xd/(1+p),
    y = Ux − pd = wx − d.

In particular M ≥ |w| + 2/(a+b) ≥ |w| + 1 by averaging with
weights a,b. Put

    G = max(1, |w|),     f = max(−1, min(w, 1)),     α = 1 − kG ∈ [0,1].

The waves on 0 → 1 have speeds w ± 1, depth components x ∓ d
and momentum components (w ± 1)(x ∓ d). Since |w ± 1| = G ± f,
the updated half differences X,Y of depth and momentum satisfy

    X = αx + kf d,     Y = αy − kf(x − wd),
    R = UX − Y = αpd + kf x(1 − z),     z = d²/(1+p).               (2)

The new depths are 1 − X and 1 + X. If |X| < 1 they are positive,
and R = (1 − X²)(u₀′ − u₁′)/2 in the old ordering.
To propagate (1) we need R ≤ 2(1 − X²) for
X ≥ 0, or −R ≤ 2(1 − X²) if X < 0 and we swap the cells.
At X = 0 we keep the old ordering, so only the first bound is needed.

## Proof of the bounds

**If d < 0**, put D = −d. Then w ≤ 0, so X ≥ 0 and

    X ≤ x + k(D − |w|x) = x + k(pD − |U|x) < 1.

Indeed pD = (1−x)(|u₀| − |U|) < (1−x)M. Also
M − |w| ≥ |u₀| − |w| = (1 + x/(1+p))D/p ≥ D/p.
We have M − G ≥ |f|(M − |w|), with equality for |w| ≥ 1 and
otherwise by (1 − |w|)(M − 1 − |w|) ≥ 0. Hence

    αp ≥ k(M − G)p ≥ k|f|D,
    R = −αpD − k|f|x + k|f|xD²/(1+p) ≤ 0.

Thus u₀′ ≤ u₁′, which suffices for (1).

**If d ≥ 0 and w > 0**, then w ≤ xd/(1+p) ≤ 2xp/(1+p) ≤ 1
since 2xp ≤ x² + p² = 1. Thus G = 1 and (2) expresses (X,R)
as a convex combination with weights 1−k,k of

    (x, pd)    and    (wd, wx(1 − z)).

The first point lies on or below the concave parabola r = 2(1 − t²)
at t = x by (1). For the second,

    0 ≤ wd ≤ 4xp²/(1+p) ≤ 2p/(1+p) < 1,

where p < 1 follows from w > 0 and U ≤ 0. If z ≥ 1 the second
ordinate is nonpositive. If z < 1 then wd ≤ xz ≤ z and

    wx(1 − z) ≤ 1 − z ≤ 2(1 − z²) ≤ 2(1 − (wd)²).

Consequently 0 ≤ X < 1 and R ≤ 2(1 − X²).

**If d ≥ 0 and w ≤ 0**, then 0 ≤ z ≤ 4p²/(1+p) ≤ 2 and
X = αx − k|f|d. When X ≥ 0 we have X ≤ αx < 1 and

    R ≤ 2αp² + (1 − α) ≤ 2(1 − αx²) ≤ 2(1 − X²),

using k|f| ≤ 1 − α. When X < 0, use
M ≥ (u₀ − u₁ + a + b)/2 ≥ d/p + p since a+b ≥ 2√p ≥ 2p.
Then

    |X| ≤ kd ≤ d/(d/p + p) ≤ 2p/(2+p) ≤ 2/3,
    −R ≤ k|f|x ≤ 1 < 2(1 − X²).

This proves (1) after reordering as well. Induction gives strict
positivity, including zero steps and equality at the state CFL bound.
The argument makes no claim about a time-step controller, wave CFL
alone or floating-point arithmetic. It has no Lean formalization here.
