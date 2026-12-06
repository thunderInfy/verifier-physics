# Docstrings from src/equations/hyperbolic_diffusion_3d.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: HyperbolicDiffusionEquations3D (src/equations/hyperbolic_diffusion_3d.jl, line 18)]
signature: struct HyperbolicDiffusionEquations3D{RealT <: Real} <:

    HyperbolicDiffusionEquations3D

The linear hyperbolic diffusion equations in three space dimensions.
A description of this system can be found in Sec. 2.5 of the book "I do like CFD, VOL.1".
The book is freely available at
[ResearchGate](https://www.researchgate.net/publication/315378648_I_do_like_CFD_VOL1_Governing_Equations_and_Exact_Solutions)
and further analysis can be found in
the paper by Nishikawa [DOI: 10.1016/j.jcp.2007.07.029](https://doi.org/10.1016/j.jcp.2007.07.029)

[docstring: residual_steady_state (src/equations/hyperbolic_diffusion_3d.jl, line 57)]
signature: @inline function residual_steady_state(du, ::HyperbolicDiffusionEquations3D)

    residual_steady_state(du, ::AbstractHyperbolicDiffusionEquations)

Used to determine the termination criterion of a [`SteadyStateCallback`](@ref).
For hyperbolic diffusion, this checks convergence of the potential ``\\phi``.

[docstring: source_terms_harmonic (src/equations/hyperbolic_diffusion_3d.jl, line 131)]
signature: @inline function source_terms_harmonic(u, x, t,

    source_terms_harmonic(u, x, t, equations::HyperbolicDiffusionEquations3D)

Source term that only includes the forcing from the hyperbolic diffusion system.

[docstring: initial_condition_eoc_test_coupled_euler_gravity (src/equations/hyperbolic_diffusion_3d.jl, line 154)]
signature: function initial_condition_eoc_test_coupled_euler_gravity(x, t,

    initial_condition_eoc_test_coupled_euler_gravity(x, t, equations::HyperbolicDiffusionEquations3D)

Setup used for convergence tests of the Euler equations with self-gravity used in
- Michael Schlottke-Lakemper, Andrew R. Winters, Hendrik Ranocha, Gregor J. Gassner (2021)
  A purely hyperbolic discontinuous Galerkin approach for self-gravitating gas dynamics
  [arXiv: 2008.10593](https://arxiv.org/abs/2008.10593)
  [DOI: 10.1016/j.jcp.2021.110467](https://doi.org/10.1016/j.jcp.2021.110467)
in combination with [`source_terms_harmonic`](@ref).

[docstring: flux_godunov (src/equations/hyperbolic_diffusion_3d.jl, line 210)]
signature: @inline function flux_godunov(u_ll, u_rr, orientation::Integer,

    flux_godunov(u_ll, u_rr, orientation, equations::HyperbolicDiffusionEquations3D)

Godunov (upwind) flux for the 3D hyperbolic diffusion equations.

[docstring: have_constant_speed (src/equations/hyperbolic_diffusion_3d.jl, line 248)]
signature: @inline have_constant_speed(::HyperbolicDiffusionEquations3D)

    have_constant_speed(::HyperbolicDiffusionEquations3D)

Indicates whether the characteristic speeds are constant, i.e., independent of the solution.
Queried in the timestep computation [`StepsizeCallback`](@ref) and [`linear_structure`](@ref).

# Returns
- `True()`
