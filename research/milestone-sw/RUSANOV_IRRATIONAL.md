# A negative depth on the rational search grid

**Only the synthetic variant gives a negative depth here.** Its center depth is
9 − 7√2 at state CFL 7/8. The shipped Rusanov update gives 2.
A second loss occurs on the checker's own grid, where rational evaluation
cannot compute the depth. The shipped scheme retains its verification.

Run [rusanov_irrational.py](rusanov_irrational.py) from the repository root.

```sh
UV_OFFLINE=1 OPENBLAS_NUM_THREADS=1 uv run --frozen python -B research/milestone-sw/rusanov_irrational.py
```

The script pins the [Rusanov JSON](../../schemes/systems/shallow-water-rusanov.json)
to SHA-256 `d869473fabe3c380dc7f825c39b2094978ef6b552b27e9e868376603349b228f`
and checks the loaded object against those bytes. In memory it replaces
√(gh) by √(2gh) on both sides of the viscosity maximum in both numerical
flux rows, including the copies inside the absolute difference. It counts
the replacements and reverses them and the display name to recover the
entire original object. The PDE and claim stay fixed. This larger viscosity
estimate is a synthetic experiment with no claim of standard or deployed use.

## Default checker results

| Input to [schemes.check](../../physverify/schemes/__init__.py) | Exact `depth_positivity_exact` | Empirical `depth_positivity` | Named `positive_depth_under_cfl` |
|---|---|---|---|
| Shipped | VERIFIED | NOT_REFUTED | VERIFIED |
| Synthetic | UNKNOWN | NOT_REFUTED | NOT_REFUTED |

The [claim rules](../../physverify/schemes/claims.py) use the exact step
for the shipped verdict. For the variant the certificate fails and the
search finds no exact witness. Only the sampled Riemann runs support its
named verdict. They give no guarantee over all positive stencils.

On 2026-12-18 at `e5dd55c1`, `sw_lean.depth_positivity_exact` prefixed the
variant’s UNKNOWN detail with `awaits pyclaw_hll_depth_pos (Lean)`. That
wording is version-specific. The HLL theorem cannot settle this different flux.

## One step by hand

Take g = 1, h = (b, a, b) with a > b > 0 and all momenta zero. Repeat
these three cells periodically. With λ = dt/dx, the physical state CFL
λ maxⱼ(|mⱼ/hⱼ| + √(ghⱼ)) is λ√a. Both faces of the center cell use
the same maximum speed S, equal to √a originally and √(2a) in the variant.
The left and right depth fluxes are −S(a − b)/2 and +S(a − b)/2.
Subtracting λ times right minus left gives **a − λS(a − b)**.

* For h = (1, 9, 1) and λ = 7/24 the cell CFLs are (7/24, 7/8, 7/24),
  all below C = 9/10. The original decrement is (7/24)·3·8 = 7.
  The variant gives 9 − 7√2 < 0 since 81 < 98. Its λS exceeds 1
  despite the physical CFL bound.
* On the grid take λ = 1, z = λ√(gh) = (C/10, C, C/10) and w = λm/h = 0.
  Then h = z² entrywise and the cell CFLs are (9/100, 9/10, 9/100).
  With a = 81/100 and b = 81/10000 the variant gives
  81/100 − (72171/100000)√2.

The script checks positive inputs, certifies each physical speed by
squaring and checks all nonconstant divisors with
[settled_at](../../physverify/schemes/sw_lean.py). These are depths and
their squares. It evaluates both [systems.read](../../physverify/schemes/systems.py)
update roots in a fresh point environment with
[parsed_history.evaluate](parsed_history.py), using its [outward rational bounds](PARSED_HISTORY.md).
The shipped center depth for (1, 9, 1) is exactly 2. The two synthetic depths lie in
[−0.899494936612, −0.899494936611] and [−0.210652070101, −0.210652070100],
respectively. The script checks strict negativity and brackets each hand
formula by squaring rational endpoint differences before display rounding.

## Sharp physical state CFL for the synthetic variant

Work by hand over the reals with g, λ and all depths positive. Set u = m/h
and M = maxⱼ(|uⱼ| + √(ghⱼ)) over the three cells. Let a₋ and a₊ be the left
and right face maxima of |u| + √(2gh), and u₋ and u₊ the corresponding
neighbor velocities. Expanding the flux difference cancels the center
momentum and gives the depth coefficients in left-to-right order

    λ(a₋ + u₋)/2,    1 − λ(a₋ + a₊)/2,    λ(a₊ − u₊)/2.

Each face speed strictly exceeds both adjacent velocity magnitudes and is
at most √2 M. Thus **λM ≤ 1/√2** makes the center coefficient nonnegative
and both neighbor coefficients strictly positive, so the new depth is positive
even at equality.

For any C > 1/√2, take g = 1, h = (ε, 1, ε), zero momenta, λ = C and
0 < ε < 1 − 1/(C√2). Then λM = C and the zero-momentum formula gives
1 − C√2(1 − ε) < 0. This proves sharpness and explains the failure at 9/10.

## Search and replay stop separately

To check grid membership, the script passes the sum of squared coordinate
differences from the second stencil to [`_depth_point`](../../physverify/schemes/systems.py).
Only that point can make the sum nonpositive, and the loop returns it.
For the actual variant depth, [poly.evaluate](../../physverify/schemes/poly.py)
returns `None` there. The search skips the point and returns no hit.

[replay.evaluate](../../physverify/schemes/replay.py) also returns `None`.
Supplying the point separately to `_replay_depth` passes the physical CFL
conditions but fails evaluating the depth before comparing the reported value.
Indeed for any positive rational g and h, rational replay needs √(gh) for
the region and √(2gh) for the written depth tree. Then √(2gh)/√(gh) would be
rational and equal to √2. Replay visits operands even under zero multipliers,
so cancellation cannot help. Enlarging the rational grid alone cannot fix
this limitation. The interval calculation establishes these finite examples
without changing the checker or its verdicts.
