# Docstrings from simpeg/utils/solver_utils.py (Python; signature line and docstring only, code bodies not shown)

[docstring: simpeg.utils.solver_utils.get_default_solver (simpeg/utils/solver_utils.py, line 45)]
signature: def get_default_solver() -> type[Base]:

Return the default solver used by simpeg.

Returns
-------
solver
    The default solver class used by simpeg's simulations.

[docstring: simpeg.utils.solver_utils.set_default_solver (simpeg/utils/solver_utils.py, line 56)]
signature: def set_default_solver(solver_class: type[Base]):

Set the default solver used by simpeg.

Parameters
----------
solver_class
    A ``pymatsolver.solvers.Base`` subclass used to construct an object
    that acts os the inverse of a sparse matrix.
