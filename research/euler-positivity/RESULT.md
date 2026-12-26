# 1D Euler, ideal gas, Rusanov flux: one Euler step keeps density and pressure positive iff λ·max(|u| + c) ≤ 1

**Status.** Proved in Lean 4 with Mathlib (`lean/PhysVerify/EulerPositivity.lean` of the repository: no `sorry`, standard
axioms only; `lean/EulerPositivity.check.txt` here records the run of the file before it moved there). The checker cites it for
specs with `claims.positivity`, see docs/schemes.md. `check.py` tests the same step in exact arithmetic and is not part of the proof. That the
condition is enough is known for one global wave speed, see "What is known already".

## Scheme

Cells hold U = (ρ, m, E), with u = m/ρ, p = (γ − 1)(E − m²/(2ρ)), γ > 1, F(U) = (m, mu + p, u(E + p)). Sound speed c_j ≥ 0 with
ρ_j c_j² = γ p_j, cell speed s_j = |u_j| + c_j, λ = dt/dx, periodic grid of N cells.

    face flux  G_j = (F(U_j) + F(U_{j+1}))/2 − (a_j/2)(U_{j+1} − U_j),   a_j = max(s_j, s_{j+1})
    step       U_i' = U_i − λ(G_i − G_{i−1})

## Proved in Lean

Values are in any linearly ordered field (so ℚ and ℝ). "Positive" means ρ > 0 and p > 0 in every cell.

1. `sufficient`, N ≥ 1: if U is positive, λ > 0 and λ s_j ≤ 1 for all j, then U' is positive. Equality is allowed.
2. `sharp`, N ≥ 2: for all γ > 1, λ > 0 and C > 1 there is a positive state with λ s_j = C in every cell and some ρ_i' < 0.
3. `positive_iff`, N ≥ 2, for all γ > 1, λ > 0 and C > 0: every positive state with λ s_j ≤ C for all j stays positive after one
   step if and only if C ≤ 1. The theorem also gives, for each such C, a positive state with λ s_j = C in every cell and
   different densities in cells 0 and 1, so the condition is never about an empty set of states.

In a field without square roots, 1 to 3 speak only of states whose sound speeds are in the field. `positive_iff_real` is the "if and
only if" of 3 over ℝ with c = √(γp/ρ) written out, for every positive state. We need N ≥ 2, not 3: with two cells both neighbours of
cell 0 are cell 1, and the witness still works. With one cell the step changes nothing, so the "only if" fails there.

## Proof

F(U_i) cancels between the two faces, so with a = a_i and a' = a_{i−1}

    U_i' = (1 − λ(a + a')/2) U_i + (λ/2)(a U_{i+1} − F(U_{i+1})) + (λ/2)(a' U_{i−1} + F(U_{i−1})).

**One neighbour.** Take σ = ±1 and w = a + σu. Since a ≥ |u| + c, w ≥ c > 0. The density of aU + σF(U) is ρw > 0, and its internal
energy E − m²/(2ρ) is

    p w/(γ − 1) − p²/(2ρw) = p (2ρw² − (γ − 1)p) / (2(γ − 1)ρw),

which is positive because 2ρw² ≥ 2ρc² = 2γp > (γ − 1)p.

**Sums.** The set {ρ > 0, E − m²/(2ρ) > 0} is closed under positive scaling and under addition: the internal energy of a sum is the sum
of the two plus (ρ₁m₂ − ρ₂m₁)²/(2ρ₁ρ₂(ρ₁ + ρ₂)). The two neighbour terms have the positive factor λ/2, and the factor of U_i is ≥ 0 when
λa ≤ 1 and λa' ≤ 1. It may be 0, and U_i' is still positive.

**Sharpness.** Gas at rest, all sound speeds S = C/λ, density 1 in cell 0 and e in the others, p = ρS²/γ. Then ρ_0' = 1 − C + Ce, which is
−(C − 1)/2 for e = (C − 1)/(2C).

## Tested, not proved

`check.py`, exact rationals, 8000 random states with N = 1 to 5, wide ranges of ρ, u, p and γ, both signs of u. In half of them every
cell has the largest speed. Number of states with a density or pressure ≤ 0 after one step (density counted first):

| step | λ·max s | density | pressure only |
|---|---|---|---|
| the scheme | 1 | 0 | 0 |
| the scheme | 11/10 | 4026 | 872 |
| wrong: viscosity a_j instead of a_j/2 | 1 | 5970 | 369 |
| same | 1/2 | 0 | 0 |
| wrong: a_j = max(abs u), no sound speed | 1 (with the full s) | 0 | 3796 |

- The witness at C = 1 + 10⁻⁶ gives ρ_0' = −1/2000000 for N = 2, 3, 4, 7.
- Viscosity a_j instead of a_j/2 is another scheme, not an unstable one: its limit is 1/2 instead of 1 in these tests.
- Without the sound speed only the pressure fails. This has a simple reason: the density part of the proof needs only a ≥ |u| and
  λ|u| < 1. Example: gas at rest, γ = 7/5, c = 1, λ = 1, p = 1, 1, 100 gives p' = −9773/28 in two cells.
- The Lean `step` and `check.py` give the same digest over 216 three-cell states (`#guard`). The theorems do not use it.

## What is known already

Positivity of schemes of Lax-Friedrichs type for Euler is classical.

- X. Zhang and C.-W. Shu, *On positivity-preserving high order discontinuous Galerkin schemes for compressible Euler equations on
  rectangular meshes*, J. Comput. Phys. 229 (2010) 8918–8934. We opened the authors' PDF (as extracted text). Remark 2.4 proves that the
  first-order scheme with one global speed a₀ = max(|u| + c) keeps density and pressure positive for λa₀ ≤ 1, by the same splitting
  into three states. **So `sufficient` is known for the global speed.** Here a_j is the larger speed of the two cells at the face, and
  the splitting has two different speeds; the argument is otherwise the same.
- B. Perthame and C.-W. Shu, *On positivity preserving finite volume schemes for Euler equations*, Numer. Math. 73 (1996) 119–130. We did
  not open it. Remark 2.4 above says that it has the condition λa₀ ≤ 1/2.

We did not check whether the version with local speeds, or the example for C > 1, is written down somewhere.

## Limits

- One forward Euler step, first order in space, one space dimension, ideal gas, periodic grid.
- Exact arithmetic. Nothing here is about floating-point numbers.
- λ is checked against the speeds of the current data. After the step the speeds are different, so the condition has to be checked again
  before the next step. For a Runge-Kutta method made of Euler steps it has to hold again at every stage.
- C ≤ 1 is needed for all positive states together. A given state may stay positive at a larger step.
- Nothing about reconstruction, about other equations of state, or about a program: this is the scheme as written above.

## Run it again

    python3 -I research/euler-positivity/check.py                      (about 25 s)
    uv run pytest -q tests/test_euler_positivity.py
    from lean/:  lake exe cache get
                 lake env lean -j1 PhysVerify/EulerPositivity.lean
