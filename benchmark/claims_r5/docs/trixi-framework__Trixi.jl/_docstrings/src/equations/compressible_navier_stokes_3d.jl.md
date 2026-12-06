# Docstrings from src/equations/compressible_navier_stokes_3d.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: CompressibleNavierStokesDiffusion3D (src/equations/compressible_navier_stokes_3d.jl, line 91)]
signature: struct CompressibleNavierStokesDiffusion3D{GradientVariables, RealT <: Real, Mu,

    CompressibleNavierStokesDiffusion3D(equations; mu, Prandtl, R=1,
                                        gradient_variables=GradientVariablesPrimitive())

Contains the diffusion (i.e. parabolic) terms applied
to mass, momenta, and total energy together with the advective terms from
the [`CompressibleEulerEquations3D`](@ref).

- `equations`: instance of the [`CompressibleEulerEquations3D`](@ref)
- `mu`: dynamic viscosity,
- `Prandtl`: Prandtl number,
- `R`: specific gas constant (defaults to 1),
- `gradient_variables`: which variables the gradients are taken with respect to.
                        Defaults to [`GradientVariablesPrimitive()`](@ref).
                        For an entropy stable formulation, use [`GradientVariablesEntropy()`](@ref).

Fluid properties such as the specific gas constant ``R`` and the dynamic viscosity
``\mu`` can be provided in any consistent unit system, e.g.,
[``R``] = J kg⁻¹ K⁻¹ and [``\mu``] = kg m⁻¹ s⁻¹.
The viscosity ``\mu`` may be a constant or a function of the current state, e.g.,
depending on temperature (Sutherland's law): ``\mu = \mu(T)``.
In the latter case, the function `mu` needs to have the signature `mu(u, equations)`.
Note that `u` is assumed to be the "transformed" variables according to [`gradient_variable_transformation`](@ref).

The particular form of the compressible Navier-Stokes implemented is
```math
\frac{\partial}{\partial t}
\begin{pmatrix}
\rho \\ \rho \mathbf{v} \\ \rho e_{\text{total}}
\end{pmatrix}
+
\nabla \cdot
\begin{pmatrix}
 \rho \mathbf{v} \\ \rho \mathbf{v}\mathbf{v}^T + p \underline{I} \\ (\rho e_{\text{total}} + p) \mathbf{v}
\end{pmatrix}
=
\nabla \cdot
\begin{pmatrix}
0 \\ \underline{\tau} \\ \underline{\tau}\mathbf{v} - \mathbf{q}
\end{pmatrix}
```
where the system is closed with the ideal gas assumption giving
```math
p = (\gamma - 1) \left( \rho e_{\text{total}} - \frac{1}{2} \rho (v_1^2+v_2^2+v_3^2) \right)
```
as the pressure. The value of the adiabatic constant `gamma` is taken from the [`CompressibleEulerEquations3D`](@ref).
The terms on the right hand side of the system above
are built from the viscous stress tensor
```math
\underline{\tau} = \mu \left(\nabla\mathbf{v} + \left(\nabla\mathbf{v}\right)^T\right) - \frac{2}{3} \mu \left(\nabla\cdot\mathbf{v}\right)\underline{I}
```
where ``\underline{I}`` is the ``3\times 3`` identity matrix and the heat flux is
```math
\mathbf{q} = -\kappa\nabla\left(T\right),\quad T = \frac{p}{R\rho}
```
where ``T`` is the temperature and ``\kappa`` is the thermal conductivity for Fourier's law.
Under the assumption that the gas has a constant Prandtl number,
the thermal conductivity is
```math
\kappa = \frac{\gamma \mu R}{(\gamma - 1)\textrm{Pr}}.
```
From this combination of temperature ``T`` and thermal conductivity ``\kappa`` we see
that the gas constant `R` cancels and the heat flux becomes
```math
\mathbf{q} = -\kappa\nabla\left(T\right) = -\frac{\gamma \mu}{(\gamma - 1)\textrm{Pr}}\nabla\left(\frac{p}{\rho}\right).
```
However, the [`flux`](@ref) function uses the first of these expressions,
i.e., both the thermal conductivity ``\kappa`` and the temperature ``T`` include ``R``.

In three spatial dimensions we require gradients for four quantities, e.g.,
primitive quantities
```math
\nabla v_1,\, \nabla v_2,\, \nabla v_3,\, \nabla T
```
or the entropy variables
```math
\nabla w_2,\, \nabla w_3,\, \nabla w_4\, \nabla w_5
```
where
```math
w_2 = \frac{\rho v_1}{p},\, w_3 = \frac{\rho v_2}{p},\, w_4 = \frac{\rho v_3}{p},\, w_5 = -\frac{\rho}{p}
```

[docstring: gradient_variable_transformation (src/equations/compressible_navier_stokes_3d.jl, line 169)]
signature: function gradient_variable_transformation(::CompressibleNavierStokesDiffusion3D{GradientVariablesPrimitive})

    gradient_variable_transformation(equations::CompressibleNavierStokesDiffusion3D{GradientVariablesPrimitive})

Returns [`cons2prim_temperature`](@ref).

[docstring: gradient_variable_transformation (src/equations/compressible_navier_stokes_3d.jl, line 178)]
signature: function gradient_variable_transformation(::CompressibleNavierStokesDiffusion3D{GradientVariablesEntropy})

    gradient_variable_transformation(equations::CompressibleNavierStokesDiffusion3D{GradientVariablesEntropy})

Returns [`cons2entropy`](@ref).

[docstring: max_diffusivity (src/equations/compressible_navier_stokes_3d.jl, line 299)]
signature: @inline function max_diffusivity(u,

    max_diffusivity(u, equations_parabolic::CompressibleNavierStokesDiffusion3D)

# Returns
- `mu / u[1] * equations_parabolic.max_visc_cond` for the conservative variables `u`,
where `mu` is the [`dynamic_viscosity`](@ref) evaluated for the transformed variables
(see [`gradient_variable_transformation`](@ref)),
and `max_visc_cond = max(4/3, gamma_over_Pr)` is computed in the constructor.

For the diffusive estimate we use the eigenvalues of the diffusivity matrix,
as suggested in Section 3.5 of
- Krais et al. (2021)
  FLEXI: A high order discontinuous Galerkin framework for hyperbolic–parabolic conservation laws
  [arXiv: 1910.02858](https://arxiv.org/abs/1910.02858)
  [DOI: 10.1016/j.camwa.2020.05.004](https://doi.org/10.1016/j.camwa.2020.05.004)

For details on the derivation of eigenvalues of the diffusivity matrix
for the compressible Navier-Stokes equations see for instance
- Richard P. Dwight (2006)
  Efficiency improvements of RANS-based analysis and optimization using implicit and adjoint methods on unstructured grids
  PhD Thesis, University of Manchester
  https://elib.dlr.de/50794/1/rdwight-PhDThesis-ImplicitAndAdjoint.pdf
  See especially equations (2.79), (3.24), and (3.25) from Chapter 3.2.3

The eigenvalues of the diffusivity matrix in 3D are
``-\frac{\mu}{\rho} \{0, 4/3, 1, 1, \gamma/Pr\}``
and thus the largest absolute eigenvalue is
``\frac{\mu}{\rho} \max(4/3, \gamma/Pr)``.

[docstring: cons2prim_temperature (src/equations/compressible_navier_stokes_3d.jl, line 318)]
signature: @inline function cons2prim_temperature(u,

    cons2prim_temperature(u, equations::CompressibleNavierStokesDiffusion3D)

Convert conservative variables `u` to primitive variables `(rho, v1, v2, v3, T)`.
In contrast to [`cons2prim`](@ref), this function returns temperature as the last variable instead of pressure.

!!! warning "Experimental code"
    This function is experimental and may change in any future release.

[docstring: cons2entropy (src/equations/compressible_navier_stokes_3d.jl, line 340)]
signature: function cons2entropy(u, equations::CompressibleNavierStokesDiffusion3D)

    cons2entropy(u, equations::CompressibleNavierStokesDiffusion3D)

Forwards to [`cons2entropy(u, equations::CompressibleEulerEquations3D)`](@ref), i.e.,
the variable transformation is the same for the hyperbolic and parabolic terms.

[docstring: entropy2velocity_temperature (src/equations/compressible_navier_stokes_3d.jl, line 359)]
signature: @inline function entropy2velocity_temperature(w,

    entropy2velocity_temperature(w, equations::AbstractCompressibleNavierStokesDiffusion{3, 5})

This directly converts entropy variables `w` to velocity and temperature, which are computed
from the entropy variables via
``T = -1/(w_5 R)``, ``v_1 = -w_2/w_5``, ``v_2 = -w_3/w_5``, and ``v_3 = -w_4/w_5``, where ``w_5 = -\\rho/p`` following

- Hughes, Franca, Mallet (1986)
  A new finite element formulation for CFD
  [DOI: 10.1016/0045-7825(86)90127-1](https://doi.org/10.1016/0045-7825(86)90127-1)

[docstring: convert_transformed_to_velocity_temperature (src/equations/compressible_navier_stokes_3d.jl, line 378)]
signature: @inline function convert_transformed_to_velocity_temperature(u_transformed,

    convert_transformed_to_velocity_temperature(u_transformed, equations::CompressibleNavierStokesDiffusion3D)

Convert transformed gradient variables from [`gradient_variable_transformation`](@ref) to `(v_1, v_2, v_3, T)`. For
[`CompressibleNavierStokesDiffusion3D`](@ref), gradients are always converted to gradients of primitive variables,
so the parabolic fluxes only require velocity and temperature to evaluate.

[docstring: cons2prim (src/equations/compressible_navier_stokes_3d.jl, line 419)]
signature: @inline function cons2prim(u, equations::CompressibleNavierStokesDiffusion3D)

    cons2prim(u, equations::CompressibleNavierStokesDiffusion3D)

Forwards to [`cons2prim(u, equations::CompressibleEulerEquations3D)`](@ref)
to convert conservative variables to primitive variables.

[docstring: prim2cons (src/equations/compressible_navier_stokes_3d.jl, line 428)]
signature: @inline function prim2cons(u, equations::CompressibleNavierStokesDiffusion3D)

    prim2cons(u, equations::CompressibleNavierStokesDiffusion3D)

Forwards to [`prim2cons(u, equations::CompressibleEulerEquations3D)`](@ref)
to convert primitive variables to conservative variables.

[docstring: temperature (src/equations/compressible_navier_stokes_3d.jl, line 440)]
signature: @inline function temperature(u, equations::CompressibleNavierStokesDiffusion3D)

    temperature(u, equations::CompressibleNavierStokesDiffusion3D)

Compute the temperature from the conservative variables `u`.
```math
T = \\frac{p}{R \\rho}
```

[docstring: enstrophy (src/equations/compressible_navier_stokes_3d.jl, line 468)]
signature: @inline function enstrophy(u, gradients, equations::CompressibleNavierStokesDiffusion3D)

    enstrophy(u, gradients, equations::CompressibleNavierStokesDiffusion3D)

Computes the (node-wise) enstrophy, defined as
```math
    \mathcal{E} = \frac{1}{2} \rho \boldsymbol{\omega} \cdot \boldsymbol{\omega}
```
where ``\boldsymbol{\omega} = \nabla \times \boldsymbol{v}`` is the [`vorticity`](@ref).
In 3D, ``\boldsymbol{\omega}`` is a full three-component vector.

[docstring: vorticity (src/equations/compressible_navier_stokes_3d.jl, line 488)]
signature: @inline function vorticity(u, gradients, equations::CompressibleNavierStokesDiffusion3D)

    vorticity(u, gradients, equations::CompressibleNavierStokesDiffusion3D)

Computes the (node-wise) vorticity, defined in 3D as
```math
    \boldsymbol{\omega} = \nabla \times \boldsymbol{v} =
    \begin{pmatrix}
        \frac{\partial v_3}{\partial y} - \frac{\partial v_2}{\partial z} \\
        \frac{\partial v_1}{\partial z} - \frac{\partial v_3}{\partial x} \\
        \frac{\partial v_2}{\partial x} - \frac{\partial v_1}{\partial y}
    \end{pmatrix}
```
