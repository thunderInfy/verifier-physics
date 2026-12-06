# Docstrings from src/semidiscretization/semidiscretization.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: ndofs (src/semidiscretization/semidiscretization.jl, line 13)]
signature: @inline function ndofs(semi::AbstractSemidiscretization)

    ndofs(semi::AbstractSemidiscretization)

Return the number of degrees of freedom associated with each scalar variable.

[docstring: ndofsglobal (src/semidiscretization/semidiscretization.jl, line 26)]
signature: @inline function ndofsglobal(semi::AbstractSemidiscretization)

    ndofsglobal(semi::AbstractSemidiscretization)

Return the global number of degrees of freedom associated with each scalar variable across all MPI ranks.
This is the same as [`ndofs`](@ref) for simulations running in serial or
parallelized via threads. It will in general be different for simulations
running in parallel with MPI.

[docstring: integrate_via_indices (src/semidiscretization/semidiscretization.jl, line 39)]
signature: function integrate_via_indices(func::Func, u_ode, semi::AbstractSemidiscretization,

    integrate_via_indices(func, u_ode, semi::AbstractSemidiscretization, args...; normalize=true)

Call `func(u, i..., element, equations, solver, args...)` for all nodal indices `i..., element`
and integrate the result using a quadrature associated with the semidiscretization `semi`.

If `normalize` is true, the result is divided by the total volume of the computational domain.

[docstring: integrate (src/semidiscretization/semidiscretization.jl, line 58)]
signature: function integrate(func::Func, u_ode, semi::AbstractSemidiscretization;

    integrate([func=(u_node,equations)->u_node,] u_ode, semi::AbstractSemidiscretization; normalize=true)

Call `func(u_node, equations)` for each vector of nodal variables `u_node` in `u_ode`
and integrate the result using a quadrature associated with the semidiscretization `semi`.
For equations with auxiliary variables (see [`nauxvariables`](@ref)),
`func(u_node, aux_node, equations)` is called with the auxiliary variables `aux_node`.

If `normalize` is true, the result is divided by the total volume of the computational domain.

[docstring: calc_error_norms (src/semidiscretization/semidiscretization.jl, line 82)]
signature: function calc_error_norms(u_ode, t, analyzer, semi::AbstractSemidiscretization,

    calc_error_norms([func=(u_node,equations)->u_node,] u_ode, t, analyzer, semi::AbstractSemidiscretization, cache_analysis)

Calculate discrete L2 and L∞ error norms of `func` applied to each nodal variable `u_node` in `u_ode`.
For equations with auxiliary variables (see [`nauxvariables`](@ref)),
`func(u_node, aux_node, equations)` is called with the auxiliary variables `aux_node`.
If no exact solution is available, "errors" are calculated using some reference state and can be useful
for regression tests.

[docstring: trixi_adapt (src/semidiscretization/semidiscretization.jl, line 112)]
signature: function trixi_adapt(semi::AbstractSemidiscretization;

    trixi_adapt(semi::AbstractSemidiscretization;
                storage_type = nothing, real_type = nothing, tuning = nothing)

Return a semidiscretization based on `semi` that uses the array type `storage_type`
and the real type `real_type` for its internal data structures. Use the returned
semidiscretization afterwards, e.g., to create the ODE problem with
[`semidiscretize`](@ref) and the callbacks. The original `semi` may share data
with the returned one and must not be used anymore, e.g., since AMR changes the
shared data.

Optional keyword arguments:
- `storage_type`: Array type of the internal data structures, e.g., `CuArray`
  (from [CUDA.jl](https://github.com/JuliaGPU/CUDA.jl)) or `ROCArray`
  (from [AMDGPU.jl](https://github.com/JuliaGPU/AMDGPU.jl)) to run on GPUs.
  `nothing` keeps the current array type (usually `Array`).
- `real_type`: Real type used for the computations, e.g., `Float32`.
  `nothing` keeps the current real type `real(semi)` (usually `Float64`).
- `tuning`: Performance settings of the GPU and KernelAbstractions.jl kernels on a
  `P4estMesh` or `T8codeMesh` as a [`Tuning`](@ref), e.g.,
  `Tuning(flux_differencing_kernel = FullSweep())`. Settings that are `nothing` keep
  their current value. `nothing` keeps all current settings.

If all keyword arguments are `nothing`, `semi` is returned unchanged.

[docstring: semidiscretize (src/semidiscretization/semidiscretization.jl, line 226)]
signature: function semidiscretize(semi::AbstractSemidiscretization, tspan;

    semidiscretize(semi::AbstractSemidiscretization, tspan;
                   jac_prototype::Union{AbstractMatrix, Nothing} = nothing,
                   colorvec::Union{AbstractVector, Nothing} = nothing)

Wrap the semidiscretization `semi` as an ODE problem in the time interval `tspan`
that can be passed to `solve` from the [SciML ecosystem](https://docs.sciml.ai/DiffEqDocs/stable/).
The time span is converted to the real type `real(semi)` of the semidiscretization.

Optional keyword arguments:
- `jac_prototype`: Expected to come from [SparseConnectivityTracer.jl](https://github.com/adrhill/SparseConnectivityTracer.jl).
  Specifies the sparsity structure of the Jacobian to enable e.g. efficient implicit time stepping.
- `colorvec`: Expected to come from [SparseMatrixColorings.jl](https://github.com/gdalle/SparseMatrixColorings.jl).
  Allows for even faster Jacobian computation if a sparse `jac_prototype` is given (optional).

[docstring: semidiscretize (src/semidiscretization/semidiscretization.jl, line 283)]
signature: function semidiscretize(semi::AbstractSemidiscretization, tspan,

    semidiscretize(semi::AbstractSemidiscretization, tspan,
                   restart_file::AbstractString;
                   jac_prototype::Union{AbstractMatrix, Nothing} = nothing,
                   colorvec::Union{AbstractVector, Nothing} = nothing)

Wrap the semidiscretization `semi` as an ODE problem in the time interval `tspan`
that can be passed to `solve` from the [SciML ecosystem](https://docs.sciml.ai/DiffEqDocs/stable/).
The initial condition etc. is taken from the `restart_file`.
The time span is converted to the real type `real(semi)` of the semidiscretization.

Optional keyword arguments:
- `jac_prototype`: Expected to come from [SparseConnectivityTracer.jl](https://github.com/adrhill/SparseConnectivityTracer.jl).
  Specifies the sparsity structure of the Jacobian to enable e.g. efficient implicit time stepping.
- `colorvec`: Expected to come from [SparseMatrixColorings.jl](https://github.com/gdalle/SparseMatrixColorings.jl).
  Allows for even faster Jacobian computation. Not necessarily required when `jac_prototype` is given.

[docstring: compute_coefficients (src/semidiscretization/semidiscretization.jl, line 337)]
signature: function compute_coefficients(func, t, semi::AbstractSemidiscretization)

    compute_coefficients(func, t, semi::AbstractSemidiscretization)

Compute the discrete coefficients of the continuous function `func` at time `t`
associated with the semidiscretization `semi`.
For example, the discrete coefficients of `func` for a discontinuous Galerkin
spectral element method ([`DGSEM`](@ref)) are the values of `func` at the
Lobatto-Legendre nodes. Similarly, a classical finite difference method will use
the values of `func` at the nodes of the grid associated with the semidiscretization
`semi`.

For semidiscretizations `semi` associated with an initial condition, `func` can be omitted
to use the given initial condition at time `t`.

[docstring: compute_coefficients! (src/semidiscretization/semidiscretization.jl, line 349)]
signature: function compute_coefficients!(u_ode, func, t, semi::AbstractSemidiscretization)

    compute_coefficients!(u_ode, func, t, semi::AbstractSemidiscretization)

Same as [`compute_coefficients`](@ref) but stores the result in `u_ode`.

[docstring: linear_structure (src/semidiscretization/semidiscretization.jl, line 412)]
signature: function linear_structure(semi::AbstractSemidiscretization;

    linear_structure(semi::AbstractSemidiscretization;
                     t0 = zero(real(semi)))

Wraps the right-hand side operator of the semidiscretization `semi`
at time `t0` as an affine-linear operator given by a linear operator `A`
and a vector `b`:
```math
\\partial_t u(t) = A u(t) - b.
```
Works only for linear equations, i.e.,
equations which `have_constant_speed(equations) == True()`.

This has the benefit of greatly reduced memory consumption compared to constructing
the full system matrix explicitly, as done for instance in
[`jacobian_fd`](@ref) and [`jacobian_ad_forward`](@ref).

The returned linear operator `A` is a matrix-free operator which can be
supplied to iterative solvers from, e.g., [Krylov.jl](https://github.com/JuliaSmoothOptimizers/Krylov.jl).

It is also possible to use this to construct a sparse matrix without the detour of constructing
first the full Jacobian by calling
```julia
using SparseArrays
A_map, b = linear_structure(semi, t0 = t0)
A_sparse = sparse(A_map)
```

[docstring: jacobian_fd (src/semidiscretization/semidiscretization.jl, line 439)]
signature: function jacobian_fd(semi::AbstractSemidiscretization;

    jacobian_fd(semi::AbstractSemidiscretization;
                t0 = zero(real(semi)),
                u0_ode = compute_coefficients(t0, semi))

Uses the right-hand side operator of the semidiscretization `semi`
and simple second order finite difference to compute the Jacobian `J`
of the semidiscretization `semi` at time `t0` and state `u0_ode`.

This function does not support [`SemidiscretizationHyperbolicParabolic`](@ref),
which has separate hyperbolic and parabolic right-hand sides. Use
[`jacobian_ad_forward`](@ref) for its combined Jacobian or
[`jacobian_ad_forward_parabolic`](@ref) for its parabolic Jacobian.

[docstring: jacobian_ad_forward (src/semidiscretization/semidiscretization.jl, line 493)]
signature: function jacobian_ad_forward(semi::AbstractSemidiscretization;

    jacobian_ad_forward(semi::AbstractSemidiscretization;
                        t0 = zero(real(semi)),
                        u0_ode = compute_coefficients(t0, semi))

Uses the right-hand side operator of the semidiscretization `semi`
and forward mode automatic differentiation to compute the Jacobian `J`
of the semidiscretization `semi` at time `t0` and state `u0_ode`.
