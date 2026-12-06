# Docstrings from src/equations/ideal_glm_mhd_3d.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: IdealGlmMhdEquations3D (src/equations/ideal_glm_mhd_3d.jl, line 49)]
signature: struct IdealGlmMhdEquations3D{RealT <: Real} <:

    IdealGlmMhdEquations3D(gamma)

The ideal compressible GLM-MHD equations
```math
\frac{\partial}{\partial t}
\begin{pmatrix}
\rho \\ \rho \mathbf{v} \\ \rho e_{\text{total}} \\ \mathbf{B} \\ \psi
\end{pmatrix}
+
\nabla \cdot
\begin{pmatrix}
\rho \mathbf{v} \\ \rho (\mathbf{v} \otimes \mathbf{v}) + (p + \frac{1}{2} \Vert \mathbf{B} \Vert_2 ^2) \underline{I} - \mathbf{B} \otimes \mathbf{B} \\
\mathbf{v} (\frac{1}{2} \rho \Vert \mathbf{v} \Vert_2 ^2 + \frac{\gamma p}{\gamma - 1} + \Vert \mathbf{B} \Vert_2 ^2) - \mathbf{B} (\mathbf{v} \cdot \mathbf{B}) + c_h \psi \mathbf{B} \\
\mathbf{v} \otimes \mathbf{B} - \mathbf{B} \otimes \mathbf{v} + c_h \psi \underline{I} \\
c_h \mathbf{B}
\end{pmatrix}
+
(\nabla \cdot \mathbf{B})
\begin{pmatrix}
0 \\ \mathbf{B} \\ \mathbf{v} \cdot \mathbf{B} \\ \mathbf{v} \\ 0
\end{pmatrix}
+
(\nabla \psi) \cdot
\begin{pmatrix}
\mathbf{0} \\ 0 \\ \mathbf{v} \cdot \psi \\ 0 \\ \mathbf{v}
\end{pmatrix}
=
\begin{pmatrix}
0 \\ \mathbf{0} \\ 0 \\ \mathbf{0} \\ 0
\end{pmatrix}
```
for an ideal gas in three space dimensions.
Here, ``\mathbf{v}`` is the velocity, ``\mathbf{B}`` the magnetic field, ``c_h`` the hyperbolic divergence cleaning speed,
``\psi`` the generalized Lagrangian Multiplier (GLM),
``e_{\text{total}}`` the specific total energy, and
```math
p = (\gamma - 1) \left( \rho e_{\text{total}} - \frac{1}{2} \rho \Vert \mathbf{v} \Vert_2 ^2 - \frac{1}{2} \Vert \mathbf{B} \Vert_2 ^2 - \frac{1}{2} \psi^2 \right)
```
the pressure, ``\gamma`` the total heat capacity ratio and ``\underline{I}`` the ``3\times 3`` identity matrix.

[docstring: initial_condition_constant (src/equations/ideal_glm_mhd_3d.jl, line 101)]
signature: function initial_condition_constant(x, t, equations::IdealGlmMhdEquations3D)

    initial_condition_constant(x, t, equations::IdealGlmMhdEquations3D)

A constant initial condition to test free-stream preservation.

[docstring: initial_condition_convergence_test (src/equations/ideal_glm_mhd_3d.jl, line 124)]
signature: function initial_condition_convergence_test(x, t, equations::IdealGlmMhdEquations3D)

    initial_condition_convergence_test(x, t, equations::IdealGlmMhdEquations3D)

An Alfvén wave as smooth initial condition used for convergence tests.
See for reference section 5.1 in
 - Christoph Altmann (2012)
   Explicit Discontinuous Galerkin Methods for Magnetohydrodynamics
   [DOI: 10.18419/opus-3895](https://doi.org/10.18419/opus-3895)

[docstring: initial_condition_weak_blast_wave (src/equations/ideal_glm_mhd_3d.jl, line 163)]
signature: function initial_condition_weak_blast_wave(x, t, equations::IdealGlmMhdEquations3D)

    initial_condition_weak_blast_wave(x, t, equations::IdealGlmMhdEquations3D)

A weak blast wave adapted from
- Sebastian Hennemann, Andrés M. Rueda-Ramírez, Florian J. Hindenlang,
  Gregor J. Gassner (2021)
  A provably entropy stable subcell shock capturing approach for high order split form DG
  for the compressible Euler equations
  [arXiv: 2008.12044](https://arxiv.org/abs/2008.12044)
  [DOI: 10.1016/j.jcp.2020.109935](https://doi.org/10.1016/j.jcp.2020.109935)

[docstring: flux_nonconservative_powell (src/equations/ideal_glm_mhd_3d.jl, line 299)]
signature: @inline function flux_nonconservative_powell(u_ll, u_rr, orientation::Integer,

    flux_nonconservative_powell(u_ll, u_rr, orientation::Integer,
                                equations::IdealGlmMhdEquations3D)
    flux_nonconservative_powell(u_ll, u_rr,
                                normal_direction::AbstractVector,
                                equations::IdealGlmMhdEquations3D)

Non-symmetric two-point flux discretizing the nonconservative (source) term of
Powell and the Galilean nonconservative term associated with the GLM multiplier
of the [`IdealGlmMhdEquations3D`](@ref).

On curvilinear meshes, the implementation differs from the reference since we use the averaged
normal direction for the metrics dealiasing.

## References
- Marvin Bohm, Andrew R.Winters, Gregor J. Gassner, Dominik Derigs,
  Florian Hindenlang, Joachim Saur
  An entropy stable nodal discontinuous Galerkin method for the resistive MHD
  equations. Part I: Theory and numerical verification
  [arXiv: 1802.07341](https://arxiv.org/abs/1802.07341)
  [DOI: 10.1016/j.jcp.2018.06.027](https://doi.org/10.1016/j.jcp.2018.06.027)

[docstring: FluxNonConservativePowellLocalSymmetric (src/equations/ideal_glm_mhd_3d.jl, line 406)]
signature: @inline function (noncons_flux::FluxNonConservativePowellLocalSymmetric)(u_ll, u_rr,

    flux_nonconservative_powell_local_symmetric(u_ll, u_rr,
                                                normal_direction::AbstractVector,
                                                equations::IdealGlmMhdEquations3D)

Non-symmetric two-point flux discretizing the nonconservative (source) term of
Powell and the Galilean nonconservative term associated with the GLM multiplier
of the [`IdealGlmMhdEquations3D`](@ref).

This implementation uses a non-conservative term that can be written as the product
of local and symmetric parts. It is equivalent to the non-conservative flux of Bohm
et al. [`flux_nonconservative_powell`](@ref) for conforming meshes but it yields different
results on non-conforming meshes(!). On curvilinear meshes this formulation applies the
local normal direction compared to the averaged one used in [`flux_nonconservative_powell`](@ref).

The two other flux functions with the same name return either the local
or symmetric portion of the non-conservative flux based on the type of the
nonconservative_type argument, employing multiple dispatch. They are used to
compute the subcell fluxes in dg_3d_subcell_limiters.jl.

## References
- Rueda-Ramírez, Gassner (2024). A Flux-Differencing Formula for Split-Form Summation By Parts
  Discretizations of Non-Conservative Systems.
  [arXiv: 2211.14009](https://arxiv.org/abs/2211.14009)
  [DOI: 10.1016/j.jcp.2023.112607](https://doi.org/10.1016/j.jcp.2023.112607)

[docstring: FluxNonConservativePowellLocalSymmetric (src/equations/ideal_glm_mhd_3d.jl, line 459)]
signature: @inline function (noncons_flux::FluxNonConservativePowellLocalSymmetric)(u_ll,

    flux_nonconservative_powell_local_symmetric(u_ll, normal_direction_ll::AbstractVector,
                                                equations::IdealGlmMhdEquations3D,
                                                nonconservative_type::NonConservativeLocal,
                                                nonconservative_term::Integer)

Local part of the Powell and GLM non-conservative terms. Needed for the calculation of
the non-conservative staggered "fluxes" for subcell limiting. See, e.g.,
- Rueda-Ramírez, Gassner (2024). A Flux-Differencing Formula for Split-Form Summation By Parts
  Discretizations of Non-Conservative Systems.
  [arXiv: 2211.14009](https://arxiv.org/abs/2211.14009)
  [DOI: 10.1016/j.jcp.2023.112607](https://doi.org/10.1016/j.jcp.2023.112607)

This function is used to compute the subcell fluxes in dg_3d_subcell_limiters.jl.

[docstring: FluxNonConservativePowellLocalSymmetric (src/equations/ideal_glm_mhd_3d.jl, line 518)]
signature: @inline function (noncons_flux::FluxNonConservativePowellLocalSymmetric)(u_ll, u_rr,

    flux_nonconservative_powell_local_symmetric(u_ll, normal_direction_avg::AbstractVector,
                                                equations::IdealGlmMhdEquations3D,
                                                nonconservative_type::NonConservativeSymmetric,
                                                nonconservative_term::Integer)

Symmetric part of the Powell and GLM non-conservative terms. Needed for the calculation of
the non-conservative staggered "fluxes" for subcell limiting. See, e.g.,
- Rueda-Ramírez, Gassner (2024). A Flux-Differencing Formula for Split-Form Summation By Parts
  Discretizations of Non-Conservative Systems.
  [arXiv: 2211.14009](https://arxiv.org/abs/2211.14009)
  [DOI: 10.1016/j.jcp.2023.112607](https://doi.org/10.1016/j.jcp.2023.112607)

This function is used to compute the subcell fluxes in dg_3d_subcell_limiters.jl.

[docstring: flux_derigs_etal (src/equations/ideal_glm_mhd_3d.jl, line 571)]
signature: @inline function flux_derigs_etal(u_ll, u_rr, orientation::Integer,

    flux_derigs_etal(u_ll, u_rr, orientation, equations::IdealGlmMhdEquations3D)

Entropy conserving two-point flux by
- Derigs et al. (2018)
  Ideal GLM-MHD: About the entropy consistent nine-wave magnetic field
  divergence diminishing ideal magnetohydrodynamics equations
  [arXiv: 1711.06269](https://arxiv.org/abs/1711.06269)
  [DOI: 10.1016/j.jcp.2018.03.002](https://doi.org/10.1016/j.jcp.2018.03.002)

[docstring: flux_hindenlang_gassner (src/equations/ideal_glm_mhd_3d.jl, line 685)]
signature: @inline function flux_hindenlang_gassner(u_ll, u_rr, orientation::Integer,

    flux_hindenlang_gassner(u_ll, u_rr, orientation_or_normal_direction,
                            equations::IdealGlmMhdEquations3D)

Entropy conserving and kinetic energy preserving two-point flux of
Hindenlang and Gassner (2019), extending [`flux_ranocha`](@ref) to the MHD equations.

## References
- Florian Hindenlang, Gregor Gassner (2019)
  A new entropy conservative two-point flux for ideal MHD equations derived from
  first principles.
  Presented at HONOM 2019: European workshop on high order numerical methods
  for evolutionary PDEs, theory and applications
- Hendrik Ranocha (2018)
  Generalised Summation-by-Parts Operators and Entropy Stability of Numerical Methods
  for Hyperbolic Balance Laws
  [PhD thesis, TU Braunschweig](https://cuvillier.de/en/shop/publications/7743)
- Hendrik Ranocha (2020)
  Entropy Conserving and Kinetic Energy Preserving Numerical Methods for
  the Euler Equations Using Summation-by-Parts Operators
  [Proceedings of ICOSAHOM 2018](https://doi.org/10.1007/978-3-030-39647-3_42)

[docstring: min_max_speed_einfeldt (src/equations/ideal_glm_mhd_3d.jl, line 1099)]
signature: @inline function min_max_speed_einfeldt(u_ll, u_rr, orientation::Integer,

    min_max_speed_einfeldt(u_ll, u_rr, orientation_or_normal_direction, equations::IdealGlmMhdEquations3D)

Calculate minimum and maximum wave speeds for HLL-type fluxes as in
- Li (2005)
  An HLLC Riemann solver for magneto-hydrodynamics
  [DOI: 10.1016/j.jcp.2004.08.020](https://doi.org/10.1016/j.jcp.2004.08.020)

[docstring: pressure (src/equations/ideal_glm_mhd_3d.jl, line 1323)]
signature: @inline function pressure(u, equations::IdealGlmMhdEquations3D)

    pressure(u, equations::IdealGlmMhdEquations3D)

Computes the pressure for an ideal equation of state with
isentropic exponent/adiabatic index ``\gamma`` from the conserved variables `u`.
```math
\begin{aligned}
p &= (\gamma - 1) \left( \rho e_{\text{total}} - \rho e_{\text{kinetic}} - \rho e_{\text{magnetic}} - \frac{1}{2} \psi^2 \right) \\
  &= (\gamma - 1) \left( \rho e - \frac{1}{2}
  \left[\rho \Vert v \Vert_2^2  + \Vert B \Vert_2^2 + \psi^2 \right] \right)
\end{aligned}
```

[docstring: calc_fast_wavespeed_roe (src/equations/ideal_glm_mhd_3d.jl, line 1420)]
signature: @inline function calc_fast_wavespeed_roe(u_ll, u_rr, orientation::Integer,

    calc_fast_wavespeed_roe(u_ll, u_rr, orientation_or_normal_direction, equations::IdealGlmMhdEquations3D)

Compute the fast magnetoacoustic wave speed using Roe averages as given by
- Cargo and Gallice (1997)
  Roe Matrices for Ideal MHD and Systematic Construction
  of Roe Matrices for Systems of Conservation Laws
  [DOI: 10.1006/jcph.1997.5773](https://doi.org/10.1006/jcph.1997.5773)
