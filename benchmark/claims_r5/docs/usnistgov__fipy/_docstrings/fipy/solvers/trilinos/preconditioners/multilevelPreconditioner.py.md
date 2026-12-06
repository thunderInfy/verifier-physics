# Docstrings from fipy/solvers/trilinos/preconditioners/multilevelPreconditioner.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.solvers.trilinos.preconditioners.multilevelPreconditioner.MultilevelPreconditioner (fipy/solvers/trilinos/preconditioners/multilevelPreconditioner.py, line 9)]
signature: class MultilevelPreconditioner(TrilinosPreconditioner):

Base class for multilevel preconditioners  for :class:`~fipy.solvers.trilinos.trilinosSolver.TrilinosSolver`.
    

[docstring: fipy.solvers.trilinos.preconditioners.multilevelPreconditioner.MultilevelPreconditioner.__init__ (fipy/solvers/trilinos/preconditioners/multilevelPreconditioner.py, line 13)]
signature: def __init__(self, levels=10):

Parameters
----------
levels : int
    Maximum number of levels

[docstring: fipy.solvers.trilinos.preconditioners.multilevelPreconditioner.MultilevelPreconditioner._parameterList (fipy/solvers/trilinos/preconditioners/multilevelPreconditioner.py, line 23)]
signature: def _parameterList(self):

Trilinos preconditioner parameters.

Implemented as a property to avoid
`side-effects <https://docs.python-guide.org/writing/gotchas/#mutable-default-arguments>`_.

Returns
-------
dict
