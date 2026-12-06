# Docstrings from src/KAPreconditioners/cycle.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: cycle! (src/KAPreconditioners/cycle.jl, line 125)]
signature: function cycle!(x::AbstractVector, H::AMGHierarchy, b::AbstractVector)

Apply one cycle to the current iterate without clearing it.

[docstring: apply! (src/KAPreconditioners/cycle.jl, line 132)]
signature: function apply!(x::AbstractVector, H::AMGHierarchy, b::AbstractVector)

Apply the hierarchy as a linear preconditioner (`x` is cleared first).

[docstring: solve! (src/KAPreconditioners/cycle.jl, line 164)]
signature: function solve!(

    solve!(x, H, b; rtol=1e-8, atol=0, maxiter=100)

Solve with repeated AMG cycles. Returns `(x, iterations)` and records the final
relative residual in `H.last_residual`.
