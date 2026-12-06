# Docstrings from src/equations/compressible_euler_2d.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: CompressibleEulerEquations2D (src/equations/compressible_euler_2d.jl, line 40)]
signature: struct CompressibleEulerEquations2D{RealT <: Real} <:

    CompressibleEulerEquations2D(gamma)

The compressible Euler equations
```math
\frac{\partial}{\partial t}
\begin{pmatrix}
\rho \\ \rho v_1 \\ \rho v_2 \\ \rho e_{\text{total}}
\end{pmatrix}
+
\frac{\partial}{\partial x}
\begin{pmatrix}
 \rho v_1 \\ \rho v_1^2 + p \\ \rho v_1 v_2 \\ (\rho e_{\text{total}} +p) v_1
\end{pmatrix}
+
\frac{\partial}{\partial y}
\begin{pmatrix}
\rho v_2 \\ \rho v_1 v_2 \\ \rho v_2^2 + p \\ (\rho e_{\text{total}} +p) v_2
\end{pmatrix}
=
\begin{pmatrix}
0 \\ 0 \\ 0 \\ 0
\end{pmatrix}
```
for an ideal gas with ratio of specific heats `gamma`
in two space dimensions.
Here, ``\rho`` is the density, ``v_1``, ``v_2`` the velocities, ``e_{\text{total}}`` the specific total energy, and
```math
p = (\gamma - 1) \left( \rho e_{\text{total}} - \frac{1}{2} \rho (v_1^2+v_2^2) \right)
```
the pressure.

[docstring: initial_condition_constant (src/equations/compressible_euler_2d.jl, line 71)]
signature: function initial_condition_constant(x, t, equations::CompressibleEulerEquations2D)

    initial_condition_constant(x, t, equations::CompressibleEulerEquations2D)

A constant initial condition to test free-stream preservation.

[docstring: initial_condition_convergence_test (src/equations/compressible_euler_2d.jl, line 87)]
signature: function initial_condition_convergence_test(x, t,

    initial_condition_convergence_test(x, t, equations::CompressibleEulerEquations2D)

A smooth initial condition used for convergence tests in combination with
[`source_terms_convergence_test`](@ref)
(and [`BoundaryConditionDirichlet(initial_condition_convergence_test)`](@ref) in non-periodic domains).

[docstring: source_terms_convergence_test (src/equations/compressible_euler_2d.jl, line 120)]
signature: @inline function source_terms_convergence_test(u, x, t,

    source_terms_convergence_test(u, x, t, equations::CompressibleEulerEquations2D)

Source terms used for convergence tests in combination with
[`initial_condition_convergence_test`](@ref)
(and [`BoundaryConditionDirichlet(initial_condition_convergence_test)`](@ref) in non-periodic domains).

References for the method of manufactured solutions (MMS):
- Kambiz Salari and Patrick Knupp (2000)
  Code Verification by the Method of Manufactured Solutions
  [DOI: 10.2172/759450](https://doi.org/10.2172/759450)
- Patrick J. Roache (2002)
  Code Verification by the Method of Manufactured Solutions
  [DOI: 10.1115/1.1436090](https://doi.org/10.1115/1.1436090)

[docstring: initial_condition_density_wave (src/equations/compressible_euler_2d.jl, line 162)]
signature: function initial_condition_density_wave(x, t, equations::CompressibleEulerEquations2D)

    initial_condition_density_wave(x, t, equations::CompressibleEulerEquations2D)

A sine wave in the density with constant velocity and pressure; reduces the
compressible Euler equations to the linear advection equations.
This setup is the test case for stability of EC fluxes from paper
- Gregor J. Gassner, Magnus Svärd, Florian J. Hindenlang (2022)
  Stability issues of entropy-stable and/or split-form high-order schemes
  [arXiv: 2007.09026](https://arxiv.org/abs/2007.09026)
  [DOI: 10.1007/s10915-021-01720-8](https://doi.org/10.1007/s10915-021-01720-8)
with the following parameters
- domain [-1, 1]
- mesh = 4x4
- polydeg = 5

[docstring: initial_condition_weak_blast_wave (src/equations/compressible_euler_2d.jl, line 185)]
signature: function initial_condition_weak_blast_wave(x, t,

    initial_condition_weak_blast_wave(x, t, equations::CompressibleEulerEquations2D)

A weak blast wave taken from
- Sebastian Hennemann, Andrés M. Rueda-Ramírez, Florian J. Hindenlang,
  Gregor J. Gassner (2021)
  A provably entropy stable subcell shock capturing approach for high order split form DG
  for the compressible Euler equations
  [arXiv: 2008.12044](https://arxiv.org/abs/2008.12044)
  [DOI: 10.1016/j.jcp.2020.109935](https://doi.org/10.1016/j.jcp.2020.109935)

[docstring: initial_condition_eoc_test_coupled_euler_gravity (src/equations/compressible_euler_2d.jl, line 217)]
signature: function initial_condition_eoc_test_coupled_euler_gravity(x, t,

    initial_condition_eoc_test_coupled_euler_gravity(x, t, equations::CompressibleEulerEquations2D)

Setup used for convergence tests of the Euler equations with self-gravity used in
- Michael Schlottke-Lakemper, Andrew R. Winters, Hendrik Ranocha, Gregor J. Gassner (2021)
  A purely hyperbolic discontinuous Galerkin approach for self-gravitating gas dynamics
  [arXiv: 2008.10593](https://arxiv.org/abs/2008.10593)
  [DOI: 10.1016/j.jcp.2021.110467](https://doi.org/10.1016/j.jcp.2021.110467)
in combination with [`source_terms_eoc_test_coupled_euler_gravity`](@ref)
or [`source_terms_eoc_test_euler`](@ref).

[docstring: source_terms_eoc_test_coupled_euler_gravity (src/equations/compressible_euler_2d.jl, line 247)]
signature: @inline function source_terms_eoc_test_coupled_euler_gravity(u, x, t,

    source_terms_eoc_test_coupled_euler_gravity(u, x, t, equations::CompressibleEulerEquations2D)

Setup used for convergence tests of the Euler equations with self-gravity used in
- Michael Schlottke-Lakemper, Andrew R. Winters, Hendrik Ranocha, Gregor J. Gassner (2021)
  A purely hyperbolic discontinuous Galerkin approach for self-gravitating gas dynamics
  [arXiv: 2008.10593](https://arxiv.org/abs/2008.10593)
  [DOI: 10.1016/j.jcp.2021.110467](https://doi.org/10.1016/j.jcp.2021.110467)
in combination with [`initial_condition_eoc_test_coupled_euler_gravity`](@ref).

[docstring: source_terms_eoc_test_euler (src/equations/compressible_euler_2d.jl, line 279)]
signature: @inline function source_terms_eoc_test_euler(u, x, t,

    source_terms_eoc_test_euler(u, x, t, equations::CompressibleEulerEquations2D)

Setup used for convergence tests of the Euler equations with self-gravity used in
- Michael Schlottke-Lakemper, Andrew R. Winters, Hendrik Ranocha, Gregor J. Gassner (2021)
  A purely hyperbolic discontinuous Galerkin approach for self-gravitating gas dynamics
  [arXiv: 2008.10593](https://arxiv.org/abs/2008.10593)
  [DOI: 10.1016/j.jcp.2021.110467](https://doi.org/10.1016/j.jcp.2021.110467)
in combination with [`initial_condition_eoc_test_coupled_euler_gravity`](@ref).

[docstring: boundary_condition_slip_wall (src/equations/compressible_euler_2d.jl, line 330)]
signature: @inline function boundary_condition_slip_wall(u_inner, normal_direction::AbstractVector,

    boundary_condition_slip_wall(u_inner, normal_direction, x, t, surface_flux_function,
                                 equations::CompressibleEulerEquations2D)

Determine the boundary numerical surface flux for a slip wall condition.
Imposes a zero normal velocity at the wall.
Density is taken from the internal solution state and pressure is computed as an
exact solution of a 1D Riemann problem. Further details about this boundary state
are available in the paper:
- J. J. W. van der Vegt and H. van der Ven (2002)
  Slip flow boundary conditions in discontinuous Galerkin discretizations of
  the Euler equations of gas dynamics
  [PDF](https://reports.nlr.nl/bitstream/handle/10921/692/TP-2002-300.pdf?sequence=1)

Details about the 1D pressure Riemann solution can be found in Section 6.3.3 of the book
- Eleuterio F. Toro (2009)
  Riemann Solvers and Numerical Methods for Fluid Dynamics: A Practical Introduction
  3rd edition
  [DOI: 10.1007/b79761](https://doi.org/10.1007/b79761)

The implementation is modified to ensure non-negativity of `p_star`. This modification
preserves entropy stability based on the analysis in the paper:
- F. J. Hindenlang, G. J. Gassner, D. A. Kopriva (2020)
  Stability of wall boundary condition procedures for discontinuous Galerkin spectral element approximations of the compressible Euler equations
  [arXiv: 1901.04924](https://arxiv.org/abs/1901.04924)
  [DOI: 10.1007/978-3-030-39647-3_1](https://doi.org/10.1007/978-3-030-39647-3_1)

Should be used together with [`UnstructuredMesh2D`](@ref), [`P4estMesh`](@ref), or [`T8codeMesh`](@ref).

[docstring: boundary_condition_slip_wall (src/equations/compressible_euler_2d.jl, line 380)]
signature: @inline function boundary_condition_slip_wall(u_inner, orientation,

    boundary_condition_slip_wall(u_inner, orientation, direction, x, t,
                                 surface_flux_function, equations::CompressibleEulerEquations2D)

Should be used together with [`TreeMesh`](@ref).

[docstring: boundary_condition_slip_wall (src/equations/compressible_euler_2d.jl, line 403)]
signature: @inline function boundary_condition_slip_wall(u_inner, normal_direction::AbstractVector,

    boundary_condition_slip_wall(u_inner, normal_direction, direction, x, t,
                                 surface_flux_function, equations::CompressibleEulerEquations2D)

Should be used together with [`StructuredMesh`](@ref).

[docstring: flux_shima_etal (src/equations/compressible_euler_2d.jl, line 474)]
signature: @inline function flux_shima_etal(u_ll, u_rr, orientation::Integer,

    flux_shima_etal(u_ll, u_rr, orientation_or_normal_direction,
                    equations::CompressibleEulerEquations2D)

This flux is a modification of the original kinetic energy preserving two-point flux by
- Yuichi Kuya, Kosuke Totani and Soshi Kawai (2018)
  Kinetic energy and entropy preserving schemes for compressible flows
  by split convective forms
  [DOI: 10.1016/j.jcp.2018.08.058](https://doi.org/10.1016/j.jcp.2018.08.058)

The modification is in the energy flux to guarantee pressure equilibrium and was developed by
- Nao Shima, Yuichi Kuya, Yoshiharu Tamaki, Soshi Kawai (JCP 2020)
  Preventing spurious pressure oscillations in split convective form discretizations for
  compressible flows
  [DOI: 10.1016/j.jcp.2020.110060](https://doi.org/10.1016/j.jcp.2020.110060)

[docstring: flux_kennedy_gruber (src/equations/compressible_euler_2d.jl, line 542)]
signature: @inline function flux_kennedy_gruber(u_ll, u_rr, orientation::Integer,

    flux_kennedy_gruber(u_ll, u_rr, orientation_or_normal_direction,
                        equations::CompressibleEulerEquations2D)

Kinetic energy preserving two-point flux by
- Kennedy and Gruber (2008)
  Reduced aliasing formulations of the convective terms within the
  Navier-Stokes equations for a compressible fluid
  [DOI: 10.1016/j.jcp.2007.09.020](https://doi.org/10.1016/j.jcp.2007.09.020)

[docstring: flux_chandrashekar (src/equations/compressible_euler_2d.jl, line 608)]
signature: @inline function flux_chandrashekar(u_ll, u_rr, orientation::Integer,

    flux_chandrashekar(u_ll, u_rr, orientation_or_normal_direction, equations::CompressibleEulerEquations2D)

Entropy conserving two-point flux by
- Chandrashekar (2013)
  Kinetic Energy Preserving and Entropy Stable Finite Volume Schemes
  for Compressible Euler and Navier-Stokes Equations
  [arXiv: 1209.4994](https://arxiv.org/abs/1209.4994)
  [DOI: 10.4208/cicp.170712.010313a](https://doi.org/10.4208/cicp.170712.010313a)

[docstring: flux_ranocha (src/equations/compressible_euler_2d.jl, line 695)]
signature: @inline function flux_ranocha(u_ll, u_rr, orientation::Integer,

    flux_ranocha(u_ll, u_rr, orientation_or_normal_direction,
                 equations::CompressibleEulerEquations2D)

Entropy conserving and kinetic energy preserving two-point flux by
- Hendrik Ranocha (2018)
  Generalised Summation-by-Parts Operators and Entropy Stability of Numerical Methods
  for Hyperbolic Balance Laws
  [PhD thesis, TU Braunschweig](https://cuvillier.de/en/shop/publications/7743)
See also
- Hendrik Ranocha (2020)
  Entropy Conserving and Kinetic Energy Preserving Numerical Methods for
  the Euler Equations Using Summation-by-Parts Operators
  [Proceedings of ICOSAHOM 2018](https://doi.org/10.1007/978-3-030-39647-3_42)

[docstring: splitting_steger_warming (src/equations/compressible_euler_2d.jl, line 787)]
signature: @inline function splitting_steger_warming(u, orientation::Integer,

    splitting_steger_warming(u, orientation::Integer,
                             equations::CompressibleEulerEquations2D)
    splitting_steger_warming(u, which::Union{Val{:minus}, Val{:plus}}
                             orientation::Integer,
                             equations::CompressibleEulerEquations2D)

Splitting of the compressible Euler flux of Steger and Warming. For
curvilinear coordinates use the improved Steger-Warming-type splitting
[`splitting_drikakis_tsangaris`](@ref).

Returns a tuple of the fluxes "minus" (associated with waves going into the
negative axis direction) and "plus" (associated with waves going into the
positive axis direction). If only one of the fluxes is required, use the
function signature with argument `which` set to `Val{:minus}()` or `Val{:plus}()`.

## References

- Joseph L. Steger and R. F. Warming (1979)
  Flux Vector Splitting of the Inviscid Gasdynamic Equations
  With Application to Finite Difference Methods
  [NASA Technical Memorandum](https://ntrs.nasa.gov/api/citations/19790020779/downloads/19790020779.pdf)

[docstring: splitting_drikakis_tsangaris (src/equations/compressible_euler_2d.jl, line 918)]
signature: @inline function splitting_drikakis_tsangaris(u, orientation_or_normal_direction,

    splitting_drikakis_tsangaris(u, orientation_or_normal_direction,
                                 equations::CompressibleEulerEquations2D)
    splitting_drikakis_tsangaris(u, which::Union{Val{:minus}, Val{:plus}}
                                 orientation_or_normal_direction,
                                 equations::CompressibleEulerEquations2D)

Improved variant of the Steger-Warming flux vector splitting
[`splitting_steger_warming`](@ref) for generalized coordinates.
This splitting also reformulates the energy
flux as in Hänel et al. to obtain conservation of the total temperature
for inviscid flows.

Returns a tuple of the fluxes "minus" (associated with waves going into the
negative axis direction) and "plus" (associated with waves going into the
positive axis direction). If only one of the fluxes is required, use the
function signature with argument `which` set to `Val{:minus}()` or `Val{:plus}()`.

## References

- D. Drikakis and S. Tsangaris (1993)
  On the solution of the compressible Navier-Stokes equations using
  improved flux vector splitting methods
  [DOI: 10.1016/0307-904X(93)90054-K](https://doi.org/10.1016/0307-904X(93)90054-K)
- D. Hänel, R. Schwane and G. Seider (1987)
  On the accuracy of upwind schemes for the solution of the Navier-Stokes equations
  [DOI: 10.2514/6.1987-1105](https://doi.org/10.2514/6.1987-1105)

[docstring: FluxLMARS (src/equations/compressible_euler_2d.jl, line 1068)]
signature: struct FluxLMARS{SpeedOfSound}

    FluxLMARS(c)(u_ll, u_rr, orientation_or_normal_direction,
                 equations::CompressibleEulerEquations2D)

Low Mach number approximate Riemann solver (LMARS) for atmospheric flows using
an estimate `c` of the speed of sound.

References:
- Xi Chen et al. (2013)
  A Control-Volume Model of the Compressible Euler Equations with a Vertical
  Lagrangian Coordinate
  [DOI: 10.1175/MWR-D-12-00129.1](https://doi.org/10.1175/mwr-d-12-00129.1)

[docstring: splitting_vanleer_haenel (src/equations/compressible_euler_2d.jl, line 1182)]
signature: @inline function splitting_vanleer_haenel(u, orientation_or_normal_direction,

    splitting_vanleer_haenel(u, orientation_or_normal_direction,
                             equations::CompressibleEulerEquations2D)
    splitting_vanleer_haenel(u, which::Union{Val{:minus}, Val{:plus}}
                             orientation_or_normal_direction,
                             equations::CompressibleEulerEquations2D)

Splitting of the compressible Euler flux from van Leer. This splitting further
contains a reformulation due to Hänel et al. where the energy flux uses the
enthalpy. The pressure splitting is independent from the splitting of the
convective terms. As such there are many pressure splittings suggested across
the literature. We implement the 'p4' variant suggested by Liou and Steffen as
it proved the most robust in practice. For details on the curvilinear variant
of this flux vector splitting see Anderson et al.

Returns a tuple of the fluxes "minus" (associated with waves going into the
negative axis direction) and "plus" (associated with waves going into the
positive axis direction). If only one of the fluxes is required, use the
function signature with argument `which` set to `Val{:minus}()` or `Val{:plus}()`.

## References

- Bram van Leer (1982)
  Flux-Vector Splitting for the Euler Equation
  [DOI: 10.1007/978-3-642-60543-7_5](https://doi.org/10.1007/978-3-642-60543-7_5)
- D. Hänel, R. Schwane and G. Seider (1987)
  On the accuracy of upwind schemes for the solution of the Navier-Stokes equations
  [DOI: 10.2514/6.1987-1105](https://doi.org/10.2514/6.1987-1105)
- Meng-Sing Liou and Chris J. Steffen, Jr. (1991)
  High-Order Polynomial Expansions (HOPE) for Flux-Vector Splitting
  [NASA Technical Memorandum](https://ntrs.nasa.gov/citations/19910016425)
- W. Kyle Anderson, James L. Thomas, and Bram van Leer (1986)
  Comparison of Finite Volume Flux Vector Splittings for the Euler Equations
  [DOI: 10.2514/3.9465](https://doi.org/10.2514/3.9465)

[docstring: splitting_lax_friedrichs (src/equations/compressible_euler_2d.jl, line 1313)]
signature: @inline function splitting_lax_friedrichs(u, orientation_or_normal_direction,

    splitting_lax_friedrichs(u, orientation_or_normal_direction,
                             equations::CompressibleEulerEquations2D)
    splitting_lax_friedrichs(u, which::Union{Val{:minus}, Val{:plus}}
                             orientation_or_normal_direction,
                             equations::CompressibleEulerEquations2D)

Naive local Lax-Friedrichs style flux splitting of the form `f⁺ = 0.5 (f + λ u)`
and `f⁻ = 0.5 (f - λ u)` similar to a flux splitting one would apply, e.g.,
to Burgers' equation.

Returns a tuple of the fluxes "minus" (associated with waves going into the
negative axis direction) and "plus" (associated with waves going into the
positive axis direction). If only one of the fluxes is required, use the
function signature with argument `which` set to `Val{:minus}()` or `Val{:plus}()`.

[docstring: flux_hllc (src/equations/compressible_euler_2d.jl, line 1717)]
signature: @inline function flux_hllc(u_ll, u_rr, orientation::Integer,

    flux_hllc(u_ll, u_rr, orientation_or_normal_direction, equations::CompressibleEulerEquations2D)

Computes the HLLC flux (HLL with Contact) for compressible Euler equations developed by E.F. Toro
[Lecture slides](http://www.prague-sum.com/download/2012/Toro_2-HLLC-RiemannSolver.pdf)
Signal speeds: [DOI: 10.1137/S1064827593260140](https://doi.org/10.1137/S1064827593260140)

[docstring: min_max_speed_einfeldt (src/equations/compressible_euler_2d.jl, line 1922)]
signature: @inline function min_max_speed_einfeldt(u_ll, u_rr, orientation::Integer,

    min_max_speed_einfeldt(u_ll, u_rr, orientation, equations::CompressibleEulerEquations2D)

Computes the HLLE (Harten-Lax-van Leer-Einfeldt) flux for the compressible Euler equations.
Special estimates of the signal velocities and linearization of the Riemann problem developed
by Einfeldt to ensure that the internal energy and density remain positive during the computation
of the numerical flux.

- Bernd Einfeldt (1988)
  On Godunov-type methods for gas dynamics.
  [DOI: 10.1137/0725021](https://doi.org/10.1137/0725021)
- Bernd Einfeldt, Claus-Dieter Munz, Philip L. Roe and Björn Sjögreen (1991)
  On Godunov-type methods near low densities.
  [DOI: 10.1016/0021-9991(91)90211-3](https://doi.org/10.1016/0021-9991(91)90211-3)

[docstring: min_max_speed_einfeldt (src/equations/compressible_euler_2d.jl, line 1979)]
signature: @inline function min_max_speed_einfeldt(u_ll, u_rr, normal_direction::AbstractVector,

    min_max_speed_einfeldt(u_ll, u_rr, normal_direction, equations::CompressibleEulerEquations2D)

Computes the HLLE (Harten-Lax-van Leer-Einfeldt) flux for the compressible Euler equations.
Special estimates of the signal velocities and linearization of the Riemann problem developed
by Einfeldt to ensure that the internal energy and density remain positive during the computation
of the numerical flux.

- Bernd Einfeldt (1988)
  On Godunov-type methods for gas dynamics.
  [DOI: 10.1137/0725021](https://doi.org/10.1137/0725021)
- Bernd Einfeldt, Claus-Dieter Munz, Philip L. Roe and Björn Sjögreen (1991)
  On Godunov-type methods near low densities.
  [DOI: 10.1016/0021-9991(91)90211-3](https://doi.org/10.1016/0021-9991(91)90211-3)

[docstring: cons2prim (src/equations/compressible_euler_2d.jl, line 2035)]
signature: @inline function cons2prim(u, equations::CompressibleEulerEquations2D)

    cons2prim(u, equations::CompressibleEulerEquations2D)

Convert conservative variables `u = (rho, rho*v1, rho*v2, rho*e_total)` to
primitive variables `(rho, v1, v2, p)`.

[docstring: prim2cons (src/equations/compressible_euler_2d.jl, line 2117)]
signature: @inline function prim2cons(prim, equations::CompressibleEulerEquations2D)

    prim2cons(prim, equations::CompressibleEulerEquations2D)

Convert primitive variables `prim = (rho, v1, v2, p)` to
conservative variables `(rho, rho*v1, rho*v2, rho*e_total)`.

[docstring: apply_jacobian_entropy2cons (src/equations/compressible_euler_2d.jl, line 2137)]
signature: @inline function apply_jacobian_entropy2cons(dw, w,

    apply_jacobian_entropy2cons(dw, w, equations::CompressibleEulerEquations2D)

Calculate the Jacobian for the mapping from entropy variables to conservative
variables at the entropy variable state `w` and apply it to the vector `dw`.

The explicit Jacobian formula can be found in Barth (1999), p. 205.
- Barth (1999)
  Numerical methods for gasdynamic systems on unstructured meshes.
  [DOI: 10.1007/978-3-642-58535-7_5](https://doi.org/10.1007/978-3-642-58535-7_5)

[docstring: entropy_guermond_etal (src/equations/compressible_euler_2d.jl, line 2271)]
signature: @inline function entropy_guermond_etal(u, equations::CompressibleEulerEquations2D)

    entropy_guermond_etal(u, equations::CompressibleEulerEquations2D)

Calculate the modified specific entropy of Guermond et al. (2019):
```math
s_0 = p * \rho^{-\gamma} / (\gamma-1).
```
Note: This is *not* the "conventional" specific entropy ``s = ln(p / \rho^\gamma)``.
- Guermond et al. (2019)
  Invariant domain preserving discretization-independent schemes and convex limiting for hyperbolic systems.
  [arXiv: 1807.02563](https://arxiv.org/abs/1807.02563)
  [DOI: 10.1016/j.cma.2018.11.036](https://doi.org/10.1016/j.cma.2018.11.036)
