# Docstrings from src/equations/compressible_navier_stokes_2d.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: CompressibleNavierStokesDiffusion2D (src/equations/compressible_navier_stokes_2d.jl, line 91)]
signature: struct CompressibleNavierStokesDiffusion2D{GradientVariables, RealT <: Real, Mu,

    CompressibleNavierStokesDiffusion2D(equations; mu, Prandtl, R=1,
                                        gradient_variables=GradientVariablesPrimitive())

Contains the diffusion (i.e. parabolic) terms applied
to mass, momenta, and total energy together with the advective terms from
the [`CompressibleEulerEquations2D`](@ref).

- `equations`: instance of the [`CompressibleEulerEquations2D`](@ref)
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
p = (\gamma - 1) \left( \rho e_{\text{total}} - \frac{1}{2} \rho (v_1^2+v_2^2) \right)
```
as the pressure. The value of the adiabatic constant `gamma` is taken from the [`CompressibleEulerEquations2D`](@ref).
The terms on the right hand side of the system above
are built from the viscous stress tensor
```math
\underline{\tau} = \mu \left(\nabla\mathbf{v} + \left(\nabla\mathbf{v}\right)^T\right) - \frac{2}{3} \mu \left(\nabla\cdot\mathbf{v}\right)\underline{I}
```
where ``\underline{I}`` is the ``2\times 2`` identity matrix and the heat flux is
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

In two spatial dimensions we require gradients for three quantities, e.g.,
primitive quantities
```math
\nabla v_1,\, \nabla v_2,\, \nabla T
```
or the entropy variables
```math
\nabla w_2,\, \nabla w_3,\, \nabla w_4
```
where
```math
w_2 = \frac{\rho v_1}{p},\, w_3 = \frac{\rho v_2}{p},\, w_4 = -\frac{\rho}{p}
```

[docstring: gradient_variable_transformation (src/equations/compressible_navier_stokes_2d.jl, line 169)]
signature: function gradient_variable_transformation(::CompressibleNavierStokesDiffusion2D{GradientVariablesPrimitive})

    gradient_variable_transformation(equations::CompressibleNavierStokesDiffusion2D{GradientVariablesPrimitive})

Returns [`cons2prim_temperature`](@ref).

[docstring: gradient_variable_transformation (src/equations/compressible_navier_stokes_2d.jl, line 178)]
signature: function gradient_variable_transformation(::CompressibleNavierStokesDiffusion2D{GradientVariablesEntropy})

    gradient_variable_transformation(equations::CompressibleNavierStokesDiffusion2D{GradientVariablesEntropy})

Returns [`cons2entropy`](@ref).

[docstring: max_diffusivity (src/equations/compressible_navier_stokes_2d.jl, line 274)]
signature: @inline function max_diffusivity(u,

    max_diffusivity(u, equations_parabolic::CompressibleNavierStokesDiffusion2D)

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

The eigenvalues of the diffusivity matrix in 2D are
``-\frac{\mu}{\rho} \{0, 4/3, 1, \gamma/Pr\}``
and thus the largest absolute eigenvalue is
``\frac{\mu}{\rho} \max(4/3, \gamma/Pr)``.

[docstring: cons2prim_temperature (src/equations/compressible_navier_stokes_2d.jl, line 294)]
signature: @inline function cons2prim_temperature(u,

    cons2prim_temperature(u, equations::CompressibleNavierStokesDiffusion2D)

Convert conservative variables `u` to primitive variables `(rho, v1, v2, T)`.
In contrast to [`cons2prim`](@ref), this function returns temperature as the last variable instead of pressure.

!!! warning "Experimental code"
    This function is experimental and may change in any future release.

[docstring: cons2entropy (src/equations/compressible_navier_stokes_2d.jl, line 315)]
signature: function cons2entropy(u, equations::CompressibleNavierStokesDiffusion2D)

    cons2entropy(u, equations::CompressibleNavierStokesDiffusion2D)

Forwards to [`cons2entropy(u, equations::CompressibleEulerEquations2D)`](@ref), i.e.,
the variable transformation is the same for the hyperbolic and parabolic terms.

[docstring: entropy2velocity_temperature (src/equations/compressible_navier_stokes_2d.jl, line 334)]
signature: @inline function entropy2velocity_temperature(w,

    entropy2velocity_temperature(w, equations::AbstractCompressibleNavierStokesDiffusion{2, 4})

This directly converts entropy variables `w` to velocity and temperature, which are computed
from the entropy variables via
``T = -1/(w_4 R)``, ``v_1 = -w_2/w_4``, and ``v_2 = -w_3/w_4``, where ``w_4 = -\\rho/p`` following

- Hughes, Franca, Mallet (1986)
  A new finite element formulation for CFD
  [DOI: 10.1016/0045-7825(86)90127-1](https://doi.org/10.1016/0045-7825(86)90127-1)

[docstring: convert_transformed_to_velocity_temperature (src/equations/compressible_navier_stokes_2d.jl, line 352)]
signature: @inline function convert_transformed_to_velocity_temperature(u_transformed,

    convert_transformed_to_velocity_temperature(u_transformed, equations::CompressibleNavierStokesDiffusion2D)

Convert transformed gradient variables from [`gradient_variable_transformation`](@ref) to `(v_1, v_2, T)`. For
[`CompressibleNavierStokesDiffusion2D`](@ref), gradients are always converted to gradients of primitive variables,
so the parabolic fluxes only require velocity and temperature to evaluate.

[docstring: cons2prim (src/equations/compressible_navier_stokes_2d.jl, line 392)]
signature: @inline function cons2prim(u, equations::CompressibleNavierStokesDiffusion2D)

    cons2prim(u, equations::CompressibleNavierStokesDiffusion2D)

Forwards to [`cons2prim(u, equations::CompressibleEulerEquations2D)`](@ref)
to convert conservative variables to primitive variables.

[docstring: prim2cons (src/equations/compressible_navier_stokes_2d.jl, line 401)]
signature: @inline function prim2cons(u, equations::CompressibleNavierStokesDiffusion2D)

    prim2cons(u, equations::CompressibleNavierStokesDiffusion2D)

Forwards to [`prim2cons(u, equations::CompressibleEulerEquations2D)`](@ref)
to convert primitive variables to conservative variables.

[docstring: temperature (src/equations/compressible_navier_stokes_2d.jl, line 413)]
signature: @inline function temperature(u, equations::CompressibleNavierStokesDiffusion2D)

    temperature(u, equations::CompressibleNavierStokesDiffusion2D)

Compute the temperature from the conservative variables `u`.
```math
T = \\frac{p}{R \\rho}
```

[docstring: enstrophy (src/equations/compressible_navier_stokes_2d.jl, line 439)]
signature: @inline function enstrophy(u, gradients, equations::CompressibleNavierStokesDiffusion2D)

    enstrophy(u, gradients, equations::CompressibleNavierStokesDiffusion2D)

Computes the (node-wise) enstrophy, defined as
```math
    \mathcal{E} = \frac{1}{2} \rho \omega \cdot \omega
```
where ``\omega = \nabla \times \boldsymbol{v}`` is the [`vorticity`](@ref).
In 2D, ``\omega`` is just a scalar.

[docstring: vorticity (src/equations/compressible_navier_stokes_2d.jl, line 454)]
signature: @inline function vorticity(u, gradients, equations::CompressibleNavierStokesDiffusion2D)

    vorticity(u, gradients, equations::CompressibleNavierStokesDiffusion2D)

Computes the (node-wise) vorticity, defined in 2D as
```math
    \omega = \nabla \times \boldsymbol{v} = \frac{\partial v_2}{\partial x_1} - \frac{\partial v_1}{\partial x_2}
```
