# Docstrings from src/solvers/dgsem_tree/containers.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: eachelement (src/solvers/dgsem_tree/containers.jl, line 28)]
signature: @inline eachelement(elements::AbstractTreeElementContainer)

    eachelement(elements::AbstractTreeElementContainer)

Return an iterator over the indices that specify the location in relevant data structures
for the elements in `elements`.
In particular, not the elements themselves are returned.
