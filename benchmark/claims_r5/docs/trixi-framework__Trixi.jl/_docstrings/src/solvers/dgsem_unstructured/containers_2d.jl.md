# Docstrings from src/solvers/dgsem_unstructured/containers_2d.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: eachelement (src/solvers/dgsem_unstructured/containers_2d.jl, line 52)]
signature: @inline function eachelement(elements::UnstructuredElementContainer2D)

    eachelement(elements::UnstructuredElementContainer2D)

Return an iterator over the indices that specify the location in relevant data structures
for the elements in `elements`.
In particular, not the elements themselves are returned.
