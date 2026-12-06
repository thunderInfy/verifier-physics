# Docstrings from src/equations/hyperbolic_diffusion_1d.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: HyperbolicDiffusionEquations1D (src/equations/hyperbolic_diffusion_1d.jl, line 22)]
signature: struct HyperbolicDiffusionEquations1D{RealT <: Real} <:

    HyperbolicDiffusionEquations1D

The linear hyperbolic diffusion equations in one space dimension.
A description of this system can be found in Sec. 2.5 of the book
- Masatsuka (2013)
  I do like CFD, VOL.1
  Freely available at [ResearchGate](https://www.researchgate.net/publication/315378648_I_do_like_CFD_VOL1_Governing_Equations_and_Exact_Solutions)
Further analysis can be found in the paper
- Nishikawa (2007)
  A first-order system approach for diffusion equation. I: Second-order residual-distribution
  schemes
  [DOI: 10.1016/j.jcp.2007.07.029](https://doi.org/10.1016/j.jcp.2007.07.029)

[docstring: initial_condition_poisson_nonperiodic (src/equations/hyperbolic_diffusion_1d.jl, line 63)]
signature: function initial_condition_poisson_nonperiodic(x, t,

    initial_condition_poisson_nonperiodic(x, t, equations::HyperbolicDiffusionEquations1D)

A non-periodic smooth initial condition. Can be used for convergence tests in combination with
[`source_terms_poisson_nonperiodic`](@ref) and [`boundary_condition_poisson_nonperiodic`](@ref).
!!! note
    The solution is periodic but the initial guess is not.

[docstring: source_terms_poisson_nonperiodic (src/equations/hyperbolic_diffusion_1d.jl, line 87)]
signature: @inline function source_terms_poisson_nonperiodic(u, x, t,

    source_terms_poisson_nonperiodic(u, x, t,
                                     equations::HyperbolicDiffusionEquations1D)

Source terms that include the forcing function `f(x)` and right hand side for the hyperbolic
diffusion system that is used with [`initial_condition_poisson_nonperiodic`](@ref) and
[`boundary_condition_poisson_nonperiodic`](@ref).

[docstring: boundary_condition_poisson_nonperiodic (src/equations/hyperbolic_diffusion_1d.jl, line 108)]
signature: function boundary_condition_poisson_nonperiodic(u_inner, orientation, direction, x, t,

    boundary_condition_poisson_nonperiodic(u_inner, orientation, direction, x, t,
                                           surface_flux_function,
                                           equations::HyperbolicDiffusionEquations1D)

Boundary conditions used for convergence tests in combination with
[`initial_condition_poisson_nonperiodic`](@ref) and [`source_terms_poisson_nonperiodic`](@ref).

[docstring: source_terms_harmonic (src/equations/hyperbolic_diffusion_1d.jl, line 132)]
signature: @inline function source_terms_harmonic(u, x, t,

    source_terms_harmonic(u, x, t, equations::HyperbolicDiffusionEquations1D)

Source term that only includes the forcing from the hyperbolic diffusion system.

[docstring: initial_condition_eoc_test_coupled_euler_gravity (src/equations/hyperbolic_diffusion_1d.jl, line 152)]
signature: function initial_condition_eoc_test_coupled_euler_gravity(x, t,

    initial_condition_eoc_test_coupled_euler_gravity(x, t, equations::HyperbolicDiffusionEquations1D)

Setup used for convergence tests of the Euler equations with self-gravity used in
- Michael Schlottke-Lakemper, Andrew R. Winters, Hendrik Ranocha, Gregor J. Gassner (2021)
  A purely hyperbolic discontinuous Galerkin approach for self-gravitating gas dynamics
  [arXiv: 2008.10593](https://arxiv.org/abs/2008.10593)
  [DOI: 10.1016/j.jcp.2021.110467](https://doi.org/10.1016/j.jcp.2021.110467)
in combination with [`source_terms_harmonic`](@ref).

[docstring: have_constant_speed (src/equations/hyperbolic_diffusion_1d.jl, line 196)]
signature: @inline have_constant_speed(::HyperbolicDiffusionEquations1D)

    have_constant_speed(::HyperbolicDiffusionEquations1D)

Indicates whether the characteristic speeds are constant, i.e., independent of the solution.
Queried in the timestep computation [`StepsizeCallback`](@ref) and [`linear_structure`](@ref).

# Returns
- `True()`

[docstring: entropy (src/equations/hyperbolic_diffusion_1d.jl, line 221)]
signature: @inline function entropy(u, equations::HyperbolicDiffusionEquations1D)

    entropy(u, equations::AbstractHyperbolicDiffusionEquations)

Calculate entropy for a conservative state `u`,
here same as [`energy_total(u, equations::AbstractHyperbolicDiffusionEquations)`](@ref).

[docstring: energy_total (src/equations/hyperbolic_diffusion_1d.jl, line 232)]
signature: @inline function energy_total(u, equations::HyperbolicDiffusionEquations1D)

    energy_total(u, equations::AbstractHyperbolicDiffusionEquations)

Calculate total energy for a conservative state `u` as
```math
E = \frac{1}{2} \left( \phi^2 + L_r^2 \Vert \boldsymbol q \Vert_2^2 \right)
