# Docstrings from src/vfvm_assembly.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: _addnz (src/vfvm_assembly.jl, line 9)]
signature: @inline function _addnz(matrix::AbstractMatrix, i, j, v::Tv, fac, part = 1) where {Tv}

$(SIGNATURES)

Add value `v*fac` to matrix if `v` is nonzero

[docstring: _addnz (src/vfvm_assembly.jl, line 21)]
signature: @inline function _addnz(matrix::AbstractSparseMatrixCSC, i, j, v::Tv, fac, part = 1) where {Tv}

$(SIGNATURES)

Add value `v*fac` to matrix if `v` is nonzero

[docstring: eval_and_assemble (src/vfvm_assembly.jl, line 492)]
signature: function eval_and_assemble(

   $(SIGNATURES)

Main assembly method.

Evaluate solution with result in right hand side F and 
assemble Jacobi matrix into system.matrix.

[docstring: _eval_and_assemble_generic_operator (src/vfvm_assembly.jl, line 627)]
signature: function _eval_and_assemble_generic_operator(system::AbstractSystem, matrix, generic_matrix, data, U, F)

Evaluate and assemble jacobian for generic operator part.
