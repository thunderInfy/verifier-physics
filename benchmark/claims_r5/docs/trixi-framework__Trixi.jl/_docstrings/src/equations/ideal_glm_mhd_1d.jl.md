# Docstrings from src/equations/ideal_glm_mhd_1d.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: IdealGlmMhdEquations1D (src/equations/ideal_glm_mhd_1d.jl, line 40)]
signature: struct IdealGlmMhdEquations1D{RealT <: Real} <: AbstractIdealGlmMhdEquations{1, 8}

    IdealGlmMhdEquations1D(gamma)

The ideal compressible GLM-MHD equations
```math
\frac{\partial}{\partial t}
\begin{pmatrix}
\rho \\ \rho v_1 \\ \rho v_2 \\ \rho v_3 \\ \rho e_{\text{total}} \\ B_1 \\ B_2 \\ B_3
\end{pmatrix}
+
\frac{\partial}{\partial x}
\begin{pmatrix}
\rho v_1 \\ \rho v_1^2 + p + \frac{1}{2} \Vert \mathbf{B} \Vert_2 ^2 - B_1^2 \\ \rho v_1 v_2 - B_1 B_2 \\ \rho v_1 v_3 - B_1 B_3
\\ (\frac{1}{2} \rho \Vert \mathbf{v} \Vert_2 ^2 + \frac{\gamma p}{\gamma - 1} + \Vert \mathbf{B} \Vert_2 ^2) v_1 - B_1 (\mathbf{v} \cdot \mathbf{B})
\\ 0 \\ v_1 B_2 - v_2 B_1 \\ v_1 B_3 - v_3 B_1
\end{pmatrix}
=
\begin{pmatrix}
0 \\ 0 \\ 0 \\ 0 \\ 0 \\ 0 \\ 0 \\ 0
\end{pmatrix}
```
for an ideal gas in one space dimension.
Here, ``\mathbf{v}`` is the velocity, ``\mathbf{B}`` the magnetic field, ``e_{\text{total}}`` the specific total energy, and
```math
p = (\gamma - 1) \left( \rho e_{\text{total}} - \frac{1}{2} \rho \Vert \mathbf{v} \Vert_2 ^2 - \frac{1}{2} \Vert \mathbf{B} \Vert_2 ^2 \right)
```
the pressure and ``\gamma`` the heat capacity ratio.

!!! note
    There is no divergence cleaning variable `psi` because the divergence-free constraint
    is satisfied trivially in one spatial dimension.

[docstring: initial_condition_constant (src/equations/ideal_glm_mhd_1d.jl, line 75)]
signature: function initial_condition_constant(x, t, equations::IdealGlmMhdEquations1D)

    initial_condition_constant(x, t, equations::IdealGlmMhdEquations1D)

A constant initial condition to test free-stream preservation.

[docstring: initial_condition_convergence_test (src/equations/ideal_glm_mhd_1d.jl, line 98)]
signature: function initial_condition_convergence_test(x, t, equations::IdealGlmMhdEquations1D)

    initial_condition_convergence_test(x, t, equations::IdealGlmMhdEquations1D)

An Alfvén wave as smooth initial condition used for convergence tests.
See for reference section 4.2 in
- Dominik Derigs, Andrew R. Winters, Gregor J. Gassner, and Stefanie Walch (2016)
  A novel high-order, entropy stable, 3D AMR MHD solver with guaranteed positive pressure
  [arXiv: 1605.03572](https://arxiv.org/abs/1605.03572)
  [DOI: 10.1016/j.jcp.2016.04.048](https://doi.org/10.1016/j.jcp.2016.04.048)

[docstring: initial_condition_weak_blast_wave (src/equations/ideal_glm_mhd_1d.jl, line 125)]
signature: function initial_condition_weak_blast_wave(x, t, equations::IdealGlmMhdEquations1D)

    initial_condition_weak_blast_wave(x, t, equations::IdealGlmMhdEquations1D)

A weak blast wave adapted from
- Sebastian Hennemann, Andrés M. Rueda-Ramírez, Florian J. Hindenlang,
  Gregor J. Gassner (2021)
  A provably entropy stable subcell shock capturing approach for high order split form DG
  for the compressible Euler equations
  [arXiv: 2008.12044](https://arxiv.org/abs/2008.12044)
  [DOI: 10.1016/j.jcp.2020.109935](https://doi.org/10.1016/j.jcp.2020.109935)

[docstring: flux_derigs_etal (src/equations/ideal_glm_mhd_1d.jl, line 178)]
signature: @inline function flux_derigs_etal(u_ll, u_rr, orientation::Integer,

    flux_derigs_etal(u_ll, u_rr, orientation, equations::IdealGlmMhdEquations1D)

Entropy conserving two-point flux by
- Derigs et al. (2018)
  Ideal GLM-MHD: About the entropy consistent nine-wave magnetic field
  divergence diminishing ideal magnetohydrodynamics equations
  [arXiv: 1711.06269](https://arxiv.org/abs/1711.06269)
  [DOI: 10.1016/j.jcp.2018.03.002](https://doi.org/10.1016/j.jcp.2018.03.002)

[docstring: flux_hindenlang_gassner (src/equations/ideal_glm_mhd_1d.jl, line 260)]
signature: @inline function flux_hindenlang_gassner(u_ll, u_rr, orientation::Integer,

    flux_hindenlang_gassner(u_ll, u_rr, orientation_or_normal_direction,
                            equations::IdealGlmMhdEquations1D)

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

[docstring: flux_hllc (src/equations/ideal_glm_mhd_1d.jl, line 311)]
signature: @inline function flux_hllc(u_ll, u_rr, orientation::Integer,

    flux_hllc(u_ll, u_rr, orientation, equations::IdealGlmMhdEquations1D)

- Li (2005)
An HLLC Riemann solver for magneto-hydrodynamics
[DOI: 10.1016/j.jcp.2004.08.020](https://doi.org/10.1016/j.jcp.2004.08.020).

[docstring: min_max_speed_einfeldt (src/equations/ideal_glm_mhd_1d.jl, line 530)]
signature: @inline function min_max_speed_einfeldt(u_ll, u_rr, orientation::Integer,

    min_max_speed_einfeldt(u_ll, u_rr, orientation::Integer, equations::IdealGlmMhdEquations1D)

Calculate minimum and maximum wave speeds for HLL-type fluxes as in
- Li (2005)
  An HLLC Riemann solver for magneto-hydrodynamics
  [DOI: 10.1016/j.jcp.2004.08.020](https://doi.org/10.1016/j.jcp.2004.08.020).

[docstring: pressure (src/equations/ideal_glm_mhd_1d.jl, line 642)]
signature: @inline function pressure(u, equations::IdealGlmMhdEquations1D)

    pressure(u, equations::IdealGlmMhdEquations1D)

Computes the pressure for an ideal equation of state with
isentropic exponent/adiabatic index ``\gamma`` from the conserved variables `u`.
```math
\begin{aligned}
p &= (\gamma - 1) \left( \rho e_{\text{total}} - \rho e_{\text{kinetic}} - \rho e_{\text{magnetic}} \right) \\
  &= (\gamma - 1) \left( \rho e - \frac{1}{2}
  \left[\rho \Vert v \Vert_2^2  + \Vert B \Vert_2^2 \right] \right)
\end{aligned}
```

[docstring: calc_fast_wavespeed_roe (src/equations/ideal_glm_mhd_1d.jl, line 690)]
signature: @inline function calc_fast_wavespeed_roe(u_ll, u_rr, direction,

    calc_fast_wavespeed_roe(u_ll, u_rr, direction, equations::IdealGlmMhdEquations1D)

Compute the fast magnetoacoustic wave speed using Roe averages
as given by
- Cargo and Gallice (1997)
  Roe Matrices for Ideal MHD and Systematic Construction
  of Roe Matrices for Systems of Conservation Laws
  [DOI: 10.1006/jcph.1997.5773](https://doi.org/10.1006/jcph.1997.5773)

[docstring: entropy_thermodynamic (src/equations/ideal_glm_mhd_1d.jl, line 762)]
signature: @inline function entropy_thermodynamic(cons, equations::IdealGlmMhdEquations1D)

    entropy_thermodynamic(cons, equations::AbstractIdealGlmMhdEquations)

Calculate thermodynamic entropy for a conservative state `cons` as

```math
s = \log(p) - \gamma \log(\rho)
```

[docstring: entropy_math (src/equations/ideal_glm_mhd_1d.jl, line 785)]
signature: @inline function entropy_math(cons, equations::IdealGlmMhdEquations1D)

    entropy_math(cons, equations::AbstractIdealGlmMhdEquations)

Calculate mathematical entropy for a conservative state `cons` as
```math
S = -\frac{\rho s}{\gamma - 1}
```
where `s` is the thermodynamic entropy calculated by
[`entropy_thermodynamic(cons, equations::AbstractIdealGlmMhdEquations)`](@ref).

[docstring: entropy (src/equations/ideal_glm_mhd_1d.jl, line 797)]
signature: @inline entropy(cons, equations::IdealGlmMhdEquations1D)

    entropy(cons, equations::AbstractIdealGlmMhdEquations)

Default entropy is the mathematical entropy
[`entropy_math(cons, equations::AbstractIdealGlmMhdEquations)`](@ref).

[docstring: energy_internal (src/equations/ideal_glm_mhd_1d.jl, line 819)]
signature: @inline function energy_internal(cons, equations::IdealGlmMhdEquations1D)

    energy_internal(cons, equations::AbstractIdealGlmMhdEquations)

Calculate internal energy for a conservative state `cons` as the difference
between total energy and kinetic + magnetic energies.
