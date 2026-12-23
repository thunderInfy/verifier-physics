# A third Roe step gives negative depth from a wet start

**Cell 1 has depth between −0.029 and −0.028 after three steps in real
arithmetic.** Every input depth is positive and each state CFL is strictly
below 1/2. This answers the iteration question left by [ROE_HALF](ROE_HALF.md),
which proves positivity through two steps on every finite periodic grid.
The [one- and two-cell proof](ROE_TWO_CELLS.md) rules out smaller grids
at any finite step. Thus this example attains both minima under the
assumptions below.

The steps below are prescribed. [ROE_CONTROLLER.md](ROE_CONTROLLER.md)
shows how one adaptive call selects all three for Roe and reports a
separate binary64 replay with an HLL control.
[ROE_RUN.md](ROE_RUN.md) shows that no positive CFL limit protects a whole run.

Use three periodic cells numbered from zero, g = dx = 1, the classic Python
order-1 update with `efix = False`, no sources and no capacity scaling. Take

    h = (1, 1, 3),    m = (0, −4, 4),    dt = (1/11, 1/13, 1/24) in order.

Write c = √h, u = m/h and M = max over cells of |u| + c on **each step's
input**. The oriented initial velocity jumps are −4, 16/3 and −4/3, including
the closure. The only expansion satisfies 16/3 < 2(1 + √3) since 25/9 < 3.
Thus all three initial exact fans are wet by the [wet criterion](ROE_WET.md).
We impose no later fan condition.

## Certified bounds

All entries in the last four columns are in **thousandths**, rounded
outwards. The CFL column bounds dt M from above. Depths are cell averages
after the indicated step.

| Step | dt | State CFL upper | h₀ | h₁ | h₂ |
|---|---|---:|---:|---:|---:|
| 1 | 1/11 | 455 | [1736,1737] | [581,582] | [2682,2683] |
| 2 | 1/13 | 476 | [2214,2215] | [222,223] | [2562,2563] |
| 3 | 1/24 | 472 | [2406,2407] | [−29,−28] | [2622,2623] |

The loss can be seen directly on the third input. On face 1 → 2 the
larger Roe speed starts positive, stays positive on step two, then lies
in [−0.198, −0.197] on step three. On face 0 → 1 it is then in
[−1.923, −1.922]. Both speeds at **both** faces of cell 1 are now
negative. Its left face contributes zero, and its right face contributes
the entire momentum jump to the depth fluctuation. On this input
m₁ ∈ [−2.417, −2.416] and m₂ ∈ [3.624, 3.625]. Hence

    h₁(new) = h₁ − (m₂ − m₁)/24 ≤ 0.223 − 6.040/24 < −0.028.

The asymmetry matters here. Cell 1 loses a much larger fraction of its
depth than of its momentum. By the third input it moves left with
−u₁ ≥ 2.416/0.223 > 10, while u₂ > 0 and c₁ + c₂ < 2.1.
This meets the necessary outward velocity condition −u₁ > 3.5(c₁ + c₂)
from [ROE_HALF](ROE_HALF.md). The speed signs and jump above establish
the actual loss.

## Update and interval proof

At each oriented face L → R let Δ mean right minus left. Reading the
[pinned Roe routine](../../physverify/solvers/vendor/clawpack/riemann/shallow_1D_py.py#L69-L95)
gives

    w = (m_L/c_L + m_R/c_R)/(c_L + c_R),    b = √((h_L + h_R)/2),
    s₁ = w − b,    s₂ = w + b,
    a₁ = (s₂ Δh − Δm)/(2b),    a₂ = (Δm − s₁ Δh)/(2b),
    Wₚ = (aₚ, sₚ aₚ).

The zero row of `s_index` makes the two multipliers min(sₚ,0) and
max(sₚ,0). For each wave the [classic step](../../physverify/solvers/vendor/clawpack/pyclaw/classic/solver.py#L311-L354)
subtracts dt min(sₚ,0) Wₚ from L and dt max(sₚ,0) Wₚ from R.
All faces use the same input. The [periodic fills](../../physverify/solvers/vendor/clawpack/pyclaw/solver.py#L461-L504)
give R = (L + 1) mod 3, as in [SCOPE §a](SCOPE.md#a-the-one-step-update-and-pyclaws-cfl).
For two negative speeds, s₁a₁ + s₂a₂ = Δm by substitution. The wave
CFL reported by the solver plays no role in the state CFL test.

Run the [verifier](roe_later.py) from the repository root without installing
dependencies.

    UV_OFFLINE=1 UV_NO_SYNC=1 uv run --frozen python -B research/milestone-sw/roe_later.py

It starts with rational point intervals. Sums and differences use endpoint
bounds, products take all four corners, and division multiplies by the
reversed reciprocals of a strictly positive interval. Both signed speed
parts are monotone and are evaluated at both endpoints. For x ≥ 0 and
D = 10¹², k = isqrt(⌊D²x⌋) gives k/D ≤ √x < (k+1)/D by squaring.
The verifier uses the lower bound at the lower endpoint and the upper
bound at the upper endpoint. All other arithmetic on the bounds is exact.

Thus each operation encloses its real value, and induction over the three
updates encloses the whole history. The verifier checks every input depth,
initial face and step size, bounds M using both velocity endpoints in
every cell, and checks the final depth signs. It prints speed and state
bounds for all faces and cells. Only the display rounds to thousandths.
This is a finite computer-assisted proof relying on the transcription,
the interval code, Python integers, `Fraction` and `isqrt`. A small
floating-point search suggested the data. Neither that search nor a
binary64 replay is needed for the proof, which gives no rounding guarantee.

## HLL on the same schedule

For comparison, the pinned HLL step keeps all depths positive on these
same data and times. We check the state CFL on HLL's own inputs.
At dt M ≤ 1/2 each updated cell is a convex combination of input
states and adjacent HLL middle states, as in
[SCOPE §b](SCOPE.md#b-hll-positivity). To see this even for two waves
of the same sign, take P ≥ Q ≥ 0 to be the two speed magnitudes into
the cell at one face, counting a wave travelling away as zero. Expanding
the two HLL waves gives weights dt Q on the neighbour and dt (P − Q)
on the middle state, removing dt P from the cell's own weight. Both
faces have P ≤ M, leaving own weight at least 1 − 2 dt M.

For HLL speeds s₁, s₂ set a = u_L − s₁ ≥ c_L and b = s₂ − u_R ≥ c_R.
The [middle state formula](../../physverify/solvers/vendor/clawpack/riemann/shallow_1D_py.py#L135-L155)
gives positive depth (a h_L + b h_R)/(s₂ − s₁). Its velocity averages

    u_L + h_L/(2a)    and    u_R − h_R/(2b)

with weights a h_L and b h_R. Therefore every updated velocity has
magnitude at most max(|u| + c/2) over the input cells, since averaging
positive-depth states averages velocities with depth-adjusted weights.

Initially M = 5. After step one, |u| ≤ 4.5 and each depth is at least
6/11 times its initial value by the per-cell bound in SCOPE §b.
Total depth stays 5 by periodic conservation, so each depth is at most
5 − 12/11 < 4. Thus M < 6.5 for step two. After step two the velocity
bound gives |u| < 6.5 and conservation gives c ≤ √5, hence M < 12 for
step three. All three HLL state CFLs are strictly below 1/2, as required.
