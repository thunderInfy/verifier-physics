# The first-order step for Burgers is safe exactly up to nu max|u| = 1

2026-12-24. Script: `first_order_limit.py` in this directory. Test: `tests/test_order2_first_order_limit.py`.

## Result

Burgers' equation, periodic cells u_i, exact arithmetic, nu = dt/dx > 0, lam = nu max|u|. The notation is that of
[EXACT_LIMIT.md](EXACT_LIMIT.md). One first-order step is

    v_i = u_i - nu (A+_{i-1} + A-_i).

- **(R)** each new cell lies between the smallest and largest of its three old cells;
- **(T)** the total variation does not rise.

1. If lam <= 1, (R) and (T) hold for all data, with the entropy fix off or on. PROVED BY HAND
2. For every nu > 1 there are data with max|u| = 1, so lam = nu, for which both fail, with the fix off or on. PROVED BY HAND

**With the fix on, this step is Godunov's scheme.** Godunov's flux is G(l, r) = max(max(l, 0)^2, min(r, 0)^2)/2, and
l^2/2 + A- = G(l, r) = r^2/2 - A+ at every interface: at a transonic one (l < 0 < r) all three are 0; at any other, all
three are l^2/2 if l + r > 0 and r^2/2 if not (PROVED BY HAND). With the fix off it is not Godunov's scheme: it keeps the
periodic data [-1, 1] unchanged at every nu, although the jump from -1 to 1 should open into a rarefaction.

This is standard: Godunov's scheme is monotone under its CFL condition. We claim no novelty.

The script compares the step with the vendored PyClaw 5.15.0 step at order 1, fix off and on, and with Godunov's scheme when
the fix is on, cell by cell on random data (EXACT CHECK).

## Proof of 1

Let lam <= 1. As in EXACT_LIMIT.md with phi = 0,

    v_i = u_i + C_i Delta_i - D_{i-1} Delta_{i-1},   C_j = [s_j <= 0] c_j,   D_j = [s_j > 0] c_j,   c_j = nu |s_j| <= lam.

At a transonic interface with the fix on, put a = nu |u_j| and b = nu u_{j+1}. There, instead,
C_j = a^2/(2(a+b)) <= a/2 and D_j = b^2/(2(a+b)) <= b/2. All C_j and D_j are >= 0.

**(R): C_i + D_{i-1} <= 1.** Then v_i = (1 - C_i - D_{i-1}) u_i + C_i u_{i+1} + D_{i-1} u_{i-1} is a weighted average of the
three old cells. If neither interface is transonic with the fix on:

- s_{i-1} > 0 >= s_i: the sum is c_{i-1} + c_i = nu (u_{i-1} - u_{i+1})/2 <= lam.
- Otherwise at most one of the two terms is present, and it is at most lam.

If interface i is transonic and the fix is on, then u_i < 0, so interface i-1 is not transonic. C_i <= a/2 with
a = nu |u_i|. If s_{i-1} <= 0, D_{i-1} = 0 and the sum is at most lam/2. If s_{i-1} > 0, D_{i-1} = (nu u_{i-1} - a)/2 <= (lam - a)/2,
and the sum is again at most lam/2. Interface i-1 transonic is the mirror image.

**(T): C_j + D_j <= 1.** This suffices by Harten's lemma (EXACT_LIMIT.md, step 3), as all coefficients are >= 0. Without the
fix, or at an interface that is not transonic, the sum is c_j <= lam. With the fix at a transonic one it is
(a^2 + b^2)/(2(a+b)) <= max(a, b)/2 <= lam/2. QED

By (R), max|u| does not grow, so both statements hold at every later step with the same nu.

The script checks the form, the signs, each bound, (R) and (T) at lam = 1 on 3000 random data sets (EXACT CHECK).

## Proof of 2

Let nu > 1, 0 < e < min(1, 2(nu - 1)/nu), and take the six periodic cells 1, 1, 1-e, 0, 0, 0. No speed is negative and
no interface is transonic, so the fix makes no difference and A-_j = 0 everywhere. The third cell has the jump -e on its
left, with speed 1 - e/2, so it becomes

    1 - e + nu e (1 - e/2) = 1 + e (nu - 1 - nu e/2) > 1.

Its three old cells are 1, 1-e, 0, so (R) fails. The last two cells have a 0 on their left and stay 0. The new data contain 0
and a value above 1, so their periodic total variation exceeds 2, which was the old value: (T) fails. QED

With e half its upper bound the script gives (EXACT CHECK):

| nu | e | third cell | total variation |
|---|---|---|---|
| 1001/1000 | 1/1001 | 1 + 1/2002000 | 2 + 1/1001000 |
| 11/10 | 1/11 | 1 + 1/220 | 2 + 1/110 |
| 3/2 | 1/3 | 1 + 1/12 | 2 + 1/6 |
| 2 | 1/2 | 1 + 1/4 | 2 + 1/2 |
| 5 | 1/2 | 1 + 11/8 | 2 + 23/4 |

At nu = 1, with e = 1/100, 2/100, ..., 99/100, neither property fails (EXACT CHECK).

## What Lean covers

- **Every lam < 1.** `enough` (fix off) and `enough_fix` (fix on) in [exact-limit-lean](exact-limit-lean/RESULTS.md) prove
  (R) and (T) when nu |u_j| <= 1 - P/8 for all j, for any limiter phi in a class with slope bound P. phi = 0 is in that
  class for every P in (0, 2], so P can be chosen for each lam < 1. Putting in phi = 0 is a remark here, not a Lean
  theorem. These two theorems do not reach lam = 1.
- **Range at lam = 1, Godunov's flux.** `godunov_H2_to_H6` in `research/milestone-burgers/Godunov.lean` (its `lam` is our
  nu) takes real cells on the whole line, a box [m, M] that contains all of them, and nu > 0 with nu max(|m|, |M|) <= 1.
  Every cell then stays in [m, M] at every step. This is the range of the whole data. The theorem does not state the
  three-cell range (R), and says nothing about the total variation or about the step with the fix off.
- **Not in Lean:** (T) at lam = 1, and part 2.

## Counting on five cells: how the speed is measured matters

We ran one step of Godunov's scheme on all periodic 5-cell data with values in {-2, -3/2, ..., 2}, choosing nu for each data
set so that its Courant number is exactly 1. The Courant number is nu times the largest speed over the jumps from l to r,
l != r. We measured the speed in two ways:

- *edge speeds*: max(|l|, |r|) for a jump up (a rarefaction), |l + r|/2 for a jump down (a shock);
- *mean speed*: |l + r|/2 at every jump.

Data whose largest speed is 0 are skipped: the 9 constant ones for edge speeds; for the mean speed also the 120 that
jump only between a and -a. EXACT CHECK:

| measure | data sets | (R) fails | (T) fails |
|---|---|---|---|
| edge speeds | 59,040 | 0 | 0 |
| mean speed | 58,920 | 3,170 | 1,510 |

The edge-speed row is implied by part 1. By the edge-speed argument in EXACT_LIMIT.md ("The wave Courant number"), that
number equals nu max|u| for periodic non-constant data. So the row is a check, not new evidence. The mean-speed counts
describe this grid of data only; they are not a rate for other data. In each of those failures nu max|u| > 1, as part 1
requires.

## Not covered

Floating-point rounding, other equations, other boundary conditions, and convergence.
