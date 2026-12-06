# Docstrings from src/problem.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: AbstractFVMProblem (src/problem.jl, line 9)]
signature: abstract type AbstractFVMProblem end

    [code block removed]

Supertype for finite-volume problems and reusable problem templates.

Subtypes that use the generic geometry and condition helpers must provide `mesh` and
`conditions` properties.

[docstring: FVMProblem (src/problem.jl, line 106)]
signature: struct FVMProblem{FG, BC, F, FP, R, RP, IC, FT} <: AbstractFVMProblem

    FVMProblem(mesh, boundary_conditions[, internal_conditions];
        diffusion_function=nothing,
        diffusion_parameters=nothing,
        source_function=nothing,
        source_parameters=nothing,
        flux_function=nothing,
        flux_parameters=nothing,
        initial_condition,
        initial_time=0.0,
        final_time)

Constructs an `FVMProblem`. See also [`FVMSystem`](@ref) and [`SteadyFVMProblem`](@ref).

# Arguments

  - `mesh::FVMGeometry`

The mesh on which the PDE is defined, given as a [`FVMGeometry`](@ref).

  - `boundary_conditions::BoundaryConditions`

The boundary conditions for the PDE, given as a [`BoundaryConditions`](@ref).

  - `internal_conditions::InternalConditions=InternalConditions()`

The internal conditions for the PDE, given as an [`InternalConditions`](@ref). This argument
is optional.

# Keyword Arguments

  - `diffusion_function=nothing`

If `isnothing(flux_function)`, then this can be provided to give the diffusion-source formulation. See also [`construct_flux_function`](@ref). Should be of the form `D(x, y, t, u, p)`.

  - `diffusion_parameters=nothing`

The argument `p` for `diffusion_function`.

  - `source_function=(x, y, t, u, p) -> zero(u)`

The source term, given in the form `S(x, y, t, u, p)`.

  - `source_parameters=nothing`

The argument `p` for `source_function`.

  - `flux_function=nothing`

The flux function, given in the form `q(x, y, t, α, β, γ, p) ↦ (qx, qy)`, where `(qx, qy)` is the flux vector, `(α, β, γ)` are the shape function coefficients for estimating `u ≈ αx+βy+γ`. If `isnothing(flux_function)`, then `diffusion_function` is used instead to construct the function.

  - `flux_parameters=nothing`

The argument `p` for `flux_function`.

  - `initial_condition`

The initial condition, with `initial_condition[i]` the initial value at the `i`th node of the `mesh`.

  - `initial_time=0.0`

The initial time.

  - `final_time`

The final time.

# Outputs

The returned value is the corresponding [`FVMProblem`](@ref) struct. You can then solve the
problem using [`solve(::Union{FVMProblem,FVMSystem}, args...; kwargs...)`](@ref) from
DifferentialEquations.jl.

[docstring: SteadyFVMProblem (src/problem.jl, line 184)]
signature: struct SteadyFVMProblem{P <: AbstractFVMProblem, M <: FVMGeometry} <: AbstractFVMProblem

    SteadyFVMProblem(prob::AbstractFVMProblem)

This is a wrapper for an `AbstractFVMProblem` that indicates that the problem is to be solved as a steady-state problem.
You can then solve the problem using [`solve(::SteadyFVMProblem, args...; kwargs...)`](@ref) from NonlinearSolve.jl. Note that you
need to have set the final time to `Inf` if you want a steady state out at infinity rather than some finite actual time.

See also [`FVMProblem`](@ref) and [`FVMSystem`](@ref).

[docstring: FVMSystem (src/problem.jl, line 243)]
signature: struct FVMSystem{N, FG, P, IC, FT, F, S, FF} <: AbstractFVMProblem

    FVMSystem(prob1, prob2, ..., probN)

Constructs a representation for a system of PDEs, where each `probi` is
a [`FVMProblem`](@ref) for the `i`th component of the system.

For these [`FVMProblem`](@ref)s, the functions involved, such as the condition functions, should
all be defined so that the `u` argument assumes the form `u = (u₁, u₂, ..., uN)` (both `Tuple`s and `Vector`s will be passed),
where `uᵢ` is the solution for the `i`th component of the system. For the flux functions,
which for a [`FVMProblem`](@ref) takes the form

    q(x, y, t, α, β, γ, p) ↦ (qx, qy),

the same form is used, except `α`, `β`, `γ` are all `Tuple`s so that `α[i]*x + β[i]*y + γ[i]` is the
approximation to `uᵢ`.

!!! warning "Providing default flux functions"

    Due to this difference in flux functions, and the need to provide
    `α`, `β`, and `γ` to the flux function, for `FVMSystem`s you need to
    provide a flux function rather than a diffusion function. If you do
    provide a diffusion function, it will error when you try to solve
    the problem.

This problem is solved in the same way as a [`FVMProblem`](@ref), except the problem is defined such that
the solution returns a matrix at each time, where the `(j, i)`th component corresponds to the solution at the `i`th
node for the `j`th component.

See also [`FVMProblem`](@ref) and [`SteadyFVMProblem`](@ref).

!!! note


To construct a steady-state problem for an `FVMSystem`, you need to apply
[`SteadyFVMProblem`](@ref) to the system rather than first applying it to
each individual [`FVMProblem`](@ref) in the system.

[docstring: construct_flux_function (src/problem.jl, line 435)]
signature: function construct_flux_function(q, D, Dp)

    construct_flux_function(q, D, Dp)

If `isnothing(q)`, then this returns the flux function based on the diffusion function `D` and
diffusion parameters `Dp`, so that the new function is

    (x, y, t, α, β, γ, _) -> -D(x, y, t, α*x + β*y + γ, Dp)[α, β]

Otherwise, just returns `q` again.

[docstring: compute_flux (src/problem.jl, line 468)]
signature: function compute_flux(prob::AbstractFVMProblem, i, j, u, t)

    compute_flux(prob::AbstractFVMProblem, i, j, u, t)

Given an edge with indices `(i, j)`, a solution vector `u`, a current time `t`,
and a problem `prob`, computes the flux `∇⋅q(x, y, t, α, β, γ, p) ⋅ n`,
where `n` is the normal vector to the edge, `q` is the flux function from `prob`,
`(x, y)` is the midpoint of the edge, `(α, β, γ)` are the shape function coefficients,
and `p` are the flux parameters from `prob`. If `prob` is an [`FVMSystem`](@ref), the returned
value is a `Tuple` for each individual flux. The normal vector `n` is a clockwise rotation of
the edge, meaning pointing right of the edge `(i, j)`.
