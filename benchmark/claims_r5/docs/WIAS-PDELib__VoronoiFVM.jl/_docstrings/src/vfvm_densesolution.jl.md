# Docstrings from src/vfvm_densesolution.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: DenseSolutionArray (src/vfvm_densesolution.jl, line 11)]
signature: mutable struct DenseSolutionArray{T, N} <: AbstractSolutionArray{T, N}

    $(TYPEDEF)

Dense storage of solution. Subtype of [`AbstractSolutionArray`](@ref)


Fields:

$(TYPEDFIELDS)

[docstring: DenseSolutionArray (src/vfvm_densesolution.jl, line 22)]
signature: DenseSolutionArray(u::Matrix{T}) where {T}

 $(TYPEDSIGNATURES)

`DenseSolutionArray` constructor.

[docstring: solutionarray (src/vfvm_densesolution.jl, line 27)]
signature: solutionarray(u::Matrix{T}) where {T}

solutionarray(a::Matrix)

[docstring: DenseSolutionArray (src/vfvm_densesolution.jl, line 34)]
signature: DenseSolutionArray{T, 2}(nspec::Int, nnodes::Int) where {T}

 $(TYPEDSIGNATURES)

`DenseSolutionArray` constructor.

[docstring: DenseSolutionArray (src/vfvm_densesolution.jl, line 41)]
signature: DenseSolutionArray{T, 2}(::UndefInitializer, nspec::Int, nnodes::Int) where {T}

 $(TYPEDSIGNATURES)

`DenseSolutionArray` constructor.

[docstring: dof (src/vfvm_densesolution.jl, line 49)]
signature: dof(a::DenseSolutionArray, ispec, K)

 $(SIGNATURES)

Get degree of freedom number

[docstring: unknown_indices (src/vfvm_densesolution.jl, line 56)]
signature: unknown_indices(a::DenseSolutionArray)

$(SIGNATURES)

Return indices for dense solution array.

[docstring: dofs (src/vfvm_densesolution.jl, line 68)]
signature: dofs(a::DenseSolutionArray)

$(SIGNATURES)

Vector of degrees of freedom in solution array.

[docstring: _add (src/vfvm_densesolution.jl, line 78)]
signature: _add(U::DenseSolutionArray, idof, val)

$(TYPEDSIGNATURES)

Add residual value into global degree of freedom

(Internal method)

[docstring: _set (src/vfvm_densesolution.jl, line 87)]
signature: _set(U::DenseSolutionArray, idof, val)

$(TYPEDSIGNATURES)

Set residual value for global degree of freedom

(Internal method)
