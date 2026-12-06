# Docstrings from src/KAPreconditioners/smoothers/interface.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: setup_smoother (src/KAPreconditioners/smoothers/interface.jl, line 8)]
signature: function setup_smoother end

    setup_smoother(A, config=SPAI0(); reuse=nothing)

Build a reusable smoother/preconditioner for `A`. Symbolic data and work
buffers are retained by the returned state. Pass a compatible state through
`reuse` to update coefficients without rebuilding sparsity-dependent data.

[docstring: update_smoother! (src/KAPreconditioners/smoothers/interface.jl, line 11)]
signature: function update_smoother! end

Update a smoother for new coefficients with the same sparsity pattern.

[docstring: smooth! (src/KAPreconditioners/smoothers/interface.jl, line 14)]
signature: function smooth! end

Apply one or more stationary smoothing steps to the current iterate `x`.
