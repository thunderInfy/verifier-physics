# Docstrings from src/specific_problems/abstract_templates.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: AbstractFVMTemplate (src/specific_problems/abstract_templates.jl, line 41)]
signature: abstract type AbstractFVMTemplate <: AbstractFVMProblem end

    [code block removed]

An abstract type that defines some specific problems. These problems are those that could
be defined directly using [`FVMProblem`](@ref)s, but are common enough
that (1) it is useful to have them defined here, and (2) it is
useful to have them defined in a way that is more efficient than
with a default implementation (e.g. exploiting linearity). The
problems are all defined as subtypes of a common abstract type,
namely, `AbstractFVMTemplate` (the home of this docstring), which itself is a subtype of
`AbstractFVMProblem`.

To understand how to make use of these specific problems, either
see the docstring for each problem, or see the
"Solvers for Specific Problems, and Writing Your Own" section of the docs.

To see the full list of problems, do

```julia-repl
julia> using FiniteVolumeMethod

julia> subtypes(FiniteVolumeMethod.AbstractFVMTemplate)
5-element Vector{Any}:
 DiffusionEquation
 LaplacesEquation
 LinearReactionDiffusionEquation
 MeanExitTimeProblem
 PoissonsEquation
```

The constructor for each problem is defined in its docstring. Note that all the problems above are exported.

These problems can all be solved using the standard `solve` interface from
DifferentialEquations.jl, just like for [`FVMProblem`](@ref)s. The only exception
is for steady state problems, in which case the `solve` interface is still used, except
the interface is from LinearSolve.jl.

Custom subtypes must provide a `problem` property containing the problem passed to the
underlying `solve` implementation.

[docstring: solve (src/specific_problems/abstract_templates.jl, line 61)]
signature: function CommonSolve.solve(prob::AbstractFVMTemplate, args...; kwargs...)

    solve(prob::AbstractFVMTemplate, args...; kwargs...)

Solve the problem `prob` using the standard `solve` interface from DifferentialEquations.jl. For
steady state problems, the interface is from LinearSolve.jl.

[docstring: triangle_contributions! (src/specific_problems/abstract_templates.jl, line 76)]
signature: function triangle_contributions!(

    triangle_contributions!(A, mesh, conditions, diffusion_function, diffusion_parameters)

Add the contributions from each triangle to the matrix `A`, based on the equation 

```math 
\\dv{u_i}{t} = \\frac{1}{V_i}\\sum_{\\sigma \\in \\mathcal E_i} D(\\vb x_\\sigma)\\left[\\left(s_{k, 11}n_\\sigma^x + s_{k, 21}n_\\sigma^y\\right)u_{k1} + \\left(s_{k, 12}n_\\sigma^x + s_{k, 22}n_\\sigma^y\\right)u_{k2} + \\left(s_{k, 13}n_\\sigma^x + s_{k, 23}n_\\sigma^y\\right)u_{k3}\\right]L_\\sigma + S_i,
```
as explained in the docs. Will not update any rows corresponding to 
[`Dirichlet`](@ref) or [`Dudt`](@ref) nodes.

[docstring: apply_dirichlet_conditions! (src/specific_problems/abstract_templates.jl, line 112)]
signature: function apply_dirichlet_conditions!(initial_condition, mesh, conditions)

    apply_dirichlet_conditions!(initial_condition, mesh, conditions)

Applies the Dirichlet conditions specified in `conditions` to the `initial_condition`. The boundary 
conditions are assumed to take the form `a(x, y, t, u, p) -> Number`, but `t` and `u` are passed 
as `nothing`. Note that this assumes that the associated system `(A, b)` is such that `A[i, :]` is all 
zero, and `b[i]` is zero, where `i` is a node with a Dirichlet condition.

[docstring: apply_dudt_conditions! (src/specific_problems/abstract_templates.jl, line 130)]
signature: function apply_dudt_conditions!(b, mesh, conditions)

    apply_dudt_conditions!(b, mesh, conditions)

Applies the Dudt conditions specified in `conditions` to the `b` vector. The boundary   
conditions are assumed to take the form `a(x, y, t, u, p) -> Number`, but `t` and `u` are passed
as `nothing`. Note that this assumes that the associated system `(A, b)` is such that `A[i, :]` is all
zero, so that replacing `b[i]` with the boundary condition will set `duᵢ/dt = b[i]`.

[docstring: boundary_edge_contributions! (src/specific_problems/abstract_templates.jl, line 152)]
signature: function boundary_edge_contributions!(

    boundary_edge_contributions!(A, b, mesh, conditions, diffusion_function, diffusion_parameters)

Add the contributions from each boundary edge to the matrix `A`, based on the equation 

```math 
\\dv{u_i}{t} = \\frac{1}{V_i}\\sum_{\\sigma \\in \\mathcal E_i} D(\\vb x_\\sigma)\\left[\\left(s_{k, 11}n_\\sigma^x + s_{k, 21}n_\\sigma^y\\right)u_{k1} + \\left(s_{k, 12}n_\\sigma^x + s_{k, 22}n_\\sigma^y\\right)u_{k2} + \\left(s_{k, 13}n_\\sigma^x + s_{k, 23}n_\\sigma^y\\right)u_{k3}\\right]L_\\sigma + S_i,
```

as explained in the docs. Will not update any rows corresponding to 
[`Dirichlet`](@ref) or [`Dudt`](@ref) nodes.

[docstring: neumann_boundary_edge_contributions! (src/specific_problems/abstract_templates.jl, line 178)]
signature: function neumann_boundary_edge_contributions!(

    neumann_boundary_edge_contributions!(b, mesh, conditions, diffusion_function, diffusion_parameters)

Add the contributions from each Neumann boundary edge to the vector `b`, based on the equation

```math 
\\dv{u_i}{t} = \\frac{1}{V_i}\\sum_{\\sigma \\in \\mathcal E_i} D(\\vb x_\\sigma)\\left[\\grad u(\\vb x_\\sigma) \\vdot \\vu n\\right]L_\\sigma + S_i,
```

as explained in the docs. Will not update any rows corresponding to 
[`Dirichlet`](@ref) or [`Dudt`](@ref) nodes. This function will pass `nothing` in place 
of the arguments `u` and `t` in the boundary condition functions.

[docstring: neumann_boundary_edge_contributions! (src/specific_problems/abstract_templates.jl, line 208)]
signature: function neumann_boundary_edge_contributions!(

    neumann_boundary_edge_contributions!(F, mesh, conditions, diffusion_function, diffusion_parameters, u, t)

Add the contributions from each Neumann boundary edge to the vector `F`, based on the equation

```math 
\\dv{u_i}{t} = \\frac{1}{V_i}\\sum_{\\sigma \\in \\mathcal E_i} D(\\vb x_\\sigma)\\left[\\grad u(\\vb x_\\sigma) \\vdot \\vu n\\right]L_\\sigma + S_i,
```

as explained in the docs. Will not update any rows corresponding to 
[`Dirichlet`](@ref) or [`Dudt`](@ref) nodes. 

[docstring: non_neumann_boundary_edge_contributions! (src/specific_problems/abstract_templates.jl, line 240)]
signature: function non_neumann_boundary_edge_contributions!(

    non_neumann_boundary_edge_contributions!(A, mesh, conditions, diffusion_function, diffusion_parameters)

Add the contributions from each non-Neumann boundary edge to the matrix `A`, based on the equation

```math
\\dv{u_i}{t} = \\frac{1}{V_i}\\sum_{\\sigma \\in \\mathcal E_i} D(\\vb x_\\sigma)\\left[\\left(s_{k, 11}n_\\sigma^x + s_{k, 21}n_\\sigma^y\\right)u_{k1} + \\left(s_{k, 12}n_\\sigma^x + s_{k, 22}n_\\sigma^y\\right)u_{k2} + \\left(s_{k, 13}n_\\sigma^x + s_{k, 23}n_\\sigma^y\\right)u_{k3}\\right]L_\\sigma + S_i,
```

as explained in the docs. Will not update any rows corresponding to 
[`Dirichlet`](@ref) or [`Dudt`](@ref) nodes.

[docstring: create_rhs_b (src/specific_problems/abstract_templates.jl, line 281)]
signature: function create_rhs_b(mesh, conditions, source_function, source_parameters)

    create_rhs_b(mesh, conditions, source_function, source_parameters)

Create the vector `b` defined by

    b = [source_function(x, y, source_parameters) for (x, y) in DelaunayTriangulation.each_point(mesh.triangulation)],

and `b[i] = 0` whenever `i` is a Dirichlet node.

[docstring: apply_steady_dirichlet_conditions! (src/specific_problems/abstract_templates.jl, line 305)]
signature: function apply_steady_dirichlet_conditions!(A, b, mesh, conditions)

    apply_steady_dirichlet_conditions!(A, b, mesh, conditions)

Applies the Dirichlet conditions specified in `conditions` to the `initial_condition`. The boundary 
conditions are assumed to take the form `a(x, y, t, u, p) -> Number`, but `t` and `u` are passed 
as `nothing`. Note that this assumes that the associated system `(A, b)` is such that `A[i, :]` is all 
zero, and `b[i]` is zero, where `i` is a node with a Dirichlet condition.

For a steady problem `Au = b`, applies the Dirichlet boundary conditions specified by `conditions` 
so that `A[i, i] = 1` and `b[i]` is the condition, where `i` is a boundary node. Note that this 
assumes that all of `A[i, :]` is zero before setting `A[i, i] = 1`.

[docstring: fix_missing_vertices! (src/specific_problems/abstract_templates.jl, line 320)]
signature: function fix_missing_vertices!(A, b, mesh)

    fix_missing_vertices!(A, b, mesh)

Given a system `(A, b)` and a `mesh`, sets `A[i, i] = 1` and `b[i] = 0` for any vertices `i` 
that are a point in `mesh`, but not an actual vertex in the `mesh`.
