# Docstrings from src/equations/compressible_euler_3d.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: CompressibleEulerEquations3D (src/equations/compressible_euler_3d.jl, line 45)]
signature: struct CompressibleEulerEquations3D{RealT <: Real} <:

    CompressibleEulerEquations3D(gamma)

The compressible Euler equations
```math
\frac{\partial}{\partial t}
\begin{pmatrix}
\rho \\ \rho v_1 \\ \rho v_2 \\ \rho v_3 \\  \rho e_{\text{total}}
\end{pmatrix}
+
\frac{\partial}{\partial x}
\begin{pmatrix}
 \rho v_1 \\ \rho v_1^2 + p \\ \rho v_1 v_2 \\ \rho v_1 v_3 \\ ( \rho e_{\text{total}} +p) v_1
\end{pmatrix}
+
\frac{\partial}{\partial y}
\begin{pmatrix}
\rho v_2 \\ \rho v_1 v_2 \\ \rho v_2^2 + p \\ \rho v_2 v_3 \\ ( \rho e_{\text{total}} +p) v_2
\end{pmatrix}
+
\frac{\partial}{\partial z}
\begin{pmatrix}
\rho v_3 \\ \rho v_1 v_3 \\ \rho v_2 v_3 \\ \rho v_3^2 + p \\ ( \rho e_{\text{total}} +p) v_3
\end{pmatrix}
=
\begin{pmatrix}
0 \\ 0 \\ 0 \\ 0 \\ 0
\end{pmatrix}
```
for an ideal gas with ratio of specific heats `gamma`
in three space dimensions.
Here, ``\rho`` is the density, ``v_1``, ``v_2``, ``v_3`` the velocities, ``e_{\text{total}}`` the specific total energy, and
```math
p = (\gamma - 1) \left( \rho e_{\text{total}} - \frac{1}{2} \rho (v_1^2+v_2^2+v_3^2) \right)
```
the pressure.

[docstring: initial_condition_constant (src/equations/compressible_euler_3d.jl, line 78)]
signature: function initial_condition_constant(x, t, equations::CompressibleEulerEquations3D)

    initial_condition_constant(x, t, equations::CompressibleEulerEquations3D)

A constant initial condition to test free-stream preservation.

[docstring: initial_condition_convergence_test (src/equations/compressible_euler_3d.jl, line 94)]
signature: function initial_condition_convergence_test(x, t,

    initial_condition_convergence_test(x, t, equations::CompressibleEulerEquations3D)

A smooth initial condition used for convergence tests in combination with
[`source_terms_convergence_test`](@ref).

[docstring: source_terms_convergence_test (src/equations/compressible_euler_3d.jl, line 127)]
signature: @inline function source_terms_convergence_test(u, x, t,

    source_terms_convergence_test(u, x, t, equations::CompressibleEulerEquations3D)

Source terms used for convergence tests in combination with
[`initial_condition_convergence_test`](@ref).

References for the method of manufactured solutions (MMS):
- Kambiz Salari and Patrick Knupp (2000)
  Code Verification by the Method of Manufactured Solutions
  [DOI: 10.2172/759450](https://doi.org/10.2172/759450)
- Patrick J. Roache (2002)
  Code Verification by the Method of Manufactured Solutions
  [DOI: 10.1115/1.1436090](https://doi.org/10.1115/1.1436090)

[docstring: initial_condition_weak_blast_wave (src/equations/compressible_euler_3d.jl, line 166)]
signature: function initial_condition_weak_blast_wave(x, t,

    initial_condition_weak_blast_wave(x, t, equations::CompressibleEulerEquations3D)

A weak blast wave taken from
- Sebastian Hennemann, Andrés M. Rueda-Ramírez, Florian J. Hindenlang,
  Gregor J. Gassner (2021)
  A provably entropy stable subcell shock capturing approach for high order split form DG
  for the compressible Euler equations
  [arXiv: 2008.12044](https://arxiv.org/abs/2008.12044)
  [DOI: 10.1016/j.jcp.2020.109935](https://doi.org/10.1016/j.jcp.2020.109935)

[docstring: initial_condition_eoc_test_coupled_euler_gravity (src/equations/compressible_euler_3d.jl, line 200)]
signature: function initial_condition_eoc_test_coupled_euler_gravity(x, t,

    initial_condition_eoc_test_coupled_euler_gravity(x, t, equations::CompressibleEulerEquations3D)

Setup used for convergence tests of the Euler equations with self-gravity used in
- Michael Schlottke-Lakemper, Andrew R. Winters, Hendrik Ranocha, Gregor J. Gassner (2021)
  A purely hyperbolic discontinuous Galerkin approach for self-gravitating gas dynamics
  [arXiv: 2008.10593](https://arxiv.org/abs/2008.10593)
  [DOI: 10.1016/j.jcp.2021.110467](https://doi.org/10.1016/j.jcp.2021.110467)
in combination with [`source_terms_eoc_test_coupled_euler_gravity`](@ref)
or [`source_terms_eoc_test_euler`](@ref).

[docstring: source_terms_eoc_test_coupled_euler_gravity (src/equations/compressible_euler_3d.jl, line 231)]
signature: @inline function source_terms_eoc_test_coupled_euler_gravity(u, x, t,

    source_terms_eoc_test_coupled_euler_gravity(u, x, t, equations::CompressibleEulerEquations3D)

Setup used for convergence tests of the Euler equations with self-gravity used in
- Michael Schlottke-Lakemper, Andrew R. Winters, Hendrik Ranocha, Gregor J. Gassner (2021)
  A purely hyperbolic discontinuous Galerkin approach for self-gravitating gas dynamics
  [arXiv: 2008.10593](https://arxiv.org/abs/2008.10593)
  [DOI: 10.1016/j.jcp.2021.110467](https://doi.org/10.1016/j.jcp.2021.110467)
in combination with [`initial_condition_eoc_test_coupled_euler_gravity`](@ref).

[docstring: source_terms_eoc_test_euler (src/equations/compressible_euler_3d.jl, line 270)]
signature: function source_terms_eoc_test_euler(u, x, t, equations::CompressibleEulerEquations3D)

    source_terms_eoc_test_euler(u, x, t, equations::CompressibleEulerEquations3D)

Setup used for convergence tests of the Euler equations with self-gravity used in
- Michael Schlottke-Lakemper, Andrew R. Winters, Hendrik Ranocha, Gregor J. Gassner (2021)
  A purely hyperbolic discontinuous Galerkin approach for self-gravitating gas dynamics
  [arXiv: 2008.10593](https://arxiv.org/abs/2008.10593)
  [DOI: 10.1016/j.jcp.2021.110467](https://doi.org/10.1016/j.jcp.2021.110467)
in combination with [`initial_condition_eoc_test_coupled_euler_gravity`](@ref).

!!! note
    This method is to be used for testing pure Euler simulations with analytic self-gravity.
    If you intend to do coupled Euler-gravity simulations, you need to use
    [`source_terms_eoc_test_coupled_euler_gravity`](@ref) instead.

[docstring: boundary_condition_slip_wall (src/equations/compressible_euler_3d.jl, line 322)]
signature: @inline function boundary_condition_slip_wall(u_inner, normal_direction::AbstractVector,

    boundary_condition_slip_wall(u_inner, normal_direction, x, t, surface_flux_function,
                                 equations::CompressibleEulerEquations3D)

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


Should be used together with [`P4estMesh`](@ref) or [`T8codeMesh`](@ref).

[docstring: boundary_condition_slip_wall (src/equations/compressible_euler_3d.jl, line 382)]
signature: @inline function boundary_condition_slip_wall(u_inner, orientation,

    boundary_condition_slip_wall(u_inner, orientation, direction, x, t,
                                 surface_flux_function, equations::CompressibleEulerEquations3D)

Should be used together with [`TreeMesh`](@ref).

[docstring: boundary_condition_slip_wall (src/equations/compressible_euler_3d.jl, line 407)]
signature: @inline function boundary_condition_slip_wall(u_inner, normal_direction::AbstractVector,

    boundary_condition_slip_wall(u_inner, normal_direction, direction, x, t,
                                 surface_flux_function, equations::CompressibleEulerEquations3D)

Should be used together with [`StructuredMesh`](@ref).

[docstring: flux_shima_etal (src/equations/compressible_euler_3d.jl, line 488)]
signature: @inline function flux_shima_etal(u_ll, u_rr, orientation::Integer,

    flux_shima_etal(u_ll, u_rr, orientation_or_normal_direction,
                    equations::CompressibleEulerEquations3D)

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

[docstring: flux_kennedy_gruber (src/equations/compressible_euler_3d.jl, line 570)]
signature: @inline function flux_kennedy_gruber(u_ll, u_rr, orientation::Integer,

    flux_kennedy_gruber(u_ll, u_rr, orientation_or_normal_direction,
                        equations::CompressibleEulerEquations3D)

Kinetic energy preserving two-point flux by
- Kennedy and Gruber (2008)
  Reduced aliasing formulations of the convective terms within the
  Navier-Stokes equations for a compressible fluid
  [DOI: 10.1016/j.jcp.2007.09.020](https://doi.org/10.1016/j.jcp.2007.09.020)

[docstring: flux_chandrashekar (src/equations/compressible_euler_3d.jl, line 649)]
signature: @inline function flux_chandrashekar(u_ll, u_rr, orientation::Integer,

    flux_chandrashekar(u_ll, u_rr, orientation_or_normal_direction, equations::CompressibleEulerEquations3D)

Entropy conserving two-point flux by
- Chandrashekar (2013)
  Kinetic Energy Preserving and Entropy Stable Finite Volume Schemes
  for Compressible Euler and Navier-Stokes Equations
  [arXiv: 1209.4994](https://arxiv.org/abs/1209.4994)
  [DOI: 10.4208/cicp.170712.010313a](https://doi.org/10.4208/cicp.170712.010313a)

[docstring: flux_ranocha (src/equations/compressible_euler_3d.jl, line 754)]
signature: @inline function flux_ranocha(u_ll, u_rr, orientation::Integer,

    flux_ranocha(u_ll, u_rr, orientation_or_normal_direction,
                 equations::CompressibleEulerEquations3D)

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

[docstring: splitting_steger_warming (src/equations/compressible_euler_3d.jl, line 859)]
signature: @inline function splitting_steger_warming(u, orientation::Integer,

    splitting_steger_warming(u, orientation::Integer,
                             equations::CompressibleEulerEquations3D)
    splitting_steger_warming(u, which::Union{Val{:minus}, Val{:plus}}
                             orientation::Integer,
                             equations::CompressibleEulerEquations3D)

Splitting of the compressible Euler flux of Steger and Warming.

Returns a tuple of the fluxes "minus" (associated with waves going into the
negative axis direction) and "plus" (associated with waves going into the
positive axis direction). If only one of the fluxes is required, use the
function signature with argument `which` set to `Val{:minus}()` or `Val{:plus}()`.

## References

- Joseph L. Steger and R. F. Warming (1979)
  Flux Vector Splitting of the Inviscid Gasdynamic Equations
  With Application to Finite Difference Methods
  [NASA Technical Memorandum](https://ntrs.nasa.gov/api/citations/19790020779/downloads/19790020779.pdf)

[docstring: FluxLMARS (src/equations/compressible_euler_3d.jl, line 1033)]
signature: @inline function (flux_lmars::FluxLMARS)(u_ll, u_rr, orientation::Integer,

    FluxLMARS(c)(u_ll, u_rr, orientation_or_normal_direction,
                 equations::CompressibleEulerEquations3D)

Low Mach number approximate Riemann solver (LMARS) for atmospheric flows using
an estimate `c` of the speed of sound.

References:
- Xi Chen et al. (2013)
  A Control-Volume Model of the Compressible Euler Equations with a Vertical
  Lagrangian Coordinate
  [DOI: 10.1175/MWR-D-12-00129.1](https://doi.org/10.1175/mwr-d-12-00129.1)

[docstring: flux_hllc (src/equations/compressible_euler_3d.jl, line 1428)]
signature: @inline function flux_hllc(u_ll, u_rr, orientation::Integer,

    flux_hllc(u_ll, u_rr, orientation_or_normal_direction, equations::CompressibleEulerEquations3D)

Computes the HLLC flux (HLL with Contact) for compressible Euler equations developed by E.F. Toro
[Lecture slides](http://www.prague-sum.com/download/2012/Toro_2-HLLC-RiemannSolver.pdf)
Signal speeds: [DOI: 10.1137/S1064827593260140](https://doi.org/10.1137/S1064827593260140)

[docstring: min_max_speed_einfeldt (src/equations/compressible_euler_3d.jl, line 1667)]
signature: @inline function min_max_speed_einfeldt(u_ll, u_rr, orientation::Integer,

    min_max_speed_einfeldt(u_ll, u_rr, orientation, equations::CompressibleEulerEquations3D)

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

[docstring: min_max_speed_einfeldt (src/equations/compressible_euler_3d.jl, line 1728)]
signature: @inline function min_max_speed_einfeldt(u_ll, u_rr, normal_direction::AbstractVector,

    min_max_speed_einfeldt(u_ll, u_rr, normal_direction, equations::CompressibleEulerEquations3D)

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

[docstring: cons2prim (src/equations/compressible_euler_3d.jl, line 1788)]
signature: @inline function cons2prim(u, equations::CompressibleEulerEquations3D)

    cons2prim(u, equations::CompressibleEulerEquations3D)

Convert conservative variables `u = (rho, rho*v1, rho*v2, rho*v3, rho*e_total)` to
primitive variables `(rho, v1, v2, v3, p)`.

[docstring: prim2cons (src/equations/compressible_euler_3d.jl, line 1875)]
signature: @inline function prim2cons(prim, equations::CompressibleEulerEquations3D)

    prim2cons(prim, equations::CompressibleEulerEquations3D)

Convert primitive variables `prim = (rho, v1, v2, v3, p)` to
conservative variables `(rho, rho*v1, rho*v2, rho*v3, rho*e_total)`.

[docstring: apply_jacobian_entropy2cons (src/equations/compressible_euler_3d.jl, line 1896)]
signature: @inline function apply_jacobian_entropy2cons(dw, w,

    apply_jacobian_entropy2cons(dw, w, equations::CompressibleEulerEquations3D)

Calculate the Jacobian for the mapping from entropy variables to conservative
variables at the entropy variable state `w` and apply it to the vector `dw`.

The explicit Jacobian formula can be found in Barth (1999), p. 205.
- Barth (1999)
  Numerical methods for gasdynamic systems on unstructured meshes.
  [DOI: 10.1007/978-3-642-58535-7_5](https://doi.org/10.1007/978-3-642-58535-7_5)

[docstring: entropy_guermond_etal (src/equations/compressible_euler_3d.jl, line 2015)]
signature: @inline function entropy_guermond_etal(u, equations::CompressibleEulerEquations3D)

    entropy_guermond_etal(u, equations::CompressibleEulerEquations3D)

Calculate the modified specific entropy of Guermond et al. (2019):
```math
s_0 = p * \rho^{-\gamma} / (\gamma-1).
```
Note: This is *not* the "conventional" specific entropy ``s = ln(p / \rho^\gamma)``.
- Guermond et al. (2019)
  Invariant domain preserving discretization-independent schemes and convex limiting for hyperbolic systems.
  [arXiv: 1807.02563](https://arxiv.org/abs/1807.02563)
  [DOI: 10.1016/j.cma.2018.11.036](https://doi.org/10.1016/j.cma.2018.11.036)
