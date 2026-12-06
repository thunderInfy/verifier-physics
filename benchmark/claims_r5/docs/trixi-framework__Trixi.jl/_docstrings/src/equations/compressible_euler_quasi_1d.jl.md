# Docstrings from src/equations/compressible_euler_quasi_1d.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: CompressibleEulerEquationsQuasi1D (src/equations/compressible_euler_quasi_1d.jl, line 55)]
signature: struct CompressibleEulerEquationsQuasi1D{RealT <: Real} <:

    CompressibleEulerEquationsQuasi1D(gamma)

The quasi-1d compressible Euler equations (see Chan et al.
[arXiv: 2307.12089](https://arxiv.org/abs/2307.12089),
[DOI: 10.1016/j.jcp.2024.112876](https://doi.org/10.1016/j.jcp.2024.112876) for details)
```math
\frac{\partial}{\partial t}
\begin{pmatrix}
a \rho \\ a \rho v_1 \\ a e_{\text{total}}
\end{pmatrix}
+
\frac{\partial}{\partial x}
\begin{pmatrix}
a \rho v_1 \\ a \rho v_1^2 \\ a v_1 (e_{\text{total}} +p)
\end{pmatrix}
+
a \frac{\partial}{\partial x}
\begin{pmatrix}
0 \\ p \\ 0
\end{pmatrix}
=
\begin{pmatrix}
0 \\ 0 \\ 0
\end{pmatrix}
```
for an ideal gas with ratio of specific heats `gamma` in one space dimension.
Here, ``\rho`` is the density, ``v_1`` the velocity, ``e_{\text{total}}`` the specific total energy,
``a`` the (possibly) variable nozzle width, and
```math
p = (\gamma - 1) \left( e_{\text{total}} - \frac{1}{2} \rho v_1^2 \right)
```
the pressure.

The nozzle width function ``a(x)`` is set inside the initial condition routine
for a particular problem setup. To test the conservative form of the compressible Euler equations one can set the
nozzle width variable ``a`` to one.

In addition to the unknowns, Trixi.jl currently stores the nozzle width values at the approximation points
despite being fixed in time.
This affects the implementation and use of these equations in various ways:
* The flux values corresponding to the nozzle width must be zero.
* The nozzle width values must be included when defining initial conditions, boundary conditions or
  source terms.
* [`AnalysisCallback`](@ref) analyzes this variable.
* Trixi.jl's visualization tools will visualize the nozzle width by default.

[docstring: initial_condition_convergence_test (src/equations/compressible_euler_quasi_1d.jl, line 90)]
signature: function initial_condition_convergence_test(x, t,

    initial_condition_convergence_test(x, t, equations::CompressibleEulerEquationsQuasi1D)

A smooth initial condition used for convergence tests in combination with
[`source_terms_convergence_test`](@ref)
(and [`BoundaryConditionDirichlet(initial_condition_convergence_test)`](@ref) in non-periodic domains).

[docstring: source_terms_convergence_test (src/equations/compressible_euler_quasi_1d.jl, line 130)]
signature: @inline function source_terms_convergence_test(u, x, t,

    source_terms_convergence_test(u, x, t, equations::CompressibleEulerEquationsQuasi1D)

Source terms used for convergence tests in combination with
[`initial_condition_convergence_test`](@ref)
(and [`BoundaryConditionDirichlet(initial_condition_convergence_test)`](@ref) in non-periodic domains).

This manufactured solution source term is specifically designed for the nozzle width
```math
  a(x) = 1.5 - 0.5 \\cos(x \\pi)
```
as defined in [`initial_condition_convergence_test`](@ref).

References for the method of manufactured solutions (MMS):
- Kambiz Salari and Patrick Knupp (2000)
  Code Verification by the Method of Manufactured Solutions
  [DOI: 10.2172/759450](https://doi.org/10.2172/759450)
- Patrick J. Roache (2002)
  Code Verification by the Method of Manufactured Solutions
  [DOI: 10.1115/1.1436090](https://doi.org/10.1115/1.1436090)

[docstring: flux_nonconservative_chan_etal (src/equations/compressible_euler_quasi_1d.jl, line 205)]
signature: @inline function flux_nonconservative_chan_etal(u_ll, u_rr, orientation::Integer,

    flux_nonconservative_chan_etal(u_ll, u_rr, orientation::Integer,
                                   equations::CompressibleEulerEquationsQuasi1D)
    flux_nonconservative_chan_etal(u_ll, u_rr, normal_direction,
                                   equations::CompressibleEulerEquationsQuasi1D)

Non-symmetric two-point volume flux discretizing the nonconservative (source) term
that contains the gradient of the pressure  [`CompressibleEulerEquationsQuasi1D`](@ref)
and the nozzle width.

Further details are available in the paper:
- Jesse Chan, Khemraj Shukla, Xinhui Wu, Ruofeng Liu, Prani Nalluri (2024)
  High order entropy stable schemes for the quasi-one-dimensional
  shallow water and compressible Euler equations
  [arXiv: 2307.12089](https://arxiv.org/abs/2307.12089)
  [DOI: 10.1016/j.jcp.2024.112876](https://doi.org/10.1016/j.jcp.2024.112876)

[docstring: flux_chan_etal (src/equations/compressible_euler_quasi_1d.jl, line 244)]
signature: @inline function flux_chan_etal(u_ll, u_rr, orientation::Integer,

[code block removed]

Conservative (symmetric) part of the entropy conservative flux for quasi 1D compressible Euler equations split form.
This flux is a generalization of [`flux_ranocha`](@ref) for [`CompressibleEulerEquations1D`](@ref).
Further details are available in the paper:
- Jesse Chan, Khemraj Shukla, Xinhui Wu, Ruofeng Liu, Prani Nalluri (2024)
  High order entropy stable schemes for the quasi-one-dimensional
  shallow water and compressible Euler equations
  [arXiv: 2307.12089](https://arxiv.org/abs/2307.12089)
  [DOI: 10.1016/j.jcp.2024.112876](https://doi.org/10.1016/j.jcp.2024.112876)

[docstring: entropy (src/equations/compressible_euler_quasi_1d.jl, line 358)]
signature: @inline function entropy(u, equations::CompressibleEulerEquationsQuasi1D)

    entropy(u, equations::CompressibleEulerEquationsQuasi1D)

The entropy for the quasi-1D compressible Euler equations is the
[`entropy(cons, equations::AbstractCompressibleEulerEquations)`](@ref) for the
(1D) compressible Euler equations scaled by the channel width `a`.

[docstring: pressure (src/equations/compressible_euler_quasi_1d.jl, line 405)]
signature: @inline function pressure(u, equations::CompressibleEulerEquationsQuasi1D)

    pressure(u, equations::CompressibleEulerEquationsQuasi1D)

Computes the pressure for an ideal equation of state with
isentropic exponent/adiabatic index ``\gamma`` from the conserved variables `u`,
see [`pressure(u, equations::CompressibleEulerEquations1D)`](@ref).
