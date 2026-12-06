# Docstrings from fipy/solvers/scipy/preconditioners/jacobiPreconditioner.py (Python; signature line and docstring only, code bodies not shown)

[docstring: fipy.solvers.scipy.preconditioners.jacobiPreconditioner.JacobiPreconditioner (fipy/solvers/scipy/preconditioners/jacobiPreconditioner.py, line 10)]
signature: class JacobiPreconditioner(ScipyPreconditioner):

Jacobi preconditioner for :class:`~fipy.solvers.scipy.scipySolver.ScipySolver`.

Wrapper class for :func:`scipy.sparse.linalg.spsolve` with `matrix`
diagonal.
Adapted from https://stackoverflow.com/q/46876951/2019542.
