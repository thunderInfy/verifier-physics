# Roe can produce negative depth at arbitrarily small state CFL

**Theorem (by hand, real arithmetic).** For every real `C > 0` there exist three periodic cells with strictly
positive depths and finite momenta, and a rational `λ = dt/dx > 0`, such that

    state CFL = λ max_j (|u_j| + √h_j) ≤ min(C, 1)
    PyClaw Courant number ν = λ max_interfaces,waves |s| ≤ min(C, 1)
    h′₁ = -1.

We use the pinned Python first-order wave-propagation step with `shallow_roe_1D`, `efix = False`, no sources
and `g = dx = 1` throughout. The bound is chosen **before** the data. For each fixed input the depth update
is continuous in λ and preserves strict positivity for sufficiently small λ. The result rules out a uniform
positive bound over the input domain of the [Roe spec](../../specs/shallow-water/broken-shallow-water-roe-order1.json).
We attribute no such guarantee to PyClaw.

These data violate the wet pair condition `u_R − u_L < 2(√h_L + √h_R)` between cells 1 and 2; if it holds at both faces
of a cell, there is a positive limit for one step: state CFL about 0.885433, [exact and proved in
Lean](../next-paper/roe-limit-lean/RESULTS.md).

## Proof

Fix `B = min(C, 1)`. Starting at `(r,b) = (7,5)`, iterate `(r,b) ↦ (3r+4b, 2r+3b)`. These positive integers
satisfy

    (3r+4b)² − 2(2r+3b)² = r² − 2b² = −1.

Thus `b² = (1+r²)/2`, `1 < b < r`, and r more than triples each time. For any pair set

    U = r b (r−1)
    h = (1, 1, r²)          u = (−U, −U, U/r)          m = hu = (−U, −U, rU).

The state speed is `S = U+1`. The last cell has speed `T = U/r+r` with `S−T = (r−1)(U/r−1) > 0`.
At both unequal interfaces the Roe velocity numerator is `−U + rU/r = 0` and the mean sound speed is b.
The full speed table follows from [SCOPE §a](SCOPE.md#the-update-classicsolverpy) and the
[pinned solver](../../physverify/solvers/vendor/clawpack/riemann/shallow_1D_py.py).

| Left and right cells | Roe speeds | HLL speeds |
|---|---|---|
| 0, 1 | −S, −U+1 | −S, −U+1 |
| 1, 2 | −b, b | −S, T |
| 2, 0 | −b, b | −b, b |

HLL takes the smaller of the slow Roe speed and `u_L−√h_L`, and the larger of the fast Roe speed and
`u_R+√h_R`. At the closing interface these give `min(−b, U/r−r)` and `max(b, −U+1)`, with `U/r = b(r−1) > r`.
The repeated state at 0,1 has zero fluctuations but its speeds still count. Since `b < T < S`, both solvers
have `ν = λS`, equal to the state CFL.

Cell 1 (zero-based) receives zero `apdq` from 0,1. At 1,2 the sole negative Roe speed is −b. The depth
coefficient of its wave is `a₁ = (−Δm + b Δh)/(2b)`, so

    D = amdq_h = −b a₁ = ((r+1)U − b(r²−1))/2 = U(r²−1)/(2r) > 0
    h′₁ = 1 − λD.

Reversing the jump at 2,0 negates both waves. In particular its `apdq_h` is `−E`, where
`E = (r+1)U − D` is the positive-speed depth fluctuation at 1,2. Thus the other depths are
`h′₀ = 1 + λE` and `h′₂ = r² − λ(E−D)`.

The momentum fluctuations are the corresponding depth fluctuations times their wave speeds, giving
`m′ = m + λb(E, D, −E−D)`.

The depth loss per unit CFL is `D/S`, which grows like `r/2`. Thus the zero-depth threshold `S/D` tends
to zero in either convention. At twice that threshold,

    λ = 2/D,     λS = 4r(1 + 1/U)/(r²−1) < 4/(r−1)     since U > r.

Choose a pair with `r ≥ 1 + 4/B`. Then both CFL numbers are below B and `h′₁ = −1`, as claimed. ∎

## Exact Riemann solution and comparison cases

Every **input** depth is at least one. At 1,2 the exact shallow-water Riemann solution has a **dry middle**.
Indeed the left rarefaction conserves `u+2√h` and the right rarefaction `u−2√h` (integrate
`du/dh = ∓1/√h` along the two wave curves). At zero depth their inner edge speeds are `u₁+2` and
`u₂−2r`. Both h and m go continuously to zero at the edges, so the two fans join a dry state between
them whenever these speeds are strictly ordered. Here the dry interval has positive width because

    u₂ − u₁ = (r+1)b(r−1) > 2(1+r).

Positive input depths alone allow a dry exact middle, as this construction shows.
Requiring a wet exact Riemann solution at **every** interface, including the periodic closure,
restricts the data for this step. [Under the wet exact-interface assumption](ROE_WET.md),
**state CFL ≤ 1/2 guarantees strict depth positivity for one step, while wave CFL ≤ 1/2
does not.** This makes no claim about subsequent steps.

[SCOPE §c](SCOPE.md#c-roe-witnesses-h--0-at-a-courant-number-pyclaw-accepts) gives wet failures at specific steps.

- R2 has state speed 169 and Roe maximum wave speed 6529/80. At `λ = 40/6529`, Roe ν is 1/2 but the
  state CFL is **6760/6529 > 1**. Cell 0 reaches zero at state CFL 532701520/591050529. At state CFL 1/2
  (`λ = 1/338`) its depth is still 474352511/1108640.
- R3 gives `h′₁ = −121/400` at state CFL 1 and Roe ν = 181/189. Like the example D in §c, our family
  allows a dry exact middle. The new conclusion concerns arbitrarily small bounds on positive input data.

**HLL on the same inputs and steps.** The table gives `λ |s| ≤ 1` for every HLL wave, and all depth and
mean-depth roots are positive. Hence [`pyclaw_hll_depth_pos`](../../lean/PhysVerify/ShallowWaterHLL.lean)
applies and every updated depth is strictly positive, including at CFL 1 (see also SCOPE §b).
At 1,2 the HLL middle depth is `ĥ = (T r² + S − (r+1)U)/(S+T) = (r³+1)/(S+T)`,
so `h′₁ = 1 + λS(ĥ−1)`.
For `(7,5)`, `U = 210`, `D = 720`, `ĥ = 43/31`. Taking `λ = 1/422` gives both CFL numbers exactly 1/2,
Roe `−149/211` and HLL `37/31` in cell 1.

## Replay and cost

At main commit `8df972ed`, the [checker](../../physverify/schemes/sw_lean.py) supplied only R3
as a Roe witness, for state CFL bounds of at least 1.

To construct a witness for any rational `C = p/q > 0`, start at `(r,b) = (7,5)` and iterate
the recurrence above until `2S/D ≤ B`. Replay the three cells at `λ = 2/D`.
With `L = bit_length(q)`, after L iterations
`r ≥ 7·3^L > 1+4q ≥ 1+4/B`. Since each new r is below 7 times its predecessor, the constructed integers
and fractions have O(L) bits. This takes at most L+1 comparisons with B and a constant number of exact
operations per pair, plus one fixed-size replay. Check the domain, roots, written denominators, all CFL
numbers and the negative depth from the actual parsed update before reporting any witness.

[roe_cfl.py](roe_cfl.py) checks finite instances independently of the universal argument. It uses the
[corpus bridge](../../tests/sw_corpus.py) with Fraction arithmetic and exact square roots on the unedited
vendored step. It checks individual speeds directly in the pinned Riemann solvers, compares the parsed
fluxes with the physical flux plus `amdq`, and compares both rows in all cells via `replay.step` on the two
explicit specs. Threshold checks use `λ = (1 + δ)/D` for `δ = −10⁻⁶, 0, 10⁻⁶` and require `h′₁ = −δ`.

Run offline from the repository root with the project dependencies available.

```text
$ uv run python research/milestone-sw/roe_cfl.py
r=7 CFL=1/2: Roe h'[1]=-149/211, HLL h'[1]=37/31
r=7 threshold CFL=211/720: below, at, above PASS
r=41 threshold CFL=47561/974400: below, at, above PASS
r=239 threshold CFL=3204353/382913440: below, at, above PASS
C=2 r=7 lam=1/360 CFL=211/360 Roe h'[1]=-1
C=1/2 r=41 lam=1/487200 CFL=47561/487200 Roe h'[1]=-1
C=1/10 r=41 lam=1/487200 CFL=47561/487200 Roe h'[1]=-1
C=1/100 r=1393 lam=1/665146765440 CFL=1909970161/665146765440 Roe h'[1]=-1
C=1/1000 r=8119 lam=1/768036179738520 CFL=378389551123/768036179738520 Roe h'[1]=-1
C=1/1000000 r=9369319 lam=1/1362250787100043225900382280 CFL=581579424118256084179/1362250787100043225900382280 Roe h'[1]=-1
PASS: both solvers, all speeds, CFL, depths and momenta
```
