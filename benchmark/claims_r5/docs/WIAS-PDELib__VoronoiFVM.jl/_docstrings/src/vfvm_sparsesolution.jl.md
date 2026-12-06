# Docstrings from src/vfvm_sparsesolution.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: SparseSolutionArray (src/vfvm_sparsesolution.jl, line 14)]
signature: mutable struct SparseSolutionArray{T, N, Ti} <: AbstractSolutionArray{T, N}

$(TYPEDEF)

Struct holding solution information for SparseSystem. Solution
is stored in a sparse matrix structure.

This class plays well with the abstract array interface.

Fields:

$(TYPEDFIELDS)

[docstring: u (src/vfvm_sparsesolution.jl, line 18)]
signature: u::SparseMatrixCSC{T, Ti}

Sparse matrix holding actual data.

[docstring: SparseSolutionArray (src/vfvm_sparsesolution.jl, line 28)]
signature: SparseSolutionArray(a::SparseMatrixCSC{Tv, Ti}) where {Tv, Ti}

    $(TYPEDSIGNATURES)

`SparseSolutionArray` constructor

[docstring: solutionarray (src/vfvm_sparsesolution.jl, line 33)]
signature: solutionarray(a::SparseMatrixCSC{Tv, Ti}) where {Tv, Ti}

solutionarray(a::SparseMatrixCSC)

[docstring: SparseSolutionIndices (src/vfvm_sparsesolution.jl, line 40)]
signature: struct SparseSolutionIndices

$(TYPEDEF)

Wrapper structure to access sparse solution indices.

[docstring: unknown_indices (src/vfvm_sparsesolution.jl, line 49)]
signature: unknown_indices(a::SparseSolutionArray)

$(SIGNATURES)

Return indices for sparse solution array.

[docstring: dofs (src/vfvm_sparsesolution.jl, line 59)]
signature: dofs(a::SparseSolutionArray)

$(SIGNATURES)

Vector of degrees of freedom in sparse solution array.

[docstring: copy (src/vfvm_sparsesolution.jl, line 69)]
signature: function Base.copy(this::SparseSolutionArray{T, N, Ti}) where {T, N, Ti}

$(SIGNATURES)

Create a copy of sparse solution array

[docstring: similar (src/vfvm_sparsesolution.jl, line 87)]
signature: function Base.similar(this::SparseSolutionArray{T, N, Ti}) where {T, N, Ti}

$(SIGNATURES)

Create a similar uninitialized sparse solution array

[docstring: dof (src/vfvm_sparsesolution.jl, line 104)]
signature: function dof(a::SparseSolutionArray, i, j)

$(SIGNATURES)

Get number of degree of freedom. Return 0 if species is not defined in node.

[docstring: setdof! (src/vfvm_sparsesolution.jl, line 121)]
signature: function setdof!(a::SparseSolutionArray, v, i::Integer)

$(SIGNATURES)

Set value for degree of freedom.

[docstring: getdof (src/vfvm_sparsesolution.jl, line 131)]
signature: getdof(a::SparseSolutionArray, i::Integer)

$(SIGNATURES)

Return  value for degree of freedom.

[docstring: setindex! (src/vfvm_sparsesolution.jl, line 142)]
signature: function Base.setindex!(a::SparseSolutionArray, v, ispec::Int, inode::Int)

$(SIGNATURES)

Accessor for sparse solution array.

[docstring: getindex (src/vfvm_sparsesolution.jl, line 159)]
signature: function Base.getindex(a::SparseSolutionArray, ispec::Int, inode::Int)

$(SIGNATURES)

Accessor for sparse solution array.

[docstring: _add (src/vfvm_sparsesolution.jl, line 177)]
signature: _add(U::SparseSolutionArray, idof, val)

$(TYPEDSIGNATURES)

Add residual value into global degree of freedom

(internal)

[docstring: _set (src/vfvm_sparsesolution.jl, line 186)]
signature: _set(U::SparseSolutionArray, idof, val)

$(TYPEDSIGNATURES)

Set residual value for global degree of freedom

(internal)
