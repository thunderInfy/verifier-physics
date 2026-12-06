# Docstrings from src/ad/force_gradients.jl (Julia; signature line and docstring only, code bodies not shown)

[docstring: solve_adjoint_forces (src/ad/force_gradients.jl, line 312)]
signature: function solve_adjoint_forces(case::JutulCase, res, G; kwarg...)

    solve_adjoint_forces(case::JutulCase, res::SimResult, G)

Solve the adjoint equations for the forces in `case` given the simulation result
`res` and the objective function `G`.
