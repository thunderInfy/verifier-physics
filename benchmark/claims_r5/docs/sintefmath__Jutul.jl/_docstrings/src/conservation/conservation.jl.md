# Docstrings from src/conservation/conservation.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: FusedEquationAssemblyStorage (src/conservation/conservation.jl, line 106)]
signature: struct FusedEquationAssemblyStorage{T, P, D}

Data retained in place of the cell half-face flux cache when TPFA fluxes are
evaluated as part of equation assembly.

[docstring: align_to_jacobian! (src/conservation/conservation.jl, line 166)]
signature: function align_to_jacobian!(

Update positions of law's derivatives in global Jacobian
