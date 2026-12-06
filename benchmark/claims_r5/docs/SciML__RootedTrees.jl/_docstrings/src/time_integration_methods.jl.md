# Docstrings from src/time_integration_methods.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: RungeKuttaMethod (src/time_integration_methods.jl, line 34)]
signature: struct RungeKuttaMethod{T, MatT <: AbstractMatrix{T}, VecT <: AbstractVector{T}} <:

    RungeKuttaMethod(A, b, c=vec(sum(A, dims=2)))

Represent a Runge-Kutta method with Butcher coefficients `A`, `b`, and `c`.
If `c` is not provided, the usual "row sum" requirement of consistency with
autonomous problems is applied.

# Fields

- `A`: Stage-coefficient matrix.
- `b`: Final-update weights.
- `c`: Stage abscissae.

# Arguments

- `A`: Square matrix of stage coefficients.
- `b`: Final-update weights, one per stage.
- `c=vec(sum(A, dims=2))`: Stage abscissae, one per stage. The default uses row
  sums of `A`.

# Examples

```jldoctest
julia> rk = RungeKuttaMethod([0.0 0.0; 1.0 0.0], [0.5, 0.5]);

julia> rk.c
2-element Vector{Float64}:
 0.0
 1.0
```

[docstring: elementary_weight (src/time_integration_methods.jl, line 98)]
signature: function elementary_weight(t::RootedTree, rk::RungeKuttaMethod)

    elementary_weight(t::RootedTree, rk::RungeKuttaMethod)
    elementary_weight(t::RootedTree, A::AbstractMatrix, b::AbstractVector, c::AbstractVector)

Compute the elementary weight Φ(`t`) of the [`RungeKuttaMethod`](@ref) `rk`
with Butcher coefficients `A, b, c` for a rooted tree `t`.

# Arguments

- `t::RootedTree`: Rooted tree whose weight is evaluated.
- `rk::RungeKuttaMethod`: Runge-Kutta coefficients used for the evaluation.
- `A`, `b`, `c`: Alternative coefficient arguments used by the compatibility
  method; they are passed to [`RungeKuttaMethod`](@ref).

# Returns

- `Number`: Elementary weight of `t` for the supplied method.

Reference: Section 312 of
- Butcher, John Charles.
  Numerical methods for ordinary differential equations.
  John Wiley & Sons, 2008.

[docstring: derivative_weight (src/time_integration_methods.jl, line 130)]
signature: function derivative_weight(t::RootedTree, rk::RungeKuttaMethod)

    derivative_weight(t::RootedTree, rk::RungeKuttaMethod)

Compute the derivative weight (ΦᵢD)(`t`) of the [`RungeKuttaMethod`](@ref) `rk`
with Butcher coefficients `A, b, c` for the rooted tree `t`.

# Arguments

- `t::RootedTree`: Rooted tree whose derivative weight is evaluated.
- `rk::RungeKuttaMethod`: Runge-Kutta coefficients used for the evaluation.

# Returns

- `AbstractVector`: Derivative weight for each stage of `rk`.

Reference: Section 312 of
- Butcher, John Charles.
  Numerical methods for ordinary differential equations.
  John Wiley & Sons, 2008.

[docstring: residual_order_condition (src/time_integration_methods.jl, line 179)]
signature: function residual_order_condition(t::RootedTree, rk::RungeKuttaMethod)

    residual_order_condition(t::RootedTree, rk::RungeKuttaMethod)

The residual of the order condition
  `(Φ(t) - 1/γ(t)) / σ(t)`
with [`elementary_weight`](@ref) `Φ(t)`, [`density`](@ref) `γ(t)`, and
[`symmetry`](@ref) `σ(t)` of the [`RungeKuttaMethod`](@ref) `rk` with Butcher
coefficients `A, b, c` for the rooted tree `t`.

# Arguments

- `t::RootedTree`: Rooted tree whose order condition is evaluated.
- `rk::RungeKuttaMethod`: Runge-Kutta coefficients used for the evaluation.

# Returns

- `Number`: Residual of the order condition for `t`.

Reference: Section 315 of
- Butcher, John Charles.
  Numerical methods for ordinary differential equations.
  John Wiley & Sons, 2008.

[docstring: AdditiveRungeKuttaMethod (src/time_integration_methods.jl, line 258)]
signature: struct AdditiveRungeKuttaMethod{T, RKs <: AbstractVector{<:RungeKuttaMethod{T}}} <:

    AdditiveRungeKuttaMethod(rks)
    AdditiveRungeKuttaMethod(As, bs, cs=map(A -> vec(sum(A, dims=2)), As))

Represent an additive Runge-Kutta method with collections of Butcher
coefficients `As`, `bs`, and `cs`. Alternatively, you can pass a collection of
[`RungeKuttaMethod`](@ref)s to the constructor.
If the `cs` are not provided, the usual "row sum" requirement of consistency
with autonomous problems is applied.

# Fields

- `rks`: The Runge-Kutta method for each additive component.

# Arguments

- `rks`: A collection of [`RungeKuttaMethod`](@ref)s. Coefficients are promoted
  to a shared element type.
- `As`: A collection of stage-coefficient matrices.
- `bs`: A collection of final-update-weight vectors.
- `cs=map(A -> vec(sum(A, dims=2)), As)`: A collection of stage-abscissa
  vectors; defaults to the row sums of the corresponding matrices.

An additive Runge-Kutta method applied to the ODE problem
```math
  u'(t) = \\sum_\\nu f^\\nu(t, u(t))
```
has the form
```math
\\begin{aligned}
  y^i &= u^n + \\Delta t \\sum_\\nu \\sum_j a^\\nu_{i,j} f^\\nu(t^n + c_j \\Delta t, y^j), \\\\
  u^{n+1} &= u^n + \\Delta t \\sum_\\nu \\sum_i b^\\nu_{i} f^\\nu(t^n + c_i \\Delta t, y^i).
\\end{aligned}
```

In particular, additive Runge-Kutta methods are a superset of partitioned RK
methods, which are applied to partitioned problems of the form
```math
  (u^1)'(t) = f^1(t, u^1, u^2),
  \\quad
  (u^2)'(t) = f^2(t, u^1, u^2).
```

# Examples

```jldoctest
julia> ark = AdditiveRungeKuttaMethod(
           [[0.0;;], [1.0;;]], [[1.0], [1.0]]);

julia> length(ark.rks)
2
```

# References

- A. L. Araujo, A. Murua, and J. M. Sanz-Serna.
  "Symplectic Methods Based on Decompositions".
  SIAM Journal on Numerical Analysis 34.5 (1997): 1926-1947.
  [DOI: 10.1137/S0036142995292128](https://doi.org/10.1137/S0036142995292128)

[docstring: elementary_weight (src/time_integration_methods.jl, line 322)]
signature: function elementary_weight(t::ColoredRootedTree, ark::AdditiveRungeKuttaMethod)

    elementary_weight(t::ColoredRootedTree, ark::AdditiveRungeKuttaMethod)

Compute the elementary weight Φ(`t`) of the [`AdditiveRungeKuttaMethod`](@ref)
`ark` for a colored rooted tree `t`.

# Arguments

- `t::ColoredRootedTree`: Colored rooted tree whose weight is evaluated.
- `ark::AdditiveRungeKuttaMethod`: Additive Runge-Kutta coefficients used for
  the evaluation.

# Returns

- `Number`: Elementary weight of `t` for `ark`.

# References

- A. L. Araujo, A. Murua, and J. M. Sanz-Serna.
  "Symplectic Methods Based on Decompositions".
  SIAM Journal on Numerical Analysis 34.5 (1997): 1926–1947.
  [DOI: 10.1137/S0036142995292128](https://doi.org/10.1137/S0036142995292128)
- Butcher, John Charles.
  Numerical methods for ordinary differential equations.
  John Wiley & Sons, 2008.
  Section 312

[docstring: derivative_weight (src/time_integration_methods.jl, line 360)]
signature: function derivative_weight(t::ColoredRootedTree, ark::AdditiveRungeKuttaMethod)

    derivative_weight(t::ColoredRootedTree, ark::AdditiveRungeKuttaMethod)

Compute the derivative weight (ΦᵢD)(`t`) of the [`AdditiveRungeKuttaMethod`](@ref)
`ark` for the colored rooted tree `t`.

# Arguments

- `t::ColoredRootedTree`: Colored rooted tree whose derivative weight is
  evaluated.
- `ark::AdditiveRungeKuttaMethod`: Additive Runge-Kutta coefficients used for
  the evaluation.

# Returns

- `AbstractVector`: Derivative weight for each stage of `ark`.

# References

- A. L. Araujo, A. Murua, and J. M. Sanz-Serna.
  "Symplectic Methods Based on Decompositions".
  SIAM Journal on Numerical Analysis 34.5 (1997): 1926–1947.
  [DOI: 10.1137/S0036142995292128](https://doi.org/10.1137/S0036142995292128)
- Butcher, John Charles.
  Numerical methods for ordinary differential equations.
  John Wiley & Sons, 2008.
  Section 312

[docstring: residual_order_condition (src/time_integration_methods.jl, line 405)]
signature: function residual_order_condition(t::ColoredRootedTree, ark::AdditiveRungeKuttaMethod)

    residual_order_condition(t::ColoredRootedTree, ark::AdditiveRungeKuttaMethod)

The residual of the order condition
  `(Φ(t) - 1/γ(t)) / σ(t)`
with [`elementary_weight`](@ref) `Φ(t)`, [`density`](@ref) `γ(t)`, and
[`symmetry`](@ref) `σ(t)` of the [`AdditiveRungeKuttaMethod`](@ref) `ark`
for the colored rooted tree `t`.

# Arguments

- `t::ColoredRootedTree`: Colored rooted tree whose order condition is evaluated.
- `ark::AdditiveRungeKuttaMethod`: Additive Runge-Kutta coefficients used for
  the evaluation.

# Returns

- `Number`: Residual of the order condition for `t`.

# References

- A. L. Araujo, A. Murua, and J. M. Sanz-Serna.
  "Symplectic Methods Based on Decompositions".
  SIAM Journal on Numerical Analysis 34.5 (1997): 1926–1947.
  [DOI: 10.1137/S0036142995292128](https://doi.org/10.1137/S0036142995292128)
- Butcher, John Charles.
  Numerical methods for ordinary differential equations.
  John Wiley & Sons, 2008.
  Section 312

[docstring: RosenbrockMethod (src/time_integration_methods.jl, line 452)]
signature: struct RosenbrockMethod{T, MatT <: AbstractMatrix{T}, VecT <: AbstractVector{T}} <:

    RosenbrockMethod(γ, A, b, c=vec(sum(A, dims=2)))

Represent a Rosenbrock (or Rosenbrock-Wanner, ROW) method with
coefficients `γ`, `A`, `b`, and `c`.
If `c` is not provided, the usual "row sum" requirement of consistency with
autonomous problems is applied.

# Fields

- `γ`: Rosenbrock coupling matrix.
- `A`: Stage-coefficient matrix.
- `b`: Final-update weights.
- `c`: Stage abscissae.

# Arguments

- `γ`: Rosenbrock coupling matrix.
- `A`: Square stage-coefficient matrix.
- `b`: Final-update weights, one per stage.
- `c=vec(sum(A, dims=2))`: Stage abscissae, one per stage. The default uses row
  sums of `A`.

# Examples

```jldoctest
julia> ros = RosenbrockMethod([1.0;;], [0.0;;], [1.0]);

julia> ros.c
1-element Vector{Float64}:
 0.0
```

# Reference

- Ernst Hairer, Gerhard Wanner.
  Solving ordinary differential equations II: Stiff and differential-algebraic problems.
  Springer, 2010.
  Section IV.7

[docstring: elementary_weight (src/time_integration_methods.jl, line 515)]
signature: function elementary_weight(t::RootedTree, ros::RosenbrockMethod)

    elementary_weight(t::RootedTree, ros::RosenbrockMethod)

Compute the elementary weight Φ(`t`) of the [`RosenbrockMethod`](@ref) `ros`
for a rooted tree `t`.

# Arguments

- `t::RootedTree`: Rooted tree whose weight is evaluated.
- `ros::RosenbrockMethod`: Rosenbrock coefficients used for the evaluation.

# Returns

- `Number`: Elementary weight of `t` for `ros`.

[docstring: derivative_weight (src/time_integration_methods.jl, line 534)]
signature: function derivative_weight(t::RootedTree, ros::RosenbrockMethod)

    derivative_weight(t::RootedTree, ros::RosenbrockMethod)

Compute the derivative weight (ΦᵢD)(`t`) of the [`RosenbrockMethod`](@ref) `ros`
for the rooted tree `t`.

# Arguments

- `t::RootedTree`: Rooted tree whose derivative weight is evaluated.
- `ros::RosenbrockMethod`: Rosenbrock coefficients used for the evaluation.

# Returns

- `AbstractVector`: Derivative weight for each stage of `ros`.

[docstring: residual_order_condition (src/time_integration_methods.jl, line 587)]
signature: function residual_order_condition(t::RootedTree, ros::RosenbrockMethod)

    residual_order_condition(t::RootedTree, ros::RosenbrockMethod)

The residual of the order condition
  `(Φ(t) - 1/γ(t)) / σ(t)`
with [`elementary_weight`](@ref) `Φ(t)`, [`density`](@ref) `γ(t)`, and
[`symmetry`](@ref) `σ(t)` of the [`RosenbrockMethod`](@ref) `ros`
for the rooted tree `t`.

# Arguments

- `t::RootedTree`: Rooted tree whose order condition is evaluated.
- `ros::RosenbrockMethod`: Rosenbrock coefficients used for the evaluation.

# Returns

- `Number`: Residual of the order condition for `t`.

# Reference

- Ernst Hairer, Gerhard Wanner.
  Solving ordinary differential equations II: Stiff and differential-algebraic problems.
  Springer, 2010.
  Section IV.7
