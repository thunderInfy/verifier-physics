# 1D Maxwell in vacuum, first-order upwind step: the energy never increases iff c·dt/dx ≤ 1

**Status.** Proved in Lean 4 with Mathlib (`lean/PhysVerify/MaxwellEnergy.lean`: no `sorry`, standard axioms only; the run before the
file moved there is in `lean/MaxwellEnergy.check.txt`). The checker cites it for the claim `em_energy_nonincreasing_under_cfl`
(`physverify/schemes/maxwell_energy.py`, specs in `specs/maxwell-energy/`). `check.py` tests the same step in exact arithmetic and is not part of the proof. The result is
of textbook type: upwind for a linear system with constant coefficients. We did not check where it is written down.

## Scheme

For fields E = E_y(x, t) and B = B_z(x, t), Maxwell's equations B_t = −curl E and E_t = c² curl B in vacuum become

    B_t + E_x = 0,    E_t + c² B_x = 0,

because (curl E)_z = ∂E_y/∂x and (curl B)_y = −∂B_z/∂x. With U = (E, B), F(U) = (c²B, E), λ = dt/dx, periodic grid of N cells:

    face flux  G_j = (F(U_j) + F(U_{j+1}))/2 − (c/2)(U_{j+1} − U_j)      (Rusanov, viscosity speed c)
    step       U_i' = U_i − λ(G_i − G_{i−1})
    energy     H(U) = Σ_i (E_i² + c² B_i²)/2

The Lean `step` is this flux form. Write ν = cλ, w = E + cB, v = E − cB.

## Proved in Lean

Values are in any linearly ordered field (so ℚ and ℝ).

1. `balance`, N ≥ 1, any c and λ:
   H(U') − H(U) = −(ν(1 − ν)/4) · Σ_i [(w_i − w_{i−1})² + (v_{i+1} − v_i)²].
2. `nonincreasing`, N ≥ 1, c ≥ 0, λ ≥ 0: if ν ≤ 1 then H(U') ≤ H(U) for every U.
3. `energy_iff`, N ≥ 2, c > 0, λ > 0: H(U') ≤ H(U) for every U if and only if ν ≤ 1. The "only if" is `growth`: for ν > 1 the state
   with E = 1 in one cell and zeros elsewhere gains energy.
4. `one_cell`: for N = 1 the step is the identity. The energy then never increases for any ν, which is why 3 needs N ≥ 2.
5. `ssp_rk2`, `ssp_rk3`, N ≥ 1, c ≥ 0, λ ≥ 0: ν ≤ 1 is sufficient for these two methods too. We say nothing about whether it is
   necessary for them.

## Proof

Adding the E line and ±c times the B line of the step gives two separate upwind steps (`step_w`, `step_v`):

    w_i' = w_i − ν(w_i − w_{i−1}),    v_i' = v_i + ν(v_{i+1} − v_i).

Also E² + c²B² = (w² + v²)/2. With d = w_i − w_{i−1} we have 2w_i d = w_i² − w_{i−1}² + d², so

    w_i'² − w_i² = −ν(1 − ν)d² − ν(w_i² − w_{i−1}²).

The last term sums to zero on the periodic grid. The same holds for v. This gives 1, and 2 follows from the sign. For ν > 1 the factor
in front of the sum is positive, so every state with a nonzero sum gains energy; the state in 3 is one of them. For 5, the energy is
convex and each stage is an average of the old state and an Euler step of the stage before.

## Tested, not proved

`check.py`, exact rationals, random c ≠ 1 and random states, N = 1, 2, 3, 4, 5, 8, and ν = 1/10, 1/2, 9/10, 1, 1 + 10⁻⁶, 3/2, 3, with
100 states for each pair:

- The balance holds in every case. No state gains energy at ν ≤ 1; for N ≥ 2 all of them do at ν > 1, and at ν = 1 the energy is
  exactly conserved.
- One cell with E = 1 at ν = 1 + 10⁻⁶ gains ν(ν − 1) = 1000001/10¹², for N = 2, 3, 4, 5, 8.
- **Wrong: viscosity c/4 instead of c/2.** The balance fails for N ≥ 2. The energy can grow at ν ≤ 1, but only on enough cells: with 2
  or 3 cells no random state gained energy at ν ≤ 1. With 4 cells the wave w = 2, 0, −2, 0 (v = 0) grows at ν = 9/10 and is
  unchanged at ν = 4/5; with 12 cells a triangle wave grows at ν = 3/5. The condition for all N together is ν ≤ 1/2, by
  `contractive_iff` in `research/periodic-linear` with d = ν/2 (we matched the coefficients by hand).
- **Wrong: energy without the factor c².** For N ≥ 2 the balance fails in all random states but one, except at ν = 1 with 2 cells,
  where it holds because the step only swaps the two cells. The wrong energy can grow at ν < 1: with c = 3 and B = 1 in one of 4 cells it gains 1/4 at ν = 1/2.
- SSP-RK2 and SSP-RK3: no gain at ν = 1/2 and 1. Some states gain at ν = 3/2.
- The Lean `step` and `energy` give the same digest as `check.py` over 125 three-cell states (`#guard`). The theorems do not use it.

## What was in the repo already

- `research/periodic-linear/Periodic.lean` has the scalar case: `dissipation` (the exact loss of Σu² for any three-point step with
  weights summing to 1) and `up_iff` (upwind: no growth for any row of any length iff 0 ≤ ν ≤ 1). That is the same idea for one
  field. We did not import it: it is over ℝ and `Fin n`, outside the library, and its "only if" quantifies over all n, while here N
  is fixed. Applied to w, and to v with the cells in reverse order, it would give 1 and 2 over ℝ.
- `lean/PhysVerify/Harten.lean` has `upwind_tvd` (total variation, not energy). `Discrete.lean` and `Update.lean` are about discrete
  Euler-Lagrange equations and conserved quantities of update maps, with nothing on upwind.

## Limits

- One space dimension, vacuum, constant c, periodic grid, first order in space, viscosity speed equal to c.
- One forward Euler step (and the two Runge-Kutta methods, sufficient only).
- Exact arithmetic. Nothing here is about floating-point numbers.
- Nothing about Yee/FDTD schemes, reconstruction, sources, materials or boundaries, and nothing about a program: this is the scheme as
  written above.
- ν ≤ 1 is needed for all states together. A constant state keeps its energy for every ν.

## Run it again

    python3 -I research/maxwell-energy/check.py                      (a few seconds)
    uv run pytest -q tests/test_maxwell_energy.py
    from lean/:  lake exe cache get
                 lake env lean -j1 PhysVerify/MaxwellEnergy.lean
