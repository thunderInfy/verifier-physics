# Docstrings from src/equations/compressible_euler_1d.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: CompressibleEulerEquations1D (src/equations/compressible_euler_1d.jl, line 34)]
signature: struct CompressibleEulerEquations1D{RealT <: Real} <:

    CompressibleEulerEquations1D(gamma)

The compressible Euler equations
```math
\frac{\partial}{\partial t}
\begin{pmatrix}
\rho \\ \rho v_1 \\ \rho e_{\text{total}}
\end{pmatrix}
+
\frac{\partial}{\partial x}
\begin{pmatrix}
\rho v_1 \\ \rho v_1^2 + p \\ (\rho e_{\text{total}} +p) v_1
\end{pmatrix}
=
\begin{pmatrix}
0 \\ 0 \\ 0
\end{pmatrix}
```
for an ideal gas with ratio of specific heats `gamma` in one space dimension.
Here, ``\rho`` is the density, ``v_1`` the velocity, ``e_{\text{total}}`` the specific total energy, and
```math
p = (\gamma - 1) \left( \rho e_{\text{total}} - \frac{1}{2} \rho v_1^2 \right)
```
the pressure.

[docstring: initial_condition_constant (src/equations/compressible_euler_1d.jl, line 64)]
signature: function initial_condition_constant(x, t, equations::CompressibleEulerEquations1D)

    initial_condition_constant(x, t, equations::CompressibleEulerEquations1D)

A constant initial condition to test free-stream preservation.

[docstring: initial_condition_convergence_test (src/equations/compressible_euler_1d.jl, line 79)]
signature: function initial_condition_convergence_test(x, t,

    initial_condition_convergence_test(x, t, equations::CompressibleEulerEquations1D)

A smooth initial condition used for convergence tests in combination with
[`source_terms_convergence_test`](@ref)
(and [`BoundaryConditionDirichlet(initial_condition_convergence_test)`](@ref) in non-periodic domains).

[docstring: source_terms_convergence_test (src/equations/compressible_euler_1d.jl, line 111)]
signature: @inline function source_terms_convergence_test(u, x, t,

    source_terms_convergence_test(u, x, t, equations::CompressibleEulerEquations1D)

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

[docstring: initial_condition_density_wave (src/equations/compressible_euler_1d.jl, line 153)]
signature: function initial_condition_density_wave(x, t, equations::CompressibleEulerEquations1D)

    initial_condition_density_wave(x, t, equations::CompressibleEulerEquations1D)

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

[docstring: initial_condition_weak_blast_wave (src/equations/compressible_euler_1d.jl, line 174)]
signature: function initial_condition_weak_blast_wave(x, t,

    initial_condition_weak_blast_wave(x, t, equations::CompressibleEulerEquations1D)

A weak blast wave taken from
- Sebastian Hennemann, Andrés M. Rueda-Ramírez, Florian J. Hindenlang,
  Gregor J. Gassner (2021)
  A provably entropy stable subcell shock capturing approach for high order split form DG
  for the compressible Euler equations
  [arXiv: 2008.12044](https://arxiv.org/abs/2008.12044)
  [DOI: 10.1016/j.jcp.2020.109935](https://doi.org/10.1016/j.jcp.2020.109935)

[docstring: initial_condition_eoc_test_coupled_euler_gravity (src/equations/compressible_euler_1d.jl, line 210)]
signature: function initial_condition_eoc_test_coupled_euler_gravity(x, t,

    initial_condition_eoc_test_coupled_euler_gravity(x, t, equations::CompressibleEulerEquations1D)

One dimensional variant of the setup used for convergence tests of the Euler equations
with self-gravity from
- Michael Schlottke-Lakemper, Andrew R. Winters, Hendrik Ranocha, Gregor J. Gassner (2021)
  A purely hyperbolic discontinuous Galerkin approach for self-gravitating gas dynamics
  [arXiv: 2008.10593](https://arxiv.org/abs/2008.10593)
  [DOI: 10.1016/j.jcp.2021.110467](https://doi.org/10.1016/j.jcp.2021.110467)
!!! note
    There is no additional source term necessary for the manufactured solution in one
    spatial dimension. Thus, [`source_terms_eoc_test_coupled_euler_gravity`](@ref) is not
    present there.

[docstring: boundary_condition_slip_wall (src/equations/compressible_euler_1d.jl, line 251)]
signature: @inline function boundary_condition_slip_wall(u_inner, orientation,

    boundary_condition_slip_wall(u_inner, orientation, direction, x, t,
                                 surface_flux_function, equations::CompressibleEulerEquations1D)
Determine the boundary numerical surface flux for a slip wall condition.
Imposes a zero normal velocity at the wall.
Density is taken from the internal solution state and pressure is computed as an
exact solution of a 1D Riemann problem. Further details about this boundary state
are available in the paper:
- J. J. W. van der Vegt and H. van der Ven (2002)
  Slip flow boundary conditions in discontinuous Galerkin discretizations of
  the Euler equations of gas dynamics
  [PDF](https://reports.nlr.nl/bitstream/handle/10921/692/TP-2002-300.pdf?sequence=1)

The implementation is modified to ensure non-negativity of `p_star`. This modification
preserves entropy stability based on the analysis in the paper:
- F. J. Hindenlang, G. J. Gassner, D. A. Kopriva (2020)
  Stability of wall boundary condition procedures for discontinuous Galerkin spectral element approximations of the compressible Euler equations
  [arXiv: 1901.04924](https://arxiv.org/abs/1901.04924)
  [DOI: 10.1007/978-3-030-39647-3_1](https://doi.org/10.1007/978-3-030-39647-3_1)

Should be used together with [`TreeMesh`](@ref).

[docstring: flux_shima_etal (src/equations/compressible_euler_1d.jl, line 316)]
signature: @inline function flux_shima_etal(u_ll, u_rr, orientation::Integer,

    flux_shima_etal(u_ll, u_rr, orientation, equations::CompressibleEulerEquations1D)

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

[docstring: flux_kennedy_gruber (src/equations/compressible_euler_1d.jl, line 347)]
signature: @inline function flux_kennedy_gruber(u_ll, u_rr, orientation::Integer,

    flux_kennedy_gruber(u_ll, u_rr, orientation, equations::CompressibleEulerEquations1D)

Kinetic energy preserving two-point flux by
- Kennedy and Gruber (2008)
  Reduced aliasing formulations of the convective terms within the
  Navier-Stokes equations for a compressible fluid
  [DOI: 10.1016/j.jcp.2007.09.020](https://doi.org/10.1016/j.jcp.2007.09.020)

[docstring: flux_chandrashekar (src/equations/compressible_euler_1d.jl, line 379)]
signature: @inline function flux_chandrashekar(u_ll, u_rr, orientation::Integer,

    flux_chandrashekar(u_ll, u_rr, orientation, equations::CompressibleEulerEquations1D)

Entropy conserving two-point flux by
- Chandrashekar (2013)
  Kinetic Energy Preserving and Entropy Stable Finite Volume Schemes
  for Compressible Euler and Navier-Stokes Equations
  [arXiv: 1209.4994](https://arxiv.org/abs/1209.4994)
  [DOI: 10.4208/cicp.170712.010313a](https://doi.org/10.4208/cicp.170712.010313a)

[docstring: flux_ranocha (src/equations/compressible_euler_1d.jl, line 422)]
signature: @inline function flux_ranocha(u_ll, u_rr, orientation::Integer,

    flux_ranocha(u_ll, u_rr, orientation_or_normal_direction, equations::CompressibleEulerEquations1D)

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

[docstring: splitting_steger_warming (src/equations/compressible_euler_1d.jl, line 480)]
signature: @inline function splitting_steger_warming(u, orientation::Integer,

    splitting_steger_warming(u, orientation::Integer,
                             equations::CompressibleEulerEquations1D)
    splitting_steger_warming(u, which::Union{Val{:minus}, Val{:plus}}
                             orientation::Integer,
                             equations::CompressibleEulerEquations1D)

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

[docstring: splitting_vanleer_haenel (src/equations/compressible_euler_1d.jl, line 570)]
signature: @inline function splitting_vanleer_haenel(u, orientation::Integer,

    splitting_vanleer_haenel(u, orientation::Integer,
                             equations::CompressibleEulerEquations1D)
    splitting_vanleer_haenel(u, which::Union{Val{:minus}, Val{:plus}}
                             orientation::Integer,
                             equations::CompressibleEulerEquations1D)

Splitting of the compressible Euler flux from van Leer. This splitting further
contains a reformulation due to Hänel et al. where the energy flux uses the
enthalpy. The pressure splitting is independent from the splitting of the
convective terms. As such there are many pressure splittings suggested across
the literature. We implement the 'p4' variant suggested by Liou and Steffen as
it proved the most robust in practice.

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

[docstring: splitting_coirier_vanleer (src/equations/compressible_euler_1d.jl, line 655)]
signature: @inline function splitting_coirier_vanleer(u, orientation::Integer,

    splitting_coirier_vanleer(u, orientation::Integer,
                              equations::CompressibleEulerEquations1D)
    splitting_coirier_vanleer(u, which::Union{Val{:minus}, Val{:plus}}
                              orientation::Integer,
                              equations::CompressibleEulerEquations1D)

Splitting of the compressible Euler flux from Coirier and van Leer.
The splitting has correction terms in the pressure splitting as well as
the mass and energy flux components. The motivation for these corrections
are to handle flows at the low Mach number limit.

Returns a tuple of the fluxes "minus" (associated with waves going into the
negative axis direction) and "plus" (associated with waves going into the
positive axis direction). If only one of the fluxes is required, use the
function signature with argument `which` set to `Val{:minus}()` or `Val{:plus}()`.

## References

- William Coirier and Bram van Leer (1991)
  Numerical flux formulas for the Euler and Navier-Stokes equations.
  II - Progress in flux-vector splitting
  [DOI: 10.2514/6.1991-1566](https://doi.org/10.2514/6.1991-1566)

[docstring: splitting_lax_friedrichs (src/equations/compressible_euler_1d.jl, line 732)]
signature: @inline function splitting_lax_friedrichs(u, orientation::Integer,

    splitting_lax_friedrichs(u, orientation::Integer,
                             equations::CompressibleEulerEquations1D)
    splitting_lax_friedrichs(u, which::Union{Val{:minus}, Val{:plus}}
                             orientation::Integer,
                             equations::CompressibleEulerEquations1D)

Naive local Lax-Friedrichs style flux splitting of the form `f⁺ = 0.5 (f + λ u)`
and `f⁻ = 0.5 (f - λ u)` with `λ = |v₁| + c`, where `c` is the speed of sound,
similar to a flux splitting one would apply, e.g., to Burgers' equation.

Returns a tuple of the fluxes "minus" (associated with waves going into the
negative axis direction) and "plus" (associated with waves going into the
positive axis direction). If only one of the fluxes is required, use the
function signature with argument `which` set to `Val{:minus}()` or `Val{:plus}()`.

[docstring: flux_hllc (src/equations/compressible_euler_1d.jl, line 905)]
signature: @inline function flux_hllc(u_ll, u_rr, orientation::Integer,

    flux_hllc(u_ll, u_rr, orientation, equations::CompressibleEulerEquations1D)

Computes the HLLC flux (HLL with Contact) for compressible Euler equations developed by E.F. Toro
[Lecture slides](http://www.prague-sum.com/download/2012/Toro_2-HLLC-RiemannSolver.pdf)
Signal speeds: [DOI: 10.1137/S1064827593260140](https://doi.org/10.1137/S1064827593260140)

[docstring: min_max_speed_einfeldt (src/equations/compressible_euler_1d.jl, line 1017)]
signature: @inline function min_max_speed_einfeldt(u_ll, u_rr, orientation::Integer,

    min_max_speed_einfeldt(u_ll, u_rr, orientation, equations::CompressibleEulerEquations1D)

Computes the HLLE (Harten-Lax-van Leer-Einfeldt) flux for the compressible Euler equations.
Special estimates of the signal velocities and linearization of the Riemann problem developed
by Einfeldt to ensure that the internal energy and density remain positive during the computation
of the numerical flux.

Original publication:
- Bernd Einfeldt (1988)
  On Godunov-type methods for gas dynamics.
  [DOI: 10.1137/0725021](https://doi.org/10.1137/0725021)

Compactly summarized:
- Siddhartha Mishra, Ulrik Skre Fjordholm and Rémi Abgrall
  Numerical methods for conservation laws and related equations.
  [Link](https://metaphor.ethz.ch/x/2019/hs/401-4671-00L/literature/mishra_hyperbolic_pdes.pdf)

[docstring: cons2prim (src/equations/compressible_euler_1d.jl, line 1068)]
signature: @inline function cons2prim(u, equations::CompressibleEulerEquations1D)

    cons2prim(u, equations::CompressibleEulerEquations1D)

Convert conservative variables `u = (rho, rho*v1, rho*e_total)` to
primitive variables `(rho, v1, p)`.

[docstring: prim2cons (src/equations/compressible_euler_1d.jl, line 1124)]
signature: @inline function prim2cons(prim, equations::CompressibleEulerEquations1D)

    prim2cons(prim, equations::CompressibleEulerEquations1D)

Convert primitive variables `prim = (rho, v1, p)` to
conservative variables `(rho, rho*v1, rho*e_total)`.

[docstring: apply_jacobian_entropy2cons (src/equations/compressible_euler_1d.jl, line 1142)]
signature: @inline function apply_jacobian_entropy2cons(dw, w,

    apply_jacobian_entropy2cons(dw, w, equations::CompressibleEulerEquations1D)

Calculate the Jacobian for the mapping from entropy variables to conservative
variables at the entropy variable state `w` and apply it to the vector `dw`.

The explicit Jacobian formula can be found in Barth (1999), p. 205.
- Barth (1999)
  Numerical methods for gasdynamic systems on unstructured meshes.
  [DOI: 10.1007/978-3-642-58535-7_5](https://doi.org/10.1007/978-3-642-58535-7_5)

[docstring: pressure (src/equations/compressible_euler_1d.jl, line 1193)]
signature: @inline function pressure(u, equations::CompressibleEulerEquations1D)

    pressure(u, equations::AbstractCompressibleEulerEquations)

Computes the pressure for an ideal equation of state with
isentropic exponent/adiabatic index ``\gamma`` from the conserved variables `u`.
```math
\begin{aligned}
p &= (\gamma - 1) \left( E_\mathrm{tot} - E_\mathrm{kin} \right) \\
  &= (\gamma - 1) \left( \rho e - \frac{1}{2}\rho \Vert v \Vert_2^2 \right)
\end{aligned}
```

[docstring: entropy_thermodynamic (src/equations/compressible_euler_1d.jl, line 1214)]
signature: @inline function entropy_thermodynamic(cons, equations::CompressibleEulerEquations1D)

    entropy_thermodynamic(cons, equations::AbstractCompressibleEulerEquations)

Calculate thermodynamic entropy for a conservative state `cons` as

```math
s = \log(p) - \gamma \log(\rho)
```

[docstring: entropy_math (src/equations/compressible_euler_1d.jl, line 1234)]
signature: @inline function entropy_math(cons, equations::CompressibleEulerEquations1D)

    entropy_math(cons, equations::AbstractCompressibleEulerEquations)

Calculate mathematical entropy for a conservative state `cons` as
```math
S = -\frac{\rho s}{\gamma - 1}
```
where `s` is the thermodynamic entropy calculated by
[`entropy_thermodynamic(cons, equations::AbstractCompressibleEulerEquations)`](@ref).

[docstring: entropy (src/equations/compressible_euler_1d.jl, line 1248)]
signature: @inline function entropy(cons, equations::CompressibleEulerEquations1D)

    entropy(cons, equations::AbstractCompressibleEulerEquations)

Default entropy is the mathematical entropy
[`entropy_math(cons, equations::AbstractCompressibleEulerEquations)`](@ref).

[docstring: energy_internal (src/equations/compressible_euler_1d.jl, line 1266)]
signature: @inline function energy_internal(cons, equations::CompressibleEulerEquations1D)

    energy_internal(cons, equations::AbstractCompressibleEulerEquations)

Calculate internal energy ``e_{\text{internal}}`` for a conservative state `cons` as the difference
of total energy and kinetic energy.

[docstring: entropy_potential (src/equations/compressible_euler_1d.jl, line 1283)]
signature: @inline function entropy_potential(u, orientation::Int,

    entropy_potential(u, orientation_or_normal_direction,
                      equations::AbstractCompressibleEulerEquations)

Calculate the entropy potential, which for the compressible Euler equations is simply
the momentum for the choice of mathematical [`entropy`](@ref) ``S(u) = -\frac{\rho s}{\gamma - 1}``
with thermodynamic entropy ``s = \ln(p) - \gamma \ln(\rho)``.

## References
- Eitan Tadmor (2003)
  Entropy stability theory for difference approximations of nonlinear conservation laws and related time-dependent problems
  [DOI: 10.1017/S0962492902000156](https://doi.org/10.1017/S0962492902000156)
