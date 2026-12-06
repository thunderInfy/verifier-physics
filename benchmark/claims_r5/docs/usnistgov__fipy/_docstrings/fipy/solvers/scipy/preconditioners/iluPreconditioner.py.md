# Docstrings from fipy/solvers/scipy/preconditioners/iluPreconditioner.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.solvers.scipy.preconditioners.iluPreconditioner.ILUPreconditioner (fipy/solvers/scipy/preconditioners/iluPreconditioner.py, line 9)]
signature: class ILUPreconditioner(ScipyPreconditioner):

Incomplete LU preconditioner for :class:`~fipy.solvers.scipy.scipySolver.ScipySolver`.

Wrapper class for :func:`scipy.sparse.linalg.spilu`.
Adapted from https://stackoverflow.com/q/46876951/2019542.
