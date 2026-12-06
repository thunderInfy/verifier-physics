# Docstrings from src/equations/linear_elasticity_1d.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: LinearElasticityEquations1D (src/equations/linear_elasticity_1d.jl, line 42)]
signature: struct LinearElasticityEquations1D{RealT <: Real} <:

    LinearElasticityEquations1D(;rho::Real, lambda::Real, mu::Real)

Linear elasticity equations in one space dimension. The equations are given by
```math
\partial_t
\begin{pmatrix}
    v_1 \\ \sigma_{11}
\end{pmatrix}
+
\partial_x
\begin{pmatrix}
    -\frac{1}{\rho} \sigma_{11} \\ -\rho c_1^2 v_1
\end{pmatrix}
=
\begin{pmatrix}
    0 \\ 0
\end{pmatrix}.
```
The variables are the deformation velocity `v_1` and the stress `\sigma_{11}`.

The parameters are the constant density of the material `\rho`
and the Lamé parameters `\lambda` and `\mu`.
From these, one can compute the dilatational wave speed as
```math
c_1^2 = \frac{\lambda + 2 \mu}{\rho}.
```
In one dimension the linear elasticity equations reduce to a wave equation.

For reference, see
- Aleksey Sikstel (2020)
  Analysis and numerical methods for coupled hyperbolic conservation laws
  [DOI: 10.18154/RWTH-2020-07821](https://doi.org/10.18154/RWTH-2020-07821)

[docstring: initial_condition_convergence_test (src/equations/linear_elasticity_1d.jl, line 87)]
signature: function initial_condition_convergence_test(x, t,

    initial_condition_convergence_test(x, t, equations::LinearElasticityEquations1D)

A smooth solution used for convergence tests, given by
```math
v_1 = \sin(2 \pi c_1 t) \cos(2 \pi x), \quad
\sigma_{11} = \rho c_1 \cos(2 \pi c_1 t) \sin(2 \pi x).
```
It is periodic in space with period one.

[docstring: have_constant_speed (src/equations/linear_elasticity_1d.jl, line 116)]
signature: @inline have_constant_speed(::LinearElasticityEquations1D)

    have_constant_speed(::LinearElasticityEquations1D)

Indicates whether the characteristic speeds are constant, i.e., independent of the solution.
Queried in the timestep computation [`StepsizeCallback`](@ref) and [`linear_structure`](@ref).

# Returns
- `True()`

[docstring: energy_kinetic (src/equations/linear_elasticity_1d.jl, line 162)]
signature: @inline function energy_kinetic(u, equations::LinearElasticityEquations1D)

    energy_kinetic(u, equations::LinearElasticityEquations1D)

Calculate kinetic energy for a conservative state `u` as
```math
E_{kin} = \frac{1}{2} \rho v_1^2
```

[docstring: energy_internal (src/equations/linear_elasticity_1d.jl, line 175)]
signature: @inline function energy_internal(u, equations::LinearElasticityEquations1D)

    energy_internal(u, equations::LinearElasticityEquations1D)

Calculate internal energy for a conservative state `u` as
```math
E_{int} = \frac{1}{2} \frac{\sigma_{11}^2}{\rho c_1^2}
```
with the P-wave modulus ``\rho c_1^2 = \lambda + 2 \mu``.

[docstring: energy_total (src/equations/linear_elasticity_1d.jl, line 186)]
signature: @inline function energy_total(u, equations::LinearElasticityEquations1D)

    energy_total(u, equations::LinearElasticityEquations1D)

Calculate total energy for a conservative state `u` as the sum of
[`energy_kinetic`](@ref) and [`energy_internal`](@ref).

[docstring: entropy (src/equations/linear_elasticity_1d.jl, line 196)]
signature: @inline entropy(u, equations::LinearElasticityEquations1D)

    entropy(u, equations::LinearElasticityEquations1D)

Calculate entropy for a conservative state `u`,
here same as [`energy_total(u, equations::AbstractLinearElasticityEquations)`](@ref).
